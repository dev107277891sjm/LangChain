"""AI Agent with tools: RAG search, explain topic, trigger n8n webhook."""
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI

from app.config import N8N_WEBHOOK_URL, OPENAI_API_KEY
from app.rag import get_llm, get_rag_chain, get_simple_chain

# Optional: httpx for calling n8n webhook from the tool
try:
    import httpx
except ImportError:
    httpx = None


@tool
def rag_search(question: str) -> str:
    """Search the stored documents (RAG) for an answer. Use this when the user asks about LangChain, RAG, Qdrant, or Docker from the study docs."""
    try:
        chain = get_rag_chain()
        result = chain.invoke(question)
        return result.content
    except Exception as e:
        return f"RAG error: {e}"


@tool
def explain_topic(topic: str) -> str:
    """Explain a topic in simple terms. Use for general explanations when the user does not need the stored docs."""
    try:
        chain = get_simple_chain()
        result = chain.invoke({"topic": topic})
        return result.content
    except Exception as e:
        return f"Explain error: {e}"


@tool
def trigger_webhook(payload: str) -> str:
    """Send a payload to the n8n webhook (automation). Use when the user wants to trigger a workflow or send data to n8n. Payload should be a short message or JSON string."""
    url = N8N_WEBHOOK_URL
    if not url:
        return "No N8N_WEBHOOK_URL configured. Set it in .env to trigger n8n."
    if not httpx:
        return "Install httpx to trigger webhooks: pip install httpx"
    try:
        with httpx.Client(timeout=10.0) as client:
            r = client.post(url, json={"message": payload, "source": "study_hub_agent"})
            return f"Webhook responded with status {r.status_code}: {r.text[:200]}"
    except Exception as e:
        return f"Webhook error: {e}"


def get_agent_tools():
    """Tools the agent can use."""
    return [rag_search, explain_topic, trigger_webhook]


def invoke_agent(user_message: str) -> str:
    """Run the agent: LLM with tool-calling, execute tools and re-invoke until done. Returns final answer."""
    if not OPENAI_API_KEY:
        return "OPENAI_API_KEY is not set. Add it to .env."
    tools = get_agent_tools()
    llm = get_llm().bind_tools(tools)
    messages = [
        SystemMessage(content="You are a helpful Study Hub assistant. You can: search the stored docs (rag_search), explain any topic (explain_topic), or trigger an n8n workflow (trigger_webhook). Use the right tool(s) and then give a clear answer to the user."),
        HumanMessage(content=user_message),
    ]
    max_turns = 5
    for _ in range(max_turns):
        response = llm.invoke(messages)
        if not response.tool_calls:
            return response.content
        # OpenAI requires: AIMessage with tool_calls first, then ToolMessages (responses to those calls)
        messages.append(AIMessage(content=response.content or "", tool_calls=response.tool_calls))
        for tc in response.tool_calls:
            tool_name = tc["name"]
            tool_args = tc.get("args", {})
            tool_id = tc.get("id", "")
            chosen = next((t for t in tools if t.name == tool_name), None)
            if not chosen:
                messages.append(ToolMessage(content=f"Unknown tool: {tool_name}", tool_call_id=tool_id))
                continue
            try:
                result = chosen.invoke(tool_args)
                content = result if isinstance(result, str) else str(result)
            except Exception as e:
                content = f"Error: {e}"
            messages.append(ToolMessage(content=content, tool_call_id=tool_id))
    return "Agent reached max turns. Try a simpler request."
