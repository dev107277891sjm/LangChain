"""FastAPI app: multi-page site + API for chat, RAG, agent, automation."""
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from app.config import N8N_WEBHOOK_URL, OPENAI_API_KEY
from app.rag import get_rag_chain, get_simple_chain

app = FastAPI(
    title="Study Hub",
    description="LangChain, RAG, AI Agent, n8n — learn by doing.",
)

# Paths
BASE_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = BASE_DIR / "static"
TEMPLATES_DIR = BASE_DIR / "templates"
STATIC_DIR.mkdir(exist_ok=True)
TEMPLATES_DIR.mkdir(exist_ok=True)

app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))


# --- Page routes (multi-page site) ---


@app.get("/")
def page_home(request: Request):
    return templates.TemplateResponse(request=request, name="home.html", context={})


@app.get("/chat")
def page_chat(request: Request):
    return templates.TemplateResponse(request=request, name="chat.html", context={})


@app.get("/rag")
def page_rag(request: Request):
    return templates.TemplateResponse(request=request, name="rag.html", context={})


@app.get("/agent")
def page_agent(request: Request):
    return templates.TemplateResponse(request=request, name="agent.html", context={})


@app.get("/automation")
def page_automation(request: Request):
    return templates.TemplateResponse(request=request, name="automation.html", context={})


@app.get("/health")
def health():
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


class AgentRequest(BaseModel):
    message: str


class AgentResponse(BaseModel):
    message: str
    answer: str


class WebhookTriggerRequest(BaseModel):
    url: str | None = None
    payload: str | None = None


class WebhookTriggerResponse(BaseModel):
    success: bool
    detail: str


def _check_openai_key():
    if not OPENAI_API_KEY:
        raise HTTPException(
            status_code=503,
            detail="OPENAI_API_KEY is not set. Add it to .env and restart.",
        )


@app.post("/api/prompt", response_model=PromptResponse)
def api_prompt(body: PromptRequest):
    _check_openai_key()
    try:
        chain = get_simple_chain()
        result = chain.invoke({"topic": body.topic})
        return PromptResponse(topic=body.topic, answer=result.content)
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))


@app.post("/api/rag", response_model=RagResponse)
def api_rag(body: RagRequest):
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


@app.post("/api/agent", response_model=AgentResponse)
def api_agent(body: AgentRequest):
    _check_openai_key()
    try:
        from app.agent import invoke_agent
        answer = invoke_agent(body.message)
        return AgentResponse(message=body.message, answer=answer)
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))


@app.post("/api/automation/trigger", response_model=WebhookTriggerResponse)
def api_automation_trigger(body: WebhookTriggerRequest):
    """Trigger an n8n (or any) webhook. Uses body.url or falls back to N8N_WEBHOOK_URL."""
    url = (body.url or "").strip() or N8N_WEBHOOK_URL
    if not url:
        return WebhookTriggerResponse(
            success=False,
            detail="No webhook URL. Set N8N_WEBHOOK_URL in .env or pass 'url' in the request.",
        )
    try:
        import httpx
        payload = body.payload or "Triggered from Study Hub"
        data = {"message": payload, "source": "study_hub"}
        if body.payload and body.payload.strip().startswith("{"):
            import json
            try:
                data = json.loads(body.payload)
            except json.JSONDecodeError:
                pass
        with httpx.Client(timeout=15.0) as client:
            r = client.post(url, json=data)
            r.raise_for_status()
            status = r.status_code
        return WebhookTriggerResponse(success=True, detail=f"Status {status}")
    except ImportError:
        return WebhookTriggerResponse(success=False, detail="Install httpx: pip install httpx")
    except Exception as e:
        return WebhookTriggerResponse(success=False, detail=str(e))
