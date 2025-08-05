# Getting Started Guide

## Quick Setup (5 minutes)

### 1. Install Dependencies
```bash
cd rag_using_lang_flask
python start.py
```

### 2. Set Up Environment Variables
Create a `.env` file in the project root:
```env
OPENAI_API_KEY=your_openai_api_key_here
CHROMA_DB_PATH=./data/vector_store
UPLOAD_DIR=./data/documents
API_KEY=your_secure_api_key_for_authentication
```

### 3. Start the Server
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 4. Test the API
- Visit: http://localhost:8000/docs
- Try the health check: http://localhost:8000/api/v1/health
- Run the example: `python example_usage.py`

## What You Can Do

### Upload Documents
- Support for PDF and DOCX files
- Automatic text extraction and chunking
- Vector embedding storage

### Process Queries
- Natural language queries like: "46-year-old male, knee surgery in Pune, 3-month-old insurance policy"
- AI-powered decision making
- Structured responses with justifications

### Get Results
- Decision outcomes (approved/rejected/pending)
- Coverage amounts
- Confidence scores
- Supporting evidence from documents

## Example Workflow

1. **Upload Policy Documents**
   ```bash
   curl -X POST "http://localhost:8000/api/v1/documents/upload" \
     -H "Authorization: Bearer your_api_key" \
     -F "files=@policy.pdf"
   ```

2. **Process a Claim Query**
   ```bash
   curl -X POST "http://localhost:8000/api/v1/query/process" \
     -H "Authorization: Bearer your_api_key" \
     -H "Content-Type: application/json" \
     -d '{
       "query": "46-year-old male, knee surgery in Pune, 3-month-old insurance policy"
     }'
   ```

3. **Get Structured Response**
   ```json
   {
     "decision": "approved",
     "amount": 50000.0,
     "currency": "INR",
     "confidence_score": 0.85,
     "justification": {
       "summary": "Claim approved based on policy coverage",
       "supporting_clauses": [...],
       "decision_factors": [...]
     }
   }
   ```

## Docker Deployment

```bash
# Build and run with Docker
docker-compose up --build

# Or build manually
docker build -t llm-document-processor .
docker run -p 8000:8000 --env-file .env llm-document-processor
```

## Troubleshooting

### Common Issues:
1. **OpenAI API Key Error**: Check your API key in `.env`
2. **Port Already in Use**: Change port in uvicorn command
3. **Missing Dependencies**: Run `python start.py` again
4. **Permission Errors**: Check file permissions for data directories

### Need Help?
- Check the full README.md for detailed documentation
- Review the API docs at http://localhost:8000/docs
- Run tests with: `pytest tests/`

## Next Steps

1. **Add More Document Types**: Extend document_processor.py
2. **Customize Decision Logic**: Modify query_processor.py prompts
3. **Add Database**: Integrate with PostgreSQL/MongoDB
4. **Deploy to Cloud**: Use Docker for Heroku/Railway/Render
5. **Add Authentication**: Implement user management
6. **Monitoring**: Add logging and metrics

## Support

- 📚 Full Documentation: README.md
- 🔧 API Reference: http://localhost:8000/docs
- 🧪 Tests: `pytest tests/`
- 📝 Example Usage: `python example_usage.py` 