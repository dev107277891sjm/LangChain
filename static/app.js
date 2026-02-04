(function () {
  const topicInput = document.getElementById("topic");
  const questionInput = document.getElementById("question");
  const btnPrompt = document.getElementById("btn-prompt");
  const promptResult = document.getElementById("prompt-result");
  const btnRag = document.getElementById("btn-rag");
  const ragResult = document.getElementById("rag-result");

  function setResult(el, text, isError) {
    el.textContent = text || "";
    el.classList.remove("loading", "error");
    if (isError) el.classList.add("error");
  }

  function setLoading(el) {
    el.textContent = "Loading…";
    el.classList.add("loading");
    el.classList.remove("error");
  }

  btnPrompt.addEventListener("click", async function () {
    const topic = (topicInput.value || "").trim();
    if (!topic) {
      setResult(promptResult, "Enter a topic.", true);
      return;
    }
    setLoading(promptResult);
    try {
      const res = await fetch("/api/prompt", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ topic }),
      });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) {
        setResult(promptResult, data.detail || "Request failed", true);
        return;
      }
      setResult(promptResult, data.answer || "");
    } catch (err) {
      setResult(promptResult, "Network error: " + err.message, true);
    }
  });

  btnRag.addEventListener("click", async function () {
    const question = (questionInput.value || "").trim();
    if (!question) {
      setResult(ragResult, "Enter a question.", true);
      return;
    }
    setLoading(ragResult);
    try {
      const res = await fetch("/api/rag", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question }),
      });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) {
        setResult(ragResult, data.detail || "Request failed", true);
        return;
      }
      setResult(ragResult, data.answer || "");
    } catch (err) {
      setResult(ragResult, "Network error: " + err.message, true);
    }
  });
})();
