const FIELD_MAP = {
  Year: "year",
  Present_Price: "present_price",
  Kms_Driven: "kms_driven",
  Owner: "owner",
};

const CATEGORY_MAP = {
  Fuel_Type: "fuel_type",
  Seller_Type: "seller_type",
  Transmission: "transmission",
};

const SAMPLE = {
  Year: 2015,
  Present_Price: 5.5,
  Kms_Driven: 30000,
  Owner: 0,
  Fuel_Type: "Petrol",
  Seller_Type: "Dealer",
  Transmission: "Manual",
};

const COLORS = {
  primary: "#4f46e5",
  accent: "#06b6d4",
  success: "#10b981",
  warning: "#f59e0b",
  danger: "#ef4444",
  purple: "#a855f7",
  pink: "#ec4899",
};
const PALETTE = [COLORS.primary, COLORS.accent, COLORS.warning, COLORS.purple, COLORS.pink, COLORS.success];

const state = { insights: null, metrics: null, prediction: null };
const charts = {};

const $ = (id) => document.getElementById(id);
const pretty = (text) => text.replace(/_/g, " ");

function alpha(hex, a) {
  const n = parseInt(hex.slice(1), 16);
  return `rgba(${(n >> 16) & 255}, ${(n >> 8) & 255}, ${n & 255}, ${a})`;
}

async function api(path, options = {}) {
  const response = await fetch(path, options);
  let data = {};
  try {
    data = await response.json();
  } catch (_) {
    data = {};
  }
  if (!response.ok) {
    const error = new Error(data.error || `Request failed (${response.status})`);
    error.details = data.details || null;
    throw error;
  }
  return data;
}

function toast(message, type = "error") {
  const el = $("toast");
  el.textContent = message;
  el.className = `toast show ${type}`;
  clearTimeout(toast.timer);
  toast.timer = setTimeout(() => el.classList.remove("show"), 4000);
}

function countUp(el, target, decimals = 0) {
  const duration = 900;
  const start = performance.now();
  const step = (now) => {
    const progress = Math.min((now - start) / duration, 1);
    const eased = 1 - Math.pow(1 - progress, 3);
    el.textContent = (target * eased).toFixed(decimals);
    if (progress < 1) requestAnimationFrame(step);
  };
  requestAnimationFrame(step);
}

function applyChartDefaults() {
  if (!window.Chart) return;
  const style = getComputedStyle(document.documentElement);
  Chart.defaults.color = style.getPropertyValue("--muted").trim();
  Chart.defaults.borderColor = style.getPropertyValue("--border").trim();
}

function makeChart(key, canvasId, config) {
  if (!window.Chart) return;
  if (charts[key]) charts[key].destroy();
  charts[key] = new Chart($(canvasId), config);
}

function baseOptions(extra = {}) {
  return {
    responsive: true,
    maintainAspectRatio: false,
    plugins: { legend: { display: false } },
    ...extra,
  };
}

function axisTitle(text) {
  return { display: true, text };
}

function drawInsights() {
  const d = state.insights;
  if (!d) return;

  makeChart("hist", "hist-chart", {
    type: "bar",
    data: {
      labels: d.histogram.labels,
      datasets: [{
        label: "Cars",
        data: d.histogram.counts,
        backgroundColor: alpha(COLORS.primary, 0.8),
        borderRadius: 6,
      }],
    },
    options: baseOptions({
      scales: {
        x: { title: axisTitle("Selling price (L)") },
        y: { title: axisTitle("Number of cars") },
      },
    }),
  });

  makeChart("scatter", "scatter-chart", {
    type: "scatter",
    data: {
      datasets: [{
        label: "Cars",
        data: d.scatter,
        backgroundColor: alpha(COLORS.accent, 0.65),
        pointRadius: 4,
      }],
    },
    options: baseOptions({
      scales: {
        x: { title: axisTitle("Showroom price (L)") },
        y: { title: axisTitle("Selling price (L)") },
      },
    }),
  });

  makeChart("fuel", "fuel-chart", {
    type: "bar",
    data: {
      labels: d.by_fuel.labels,
      datasets: [{
        label: "Average price",
        data: d.by_fuel.avg_price,
        backgroundColor: d.by_fuel.labels.map((_, i) => PALETTE[i % PALETTE.length]),
        borderRadius: 8,
      }],
    },
    options: baseOptions({
      scales: { y: { title: axisTitle("Average selling price (L)") } },
    }),
  });

  makeChart("seller", "seller-chart", {
    type: "doughnut",
    data: {
      labels: d.by_seller.labels,
      datasets: [{
        data: d.by_seller.count,
        backgroundColor: [COLORS.primary, COLORS.accent],
        borderWidth: 0,
      }],
    },
    options: baseOptions({
      cutout: "65%",
      plugins: { legend: { display: true, position: "bottom" } },
    }),
  });

  makeChart("yearly", "yearly-chart", {
    type: "line",
    data: {
      labels: d.yearly.labels,
      datasets: [{
        label: "Average price",
        data: d.yearly.avg_price,
        borderColor: COLORS.primary,
        backgroundColor: alpha(COLORS.primary, 0.15),
        fill: true,
        tension: 0.35,
        pointRadius: 3,
      }],
    },
    options: baseOptions({
      scales: {
        x: { title: axisTitle("Manufacturing year") },
        y: { title: axisTitle("Average selling price (L)") },
      },
    }),
  });

  drawCorrelation(d.correlation);
}

