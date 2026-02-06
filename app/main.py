"""Flask app: multi-page site + API for chat, RAG, agent, automation."""
import sys
from pathlib import Path

from flask import Flask, abort, jsonify, render_template, request

from app.config import N8N_WEBHOOK_URL, OPENAI_API_KEY
from app.rag import get_rag_chain, get_simple_chain

BASE_DIR = Path(__file__).resolve().parent.parent

app = Flask(
    __name__,
    static_folder=str(BASE_DIR / "static"),
    template_folder=str(BASE_DIR / "templates"),
    static_url_path="/static",
)


# --- Page routes (multi-page site) ---


@app.route("/")
def page_home():
    return render_template("home.html")


@app.route("/chat")
def page_chat():
    return render_template("chat.html")


@app.route("/rag")
def page_rag():
    return render_template("rag.html")


@app.route("/agent")
def page_agent():
    return render_template("agent.html")


@app.route("/automation")
def page_automation():
    return render_template("automation.html")


@app.route("/health")
def health():
    return jsonify({"status": "ok"})


# --- API helpers ---


def _check_openai_key():
    if not OPENAI_API_KEY:
        abort(503, description="OPENAI_API_KEY is not set. Add it to .env and restart.")


def _get_json():
    data = request.get_json(silent=True) or {}
    return data


# --- API routes ---


@app.route("/api/prompt", methods=["POST"])
def api_prompt():
    _check_openai_key()
    data = _get_json()
    topic = data.get("topic") or ""
    if not topic.strip():
        return jsonify({"detail": "Missing or empty 'topic'."}), 400
    try:
        chain = get_simple_chain()
        result = chain.invoke({"topic": topic.strip()})
        return jsonify({"topic": topic, "answer": result.content})
    except Exception as e:
        return jsonify({"detail": str(e)}), 502


@app.route("/api/rag", methods=["POST"])
def api_rag():
    _check_openai_key()
    data = _get_json()
    question = data.get("question") or ""
    if not question.strip():
        return jsonify({"detail": "Missing or empty 'question'."}), 400
    try:
        chain = get_rag_chain()
        result = chain.invoke(question.strip())
        return jsonify({"question": question, "answer": result.content})
    except Exception as e:
        msg = str(e)
        if "connect" in msg.lower() or "qdrant" in msg.lower():
            return jsonify({"detail": "Cannot connect to Qdrant. Start it with: docker compose up -d"}), 503
        return jsonify({"detail": msg}), 502


@app.route("/api/agent", methods=["POST"])
def api_agent():
    _check_openai_key()
    data = _get_json()
    message = data.get("message") or ""
    if not message.strip():
        return jsonify({"detail": "Missing or empty 'message'."}), 400
    try:
        from app.agent import invoke_agent
        answer = invoke_agent(message.strip())
        return jsonify({"message": message, "answer": answer})
    except Exception as e:
        return jsonify({"detail": str(e)}), 502


@app.route("/api/automation/trigger", methods=["POST"])
def api_automation_trigger():
    data = _get_json()
    url = (data.get("url") or "").strip() or N8N_WEBHOOK_URL
    if not url:
        return jsonify({
            "success": False,
            "detail": "No webhook URL. Set N8N_WEBHOOK_URL in .env or pass 'url' in the request.",
        })
    payload = data.get("payload") or "Triggered from Study Hub"
    send_data = {"message": payload, "source": "study_hub"}
    if isinstance(payload, str) and payload.strip().startswith("{"):
        import json
        try:
            send_data = json.loads(payload)
        except json.JSONDecodeError:
            pass
    try:
        import httpx
        with httpx.Client(timeout=15.0) as client:
            r = client.post(url, json=send_data)
            r.raise_for_status()
            status = r.status_code
        return jsonify({"success": True, "detail": f"Status {status}"})
    except ImportError:
        return jsonify({"success": False, "detail": "Install httpx: pip install httpx"})
    except Exception as e:
        return jsonify({"success": False, "detail": str(e)})


# --- Error handler so abort(503) returns JSON ---


@app.errorhandler(503)
def service_unavailable(e):
    return jsonify({"detail": e.description or "Service unavailable"}), 503


if __name__ == "__main__":
    # On Windows, the reloader can cause WinError 10038 (socket fd); disable it there.
    use_reloader = sys.platform != "win32"
    app.run(host="0.0.0.0", port=8000, debug=True, use_reloader=use_reloader)
