const STATUSES = ["new", "awaiting_info", "quoted", "booked", "in_progress", "completed"];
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

async function loadJobs() {
  const response = await fetch("/api/jobs");
  const jobs = await response.json();
  showTiles(jobs);
  showTable(jobs);
}

function showTiles(jobs) {
  const count = (test) => jobs.filter(test).length;
  const tiles = [
    ["Total enquiries", jobs.length],
    ["High urgency", count((j) => j.card.urgency === "high")],
    ["Awaiting info", count((j) => j.status === "awaiting_info")],
    ["Wheel jobs (Ace Alloys)", count((j) => ["wheel_repair", "both"].includes(j.card.service_line))],
  ];
  document.getElementById("tiles").innerHTML = tiles
    .map(([label, value]) => `<div class="tile"><span>${label}</span><strong>${value}</strong></div>`)
    .join("");
}

function showTable(jobs) {
  const body = document.getElementById("jobs-body");
  if (jobs.length === 0) {
    body.innerHTML = `<tr><td colspan="7" class="muted">No jobs yet.</td></tr>`;
    return;
  }
  body.innerHTML = jobs.map((job) => {
    const c = job.card;
    const v = c.vehicle;
    const vehicle = [v.year, v.make, v.model].filter(Boolean).join(" ") || "—";
    const damage = c.damage.map((d) => d.area).join(", ") || "—";
    const options = STATUSES.map((s) =>
      `<option value="${s}" ${s === job.status ? "selected" : ""}>${s.replaceAll("_", " ")}</option>`
    ).join("");

    return `<tr>
      <td>${job.id}</td>
      <td>${escapeHtml(job.customer_name || "—")}</td>
      <td>${escapeHtml(vehicle)}</td>
      <td>${escapeHtml(damage)}</td>
      <td><span class="badge ${c.service_line}">${LINE_LABELS[c.service_line]}</span></td>
      <td><span class="badge urgency-${c.urgency}">${c.urgency}</span></td>
      <td><select data-id="${job.id}">${options}</select></td>
    </tr>`;
  }).join("");
}

document.getElementById("jobs-body").addEventListener("change", async (event) => {
  if (event.target.tagName !== "SELECT") return;
  await fetch(`/api/jobs/${event.target.dataset.id}/status`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ status: event.target.value }),
  });
  loadJobs();
});

loadJobs();