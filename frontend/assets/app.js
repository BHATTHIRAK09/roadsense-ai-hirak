const state = { reports: [], map: null, markers: null, tileLayer: null, mapBounds: [], selectedFile: null };

const $ = (selector) => document.querySelector(selector);
const escapeHtml = (value) => String(value ?? "").replace(/[&<>'"]/g, (char) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", "'": "&#39;", '"': "&quot;" })[char]);

function toast(message, error = false) {
  const element = $("#toast");
  element.textContent = message;
  element.style.background = error ? "#9e2f24" : "#071b2e";
  element.classList.add("show");
  clearTimeout(toast.timer);
  toast.timer = setTimeout(() => element.classList.remove("show"), 3600);
}

async function api(path, options = {}) {
  const response = await fetch(path, options);
  if (!response.ok) {
    let message = `Request failed (${response.status})`;
    try { message = (await response.json()).detail || message; } catch (_) {}
    throw new Error(message);
  }
  const contentType = response.headers.get("content-type") || "";
  return contentType.includes("application/json") ? response.json() : response;
}

async function loadHealth() {
  try {
    const health = await api("/api/health");
    $("#model-mode").textContent = health.yolo_model_available ? "Custom YOLO model active" : "OpenCV safe-demo mode active";
    $("#model-description").textContent = health.yolo_model_available ? "models/best.pt loaded successfully" : "Add best.pt later for trained pothole detection";
  } catch (_) {
    $("#model-mode").textContent = "Analysis server unavailable";
    $("#model-description").textContent = "Start the FastAPI server and refresh";
  }
}

async function refreshDashboard() {
  const filter = $("#status-filter")?.value || "All";
  const query = filter === "All" ? "" : `?status=${encodeURIComponent(filter)}`;
  try {
    const [stats, reports] = await Promise.all([api("/api/stats"), api(`/api/reports${query}`)]);
    state.reports = reports;
    $("#stat-total").textContent = stats.total;
    $("#stat-urgent").textContent = stats.urgent;
    $("#stat-progress").textContent = stats.in_progress;
    $("#stat-repaired").textContent = stats.repaired;
    renderReports(reports);
    renderMap(reports);
  } catch (error) {
    $("#report-body").innerHTML = `<tr><td colspan="6" class="loading-row">${escapeHtml(error.message)}</td></tr>`;
    toast(error.message, true);
  }
}

function priorityClass(label) {
  return String(label || "Low").toLowerCase().replaceAll(" ", "-");
}

function renderReports(reports) {
  const body = $("#report-body");
  if (!reports.length) {
    body.innerHTML = '<tr><td colspan="6" class="loading-row">No reports found for this filter.</td></tr>';
    return;
  }
  body.innerHTML = reports.map((report) => `
    <tr>
      <td><div class="priority-cell"><span class="priority-number ${priorityClass(report.priority_label)}">${Math.round(report.priority_score)}</span><span><strong>${escapeHtml(report.priority_label)}</strong><small>repair score</small></span></div></td>
      <td><strong>${escapeHtml(report.road_name)}</strong><small>${escapeHtml(report.id)}</small></td>
      <td><strong>${escapeHtml(report.severity_label)} · ${Number(report.severity_score).toFixed(1)}</strong><small>${Number(report.damage_area_percent).toFixed(2)}% image area</small></td>
      <td><strong>${report.traffic_density}/10</strong><small>density input</small></td>
      <td><strong>${report.detection_count}</strong><small>${report.pothole_count} pothole · ${report.crack_count} crack</small></td>
      <td>
        <select class="status-select" data-report-id="${escapeHtml(report.id)}" aria-label="Update ${escapeHtml(report.road_name)} status">
          ${["Pending", "In Progress", "Repaired"].map((status) => `<option ${report.status === status ? "selected" : ""}>${status}</option>`).join("")}
        </select>
      </td>
    </tr>
  `).join("");

  document.querySelectorAll(".status-select").forEach((select) => {
    select.addEventListener("change", async () => {
      select.disabled = true;
      try {
        await api(`/api/reports/${encodeURIComponent(select.dataset.reportId)}/status`, {
          method: "PATCH",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ status: select.value }),
        });
        toast(`Repair status updated to ${select.value}.`);
        await refreshDashboard();
      } catch (error) {
        toast(error.message, true);
      } finally { select.disabled = false; }
    });
  });
}

