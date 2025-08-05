import os
import uuid
from typing import List, Dict, Any
from langchain.schema import Document
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader, Docx2txtLoader
import tempfile

class DocumentProcessor:
    def __init__(self):
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            separators=["\n\n", "\n", ". ", "! ", "? ", " ", ""]
        )

    def process_pdf(self, file_path: str, metadata: Dict[str, Any] = None) -> List[Document]:
        """Process PDF file"""
        loader = PyPDFLoader(file_path)
        documents = loader.load()
        
        # Add metadata
        for doc in documents:
            if metadata:
                doc.metadata.update(metadata)
            doc.metadata.update({
                "file_type": "pdf",
                "file_path": file_path
            })
        
        # Split documents
        splits = self.text_splitter.split_documents(documents)
        return splits

    def process_docx(self, file_path: str, metadata: Dict[str, Any] = None) -> List[Document]:
        """Process DOCX file"""
        loader = Docx2txtLoader(file_path)
        documents = loader.load()
        
        # Add metadata
        for doc in documents:
            if metadata:
                doc.metadata.update(metadata)
            doc.metadata.update({
                "file_type": "docx",
                "file_path": file_path
            })
        
        # Split documents
        splits = self.text_splitter.split_documents(documents)
        return splits

    def process_file(self, file_path: str, file_type: str, metadata: Dict[str, Any] = None) -> List[Document]:
        """Process file based on type"""
        if file_type.lower() == "pdf":
            return self.process_pdf(file_path, metadata)
        elif file_type.lower() in ["docx", "doc"]:
            return self.process_docx(file_path, metadata)
        else:
            raise ValueError(f"Unsupported file type: {file_type}")

    def extract_text_chunks(self, documents: List[Document]) -> List[str]:
        """Extract text chunks from documents"""
        return [doc.page_content for doc in documents] 