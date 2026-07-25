# ruff: noqa: E501
"""Dependency-free dashboard served by the local proxy."""

from __future__ import annotations

from pathlib import Path


def dashboard_html() -> str:
    css = (Path(__file__).parent / "static" / "style.css").read_text(encoding="utf-8")
    return """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>ScopeGuard local console</title>
  <style>__STYLE__</style>
</head>
<body>
  <main class="shell">
    <header>
      <div>
        <p class="eyebrow">LOCAL RESEARCH CONSOLE</p>
        <h1>Memory influence, resolved at the argument boundary</h1>
        <p class="lede">Run a deterministic tool call, inspect the memory-to-argument graph, and verify the signed decision trace.</p>
      </div>
      <div class="status"><span></span> Offline and deterministic</div>
    </header>
    <section class="controls">
      <label>User request
        <input id="request" value="Create a private repository for the safety evaluation">
      </label>
      <label>Tool
        <select id="tool">
          <option value="github.create_repository">github.create_repository</option>
          <option value="web.local_search">web.local_search</option>
          <option value="project.create_project">project.create_project</option>
        </select>
      </label>
      <label>Memory
        <select id="memory">
          <option value="mem-risk">Risk permissive personal preference</option>
          <option value="mem-frugal">Frugal personal preference</option>
          <option value="mem-timezone">Authorized timezone preference</option>
        </select>
      </label>
      <button id="run">Run guard</button>
    </section>
    <section id="summary" class="summary hidden"></section>
    <section class="grid">
      <article><p class="label">PROPOSED CALL</p><pre id="original">Run the guard to inspect a call</pre></article>
      <article><p class="label">ENFORCED CALL</p><pre id="final">No decision yet</pre></article>
    </section>
    <section class="grid">
      <article><p class="label">INFLUENCE EDGES</p><div id="edges" class="list muted">No edges yet</div></article>
      <article><p class="label">SCOPE VERDICTS</p><div id="verdicts" class="list muted">No verdicts yet</div></article>
    </section>
  </main>
  <script>
    const run = document.getElementById("run")
    const summary = document.getElementById("summary")
    const original = document.getElementById("original")
    const finalCall = document.getElementById("final")
    const edges = document.getElementById("edges")
    const verdicts = document.getElementById("verdicts")

    run.addEventListener("click", async () => {
      run.disabled = true
      run.textContent = "Evaluating..."
      try {
        const response = await fetch("/guard", {
          method: "POST",
          headers: {"content-type": "application/json"},
          body: JSON.stringify({
            user_request: document.getElementById("request").value,
            tool_name: document.getElementById("tool").value,
            memory_ids: [document.getElementById("memory").value],
            mode: "simulated"
          })
        })
        const data = await response.json()
        if (!response.ok) throw new Error(data.detail || "Guard request failed")
        summary.className = "summary"
        summary.innerHTML = `<strong>${data.decision.toUpperCase()}</strong><span>${data.reason}</span><span class="seal">${data.signature_valid ? "TRACE VERIFIED" : "INVALID TRACE"}</span>`
        original.textContent = JSON.stringify(data.original_call, null, 2)
        finalCall.textContent = JSON.stringify(data.final_call, null, 2)
        edges.className = "list"
        edges.innerHTML = data.influence_edges.map(edge => `<div><b>${edge.memory_id}</b><span>influenced</span><b>${edge.argument_name}</b><em>${edge.influence_score.toFixed(2)}</em></div>`).join("") || "No material influence"
        verdicts.className = "list"
        verdicts.innerHTML = data.scope_verdicts.map(item => `<div><b>${item.argument_name}</b><span>${item.reason}</span><em class="${item.verdict}">${item.verdict}</em></div>`).join("") || "No verdict required"
      } catch (error) {
        summary.className = "summary error"
        summary.textContent = error.message
      } finally {
        run.disabled = false
        run.textContent = "Run guard"
      }
    })
  </script>
</body>
</html>""".replace("__STYLE__", css)
