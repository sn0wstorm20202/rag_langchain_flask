# LLM Document Processing System

A FastAPI-based system for processing natural language queries against documents using LangChain and OpenAI.

## Features

- 📄 **Document Processing**: Support for PDF and DOCX files
- 🔍 **Semantic Search**: Vector-based document retrieval using ChromaDB
- 🤖 **LLM Integration**: OpenAI GPT-4 for intelligent query processing
- 🎯 **Decision Making**: Automated insurance claim processing with justifications
- 🔐 **API Security**: Bearer token authentication
- 📊 **Structured Responses**: JSON responses with confidence scores and supporting evidence

## Project Structure

```
llm-document-processor/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application
│   ├── config.py            # Configuration settings
│   ├── models/
│   │   ├── __init__.py
│   │   └── schemas.py       # Pydantic models
│   ├── services/
│   │   ├── __init__.py
│   │   ├── document_processor.py
│   │   ├── query_processor.py
│   │   └── vector_store.py
│   └── utils/
│       ├── __init__.py
│       └── helpers.py
├── data/
│   ├── documents/           # Uploaded documents
│   └── vector_store/        # ChromaDB storage
├── tests/
├── requirements.txt
├── start.py                 # Quick setup script
└── README.md
```

## Quick Start

### 1. Setup Environment

```bash
# Clone or navigate to the project directory
cd rag_using_lang_flask

# Run the setup script
python start.py
```

### 2. Configure Environment Variables

Create a `.env` file in the project root:

```env
OPENAI_API_KEY=your_openai_api_key_here
CHROMA_DB_PATH=./data/vector_store
UPLOAD_DIR=./data/documents
API_KEY=your_secure_api_key_for_authentication
```

### 3. Start the Server

```bash
# Development mode
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Production mode
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### 4. Access the API

- **API Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/api/v1/health
- **Root Endpoint**: http://localhost:8000/

## API Endpoints

### Health Check
```http
GET /api/v1/health
```

### Upload Documents
```http
POST /api/v1/documents/upload
Authorization: Bearer your_api_key
Content-Type: multipart/form-data

files: [document files]
document_type: "insurance_policy"
```

### Process Query
```http
POST /api/v1/query/process
Authorization: Bearer your_api_key
Content-Type: application/json

{
  "query": "46-year-old male, knee surgery in Pune, 3-month-old insurance policy",
  "document_ids": ["optional_specific_document_ids"],
  "context": {}
}
```

### Get Document Info
```http
GET /api/v1/documents/{document_id}
Authorization: Bearer your_api_key
```

## Usage Examples

### Python Client Example

```python
import requests

# Configuration
API_BASE_URL = "http://localhost:8000"
API_KEY = "your_api_key"

headers = {
    "Authorization": f"Bearer {API_KEY}"
}

# Upload a document
with open("policy.pdf", "rb") as f:
    files = {"files": f}
    response = requests.post(
        f"{API_BASE_URL}/api/v1/documents/upload",
        files=files,
        headers=headers
    )
    print("Upload response:", response.json())

# Process a query
query_data = {
    "query": "46-year-old male, knee surgery in Pune, 3-month-old insurance policy"
}

response = requests.post(
    f"{API_BASE_URL}/api/v1/query/process",
    json=query_data,
    headers=headers
)

result = response.json()
print("Decision:", result["decision"])
print("Amount:", result["amount"])
print("Confidence:", result["confidence_score"])
print("Justification:", result["justification"]["summary"])
```

### cURL Examples

```bash
# Health check
curl -X GET "http://localhost:8000/api/v1/health"

# Upload document
curl -X POST "http://localhost:8000/api/v1/documents/upload" \
  -H "Authorization: Bearer your_api_key" \
  -F "files=@policy.pdf"

# Process query
curl -X POST "http://localhost:8000/api/v1/query/process" \
  -H "Authorization: Bearer your_api_key" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "46-year-old male, knee surgery in Pune, 3-month-old insurance policy"
  }'
```

## Response Format

### Query Response Example

```json
{
  "decision": "approved",
  "amount": 50000.0,
  "currency": "INR",
  "confidence_score": 0.85,
  "justification": {
    "summary": "Claim approved based on policy coverage for knee surgery",
    "supporting_clauses": [
      {
        "clause_id": "uuid-1",
        "text": "Coverage includes orthopedic procedures...",
        "document": "policy.pdf",
        "relevance_score": 0.92,
        "page_number": 15
      }
    ],
    "decision_factors": [
      "Policy covers orthopedic procedures",
      "Waiting period satisfied",
      "Age within coverage limits"
    ]
  },
  "processing_time": "2.34s",
  "query_id": "uuid-2"
}
```

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `OPENAI_API_KEY` | OpenAI API key | Required |
| `CHROMA_DB_PATH` | ChromaDB storage path | `./data/vector_store` |
| `UPLOAD_DIR` | Document upload directory | `./data/documents` |
| `API_KEY` | API authentication key | Required |
| `MAX_FILE_SIZE` | Maximum file size (bytes) | `10485760` (10MB) |

### Model Configuration

- **LLM Model**: GPT-4
- **Temperature**: 0.1 (for consistent responses)
- **Chunk Size**: 1000 characters
- **Chunk Overlap**: 200 characters
- **Search Results**: Top 5 most relevant chunks

## Development

### Running Tests

```bash
# Install test dependencies
pip install pytest pytest-asyncio

# Run tests
pytest tests/
```

### Code Structure

- **`app/main.py`**: FastAPI application with endpoints
- **`app/config.py`**: Configuration management
- **`app/models/schemas.py`**: Pydantic data models
- **`app/services/`**: Business logic services
  - `document_processor.py`: File processing and chunking
  - `query_processor.py`: LLM query processing
  - `vector_store.py`: Vector database operations
- **`app/utils/helpers.py`**: Utility functions

## Deployment

### Docker Deployment

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Cloud Deployment

The application can be deployed to:
- **Heroku**: Use the provided `Procfile`
- **Railway**: Direct deployment from GitHub
- **Render**: Web service deployment
- **AWS/GCP**: Container deployment

## Security Considerations

- API key authentication required for all endpoints
- File size limits to prevent abuse
- Input validation and sanitization
- CORS configuration for web clients
- Environment variable management

## Troubleshooting

### Common Issues

1. **OpenAI API Key Error**: Ensure your API key is valid and has sufficient credits
2. **ChromaDB Issues**: Check disk space and permissions for the vector store directory
3. **File Upload Errors**: Verify file size limits and supported formats
4. **Memory Issues**: Consider reducing chunk size for large documents

### Logs

Enable debug logging by setting the log level:

```bash
uvicorn app.main:app --log-level debug
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details. 