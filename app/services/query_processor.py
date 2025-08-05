import re
import json
from typing import List, Dict, Any, Tuple
from langchain_openai import ChatOpenAI
from langchain.schema import Document
from langchain.prompts import ChatPromptTemplate
from app.models.schemas import QueryResponse, SupportingClause, Justification
from app.services.vector_store import VectorStoreService
from app.config import settings
import time
import uuid

class QueryProcessor:
    def __init__(self):
        self.llm = ChatOpenAI(
            model="gpt-4",
            temperature=0.1,
            openai_api_key=settings.openai_api_key
        )
        self.vector_store = VectorStoreService()

    def extract_query_entities(self, query: str) -> Dict[str, Any]:
        """Extract entities from natural language query"""
        entity_prompt = ChatPromptTemplate.from_template("""
        Extract key information from this query and return as JSON:
        Query: {query}
        
        Extract:
        - age (if mentioned)
        - procedure/treatment (if mentioned)
        - location (if mentioned)  
        - policy_duration (if mentioned)
        - gender (if mentioned)
        - any other relevant details
        
        Return only valid JSON format:
        """)
        
        try:
            response = self.llm.invoke(entity_prompt.format(query=query))
            entities = json.loads(response.content)
            return entities
        except:
            # Fallback extraction using regex
            return self._regex_entity_extraction(query)

    def _regex_entity_extraction(self, query: str) -> Dict[str, Any]:
        """Fallback regex-based entity extraction"""
        entities = {}
        
        # Age extraction
        age_match = re.search(r'(\d{1,2})[- ]?(?:year|yr|y)?[- ]?(?:old|M|F)', query, re.IGNORECASE)
        if age_match:
            entities['age'] = int(age_match.group(1))
        
        # Gender extraction
        if re.search(r'\b(male|M|man)\b', query, re.IGNORECASE):
            entities['gender'] = 'male'
        elif re.search(r'\b(female|F|woman)\b', query, re.IGNORECASE):
            entities['gender'] = 'female'
        
        # Common medical procedures
        procedures = ['surgery', 'operation', 'knee', 'heart', 'bypass', 'replacement']
        for proc in procedures:
            if re.search(rf'\b{proc}\b', query, re.IGNORECASE):
                entities['procedure'] = proc
                break
        
        # Policy duration
        duration_match = re.search(r'(\d+)[- ]?(?:month|yr|year)', query, re.IGNORECASE)
        if duration_match:
            entities['policy_duration'] = duration_match.group(1)
        
        return entities

    def retrieve_relevant_documents(self, query: str, document_ids: List[str] = None, k: int = 5) -> List[Tuple[Document, float]]:
        """Retrieve relevant document chunks"""
        results = self.vector_store.similarity_search_with_score(
            query, k=k, document_ids=document_ids
        )
        return results

    def make_decision(self, query: str, entities: Dict[str, Any], relevant_docs: List[Tuple[Document, float]]) -> QueryResponse:
        """Make decision based on query and retrieved documents"""
        start_time = time.time()
        query_id = str(uuid.uuid4())
        
        # Prepare context from retrieved documents
        context_docs = []
        supporting_clauses = []
        
        for doc, score in relevant_docs:
            context_docs.append(f"Document: {doc.metadata.get('source', 'Unknown')}\nContent: {doc.page_content}\n")
            
            supporting_clauses.append(SupportingClause(
                clause_id=doc.metadata.get('chunk_id', 'unknown'),
                text=doc.page_content[:200] + "..." if len(doc.page_content) > 200 else doc.page_content,
                document=doc.metadata.get('source', 'Unknown'),
                relevance_score=1 - score,  # Convert distance to similarity
                page_number=doc.metadata.get('page', None)
            ))
        
        context = "\n".join(context_docs)
        
        # Decision prompt
        decision_prompt = ChatPromptTemplate.from_template("""
        You are an insurance claim processor. Based on the query and policy documents, make a decision.
        
        Query: {query}
        Extracted Entities: {entities}
        
        Relevant Policy Documents:
        {context}
        
        Instructions:
        1. Analyze if the claim should be APPROVED, REJECTED, or requires MORE_INFO
        2. If approved, determine the coverage amount
        3. Provide clear justification referencing specific policy clauses
        4. Consider waiting periods, coverage limits, exclusions
        
        Return your response in this JSON format:
        {{
            "decision": "approved/rejected/more_info",
            "amount": null or number,
            "confidence": 0.0-1.0,
            "summary": "Brief explanation",
            "decision_factors": ["factor1", "factor2"]
        }}
        """)
        
        try:
            response = self.llm.invoke(decision_prompt.format(
                query=query,
                entities=json.dumps(entities),
                context=context
            ))
            
            decision_data = json.loads(response.content)
            processing_time = f"{time.time() - start_time:.2f}s"
            
            justification = Justification(
                summary=decision_data.get('summary', 'Decision made based on policy analysis'),
                supporting_clauses=supporting_clauses[:3],  # Top 3 most relevant
                decision_factors=decision_data.get('decision_factors', [])
            )
            
            return QueryResponse(
                decision=decision_data.get('decision', 'pending'),
                amount=decision_data.get('amount'),
                currency="INR",
                confidence_score=decision_data.get('confidence', 0.8),
                justification=justification,
                processing_time=processing_time,
                query_id=query_id
            )
            
        except Exception as e:
            # Fallback response
            return QueryResponse(
                decision="error",
                amount=None,
                confidence_score=0.0,
                justification=Justification(
                    summary=f"Error processing query: {str(e)}",
                    supporting_clauses=supporting_clauses,
                    decision_factors=["Processing error occurred"]
                ),
                processing_time=f"{time.time() - start_time:.2f}s",
                query_id=query_id
            )

    def process_query(self, query: str, document_ids: List[str] = None) -> QueryResponse:
        """Main query processing pipeline"""
        # Extract entities
        entities = self.extract_query_entities(query)
        
        # Retrieve relevant documents
        relevant_docs = self.retrieve_relevant_documents(query, document_ids)
        
        # Make decision
        response = self.make_decision(query, entities, relevant_docs)
        
        return response 