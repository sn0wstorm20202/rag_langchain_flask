from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from enum import Enum

class DocumentType(str, Enum):
    PDF = "pdf"
    DOCX = "docx"
    EMAIL = "email"

class QueryRequest(BaseModel):
    query: str = Field(..., description="Natural language query")
    document_ids: Optional[List[str]] = Field(default=[], description="Specific document IDs to search")
    context: Optional[Dict[str, Any]] = Field(default={}, description="Additional context")

class SupportingClause(BaseModel):
    clause_id: str
    text: str
    document: str
    relevance_score: float
    page_number: Optional[int] = None

class Justification(BaseModel):
    summary: str
    supporting_clauses: List[SupportingClause]
    decision_factors: List[str]

class QueryResponse(BaseModel):
    decision: str = Field(..., description="Decision outcome (approved/rejected/pending)")
    amount: Optional[float] = Field(None, description="Amount if applicable")
    currency: str = Field(default="INR", description="Currency code")
    confidence_score: float = Field(..., description="Confidence in decision (0-1)")
    justification: Justification
    processing_time: str
    query_id: str

class DocumentUploadResponse(BaseModel):
    status: str
    document_ids: List[str]
    message: str
    processed_chunks: int

class HealthResponse(BaseModel):
    status: str
    version: str
    timestamp: str
    services: Dict[str, str] 