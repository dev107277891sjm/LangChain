# Study Hub — LangChain, RAG, AI Agent, n8n

A **multi-page website** to learn and try **LangChain**, **RAG**, **Qdrant**, **AI agents**, and **n8n** in one project.

## Idea

**Study Hub** is a small learning platform where you can:

- **Simple Chat** — One prompt + LLM (explain any topic). No vector store.
- **RAG Q&A** — Ask questions over documents stored in Qdrant (retrieval + LLM).
- **AI Agent** — An agent that uses tools: search the RAG, explain topics, and trigger n8n webhooks.
- **Automation (n8n)** — Trigger n8n workflows from the app; connect n8n to your API.

Together this gives you a realistic flow: **prompts → RAG → agents (tools) → automation (n8n)**.

## Concepts

| Concept | Role in this project |
|--------|------------------------|
| **LangChain** | Prompts, chains, tools, and agent orchestration. |
| **RAG** | Store docs in Qdrant, retrieve for each question, answer with the LLM. |
| **Qdrant** | Vector DB for similarity search (Docker). |
| **Docker** | Run Qdrant and n8n in containers. |
| **AI Agent** | LLM that chooses tools (RAG, explain, webhook) and combines results. |
| **n8n** | Workflow automation: webhooks and HTTP nodes that call this app or get triggered by it. |

## Prerequisites

- Python 3.10+
- Docker (for Qdrant and n8n)
- OpenAI API key

## Setup

1. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

2. **Environment**

   Copy `.env_example` to `.env` and set at least `OPENAI_API_KEY`:

   ```bash
   cp .env_example .env
   # Edit .env: OPENAI_API_KEY=sk-...
   ```

3. **Start Qdrant and n8n (Docker)**

   ```bash
   docker compose up -d
   ```

   - Qdrant: http://localhost:6333/dashboard  
   - n8n: http://localhost:5678  

## Run the website

```bash
# Option 1: Flask development server (with auto-reload)
set FLASK_APP=app.main
flask run --host=0.0.0.0 --port=8000

# Option 2: Run the app module directly
python -m app.main
```

Open **http://localhost:8000** (or http://127.0.0.1:5000 if you use `flask run` without --port).

| Page | What it does |
|------|----------------|
| **Home** | Overview and links to all features. |
| **Simple Chat** | Enter a topic → LLM explains in simple terms. |
| **RAG Q&A** | Ask questions → answered from Qdrant-stored docs. |
| **AI Agent** | Send a message → agent can use RAG, explain, or trigger n8n. |
| **Automation (n8n)** | Paste a webhook URL (or use `N8N_WEBHOOK_URL`) and trigger the workflow. |

## Run scripts (no website)

- Basic chain: `python LangChain_test.py`
- RAG in terminal (Qdrant must be running): `python vector_rag_test.py`

## Project layout

| Path | Purpose |
|------|--------|
| `app/` | Flask app: config, RAG, agent, routes, API endpoints |
| `app/main.py` | Flask app and all routes (pages + API) |
| `app/agent.py` | AI agent and tools (rag_search, explain_topic, trigger_webhook) |
| `templates/` | Jinja2 pages: home, chat, rag, agent, automation |
| `static/` | CSS and JS shared by all pages |
| `docker-compose.yml` | Qdrant (6333) + n8n (5678) |
| `requirements.txt` | Python dependencies |

## Optional env

- `QDRANT_URL` — Qdrant URL (default: `http://localhost:6333`)
- `QDRANT_COLLECTION` — Collection name (default: `langchain_rag_docs`)
- `N8N_WEBHOOK_URL` — n8n webhook URL so the agent and Automation page can trigger workflows without pasting the URL each time

## n8n quick start

1. Open http://localhost:5678 and create a workflow.
2. Add a **Webhook** node (trigger). Save and copy the webhook URL.
3. In Study Hub go to **Automation**, paste the URL, and click “Trigger workflow”.
4. Optionally: in n8n add an **HTTP Request** node that calls your app (e.g. `http://host.docker.internal:8000/api/rag` or `/api/agent`) with a JSON body to run RAG or the agent from a workflow.
