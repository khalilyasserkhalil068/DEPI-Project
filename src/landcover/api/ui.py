"""Clean light-mode landing-page web UI for Sentinel-2 Land-Cover Classification.

Design foundation synthesized from DesignVault light-mode specs (Apple, DJI, Stripe):
- Crisp pure white canvas (#ffffff) with subtle cool-pearl atmosphere (#f6f9fc)
- Stepped near-black ink hierarchy (#1d1d1f / #595959 / #8c8c8c)
- Single confident engineering blue accent (#0066cc -> #0071e3)
- Focused landing-page experience: upload a Sentinel-2 GeoTIFF -> see predicted land cover
"""

INDEX_HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Sentinel-2 Land-Cover Classification</title>
  <style>
    :root {
      /* Apple / DJI / Stripe light-mode tokens */
      --canvas: #ffffff;
      --canvas-soft: #f6f9fc;
      --surface-subtle: #f5f5f7;
      --ink: #1d1d1f;
      --ink-secondary: #595959;
      --ink-tertiary: #8c8c8c;
      --hairline: #e5e7eb;
      --hairline-soft: #f0f0f0;
      --primary: #0066cc;
      --primary-hover: #0071e3;
      --primary-tint: #eef5ff;
      --primary-border: #bfdbfe;
      --success: #16a34a;
      --success-bg: #f0fdf4;
      --warn: #b45309;
      --warn-bg: #fffbeb;
      --warn-border: #fde68a;
      --danger: #dc2626;
      --danger-bg: #fef2f2;
      --danger-border: #fecaca;
      --shadow-card: 0 22px 50px -16px rgba(13, 37, 61, 0.10), 0 4px 16px -4px rgba(13, 37, 61, 0.05);
      --font-sans: "Segoe UI Variable", -apple-system, BlinkMacSystemFont, "SF Pro Display", "Segoe UI", Roboto, sans-serif;
    }

    * { box-sizing: border-box; margin: 0; padding: 0; }

    body {
      font-family: var(--font-sans);
      background-color: var(--canvas);
      background-image:
        radial-gradient(ellipse 75% 45% at 50% 0%, rgba(0, 102, 204, 0.06), transparent 70%),
        linear-gradient(180deg, var(--canvas-soft) 0%, var(--canvas) 420px);
      color: var(--ink);
      min-height: 100vh;
      display: flex;
      flex-direction: column;
      line-height: 1.5;
      -webkit-font-smoothing: antialiased;
    }

    /* Clean Minimal Top Navigation */
    header {
      width: 100%;
      background: rgba(255, 255, 255, 0.85);
      backdrop-filter: blur(12px);
      -webkit-backdrop-filter: blur(12px);
      border-bottom: 1px solid var(--hairline-soft);
      position: sticky;
      top: 0;
      z-index: 20;
    }
    .nav-inner {
      max-width: 980px;
      height: 64px;
      margin: 0 auto;
      padding: 0 1.5rem;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 1rem;
    }
    .brand {
      display: inline-flex;
      align-items: center;
      gap: 0.65rem;
      text-decoration: none;
      color: var(--ink);
      font-weight: 600;
      font-size: 0.96rem;
      letter-spacing: -0.02em;
    }
    .brand-icon {
      width: 30px;
      height: 30px;
      border-radius: 8px;
      background: var(--primary-tint);
      color: var(--primary);
      display: grid;
      place-items: center;
    }
    .status-badge {
      display: inline-flex;
      align-items: center;
      gap: 0.45rem;
      font-size: 0.78rem;
      font-weight: 500;
      color: var(--ink-secondary);
      padding: 0.34rem 0.78rem;
      border-radius: 999px;
      background: var(--surface-subtle);
      border: 1px solid var(--hairline);
    }
    .status-dot {
      width: 7px;
      height: 7px;
      border-radius: 50%;
      background: #9ca3af;
    }
    .status-dot.ok { background: var(--success); }
    .status-dot.demo { background: #d97706; }
    .status-dot.err { background: var(--danger); }

    /* Centered Landing Page Hero + Main Tool Card */
    main {
      flex: 1;
      width: 100%;
      max-width: 760px;
      margin: 0 auto;
      padding: 3.25rem 1.5rem 4rem;
      display: flex;
      flex-direction: column;
      align-items: center;
    }

    .hero {
      text-align: center;
      margin-bottom: 2.25rem;
      max-width: 600px;
    }
    .hero-pill {
      display: inline-flex;
      align-items: center;
      gap: 0.4rem;
      padding: 0.32rem 0.85rem;
      border-radius: 999px;
      background: var(--primary-tint);
      color: var(--primary);
      font-size: 0.78rem;
      font-weight: 600;
      letter-spacing: -0.01em;
      margin-bottom: 1.05rem;
    }
    .hero h1 {
      font-size: clamp(2rem, 4.4vw, 2.95rem);
      font-weight: 700;
      line-height: 1.1;
      letter-spacing: -0.035em;
      color: var(--ink);
      margin-bottom: 0.85rem;
    }
    .hero p {
      font-size: 1.02rem;
      color: var(--ink-secondary);
      line-height: 1.6;
      letter-spacing: -0.01em;
    }

    /* Centerpiece Floating Card */
    .card {
      width: 100%;
      background: var(--canvas);
      border: 1px solid var(--hairline);
      border-radius: 20px;
      box-shadow: var(--shadow-card);
      padding: 2rem;
      transition: all 0.2s ease;
    }
    @media (max-width: 600px) {
      main { padding: 2.25rem 1rem 3rem; }
      .card { padding: 1.35rem; border-radius: 16px; }
    }

    /* Dropzone */
    .dropzone {
      border: 1.5px dashed #cbd5e1;
      border-radius: 14px;
      background: var(--canvas-soft);
      padding: 2.5rem 1.5rem;
      text-align: center;
      cursor: pointer;
      transition: border-color 0.18s ease, background 0.18s ease, transform 0.12s ease;
    }
    .dropzone:hover, .dropzone.dragover {
      border-color: var(--primary);
      background: var(--primary-tint);
    }
    .drop-icon {
      width: 50px;
      height: 50px;
      margin: 0 auto 1rem;
      border-radius: 14px;
      background: var(--canvas);
      border: 1px solid var(--hairline);
      box-shadow: 0 4px 12px rgba(13, 37, 61, 0.05);
      display: grid;
      place-items: center;
      color: var(--primary);
    }
    .dropzone h2 {
      font-size: 1.05rem;
      font-weight: 600;
      letter-spacing: -0.015em;
      color: var(--ink);
      margin-bottom: 0.3rem;
    }
    .dropzone p {
      font-size: 0.86rem;
      color: var(--ink-tertiary);
    }
    input[type="file"] { display: none; }

    /* Selected File Bar */
    .file-bar {
      display: none;
      align-items: center;
      justify-content: space-between;
      gap: 0.75rem;
      margin-top: 1rem;
      padding: 0.72rem 1rem;
      border-radius: 12px;
      background: var(--surface-subtle);
      border: 1px solid var(--hairline);
    }
    .file-bar.visible { display: flex; }
    .file-info {
      display: flex;
      align-items: center;
      gap: 0.65rem;
      min-width: 0;
    }
    .file-name {
      font-size: 0.88rem;
      font-weight: 600;
      color: var(--ink);
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }
    .file-size {
      font-size: 0.78rem;
      color: var(--ink-tertiary);
      flex-shrink: 0;
    }
    .clear-btn {
      background: transparent;
      border: none;
      color: var(--ink-tertiary);
      cursor: pointer;
      font-size: 1.15rem;
      line-height: 1;
      padding: 0.2rem 0.35rem;
      border-radius: 6px;
    }
    .clear-btn:hover { background: #e5e7eb; color: var(--ink); }

    /* Primary Pill CTA (Apple / DJI style) */
    .actions {
      margin-top: 1.15rem;
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 0.9rem;
    }
    .btn-primary {
      width: 100%;
      height: 48px;
      border: none;
      border-radius: 999px;
      background: var(--primary);
      color: #ffffff;
      font-family: var(--font-sans);
      font-size: 0.95rem;
      font-weight: 600;
      letter-spacing: -0.01em;
      cursor: pointer;
      transition: background 0.16s ease, transform 0.1s ease, opacity 0.16s ease;
    }
    .btn-primary:hover:not(:disabled) { background: var(--primary-hover); }
    .btn-primary:active:not(:disabled) { transform: scale(0.99); }
    .btn-primary:disabled { opacity: 0.42; cursor: not-allowed; }

    /* Subtle One-Click Sample Row */
    .samples-row {
      display: none;
      align-items: center;
      justify-content: center;
      flex-wrap: wrap;
      gap: 0.45rem;
      font-size: 0.82rem;
      color: var(--ink-tertiary);
    }
    .samples-row.visible { display: flex; }
    .sample-pill {
      background: var(--canvas);
      color: var(--ink-secondary);
      border: 1px solid var(--hairline);
      border-radius: 999px;
      padding: 0.3rem 0.75rem;
      font-family: var(--font-sans);
      font-size: 0.79rem;
      font-weight: 500;
      cursor: pointer;
      transition: all 0.15s ease;
    }
    .sample-pill:hover {
      border-color: var(--primary);
      color: var(--primary);
      background: var(--primary-tint);
    }

    /* Alert Messages */
    .alert {
      display: none;
      margin-top: 1rem;
      padding: 0.82rem 1rem;
      border-radius: 12px;
      font-size: 0.86rem;
      line-height: 1.45;
    }
    .alert.error {
      display: block;
      background: var(--danger-bg);
      border: 1px solid var(--danger-border);
      color: var(--danger);
    }
    .alert.warn {
      display: block;
      background: var(--warn-bg);
      border: 1px solid var(--warn-border);
      color: var(--warn);
    }

    /* Result Section inside the same clean card */
    .result-section {
      display: none;
      margin-top: 1.75rem;
      padding-top: 1.75rem;
      border-top: 1px solid var(--hairline-soft);
      animation: fadeUp 0.28s ease;
    }
    .result-section.visible { display: block; }
    @keyframes fadeUp {
      from { opacity: 0; transform: translateY(6px); }
      to { opacity: 1; transform: translateY(0); }
    }

    .result-hero {
      display: flex;
      align-items: center;
      gap: 1.5rem;
      flex-wrap: wrap;
    }
    .preview-thumb {
      width: 152px;
      height: 152px;
      border-radius: 14px;
      overflow: hidden;
      border: 1px solid var(--hairline);
      background: var(--surface-subtle);
      flex-shrink: 0;
      box-shadow: 0 8px 20px -8px rgba(13, 37, 61, 0.12);
    }
    .preview-thumb img {
      width: 100%;
      height: 100%;
      object-fit: cover;
      image-rendering: pixelated;
      display: block;
    }
    .result-copy { flex: 1; min-width: 220px; }
    .result-eyebrow {
      font-size: 0.78rem;
      font-weight: 600;
      text-transform: uppercase;
      letter-spacing: 0.06em;
      color: var(--ink-tertiary);
    }
    .result-class {
      font-size: clamp(1.75rem, 3.2vw, 2.25rem);
      font-weight: 700;
      letter-spacing: -0.03em;
      color: var(--ink);
      line-height: 1.15;
      margin: 0.25rem 0 0.65rem;
    }
    .confidence-pill {
      display: inline-flex;
      align-items: center;
      gap: 0.45rem;
      padding: 0.38rem 0.85rem;
      border-radius: 999px;
      background: var(--primary-tint);
      border: 1px solid var(--primary-border);
      color: var(--primary);
      font-size: 0.86rem;
      font-weight: 600;
      font-variant-numeric: tabular-nums;
    }

    /* Clean Probability Breakdown */
    .probs-block {
      margin-top: 1.5rem;
      background: var(--canvas-soft);
      border: 1px solid var(--hairline-soft);
      border-radius: 14px;
      padding: 1.1rem 1.25rem;
    }
    .probs-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 0.85rem;
    }
    .probs-title {
      font-size: 0.8rem;
      font-weight: 600;
      color: var(--ink-secondary);
    }
    .toggle-all-btn {
      background: transparent;
      border: none;
      color: var(--primary);
      font-family: var(--font-sans);
      font-size: 0.79rem;
      font-weight: 500;
      cursor: pointer;
      border-radius: 6px;
      padding: 0.15rem 0.35rem;
    }
    .toggle-all-btn:hover { text-decoration: underline; }
    .toggle-all-btn:focus { outline: none; }
    .toggle-all-btn:focus-visible { outline: 2px solid var(--primary); outline-offset: 2px; }

    .prob-list {
      display: flex;
      flex-direction: column;
      gap: 0.58rem;
    }
    .prob-row {
      display: grid;
      grid-template-columns: 160px minmax(0, 1fr) 56px;
      align-items: center;
      gap: 0.75rem;
      font-size: 0.85rem;
    }
    .prob-row.extra { display: none; }
    .probs-block.expanded .prob-row.extra { display: grid; }
    .prob-name {
      color: var(--ink-secondary);
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }
    .prob-row.top .prob-name { color: var(--ink); font-weight: 600; }
    .prob-track {
      height: 8px;
      border-radius: 999px;
      background: #e5e7eb;
      overflow: hidden;
    }
    .prob-fill {
      height: 100%;
      width: 0%;
      border-radius: 999px;
      background: #94a3b8;
      transition: width 0.42s cubic-bezier(0.22, 1, 0.36, 1);
    }
    .prob-row.top .prob-fill { background: var(--primary); }
    .prob-pct {
      text-align: right;
      font-size: 0.81rem;
      color: var(--ink-tertiary);
      font-variant-numeric: tabular-nums;
    }
    .prob-row.top .prob-pct { color: var(--primary); font-weight: 600; }

    /* Minimal Quiet Footer */
    footer {
      width: 100%;
      text-align: center;
      padding: 1.5rem;
      font-size: 0.8rem;
      color: var(--ink-tertiary);
      border-top: 1px solid var(--hairline-soft);
    }
  </style>
</head>
<body>
  <header>
    <div class="nav-inner">
      <a class="brand" href="#">
        <span class="brand-icon" aria-hidden="true">
          <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <circle cx="12" cy="12" r="9"/>
            <path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/>
          </svg>
        </span>
        <span>Sentinel-2 Land-Cover Classification</span>
      </a>
      <div class="status-badge" id="statusBadge">
        <span class="status-dot" id="statusDot"></span>
        <span id="statusText">Checking model...</span>
      </div>
    </div>
  </header>

  <main>
    <section class="hero">
      <div class="hero-pill">Sentinel-2 Multispectral · 10 Land-Cover Classes</div>
      <h1>Identify Land Cover from Satellite Imagery</h1>
      <p>Upload a 13-band Sentinel-2 GeoTIFF patch (64×64) to classify its land-cover type instantly.</p>
    </section>

    <section class="card">
      <div class="dropzone" id="dropzone">
        <div class="drop-icon" aria-hidden="true">
          <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9">
            <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/>
            <polyline points="17 8 12 3 7 8"/>
            <line x1="12" y1="3" x2="12" y2="15"/>
          </svg>
        </div>
        <h2>Drop your satellite GeoTIFF here</h2>
        <p>or click to browse · .tif / .tiff (13 spectral bands, 64×64)</p>
        <input type="file" id="fileInput" accept=".tif,.tiff" />
      </div>

      <div class="file-bar" id="fileBar">
        <div class="file-info">
          <span class="file-name" id="fileName">—</span>
          <span class="file-size" id="fileSize">—</span>
        </div>
        <button type="button" class="clear-btn" id="clearFileBtn" aria-label="Remove selected file">&times;</button>
      </div>

      <div class="actions">
        <button type="button" class="btn-primary" id="predictBtn" disabled>Classify Image</button>
        <div class="samples-row" id="samplesRow">
          <span>Try a sample:</span>
        </div>
      </div>

      <div class="alert" id="alertBox"></div>

      <div class="result-section" id="resultSection">
        <div class="result-hero">
          <div class="preview-thumb">
            <img id="previewImg" alt="Uploaded satellite image RGB preview" />
          </div>
          <div class="result-copy">
            <div class="result-eyebrow">Predicted Land Cover</div>
            <div class="result-class" id="predClass">—</div>
            <div class="confidence-pill" id="predConf">— Confidence</div>
          </div>
        </div>

        <div class="probs-block" id="probsBlock">
          <div class="probs-header">
            <span class="probs-title">Top Predictions</span>
            <button type="button" class="toggle-all-btn" id="toggleAllBtn">Show all 10 classes</button>
          </div>
          <div class="prob-list" id="probList"></div>
        </div>
      </div>
    </section>
  </main>

  <footer>
    Sentinel-2 Land-Cover Classification · EuroSAT-MS · DEPI Project
  </footer>

  <script>
    const $ = (id) => document.getElementById(id);
    let selectedFile = null;

    const FRIENDLY_NAMES = {
      AnnualCrop: "Annual Crop",
      Forest: "Forest",
      HerbaceousVegetation: "Herbaceous Vegetation",
      Highway: "Highway",
      Industrial: "Industrial",
      Pasture: "Pasture",
      PermanentCrop: "Permanent Crop",
      Residential: "Residential",
      River: "River",
      SeaLake: "Sea / Lake"
    };

    function formatClass(name) {
      return FRIENDLY_NAMES[name] || name;
    }

    function showAlert(msg, type = "error") {
      const el = $("alertBox");
      el.textContent = msg;
      el.className = "alert " + type;
    }
    function clearAlert() {
      const el = $("alertBox");
      el.className = "alert";
      el.textContent = "";
    }

    function setFile(file) {
      selectedFile = file;
      $("fileName").textContent = file.name;
      $("fileSize").textContent = (file.size / 1024).toFixed(1) + " KB";
      $("fileBar").classList.add("visible");
      $("predictBtn").disabled = false;
      clearAlert();
    }

    function clearFile() {
      selectedFile = null;
      $("fileInput").value = "";
      $("fileBar").classList.remove("visible");
      $("predictBtn").disabled = true;
    }

    function renderResult(data) {
      $("resultSection").classList.add("visible");
      $("predClass").textContent = formatClass(data.predicted_class);
      $("predConf").textContent = (data.confidence * 100).toFixed(1) + "% Confidence";

      if (data.rgb_preview_base64) {
        $("previewImg").src = "data:image/png;base64," + data.rgb_preview_base64;
      }

      const list = $("probList");
      list.innerHTML = "";
      $("probsBlock").classList.remove("expanded");
      $("toggleAllBtn").textContent = "Show all 10 classes";

      (data.probabilities || []).forEach((item, idx) => {
        const pct = item.probability * 100;
        const row = document.createElement("div");
        row.className = "prob-row" + (idx === 0 ? " top" : "") + (idx >= 5 ? " extra" : "");
        row.innerHTML = `
          <span class="prob-name">${formatClass(item.class_name)}</span>
          <div class="prob-track"><div class="prob-fill" data-w="${Math.max(pct, 1)}"></div></div>
          <span class="prob-pct">${pct.toFixed(1)}%</span>
        `;
        list.appendChild(row);
      });

      requestAnimationFrame(() => {
        list.querySelectorAll(".prob-fill").forEach((bar) => {
          bar.style.width = bar.dataset.w + "%";
        });
      });

      $("resultSection").scrollIntoView({ behavior: "smooth", block: "nearest" });
    }

    async function classifyRequest(url, options) {
      clearAlert();
      const btn = $("predictBtn");
      btn.disabled = true;
      btn.textContent = "Classifying...";
      try {
        const resp = await fetch(url, options);
        const body = await resp.json();
        if (!resp.ok) {
          showAlert(body.detail || "Could not classify this image.", "error");
        } else {
          renderResult(body);
        }
      } catch (err) {
        showAlert("Connection error: " + err.message, "error");
      } finally {
        btn.textContent = "Classify Image";
        btn.disabled = !selectedFile;
      }
    }

    const dropzone = $("dropzone");
    const fileInput = $("fileInput");
    dropzone.addEventListener("click", () => fileInput.click());
    dropzone.addEventListener("dragover", (e) => { e.preventDefault(); dropzone.classList.add("dragover"); });
    dropzone.addEventListener("dragleave", () => dropzone.classList.remove("dragover"));
    dropzone.addEventListener("drop", (e) => {
      e.preventDefault();
      dropzone.classList.remove("dragover");
      if (e.dataTransfer.files.length) setFile(e.dataTransfer.files[0]);
    });
    fileInput.addEventListener("change", () => {
      if (fileInput.files.length) setFile(fileInput.files[0]);
    });
    $("clearFileBtn").addEventListener("click", clearFile);

    $("predictBtn").addEventListener("click", () => {
      if (!selectedFile) return;
      const fd = new FormData();
      fd.append("file", selectedFile);
      classifyRequest("/predict?include_preview=true", { method: "POST", body: fd });
    });

    $("toggleAllBtn").addEventListener("click", () => {
      const block = $("probsBlock");
      const expanded = block.classList.toggle("expanded");
      $("toggleAllBtn").textContent = expanded ? "Show top 5" : "Show all 10 classes";
    });

    async function init() {
      try {
        const [healthResp, metaResp] = await Promise.all([fetch("/health"), fetch("/metadata")]);
        const health = await healthResp.json();
        const meta = await metaResp.json();

        const dot = $("statusDot");
        const text = $("statusText");
        if (health.model_loaded) {
          const exp = health.model_info?.experiment || "";
          if (exp.includes("demo_untrained")) {
            dot.classList.add("demo");
            text.textContent = "Demo mode";
          } else {
            dot.classList.add("ok");
            text.textContent = "Model ready";
          }
        } else {
          dot.classList.add("err");
          text.textContent = "Model not loaded";
          showAlert(health.error || "Model checkpoint not found. Place baseline_no_augmentation_best.pt in models/phase4/.", "warn");
        }

        if (meta.samples && meta.samples.length) {
          const sampleLabels = { forest: "Forest", residential: "Residential", sealake: "Sea / Lake" };
          const row = $("samplesRow");
          row.classList.add("visible");
          meta.samples.forEach((sample) => {
            const key = sample.replace(/^sample_/i, "").replace(/\.tiff?$/i, "").toLowerCase();
            const pretty = sampleLabels[key] || (key.charAt(0).toUpperCase() + key.slice(1));
            const btn = document.createElement("button");
            btn.type = "button";
            btn.className = "sample-pill";
            btn.textContent = pretty;
            btn.addEventListener("click", () => {
              classifyRequest("/predict/sample/" + encodeURIComponent(sample) + "?include_preview=true", { method: "POST" });
            });
            row.appendChild(btn);
          });
        }
      } catch (err) {
        $("statusDot").classList.add("err");
        $("statusText").textContent = "Offline";
      }
    }

    init();
  </script>
</body>
</html>
"""
