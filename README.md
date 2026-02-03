# LangChain + Qdrant RAG

Minimal project to test **Vector DB (Qdrant)**, **RAG**, and **Docker** with LangChain.

## Prerequisites

- Python 3.10+
- Docker (for Qdrant)
- OpenAI API key

## Setup

1. **Clone and install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

2. **Environment**

   Copy `.env_example` to `.env` and set your OpenAI API key:

   ```bash
   cp .env_example .env
   # Edit .env: set OPENAI_API_KEY=sk-...
   ```

3. **Start Qdrant (Docker)**

   ```bash
   docker compose up -d
   ```

   Dashboard: http://localhost:6333/dashboard

## Run

- **Basic LangChain test** (no vector DB):

  ```bash
  python LangChain_test.py
  ```

- **Vector DB + RAG test** (Qdrant must be running):

  ```bash
  python vector_rag_test.py
  ```

  This script loads sample docs, splits them, embeds and stores them in Qdrant, then answers questions using RAG (retrieve + LLM).

## Project layout

| File                  | Purpose                          |
|-----------------------|----------------------------------|
| `LangChain_test.py`   | Simple prompt + LLM chain        |
| `vector_rag_test.py`  | Qdrant vector store + RAG chain  |
| `docker-compose.yml`  | Qdrant server (port 6333)        |
| `requirements.txt`    | Python dependencies              |

## Optional env

- `QDRANT_URL` – Qdrant URL (default: `http://localhost:6333`)
