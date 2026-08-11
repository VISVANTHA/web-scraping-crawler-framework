(function () {
  const form = document.getElementById("crawl-form");
  const urlInput = document.getElementById("url-input");
  const statusBar = document.getElementById("status-bar");
  const errorBox = document.getElementById("error-box");
  const results = document.getElementById("results");
  const toolsStatus = document.getElementById("tools-status");
  const crawlButton = document.getElementById("crawl-button");

  function setStatus(kind, message) {
    statusBar.className = "status " + kind;
    statusBar.textContent = message;
  }

  function setError(message) {
    if (!message) {
      errorBox.classList.add("hidden");
      errorBox.textContent = "";
      return;
    }
    errorBox.classList.remove("hidden");
    errorBox.textContent = message;
  }

  async function loadTools() {
    try {
      const response = await fetch("/api/tools/status");
      const data = await response.json();
      const rows = (data.tools || [])
        .map(function (tool) {
          const ok = tool.present && tool.has_trigger;
          return (
            '<div class="tool-row"><span>' +
            tool.id +
            '</span><span class="' +
            (ok ? "tool-ok" : "tool-bad") +
            '">' +
            (ok ? "READY" : "MISSING") +
            "</span></div>"
          );
        })
        .join("");
      toolsStatus.innerHTML =
        "<div><strong>" +
        data.count +
        "/" +
        data.expected +
        "</strong> tools under quality/</div>" +
        rows;
    } catch (err) {
      toolsStatus.innerHTML =
        '<span class="tool-bad">Unable to load tool status: ' +
        String(err) +
        "</span>";
    }
  }

  form.addEventListener("submit", async function (event) {
    event.preventDefault();
    const url = (urlInput.value || "").trim();
    if (!url) {
      setError("URL is required");
      return;
    }

    setError("");
    setStatus("running", "Crawling… contacting backend");
    crawlButton.disabled = true;

    try {
      const response = await fetch("/api/crawl", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ url: url }),
      });
      const data = await response.json();
      if (!response.ok) {
        throw new Error(data.error || "Crawl request failed");
      }
      results.textContent = JSON.stringify(data, null, 2);
      setStatus("ok", "Crawl complete — structured result displayed");
    } catch (err) {
      setStatus("error", "Crawl failed");
      setError(String(err.message || err));
    } finally {
      crawlButton.disabled = false;
    }
  });

  loadTools();
})();