function initMap() {
  if (!window.L) {
    $("#map-fallback").hidden = false;
    return;
  }
  state.map = L.map("map", { scrollWheelZoom: false, zoomControl: true }).setView([23.0225, 72.5714], 11);
  let tileErrors = 0;
  state.tileLayer = L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
    maxZoom: 19,
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>',
    keepBuffer: 4,
    updateWhenIdle: false,
  });
  state.tileLayer.on("tileerror", () => {
    tileErrors += 1;
    if (tileErrors > 12) $("#map-fallback").hidden = false;
  });
  state.tileLayer.on("tileload", () => {
    tileErrors = 0;
    $("#map-fallback").hidden = true;
  });
  state.tileLayer.addTo(state.map);
  state.markers = L.layerGroup().addTo(state.map);

  const mapShell = document.querySelector(".map-shell");
  let lastSize = "";
  if (window.ResizeObserver && mapShell) {
    new ResizeObserver((entries) => {
      const box = entries[0]?.contentRect;
      const size = box ? `${Math.round(box.width)}x${Math.round(box.height)}` : "";
      if (size && size !== lastSize) {
        lastSize = size;
        refreshMap(false);
      }
    }).observe(mapShell);
  }

  const mapSection = document.querySelector("#map-section");
  if (window.IntersectionObserver && mapSection) {
    new IntersectionObserver((entries) => {
      if (entries.some((entry) => entry.isIntersecting)) refreshMap(false);
    }, { threshold: 0.05 }).observe(mapSection);
  }

  window.addEventListener("resize", () => refreshMap(false));
  [80, 350, 900, 1800].forEach((delay) => setTimeout(() => refreshMap(false), delay));
}

function refreshMap(refit = true) {
  if (!state.map) return;
  requestAnimationFrame(() => {
    state.map.invalidateSize({ animate: false, pan: false });
    if (refit && state.mapBounds.length) {
      state.map.fitBounds(state.mapBounds, { padding: [48, 48], maxZoom: 13, animate: false });
    }
    state.tileLayer?.redraw();
  });
}

function markerColor(label) {
  return ({ Urgent: "#e44d3a", High: "#ef8c43", Medium: "#dba83f", Low: "#35b77a" })[label] || "#35b77a";
}

function renderMap(reports) {
  if (!state.map || !state.markers) return;
  state.markers.clearLayers();
  const bounds = [];
  reports.forEach((report) => {
    const icon = L.divIcon({ className: "", html: `<div class="custom-marker" style="background:${markerColor(report.priority_label)}"><span></span></div>`, iconSize: [29, 39], iconAnchor: [14, 37] });
    const marker = L.marker([report.latitude, report.longitude], { icon }).addTo(state.markers);
    marker.bindPopup(`<div class="popup-card"><strong>${escapeHtml(report.road_name)}</strong><p>${escapeHtml(report.severity_label)} damage · ${report.detection_count} detection(s)</p><div class="popup-meta"><span class="popup-priority">Priority ${Number(report.priority_score).toFixed(1)}</span><span>${escapeHtml(report.status)}</span></div></div>`);
    bounds.push([report.latitude, report.longitude]);
  });
  state.mapBounds = bounds;
  refreshMap(true);
  setTimeout(() => refreshMap(false), 300);
}

function setupUpload() {
  const dropZone = $("#drop-zone");
  const input = $("#image-input");
  const preview = $("#image-preview");
  const dropCopy = $("#drop-copy");
  const remove = $("#remove-image");

  const choose = () => input.click();
  dropZone.addEventListener("click", (event) => { if (event.target !== remove) choose(); });
  dropZone.addEventListener("keydown", (event) => { if (event.key === "Enter" || event.key === " ") choose(); });
  ["dragenter", "dragover"].forEach((name) => dropZone.addEventListener(name, (event) => { event.preventDefault(); dropZone.classList.add("dragging"); }));
  ["dragleave", "drop"].forEach((name) => dropZone.addEventListener(name, (event) => { event.preventDefault(); dropZone.classList.remove("dragging"); }));
  dropZone.addEventListener("drop", (event) => setFile(event.dataTransfer.files[0]));
  input.addEventListener("change", () => setFile(input.files[0]));
  remove.addEventListener("click", (event) => { event.stopPropagation(); resetFile(); });

  function setFile(file) {
    if (!file) return;
    if (!["image/jpeg", "image/png", "image/webp"].includes(file.type)) return toast("Please select a JPG, PNG, or WEBP road image.", true);
    if (file.size > 12 * 1024 * 1024) return toast("Image must be smaller than 12 MB.", true);
    state.selectedFile = file;
    input.files = makeFileList(file);
    preview.src = URL.createObjectURL(file);
    preview.hidden = false; dropCopy.hidden = true; remove.hidden = false;
  }

  function makeFileList(file) {
    const transfer = new DataTransfer(); transfer.items.add(file); return transfer.files;
  }

  function resetFile() {
    state.selectedFile = null; input.value = ""; preview.src = ""; preview.hidden = true; dropCopy.hidden = false; remove.hidden = true;
  }
}

