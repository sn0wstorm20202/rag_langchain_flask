from fastapi import FastAPI, File, UploadFile, HTTPException, Depends, Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Optional
import os
import uuid
import datetime
from pathlib import Path

from app.models.schemas import (
    QueryRequest, QueryResponse, DocumentUploadResponse, 
    HealthResponse, DocumentType
)
from app.services.document_processor import DocumentProcessor
from app.services.query_processor import QueryProcessor
from app.services.vector_store import VectorStoreService
from app.config import settings

# Initialize FastAPI app
app = FastAPI(
    title="LLM Document Processing System",
    description="Process natural language queries against documents using LLMs",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security
security = HTTPBearer()

def verify_api_key(credentials: HTTPAuthorizationCredentials = Security(security)):
    if credentials.credentials != settings.api_key:
        raise HTTPException(status_code=401, detail="Invalid API key")
    return credentials.credentials

# Initialize services
document_processor = DocumentProcessor()
query_processor = QueryProcessor()
vector_store = VectorStoreService()

# Ensure upload directory exists
Path(settings.upload_dir).mkdir(parents=True, exist_ok=True)

@app.get("/", response_model=dict)
async def root():
    return {
        "message": "LLM Document Processing System",
        "version": "1.0.0",
        "docs": "/docs"
    }

@app.get("/api/v1/health", response_model=HealthResponse)
async def health_check():
    return HealthResponse(
        status="healthy",
        version="1.0.0",
        timestamp=datetime.datetime.now().isoformat(),
        services={
            "llm": "operational",
            "vector_db": "operational",
            "document_parser": "operational"
        }
    )

@app.post("/api/v1/documents/upload", response_model=DocumentUploadResponse)
async def upload_documents(
    files: List[UploadFile] = File(...),
    document_type: str = "general",
    api_key: str = Depends(verify_api_key)
):
    """Upload and process documents"""
    try:
        document_ids = []
        total_chunks = 0
        
        for file in files:
            # Validate file
            if file.size > settings.max_file_size:
                raise HTTPException(status_code=400, detail=f"File {file.filename} too large")
            
            # Generate unique document ID
            document_id = str(uuid.uuid4())
            file_extension = file.filename.split('.')[-1].lower()
            
            # Save file
            file_path = os.path.join(settings.upload_dir, f"{document_id}.{file_extension}")
            with open(file_path, "wb") as f:
                content = await file.read()
                f.write(content)
            
            # Process document
            metadata = {
                "document_id": document_id,
                "original_filename": file.filename,
                "document_type": document_type,
                "upload_date": datetime.datetime.now().isoformat()
            }
            
            documents = document_processor.process_file(file_path, file_extension, metadata)
            
            # Add to vector store
            vector_store.add_documents(documents, document_id)
            
            document_ids.append(document_id)
            total_chunks += len(documents)
        
        return DocumentUploadResponse(
            status="success",
            document_ids=document_ids,
            message=f"Successfully processed {len(files)} documents",
            processed_chunks=total_chunks
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing documents: {str(e)}")

@app.post("/api/v1/query/process", response_model=QueryResponse)
async def process_query(
    request: QueryRequest,
    api_key: str = Depends(verify_api_key)
):
    """Process natural language query against documents"""
    try:
        response = query_processor.process_query(
            query=request.query,
            document_ids=request.document_ids if request.document_ids else None
        )
        return response
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing query: {str(e)}")

@app.get("/api/v1/documents/{document_id}")
async def get_document_info(
    document_id: str,
    api_key: str = Depends(verify_api_key)
):
    """Get information about a specific document"""
    # This would query your database for document metadata
    # For now, return a placeholder response
    return {
        "document_id": document_id,
        "status": "processed",
        "message": "Document information retrieved"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000) 