"""Flagship Orbital Landing Page + Live Geospatial Studio for Sentinel-2 Land-Cover Classification.

Visual identity synthesized from DesignVault brand specs (SpaceX + Linear + xAI + Vercel):
- Deep orbital dark canvas (#04060c) with atmospheric horizon glow, micro-telemetry grid,
  spotlight-reactive glass Bento cards, and geometric Space Grotesk + Inter + JetBrains Mono
- 1-click Dark / Light theme toggle that dynamically re-themes the 3D WebGL Earth globe (cobe v2)
- Three seamless workspaces in one zero-reload experience:
  1) Flagship Landing Page — Cinematic Orbital Hero with interactive 3D WebGL Earth globe,
     animated count-up metrics, embedded live 3-sample AI demo (RGB/NIR/SWIR/NDVI),
     capabilities Bento grid with interactive 13-band spectrum inspector, Phases 0-7 pipeline,
     live Phase 4/5 benchmarks + zoomable Confusion Matrix, and closing CTA
  2) GeoTIFF Studio — Full 13-band .tif drag-and-drop workbench + 4-mode composites & spectral chart
  3) Live Satellite Map — Interactive Leaflet satellite workbench streaming live Sentinel-2 COGs
     (AWS Earth Search with automatic Microsoft Planetary Computer failover) for single patches
     and 2x2 / 3x3 / 4x4 area grid scans + 13-band GeoTIFF export
"""

