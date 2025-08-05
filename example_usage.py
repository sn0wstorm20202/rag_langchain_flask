#!/usr/bin/env python3
"""
Example usage script for the LLM Document Processing System
"""

import requests
import json
import os
from typing import Dict, Any

class LLMDocumentProcessorClient:
    def __init__(self, base_url: str = "http://localhost:8000", api_key: str = None):
        self.base_url = base_url
        self.api_key = api_key or os.getenv("API_KEY", "your_api_key_here")
        self.headers = {
            "Authorization": f"Bearer {self.api_key}"
        }
    
    def health_check(self) -> Dict[str, Any]:
        """Check if the service is healthy"""
        response = requests.get(f"{self.base_url}/api/v1/health")
        return response.json()
    
    def upload_document(self, file_path: str, document_type: str = "general") -> Dict[str, Any]:
        """Upload a document for processing"""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
        
        with open(file_path, "rb") as f:
            files = {"files": f}
            data = {"document_type": document_type}
            response = requests.post(
                f"{self.base_url}/api/v1/documents/upload",
                files=files,
                data=data,
                headers=self.headers
            )
            return response.json()
    
    def process_query(self, query: str, document_ids: list = None) -> Dict[str, Any]:
        """Process a natural language query"""
        data = {
            "query": query,
            "document_ids": document_ids or [],
            "context": {}
        }
        
        response = requests.post(
            f"{self.base_url}/api/v1/query/process",
            json=data,
            headers=self.headers
        )
        return response.json()

def main():
    """Example usage of the LLM Document Processing System"""
    
    # Initialize client
    client = LLMDocumentProcessorClient()
    
    print("🔍 LLM Document Processing System - Example Usage")
    print("=" * 50)
    
    # Health check
    print("\n1. Health Check:")
    try:
        health = client.health_check()
        print(f"✅ Status: {health['status']}")
        print(f"📊 Services: {health['services']}")
    except Exception as e:
        print(f"❌ Health check failed: {e}")
        return
    
    # Example queries (without document upload for demo)
    print("\n2. Example Queries (Demo Mode):")
    
    example_queries = [
        "46-year-old male, knee surgery in Pune, 3-month-old insurance policy",
        "35-year-old female, heart bypass surgery, 2-year policy",
        "28-year-old male, dental procedure, 6-month policy"
    ]
    
    for i, query in enumerate(example_queries, 1):
        print(f"\n   Query {i}: {query}")
        try:
            # Note: This will fail without documents, but shows the expected format
            result = client.process_query(query)
            print(f"   Decision: {result.get('decision', 'N/A')}")
            print(f"   Amount: {result.get('amount', 'N/A')}")
            print(f"   Confidence: {result.get('confidence_score', 'N/A')}")
        except Exception as e:
            print(f"   ❌ Query failed (expected without documents): {str(e)[:100]}...")
    
    print("\n3. Next Steps:")
    print("   📝 Create a .env file with your API keys")
    print("   📄 Upload some PDF/DOCX documents")
    print("   🔍 Try the queries with actual documents")
    print("   📚 Check the API docs at: http://localhost:8000/docs")

if __name__ == "__main__":
    main() 