function correlationColor(value) {
  const strength = Math.min(Math.abs(value), 1);
  const base = value >= 0 ? "79, 70, 229" : "239, 68, 68";
  return `rgba(${base}, ${0.12 + strength * 0.7})`;
}

function drawCorrelation(correlation) {
  const labels = correlation.labels;
  const grid = $("corr-grid");
  grid.style.gridTemplateColumns = `repeat(${labels.length + 1}, minmax(0, 1fr))`;

  let html = `<div class="corr-cell corr-head"></div>`;
  html += labels.map((label) => `<div class="corr-cell corr-head">${pretty(label)}</div>`).join("");

  correlation.matrix.forEach((row, i) => {
    html += `<div class="corr-cell corr-head">${pretty(labels[i])}</div>`;
    row.forEach((value) => {
      const textColor = Math.abs(value) > 0.55 ? "#fff" : "var(--text)";
      html += `<div class="corr-cell" style="background:${correlationColor(value)}; color:${textColor}">${value.toFixed(2)}</div>`;
    });
  });

  grid.innerHTML = html;
}

function drawModels() {
  const m = state.metrics;
  if (!m) return;

  makeChart("models", "models-chart", {
    type: "bar",
    data: {
      labels: m.results.map((r) => r.Model),
      datasets: [
        {
          label: "R² (test)",
          data: m.results.map((r) => r["R2 Score"]),
          backgroundColor: alpha(COLORS.primary, 0.85),
          borderRadius: 6,
        },
        {
          label: "CV R² (train)",
          data: m.results.map((r) => r["CV R2 (train)"]),
          backgroundColor: alpha(COLORS.accent, 0.85),
          borderRadius: 6,
        },
      ],
    },
    options: baseOptions({
      plugins: { legend: { display: true, position: "bottom" } },
      scales: { y: { beginAtZero: true, max: 1, title: axisTitle("R² score") } },
    }),
  });
}

function drawPrediction() {
  const p = state.prediction;
  if (!p) return;

  const names = Object.keys(p.comparison);

  makeChart("comparison", "comparison-chart", {
    type: "bar",
    data: {
      labels: names,
      datasets: [{
        label: "Predicted price (L)",
        data: names.map((name) => p.comparison[name]),
        backgroundColor: names.map((name) =>
          name === p.model ? COLORS.success : alpha(COLORS.primary, 0.45)
        ),
        borderRadius: 6,
      }],
    },
    options: baseOptions({
      indexAxis: "y",
      scales: { x: { beginAtZero: true, title: axisTitle("Price (L)") } },
    }),
  });

  makeChart("curve", "curve-chart", {
    type: "line",
    data: {
      labels: p.curve.labels.map((age) => `${age} yr`),
      datasets: [{
        label: "Estimated price (L)",
        data: p.curve.values,
        borderColor: COLORS.pink,
        backgroundColor: alpha(COLORS.pink, 0.15),
        fill: true,
        tension: 0.35,
        pointRadius: 3,
      }],
    },
    options: baseOptions({
      scales: {
        x: { title: axisTitle("Car age") },
        y: { title: axisTitle("Price (L)") },
      },
    }),
  });
}

function setTheme(theme) {
  document.documentElement.dataset.theme = theme;
  localStorage.setItem("theme", theme);
  $("theme-toggle").textContent = theme === "dark" ? "☀️" : "🌙";
  applyChartDefaults();
  drawInsights();
  drawModels();
  drawPrediction();
}

function fillForm(values) {
  for (const [field, id] of Object.entries(FIELD_MAP)) $(id).value = values[field];
  for (const [field, id] of Object.entries(CATEGORY_MAP)) $(id).value = values[field];
}

function readForm() {
  const payload = {};
  for (const [field, id] of Object.entries({ ...FIELD_MAP, ...CATEGORY_MAP })) {
    payload[field] = $(id).value;
  }
  return payload;
}