function setupLocation() {
  $("#use-location").addEventListener("click", () => {
    if (!navigator.geolocation) return toast("Geolocation is not supported in this browser.", true);
    const button = $("#use-location"); button.disabled = true; button.textContent = "Locating…";
    navigator.geolocation.getCurrentPosition(
      (position) => {
        $("#latitude").value = position.coords.latitude.toFixed(6);
        $("#longitude").value = position.coords.longitude.toFixed(6);
        button.innerHTML = "⌖ <span>Location added</span>"; button.disabled = false; toast("Current location added.");
      },
      () => { button.innerHTML = "⌖ <span>Use my location</span>"; button.disabled = false; toast("Location permission was not available. Enter coordinates manually.", true); },
      { enableHighAccuracy: true, timeout: 8000 },
    );
  });
}

function setupAnalysis() {
  $("#analysis-form").addEventListener("submit", async (event) => {
    event.preventDefault();
    if (!state.selectedFile) return toast("First select a road image.", true);
    const button = $("#analyze-button");
    button.disabled = true; button.querySelector(".button-label").textContent = "Analyzing road damage…"; button.querySelector(".loader").hidden = false;
    const formData = new FormData(event.currentTarget);
    formData.set("image", state.selectedFile);
    try {
      const result = await api("/api/analyze", { method: "POST", body: formData });
      showResult(result);
      await refreshDashboard();
      toast(`Analysis complete: ${result.detection_count} damage candidate(s) found.`);
    } catch (error) {
      toast(error.message, true);
    } finally {
      button.disabled = false; button.querySelector(".button-label").textContent = "Run AI analysis"; button.querySelector(".loader").hidden = true;
    }
  });

  $("#close-result").addEventListener("click", () => { $("#result-section").hidden = true; });
}

function showResult(report) {
  $("#result-section").hidden = false;
  $("#result-image").src = `${report.analyzed_image}?v=${Date.now()}`;
  $("#result-priority").textContent = Math.round(report.priority_score);
  $("#gauge-ring").style.setProperty("--score", report.priority_score);
  $("#result-priority-label").textContent = `${report.priority_label} priority`;
  $("#result-road").textContent = report.road_name;
  $("#result-id").textContent = `${report.id} · ${report.status}`;
  $("#result-severity").textContent = `${report.severity_label} · ${Number(report.severity_score).toFixed(1)}`;
  $("#result-count").textContent = `${report.detection_count} found`;
  $("#result-area").textContent = `${Number(report.damage_area_percent).toFixed(2)}%`;
  $("#result-confidence").textContent = `${Math.round(report.confidence * 100)}%`;
  $("#result-engine").textContent = report.analyzer;
  $("#result-action").textContent = ({ Urgent: "Inspect within 24 hours", High: "Schedule this week", Medium: "Add to next maintenance cycle", Low: "Monitor and re-scan" })[report.priority_label];
  setTimeout(() => $("#result-section").scrollIntoView({ behavior: "smooth", block: "start" }), 150);
}

function setupNavigation() {
  const links = [...document.querySelectorAll("nav a")];
  const observer = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) links.forEach((link) => link.classList.toggle("active", link.getAttribute("href") === `#${entry.target.id}`));
    });
  }, { rootMargin: "-30% 0px -60%" });
  ["overview", "analyze", "map-section", "reports"].forEach((id) => { const node = document.getElementById(id); if (node) observer.observe(node); });
}

document.addEventListener("DOMContentLoaded", () => {
  initMap(); setupUpload(); setupLocation(); setupAnalysis(); setupNavigation(); loadHealth(); refreshDashboard();
  $("#status-filter").addEventListener("change", refreshDashboard);
  $("#refresh-map").addEventListener("click", () => {
    $("#map-fallback").hidden = true;
    refreshMap(true);
    toast("Map refreshed.");
  });
});
