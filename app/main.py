"""FastAPI app: serves static site and /api/prompt, /api/rag."""
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from app.config import OPENAI_API_KEY
from app.rag import get_rag_chain, get_simple_chain

app = FastAPI(
    title="LangChain + RAG Demo",
    description="Simple website to try LangChain prompt and RAG with Qdrant.",
)

# Static files (CSS, JS) at /static
STATIC_DIR = Path(__file__).resolve().parent.parent / "static"
STATIC_DIR.mkdir(exist_ok=True)
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.get("/")
def index():
    """Serve the single-page app."""
    index_file = STATIC_DIR / "index.html"
    if not index_file.exists():
        raise HTTPException(status_code=404, detail="index.html not found")
    return FileResponse(index_file)


@app.get("/health")
def health():
    """Health check for Docker/load balancers."""
    return {"status": "ok"}


# --- API request/response models ---


class PromptRequest(BaseModel):
    topic: str


class PromptResponse(BaseModel):
    topic: str
    answer: str


class RagRequest(BaseModel):
    question: str


class RagResponse(BaseModel):
    question: str
    answer: str


def _check_openai_key():
    if not OPENAI_API_KEY:
        raise HTTPException(
            status_code=503,
            detail="OPENAI_API_KEY is not set. Add it to .env and restart.",
        )


@app.post("/api/prompt", response_model=PromptResponse)
def api_prompt(body: PromptRequest):
    """Simple chain: explain the given topic in simple terms (no RAG)."""
    _check_openai_key()
    try:
        chain = get_simple_chain()
        result = chain.invoke({"topic": body.topic})
        return PromptResponse(topic=body.topic, answer=result.content)
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))


@app.post("/api/rag", response_model=RagResponse)
def api_rag(body: RagRequest):
    """RAG: answer the question using documents stored in Qdrant."""
    _check_openai_key()
    try:
        chain = get_rag_chain()
        result = chain.invoke(body.question)
        return RagResponse(question=body.question, answer=result.content)
    except Exception as e:
        msg = str(e)
        if "connect" in msg.lower() or "qdrant" in msg.lower():
            raise HTTPException(
                status_code=503,
                detail="Cannot connect to Qdrant. Start it with: docker compose up -d",
            )
        raise HTTPException(status_code=502, detail=msg)
