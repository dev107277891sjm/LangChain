(function () {
  function setResult(el, text, isError) {
    if (!el) return;
    el.textContent = text || "";
    el.classList.remove("loading", "error");
    if (isError) el.classList.add("error");
  }

  function setLoading(el) {
    if (!el) return;
    el.textContent = "Loading…";
    el.classList.add("loading");
    el.classList.remove("error");
  }

  // --- Simple Chat (page /chat) ---
  var topicInput = document.getElementById("topic");
  var btnPrompt = document.getElementById("btn-prompt");
  var promptResult = document.getElementById("prompt-result");
  if (btnPrompt && topicInput) {
    btnPrompt.addEventListener("click", async function () {
      var topic = (topicInput.value || "").trim();
      if (!topic) {
        setResult(promptResult, "Enter a topic.", true);
        return;
      }
      setLoading(promptResult);
      try {
        var res = await fetch("/api/prompt", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ topic: topic }),
        });
        var data = await res.json().catch(function () { return {}; });
        if (!res.ok) {
          setResult(promptResult, data.detail || "Request failed", true);
          return;
        }
        setResult(promptResult, data.answer || "");
      } catch (err) {
        setResult(promptResult, "Network error: " + err.message, true);
      }
    });
  }

  // --- RAG (page /rag) ---
  var questionInput = document.getElementById("question");
  var btnRag = document.getElementById("btn-rag");
  var ragResult = document.getElementById("rag-result");
  if (btnRag && questionInput) {
    btnRag.addEventListener("click", async function () {
      var question = (questionInput.value || "").trim();
      if (!question) {
        setResult(ragResult, "Enter a question.", true);
        return;
      }
      setLoading(ragResult);
      try {
        var res = await fetch("/api/rag", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ question: question }),
        });
        var data = await res.json().catch(function () { return {}; });
        if (!res.ok) {
          setResult(ragResult, data.detail || "Request failed", true);
          return;
        }
        setResult(ragResult, data.answer || "");
      } catch (err) {
        setResult(ragResult, "Network error: " + err.message, true);
      }
    });
  }

  // --- AI Agent (page /agent) ---
  var agentMessage = document.getElementById("agent-message");
  var btnAgent = document.getElementById("btn-agent");
  var agentResult = document.getElementById("agent-result");
  if (btnAgent && agentMessage) {
    btnAgent.addEventListener("click", async function () {
      var message = (agentMessage.value || "").trim();
      if (!message) {
        setResult(agentResult, "Enter a message.", true);
        return;
      }
      setLoading(agentResult);
      try {
        var res = await fetch("/api/agent", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ message: message }),
        });
        var data = await res.json().catch(function () { return {}; });
        if (!res.ok) {
          setResult(agentResult, data.detail || "Request failed", true);
          return;
        }
        setResult(agentResult, data.answer || "");
      } catch (err) {
        setResult(agentResult, "Network error: " + err.message, true);
      }
    });
  }

  // --- Automation / n8n (page /automation) ---
  var webhookUrl = document.getElementById("webhook-url");
  var webhookPayload = document.getElementById("webhook-payload");
  var btnTrigger = document.getElementById("btn-trigger");
  var webhookResult = document.getElementById("webhook-result");
  if (btnTrigger) {
    btnTrigger.addEventListener("click", async function () {
      var url = (webhookUrl && webhookUrl.value) ? webhookUrl.value.trim() : "";
      var payload = (webhookPayload && webhookPayload.value) ? webhookPayload.value.trim() : "";
      setLoading(webhookResult);
      try {
        var res = await fetch("/api/automation/trigger", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ url: url || null, payload: payload || null }),
        });
        var data = await res.json().catch(function () { return {}; });
        if (!res.ok) {
          setResult(webhookResult, data.detail || "Request failed", true);
          return;
        }
        setResult(webhookResult, data.success ? "Triggered: " + data.detail : data.detail, !data.success);
      } catch (err) {
        setResult(webhookResult, "Network error: " + err.message, true);
      }
    });
  }
})();
