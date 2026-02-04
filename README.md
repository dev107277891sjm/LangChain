# LangChain + RAG Demo

A simple **website** and scripts to try **LangChain**, **RAG**, **Docker**, and **Qdrant** in one place.

## Concepts

- **LangChain** — Framework for LLM apps: prompts, chains, tools, agents.
- **RAG** — Retrieval Augmented Generation: store docs as vectors in Qdrant, retrieve for each question, then answer with the LLM.
- **Docker** — Run Qdrant in a container.
- **Qdrant** — Vector database for similarity search (the “retrieval” in RAG).

## Prerequisites

- Python 3.10+
- Docker (for Qdrant)
- OpenAI API key

## Setup

1. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

2. **Environment**

   Copy `.env_example` to `.env` and set your OpenAI API key:

   ```bash
   cp .env_example .env
   # Edit .env: OPENAI_API_KEY=sk-...
   ```

3. **Start Qdrant (for RAG)**

   ```bash
   docker compose up -d
   ```

   Dashboard: http://localhost:6333/dashboard

## Run the website

Start the FastAPI app, then open the site in your browser:

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Open **http://localhost:8000**

- **Simple prompt** — Enter a topic; the LLM explains it in simple terms (no vector store).
- **RAG (Qdrant)** — Ask a question; the app retrieves relevant chunks from Qdrant and the LLM answers from that context.

## Run scripts (no website)

- **Basic chain** (no vector DB):

  ```bash
  python LangChain_test.py
  ```

- **RAG in the terminal** (Qdrant must be running):

  ```bash
  python vector_rag_test.py
  ```

## Project layout

| Path | Purpose |
|------|--------|
| `app/` | FastAPI app: config, RAG chain, `/api/prompt` and `/api/rag` |
| `static/` | Website: `index.html`, `style.css`, `app.js` |
| `LangChain_test.py` | Simple prompt + LLM (script) |
| `vector_rag_test.py` | Qdrant + RAG (script) |
| `docker-compose.yml` | Qdrant server (port 6333) |
| `requirements.txt` | Python dependencies |

## Optional env

- `QDRANT_URL` — Qdrant URL (default: `http://localhost:6333`)
- `QDRANT_COLLECTION` — Collection name (default: `langchain_rag_docs`)
