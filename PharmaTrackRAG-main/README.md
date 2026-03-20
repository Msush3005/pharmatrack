# PharmaTrackRAG

A robust, local RAG (Retrieval-Augmented Generation) pipeline designed specifically for pharma document tracking, querying, and QA. 

## Features & Architecture
- **Web API**: FastAPI providing document ingestion, vector search, and unified answering endpoints.
- **Data Extractor**: PyMuPDF for quick local PDF extraction, then chunked appropriately with overlap.
- **Embeddings**: `sentence-transformers` utilizing the lightweight but performant `all-MiniLM-L6-v2`.
- **Vector DB**: FAISS `IndexFlatIP` mapped transparently to a local `SQLite` database containing chunk metadata.
- **LLM Generator**: Transformers pipeline using `google/flan-t5-small` for pure local hardware, allowing offline answer synthesis out-of-the-box.
- **User Interface**: Integrated Gradio UI for a no-fuss demo environment connecting to the API.

## Installation

1. Create a virtual environment dynamically (recommended):
```bash
python -m venv venv
.\venv\Scripts\activate   # Windows
# source venv/bin/activate # Unix
```

2. Install python dependencies:
```bash
pip install -r requirements.txt
```

Database files scale automatically within `storage/` directory upon first run.

## Running the Application

You need two distinct services running side-by-side:

**1. Start the API Server:**
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```
This boots up the FastAPI application listening on port `8000`. You can test metrics at `/metrics` and check the documentation available at `http://localhost:8000/docs`.

**2. Start the Gradio User Interface:**
```bash
python ui.py
```
Open your local browser matching the console output (typically http://localhost:7860) to visualize and test your QA workflows seamlessly! 

## API Spec Details
- **`POST /documents/upload`**: Validates format, stores incoming payload efficiently. Returns a Document ID string.
- **`POST /documents/{doc_id}/index`**: Redacts potential PII, chunks out content, vectorizes via Transformer and commits results directly simultaneously down through FAISS to SQlite mapping.
- **`POST /search`**: Given a string payload, ranks relevant text bounds and dispatches raw contexts back contextually filtering at `similarity >= 0.65`.
- **`POST /answer`**: End-to-end question answering pipeline sourcing context vectors combined directly via prompt instructions to model weights generating confident response mappings.

## Guardrails
- **Minimal Hallucination**: Model prompt structurally biases reliance *strictly* relying on fetched vectors limiting generated noise dramatically.
- **Fallback**: Answers graceful drop if contexts show poor relevancy metrics internally before text synthesis initialization. 
