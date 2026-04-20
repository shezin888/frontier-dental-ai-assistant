# Frontier Dental AI Assistant

AI-powered customer support chatbot built with RAG to answer queries on shipping, returns, tracking, products, and support.

## Stack
- Streamlit
- FastAPI
- ChromaDB
- Sentence Transformers (`all-MiniLM-L6-v2`)
- Ollama (`phi3:mini`)
- Python

## System Architecture
![Architecture](https://github.com/shezin888/frontier-dental-ai-assistant/blob/master/data/FD.drawio%20(1).png)

User → Streamlit UI → FastAPI → ChromaDB Retrieval → Ollama (LLM) → Response → UI

## How it works
- User asks a question in the Streamlit chat UI
- FastAPI receives the request
- Relevant chunks are retrieved from ChromaDB
- Ollama generates a short answer using retrieved context only
- The answer is returned to the UI

## Run locally

### 1. Install dependencies
```bash
pip install -r requirements.txt
```
### 2. Start Ollama
```bash
ollama run phi3:mini
```

### 3. Prepare knowledge base
Before ingestion, update the file:

```bash
data/website_docs.json
```
Then:
```bash
python scripts/ingest_site.py
``` 

### 4. Run backend
```bash
uvicorn app.main:app --reload
``` 

### 5. Run frontend
```bash
streamlit run app/streamlit_app.py
``` 

## Result

The system provides quick, context-aware answers to user queries by retrieving relevant information from a structured knowledge base and generating concise responses using a local LLM.

It simulates a real-world customer support assistant, handling common queries like shipping, returns, tracking, and contact support efficiently through a clean chat interface.

