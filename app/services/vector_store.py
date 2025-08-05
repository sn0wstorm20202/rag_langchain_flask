import os
from typing import List, Dict, Any
from langchain_community.vectorstores import Chroma
from langchain_openai import OpenAIEmbeddings
from langchain.schema import Document
from app.config import settings
import uuid

class VectorStoreService:
    def __init__(self):
        self.embeddings = OpenAIEmbeddings(openai_api_key=settings.openai_api_key)
        self.vector_store = Chroma(
            persist_directory=settings.chroma_db_path,
            embedding_function=self.embeddings
        )

    def add_documents(self, documents: List[Document], document_id: str) -> str:
        """Add documents to vector store with metadata"""
        # Add document_id to metadata for all chunks
        for doc in documents:
            doc.metadata.update({
                "document_id": document_id,
                "chunk_id": str(uuid.uuid4())
            })
        
        # Add to vector store
        ids = self.vector_store.add_documents(documents)
        self.vector_store.persist()
        return document_id

    def similarity_search(self, query: str, k: int = 5, document_ids: List[str] = None) -> List[Document]:
        """Search for similar documents"""
        if document_ids:
            # Filter by specific document IDs
            filter_dict = {"document_id": {"$in": document_ids}}
            return self.vector_store.similarity_search(
                query, k=k, filter=filter_dict
            )
        else:
            return self.vector_store.similarity_search(query, k=k)

    def similarity_search_with_score(self, query: str, k: int = 5, document_ids: List[str] = None) -> List[tuple]:
        """Search with relevance scores"""
        if document_ids:
            filter_dict = {"document_id": {"$in": document_ids}}
            return self.vector_store.similarity_search_with_score(
                query, k=k, filter=filter_dict
            )
        else:
            return self.vector_store.similarity_search_with_score(query, k=k) 