async function loadOptions() {
  try {
    const data = await api("/api/options");

    for (const [field, id] of Object.entries(FIELD_MAP)) {
      const range = data.numeric_ranges[field];
      $(id).min = range.min;
      $(id).max = range.max;
    }

    for (const [field, id] of Object.entries(CATEGORY_MAP)) {
      $(id).innerHTML = data.categories[field]
        .map((option) => `<option value="${option}">${option}</option>`)
        .join("");
    }
  } catch (err) {
    toast(`Could not load form options: ${err.message}`);
  }
}

async function loadInsights() {
  try {
    state.insights = await api("/api/insights");
  } catch (err) {
    toast(`Insights unavailable: ${err.message}`);
    return;
  }

  const s = state.insights.summary;
  countUp(document.querySelector('[data-stat="rows"]'), s.rows);
  countUp(document.querySelector('[data-stat="avg"]'), s.avg_price, 2);
  countUp(document.querySelector('[data-stat="max"]'), s.max_price, 2);
  drawInsights();
}

async function loadMetrics() {
  try {
    state.metrics = await api("/api/metrics");
  } catch (err) {
    $("metrics-summary").textContent = `Metrics unavailable: ${err.message}`;
    return;
  }

  const m = state.metrics;
  $("metrics-summary").textContent =
    `Trained on ${m.train_rows} rows and tested on ${m.test_rows} rows. Best model: ${m.best_model}.`;
  countUp(document.querySelector('[data-stat="models"]'), m.results.length);

  const tbody = $("metrics-table").querySelector("tbody");
  tbody.innerHTML = m.results.map((row) => `
    <tr class="${row.Model === m.best_model ? "best" : ""}">
      <td>${row.Model}</td>
      <td>${row.MAE.toFixed(3)}</td>
      <td>${row.MSE.toFixed(3)}</td>
      <td>${row.RMSE.toFixed(3)}</td>
      <td>${row["R2 Score"].toFixed(3)}</td>
      <td>${row["CV R2 (train)"].toFixed(3)}</td>
    </tr>`).join("");
  $("metrics-table").hidden = false;

  drawModels();
}

function showResult() {
  const p = state.prediction;
  $("result-empty").hidden = true;
  $("result-content").hidden = false;
  $("best-badge").textContent = `Best model: ${p.model}`;
  countUp($("price-value"), p.predicted_price_lakhs, 2);

  const avg = state.insights && state.insights.summary.avg_price;
  if (avg) {
    const diff = ((p.predicted_price_lakhs - avg) / avg) * 100;
    $("price-context").textContent =
      `${Math.abs(diff).toFixed(0)}% ${diff >= 0 ? "above" : "below"} the dataset average of ${avg.toFixed(2)} L`;
  } else {
    $("price-context").textContent = "";
  }

  drawPrediction();
}

async function onPredict(event) {
  event.preventDefault();
  document.querySelectorAll("input.invalid, select.invalid").forEach((el) => el.classList.remove("invalid"));

  const button = $("submit-btn");
  button.disabled = true;
  button.textContent = "Predicting…";
  $("result-card").classList.add("loading");

  try {
    state.prediction = await api("/api/predict", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(readForm()),
    });
    showResult();
    toast("Prediction ready", "success");
  } catch (err) {
    if (err.details) {
      for (const key of Object.keys(err.details)) {
        const id = FIELD_MAP[key] || CATEGORY_MAP[key];
        if (id) $(id).classList.add("invalid");
      }
      toast("Please check the highlighted fields.");
    } else {
      toast(err.message);
    }
  } finally {
    button.disabled = false;
    button.textContent = "Predict price";
    $("result-card").classList.remove("loading");
  }
}

document.addEventListener("DOMContentLoaded", () => {
  const saved = localStorage.getItem("theme");
  const preferDark = window.matchMedia("(prefers-color-scheme: dark)").matches;
  setTheme(saved || (preferDark ? "dark" : "light"));

  $("theme-toggle").addEventListener("click", () => {
    setTheme(document.documentElement.dataset.theme === "dark" ? "light" : "dark");
  });

  $("predict-form").addEventListener("submit", onPredict);

  $("sample-btn").addEventListener("click", () => {
    fillForm(SAMPLE);
    $("predict-form").requestSubmit();
  });

  document.querySelectorAll("#predict-form input, #predict-form select").forEach((el) => {
    el.addEventListener("input", () => el.classList.remove("invalid"));
  });

  if (!window.Chart) {
    toast("Charts could not load. Check your internet connection.");
  }

  loadOptions();
  loadInsights();
  loadMetrics();
});
