const API_URL = "/v1/sentiment";
const commentInput = document.getElementById("commentInput");
const analyzeButton = document.getElementById("analyzeButton");
const loadSampleButton = document.getElementById("loadSampleButton");
const resultList = document.getElementById("resultList");
const statusPill = document.getElementById("statusPill");
const resultMeta = document.getElementById("resultMeta");

const SAMPLE_COMMENTS = [
  "Absolutely love this update, the new dashboard is a game changer!",
  "Worst customer support I've ever dealt with. Three days and no reply.",
  "Yeah right, this release is \"perfect\".",
];

function setStatus(text, variant = "idle") {
  statusPill.textContent = text;
  statusPill.dataset.variant = variant;
}

function getLabelClass(label) {
  if (label === "negative") {
    return "label-negative";
  }

  if (label === "positive") {
    return "label-positive";
  }

  return "label-neutral";
}

function renderResults(data, comments) {
  const results = Array.isArray(data?.results) ? data.results : [];

  resultMeta.textContent = `${results.length} comment${results.length === 1 ? "" : "s"} analyzed`;
  resultList.innerHTML = "";

  if (!results.length) {
    resultList.innerHTML = '<div class="empty-state">No results were returned.</div>';
    return;
  }

  results.forEach((item, index) => {
    const card = document.createElement("article");
    card.className = "card";

    const comment = comments[index] ?? "";
    const label = String(item.label ?? "neutral");

    card.innerHTML = `
      <div class="card-top">
        <div>
          <p class="comment">${escapeHtml(comment)}</p>
          <strong class="${getLabelClass(label)}">${label}</strong>
        </div>
        <span class="pill">#${item.index ?? index}</span>
      </div>
      <div class="meta-grid">
        <div class="metric"><span>Sentiment score</span><strong>${formatNumber(item.sentiment_score)}</strong></div>
        <div class="metric"><span>Positivity</span><strong>${formatNumber(item.positivity)}</strong></div>
        <div class="metric"><span>Positive</span><strong>${formatNumber(item.positive)}</strong></div>
        <div class="metric"><span>Negative</span><strong>${formatNumber(item.negative)}</strong></div>
      </div>
    `;

    resultList.appendChild(card);
  });
}

function formatNumber(value) {
  const numeric = Number(value);
  if (Number.isNaN(numeric)) {
    return "0.0000";
  }

  return numeric.toFixed(4);
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

function parseComments(value) {
  return value
    .split(/\r?\n/)
    .map((line) => line.trim())
    .filter(Boolean);
}

async function analyze() {
  const comments = parseComments(commentInput.value);

  if (!comments.length) {
    setStatus("Add text first", "warning");
    resultMeta.textContent = "Waiting for input";
    resultList.innerHTML = '<div class="empty-state">Enter at least one comment to analyze.</div>';
    return;
  }

  analyzeButton.disabled = true;
  setStatus("Calling API...", "loading");
  resultMeta.textContent = "Request in progress";

  try {
    const response = await fetch(API_URL, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ comments }),
    });

    const payload = await response.json();

    if (!response.ok) {
      const message = payload?.detail ?? "Request failed";
      throw new Error(message);
    }

    setStatus("Done", "success");
    renderResults(payload, comments);
  } catch (error) {
    setStatus("Failed", "error");
    resultMeta.textContent = "Request failed";
    resultList.innerHTML = `<div class="empty-state">${escapeHtml(error.message)}</div>`;
  } finally {
    analyzeButton.disabled = false;
  }
}

function loadSample() {
  commentInput.value = SAMPLE_COMMENTS.join("\n");
  setStatus("Sample loaded", "idle");
}

analyzeButton.addEventListener("click", analyze);
loadSampleButton.addEventListener("click", loadSample);

setStatus("Ready", "idle");