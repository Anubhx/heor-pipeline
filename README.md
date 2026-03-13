# HEOR Document Pipeline

A microservices-based document Q&A pipeline built with FastAPI + LangChain + ChromaDB.

## Architecture
- **Gateway** (port 8000) — single entry point, routes to downstream services
- **Ingestion Service** (port 8001) — PDF extraction, chunking, embedding via Ollama, stored in ChromaDB
- **Query Service** (port 8002) — LangChain LCEL retrieval chain, grounded answers via local LLM

## Run
```bash
# Tab 1
cd ingestion-service && uvicorn main:app --port 8001 --reload

# Tab 2  
cd query-service && uvicorn main:app --port 8002 --reload

# Tab 3
cd gateway && uvicorn main:app --port 8000 --reload
```

## Usage
```bash
# Upload a PDF
curl -X POST http://localhost:8000/upload -F "file=@document.pdf"

# Ask a question
curl -X POST http://localhost:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "What is this document about?"}'
```
