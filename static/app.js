const form = document.getElementById("intake-form");
const button = document.getElementById("submit-btn");
const errorBox = document.getElementById("error");
const result = document.getElementById("result");

const LINE_LABELS = {
  panel_repair: "Panel repair",
  wheel_repair: "Wheel repair (Ace Alloys)",
  both: "Panel + wheel",
  unclear: "Unclear",
};

function escapeHtml(text) {
  const div = document.createElement("div");
  div.textContent = text ?? "";
  return div.innerHTML;
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  errorBox.textContent = "";
  button.disabled = true;
  button.textContent = "Agent is reading…";

  try {
    const response = await fetch("/api/intake", {
      method: "POST",
      body: new FormData(form),
    });
    const data = await response.json();
    if (!response.ok) {
      throw new Error(typeof data.detail === "string" ? data.detail : "Please check the form and try again.");
    }
showJobCard(data.card, data.id);
  } catch (err) {
    errorBox.textContent = err.message;
  } finally {
    button.disabled = false;
    button.textContent = "Create job card";
  }
});

function showJobCard(card, id)  {
  const v = card.vehicle;
  const vehicle = [v.year, v.make, v.model].filter(Boolean).join(" ") || "Vehicle not identified";

  const damageRows = card.damage.map((d) => `
    <tr><td>${escapeHtml(d.area)}</td><td>${escapeHtml(d.type)}</td><td>${escapeHtml(d.severity)}</td></tr>
  `).join("");

  const missing = card.missing_info.map((m) => `<li>${escapeHtml(m)}</li>`).join("");

  result.innerHTML = `
    <div class="card-head">
      <h2>Job #${id} · ${escapeHtml(vehicle)}</h2>  
      <span class="badge ${card.service_line}">${LINE_LABELS[card.service_line]}</span>
      <span class="badge urgency-${card.urgency}">${card.urgency} urgency</span>
    </div>
    <p>${escapeHtml(card.summary)}</p>
    <p><strong>Rego:</strong> ${escapeHtml(v.rego || "not given")}</p>

    <h3>Damage</h3>
    ${card.damage.length
      ? `<table><tr><th>Area</th><th>Type</th><th>Severity</th></tr>${damageRows}</table>`
      : `<p class="muted">None identified.</p>`}

    ${missing ? `<h3>Missing before quoting</h3><ul class="missing">${missing}</ul>` : ""}

    <h3>Draft reply (check before sending)</h3>
    <textarea id="reply" rows="8">${escapeHtml(card.customer_reply)}</textarea>
    <button type="button" id="copy-btn">Copy reply</button>
  `;

  document.getElementById("copy-btn").addEventListener("click", async () => {
    await navigator.clipboard.writeText(document.getElementById("reply").value);
    document.getElementById("copy-btn").textContent = "Copied!";
  });
}