INDEX_HTML = r"""<!DOCTYPE html>
<html lang="en" data-theme="dark">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Sentinel-2 Land-Cover Classification — Orbital Earth Intelligence</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link
    href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&family=Space+Grotesk:wght@500;600;700&display=swap"
    rel="stylesheet"
  />
  <link
    rel="stylesheet"
    href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"
    integrity="sha256-p4NxAoJBhIIN+hmNHrzRCf9tD/miZyoHS5obTRR9BMY="
    crossorigin=""
  />
  <style>
    /* ==================== THEME TOKENS (SPACEX x LINEAR x XAI) ==================== */
    :root,
    html[data-theme="dark"] {
      --bg-canvas: #04060c;
      --bg-mesh-1: rgba(56, 189, 248, 0.13);
      --bg-mesh-2: rgba(94, 106, 210, 0.16);
      --bg-mesh-3: rgba(16, 185, 129, 0.08);
      --bg-grid: rgba(148, 163, 184, 0.05);
      --surface-1: rgba(10, 14, 24, 0.84);
      --surface-2: rgba(16, 23, 39, 0.90);
      --surface-3: #1a243b;
      --surface-solid: #0a0f1c;
      --header-bg: rgba(4, 6, 12, 0.78);
      --ink: #f8fafc;
      --ink-secondary: #94a3b8;
      --ink-tertiary: #64748b;
      --hairline: rgba(148, 163, 184, 0.14);
      --hairline-strong: rgba(148, 163, 184, 0.28);
      --primary: #38bdf8;
      --primary-solid: #0ea5e9;
      --accent-indigo: #6366f1;
      --accent-emerald: #34d399;
      --primary-tint: rgba(56, 189, 248, 0.11);
      --primary-border: rgba(56, 189, 248, 0.34);
      --spotlight: rgba(56, 189, 248, 0.11);
      --cta-bg: linear-gradient(135deg, #0ea5e9 0%, #5e6ad2 100%);
      --cta-shadow: 0 12px 32px -8px rgba(56, 189, 248, 0.50);
      --success: #34d399;
      --success-bg: rgba(16, 185, 129, 0.12);
      --warn: #fbbf24;
      --warn-bg: rgba(245, 158, 11, 0.11);
      --warn-border: rgba(245, 158, 11, 0.32);
      --danger: #f87171;
      --danger-bg: rgba(239, 68, 68, 0.12);
      --danger-border: rgba(239, 68, 68, 0.32);
      --track-bg: rgba(148, 163, 184, 0.16);
      --float-bg: rgba(10, 14, 24, 0.90);
      --shadow-card: 0 26px 65px -24px rgba(0, 0, 0, 0.78), 0 0 0 1px rgba(255, 255, 255, 0.035) inset;
      --shadow-sm: 0 4px 16px rgba(0, 0, 0, 0.38);
      --globe-ring: rgba(56, 189, 248, 0.22);
      --font-display: "Space Grotesk", "Segoe UI Variable", -apple-system, BlinkMacSystemFont, sans-serif;
      --font-sans: "Inter", "Segoe UI Variable", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      --font-mono: "JetBrains Mono", ui-monospace, "Cascadia Code", Menlo, Consolas, monospace;
    }

    html[data-theme="light"] {
      --bg-canvas: #f8fafc;
      --bg-mesh-1: rgba(0, 102, 204, 0.09);
      --bg-mesh-2: rgba(94, 106, 210, 0.09);
      --bg-mesh-3: rgba(16, 185, 129, 0.06);
      --bg-grid: rgba(15, 23, 42, 0.036);
      --surface-1: rgba(255, 255, 255, 0.90);
      --surface-2: #f1f5f9;
      --surface-3: #e2e8f0;
      --surface-solid: #ffffff;
      --header-bg: rgba(255, 255, 255, 0.86);
      --ink: #0f172a;
      --ink-secondary: #475569;
      --ink-tertiary: #64748b;
      --hairline: rgba(15, 23, 42, 0.10);
      --hairline-strong: rgba(15, 23, 42, 0.20);
      --primary: #0066cc;
      --primary-solid: #0066cc;
      --accent-indigo: #4f46e5;
      --accent-emerald: #059669;
      --primary-tint: rgba(0, 102, 204, 0.08);
      --primary-border: rgba(0, 102, 204, 0.28);
      --spotlight: rgba(0, 102, 204, 0.07);
      --cta-bg: linear-gradient(135deg, #0066cc 0%, #4f46e5 100%);
      --cta-shadow: 0 12px 28px -8px rgba(0, 102, 204, 0.44);
      --success: #15803d;
      --success-bg: rgba(22, 163, 74, 0.10);
      --warn: #b45309;
      --warn-bg: #fffbeb;
      --warn-border: #fde68a;
      --danger: #dc2626;
      --danger-bg: #fef2f2;
      --danger-border: #fecaca;
      --track-bg: #e2e8f0;
      --float-bg: rgba(255, 255, 255, 0.94);
      --shadow-card: 0 22px 52px -18px rgba(15, 23, 42, 0.11), 0 4px 16px -4px rgba(15, 23, 42, 0.05);
      --shadow-sm: 0 2px 10px rgba(15, 23, 42, 0.06);
      --globe-ring: rgba(0, 102, 204, 0.16);
    }

    * { box-sizing: border-box; margin: 0; padding: 0; }
    html { scroll-behavior: smooth; }

    body {
      font-family: var(--font-sans);
      background-color: var(--bg-canvas);
      background-image:
        radial-gradient(ellipse 68% 42% at 74% 6%, var(--bg-mesh-1), transparent 68%),
        radial-gradient(ellipse 52% 38% at 14% 2%, var(--bg-mesh-2), transparent 65%),
        radial-gradient(ellipse 46% 32% at 50% 60%, var(--bg-mesh-3), transparent 72%),
        linear-gradient(to right, var(--bg-grid) 1px, transparent 1px),
        linear-gradient(to bottom, var(--bg-grid) 1px, transparent 1px);
      background-size: 100% 100%, 100% 100%, 100% 100%, 40px 40px, 40px 40px;
      background-attachment: fixed;
      color: var(--ink);
      min-height: 100vh;
      display: flex;
      flex-direction: column;
      line-height: 1.55;
      -webkit-font-smoothing: antialiased;
      transition: background-color 0.25s ease, color 0.25s ease;
    }

    /* ==================== STICKY FLOATING NAVIGATION ==================== */
    header {
      width: 100%;
      background: var(--header-bg);
      backdrop-filter: blur(18px);
      -webkit-backdrop-filter: blur(18px);
      border-bottom: 1px solid var(--hairline);
      position: sticky;
      top: 0;
      z-index: 1000;
    }
    .nav-inner {
      max-width: 1340px;
      min-height: 68px;
      margin: 0 auto;
      padding: 0.5rem 1.5rem;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 1rem;
      flex-wrap: wrap;
    }
    .brand {
      display: inline-flex;
      align-items: center;
      gap: 0.68rem;
      text-decoration: none;
      color: var(--ink);
      font-family: var(--font-display);
      font-weight: 700;
      font-size: 0.96rem;
      letter-spacing: -0.025em;
    }
    .brand-icon {
      width: 34px;
      height: 34px;
      border-radius: 10px;
      background: var(--primary-tint);
      color: var(--primary);
      border: 1px solid var(--primary-border);
      display: grid;
      place-items: center;
      box-shadow: 0 0 20px rgba(56, 189, 248, 0.18);
    }
    .brand-status {
      display: inline-flex;
      align-items: center;
      gap: 0.35rem;
      font-family: var(--font-mono);
      font-size: 0.67rem;
      font-weight: 600;
      color: var(--success);
      background: var(--success-bg);
      border: 1px solid rgba(52, 211, 153, 0.26);
      padding: 0.14rem 0.52rem;
      border-radius: 999px;
    }
    .pulse-dot {
      width: 6px;
      height: 6px;
      border-radius: 999px;
      background: var(--success);
      box-shadow: 0 0 9px var(--success);
      animation: pulse 2.2s ease-in-out infinite;
    }
    @keyframes pulse {
      0%, 100% { opacity: 1; transform: scale(1); }
      50% { opacity: 0.45; transform: scale(0.8); }
    }

    .nav-segmented {
      display: inline-flex;
      align-items: center;
      background: var(--surface-2);
      border: 1px solid var(--hairline);
      border-radius: 999px;
      padding: 3.5px;
      gap: 3px;
    }
    .nav-tab {
      display: inline-flex;
      align-items: center;
      gap: 0.45rem;
      border: none;
      background: transparent;
      color: var(--ink-secondary);
      font: inherit;
      font-size: 0.83rem;
      font-weight: 500;
      padding: 0.43rem 0.96rem;
      border-radius: 999px;
      cursor: pointer;
      transition: all 0.18s ease;
      white-space: nowrap;
    }
    .nav-tab:hover { color: var(--ink); }
    .nav-tab:focus:not(:focus-visible) { outline: none; }
    .nav-tab:focus-visible { outline: 2px solid var(--primary); outline-offset: 2px; }
    .nav-tab.active {
      background: var(--surface-solid);
      color: var(--primary);
      font-weight: 600;
      box-shadow: var(--shadow-sm), 0 0 0 1px var(--primary-border);
    }

    .nav-right {
      display: inline-flex;
      align-items: center;
      gap: 0.5rem;
    }
    .icon-btn {
      width: 36px;
      height: 36px;
      border-radius: 999px;
      border: 1px solid var(--hairline);
      background: var(--surface-2);
      color: var(--ink-secondary);
      display: grid;
      place-items: center;
      cursor: pointer;
      transition: all 0.16s ease;
    }
    .icon-btn:hover {
      border-color: var(--primary-border);
      color: var(--primary);
      background: var(--primary-tint);
    }
    .nav-docs-link {
      font-family: var(--font-mono);
      font-size: 0.75rem;
      font-weight: 600;
      color: var(--ink-secondary);
      text-decoration: none;
      padding: 0.44rem 0.84rem;
      border-radius: 999px;
      border: 1px solid var(--hairline);
      background: var(--surface-2);
      transition: all 0.16s ease;
    }
    .nav-docs-link:hover {
      border-color: var(--primary-border);
      color: var(--primary);
      background: var(--primary-tint);
    }

    main { flex: 1; width: 100%; }
    .tab-pane { display: none; animation: paneFade 0.26s ease; }
    .tab-pane.active { display: block; }
    @keyframes paneFade {
      from { opacity: 0; transform: translateY(8px); }
      to { opacity: 1; transform: translateY(0); }
    }

    /* ==================== SHARED PRIMITIVES ==================== */
    .container {
      max-width: 1320px;
      margin: 0 auto;
      padding: 0 1.5rem;
    }

    .glass-card {
      background: var(--surface-1);
      backdrop-filter: blur(16px);
      -webkit-backdrop-filter: blur(16px);
      border: 1px solid var(--hairline);
      border-radius: 22px;
      box-shadow: var(--shadow-card);
      position: relative;
      overflow: hidden;
    }

    /* Interactive Linear/Vercel Mouse Spotlight Card */
    .spotlight-card::after {
      content: "";
      position: absolute;
      inset: 0;
      background: radial-gradient(520px circle at var(--mx, 50%) var(--my, 50%), var(--spotlight), transparent 45%);
      opacity: 0;
      transition: opacity 0.25s ease;
      pointer-events: none;
    }
    .spotlight-card:hover::after { opacity: 1; }
    .spotlight-card:hover { border-color: var(--hairline-strong); }

    .btn-primary {
      border: none;
      border-radius: 999px;
      background: var(--cta-bg);
      color: #ffffff;
      font: inherit;
      font-size: 0.91rem;
      font-weight: 600;
      padding: 0.78rem 1.55rem;
      cursor: pointer;
      transition: all 0.18s ease;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 0.5rem;
      box-shadow: var(--cta-shadow);
      text-decoration: none;
    }
    .btn-primary:hover:not(:disabled) { transform: translateY(-1.5px); filter: brightness(1.08); }
    .btn-primary:disabled { opacity: 0.42; cursor: not-allowed; transform: none; box-shadow: none; }

    .btn-ghost {
      border: 1px solid var(--hairline-strong);
      border-radius: 999px;
      background: var(--surface-2);
      color: var(--ink);
      font: inherit;
      font-size: 0.87rem;
      font-weight: 600;
      padding: 0.74rem 1.4rem;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 0.45rem;
      transition: all 0.16s ease;
      text-decoration: none;
    }
    .btn-ghost:hover {
      border-color: var(--primary-border);
      background: var(--primary-tint);
      color: var(--primary);
    }

    .section-eyebrow {
      display: inline-flex;
      align-items: center;
      gap: 0.48rem;
      font-family: var(--font-mono);
      font-size: 0.71rem;
      font-weight: 600;
      letter-spacing: 0.10em;
      text-transform: uppercase;
      color: var(--primary);
      background: var(--primary-tint);
      border: 1px solid var(--primary-border);
      padding: 0.3rem 0.82rem;
      border-radius: 999px;
      margin-bottom: 1rem;
    }
    .section-title {
      font-family: var(--font-display);
      font-size: clamp(1.9rem, 3.6vw, 2.85rem);
      font-weight: 700;
      letter-spacing: -0.036em;
      line-height: 1.09;
      color: var(--ink);
      margin-bottom: 0.8rem;
    }
    .section-subtitle {
      font-size: 1rem;
      color: var(--ink-secondary);
      max-width: 650px;
      line-height: 1.62;
    }

    /* Scroll reveal */
    .reveal {
      opacity: 0;
      transform: translateY(22px);
      transition: opacity 0.65s cubic-bezier(0.22, 1, 0.36, 1), transform 0.65s cubic-bezier(0.22, 1, 0.36, 1);
    }
    .reveal.in-view { opacity: 1; transform: translateY(0); }
    @media (prefers-reduced-motion: reduce) {
      .reveal { opacity: 1; transform: none; transition: none; }
    }

    .alert {
      display: none;
      margin-top: 1rem;
      padding: 0.78rem 1rem;
      border-radius: 12px;
      font-size: 0.83rem;
      line-height: 1.45;
    }
    .alert.error { display: block; background: var(--danger-bg); border: 1px solid var(--danger-border); color: var(--danger); }
    .alert.warn { display: block; background: var(--warn-bg); border: 1px solid var(--warn-border); color: var(--warn); }
    .alert.info { display: block; background: var(--primary-tint); border: 1px solid var(--primary-border); color: var(--primary); }

    /* ==================== LANDING PAGE SECTIONS ==================== */
    .lp-section { padding: 4.5rem 0; }
    .lp-section-tight { padding: 2.5rem 0; }

    /* Section 1: Cinematic Orbital Hero */
    .lp-hero-wrap {
      padding: 3rem 0 2.5rem;
      position: relative;
    }
    .lp-hero-grid {
      display: grid;
      grid-template-columns: minmax(0, 1.12fr) minmax(350px, 0.88fr);
      gap: 2.5rem;
      align-items: center;
    }
    @media (max-width: 980px) {
      .lp-hero-grid { grid-template-columns: 1fr; gap: 2rem; }
    }
    .hero-headline {
      font-family: var(--font-display);
      font-size: clamp(2.65rem, 5.5vw, 4.45rem);
      font-weight: 700;
      letter-spacing: -0.045em;
      line-height: 1.02;
      color: var(--ink);
      margin-bottom: 1.25rem;
    }
    .title-grad {
      background: linear-gradient(108deg, var(--primary) 0%, #818cf8 56%, var(--accent-emerald) 100%);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
      background-clip: text;
    }
    .hero-lead {
      font-size: 1.08rem;
      color: var(--ink-secondary);
      max-width: 575px;
      line-height: 1.65;
      margin-bottom: 1.85rem;
    }
    .hero-cta-row {
      display: flex;
      align-items: center;
      gap: 0.85rem;
      flex-wrap: wrap;
      margin-bottom: 1.75rem;
    }
    .hero-link-scroll {
      font-family: var(--font-mono);
      font-size: 0.78rem;
      color: var(--ink-secondary);
      text-decoration: none;
      padding: 0.45rem 0.65rem;
      display: inline-flex;
      align-items: center;
      gap: 0.35rem;
      transition: color 0.16s ease;
    }
    .hero-link-scroll:hover { color: var(--primary); }

    .hero-spec-strip {
      display: flex;
      align-items: center;
      flex-wrap: wrap;
      gap: 0.65rem 1.35rem;
      padding-top: 1.35rem;
      border-top: 1px solid var(--hairline);
      font-family: var(--font-mono);
      font-size: 0.73rem;
      color: var(--ink-tertiary);
    }
    .hero-spec-item {
      display: inline-flex;
      align-items: center;
      gap: 0.42rem;
    }
    .spec-check { color: var(--primary); font-weight: 700; }

    /* Interactive 3D Globe Stage */
    .globe-stage {
      position: relative;
      display: flex;
      flex-direction: column;
      align-items: center;
    }
    .globe-frame {
      position: relative;
      width: min(460px, 100%);
      aspect-ratio: 1;
      display: grid;
      place-items: center;
    }
    .globe-aura {
      position: absolute;
      inset: 12%;
      border-radius: 999px;
      background: radial-gradient(circle, rgba(56, 189, 248, 0.18) 0%, rgba(94, 106, 210, 0.08) 48%, transparent 72%);
      filter: blur(22px);
      pointer-events: none;
    }
    .globe-ring {
      position: absolute;
      inset: 3%;
      border-radius: 999px;
      border: 1px dashed var(--globe-ring);
      pointer-events: none;
      animation: orbitSpin 46s linear infinite;
    }
    .globe-ring-inner {
      position: absolute;
      inset: 11%;
      border-radius: 999px;
      border: 1px solid rgba(148, 163, 184, 0.09);
      pointer-events: none;
    }
    @keyframes orbitSpin { to { transform: rotate(360deg); } }
    #earthGlobeCanvas {
      width: 100%;
      height: 100%;
      max-width: 430px;
      max-height: 430px;
      cursor: grab;
      touch-action: none;
      position: relative;
      z-index: 2;
    }
    #earthGlobeCanvas:active { cursor: grabbing; }
    .globe-hud-top,
    .globe-hud-bot {
      position: absolute;
      left: 0;
      right: 0;
      display: flex;
      justify-content: space-between;
      pointer-events: none;
      font-family: var(--font-mono);
      font-size: 0.67rem;
      letter-spacing: 0.06em;
      color: var(--ink-tertiary);
      z-index: 3;
    }
    .globe-hud-top { top: 4px; }
    .globe-hud-bot { bottom: 4px; }
    .hud-chip {
      background: var(--float-bg);
      border: 1px solid var(--hairline);
      padding: 0.22rem 0.6rem;
      border-radius: 999px;
      backdrop-filter: blur(10px);
    }

    .globe-jump-row {
      display: flex;
      align-items: center;
      justify-content: center;
      flex-wrap: wrap;
      gap: 0.42rem;
      margin-top: 0.75rem;
    }
    .jump-chip {
      border: 1px solid var(--hairline);
      background: var(--surface-2);
      color: var(--ink-secondary);
      font: inherit;
      font-size: 0.74rem;
      font-weight: 500;
      padding: 0.3rem 0.76rem;
      border-radius: 999px;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 0.38rem;
      transition: all 0.16s ease;
    }
    .jump-chip:hover {
      border-color: var(--primary-border);
      background: var(--primary-tint);
      color: var(--primary);
      transform: translateY(-1px);
    }

    /* Section 2: Precision Telemetry Bar */
    .metrics-strip {
      display: grid;
      grid-template-columns: repeat(5, minmax(0, 1fr));
      padding: 1.5rem 1.25rem;
      gap: 1rem;
    }
    @media (max-width: 900px) {
      .metrics-strip { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    }
    .metric-cell {
      padding: 0.35rem 1rem;
      border-right: 1px solid var(--hairline);
      display: flex;
      flex-direction: column;
      gap: 0.25rem;
    }
    .metric-cell:last-child { border-right: none; }
    @media (max-width: 900px) { .metric-cell { border-right: none; } }
    .metric-num {
      font-family: var(--font-display);
      font-size: clamp(1.65rem, 2.5vw, 2.15rem);
      font-weight: 700;
      letter-spacing: -0.03em;
      line-height: 1.1;
      color: var(--ink);
      font-variant-numeric: tabular-nums;
    }
    .metric-num.accent { color: var(--primary); }
    .metric-lbl {
      font-family: var(--font-mono);
      font-size: 0.7rem;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      color: var(--ink-secondary);
      font-weight: 600;
    }
    .metric-sub { font-size: 0.75rem; color: var(--ink-tertiary); }

    /* Section 3: Embedded Interactive Live AI Showcase */
    .showcase-window { overflow: hidden; }
    .window-chrome {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 1rem;
      padding: 0.8rem 1.25rem;
      background: var(--surface-2);
      border-bottom: 1px solid var(--hairline);
      flex-wrap: wrap;
    }
    .chrome-dots { display: inline-flex; gap: 6px; align-items: center; }
    .chrome-dot { width: 10px; height: 10px; border-radius: 999px; opacity: 0.75; }
    .chrome-title {
      font-family: var(--font-mono);
      font-size: 0.74rem;
      color: var(--ink-secondary);
      display: inline-flex;
      align-items: center;
      gap: 0.5rem;
    }
    .showcase-body {
      display: grid;
      grid-template-columns: 270px minmax(0, 1fr);
      min-height: 410px;
    }
    @media (max-width: 920px) {
      .showcase-body { grid-template-columns: 1fr; }
    }
    .showcase-sidebar {
      border-right: 1px solid var(--hairline);
      padding: 1.35rem;
      display: flex;
      flex-direction: column;
      gap: 0.75rem;
      background: rgba(0, 0, 0, 0.08);
    }
    html[data-theme="light"] .showcase-sidebar { background: #f8fafc; }
    .side-label {
      font-family: var(--font-mono);
      font-size: 0.69rem;
      font-weight: 600;
      letter-spacing: 0.08em;
      text-transform: uppercase;
      color: var(--ink-tertiary);
      margin-bottom: 0.25rem;
    }
    .demo-sample-btn {
      width: 100%;
      text-align: left;
      background: var(--surface-2);
      border: 1px solid var(--hairline);
      border-radius: 14px;
      padding: 0.85rem 0.95rem;
      cursor: pointer;
      transition: all 0.18s ease;
      display: flex;
      flex-direction: column;
      gap: 0.22rem;
    }
    .demo-sample-btn:hover { border-color: var(--primary-border); transform: translateX(2px); }
    .demo-sample-btn.active {
      background: var(--primary-tint);
      border-color: var(--primary);
      box-shadow: 0 0 0 1px var(--primary-border);
    }
    .ds-top { display: flex; align-items: center; justify-content: space-between; font-size: 0.87rem; font-weight: 600; color: var(--ink); }
    .ds-meta { font-family: var(--font-mono); font-size: 0.71rem; color: var(--ink-tertiary); }

    .showcase-stage {
      padding: 1.65rem 1.85rem;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      gap: 1.25rem;
    }
    .demo-main-grid {
      display: grid;
      grid-template-columns: 224px minmax(0, 1fr);
      gap: 1.65rem;
      align-items: start;
    }
    @media (max-width: 720px) {
      .demo-main-grid { grid-template-columns: 1fr; }
    }
    .demo-preview-frame {
      width: 224px;
      height: 224px;
      border-radius: 18px;
      overflow: hidden;
      border: 1px solid var(--hairline-strong);
      background: #020617;
      box-shadow: var(--shadow-sm);
    }
    .demo-preview-frame img {
      width: 100%;
      height: 100%;
      object-fit: cover;
      image-rendering: pixelated;
      display: block;
    }

    /* Section 4: Capabilities Asymmetric Bento Grid */
    .cap-bento {
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 1.2rem;
      margin-top: 2.2rem;
    }
    @media (max-width: 980px) {
      .cap-bento { grid-template-columns: 1fr; }
    }
    .cap-wide { grid-column: span 2; }
    @media (max-width: 980px) { .cap-wide { grid-column: span 1; } }
    .cap-card {
      padding: 1.7rem 1.8rem;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      gap: 1.15rem;
    }
    .cap-icon {
      width: 42px;
      height: 42px;
      border-radius: 12px;
      background: var(--primary-tint);
      border: 1px solid var(--primary-border);
      color: var(--primary);
      display: grid;
      place-items: center;
      margin-bottom: 0.9rem;
    }
    .cap-title {
      font-family: var(--font-display);
      font-size: 1.24rem;
      font-weight: 700;
      letter-spacing: -0.02em;
      color: var(--ink);
      margin-bottom: 0.45rem;
    }
    .cap-desc { font-size: 0.9rem; color: var(--ink-secondary); line-height: 1.6; }

    .cap-split {
      display: grid;
      grid-template-columns: minmax(0, 1.15fr) minmax(210px, 0.85fr);
      gap: 1.4rem;
      align-items: center;
    }
    @media (max-width: 680px) { .cap-split { grid-template-columns: 1fr; } }

    .mock-grid-visual {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 5px;
      background: var(--surface-2);
      border: 1px solid var(--hairline);
      padding: 10px;
      border-radius: 16px;
    }
    .mock-tile {
      aspect-ratio: 1;
      border-radius: 8px;
      display: flex;
      align-items: flex-end;
      padding: 5px 6px;
      font-family: var(--font-mono);
      font-size: 0.62rem;
      font-weight: 600;
      color: #ffffff;
      text-shadow: 0 1px 3px rgba(0, 0, 0, 0.55);
      transition: transform 0.18s ease;
    }
    .mock-tile:hover { transform: scale(1.04); }

    .formula-box {
      background: var(--surface-2);
      border: 1px solid var(--primary-border);
      border-radius: 14px;
      padding: 0.95rem 1.05rem;
      font-family: var(--font-mono);
      font-size: 0.82rem;
      color: var(--primary);
      text-align: center;
    }
    .formula-sub {
      font-family: var(--font-sans);
      font-size: 0.74rem;
      color: var(--ink-tertiary);
      margin-top: 0.4rem;
    }

    /* Interactive 13-Band Spectrum Explorer inside Bento */
    .spectrum-explorer-bars {
      display: grid;
      grid-template-columns: repeat(13, 1fr);
      gap: 6px;
      align-items: end;
      height: 118px;
      padding-top: 0.5rem;
    }
    .spec-col {
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 5px;
      height: 100%;
      justify-content: flex-end;
      cursor: pointer;
    }
    .spec-bar {
      width: 100%;
      border-radius: 6px 6px 2px 2px;
      min-height: 18px;
      transition: transform 0.16s ease, filter 0.16s ease, box-shadow 0.16s ease;
      opacity: 0.86;
    }
    .spec-col:hover .spec-bar,
    .spec-col.active .spec-bar {
      opacity: 1;
      transform: scaleY(1.06);
      filter: brightness(1.18);
      box-shadow: 0 0 16px rgba(56, 189, 248, 0.35);
    }
    .spec-lbl { font-family: var(--font-mono); font-size: 0.65rem; color: var(--ink-tertiary); }
    .spec-col.active .spec-lbl { color: var(--primary); font-weight: 700; }
    .band-readout-pill {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 0.75rem;
      flex-wrap: wrap;
      background: var(--surface-2);
      border: 1px solid var(--hairline);
      border-radius: 12px;
      padding: 0.68rem 0.95rem;
      font-size: 0.81rem;
    }

    /* Section 5: 6-Stage Pipeline Timeline */
    .pipeline-grid {
      display: grid;
      grid-template-columns: repeat(6, minmax(0, 1fr));
      gap: 0.85rem;
      margin-top: 2.2rem;
    }
    @media (max-width: 1100px) {
      .pipeline-grid { grid-template-columns: repeat(3, minmax(0, 1fr)); }
    }
    @media (max-width: 640px) {
      .pipeline-grid { grid-template-columns: 1fr; }
    }
    .pipe-step {
      padding: 1.2rem 1.1rem;
      display: flex;
      flex-direction: column;
      gap: 0.5rem;
      transition: transform 0.18s ease, border-color 0.18s ease;
    }
    .pipe-step:hover { transform: translateY(-3px); border-color: var(--primary-border); }
    .pipe-num {
      font-family: var(--font-mono);
      font-size: 0.7rem;
      font-weight: 700;
      color: var(--primary);
      letter-spacing: 0.08em;
    }
    .pipe-title {
      font-family: var(--font-display);
      font-size: 0.96rem;
      font-weight: 700;
      color: var(--ink);
      line-height: 1.25;
    }
    .pipe-desc { font-size: 0.79rem; color: var(--ink-secondary); line-height: 1.5; }

    /* Section 6: Verified Benchmarks + Confusion Matrix */
    .bench-grid {
      display: grid;
      grid-template-columns: minmax(0, 1.05fr) minmax(0, 0.95fr);
      gap: 1.25rem;
      margin-top: 2.2rem;
    }
    @media (max-width: 960px) { .bench-grid { grid-template-columns: 1fr; } }
    .bench-card { padding: 1.55rem 1.65rem; display: flex; flex-direction: column; gap: 1rem; }

    .f1-mini-list { display: flex; flex-direction: column; gap: 0.56rem; }
    .f1-mini-row {
      display: grid;
      grid-template-columns: 152px 1fr 50px 58px;
      align-items: center;
      gap: 0.65rem;
      font-size: 0.81rem;
    }
    .f1-mini-name { color: var(--ink); font-weight: 500; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
    .f1-mini-track { height: 7px; border-radius: 999px; background: var(--track-bg); overflow: hidden; }
    .f1-mini-fill { height: 100%; border-radius: 999px; }
    .f1-mini-val { font-family: var(--font-mono); font-size: 0.76rem; font-weight: 600; color: var(--ink); text-align: right; }
    .f1-mini-sup { font-family: var(--font-mono); font-size: 0.7rem; color: var(--ink-tertiary); text-align: right; }

    .exp-table { display: flex; flex-direction: column; gap: 0.6rem; }
    .exp-row {
      background: var(--surface-2);
      border: 1px solid var(--hairline);
      border-radius: 13px;
      padding: 0.75rem 0.95rem;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 0.75rem;
    }
    .exp-row.selected {
      border-color: var(--primary-border);
      background: var(--primary-tint);
    }
    .exp-name { font-size: 0.85rem; font-weight: 600; color: var(--ink); }
    .exp-sub { font-family: var(--font-mono); font-size: 0.71rem; color: var(--ink-tertiary); margin-top: 0.14rem; }
    .exp-score { font-family: var(--font-mono); font-size: 0.92rem; font-weight: 700; color: var(--primary); text-align: right; }

    .cm-thumb-wrap {
      position: relative;
      border-radius: 14px;
      overflow: hidden;
      border: 1px solid var(--hairline);
      background: #ffffff;
      cursor: zoom-in;
      transition: transform 0.2s ease, border-color 0.2s ease;
    }
    .cm-thumb-wrap:hover { transform: scale(1.01); border-color: var(--primary-border); }
    .cm-thumb-wrap img { width: 100%; max-height: 250px; object-fit: contain; display: block; padding: 6px; }
    .cm-zoom-hint {
      position: absolute;
      bottom: 10px;
      right: 10px;
      background: rgba(10, 14, 24, 0.85);
      color: #f8fafc;
      font-family: var(--font-mono);
      font-size: 0.68rem;
      padding: 0.26rem 0.62rem;
      border-radius: 999px;
      border: 1px solid rgba(255, 255, 255, 0.16);
    }

    .arch-flow {
      display: flex;
      align-items: center;
      flex-wrap: wrap;
      gap: 0.42rem;
      margin-top: 0.3rem;
    }
    .arch-node {
      font-family: var(--font-mono);
      font-size: 0.71rem;
      font-weight: 600;
      padding: 0.34rem 0.62rem;
      border-radius: 8px;
      background: var(--surface-2);
      border: 1px solid var(--hairline);
      color: var(--ink);
    }
    .arch-node.accent { background: var(--primary-tint); border-color: var(--primary-border); color: var(--primary); }
    .arch-arrow { color: var(--ink-tertiary); font-size: 0.75rem; }

    .insights-strip {
      margin-top: 1.25rem;
      padding: 1.25rem 1.55rem;
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 1.25rem;
    }
    @media (max-width: 860px) { .insights-strip { grid-template-columns: 1fr; } }
    .insight-title { font-family: var(--font-mono); font-size: 0.72rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em; color: var(--primary); margin-bottom: 0.3rem; }
    .insight-body { font-size: 0.83rem; color: var(--ink-secondary); line-height: 1.55; }

    /* Section 7: Closing CTA Banner & 3-Col Footer */
    .closing-banner {
      padding: 3.2rem 2rem;
      text-align: center;
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 1.1rem;
      background:
        radial-gradient(ellipse 65% 85% at 50% 0%, rgba(56, 189, 248, 0.16), transparent 72%),
        var(--surface-1);
    }
    .closing-banner h2 {
      font-family: var(--font-display);
      font-size: clamp(1.95rem, 3.8vw, 2.95rem);
      font-weight: 700;
      letter-spacing: -0.036em;
      line-height: 1.08;
    }
    .closing-banner p { font-size: 0.99rem; color: var(--ink-secondary); max-width: 560px; }

    footer {
      width: 100%;
      border-top: 1px solid var(--hairline);
      background: var(--surface-solid);
      margin-top: 2.5rem;
    }
    .footer-inner {
      max-width: 1320px;
      margin: 0 auto;
      padding: 2.4rem 1.5rem 2rem;
      display: grid;
      grid-template-columns: minmax(0, 1.4fr) repeat(2, minmax(0, 0.8fr));
      gap: 2rem;
    }
    @media (max-width: 780px) { .footer-inner { grid-template-columns: 1fr; } }
    .footer-col h4 {
      font-family: var(--font-mono);
      font-size: 0.72rem;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      color: var(--ink-tertiary);
      margin-bottom: 0.75rem;
    }
    .footer-links { display: flex; flex-direction: column; gap: 0.45rem; }
    .footer-links a,
    .footer-links button {
      background: none;
      border: none;
      text-align: left;
      font: inherit;
      font-size: 0.84rem;
      color: var(--ink-secondary);
      text-decoration: none;
      cursor: pointer;
      padding: 0;
    }
    .footer-links a:hover,
    .footer-links button:hover { color: var(--primary); }
    .footer-bottom {
      max-width: 1320px;
      margin: 0 auto;
      padding: 1.1rem 1.5rem 1.6rem;
      border-top: 1px solid var(--hairline);
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 1rem;
      flex-wrap: wrap;
      font-family: var(--font-mono);
      font-size: 0.73rem;
      color: var(--ink-tertiary);
    }

    /* Lightbox Modal */
    .lightbox {
      display: none;
      position: fixed;
      inset: 0;
      z-index: 2000;
      background: rgba(2, 6, 23, 0.86);
      backdrop-filter: blur(8px);
      align-items: center;
      justify-content: center;
      padding: 1.5rem;
    }
    .lightbox.open { display: flex; }
    .lightbox-inner {
      max-width: 920px;
      width: 100%;
      background: #ffffff;
      border-radius: 18px;
      padding: 1rem;
      position: relative;
      box-shadow: 0 30px 90px rgba(0, 0, 0, 0.7);
    }
    .lightbox-inner img { width: 100%; max-height: 82vh; object-fit: contain; display: block; }
    .lightbox-close {
      position: absolute;
      top: 12px;
      right: 12px;
      width: 36px;
      height: 36px;
      border-radius: 999px;
      border: none;
      background: #0f172a;
      color: #ffffff;
      font-size: 1.2rem;
      cursor: pointer;
    }

    /* ==================== WORKSPACE 2: GEOTIFF STUDIO ==================== */
    .workspace-pad { padding: 2.2rem 1.5rem 3.5rem; }
    .upload-shell { max-width: 860px; margin: 0 auto; display: flex; flex-direction: column; align-items: center; }
    .section-head { text-align: center; margin-bottom: 1.6rem; max-width: 620px; }
    .section-head h1 { font-family: var(--font-display); font-size: clamp(1.75rem, 3.2vw, 2.3rem); font-weight: 700; letter-spacing: -0.03em; margin-bottom: 0.45rem; }
    .section-head p { font-size: 0.93rem; color: var(--ink-secondary); }
    .upload-card { width: 100%; padding: 1.8rem; }

    .dropzone {
      border: 1.5px dashed var(--hairline-strong);
      border-radius: 16px;
      background: var(--surface-2);
      padding: 2.35rem 1.5rem;
      text-align: center;
      cursor: pointer;
      transition: all 0.2s ease;
    }
    .dropzone:hover, .dropzone.dragover { border-color: var(--primary); background: var(--primary-tint); }
    .drop-icon {
      width: 48px; height: 48px; border-radius: 14px;
      background: var(--surface-solid); border: 1px solid var(--primary-border);
      color: var(--primary); display: grid; place-items: center;
      margin: 0 auto 0.85rem; box-shadow: var(--shadow-sm);
    }
    .dropzone h2 { font-size: 1.02rem; font-weight: 600; color: var(--ink); margin-bottom: 0.25rem; }
    .dropzone p { font-size: 0.82rem; color: var(--ink-tertiary); font-family: var(--font-mono); }
    .dropzone input[type="file"] { display: none; }

    .file-bar {
      display: none; align-items: center; justify-content: space-between; gap: 0.75rem;
      margin-top: 0.95rem; padding: 0.7rem 0.95rem; background: var(--surface-2);
      border: 1px solid var(--hairline); border-radius: 12px;
    }
    .file-bar.visible { display: flex; }
    .file-info { display: flex; align-items: center; gap: 0.65rem; min-width: 0; }
    .file-name { font-size: 0.85rem; font-weight: 600; color: var(--ink); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
    .file-size { font-family: var(--font-mono); font-size: 0.76rem; color: var(--ink-tertiary); }
    .clear-btn { border: none; background: transparent; color: var(--ink-tertiary); font-size: 1.2rem; cursor: pointer; padding: 0.1rem 0.35rem; border-radius: 6px; }
    .clear-btn:hover { background: var(--surface-3); color: var(--ink); }

    .actions { margin-top: 1.15rem; display: flex; flex-direction: column; align-items: center; gap: 0.9rem; }
    .actions .btn-primary { width: 100%; }

    .samples-row { display: none; align-items: center; justify-content: center; flex-wrap: wrap; gap: 0.45rem; font-size: 0.8rem; color: var(--ink-tertiary); }
    .samples-row.visible { display: flex; }
    .sample-chip {
      border: 1px solid var(--hairline); background: var(--surface-2); color: var(--ink-secondary);
      font: inherit; font-size: 0.79rem; font-weight: 500; padding: 0.34rem 0.85rem;
      border-radius: 999px; cursor: pointer; transition: all 0.16s ease;
    }
    .sample-chip:hover { border-color: var(--primary-border); background: var(--primary-tint); color: var(--primary); }

    /* Shared Classification Result Components */
    .result-section { display: none; margin-top: 1.5rem; padding-top: 1.5rem; border-top: 1px solid var(--hairline); }
    .result-section.visible { display: block; }
    .result-hero { display: flex; align-items: flex-start; gap: 1.25rem; flex-wrap: wrap; }
    .viewer-box { display: flex; flex-direction: column; align-items: center; gap: 0.55rem; flex-shrink: 0; }
    .preview-thumb {
      width: 176px; height: 176px; border-radius: 16px; overflow: hidden;
      border: 1px solid var(--hairline-strong); background: #020617; box-shadow: var(--shadow-sm);
    }
    .preview-thumb img { width: 100%; height: 100%; object-fit: cover; image-rendering: pixelated; display: block; }

    .band-toggle {
      display: inline-flex; background: var(--surface-2); border: 1px solid var(--hairline);
      border-radius: 999px; padding: 2.5px; gap: 2px;
    }
    .band-btn {
      border: none; background: transparent; color: var(--ink-secondary);
      font-family: var(--font-mono); font-size: 0.7rem; font-weight: 600;
      padding: 0.25rem 0.56rem; border-radius: 999px; cursor: pointer; transition: all 0.14s ease;
    }
    .band-btn.active { background: var(--surface-solid); color: var(--primary); box-shadow: 0 0 0 1px var(--primary-border); }

    .result-copy { flex: 1; min-width: 210px; }
    .result-eyebrow {
      font-family: var(--font-mono); font-size: 0.69rem; font-weight: 600;
      letter-spacing: 0.08em; text-transform: uppercase; color: var(--ink-tertiary); margin-bottom: 0.25rem;
    }
    .result-class {
      display: flex; align-items: center; gap: 0.55rem; font-family: var(--font-display);
      font-size: 1.7rem; font-weight: 700; letter-spacing: -0.025em; line-height: 1.15; color: var(--ink); margin-bottom: 0.55rem;
    }
    .class-dot { width: 11px; height: 11px; border-radius: 999px; display: inline-block; flex-shrink: 0; }
    .confidence-pill {
      display: inline-flex; align-items: center; padding: 0.28rem 0.78rem; border-radius: 999px;
      background: var(--primary-tint); border: 1px solid var(--primary-border); color: var(--primary);
      font-family: var(--font-mono); font-size: 0.79rem; font-weight: 600;
    }

    .kpi-strip { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 0.55rem; margin-top: 0.9rem; }
    .kpi-card { background: var(--surface-2); border: 1px solid var(--hairline); border-radius: 12px; padding: 0.55rem 0.72rem; }
    .kpi-label { font-family: var(--font-mono); font-size: 0.66rem; font-weight: 600; text-transform: uppercase; letter-spacing: 0.04em; color: var(--ink-tertiary); }
    .kpi-val { font-family: var(--font-mono); font-size: 0.95rem; font-weight: 600; color: var(--ink); margin-top: 0.1rem; }

    .probs-block { margin-top: 1.1rem; background: var(--surface-2); border: 1px solid var(--hairline); border-radius: 14px; padding: 0.92rem 1.05rem; }
    .probs-header { display: flex; align-items: center; justify-content: space-between; margin-bottom: 0.7rem; }
    .probs-title { font-size: 0.8rem; font-weight: 600; color: var(--ink-secondary); }
    .toggle-all-btn { border: none; background: transparent; color: var(--primary); font: inherit; font-size: 0.78rem; font-weight: 600; cursor: pointer; }
    .toggle-all-btn:hover { text-decoration: underline; }
    .prob-list { display: flex; flex-direction: column; gap: 0.46rem; }
    .prob-row { display: grid; grid-template-columns: 145px 1fr 48px; align-items: center; gap: 0.65rem; }
    .prob-row.extra { display: none; }
    .probs-block.expanded .prob-row.extra { display: grid; }
    .prob-name { font-size: 0.8rem; color: var(--ink-secondary); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
    .prob-row.top .prob-name { color: var(--ink); font-weight: 600; }
    .prob-track { height: 7px; border-radius: 999px; background: var(--track-bg); overflow: hidden; }
    .prob-fill { height: 100%; width: 0%; border-radius: 999px; background: var(--ink-tertiary); transition: width 0.42s cubic-bezier(0.22, 1, 0.36, 1); }
    .prob-row.top .prob-fill { background: var(--primary); }
    .prob-pct { text-align: right; font-family: var(--font-mono); font-size: 0.76rem; color: var(--ink-tertiary); }
    .prob-row.top .prob-pct { color: var(--primary); font-weight: 600; }

    .spectral-block { margin-top: 1rem; background: var(--surface-2); border: 1px solid var(--hairline); border-radius: 14px; padding: 0.85rem 1rem; }
    .spectral-head { display: flex; align-items: center; justify-content: space-between; margin-bottom: 0.5rem; gap: 0.5rem; flex-wrap: wrap; }
    .spectral-legend { display: inline-flex; align-items: center; gap: 0.8rem; font-size: 0.72rem; color: var(--ink-tertiary); }
    .leg-swatch { display: inline-flex; align-items: center; gap: 0.3rem; }
    .leg-line { width: 14px; height: 2.5px; border-radius: 2px; display: inline-block; }
    .spectral-svg { width: 100%; height: 108px; display: block; }

    /* ==================== WORKSPACE 3: LIVE SATELLITE MAP ==================== */
    .map-workbench { max-width: 1320px; margin: 0 auto; display: flex; flex-direction: column; gap: 1rem; }
    .map-toolbar { padding: 0.95rem 1.15rem; display: flex; flex-direction: column; gap: 0.75rem; }
    .toolbar-row { display: flex; align-items: center; justify-content: space-between; gap: 0.75rem; flex-wrap: wrap; }
    .search-box {
      display: flex; align-items: center; flex: 1; min-width: 240px; max-width: 400px;
      background: var(--surface-2); border: 1px solid var(--hairline); border-radius: 999px;
      padding: 0.25rem 0.32rem 0.25rem 0.9rem; gap: 0.45rem;
    }
    .search-box:focus-within { border-color: var(--primary); box-shadow: 0 0 0 3px var(--primary-tint); }
    .search-box input { border: none; background: transparent; outline: none; flex: 1; font: inherit; font-size: 0.83rem; color: var(--ink); }
    .search-box input::placeholder { color: var(--ink-tertiary); }
    .search-go {
      border: 1px solid var(--hairline); background: var(--surface-solid); color: var(--ink-secondary);
      font: inherit; font-size: 0.76rem; font-weight: 600; padding: 0.34rem 0.82rem; border-radius: 999px; cursor: pointer;
    }
    .search-go:hover { color: var(--primary); border-color: var(--primary-border); }

    .mode-pills { display: inline-flex; align-items: center; background: var(--surface-2); border: 1px solid var(--hairline); border-radius: 999px; padding: 3px; gap: 2px; }
    .mode-pill {
      border: none; background: transparent; color: var(--ink-secondary); font: inherit; font-size: 0.78rem;
      font-weight: 500; padding: 0.36rem 0.78rem; border-radius: 999px; cursor: pointer; transition: all 0.15s ease; white-space: nowrap;
    }
    .mode-pill.active { background: var(--surface-solid); color: var(--primary); font-weight: 600; box-shadow: 0 0 0 1px var(--primary-border); }
    .map-cta { padding: 0.56rem 1.28rem; font-size: 0.84rem; }

    .presets-strip { display: flex; align-items: center; gap: 0.42rem; flex-wrap: wrap; padding-top: 0.6rem; border-top: 1px solid var(--hairline); }
    .presets-label { font-family: var(--font-mono); font-size: 0.71rem; font-weight: 600; text-transform: uppercase; letter-spacing: 0.04em; color: var(--ink-tertiary); margin-right: 0.25rem; }
    .preset-chip {
      border: 1px solid var(--hairline); background: var(--surface-2); color: var(--ink-secondary);
      font: inherit; font-size: 0.75rem; font-weight: 500; padding: 0.27rem 0.72rem; border-radius: 999px;
      cursor: pointer; display: inline-flex; align-items: center; gap: 0.38rem; transition: all 0.15s ease;
    }
    .preset-chip:hover { border-color: var(--primary-border); background: var(--primary-tint); color: var(--primary); }
    .preset-dot { width: 7px; height: 7px; border-radius: 999px; }

    .map-split { display: grid; grid-template-columns: minmax(0, 1.52fr) minmax(370px, 1fr); gap: 1.15rem; align-items: start; }
    @media (max-width: 980px) { .map-split { grid-template-columns: 1fr; } }

    .map-stage-card { overflow: hidden; position: relative; }
    #satMap { width: 100%; height: 585px; background: #020617; cursor: crosshair; z-index: 1; }
    .map-overlay-bar {
      position: absolute; bottom: 58px; left: 14px; right: 14px; z-index: 500;
      display: flex; align-items: center; justify-content: space-between; gap: 0.65rem; pointer-events: none; flex-wrap: wrap;
    }
    .map-float-pill {
      pointer-events: auto; background: var(--float-bg); backdrop-filter: blur(12px);
      border: 1px solid var(--hairline-strong); border-radius: 999px; padding: 0.36rem 0.85rem;
      font-size: 0.75rem; color: var(--ink); font-weight: 500; font-family: var(--font-mono);
      box-shadow: 0 8px 24px rgba(0, 0, 0, 0.3); display: inline-flex; align-items: center; gap: 0.5rem;
    }
    .opacity-ctrl { font-family: var(--font-sans); font-size: 0.74rem; color: var(--ink-secondary); }
    .opacity-ctrl input[type="range"] { width: 76px; accent-color: var(--primary); }

    .layer-float {
      position: absolute; top: 12px; right: 12px; z-index: 500;
      background: var(--float-bg); backdrop-filter: blur(12px); border: 1px solid var(--hairline-strong);
      border-radius: 999px; padding: 3px; display: inline-flex; gap: 2px; box-shadow: 0 6px 18px rgba(0, 0, 0, 0.25);
    }
    .layer-btn { border: none; background: transparent; color: var(--ink-secondary); font: inherit; font-size: 0.73rem; font-weight: 600; padding: 0.28rem 0.66rem; border-radius: 999px; cursor: pointer; }
    .layer-btn.active { background: var(--primary-solid); color: #ffffff; }

    .map-legend { padding: 0.7rem 1rem; background: var(--surface-2); border-top: 1px solid var(--hairline); display: flex; align-items: center; flex-wrap: wrap; gap: 0.5rem 0.88rem; }
    .legend-item { display: inline-flex; align-items: center; gap: 0.35rem; font-size: 0.73rem; color: var(--ink-secondary); font-weight: 500; }
    .legend-swatch { width: 10px; height: 10px; border-radius: 3px; display: inline-block; }

    .inspector-card { padding: 1.3rem 1.35rem; min-height: 585px; display: flex; flex-direction: column; }
    .inspector-empty { flex: 1; display: flex; flex-direction: column; align-items: center; justify-content: center; text-align: center; padding: 2rem 1rem; color: var(--ink-secondary); }
    .empty-icon { width: 56px; height: 56px; border-radius: 16px; background: var(--primary-tint); border: 1px solid var(--primary-border); color: var(--primary); display: grid; place-items: center; margin-bottom: 1rem; }
    .inspector-empty h3 { font-family: var(--font-display); font-size: 1.06rem; font-weight: 700; color: var(--ink); margin-bottom: 0.4rem; }
    .inspector-empty p { font-size: 0.84rem; max-width: 310px; }

    .loading-panel { display: none; flex: 1; flex-direction: column; align-items: center; justify-content: center; text-align: center; padding: 2.5rem 1rem; gap: 0.9rem; }
    .loading-panel.visible { display: flex; }
    .spinner { width: 40px; height: 40px; border-radius: 999px; border: 3px solid var(--primary-tint); border-top-color: var(--primary); animation: spin 0.85s linear infinite; }
    @keyframes spin { to { transform: rotate(360deg); } }
    .loading-title { font-family: var(--font-display); font-size: 0.96rem; font-weight: 600; color: var(--ink); }
    .loading-sub { font-size: 0.79rem; color: var(--ink-tertiary); max-width: 300px; }

    .scene-meta-bar { display: flex; flex-wrap: wrap; gap: 0.4rem; margin-bottom: 0.95rem; }
    .meta-tag { display: inline-flex; align-items: center; gap: 0.3rem; background: var(--surface-2); border: 1px solid var(--hairline); border-radius: 999px; padding: 0.22rem 0.62rem; font-family: var(--font-mono); font-size: 0.7rem; font-weight: 600; color: var(--ink-secondary); }
    .meta-tag.accent { background: var(--primary-tint); border-color: var(--primary-border); color: var(--primary); }

    .grid-summary-bar { height: 11px; border-radius: 999px; overflow: hidden; display: flex; background: var(--track-bg); margin: 0.75rem 0 0.85rem; }
    .grid-summary-seg { height: 100%; transition: width 0.35s ease; }

    .comp-table { display: flex; flex-direction: column; gap: 0.45rem; margin-bottom: 1rem; }
    .comp-row { display: grid; grid-template-columns: 12px 1fr auto auto; align-items: center; gap: 0.55rem; font-size: 0.8rem; padding: 0.36rem 0.6rem; border-radius: 9px; background: var(--surface-2); border: 1px solid var(--hairline); }
    .comp-name { font-weight: 600; color: var(--ink); }
    .comp-area { font-family: var(--font-mono); color: var(--ink-secondary); font-size: 0.74rem; }
    .comp-share { font-family: var(--font-mono); font-weight: 700; color: var(--primary); min-width: 42px; text-align: right; }

    .mini-grid-wrap { margin-top: 0.4rem; padding-top: 0.85rem; border-top: 1px solid var(--hairline); }
    .mini-grid-title { font-family: var(--font-mono); font-size: 0.69rem; font-weight: 600; color: var(--ink-tertiary); text-transform: uppercase; letter-spacing: 0.05em; margin-bottom: 0.55rem; }
    .mini-grid { display: grid; gap: 4px; max-width: 240px; margin: 0 auto 0.9rem; }
    .mini-cell { position: relative; aspect-ratio: 1; border-radius: 8px; overflow: hidden; cursor: pointer; border: 2px solid transparent; transition: transform 0.14s ease, border-color 0.14s ease; }
    .mini-cell:hover { transform: scale(1.04); }
    .mini-cell.selected { border-color: var(--primary); box-shadow: 0 0 12px var(--primary-tint); }
    .mini-cell img { width: 100%; height: 100%; object-fit: cover; display: block; image-rendering: pixelated; }
    .mini-cell-badge { position: absolute; bottom: 3px; left: 3px; right: 3px; font-size: 0.61rem; font-weight: 700; color: #fff; text-align: center; padding: 1px 3px; border-radius: 4px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; text-shadow: 0 1px 2px rgba(0, 0, 0, 0.55); }
    .cell-detail-box { background: var(--surface-2); border: 1px solid var(--hairline); border-radius: 13px; padding: 0.8rem 0.92rem; font-size: 0.81rem; }
    .map-actions-footer { margin-top: 1rem; display: flex; align-items: center; justify-content: space-between; gap: 0.6rem; flex-wrap: wrap; }
  </style>
</head>
<body>
  <header>
    <div class="nav-inner">
      <a class="brand" href="#" id="brandLink">
        <span class="brand-icon" aria-hidden="true">
          <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <circle cx="12" cy="12" r="9"/>
            <path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/>
          </svg>
        </span>
        <span>Sentinel-2 Land-Cover Classification</span>
        <span class="brand-status" id="modelStatusPill"><span class="pulse-dot"></span>ONLINE</span>
      </a>

      <nav class="nav-segmented" aria-label="Workspace mode">
        <button type="button" class="nav-tab active" data-tab="landing" id="tabBtnLanding">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <circle cx="12" cy="12" r="10"/><path d="M2 12h20"/><path d="M12 2a15 15 0 0 1 4 10 15 15 0 0 1-4 10 15 15 0 0 1-4-10 15 15 0 0 1 4-10z"/>
          </svg>
          Overview
        </button>
        <button type="button" class="nav-tab" data-tab="upload" id="tabBtnUpload">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/>
            <polyline points="17 8 12 3 7 8"/><line x1="12" y1="3" x2="12" y2="15"/>
          </svg>
          GeoTIFF Studio
        </button>
        <button type="button" class="nav-tab" data-tab="map" id="tabBtnMap">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <polygon points="1 6 1 22 8 18 16 22 23 18 23 2 16 6 8 2 1 6"/>
            <line x1="8" y1="2" x2="8" y2="18"/><line x1="16" y1="6" x2="16" y2="22"/>
          </svg>
          Live Satellite Map
        </button>
      </nav>

      <div class="nav-right">
        <button type="button" class="icon-btn" id="themeToggleBtn" title="Switch Dark / Light mode" aria-label="Toggle theme">
          <svg id="iconSun" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <circle cx="12" cy="12" r="5"/><line x1="12" y1="1" x2="12" y2="3"/><line x1="12" y1="21" x2="12" y2="23"/>
            <line x1="4.22" y1="4.22" x2="5.64" y2="5.64"/><line x1="18.36" y1="18.36" x2="19.78" y2="19.78"/>
            <line x1="1" y1="12" x2="3" y2="12"/><line x1="21" y1="12" x2="23" y2="12"/>
            <line x1="4.22" y1="19.78" x2="5.64" y2="18.36"/><line x1="18.36" y1="5.64" x2="19.78" y2="4.22"/>
          </svg>
          <svg id="iconMoon" width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" style="display:none;">
            <path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/>
          </svg>
        </button>
        <a class="nav-docs-link" href="/docs" target="_blank" rel="noopener">API Docs</a>
      </div>
    </div>
  </header>

  <main>
    <!-- ==================== WORKSPACE 1: FLAGSHIP LANDING PAGE ==================== -->
    <div class="tab-pane active" id="paneLanding">
      <!-- 1. CINEMATIC ORBITAL HERO -->
      <section class="lp-hero-wrap">
        <div class="container">
          <div class="lp-hero-grid">
            <div>
              <div class="section-eyebrow">
                <span class="pulse-dot"></span>
                DEPI CAPSTONE · SENTINEL-2 MSI · 13 BANDS · LIVE STAC
              </div>
              <h1 class="hero-headline">
                See Earth Beyond<br />
                <span class="title-grad">Human Vision.</span>
              </h1>
              <p class="hero-lead">
                An end-to-end 13-band multispectral deep learning system trained on 27,000 Sentinel-2 satellite patches.
                Classify local 16-bit GeoTIFFs in milliseconds or stream live orbital grids anywhere on the planet with zero API keys.
              </p>

              <div class="hero-cta-row">
                <button type="button" class="btn-primary" id="heroOpenMapBtn">
                  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2">
                    <polygon points="1 6 1 22 8 18 16 22 23 18 23 2 16 6 8 2 1 6"/>
                    <line x1="8" y1="2" x2="8" y2="18"/><line x1="16" y1="6" x2="16" y2="22"/>
                  </svg>
                  Launch Live Satellite Map
                </button>
                <button type="button" class="btn-ghost" id="heroOpenUploadBtn">
                  <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/>
                    <polyline points="17 8 12 3 7 8"/><line x1="12" y1="3" x2="12" y2="15"/>
                  </svg>
                  Open GeoTIFF Studio
                </button>
                <a class="hero-link-scroll" href="#secLiveDemo">
                  Try Live Demo
                  <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <line x1="12" y1="5" x2="12" y2="19"/><polyline points="19 12 12 19 5 12"/>
                  </svg>
                </a>
              </div>

              <div class="hero-spec-strip">
                <span class="hero-spec-item"><span class="spec-check">✓</span> 97.53% Held-Out Test Acc</span>
                <span class="hero-spec-item"><span class="spec-check">✓</span> 114K-Param Compact CNN</span>
                <span class="hero-spec-item"><span class="spec-check">✓</span> AWS + Planetary Computer Failover</span>
                <span class="hero-spec-item"><span class="spec-check">✓</span> 17/17 Automated Tests</span>
              </div>
            </div>

            <div class="globe-stage">
              <div class="globe-frame">
                <div class="globe-aura"></div>
                <div class="globe-ring"></div>
                <div class="globe-ring-inner"></div>
                <div class="globe-hud-top">
                  <span class="hud-chip">ORBIT · 786 KM SSO</span>
                  <span class="hud-chip">GSD · 10M / PX</span>
                </div>
                <canvas id="earthGlobeCanvas" width="840" height="840" aria-label="Interactive 3D Earth Globe"></canvas>
                <div class="globe-hud-bot">
                  <span class="hud-chip">DRAG TO ORBIT</span>
                  <span class="hud-chip">SWATH · 290 KM</span>
                </div>
              </div>
              <div class="globe-jump-row" id="globeJumpRow"></div>
            </div>
          </div>
        </div>
      </section>

      <!-- 2. PRECISION TELEMETRY METRICS STRIP -->
      <section class="lp-section-tight reveal">
        <div class="container">
          <div class="glass-card metrics-strip">
            <div class="metric-cell">
              <div class="metric-num accent" data-count="97.53" data-suffix="%" data-decimals="2" id="mTestAcc">97.53%</div>
              <div class="metric-lbl">Held-Out Test Accuracy</div>
              <div class="metric-sub">3,950 / 4,050 unseen patches</div>
            </div>
            <div class="metric-cell">
              <div class="metric-num" data-count="0.9741" data-decimals="4" id="mMacroF1">0.9741</div>
              <div class="metric-lbl">Macro F1-Score</div>
              <div class="metric-sub">Balanced across 10 classes</div>
            </div>
            <div class="metric-cell">
              <div class="metric-num" data-count="27000" data-decimals="0">27,000</div>
              <div class="metric-lbl">Audited GeoTIFF Patches</div>
              <div class="metric-sub">0 corrupt · 0 NaN · 0 duplicates</div>
            </div>
            <div class="metric-cell">
              <div class="metric-num" data-count="114378" data-decimals="0" id="mParams">114,378</div>
              <div class="metric-lbl">Model Parameters</div>
              <div class="metric-sub">460 KB verified checkpoint</div>
            </div>
            <div class="metric-cell">
              <div class="metric-num">13 Bands</div>
              <div class="metric-lbl">443nm → 2190nm MSI</div>
              <div class="metric-sub">Visible · Red-Edge · NIR · SWIR</div>
            </div>
          </div>
        </div>
      </section>

      <!-- 3. INTERACTIVE EMBEDDED LIVE DEMO SHOWCASE -->
      <section class="lp-section reveal" id="secLiveDemo">
        <div class="container">
          <div style="margin-bottom:2rem;">
            <div class="section-eyebrow">INTERACTIVE LIVE INFERENCE</div>
            <h2 class="section-title">Experience 13-Band Classification Live</h2>
            <p class="section-subtitle">
              Click any real held-out EuroSAT-MS Sentinel-2 patch below to invoke our FastAPI inference engine right on this page and toggle between RGB, False-Color NIR, SWIR, and NDVI thermal composites.
            </p>
          </div>

          <div class="glass-card showcase-window">
            <div class="window-chrome">
              <div class="chrome-dots">
                <span class="chrome-dot" style="background:#ef4444"></span>
                <span class="chrome-dot" style="background:#f59e0b"></span>
                <span class="chrome-dot" style="background:#22c55e"></span>
              </div>
              <div class="chrome-title">
                <span class="pulse-dot"></span>
                POST /predict/sample/… · baseline_no_augmentation_best.pt (Epoch 29)
              </div>
              <button type="button" class="btn-ghost" style="padding:0.36rem 0.85rem;font-size:0.75rem;" id="demoJumpUploadBtn">
                Upload Your Own .tif →
              </button>
            </div>

            <div class="showcase-body">
              <div class="showcase-sidebar">
                <div class="side-label">Real EuroSAT-MS Test Patches</div>
                <button type="button" class="demo-sample-btn active" data-sample="sample_forest.tif">
                  <div class="ds-top"><span>Forest Canopy</span><span class="class-dot" style="background:#15803d"></span></div>
                  <div class="ds-meta">Normandy, FR · 48.96°N, 0.89°E</div>
                </button>
                <button type="button" class="demo-sample-btn" data-sample="sample_residential.tif">
                  <div class="ds-top"><span>Residential Grid</span><span class="class-dot" style="background:#dc2626"></span></div>
                  <div class="ds-meta">Madrid, ES · 40.41°N, 3.85°W</div>
                </button>
                <button type="button" class="demo-sample-btn" data-sample="sample_sealake.tif">
                  <div class="ds-top"><span>Sea / Lake Basin</span><span class="class-dot" style="background:#1d4ed8"></span></div>
                  <div class="ds-meta">Antwerp, BE · 51.36°N, 4.24°E</div>
                </button>
                <div style="margin-top:auto;padding-top:0.85rem;border-top:1px solid var(--hairline);font-size:0.76rem;color:var(--ink-tertiary);line-height:1.5;">
                  Every click executes real PyTorch CPU inference on a 13-band <code>uint16</code> GeoTIFF — zero pre-canned mock outputs.
                </div>
              </div>

              <div class="showcase-stage">
                <div class="demo-main-grid">
                  <div class="viewer-box">
                    <div class="demo-preview-frame">
                      <img id="lpDemoImg" alt="Live Sentinel-2 sample preview" />
                    </div>
                    <div class="band-toggle" id="lpBandToggle">
                      <button type="button" class="band-btn active" data-mode="rgb">RGB</button>
                      <button type="button" class="band-btn" data-mode="false_color_nir">NIR</button>
                      <button type="button" class="band-btn" data-mode="swir">SWIR</button>
                      <button type="button" class="band-btn" data-mode="ndvi_map">NDVI</button>
                    </div>
                  </div>

                  <div>
                    <div class="result-eyebrow">Real-Time Neural Inference Output</div>
                    <div class="result-class">
                      <span class="class-dot" id="lpPredDot"></span>
                      <span id="lpPredClass">Loading live sample…</span>
                    </div>
                    <div class="confidence-pill" id="lpPredConf">—</div>

                    <div class="kpi-strip">
                      <div class="kpi-card">
                        <div class="kpi-label">Mean NDVI</div>
                        <div class="kpi-val" id="lpNdvi">—</div>
                      </div>
                      <div class="kpi-card">
                        <div class="kpi-label">Mean NDWI</div>
                        <div class="kpi-val" id="lpNdwi">—</div>
                      </div>
                      <div class="kpi-card">
                        <div class="kpi-label">CPU Latency</div>
                        <div class="kpi-val" id="lpMs">—</div>
                      </div>
                    </div>

                    <div class="spectral-block" style="margin-top:0.95rem;">
                      <div class="spectral-head">
                        <span class="probs-title">Live 13-Band Reflectance vs Class Reference</span>
                        <div class="spectral-legend">
                          <span class="leg-swatch"><span class="leg-line" style="background:var(--primary)"></span> Patch</span>
                          <span class="leg-swatch"><span class="leg-line" style="border-top:2px dashed #94a3b8;height:0"></span> EuroSAT Mean</span>
                        </div>
                      </div>
                      <svg class="spectral-svg" id="lpSpectralSvg" viewBox="0 0 520 108" preserveAspectRatio="none"></svg>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      <!-- 4. CAPABILITIES ASYMMETRIC BENTO GRID -->
      <section class="lp-section reveal" id="secCapabilities">
        <div class="container">
          <div class="section-eyebrow">SYSTEM CAPABILITIES</div>
          <h2 class="section-title">Engineered for Real Remote-Sensing Workflows</h2>
          <p class="section-subtitle">
            Every layer — from atmospheric radiative transfer to multi-band Cloud-Optimized GeoTIFF streaming — is built for scientific accuracy and instant visual clarity.
          </p>

          <div class="cap-bento">
            <!-- Bento 1 (2-col wide): Live Global Satellite Map & Grid Scan -->
            <div class="glass-card spotlight-card cap-card cap-wide">
              <div class="cap-split">
                <div>
                  <div class="cap-icon">
                    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                      <polygon points="1 6 1 22 8 18 16 22 23 18 23 2 16 6 8 2 1 6"/>
                      <line x1="8" y1="2" x2="8" y2="18"/><line x1="16" y1="6" x2="16" y2="22"/>
                    </svg>
                  </div>
                  <h3 class="cap-title">Live Orbital Map &amp; Multi-Patch Grid Scans</h3>
                  <p class="cap-desc">
                    Click any coordinate on Earth to stream real Sentinel-2 L2A Cloud-Optimized GeoTIFFs from <strong>AWS Earth Search</strong> (with automatic failover to <strong>Microsoft Planetary Computer</strong>). Scan contiguous <strong>2×2, 3×3, or 4×4 grids</strong> (up to 6.55 km²) in a single windowed band pass, compute per-class area in km², and export any patch as a georeferenced 13-band <code>.tif</code>.
                  </p>
                  <div style="margin-top:1.15rem;">
                    <button type="button" class="btn-primary" style="padding:0.58rem 1.2rem;font-size:0.83rem;" id="capOpenMapBtn">
                      Launch Satellite Map →
                    </button>
                  </div>
                </div>

                <div class="mock-grid-visual" aria-hidden="true">
                  <div class="mock-tile" style="background:linear-gradient(135deg,#15803d,#166534)">Forest</div>
                  <div class="mock-tile" style="background:linear-gradient(135deg,#15803d,#14532d)">Forest</div>
                  <div class="mock-tile" style="background:linear-gradient(135deg,#0284c7,#0369a1)">River</div>
                  <div class="mock-tile" style="background:linear-gradient(135deg,#10b981,#059669)">Pasture</div>
                  <div class="mock-tile" style="background:linear-gradient(135deg,#d97706,#b45309)">Crop</div>
                  <div class="mock-tile" style="background:linear-gradient(135deg,#dc2626,#991b1b)">Urban</div>
                  <div class="mock-tile" style="background:linear-gradient(135deg,#d97706,#92400e)">Crop</div>
                  <div class="mock-tile" style="background:linear-gradient(135deg,#475569,#334155)">Hwy</div>
                  <div class="mock-tile" style="background:linear-gradient(135deg,#dc2626,#b91c1c)">Urban</div>
                </div>
              </div>
            </div>

            <!-- Bento 2 (1-col): BOA -> TOA Physics Calibration -->
            <div class="glass-card spotlight-card cap-card">
              <div>
                <div class="cap-icon">
                  <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M4.93 4.93l1.41 1.41m11.32 11.32 1.41 1.41M2 12h2m16 0h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"/>
                  </svg>
                </div>
                <h3 class="cap-title">BOA → TOA Radiative Transfer</h3>
                <p class="cap-desc">
                  Bridges live Sentinel-2 Level-2A surface reflectance to EuroSAT-MS Level-1C top-of-atmosphere distribution by restoring Rayleigh path radiance (B1–B4) and 945nm H₂O transmittance (B9).
                </p>
              </div>
              <div class="formula-box">
                L<sub>TOA</sub>(λ) = τ(λ) · L<sub>BOA</sub>(λ) + L<sub>path</sub>(λ)
                <div class="formula-sub">Validated live on 2025–2026 Sentinel-2 granules (98.8%–100% accuracy)</div>
              </div>
            </div>

            <!-- Bento 3 (1-col): Strict Validation & Zero Leakage -->
            <div class="glass-card spotlight-card cap-card">
              <div>
                <div class="cap-icon">
                  <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>
                    <polyline points="9 12 11 14 15 10"/>
                  </svg>
                </div>
                <h3 class="cap-title">Zero-Leakage ML Discipline</h3>
                <p class="cap-desc">
                  Train-only per-band normalization locked inside every checkpoint, strict GeoTIFF guards (13 bands, 64×64, finite pixels, path-traversal protection), and one-time SHA-256 verified held-out evaluation.
                </p>
              </div>
              <div class="arch-flow">
                <span class="arch-node accent">17/17 pytest</span>
                <span class="arch-node">SHA-256 Lock</span>
                <span class="arch-node">Train-Only Stats</span>
              </div>
            </div>

            <!-- Bento 4 (2-col wide): Interactive 13-Band Spectrum Explorer -->
            <div class="glass-card spotlight-card cap-card cap-wide">
              <div>
                <div style="display:flex;align-items:center;justify-content:space-between;gap:1rem;flex-wrap:wrap;margin-bottom:0.4rem;">
                  <h3 class="cap-title" style="margin-bottom:0;">Interactive 13-Band Sentinel-2 MSI Spectrum</h3>
                  <span class="meta-tag accent">Hover or click any band</span>
                </div>
                <p class="cap-desc">
                  Unlike RGB cameras that only see 3 visible bands, Sentinel-2 captures 10 invisible infrared &amp; atmospheric channels that separate dense forest, crops, highways, and water bodies cleanly.
                </p>
              </div>
              <div class="spectrum-explorer-bars" id="lpSpectrumBars"></div>
              <div class="band-readout-pill" id="lpBandReadout">
                <span><strong style="color:var(--primary);font-family:var(--font-mono);">B8 · NIR (842 nm)</strong> — Vegetation biomass &amp; chlorophyll reflectance</span>
                <span style="font-family:var(--font-mono);font-size:0.74rem;color:var(--ink-tertiary);">10m GSD · Used in NDVI &amp; NDWI</span>
              </div>
            </div>
          </div>
        </div>
      </section>

      <!-- 5. END-TO-END ENGINEERING PIPELINE (PHASES 0-7) -->
      <section class="lp-section reveal" id="secPipeline">
        <div class="container">
          <div class="section-eyebrow">REPRODUCIBLE ML LIFECYCLE</div>
          <h2 class="section-title">From Raw Satellite Archive to Live Orbital API</h2>
          <p class="section-subtitle">
            Executed across 7 disciplined DEPI engineering phases with strict train/validation/test isolation and reproducible configs.
          </p>

          <div class="pipeline-grid">
            <div class="glass-card pipe-step">
              <div class="pipe-num">PHASE 01</div>
              <div class="pipe-title">27K Data Audit &amp; EDA</div>
              <div class="pipe-desc">Verified all 27,000 GeoTIFFs: exact (13, 64, 64) uint16 shape, zero NaN/Inf, zero pixel duplicates.</div>
            </div>
            <div class="glass-card pipe-step">
              <div class="pipe-num">PHASE 02</div>
              <div class="pipe-title">Stratified Split &amp; Stats</div>
              <div class="pipe-desc">Deterministic 70/15/15 split (seed=42) with train-only per-band mean &amp; std saved in manifests.</div>
            </div>
            <div class="glass-card pipe-step">
              <div class="pipe-num">PHASE 03</div>
              <div class="pipe-title">13-Band Baseline CNN</div>
              <div class="pipe-desc">3-block Conv-BN-ReLU-Pool network (114,378 params) trained with AdamW &amp; early stopping.</div>
            </div>
            <div class="glass-card pipe-step">
              <div class="pipe-num">PHASE 04</div>
              <div class="pipe-title">Validation Comparison</div>
              <div class="pipe-desc">Benchmarked Baseline (aug on/off) vs ResidualCNN (311K) strictly on validation macro-F1.</div>
            </div>
            <div class="glass-card pipe-step">
              <div class="pipe-num">PHASE 05</div>
              <div class="pipe-title">One-Time Test Eval</div>
              <div class="pipe-desc">Unlocked 4,050 held-out patches once: 97.53% accuracy, 0.9741 macro-F1, full error audit.</div>
            </div>
            <div class="glass-card pipe-step">
              <div class="pipe-num">PHASE 06–07</div>
              <div class="pipe-title">FastAPI &amp; Live STAC Map</div>
              <div class="pipe-desc">Production inference engine, live Sentinel-2 COG map + grid scans, automated tests &amp; UI.</div>
            </div>
          </div>
        </div>
      </section>

      <!-- 6. VERIFIED SCIENTIFIC BENCHMARKS & CONFUSION MATRIX -->
      <section class="lp-section reveal" id="secBenchmarks">
        <div class="container">
          <div class="section-eyebrow">VERIFIED EVALUATION · PHASE 4 &amp; 5</div>
          <h2 class="section-title">Transparent Metrics &amp; Real Confusion Matrix</h2>
          <p class="section-subtitle">
            Every figure below is loaded dynamically from our committed Phase 4 &amp; Phase 5 evaluation artifacts — no cherry-picked numbers.
          </p>

          <div class="bench-grid">
            <!-- Left: All 10 Classes Test F1 -->
            <div class="glass-card bench-card">
              <div style="display:flex;align-items:center;justify-content:space-between;gap:0.5rem;">
                <div>
                  <h3 class="cap-title" style="font-size:1.12rem;margin-bottom:0.15rem;">Per-Class Held-Out Test F1-Score</h3>
                  <p style="font-size:0.78rem;color:var(--ink-tertiary);">4,050 unseen patches · 100 total misclassifications</p>
                </div>
                <span class="meta-tag accent">MACRO F1 · 0.9741</span>
              </div>
              <div class="f1-mini-list" id="lpClassF1List"></div>

              <div style="padding-top:0.9rem;border-top:1px solid var(--hairline);">
                <div class="side-label">Selected Architecture — BaselineCNN (114,378 Params)</div>
                <div class="arch-flow">
                  <span class="arch-node accent">13×64×64</span><span class="arch-arrow">→</span>
                  <span class="arch-node">Conv3×3 (32)</span><span class="arch-arrow">→</span>
                  <span class="arch-node">Conv3×3 (64)</span><span class="arch-arrow">→</span>
                  <span class="arch-node">Conv3×3 (128)</span><span class="arch-arrow">→</span>
                  <span class="arch-node">GAP</span><span class="arch-arrow">→</span>
                  <span class="arch-node">FC 128 + Drop 0.3</span><span class="arch-arrow">→</span>
                  <span class="arch-node accent">10 Classes</span>
                </div>
              </div>
            </div>

            <!-- Right: Phase 4 Comparison + Zoomable Real Confusion Matrix -->
            <div class="glass-card bench-card">
              <div style="display:flex;align-items:center;justify-content:space-between;gap:0.5rem;">
                <h3 class="cap-title" style="font-size:1.12rem;margin-bottom:0;">Phase 4 Model Comparison</h3>
                <span class="meta-tag">VALIDATION ONLY</span>
              </div>
              <div class="exp-table" id="lpExperimentsList"></div>

              <div>
                <div class="side-label" style="margin-bottom:0.45rem;">Phase 5 Held-Out Confusion Matrix (Click to Expand)</div>
                <div class="cm-thumb-wrap" id="cmZoomTrigger">
                  <img src="/assets/figures/phase5_confusion_matrix.png" alt="Phase 5 Held-Out Test Confusion Matrix" loading="lazy" />
                  <span class="cm-zoom-hint">Click to zoom ⤢</span>
                </div>
              </div>
            </div>
          </div>

          <div class="glass-card insights-strip">
            <div>
              <div class="insight-title">Strongest Separation</div>
              <div class="insight-body"><strong>SeaLake (1.0000 F1)</strong> achieved zero errors across 450 test patches, followed closely by <strong>Forest (0.9945)</strong> and <strong>Residential (0.9911)</strong>.</div>
            </div>
            <div>
              <div class="insight-title">Primary Error Patterns</div>
              <div class="insight-body">Largest confusion pair is <strong>PermanentCrop ↔ AnnualCrop</strong> (17 errors), plus narrow linear features like <strong>Highway</strong> (0.9484 F1) and <strong>River</strong> (0.9701 F1).</div>
            </div>
            <div>
              <div class="insight-title">Honest Domain Boundaries</div>
              <div class="insight-body">Trained on European EuroSAT-MS scenes; live map inspections outside Europe (e.g. Egypt) automatically surface a transparent regional domain-shift notice.</div>
            </div>
          </div>
        </div>
      </section>

      <!-- 7. CLOSING ORBITAL CTA BANNER -->
      <section class="lp-section reveal">
        <div class="container">
          <div class="glass-card closing-banner">
            <div class="section-eyebrow" style="margin-bottom:0;">READY FOR LIFTOFF</div>
            <h2>Start Classifying Earth from Orbit.</h2>
            <p>
              Explore live 10-meter Sentinel-2 satellite grids anywhere on the globe, or inspect local 13-band GeoTIFF patches with instant spectral analytics.
            </p>
            <div style="display:flex;align-items:center;justify-content:center;gap:0.85rem;flex-wrap:wrap;margin-top:0.4rem;">
              <button type="button" class="btn-primary" id="closingMapBtn">Launch Live Satellite Map →</button>
              <button type="button" class="btn-ghost" id="closingUploadBtn">Open GeoTIFF Studio</button>
              <a class="btn-ghost" href="/docs" target="_blank" rel="noopener">Explore REST API</a>
            </div>
          </div>
        </div>
      </section>

      <!-- STRUCTURED 3-COLUMN FOOTER -->
      <footer>
        <div class="footer-inner">
          <div class="footer-col">
            <div class="brand" style="margin-bottom:0.7rem;">
              <span class="brand-icon" aria-hidden="true">
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/>
                </svg>
              </span>
              <span>Sentinel-2 Land-Cover Classification</span>
            </div>
            <p style="font-size:0.84rem;color:var(--ink-secondary);max-width:390px;line-height:1.6;">
              Digital Egypt Pioneers Initiative (DEPI) multispectral land-cover classification platform combining a compact 13-band PyTorch CNN with live Sentinel-2 Cloud-Optimized GeoTIFF streaming.
            </p>
          </div>
          <div class="footer-col">
            <h4>Workspaces</h4>
            <div class="footer-links">
              <button type="button" onclick="activateTab('landing')">Landing Overview</button>
              <button type="button" onclick="activateTab('upload')">13-Band GeoTIFF Studio</button>
              <button type="button" onclick="activateTab('map')">Live Satellite Map &amp; Grid Scan</button>
              <a href="/docs" target="_blank" rel="noopener">Swagger OpenAPI Docs</a>
            </div>
          </div>
          <div class="footer-col">
            <h4>Verified Stack</h4>
            <div class="footer-links" style="font-family:var(--font-mono);font-size:0.76rem;color:var(--ink-secondary);">
              <span>PyTorch · BaselineCNN (114.4K)</span>
              <span>FastAPI · Rasterio · NumPy</span>
              <span>AWS Earth Search + Planetary Computer</span>
              <span>Leaflet · cobe v2 WebGL Globe</span>
            </div>
          </div>
        </div>
        <div class="footer-bottom">
          <span>EUROSAT-MS (27,000 PATCHES) · SHA-256 VERIFIED CHECKPOINT</span>
          <span>SENTINEL-2 LAND-COVER INTELLIGENCE · DEPI PROJECT</span>
        </div>
      </footer>
    </div>

    <!-- ==================== WORKSPACE 2: GEOTIFF STUDIO ==================== -->
    <section class="tab-pane workspace-pad" id="paneUpload">
      <div class="upload-shell">
        <div class="section-head">
          <div class="section-eyebrow">LOCAL MULTISPECTRAL INFERENCE</div>
          <h1>13-Band GeoTIFF Studio</h1>
          <p>Drop any 64×64 Sentinel-2 GeoTIFF patch for instant classification, 4-mode spectral composites, and reflectance profiling.</p>
        </div>

        <section class="glass-card upload-card">
          <div class="dropzone" id="dropzone">
            <div class="drop-icon" aria-hidden="true">
              <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9">
                <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/>
                <polyline points="17 8 12 3 7 8"/><line x1="12" y1="3" x2="12" y2="15"/>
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
              <span>Try a verified EuroSAT-MS sample:</span>
            </div>
          </div>

          <div class="alert" id="alertBox"></div>

          <div class="result-section" id="resultSection">
            <div class="result-hero">
              <div class="viewer-box">
                <div class="preview-thumb">
                  <img id="previewImg" alt="Uploaded satellite image RGB preview" />
                </div>
                <div class="band-toggle" id="uploadBandToggle">
                  <button type="button" class="band-btn active" data-mode="rgb">RGB</button>
                  <button type="button" class="band-btn" data-mode="false_color_nir">NIR</button>
                  <button type="button" class="band-btn" data-mode="swir">SWIR</button>
                  <button type="button" class="band-btn" data-mode="ndvi_map">NDVI</button>
                </div>
              </div>

              <div class="result-copy">
                <div class="result-eyebrow">Predicted Land Cover</div>
                <div class="result-class">
                  <span class="class-dot" id="predDot"></span>
                  <span id="predClass">—</span>
                </div>
                <div class="confidence-pill" id="predConf">— Confidence</div>

                <div class="kpi-strip">
                  <div class="kpi-card">
                    <div class="kpi-label">Mean NDVI</div>
                    <div class="kpi-val" id="uploadNdvi">—</div>
                  </div>
                  <div class="kpi-card">
                    <div class="kpi-label">Mean NDWI</div>
                    <div class="kpi-val" id="uploadNdwi">—</div>
                  </div>
                  <div class="kpi-card">
                    <div class="kpi-label">Inference</div>
                    <div class="kpi-val" id="uploadMs">—</div>
                  </div>
                </div>
              </div>
            </div>

            <div class="probs-block" id="probsBlock">
              <div class="probs-header">
                <span class="probs-title">Top Predictions</span>
                <button type="button" class="toggle-all-btn" id="toggleAllBtn">Show all 10 classes</button>
              </div>
              <div class="prob-list" id="probList"></div>
            </div>

            <div class="spectral-block" id="uploadSpectralBlock">
              <div class="spectral-head">
                <span class="probs-title">13-Band Sentinel-2 Spectral Signature</span>
                <div class="spectral-legend">
                  <span class="leg-swatch"><span class="leg-line" style="background:var(--primary)"></span> Patch</span>
                  <span class="leg-swatch"><span class="leg-line" style="border-top:2px dashed #94a3b8;height:0"></span> Class Ref</span>
                </div>
              </div>
              <svg class="spectral-svg" id="uploadSpectralSvg" viewBox="0 0 520 112" preserveAspectRatio="none"></svg>
            </div>
          </div>
        </section>
      </div>
    </section>

    <!-- ==================== WORKSPACE 3: LIVE SATELLITE MAP ==================== -->
    <section class="tab-pane workspace-pad" id="paneMap">
      <div class="map-workbench">
        <div class="glass-card map-toolbar">
          <div class="toolbar-row">
            <div class="search-box">
              <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" style="color:var(--ink-tertiary)">
                <circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/>
              </svg>
              <input type="text" id="mapSearchInput" placeholder="Search place or paste lat, lon (e.g. 30.805, 30.955)" />
              <button type="button" class="search-go" id="mapSearchBtn">Go</button>
            </div>

            <div class="mode-pills" id="scanModePills" role="group" aria-label="Scan mode">
              <button type="button" class="mode-pill active" data-mode="single">Single Patch (640m)</button>
              <button type="button" class="mode-pill" data-mode="grid2">Grid 2×2</button>
              <button type="button" class="mode-pill" data-mode="grid3">Grid 3×3</button>
              <button type="button" class="mode-pill" data-mode="grid4">Grid 4×4</button>
            </div>

            <button type="button" class="btn-primary map-cta" id="mapInspectBtn">
              <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2">
                <circle cx="12" cy="12" r="3"/><path d="M12 2v3m0 14v3M2 12h3m14 0h3"/>
              </svg>
              <span id="mapInspectBtnLabel">Inspect Satellite Patch</span>
            </button>
          </div>

          <div class="presets-strip" id="presetsStrip">
            <span class="presets-label">Quick Locations:</span>
          </div>
        </div>

        <div class="map-split">
          <div class="glass-card map-stage-card">
            <div class="layer-float" id="layerSwitch">
              <button type="button" class="layer-btn active" data-layer="satellite">Satellite</button>
              <button type="button" class="layer-btn" data-layer="hybrid">Hybrid</button>
              <button type="button" class="layer-btn" data-layer="streets">Streets</button>
            </div>

            <div id="satMap"></div>

            <div class="map-overlay-bar">
              <div class="map-float-pill" id="coordsReadout">48.9584, 0.8936 · 640m × 640m</div>
              <div class="map-float-pill opacity-ctrl" id="opacityCtrlWrap" style="display:none;">
                <span>Overlay</span>
                <input type="range" id="overlayOpacity" min="0" max="85" value="48" />
              </div>
            </div>

            <div class="map-legend" id="mapLegend"></div>
          </div>

          <aside class="glass-card inspector-card">
            <div class="alert" id="mapAlertBox" style="margin-top:0;margin-bottom:0.85rem;"></div>

            <div class="inspector-empty" id="mapEmptyState">
              <div class="empty-icon">
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <circle cx="12" cy="12" r="10"/>
                  <line x1="2" y1="12" x2="22" y2="12"/>
                  <path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/>
                </svg>
              </div>
              <h3>Live Sentinel-2 Satellite Inspector</h3>
              <p>Click anywhere on the map (or pick a Quick Location above), choose <strong>Single Patch</strong> or <strong>Area Grid Scan</strong>, then press <strong>Inspect</strong> to stream live Sentinel-2 imagery.</p>
            </div>

            <div class="loading-panel" id="mapLoadingState">
              <div class="spinner"></div>
              <div class="loading-title" id="mapLoadingTitle">Streaming Sentinel-2 COGs...</div>
              <div class="loading-sub" id="mapLoadingSub">Querying AWS Earth Search (with Microsoft Planetary Computer failover) and running BOA → TOA calibration.</div>
            </div>

            <div id="mapSingleResult" style="display:none;">
              <div class="scene-meta-bar" id="mapSceneMeta"></div>
              <div class="alert warn" id="mapDomainWarn" style="margin-top:0;margin-bottom:0.85rem;display:none;"></div>

              <div class="result-hero" style="gap:1rem;">
                <div class="viewer-box">
                  <div class="preview-thumb" style="width:146px;height:146px;">
                    <img id="mapPreviewImg" alt="Live Sentinel-2 preview" />
                  </div>
                  <div class="band-toggle" id="mapBandToggle">
                    <button type="button" class="band-btn active" data-mode="rgb">RGB</button>
                    <button type="button" class="band-btn" data-mode="false_color_nir">NIR</button>
                    <button type="button" class="band-btn" data-mode="swir">SWIR</button>
                    <button type="button" class="band-btn" data-mode="ndvi_map">NDVI</button>
                  </div>
                </div>

                <div class="result-copy" style="min-width:165px;">
                  <div class="result-eyebrow">Live Classification</div>
                  <div class="result-class" style="font-size:1.38rem;">
                    <span class="class-dot" id="mapPredDot"></span>
                    <span id="mapPredClass">—</span>
                  </div>
                  <div class="confidence-pill" id="mapPredConf">—</div>

                  <div class="kpi-strip" style="grid-template-columns:repeat(2,minmax(0,1fr));">
                    <div class="kpi-card">
                      <div class="kpi-label">Surface NDVI</div>
                      <div class="kpi-val" id="mapNdvi">—</div>
                    </div>
                    <div class="kpi-card">
                      <div class="kpi-label">Surface NDWI</div>
                      <div class="kpi-val" id="mapNdwi">—</div>
                    </div>
                  </div>
                </div>
              </div>

              <div class="probs-block" id="mapProbsBlock">
                <div class="probs-header">
                  <span class="probs-title">Top Predictions</span>
                  <button type="button" class="toggle-all-btn" id="mapToggleAllBtn">Show all 10 classes</button>
                </div>
                <div class="prob-list" id="mapProbList"></div>
              </div>

              <div class="map-actions-footer">
                <a class="btn-ghost" style="padding:0.46rem 0.95rem;font-size:0.79rem;" id="downloadTifBtn" href="#" download>
                  <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                    <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/>
                    <polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/>
                  </svg>
                  Download 13-Band .tif
                </a>
                <span style="font-family:var(--font-mono);font-size:0.72rem;color:var(--ink-tertiary);">0.41 km² · 64×64 @ 10m</span>
              </div>
            </div>

            <div id="mapGridResult" style="display:none;">
              <div class="scene-meta-bar" id="gridSceneMeta"></div>
              <div class="alert warn" id="gridDomainWarn" style="margin-top:0;margin-bottom:0.85rem;display:none;"></div>

              <div style="display:flex;align-items:center;justify-content:space-between;gap:0.75rem;">
                <div>
                  <div class="result-eyebrow">Area Grid Scan Summary</div>
                  <div class="result-class" style="font-size:1.3rem;margin-bottom:0.15rem;">
                    <span class="class-dot" id="gridDomDot"></span>
                    <span id="gridDomClass">—</span>
                  </div>
                  <div style="font-size:0.78rem;color:var(--ink-secondary);font-family:var(--font-mono);" id="gridAreaSubtitle">—</div>
                </div>
                <img id="gridFullRgb" alt="Full scanned area RGB" style="width:74px;height:74px;border-radius:10px;border:1px solid var(--hairline-strong);object-fit:cover;image-rendering:pixelated;" />
              </div>

              <div class="grid-summary-bar" id="gridSummaryBar"></div>
              <div class="comp-table" id="gridCompTable"></div>

              <div class="mini-grid-wrap">
                <div class="mini-grid-title">Click any cell (on map or below) to inspect</div>
                <div class="mini-grid" id="miniGridCells"></div>
                <div class="cell-detail-box" id="cellDetailBox">Select a cell to view patch details.</div>
              </div>
            </div>
          </aside>
        </div>
      </div>
    </section>
  </main>

  <!-- Confusion Matrix Lightbox -->
  <div class="lightbox" id="cmLightbox" role="dialog" aria-modal="true" aria-label="Confusion Matrix Full View">
    <div class="lightbox-inner">
      <button type="button" class="lightbox-close" id="cmLightboxClose" aria-label="Close">&times;</button>
      <img src="/assets/figures/phase5_confusion_matrix.png" alt="Phase 5 Held-Out Test Confusion Matrix Full Resolution" />
    </div>
  </div>

  <script
    src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"
    integrity="sha256-20nQCchB9co0qIjJZRGuk2/Z9VM+kNiyxNV1lvTlZBo="
    crossorigin=""
  ></script>

  <!-- Interactive 3D WebGL Earth Globe (local offline cobe v2 module) -->
  <script type="module">
    let globeInstance = null;
    let createGlobeFn = null;
    let phi = 1.28;
    let theta = 0.28;
    let pointerDown = false;
    let pointerX = 0;
    let pointerY = 0;
    let rafId = null;

    const GLOBE_MARKERS = [
      { location: [48.9584, 0.8936], size: 0.068, color: [0.22, 0.74, 0.97] },
      { location: [40.4116, -3.8530], size: 0.062, color: [0.97, 0.44, 0.44] },
      { location: [47.6200, 9.3800], size: 0.062, color: [0.22, 0.74, 0.97] },
      { location: [48.4550, 11.7550], size: 0.056, color: [0.96, 0.62, 0.04] },
      { location: [50.1450, 7.7210], size: 0.056, color: [0.22, 0.74, 0.97] },
      { location: [30.8050, 30.9550], size: 0.078, color: [0.20, 0.83, 0.60] },
      { location: [30.0444, 31.2357], size: 0.084, color: [0.98, 0.75, 0.14] },
      { location: [31.2350, 29.9200], size: 0.064, color: [0.22, 0.74, 0.97] }
    ];

    const GLOBE_ARCS = [
      { from: [48.9584, 0.8936], to: [30.0444, 31.2357], color: [0.22, 0.74, 0.97] },
      { from: [40.4116, -3.8530], to: [30.8050, 30.9550], color: [0.39, 0.40, 0.95] },
      { from: [47.6200, 9.3800], to: [31.2350, 29.9200], color: [0.20, 0.83, 0.60] }
    ];

    function buildGlobe(theme) {
      const canvas = document.getElementById("earthGlobeCanvas");
      if (!canvas || !createGlobeFn) return;
      if (rafId) cancelAnimationFrame(rafId);
      if (globeInstance) {
        try { globeInstance.destroy(); } catch (_) {}
        globeInstance = null;
      }

      const isDark = theme !== "light";
      try {
        globeInstance = createGlobeFn(canvas, {
          devicePixelRatio: Math.min(window.devicePixelRatio || 1, 2),
          width: 840,
          height: 840,
          phi,
          theta,
          dark: isDark ? 0.92 : 0,
          diffuse: isDark ? 1.65 : 1.15,
          mapSamples: 20000,
          mapBrightness: isDark ? 8.5 : 4.2,
          mapBaseBrightness: isDark ? 0.16 : 0.02,
          baseColor: isDark ? [0.16, 0.26, 0.44] : [0.93, 0.96, 1.0],
          markerColor: isDark ? [0.22, 0.74, 0.97] : [0.0, 0.40, 0.80],
          glowColor: isDark ? [0.20, 0.46, 0.78] : [0.76, 0.86, 0.98],
          markers: GLOBE_MARKERS,
          arcs: GLOBE_ARCS,
          arcColor: isDark ? [0.22, 0.74, 0.97] : [0.0, 0.44, 0.85],
          arcWidth: 0.5,
          arcHeight: 0.30,
          markerElevation: 0.032
        });

        const tick = () => {
          if (!pointerDown) phi += 0.003;
          if (globeInstance) globeInstance.update({ phi, theta });
          rafId = requestAnimationFrame(tick);
        };
        tick();
      } catch (err) {
        console.warn("WebGL globe skipped:", err);
      }
    }

    async function initGlobe() {
      const canvas = document.getElementById("earthGlobeCanvas");
      if (!canvas) return;
      try {
        const mod = await import("/assets/cobe.esm.js");
        createGlobeFn = mod.default;
      } catch (err) {
        console.warn("Could not load cobe module:", err);
        return;
      }

      canvas.addEventListener("pointerdown", (e) => {
        pointerDown = true;
        pointerX = e.clientX;
        pointerY = e.clientY;
        canvas.setPointerCapture(e.pointerId);
      });
      canvas.addEventListener("pointermove", (e) => {
        if (!pointerDown) return;
        const dx = e.clientX - pointerX;
        const dy = e.clientY - pointerY;
        pointerX = e.clientX;
        pointerY = e.clientY;
        phi += dx * 0.0065;
        theta = Math.max(-0.55, Math.min(1.05, theta + dy * 0.005));
      });
      const stopDrag = () => { pointerDown = false; };
      canvas.addEventListener("pointerup", stopDrag);
      canvas.addEventListener("pointercancel", stopDrag);

      buildGlobe(document.documentElement.getAttribute("data-theme") || "dark");
      window.addEventListener("theme-changed", (ev) => buildGlobe(ev.detail));
    }

    initGlobe();
  </script>

  <script>
    const $ = (id) => document.getElementById(id);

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

    const BAND_ROLES = {
      B1: { gsd: "60m", role: "Coastal aerosol & atmospheric scattering correction" },
      B2: { gsd: "10m", role: "True-color Blue · water depth & soil separation" },
      B3: { gsd: "10m", role: "True-color Green · vegetation vigor & NDWI water index" },
      B4: { gsd: "10m", role: "True-color Red · chlorophyll absorption & NDVI" },
      B5: { gsd: "20m", role: "Vegetation Red-Edge 1 · early crop stress detection" },
      B6: { gsd: "20m", role: "Vegetation Red-Edge 2 · canopy structure discrimination" },
      B7: { gsd: "20m", role: "Vegetation Red-Edge 3 · leaf area index estimation" },
      B8: { gsd: "10m", role: "Broad Near-Infrared · biomass, NDVI & water masking" },
      B8A: { gsd: "20m", role: "Narrow NIR · precise canopy reflectance without H2O overlap" },
      B9: { gsd: "60m", role: "Water Vapour · atmospheric column absorption" },
      B10: { gsd: "60m", role: "SWIR Cirrus · thin high-altitude cirrus cloud detection" },
      B11: { gsd: "20m", role: "SWIR 1 · vegetation moisture, urban materials & soil" },
      B12: { gsd: "20m", role: "SWIR 2 · bare earth, roads, industrial roofs & burn scars" }
    };

    let CLASS_COLORS = {
      AnnualCrop: "#d97706",
      Forest: "#15803d",
      HerbaceousVegetation: "#65a30d",
      Highway: "#475569",
      Industrial: "#7c3aed",
      Pasture: "#10b981",
      PermanentCrop: "#b45309",
      Residential: "#dc2626",
      River: "#0284c7",
      SeaLake: "#1d4ed8"
    };

    let REFERENCE_PROFILES = {};
    let selectedFile = null;
    let uploadPreviews = {};
    let mapPreviews = {};
    let lpDemoPreviews = {};

    function formatClass(name) {
      return FRIENDLY_NAMES[name] || name;
    }

    /* ==================== THEME TOGGLE ==================== */
    function applyTheme(theme) {
      document.documentElement.setAttribute("data-theme", theme);
      localStorage.setItem("s2_theme", theme);
      $("iconSun").style.display = theme === "dark" ? "block" : "none";
      $("iconMoon").style.display = theme === "light" ? "block" : "none";
      window.dispatchEvent(new CustomEvent("theme-changed", { detail: theme }));
    }
    applyTheme(localStorage.getItem("s2_theme") || "dark");
    $("themeToggleBtn").addEventListener("click", () => {
      const current = document.documentElement.getAttribute("data-theme") || "dark";
      applyTheme(current === "dark" ? "light" : "dark");
    });

    /* ==================== MOUSE SPOTLIGHT ON BENTO CARDS ==================== */
    document.querySelectorAll(".spotlight-card").forEach((card) => {
      card.addEventListener("pointermove", (e) => {
        const rect = card.getBoundingClientRect();
        card.style.setProperty("--mx", `${e.clientX - rect.left}px`);
        card.style.setProperty("--my", `${e.clientY - rect.top}px`);
      });
    });

    /* ==================== SCROLL REVEAL + ANIMATED COUNTERS ==================== */
    const revealObs = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add("in-view");
            entry.target.querySelectorAll("[data-count]").forEach(animateCounterOnce);
          }
        });
      },
      { threshold: 0.12 }
    );
    document.querySelectorAll(".reveal").forEach((el) => revealObs.observe(el));

    function animateCounterOnce(el) {
      if (el.dataset.counted) return;
      el.dataset.counted = "1";
      const target = parseFloat(el.dataset.count);
      const decimals = parseInt(el.dataset.decimals || "0", 10);
      const suffix = el.dataset.suffix || "";
      if (!Number.isFinite(target)) return;
      const start = performance.now();
      const duration = 900;
      const step = (now) => {
        const t = Math.min(1, (now - start) / duration);
        const eased = 1 - Math.pow(1 - t, 3);
        const val = target * eased;
        el.textContent =
          decimals > 0
            ? val.toFixed(decimals) + suffix
            : Math.round(val).toLocaleString("en-US") + suffix;
        if (t < 1) requestAnimationFrame(step);
      };
      requestAnimationFrame(step);
    }

    function showAlert(boxId, msg, type = "error") {
      const el = $(boxId);
      el.textContent = msg;
      el.className = "alert " + type;
    }
    function clearAlert(boxId) {
      const el = $(boxId);
      el.className = "alert";
      el.textContent = "";
    }

    function renderProbabilityRows(listEl, blockEl, toggleBtnEl, probabilities) {
      listEl.innerHTML = "";
      blockEl.classList.remove("expanded");
      toggleBtnEl.textContent = "Show all 10 classes";

      (probabilities || []).forEach((item, idx) => {
        const pct = item.probability * 100;
        const color = CLASS_COLORS[item.class_name] || "#38bdf8";
        const row = document.createElement("div");
        row.className = "prob-row" + (idx === 0 ? " top" : "") + (idx >= 5 ? " extra" : "");
        row.innerHTML = `
          <span class="prob-name">${formatClass(item.class_name)}</span>
          <div class="prob-track"><div class="prob-fill" data-w="${Math.max(pct, 0.8)}" style="${idx === 0 ? "background:" + color : ""}"></div></div>
          <span class="prob-pct">${pct.toFixed(1)}%</span>
        `;
        listEl.appendChild(row);
      });

      requestAnimationFrame(() => {
        listEl.querySelectorAll(".prob-fill").forEach((bar) => {
          bar.style.width = bar.dataset.w + "%";
        });
      });
    }

    function renderSpectralChart(svgEl, profile, refValues) {
      if (!profile || !profile.length) { svgEl.innerHTML = ""; return; }
      const w = 520, h = 108, padL = 16, padR = 14, padT = 10, padB = 22;
      const vals = profile.map((p) => p.mean);
      const refs = Array.isArray(refValues) && refValues.length === vals.length ? refValues : null;
      const allVals = refs ? vals.concat(refs) : vals;
      const maxV = Math.max(100, ...allVals) * 1.08;
      const stepX = (w - padL - padR) / Math.max(1, vals.length - 1);

      const toXY = (arr) =>
        arr.map((v, i) => [
          (padL + i * stepX).toFixed(1),
          (padT + (1 - Math.max(0, v) / maxV) * (h - padT - padB)).toFixed(1)
        ]);

      const pts = toXY(vals);
      const pathD = "M " + pts.map((p) => p.join(",")).join(" L ");
      const areaD = pathD + ` L ${(padL + (vals.length - 1) * stepX).toFixed(1)},${h - padB} L ${padL},${h - padB} Z`;
      const refHtml = refs
        ? `<path d="${"M " + toXY(refs).map((p) => p.join(",")).join(" L ")}" fill="none" stroke="#94a3b8" stroke-width="1.6" stroke-dasharray="4 3" />`
        : "";
      const labels = profile
        .map((p, i) => `<text x="${(padL + i * stepX).toFixed(1)}" y="${h - 6}" text-anchor="middle" font-size="9.5" fill="#64748b" font-family="JetBrains Mono, monospace">${p.band}</text>`)
        .join("");
      const dots = pts
        .map((p, i) => `<circle cx="${p[0]}" cy="${p[1]}" r="2.8" fill="var(--primary)"><title>${profile[i].band} (${profile[i].name}): ${profile[i].mean}</title></circle>`)
        .join("");

      svgEl.innerHTML = `
        <line x1="${padL}" y1="${h - padB}" x2="${w - padR}" y2="${h - padB}" stroke="var(--hairline-strong)" stroke-width="1" />
        <path d="${areaD}" fill="var(--primary-tint)" />
        ${refHtml}
        <path d="${pathD}" fill="none" stroke="var(--primary)" stroke-width="2.2" stroke-linejoin="round" />
        ${dots}
        ${labels}
      `;
    }

    function wireBandToggle(toggleEl, imgEl, getter) {
      toggleEl.querySelectorAll(".band-btn").forEach((btn) => {
        btn.addEventListener("click", () => {
          const previews = getter();
          const mode = btn.dataset.mode;
          if (!previews || !previews[mode]) return;
          toggleEl.querySelectorAll(".band-btn").forEach((b) => b.classList.remove("active"));
          btn.classList.add("active");
          imgEl.src = "data:image/png;base64," + previews[mode];
        });
      });
    }

    /* ==================== WORKSPACE NAVIGATION ==================== */
    let satMap = null;
    window.activateTab = function activateTab(tabName) {
      document.querySelectorAll(".nav-tab").forEach((b) => b.classList.toggle("active", b.dataset.tab === tabName));
      $("paneLanding").classList.toggle("active", tabName === "landing");
      $("paneUpload").classList.toggle("active", tabName === "upload");
      $("paneMap").classList.toggle("active", tabName === "map");
      window.scrollTo({ top: 0, behavior: "instant" });
      if (tabName === "map") {
        initSatelliteMapOnce();
        setTimeout(() => satMap && satMap.invalidateSize(), 60);
      }
    };

    $("tabBtnLanding").addEventListener("click", () => activateTab("landing"));
    $("tabBtnUpload").addEventListener("click", () => activateTab("upload"));
    $("tabBtnMap").addEventListener("click", () => activateTab("map"));
    $("brandLink").addEventListener("click", (e) => { e.preventDefault(); activateTab("landing"); });
    ["heroOpenMapBtn", "capOpenMapBtn", "closingMapBtn"].forEach((id) => {
      $(id).addEventListener("click", () => activateTab("map"));
    });
    ["heroOpenUploadBtn", "demoJumpUploadBtn", "closingUploadBtn"].forEach((id) => {
      $(id).addEventListener("click", () => activateTab("upload"));
    });

    /* ==================== EMBEDDED LANDING LIVE DEMO ==================== */
    async function runLandingDemo(sampleName) {
      document.querySelectorAll(".demo-sample-btn").forEach((btn) => {
        btn.classList.toggle("active", btn.dataset.sample === sampleName);
      });
      $("lpPredClass").textContent = "Classifying…";
      try {
        const resp = await fetch(`/predict/sample/${encodeURIComponent(sampleName)}?include_preview=true`, { method: "POST" });
        const data = await resp.json();
        if (!resp.ok) return;
        $("lpPredClass").textContent = formatClass(data.predicted_class);
        $("lpPredDot").style.background = CLASS_COLORS[data.predicted_class] || "#38bdf8";
        $("lpPredConf").textContent = (data.confidence * 100).toFixed(1) + "% Confidence";
        $("lpNdvi").textContent = data.ndvi_mean != null ? data.ndvi_mean.toFixed(3) : "—";
        $("lpNdwi").textContent = data.ndwi_mean != null ? data.ndwi_mean.toFixed(3) : "—";
        $("lpMs").textContent = data.inference_ms != null ? data.inference_ms.toFixed(1) + " ms" : "—";

        lpDemoPreviews = data.previews || (data.rgb_preview_base64 ? { rgb: data.rgb_preview_base64 } : {});
        if (lpDemoPreviews.rgb) {
          $("lpDemoImg").src = "data:image/png;base64," + lpDemoPreviews.rgb;
        }
        $("lpBandToggle").querySelectorAll(".band-btn").forEach((b) => {
          b.classList.toggle("active", b.dataset.mode === "rgb");
        });
        renderSpectralChart(
          $("lpSpectralSvg"),
          data.spectral_profile,
          REFERENCE_PROFILES[data.predicted_class]
        );
      } catch (err) {
        $("lpPredClass").textContent = "Demo unavailable";
      }
    }

    document.querySelectorAll(".demo-sample-btn").forEach((btn) => {
      btn.addEventListener("click", () => runLandingDemo(btn.dataset.sample));
    });
    wireBandToggle($("lpBandToggle"), $("lpDemoImg"), () => lpDemoPreviews);

    /* ==================== CONFUSION MATRIX LIGHTBOX ==================== */
    $("cmZoomTrigger").addEventListener("click", () => $("cmLightbox").classList.add("open"));
    $("cmLightboxClose").addEventListener("click", () => $("cmLightbox").classList.remove("open"));
    $("cmLightbox").addEventListener("click", (e) => {
      if (e.target === $("cmLightbox")) $("cmLightbox").classList.remove("open");
    });
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape") $("cmLightbox").classList.remove("open");
    });

    /* ==================== GEOTIFF STUDIO LOGIC ==================== */
    function setFile(file) {
      selectedFile = file;
      $("fileName").textContent = file.name;
      $("fileSize").textContent = (file.size / 1024).toFixed(1) + " KB";
      $("fileBar").classList.add("visible");
      $("predictBtn").disabled = false;
      clearAlert("alertBox");
    }
    function clearFile() {
      selectedFile = null;
      $("fileInput").value = "";
      $("fileBar").classList.remove("visible");
      $("predictBtn").disabled = true;
    }
    function renderUploadResult(data) {
      $("resultSection").classList.add("visible");
      $("predClass").textContent = formatClass(data.predicted_class);
      $("predDot").style.background = CLASS_COLORS[data.predicted_class] || "#38bdf8";
      $("predConf").textContent = (data.confidence * 100).toFixed(1) + "% Confidence";
      $("uploadNdvi").textContent = data.ndvi_mean != null ? data.ndvi_mean.toFixed(3) : "—";
      $("uploadNdwi").textContent = data.ndwi_mean != null ? data.ndwi_mean.toFixed(3) : "—";
      $("uploadMs").textContent = data.inference_ms != null ? data.inference_ms.toFixed(1) + " ms" : "—";

      uploadPreviews = data.previews || (data.rgb_preview_base64 ? { rgb: data.rgb_preview_base64 } : {});
      if (uploadPreviews.rgb) $("previewImg").src = "data:image/png;base64," + uploadPreviews.rgb;
      $("uploadBandToggle").querySelectorAll(".band-btn").forEach((b) => b.classList.toggle("active", b.dataset.mode === "rgb"));

      renderProbabilityRows($("probList"), $("probsBlock"), $("toggleAllBtn"), data.probabilities);
      renderSpectralChart($("uploadSpectralSvg"), data.spectral_profile, REFERENCE_PROFILES[data.predicted_class]);
      $("resultSection").scrollIntoView({ behavior: "smooth", block: "nearest" });
    }
    async function classifyRequest(url, options) {
      clearAlert("alertBox");
      const btn = $("predictBtn");
      btn.disabled = true;
      btn.textContent = "Classifying...";
      try {
        const resp = await fetch(url, options);
        const body = await resp.json();
        if (!resp.ok) showAlert("alertBox", body.detail || "Could not classify this image.", "error");
        else renderUploadResult(body);
      } catch (err) {
        showAlert("alertBox", "Connection error: " + err.message, "error");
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
    fileInput.addEventListener("change", () => { if (fileInput.files.length) setFile(fileInput.files[0]); });
    $("clearFileBtn").addEventListener("click", clearFile);
    $("predictBtn").addEventListener("click", () => {
      if (!selectedFile) return;
      const fd = new FormData();
      fd.append("file", selectedFile);
      classifyRequest("/predict?include_preview=true", { method: "POST", body: fd });
    });
    $("toggleAllBtn").addEventListener("click", () => {
      const expanded = $("probsBlock").classList.toggle("expanded");
      $("toggleAllBtn").textContent = expanded ? "Show top 5" : "Show all 10 classes";
    });
    $("mapToggleAllBtn").addEventListener("click", () => {
      const expanded = $("mapProbsBlock").classList.toggle("expanded");
      $("mapToggleAllBtn").textContent = expanded ? "Show top 5" : "Show all 10 classes";
    });
    wireBandToggle($("uploadBandToggle"), $("previewImg"), () => uploadPreviews);
    wireBandToggle($("mapBandToggle"), $("mapPreviewImg"), () => mapPreviews);

    /* ==================== LIVE SATELLITE MAP LOGIC ==================== */
    let selectedLat = 48.9584;
    let selectedLon = 0.8936;
    let scanMode = "single";
    let targetLayerGroup = null;
    let resultLayerGroup = null;
    let baseLayers = {};
    let currentOverlayOpacity = 0.48;
    let activeGridRects = [];
    let lastGridData = null;

    function metersToLatLonDelta(lat, meters) {
      const dLat = meters / 111320.0;
      const dLon = meters / (111320.0 * Math.max(0.15, Math.cos((lat * Math.PI) / 180.0)));
      return { dLat, dLon };
    }
    function getGridSizeFromMode() {
      return scanMode === "grid2" ? 2 : scanMode === "grid3" ? 3 : scanMode === "grid4" ? 4 : 1;
    }
    function updateCoordsReadout() {
      const g = getGridSizeFromMode();
      const spanM = g * 640;
      const areaKm2 = (g * g * 0.4096).toFixed(2);
      const label = g === 1 ? "640m × 640m (0.41 km²)" : `${g}×${g} grid · ${(spanM/1000).toFixed(2)} km (${areaKm2} km²)`;
      $("coordsReadout").textContent = `${selectedLat.toFixed(4)}, ${selectedLon.toFixed(4)} · ${label}`;
      $("mapInspectBtnLabel").textContent = g === 1 ? "Inspect Satellite Patch" : `Scan ${g}×${g} Area Grid`;
    }
    function drawTargetPreview() {
      if (!satMap || !targetLayerGroup) return;
      targetLayerGroup.clearLayers();
      const g = getGridSizeFromMode();
      const halfMeters = (g * 640.0) / 2.0;
      const { dLat, dLon } = metersToLatLonDelta(selectedLat, halfMeters);
      const bounds = [[selectedLat - dLat, selectedLon - dLon], [selectedLat + dLat, selectedLon + dLon]];
      L.rectangle(bounds, { color: "#38bdf8", weight: 2.2, dashArray: "6 5", fillColor: "#38bdf8", fillOpacity: 0.13 }).addTo(targetLayerGroup);
      if (g > 1) {
        const cellLat = (2 * dLat) / g, cellLon = (2 * dLon) / g;
        for (let i = 1; i < g; i++) {
          L.polyline([[selectedLat - dLat + i * cellLat, selectedLon - dLon], [selectedLat - dLat + i * cellLat, selectedLon + dLon]], { color: "#38bdf8", weight: 1, opacity: 0.6, dashArray: "3 4" }).addTo(targetLayerGroup);
          L.polyline([[selectedLat - dLat, selectedLon - dLon + i * cellLon], [selectedLat + dLat, selectedLon - dLon + i * cellLon]], { color: "#38bdf8", weight: 1, opacity: 0.6, dashArray: "3 4" }).addTo(targetLayerGroup);
        }
      }
      L.circleMarker([selectedLat, selectedLon], { radius: 5, color: "#ffffff", weight: 2, fillColor: "#38bdf8", fillOpacity: 1 }).addTo(targetLayerGroup);
      updateCoordsReadout();
    }
    function initSatelliteMapOnce() {
      if (satMap) return;
      if (typeof L === "undefined") {
        showAlert("mapAlertBox", "Leaflet map library could not load (check internet connection).", "error");
        return;
      }
      satMap = L.map("satMap", { center: [selectedLat, selectedLon], zoom: 14, zoomControl: true });
      const esriSat = L.tileLayer("https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}", { maxZoom: 18, attribution: "Imagery &copy; Esri" });
      const cartoLabels = L.tileLayer("https://{s}.basemaps.cartocdn.com/light_only_labels/{z}/{x}/{y}{r}.png", { maxZoom: 18, attribution: "&copy; CARTO" });
      const osmStreets = L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", { maxZoom: 19, attribution: "&copy; OpenStreetMap" });
      baseLayers = {
        satellite: L.layerGroup([esriSat]),
        hybrid: L.layerGroup([L.tileLayer("https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}", { maxZoom: 18 }), cartoLabels]),
        streets: L.layerGroup([osmStreets])
      };
      baseLayers.satellite.addTo(satMap);
      targetLayerGroup = L.layerGroup().addTo(satMap);
      resultLayerGroup = L.layerGroup().addTo(satMap);
      satMap.on("click", (ev) => { selectedLat = ev.latlng.lat; selectedLon = ev.latlng.lng; drawTargetPreview(); });
      drawTargetPreview();
    }
    function jumpToMapPreset(preset) {
      selectedLat = preset.lat;
      selectedLon = preset.lon;
      activateTab("map");
      initSatelliteMapOnce();
      satMap.setView([preset.lat, preset.lon], preset.zoom || 14);
      drawTargetPreview();
    }
    $("layerSwitch").querySelectorAll(".layer-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        if (!satMap) return;
        const choice = btn.dataset.layer;
        $("layerSwitch").querySelectorAll(".layer-btn").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        Object.values(baseLayers).forEach((lg) => satMap.removeLayer(lg));
        if (baseLayers[choice]) baseLayers[choice].addTo(satMap);
      });
    });
    $("scanModePills").querySelectorAll(".mode-pill").forEach((btn) => {
      btn.addEventListener("click", () => {
        scanMode = btn.dataset.mode;
        $("scanModePills").querySelectorAll(".mode-pill").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        drawTargetPreview();
      });
    });
    $("overlayOpacity").addEventListener("input", (e) => {
      currentOverlayOpacity = Number(e.target.value) / 100.0;
      activeGridRects.forEach((rect) => rect.setStyle({ fillOpacity: currentOverlayOpacity }));
    });
    async function handleMapSearch() {
      const q = $("mapSearchInput").value.trim();
      if (!q) return;
      clearAlert("mapAlertBox");
      const coordMatch = q.match(/^(-?\d+(?:\.\d+)?)\s*[,;\s]\s*(-?\d+(?:\.\d+)?)$/);
      if (coordMatch) {
        const lat = parseFloat(coordMatch[1]), lon = parseFloat(coordMatch[2]);
        if (lat >= -82 && lat <= 82 && lon >= -180 && lon <= 180) {
          selectedLat = lat; selectedLon = lon; satMap.setView([lat, lon], 14); drawTargetPreview(); return;
        }
      }
      $("mapSearchBtn").textContent = "...";
      try {
        const resp = await fetch(`https://nominatim.openstreetmap.org/search?format=json&limit=1&q=${encodeURIComponent(q)}`);
        const hits = await resp.json();
        if (!hits.length) showAlert("mapAlertBox", `Could not find location "${q}". Try pasting "lat, lon".`, "warn");
        else { selectedLat = parseFloat(hits[0].lat); selectedLon = parseFloat(hits[0].lon); satMap.setView([selectedLat, selectedLon], 13); drawTargetPreview(); }
      } catch (err) { showAlert("mapAlertBox", "Search failed: " + err.message, "error"); }
      finally { $("mapSearchBtn").textContent = "Go"; }
    }
    $("mapSearchBtn").addEventListener("click", handleMapSearch);
    $("mapSearchInput").addEventListener("keydown", (e) => { if (e.key === "Enter") handleMapSearch(); });

    function buildSceneMetaHtml(meta) {
      if (!meta) return "";
      return [
        `<span class="meta-tag accent">${meta.platform || "Sentinel-2"}</span>`,
        `<span class="meta-tag">${meta.acquired_at || "Recent"}</span>`,
        `<span class="meta-tag">Cloud ${meta.cloud_cover ?? 0}%</span>`,
        `<span class="meta-tag">${meta.fetch_seconds ?? "—"}s</span>`
      ].join("");
    }
    function setMapInspectorState(view) {
      $("mapEmptyState").style.display = view === "empty" ? "flex" : "none";
      $("mapLoadingState").classList.toggle("visible", view === "loading");
      $("mapSingleResult").style.display = view === "single" ? "block" : "none";
      $("mapGridResult").style.display = view === "grid" ? "block" : "none";
    }
    function renderMapSingleResult(data) {
      setMapInspectorState("single");
      const sat = data.satellite || {};
      $("mapSceneMeta").innerHTML = buildSceneMetaHtml(sat);
      const warnEl = $("mapDomainWarn");
      if (sat.domain_note) { warnEl.textContent = sat.domain_note; warnEl.style.display = "block"; }
      else warnEl.style.display = "none";

      const color = data.class_color || CLASS_COLORS[data.predicted_class] || "#38bdf8";
      $("mapPredDot").style.background = color;
      $("mapPredClass").textContent = formatClass(data.predicted_class);
      $("mapPredConf").textContent = (data.confidence * 100).toFixed(1) + "% Confidence";
      $("mapNdvi").textContent = data.ndvi_mean != null ? data.ndvi_mean.toFixed(3) : "—";
      $("mapNdwi").textContent = data.ndwi_mean != null ? data.ndwi_mean.toFixed(3) : "—";

      mapPreviews = data.previews || (data.rgb_preview_base64 ? { rgb: data.rgb_preview_base64 } : {});
      if (mapPreviews.rgb) $("mapPreviewImg").src = "data:image/png;base64," + mapPreviews.rgb;
      $("mapBandToggle").querySelectorAll(".band-btn").forEach((b) => b.classList.toggle("active", b.dataset.mode === "rgb"));
      renderProbabilityRows($("mapProbList"), $("mapProbsBlock"), $("mapToggleAllBtn"), data.probabilities);
      $("downloadTifBtn").href = `/satellite/download-patch?lat=${selectedLat.toFixed(6)}&lon=${selectedLon.toFixed(6)}`;

      resultLayerGroup.clearLayers();
      activeGridRects = [];
      if (sat.bounds) {
        const rect = L.rectangle(sat.bounds, { color, weight: 2.5, fillColor: color, fillOpacity: currentOverlayOpacity }).addTo(resultLayerGroup);
        rect.bindTooltip(`<strong>${formatClass(data.predicted_class)}</strong> (${(data.confidence * 100).toFixed(1)}%)<br>NDVI: ${data.ndvi_mean != null ? data.ndvi_mean.toFixed(3) : "—"}`, { sticky: true });
        activeGridRects.push(rect);
        $("opacityCtrlWrap").style.display = "inline-flex";
        satMap.fitBounds(sat.bounds, { padding: [90, 90], maxZoom: 15 });
      }
    }
    function selectGridCell(idx) {
      if (!lastGridData || !lastGridData.cells[idx]) return;
      const cell = lastGridData.cells[idx];
      $("miniGridCells").querySelectorAll(".mini-cell").forEach((el, i) => el.classList.toggle("selected", i === idx));
      activeGridRects.forEach((rect, i) => rect.setStyle({ weight: i === idx ? 3.2 : 1.3, color: i === idx ? "#38bdf8" : "#ffffff" }));
      const topHtml = (cell.top3 || []).map((t) => `<span style="margin-right:0.65rem;"><strong>${formatClass(t.class_name)}</strong> ${(t.probability * 100).toFixed(1)}%</span>`).join("");
      $("cellDetailBox").innerHTML = `
        <div style="display:flex;align-items:center;gap:0.75rem;">
          <img src="data:image/png;base64,${cell.rgb_preview_base64}" style="width:62px;height:62px;border-radius:9px;border:1px solid var(--hairline-strong);image-rendering:pixelated;flex-shrink:0;" alt="Cell RGB" />
          <div style="min-width:0;flex:1;">
            <div style="font-family:var(--font-mono);font-size:0.69rem;color:var(--ink-tertiary);font-weight:600;text-transform:uppercase;">Cell [${cell.row + 1}, ${cell.col + 1}] · ${cell.center[0].toFixed(4)}, ${cell.center[1].toFixed(4)}</div>
            <div style="font-family:var(--font-display);font-size:1.02rem;font-weight:700;color:var(--ink);display:flex;align-items:center;gap:0.4rem;margin:0.15rem 0;">
              <span class="class-dot" style="width:9px;height:9px;background:${cell.class_color};"></span>
              ${formatClass(cell.predicted_class)}
              <span style="font-family:var(--font-mono);font-size:0.77rem;color:var(--primary);font-weight:600;">${(cell.confidence * 100).toFixed(1)}%</span>
            </div>
            <div style="font-family:var(--font-mono);font-size:0.72rem;color:var(--ink-secondary);">NDVI: <strong>${cell.ndvi_mean != null ? cell.ndvi_mean.toFixed(3) : "—"}</strong> · NDWI: <strong>${cell.ndwi_mean != null ? cell.ndwi_mean.toFixed(3) : "—"}</strong></div>
          </div>
        </div>
        <div style="margin-top:0.55rem;padding-top:0.5rem;border-top:1px solid var(--hairline);font-size:0.74rem;color:var(--ink-secondary);">${topHtml}</div>
      `;
    }
    function renderMapGridResult(data) {
      lastGridData = data;
      setMapInspectorState("grid");
      const sat = data.satellite || {};
      $("gridSceneMeta").innerHTML = buildSceneMetaHtml(sat);
      const warnEl = $("gridDomainWarn");
      if (sat.domain_note) { warnEl.textContent = sat.domain_note; warnEl.style.display = "block"; }
      else warnEl.style.display = "none";

      $("gridDomDot").style.background = CLASS_COLORS[data.dominant_class] || "#38bdf8";
      $("gridDomClass").textContent = formatClass(data.dominant_class);
      $("gridAreaSubtitle").textContent = `${data.grid_size}×${data.grid_size} patches · ${data.total_area_km2.toFixed(2)} km² · Mean NDVI ${data.mean_ndvi != null ? data.mean_ndvi.toFixed(3) : "—"}`;
      if (data.grid_rgb_preview_base64) $("gridFullRgb").src = "data:image/png;base64," + data.grid_rgb_preview_base64;

      $("gridSummaryBar").innerHTML = (data.class_summary || []).map((c) => `<div class="grid-summary-seg" style="width:${(c.share * 100).toFixed(2)}%;background:${c.color};"></div>`).join("");
      $("gridCompTable").innerHTML = (data.class_summary || []).map((c) => `
        <div class="comp-row">
          <span class="legend-swatch" style="background:${c.color};"></span>
          <span class="comp-name">${formatClass(c.class_name)}</span>
          <span class="comp-area">${c.area_km2.toFixed(2)} km² (${c.count}/${data.total_cells})</span>
          <span class="comp-share">${(c.share * 100).toFixed(0)}%</span>
        </div>
      `).join("");

      const miniGrid = $("miniGridCells");
      miniGrid.style.gridTemplateColumns = `repeat(${data.grid_size}, 1fr)`;
      miniGrid.innerHTML = "";
      resultLayerGroup.clearLayers();
      activeGridRects = [];
      (data.cells || []).forEach((cell, idx) => {
        const rect = L.rectangle(cell.bounds, { color: "#ffffff", weight: 1.3, fillColor: cell.class_color, fillOpacity: currentOverlayOpacity }).addTo(resultLayerGroup);
        rect.bindTooltip(`<strong>${formatClass(cell.predicted_class)}</strong> (${(cell.confidence * 100).toFixed(1)}%)<br>NDVI: ${cell.ndvi_mean != null ? cell.ndvi_mean.toFixed(3) : "—"}`, { sticky: true });
        rect.on("click", (ev) => { L.DomEvent.stopPropagation(ev); selectGridCell(idx); });
        activeGridRects.push(rect);
        const tile = document.createElement("div");
        tile.className = "mini-cell";
        tile.innerHTML = `<img src="data:image/png;base64,${cell.rgb_preview_base64}" alt="${cell.predicted_class}" /><span class="mini-cell-badge" style="background:${cell.class_color};">${formatClass(cell.predicted_class)}</span>`;
        tile.addEventListener("click", () => selectGridCell(idx));
        miniGrid.appendChild(tile);
      });
      $("opacityCtrlWrap").style.display = "inline-flex";
      if (data.bounds) satMap.fitBounds(data.bounds, { padding: [65, 65], maxZoom: 15 });
      selectGridCell(0);
    }
    async function runMapInspection() {
      clearAlert("mapAlertBox");
      const g = getGridSizeFromMode();
      const btn = $("mapInspectBtn");
      btn.disabled = true;
      setMapInspectorState("loading");
      $("mapLoadingTitle").textContent = g === 1 ? "Streaming 640m Sentinel-2 Patch..." : `Scanning ${g}×${g} Satellite Grid (${g * g} patches)...`;
      $("mapLoadingSub").textContent = "Querying AWS Earth Search (with Microsoft Planetary Computer failover) and applying BOA → TOA calibration.";
      try {
        const endpoint = g === 1 ? "/predict/map" : "/predict/map/grid";
        const bodyPayload = g === 1 ? { lat: selectedLat, lon: selectedLon, include_preview: true } : { lat: selectedLat, lon: selectedLon, grid_size: g };
        const resp = await fetch(endpoint, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(bodyPayload) });
        const body = await resp.json();
        if (!resp.ok) { setMapInspectorState("empty"); showAlert("mapAlertBox", body.detail || "Satellite inspection failed.", "error"); }
        else if (g === 1) renderMapSingleResult(body);
        else renderMapGridResult(body);
      } catch (err) {
        setMapInspectorState("empty");
        showAlert("mapAlertBox", "Network error: " + err.message, "error");
      } finally { btn.disabled = false; }
    }
    $("mapInspectBtn").addEventListener("click", runMapInspection);

    /* ==================== LANDING DATA POPULATION ==================== */
    function renderLandingData(meta, health) {
      const p5 = meta.phase5_test_summary;
      if (p5) {
        if (p5.accuracy != null) { $("mTestAcc").dataset.count = (p5.accuracy * 100).toFixed(2); $("mTestAcc").textContent = (p5.accuracy * 100).toFixed(2) + "%"; }
        if (p5.macro_f1 != null) { $("mMacroF1").dataset.count = p5.macro_f1.toFixed(4); $("mMacroF1").textContent = p5.macro_f1.toFixed(4); }
      }
      if (health && health.model_info && health.model_info.parameter_count) {
        $("mParams").dataset.count = String(health.model_info.parameter_count);
        $("mParams").textContent = health.model_info.parameter_count.toLocaleString("en-US");
      }

      // Per-class F1 leaderboard
      const perClass = meta.phase5_per_class || {};
      const entries = Object.entries(perClass).sort((a, b) => (b[1].f1 || 0) - (a[1].f1 || 0));
      $("lpClassF1List").innerHTML = entries
        .map(([cls, m]) => {
          const pct = ((m.f1 || 0) * 100).toFixed(1);
          const color = CLASS_COLORS[cls] || "#38bdf8";
          const tip = `Precision ${(m.precision*100).toFixed(1)}% · Recall ${(m.recall*100).toFixed(1)}% · Support ${m.support}`;
          return `
            <div class="f1-mini-row" title="${tip}">
              <span class="f1-mini-name">${formatClass(cls)}</span>
              <div class="f1-mini-track"><div class="f1-mini-fill" style="width:${pct}%;background:${color};"></div></div>
              <span class="f1-mini-val">${pct}%</span>
              <span class="f1-mini-sup">n=${m.support}</span>
            </div>
          `;
        })
        .join("");

      // Phase 4 benchmark list
      $("lpExperimentsList").innerHTML = (meta.phase4_experiments || [])
        .map((e) => {
          const label = e.experiment.replace(/_/g, " ");
          const paramsK = ((e.parameter_count || 0) / 1000).toFixed(1) + "K";
          const f1 = ((e.validation_macro_f1 || 0) * 100).toFixed(2) + "%";
          const tag = e.selected ? " · SELECTED" : "";
          return `
            <div class="exp-row ${e.selected ? "selected" : ""}">
              <div>
                <div class="exp-name">${label}${tag}</div>
                <div class="exp-sub">${e.model} · ${paramsK} params · aug=${e.augment ? "on" : "off"} · epoch ${e.best_epoch}</div>
              </div>
              <div class="exp-score">${f1}<div style="font-size:0.65rem;color:var(--ink-tertiary);font-weight:500;">VAL F1</div></div>
            </div>
          `;
        })
        .join("");

      // Interactive 13-band spectrum explorer
      const bands = meta.bands || [];
      const bInfo = meta.band_info || {};
      const bandColor = (b) => {
        if (["B1", "B2", "B3", "B4"].includes(b)) return "#38bdf8";
        if (["B5", "B6", "B7"].includes(b)) return "#34d399";
        if (["B8", "B8A", "B9"].includes(b)) return "#a78bfa";
        return "#fb923c";
      };
      const container = $("lpSpectrumBars");
      container.innerHTML = "";
      const selectBand = (b, colEl) => {
        container.querySelectorAll(".spec-col").forEach((el) => el.classList.remove("active"));
        colEl.classList.add("active");
        const wl = (bInfo[b] && bInfo[b].wavelength_nm) || 700;
        const name = (bInfo[b] && bInfo[b].name) || b;
        const extra = BAND_ROLES[b] || { gsd: "20m", role: "Multispectral reflectance" };
        $("lpBandReadout").innerHTML = `
          <span><strong style="color:var(--primary);font-family:var(--font-mono);">${b} · ${name} (${wl} nm)</strong> — ${extra.role}</span>
          <span style="font-family:var(--font-mono);font-size:0.74rem;color:var(--ink-tertiary);">${extra.gsd} GSD</span>
        `;
      };
      bands.forEach((b) => {
        const wl = (bInfo[b] && bInfo[b].wavelength_nm) || 700;
        const pctH = Math.max(20, Math.min(100, Math.round((Math.log(wl / 350) / Math.log(2300 / 350)) * 100)));
        const col = document.createElement("div");
        col.className = "spec-col" + (b === "B8" ? " active" : "");
        col.innerHTML = `<div class="spec-bar" style="height:${pctH}%;background:${bandColor(b)};"></div><span class="spec-lbl">${b}</span>`;
        col.addEventListener("mouseenter", () => selectBand(b, col));
        col.addEventListener("click", () => selectBand(b, col));
        container.appendChild(col);
      });
    }

    /* ==================== APP BOOTSTRAP ==================== */
    async function init() {
      try {
        const [healthResp, metaResp] = await Promise.all([fetch("/health"), fetch("/metadata")]);
        const health = await healthResp.json();
        const meta = await metaResp.json();

        if (!health.model_loaded) {
          $("modelStatusPill").innerHTML = "OFFLINE";
          $("modelStatusPill").style.color = "var(--warn)";
          showAlert("alertBox", health.error || "Model checkpoint not found.", "warn");
        }
        if (meta.class_colors) CLASS_COLORS = meta.class_colors;
        if (meta.reference_spectral_profiles) REFERENCE_PROFILES = meta.reference_spectral_profiles;

        renderLandingData(meta, health);

        // Upload Samples
        if (meta.samples && meta.samples.length) {
          const sampleLabels = { forest: "Forest", residential: "Residential", sealake: "Sea / Lake" };
          const row = $("samplesRow");
          row.classList.add("visible");
          meta.samples.forEach((fname) => {
            const key = fname.replace(/^sample_|\.tiff?$/gi, "").toLowerCase();
            const chip = document.createElement("button");
            chip.type = "button";
            chip.className = "sample-chip";
            chip.textContent = sampleLabels[key] || fname;
            chip.addEventListener("click", () => {
              clearFile();
              classifyRequest(`/predict/sample/${encodeURIComponent(fname)}?include_preview=true`, { method: "POST" });
            });
            row.appendChild(chip);
          });
        }

        // Map Legend
        const legend = $("mapLegend");
        (meta.classes || Object.keys(CLASS_COLORS)).forEach((cls) => {
          const item = document.createElement("span");
          item.className = "legend-item";
          item.innerHTML = `<span class="legend-swatch" style="background:${CLASS_COLORS[cls] || "#38bdf8"};"></span>${formatClass(cls)}`;
          legend.appendChild(item);
        });

        // Quick Map Presets (Map toolbar + below 3D Globe)
        const strip = $("presetsStrip");
        const globeRow = $("globeJumpRow");
        (meta.map_presets || []).forEach((preset, i) => {
          const dotColor = preset.region === "Egypt" ? "#f59e0b" : "#38bdf8";

          const chip = document.createElement("button");
          chip.type = "button";
          chip.className = "preset-chip";
          chip.innerHTML = `<span class="preset-dot" style="background:${dotColor};"></span>${preset.name}`;
          chip.title = `${preset.region} · ${preset.expected_hint}`;
          chip.addEventListener("click", () => jumpToMapPreset(preset));
          strip.appendChild(chip);

          if (i < 4 || preset.region === "Egypt") {
            const gChip = document.createElement("button");
            gChip.type = "button";
            gChip.className = "jump-chip";
            gChip.innerHTML = `<span class="preset-dot" style="background:${dotColor};"></span>${preset.name.split(",")[0]}`;
            gChip.addEventListener("click", () => jumpToMapPreset(preset));
            globeRow.appendChild(gChip);
          }
        });

        // Auto-populate the embedded Live AI Demo on the Landing Page with real Forest inference!
        if (health.model_loaded) {
          runLandingDemo("sample_forest.tif");
        }
      } catch (err) {
        showAlert("alertBox", "Failed to reach API: " + err.message, "error");
      }
    }

    init();
  </script>
</body>
</html>
"""
