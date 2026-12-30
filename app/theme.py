import base64
from pathlib import Path

import streamlit as st

HERO_IMAGE = Path(__file__).resolve().parent.parent / "assets" / "hero.png"

_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&family=JetBrains+Mono:wght@500;600;700;800&display=swap');

:root {
    --paper: #F7F5F0;
    --paper-deep: #EFECE6;
    --stone: #E4DED3;
    --ink: #1C1B18;
    --muted: #6E685D;
    --accent: #8F5B3D;
    --sage: #7D8270;
    --taupe: #78705F;
    --lavender-grey: #878293;
    --line: rgba(28, 27, 24, 0.14);
    --font-sans: 'Inter', system-ui, -apple-system, sans-serif;
    --font-mono: 'JetBrains Mono', ui-monospace, monospace;
}

html, [data-testid="stMain"] { scroll-behavior: smooth; }

.stApp {
    background: var(--paper);
    color: var(--ink);
    font-family: var(--font-sans);
}

[data-testid="stHeader"],
[data-testid="stAppViewContainer"],
[data-testid="stMain"] { background: transparent !important; }

[data-testid="stMain"] { overflow-x: hidden; }
.block-container {
    max-width: 100% !important;
    padding: 0 clamp(1rem, 3vw, 2.75rem) 2rem !important;
}

/* Uniform, very soft grain over everything (including the hero image) */
.stApp::before {
    content: "";
    position: fixed;
    inset: 0;
    z-index: 9999;
    pointer-events: none;
    opacity: 0.35;
    mix-blend-mode: multiply;
    background-image: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='220' height='220'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='3' stitchTiles='stitch'/><feColorMatrix values='0 0 0 0 0.25  0 0 0 0 0.21  0 0 0 0 0.14  0 0 0 0.8 0'/></filter><rect width='100%' height='100%' filter='url(%23n)'/></svg>");
}

/* ---------- Main content ---------- */
#main-content { scroll-margin-top: 1rem; }
h1, h2, h3, h4 { color: var(--ink); letter-spacing: -0.01em; }
hr { border-color: rgba(43,39,34,0.15) !important; }

[data-testid="stFileUploader"] section,
[data-testid="stExpander"] {
    background: rgba(241,238,231,0.7);
    border: 1px solid rgba(43,39,34,0.12);
    border-radius: 10px;
}
[data-testid="stMetric"] {
    background: rgba(241,238,231,0.6);
    border: 1px solid rgba(43,39,34,0.10);
    border-radius: 10px;
    padding: 0.75rem 1rem;
}
.stButton > button[kind="primary"] { background: var(--ink); border: none; color: var(--paper); }
.stButton > button[kind="primary"]:hover { background: var(--accent); }

/* ---------- T4 Dashboard (CSS-only animations, no JS) ---------- */
@keyframes ciqFadeUp {
    from { opacity: 0; transform: translateY(10px); }
    to { opacity: 1; transform: translateY(0); }
}

@keyframes ciqStampIn {
    0% { opacity: 0; transform: scale(1.28) rotate(-20deg); }
    70% { opacity: 1; transform: scale(0.96) rotate(-7deg); }
    100% { opacity: 1; transform: scale(1) rotate(-9deg); }
}

.ciq-fade-in {
    animation: ciqFadeUp 0.42s cubic-bezier(0.22, 1, 0.36, 1) both;
}

/* Pill-style tab selector with silky frosted capsule track */
[data-testid="stButtonGroup"] {
    display: inline-flex;
    flex-wrap: wrap;
    gap: 0.42rem;
    padding: 0.38rem;
    margin: 0.35rem 0 1.25rem;
    border-radius: 999px;
    background: linear-gradient(135deg, rgba(255, 254, 251, 0.82), rgba(238, 232, 222, 0.72));
    border: 1px solid rgba(43, 39, 34, 0.11);
    box-shadow: 0 6px 20px rgba(43, 39, 34, 0.05), inset 0 1px 0 rgba(255, 255, 255, 0.85);
}
[data-testid="stButtonGroup"] button,
button[kind="pills"],
button[kind="pillsActive"],
button[kind="segmented_control"],
button[kind="segmented_controlActive"] {
    font-family: 'JetBrains Mono', monospace !important;
    font-weight: 700 !important;
    font-size: 0.82rem !important;
    letter-spacing: 0.01em !important;
    border-radius: 999px !important;
    padding: 0.48rem 1.2rem !important;
    border: 1px solid transparent !important;
    background: transparent !important;
    color: var(--muted) !important;
    box-shadow: none !important;
    transition: transform 0.2s ease, background 0.22s ease, color 0.2s ease, box-shadow 0.22s ease !important;
}
[data-testid="stButtonGroup"] button:hover,
button[kind="pills"]:hover,
button[kind="segmented_control"]:hover {
    transform: translateY(-1px);
    background: linear-gradient(135deg, rgba(255, 255, 255, 0.78), rgba(227, 234, 238, 0.65)) !important;
    color: var(--ink) !important;
    box-shadow: 0 4px 12px rgba(43, 39, 34, 0.07) !important;
}
button[kind="pillsActive"],
button[kind="segmented_controlActive"],
[data-testid="stButtonGroup"] button[aria-pressed="true"],
[data-testid="stButtonGroup"] button[aria-selected="true"] {
    background: linear-gradient(135deg, #2D3439 0%, #4A3830 100%) !important;
    color: #FAF9F6 !important;
    border-color: rgba(45, 52, 57, 0.35) !important;
    box-shadow: 0 6px 16px rgba(45, 52, 57, 0.22), inset 0 1px 0 rgba(255, 255, 255, 0.18) !important;
}

/* Overview header banner + final stamped circle (no text inside) */
.ciq-banner {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 1.25rem;
    padding: 1rem 1.35rem;
    margin-bottom: 1.15rem;
    border-radius: 16px;
    background: linear-gradient(125deg, rgba(255, 254, 251, 0.9) 0%, rgba(242, 236, 228, 0.78) 55%, rgba(228, 236, 240, 0.72) 100%);
    border: 1px solid rgba(43, 39, 34, 0.10);
    box-shadow: 0 10px 28px rgba(43, 39, 34, 0.05), inset 0 1px 0 rgba(255, 255, 255, 0.9);
    animation: ciqFadeUp 0.36s cubic-bezier(0.22, 1, 0.36, 1) both;
}
.ciq-banner-kicker {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.7rem;
    font-weight: 700;
    letter-spacing: 0.09em;
    text-transform: uppercase;
    color: var(--accent);
    margin: 0 0 0.2rem 0;
}
.ciq-banner-title {
    font-family: 'JetBrains Mono', monospace;
    font-size: 1.35rem;
    font-weight: 800;
    letter-spacing: -0.02em;
    color: var(--ink);
    margin: 0;
}
.ciq-banner-sub {
    font-size: 0.85rem;
    color: var(--muted);
    margin: 0.22rem 0 0 0;
}

/* Score-driven stamped circle: pure geometry & color, zero text */
.ciq-stamp {
    --ciq-stamp-ink: #6B645A;
    --ciq-stamp-soft: #EFECE6;
    --ciq-stamp-fill: #FAF9F6;
    --ciq-pct: 50%;
    position: relative;
    flex-shrink: 0;
    width: 72px;
    height: 72px;
    border-radius: 50%;
    padding: 5px;
    background: conic-gradient(var(--ciq-stamp-ink) var(--ciq-pct), rgba(43, 39, 34, 0.10) 0);
    box-shadow:
        0 8px 20px rgba(43, 39, 34, 0.10),
        inset 0 1px 2px rgba(255, 255, 255, 0.6);
    animation: ciqStampIn 0.55s cubic-bezier(0.22, 1, 0.36, 1) 0.12s both;
    transform: rotate(-9deg);
    transition: transform 0.25s ease, box-shadow 0.25s ease;
}
.ciq-stamp:hover {
    transform: rotate(0deg) scale(1.06);
    box-shadow: 0 12px 26px rgba(43, 39, 34, 0.15);
}
.ciq-stamp-ring {
    width: 100%;
    height: 100%;
    border-radius: 50%;
    background: radial-gradient(circle at 32% 28%, #FFFFFF 0%, var(--ciq-stamp-fill) 58%, var(--ciq-stamp-soft) 100%);
    border: 2px dashed var(--ciq-stamp-ink);
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: inset 0 0 0 3px rgba(255, 255, 255, 0.65);
}
.ciq-stamp-inner {
    width: 24px;
    height: 24px;
    border-radius: 50%;
    background: radial-gradient(circle at 35% 30%, rgba(255, 255, 255, 0.6), var(--ciq-stamp-ink) 88%);
    opacity: 0.85;
    box-shadow: 0 2px 6px rgba(43, 39, 34, 0.18), inset 0 1px 1px rgba(255, 255, 255, 0.45);
}
.ciq-stamp-low {
    --ciq-stamp-ink: #2D6A4F;
    --ciq-stamp-soft: #C9E7D5;
    --ciq-stamp-fill: #EDF8F1;
}
.ciq-stamp-medium {
    --ciq-stamp-ink: #B07A18;
    --ciq-stamp-soft: #F7DFA2;
    --ciq-stamp-fill: #FEF7E4;
}
.ciq-stamp-high {
    --ciq-stamp-ink: #A63A2A;
    --ciq-stamp-soft: #F3C4BC;
    --ciq-stamp-fill: #FDECE9;
}

/* 2x2 Pastel KPI cards with silky diagonal washes */
.ciq-kpi-grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 0.82rem;
    margin-bottom: 1.05rem;
}
@media (max-width: 700px) {
    .ciq-kpi-grid { grid-template-columns: 1fr; }
}
.ciq-card {
    position: relative;
    overflow: hidden;
    border-radius: 14px;
    padding: 1rem 1.1rem;
    border: 1px solid rgba(43, 39, 34, 0.09);
    box-shadow: 0 6px 18px rgba(43, 39, 34, 0.045), inset 0 1px 0 rgba(255, 255, 255, 0.82);
    transition: transform 0.22s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.22s ease;
    animation: ciqFadeUp 0.45s cubic-bezier(0.22, 1, 0.36, 1) both;
}
.ciq-card::before {
    content: "";
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 3px;
    background: var(--ciq-card-accent, rgba(43, 39, 34, 0.2));
}
.ciq-card:nth-child(2) { animation-delay: 0.05s; }
.ciq-card:nth-child(3) { animation-delay: 0.1s; }
.ciq-card:nth-child(4) { animation-delay: 0.15s; }
.ciq-card:hover {
    transform: translateY(-3px);
    box-shadow: 0 14px 28px rgba(43, 39, 34, 0.09), inset 0 1px 0 rgba(255, 255, 255, 0.9);
}
.ciq-card-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 0.5rem;
}
.ciq-card-label {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.7rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: var(--muted);
}
.ciq-card-value {
    font-family: 'JetBrains Mono', monospace;
    font-size: 1.6rem;
    font-weight: 800;
    font-variant-numeric: tabular-nums;
    color: var(--ink);
    margin-top: 0.35rem;
    line-height: 1.12;
}
.ciq-card-note {
    font-size: 0.77rem;
    color: var(--muted);
    margin-top: 0.25rem;
}
.ciq-card-total {
    background: linear-gradient(145deg, #F6F4FC 0%, #E7EAF5 100%);
    --ciq-card-accent: linear-gradient(90deg, #747BA8, #A0A8CC);
}
.ciq-card-highcrit {
    background: linear-gradient(145deg, #FEF4F2 0%, #F8DFDC 100%);
    --ciq-card-accent: linear-gradient(90deg, #C26050, #DF9284);
}
.ciq-card-lowconf {
    background: linear-gradient(145deg, #F0F7F9 0%, #DFECEF 100%);
    --ciq-card-accent: linear-gradient(90deg, #528492, #86B2BD);
}
.ciq-risk-low {
    background: linear-gradient(145deg, #F0F8F3 0%, #DDEFE3 100%);
    --ciq-card-accent: linear-gradient(90deg, #2D6A4F, #6FA68B);
}
.ciq-risk-medium {
    background: linear-gradient(145deg, #FEF8EA 0%, #F7E8C3 100%);
    --ciq-card-accent: linear-gradient(90deg, #B07A18, #D9AD59);
}
.ciq-risk-high {
    background: linear-gradient(145deg, #FEF0ED 0%, #F8D9D3 100%);
    --ciq-card-accent: linear-gradient(90deg, #A63A2A, #D37969);
}

.ciq-partial-badge {
    display: inline-block;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.65rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    padding: 0.14rem 0.5rem;
    border-radius: 999px;
    background: linear-gradient(135deg, #FFF5D6, #F8E2A6);
    color: #825600;
    border: 1px solid rgba(130, 86, 0, 0.25);
}

/* Content panels */
.ciq-panel {
    background: linear-gradient(170deg, rgba(255, 254, 251, 0.92), rgba(244, 239, 231, 0.80));
    border: 1px solid rgba(43, 39, 34, 0.09);
    border-left: 3px solid rgba(180, 83, 42, 0.55);
    border-radius: 13px;
    padding: 1rem 1.15rem;
    margin-bottom: 0.88rem;
    box-shadow: 0 6px 18px rgba(43, 39, 34, 0.04), inset 0 1px 0 rgba(255, 255, 255, 0.88);
    transition: transform 0.2s ease, box-shadow 0.2s ease;
    animation: ciqFadeUp 0.48s cubic-bezier(0.22, 1, 0.36, 1) both;
}
.ciq-panel:hover {
    transform: translateY(-2px);
    box-shadow: 0 12px 24px rgba(43, 39, 34, 0.075);
}
.ciq-panel-title {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.74rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: var(--accent);
    margin: 0 0 0.48rem 0;
}
.ciq-panel-text {
    font-size: 0.92rem;
    line-height: 1.58;
    color: var(--ink);
    margin: 0;
}
.ciq-suggestion-list {
    margin: 0.2rem 0 0 1.15rem;
    padding: 0;
    font-size: 0.9rem;
    line-height: 1.52;
    color: var(--ink);
}
.ciq-suggestion-list li { margin-bottom: 0.4rem; }

/* Severity badges */
.ciq-badge {
    display: inline-block;
    padding: 0.22rem 0.68rem;
    border-radius: 999px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.71rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    white-space: nowrap;
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.6);
}
.ciq-badge-critical {
    background: linear-gradient(135deg, #FCE4E4, #F5CACA);
    color: #841C18;
    border: 1px solid rgba(132, 28, 24, 0.22);
}
.ciq-badge-high {
    background: linear-gradient(135deg, #FDECE4, #F8D4C4);
    color: #9A3412;
    border: 1px solid rgba(154, 52, 18, 0.22);
}
.ciq-badge-medium {
    background: linear-gradient(135deg, #FEF5DC, #F7E2AA);
    color: #7D5200;
    border: 1px solid rgba(125, 82, 0, 0.22);
}
.ciq-badge-low {
    background: linear-gradient(135deg, #E8F6EC, #CFEAD8);
    color: #205736;
    border: 1px solid rgba(32, 87, 54, 0.22);
}
.ciq-badge-muted {
    background: linear-gradient(135deg, #F2EFE9, #E4DFD6);
    color: #635C52;
    border: 1px solid rgba(99, 92, 82, 0.22);
}

/* Scrollable document preview & quote highlights */
.ciq-doc-preview {
    max-height: 520px;
    overflow-y: auto;
    background: linear-gradient(180deg, #FFFEFC 0%, #FAF7F1 100%);
    border: 1px solid rgba(43, 39, 34, 0.12);
    border-radius: 14px;
    padding: 1.1rem 1.25rem;
    font-family: ui-monospace, 'Cascadia Mono', 'JetBrains Mono', monospace;
    font-size: 0.81rem;
    line-height: 1.7;
    white-space: pre-wrap;
    word-break: break-word;
    color: var(--ink);
    box-shadow: 0 10px 28px rgba(43, 39, 34, 0.055), inset 0 1px 0 rgba(255, 255, 255, 0.92);
    animation: ciqFadeUp 0.46s cubic-bezier(0.22, 1, 0.36, 1) both;
}
.ciq-doc-preview::-webkit-scrollbar { width: 8px; }
.ciq-doc-preview::-webkit-scrollbar-track { background: rgba(241, 238, 231, 0.7); border-radius: 999px; }
.ciq-doc-preview::-webkit-scrollbar-thumb { background: rgba(107, 100, 90, 0.35); border-radius: 999px; }
.ciq-doc-preview::-webkit-scrollbar-thumb:hover { background: rgba(180, 83, 42, 0.55); }
.ciq-hl {
    background: linear-gradient(180deg, rgba(253, 224, 128, 0.34), rgba(248, 206, 86, 0.46));
    border-radius: 4px;
    padding: 0 2px;
}
.ciq-hl-active {
    background: linear-gradient(180deg, #FFF0A8, #FFD86E);
    border-bottom: 2px solid var(--accent);
    border-radius: 4px;
    padding: 1px 3px;
    font-weight: 600;
    box-shadow: 0 2px 6px rgba(180, 83, 42, 0.14);
}

/* Findings table header & rows */
.ciq-table-head {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.7rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: var(--muted);
    padding: 0 0.25rem 0.35rem;
    border-bottom: 1px solid rgba(43, 39, 34, 0.14);
    margin-bottom: 0.4rem;
}
.ciq-row-text {
    font-size: 0.9rem;
    color: var(--ink);
    line-height: 1.4;
}
.ciq-quote-box {
    background: linear-gradient(135deg, #FFFEFC, #F6F1E8);
    border-left: 3px solid var(--accent);
    border-radius: 8px;
    padding: 0.75rem 0.95rem;
    font-family: ui-monospace, 'Cascadia Mono', 'JetBrains Mono', monospace;
    font-size: 0.82rem;
    line-height: 1.58;
    white-space: pre-wrap;
    word-break: break-word;
    color: var(--ink);
    margin: 0.35rem 0 0.75rem;
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.9);
}

/* Silky card containers & buttons */
[data-testid="stHorizontalBlock"] {
    align-items: center;
}
div[data-testid="stVerticalBlockBorderWrapper"],
div[data-testid="stLayoutWrapper"] > div[data-testid="stVerticalBlock"] {
    background: #FCFAF6;
    border: 1px solid var(--line) !important;
    border-radius: 12px !important;
    padding: 0.72rem 0.95rem !important;
    box-shadow: 0 8px 22px -20px rgba(28, 27, 24, 0.4), inset 0 1px 0 rgba(255, 255, 255, 0.85);
    transition: transform 0.2s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.2s ease, border-color 0.2s ease;
}
div[data-testid="stVerticalBlockBorderWrapper"]:hover,
div[data-testid="stLayoutWrapper"] > div[data-testid="stVerticalBlock"]:hover {
    transform: translateY(-1px);
    box-shadow: 0 12px 26px -18px rgba(28, 27, 24, 0.45), inset 0 1px 0 rgba(255, 255, 255, 0.9);
    border-color: rgba(143, 91, 61, 0.32) !important;
}
.stButton > button[kind="secondary"] {
    border-radius: 999px !important;
    background: linear-gradient(135deg, rgba(255, 254, 251, 0.95), rgba(235, 231, 224, 0.9)) !important;
    border: 1px solid rgba(43, 39, 34, 0.16) !important;
    color: var(--ink) !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-size: 0.8rem !important;
    font-weight: 700 !important;
    transition: transform 0.18s ease, background 0.2s ease, color 0.18s ease, box-shadow 0.2s ease !important;
}
.stButton > button[kind="secondary"]:hover {
    transform: translateY(-1px);
    background: linear-gradient(135deg, #2D3439, #4A3830) !important;
    color: #FAF9F6 !important;
    border-color: transparent !important;
    box-shadow: 0 6px 14px rgba(45, 52, 57, 0.2) !important;
}
.stButton > button[kind="primary"] {
    border-radius: 999px !important;
    background: linear-gradient(135deg, #2D3439 0%, #4A3830 100%) !important;
    font-family: 'JetBrains Mono', monospace !important;
    font-weight: 700 !important;
    box-shadow: 0 6px 16px rgba(45, 52, 57, 0.2) !important;
    transition: transform 0.18s ease, background 0.2s ease, box-shadow 0.2s ease !important;
}
.stButton > button[kind="primary"]:hover {
    transform: translateY(-1px);
    background: linear-gradient(135deg, #B4532A 0%, #8C3C1C 100%) !important;
    box-shadow: 0 8px 20px rgba(180, 83, 42, 0.28) !important;
}

/* ============================================================
   ContractIQ — Editorial landing + harmonised workspace
   ============================================================ */

/* ---------- Editorial hero ---------- */
.ciq-hero {
    width: 100%;
    min-height: min(88vh, 760px);
    padding: 1.5rem 0 2.25rem;
    display: grid;
    grid-template-columns: minmax(0, 0.82fr) minmax(0, 1.18fr);
    align-items: center;
}
.ciq-hero-text { padding: 0 1rem 0 max(5vw, 2rem); }

.stApp .ciq-title {
    display: inline-block;
    font-family: var(--font-sans);
    font-weight: 800;
    font-size: clamp(2.8rem, 5.6vw, 5.2rem);
    letter-spacing: -0.06em;
    line-height: 0.95;
    margin: 0;
    padding: 0 0.08em 0.04em 0;
    color: var(--ink);
    background-color: var(--ink);
    background-image: radial-gradient(ellipse 1.5em 160% at var(--ciq-mx, 50%) 50%,
        rgba(184, 165, 214, var(--ciq-glow, 0)), rgba(184, 165, 214, 0) 100%);
    -webkit-background-clip: text;
            background-clip: text;
    -webkit-text-fill-color: transparent;
}

.stApp .ciq-sub {
    font-family: var(--font-mono);
    font-weight: 600;
    font-size: clamp(0.68rem, 0.82vw, 0.78rem);
    letter-spacing: 0.16em;
    text-transform: uppercase;
    white-space: normal;
    color: var(--muted);
    margin: 0.95rem 0 0.85rem;
}
.stApp .ciq-tagline {
    font-family: var(--font-sans);
    font-size: clamp(1rem, 1.35vw, 1.24rem);
    line-height: 1.48;
    color: var(--ink);
    max-width: 30rem;
    margin: 0 0 1.7rem;
}
.stApp .ciq-tagline strong { font-weight: 800; }

/* No hover link icon beside landing headings */
.ciq-hero [data-testid="stHeaderActionElements"],
.ciq-feature-stack [data-testid="stHeaderActionElements"] { display: none !important; }

/* ---------- Floating scroll items (no bar, no backdrop) ---------- */
.ciq-float {
    position: fixed;
    top: 0.75rem;
    z-index: 999991;
    max-width: 44vw;
    text-align: center;
    font-family: var(--font-sans);
    font-size: clamp(0.8rem, 1.05vw, 0.95rem);
    line-height: 1.3;
    opacity: 0;
    visibility: hidden;
    transform: translate(-50%, -0.8rem);
    transition: opacity 0.4s ease, transform 0.4s ease, visibility 0s 0.4s;
}
.ciq-float.is-visible {
    opacity: 0.7;
    visibility: visible;
    transform: translate(-50%, 0);
    transition: opacity 0.4s ease, transform 0.4s ease;
}
.ciq-float-tagline {
    font-size: clamp(0.9rem, 1.45vw, 1.25rem);
    left: 25%;
    padding: 0.55rem 0;
    font-weight: 600;
    color: #3A3836;
    text-shadow: 0 0 6px var(--paper), 0 0 10px var(--paper), 0 0 14px var(--paper);
}
.stApp a.ciq-float-link {
    left: 75%;
    padding: 0.55rem 1.1rem;
    border-radius: 999px;
    background: #233831;
    color: #FBF9F5 !important;
    font-weight: 600;
    text-decoration: none !important;
}
.ciq-signin { position: fixed; top: 0.75rem; right: 1.25rem; z-index: 999992; }
.ciq-signin summary {
    list-style: none;
    cursor: pointer;
    padding: 0.55rem 1.1rem;
    border-radius: 999px;
    background: #000;
    color: #FFF;
    font-size: 0.9rem;
    font-weight: 600;
    opacity: 0.7;
}
.ciq-signin summary::-webkit-details-marker { display: none; }
.ciq-signin summary:hover, .ciq-signin summary:focus-visible { opacity: 0.85; }
.ciq-signin span {
    position: absolute;
    right: 0;
    margin-top: 0.4rem;
    white-space: nowrap;
    padding: 0.45rem 0.75rem;
    border-radius: 6px;
    background: #FBF9F5;
    border: 1px solid var(--line);
    font-size: 0.8rem;
}
.stApp a.ciq-float-link:hover { background: #2E493F; }
.stApp a.ciq-float-link:focus-visible { outline: 2px solid #233831; outline-offset: 3px; }

.ciq-hero-img { height: 100%; display: flex; align-items: center; justify-content: flex-end; overflow: visible; }
.ciq-hero-img img {
    width: 100%;
    height: auto;
    display: block;
    filter: contrast(1.03) saturate(1.04);
    mix-blend-mode: multiply;
    -webkit-mask-image:
        linear-gradient(to right, transparent 0%, #000 3.5%),
        linear-gradient(to left, transparent 0%, #000 3.2%),
        linear-gradient(to bottom, transparent 0%, #000 2.2%),
        linear-gradient(to top, transparent 0%, #000 2%),
        radial-gradient(ellipse 30% 20% at 0% 100%, transparent 0%, rgba(0, 0, 0, 0.5) 55%, #000 100%);
    -webkit-mask-composite: source-in;
            mask-image:
        linear-gradient(to right, transparent 0%, #000 3.5%),
        linear-gradient(to left, transparent 0%, #000 3.2%),
        linear-gradient(to bottom, transparent 0%, #000 2.2%),
        linear-gradient(to top, transparent 0%, #000 2%),
        radial-gradient(ellipse 30% 20% at 0% 100%, transparent 0%, rgba(0, 0, 0, 0.5) 55%, #000 100%);
            mask-composite: intersect;
}

/* ---------- Sticky-stacking feature panels ---------- */
.ciq-feature-stack {
    position: relative;
    z-index: 2;
    width: 100%;
    max-width: 1240px;
    margin: 1.5rem auto 3.5rem;
    display: flex;
    flex-direction: column;
    gap: 2rem;
}
/* Short hold once all three cards are stacked */
.ciq-feature-stack::after { content: ""; height: 14vh; }
.ciq-feature-panel {
    flex: none;
    height: 540px;
    box-sizing: border-box;
    /* Equalises the sticky boundary so the finished stack scrolls away as one */
    margin-bottom: calc((2 - var(--stack-index, 0)) * 1.25rem);
    position: sticky;
    top: calc(5.1rem + (var(--stack-index, 0) * 1.25rem));
    z-index: calc(10 + (var(--stack-index, 0) * 10));
    display: flex;
    flex-direction: column;
    gap: clamp(1.2rem, 2vw, 1.8rem);
    padding: clamp(1.35rem, 2.6vw, 2.5rem);
    border: 1px solid var(--panel-line, rgba(28, 27, 24, 0.18));
    border-radius: 3px;
    background: var(--panel-bg, var(--paper-deep));
    color: var(--panel-ink, var(--ink));
    box-shadow: 0 28px 60px -38px rgba(28, 27, 24, 0.55);
    overflow: hidden;
}
.ciq-panel-understand { --panel-bg: #964A55; --panel-ink: #FBF9F5; --panel-line: rgba(251,249,245,0.22); }
.ciq-panel-assess { --panel-bg: #DDD6E8; --panel-ink: #2A2733; --panel-line: rgba(42,39,51,0.16); }
.ciq-panel-decide { --panel-bg: #D6E2D8; --panel-ink: #233029; --panel-line: rgba(35,48,41,0.16); }

.ciq-feature-head {
    display: grid;
    grid-template-columns: minmax(0, 1.08fr) minmax(0, 0.92fr);
    gap: clamp(1rem, 3vw, 3rem);
    align-items: start;
}
.stApp .ciq-feature-kicker {
    font-family: var(--font-mono);
    font-size: 0.7rem;
    font-weight: 700;
    letter-spacing: 0.13em;
    text-transform: uppercase;
    opacity: 0.78;
    margin: 0 0 0.7rem;
}
.stApp .ciq-feature-title {
    font-family: var(--font-sans);
    font-weight: 800;
    font-size: clamp(1.8rem, 3.5vw, 3.35rem);
    line-height: 1.02;
    letter-spacing: -0.045em;
    margin: 0;
    color: inherit;
}
.stApp .ciq-feature-desc {
    font-family: var(--font-sans);
    font-size: clamp(0.93rem, 1.08vw, 1.08rem);
    line-height: 1.58;
    margin: 0.2rem 0 0;
    color: inherit;
    opacity: 0.9;
    max-width: 33rem;
}

/* Embedded UI previews */
.ciq-feature-preview {
    margin-top: auto;
    flex: 1;
    min-height: 0;
    display: flex;
    overflow: hidden;
    border-radius: 5px;
    border: 1px solid rgba(28, 27, 24, 0.16);
    background: #FCFBF8;
    color: var(--ink);
    box-shadow: 0 18px 44px -30px rgba(0, 0, 0, 0.55);
}
.ciq-pv-shell { width: 100%; display: flex; flex-direction: column; }
.ciq-pv-topbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 0.75rem;
    padding: 0.6rem 0.85rem;
    border-bottom: 1px solid var(--line);
    background: #F4F1EA;
    font-family: var(--font-mono);
    font-size: 0.64rem;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: var(--muted);
}
.ciq-pv-topbar strong { color: var(--ink); font-weight: 700; }
.ciq-pv-body { flex: 1; padding: 0.9rem; display: flex; gap: 0.85rem; }
.ciq-pv-docpane {
    width: 42%;
    border: 1px solid var(--line);
    border-radius: 3px;
    background: #F8F5EE;
    padding: 0.75rem;
    display: flex;
    flex-direction: column;
    gap: 0.38rem;
}
.ciq-pv-docpane span {
    display: block;
    height: 5px;
    border-radius: 99px;
    background: rgba(28, 27, 24, 0.14);
}
.ciq-pv-docpane span:nth-child(2n) { width: 82%; }
.ciq-pv-docpane span:nth-child(3n) { width: 64%; }
.ciq-pv-docpane .ciq-pv-doc-title {
    height: auto;
    background: none;
    font-family: var(--font-mono);
    font-size: 0.58rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    margin-bottom: 0.25rem;
}
.ciq-pv-fields { flex: 1; display: flex; flex-direction: column; gap: 0.42rem; }
.ciq-pv-field {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 0.6rem;
    padding: 0.42rem 0.55rem;
    border: 1px solid var(--line);
    border-radius: 3px;
    background: #FFFFFF;
    font-size: 0.68rem;
    line-height: 1.25;
}
.ciq-pv-field small {
    display: block;
    font-family: var(--font-mono);
    font-size: 0.54rem;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: var(--muted);
}
.ciq-pv-tag {
    flex-shrink: 0;
    padding: 0.14rem 0.4rem;
    border-radius: 999px;
    border: 1px solid var(--line);
    background: var(--paper-deep);
    font-family: var(--font-mono);
    font-size: 0.52rem;
    text-transform: uppercase;
    color: var(--muted);
}
.ciq-pv-list { width: 100%; display: flex; flex-direction: column; }
.ciq-pv-row {
    display: grid;
    grid-template-columns: minmax(0, 1fr) auto auto;
    align-items: center;
    gap: 0.75rem;
    padding: 0.58rem 0.7rem;
    border-bottom: 1px solid var(--line);
    font-size: 0.72rem;
}
.ciq-pv-row:last-child { border-bottom: none; }
.ciq-pv-row small {
    display: block;
    margin-top: 0.1rem;
    font-family: var(--font-mono);
    font-size: 0.54rem;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: var(--muted);
}
.ciq-pv-pill {
    padding: 0.18rem 0.48rem;
    border-radius: 999px;
    border: 1px solid var(--line);
    font-family: var(--font-mono);
    font-size: 0.55rem;
    font-weight: 700;
    text-transform: uppercase;
    background: var(--paper-deep);
}
.ciq-pv-pill.pv-med { background: #EFE5C9; color: #6F5312; border-color: rgba(111,83,18,0.2); }
.ciq-pv-pill.pv-low { background: #E1E8DA; color: #3D5A3B; border-color: rgba(61,90,59,0.2); }
.ciq-pv-pill.pv-high { background: #EED8CE; color: #7E4328; border-color: rgba(126,67,40,0.2); }
.ciq-pv-pill.pv-ok { background: #E3E8DC; color: #40513C; border-color: rgba(64,81,60,0.2); }
.ciq-pv-status {
    font-family: var(--font-mono);
    font-size: 0.54rem;
    text-transform: uppercase;
    color: var(--muted);
}
.ciq-pv-decision { width: 100%; display: grid; grid-template-columns: 0.78fr 1.22fr; gap: 0.75rem; }
.ciq-pv-score {
    border: 1px solid var(--line);
    border-radius: 3px;
    background: #F6F1E6;
    padding: 0.7rem;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    gap: 0.5rem;
}
.ciq-pv-score strong {
    font-family: var(--font-sans);
    font-size: 1.45rem;
    letter-spacing: -0.04em;
    color: var(--ink);
}
.ciq-pv-score small {
    font-family: var(--font-mono);
    font-size: 0.54rem;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: var(--muted);
}
.ciq-pv-findings { border: 1px solid var(--line); border-radius: 3px; background: #FFFFFF; overflow: hidden; }
.ciq-pv-finding { padding: 0.58rem 0.7rem; border-bottom: 1px solid var(--line); }
.ciq-pv-finding:last-child { border-bottom: none; }
.ciq-pv-finding strong { font-size: 0.72rem; font-weight: 600; }
.ciq-pv-finding p {
    margin: 0.2rem 0 0;
    font-family: var(--font-mono);
    font-size: 0.56rem;
    line-height: 1.45;
    color: var(--muted);
}
.ciq-pv-cite {
    display: inline-block;
    margin-top: 0.28rem;
    font-family: var(--font-mono);
    font-size: 0.52rem;
    text-transform: uppercase;
    letter-spacing: 0.07em;
    color: var(--accent);
}

/* ---------- Landing upload entry points ---------- */
.ciq-upload-section {
    position: relative;
    z-index: 4;
    max-width: 1020px;
    margin: 2.5rem auto 1.25rem;
    padding: clamp(1.3rem, 2.4vw, 2rem);
    border: 1px solid var(--line);
    border-radius: 4px;
    background: var(--paper-deep);
}
.stApp .ciq-upload-section h2 {
    font-family: var(--font-sans);
    font-size: clamp(1.5rem, 2.6vw, 2.25rem);
    font-weight: 800;
    letter-spacing: -0.04em;
    line-height: 1.05;
    margin: 0.25rem 0 0.55rem;
}
.stApp .ciq-upload-section p { color: var(--muted); line-height: 1.55; margin: 0; max-width: 40rem; }
.stApp .ciq-upload-section .ciq-feature-kicker { color: var(--accent); opacity: 1; }

[data-testid="stFileUploader"] section {
    background: #FCFBF8;
    border: 1px dashed rgba(28, 27, 24, 0.3);
    border-radius: 4px;
    padding: 1.15rem 1.25rem;
}
[data-testid="stFileUploader"] section:hover { border-color: var(--accent); }
[data-testid="stExpander"] {
    background: #FCFBF8;
    border: 1px solid var(--line);
    border-radius: 4px;
}
#ciq-upload { scroll-margin-top: 4rem; }

/* ---------- Compact workspace harmonisation ---------- */
.ciq-workspace-marker { display: block; height: 0; overflow: hidden; }
.ciq-workspace-head {
    display: flex;
    align-items: flex-end;
    justify-content: space-between;
    gap: 1rem;
    padding: 0.15rem 0 0.7rem;
    border-bottom: 1px solid var(--line);
    margin-bottom: 0.6rem;
}
.ciq-workspace-title {
    font-family: var(--font-sans);
    font-size: 1.18rem;
    font-weight: 800;
    letter-spacing: -0.04em;
    color: var(--ink);
}
.ciq-workspace-sub {
    margin-left: 0.6rem;
    font-family: var(--font-mono);
    font-size: 0.62rem;
    letter-spacing: 0.09em;
    text-transform: uppercase;
    color: var(--muted);
}
.ciq-workspace-badge {
    font-family: var(--font-mono);
    font-size: 0.58rem;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    padding: 0.22rem 0.5rem;
    border: 1px solid var(--line);
    border-radius: 999px;
    color: var(--muted);
}
body:has(.ciq-workspace-marker) .block-container { padding-top: 0.65rem !important; }
body:has(.ciq-workspace-marker) [data-testid="stExpander"] { margin-bottom: 0.35rem; }
body:has(.ciq-workspace-marker) [data-testid="stExpander"] summary { padding: 0.35rem 0.65rem; }

/* Warm, muted workspace surfaces */
.ciq-banner {
    background: linear-gradient(125deg, #FCFAF6 0%, #EFECE4 58%, #E7E3DA 100%);
    border-color: var(--line);
}
.ciq-card-total { background: linear-gradient(145deg, #F3F1F0 0%, #E6E2E0 100%); --ciq-card-accent: linear-gradient(90deg, #8D8580, #B1A7A0); }
.ciq-card-highcrit { background: linear-gradient(145deg, #F7ECE6 0%, #EED9CE 100%); --ciq-card-accent: linear-gradient(90deg, #A05B3E, #C98B6D); }
.ciq-card-lowconf { background: linear-gradient(145deg, #EEF1EC 0%, #DDE4D8 100%); --ciq-card-accent: linear-gradient(90deg, #6D7A69, #99A694); }
.ciq-risk-low { background: linear-gradient(145deg, #EEF3EA 0%, #DDE6D5 100%); --ciq-card-accent: linear-gradient(90deg, #5B7055, #8EA386); }
.ciq-risk-medium { background: linear-gradient(145deg, #F6EFDF 0%, #EADEBF 100%); --ciq-card-accent: linear-gradient(90deg, #9B7A34, #C9AB69); }
.ciq-risk-high { background: linear-gradient(145deg, #F6E8E0 0%, #EBD3C4 100%); --ciq-card-accent: linear-gradient(90deg, #9A5336, #C68160); }
.ciq-badge-critical { background: #EDD9D4; color: #7A2E24; border-color: rgba(122, 46, 36, 0.22); }
.ciq-badge-high { background: #F1E1D5; color: #83462B; border-color: rgba(131, 70, 43, 0.22); }
.ciq-badge-medium { background: #F1E8D0; color: #6E5314; border-color: rgba(110, 83, 20, 0.22); }
.ciq-badge-low { background: #E2E9DB; color: #3C5737; border-color: rgba(60, 87, 55, 0.22); }
.ciq-badge-muted { background: #EAE6DE; color: #5F5A51; border-color: rgba(95, 90, 81, 0.22); }
.ciq-panel { background: #FCFAF6; border-color: var(--line); }
.ciq-doc-preview { background: #FFFEFB; border-color: var(--line); }
.ciq-quote-box { background: #F8F4EC; border-left-color: var(--accent); }

/* ---------- Chat window (reference: screenshot 4) ---------- */
div[data-testid="stVerticalBlockBorderWrapper"]:has(.ciq-chat-marker),
div[data-testid="stLayoutWrapper"] > div[data-testid="stVerticalBlock"]:has(.ciq-chat-marker) {
    width: 100%;
    max-width: 920px;
    margin: 0.85rem auto 0.6rem;
    padding: 1rem 1.15rem !important;
    border: 1px solid var(--line) !important;
    border-radius: 14px !important;
    background: #FCFBF8 !important;
    box-shadow: 0 22px 50px -34px rgba(28, 27, 24, 0.42);
    transform: none !important;
}
div[data-testid="stVerticalBlockBorderWrapper"]:has(.ciq-chat-marker):hover,
div[data-testid="stLayoutWrapper"] > div[data-testid="stVerticalBlock"]:has(.ciq-chat-marker):hover {
    transform: none !important;
    border-color: var(--line) !important;
}
div[data-testid="stLayoutWrapper"] > div[data-testid="stVerticalBlock"]:has(.ciq-chat-open-body) {
    min-height: min(64vh, 560px);
}
div[data-testid="stLayoutWrapper"] > div[data-testid="stVerticalBlock"]:has(.ciq-chat-marker) > div[data-testid="stElementContainer"]:has([data-testid="stChatInput"]) {
    margin-top: auto;
    padding-top: 0.8rem;
}
.ciq-chat-marker { display: block; height: 0; overflow: hidden; }
.ciq-chat-status {
    display: inline-flex;
    align-items: center;
    gap: 0.48rem;
    font-family: var(--font-mono);
    font-size: 0.66rem;
    font-weight: 600;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: var(--muted);
    padding-top: 0.35rem;
}
.ciq-chat-dot {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: var(--ink);
    display: inline-block;
}
.ciq-chat-collapsed {
    border-top: 1px solid var(--line);
    margin-top: 0.5rem;
    padding-top: 0.2rem;
}
.stApp .ciq-chat-collapsed-note {
    font-size: 0.86rem;
    line-height: 1.5;
    color: var(--muted);
    margin: 0.45rem 0 0.55rem;
}
.ciq-chat-suggestions { display: flex; flex-direction: column; }
.ciq-chat-suggestion {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 1rem;
    padding: 0.55rem 0.1rem;
    border-top: 1px solid var(--line);
    font-size: 0.84rem;
    color: var(--ink);
}
.ciq-chat-suggestion span:last-child {
    font-family: var(--font-mono);
    font-size: 0.55rem;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: var(--muted);
}
.st-key-ciq_chat_toggle button { min-height: 0 !important; }
.ciq-chat-open-body { animation: ciqChatOpen 0.28s cubic-bezier(0.22, 1, 0.36, 1) both; }
@keyframes ciqChatOpen {
    from { opacity: 0; transform: translateY(8px); }
    to { opacity: 1; transform: translateY(0); }
}
div[data-testid="stVerticalBlockBorderWrapper"]:has(.ciq-chat-marker) [data-testid="stChatMessage"],
div[data-testid="stLayoutWrapper"] > div[data-testid="stVerticalBlock"]:has(.ciq-chat-marker) [data-testid="stChatMessage"] {
    background: transparent;
    border: none;
    border-bottom: 1px solid var(--line);
    border-radius: 0;
    padding: 0.62rem 0.1rem;
    margin: 0;
}
div[data-testid="stVerticalBlockBorderWrapper"]:has(.ciq-chat-marker) [data-testid="stChatMessage"]:last-of-type,
div[data-testid="stLayoutWrapper"] > div[data-testid="stVerticalBlock"]:has(.ciq-chat-marker) [data-testid="stChatMessage"]:last-of-type { border-bottom: none; }
div[data-testid="stVerticalBlockBorderWrapper"]:has(.ciq-chat-marker) [data-testid^="stChatMessageAvatar"],
div[data-testid="stLayoutWrapper"] > div[data-testid="stVerticalBlock"]:has(.ciq-chat-marker) [data-testid^="stChatMessageAvatar"] { display: none; }
div[data-testid="stVerticalBlockBorderWrapper"]:has(.ciq-chat-marker) [data-testid="stChatInput"],
div[data-testid="stLayoutWrapper"] > div[data-testid="stVerticalBlock"]:has(.ciq-chat-marker) [data-testid="stChatInput"] {
    background: #FFFFFF;
    border: 1px solid var(--line);
    border-radius: 11px;
    padding: 0.35rem 0.45rem 0.35rem 0.8rem;
    box-shadow: 0 4px 14px -10px rgba(28, 27, 24, 0.35);
}
div[data-testid="stVerticalBlockBorderWrapper"]:has(.ciq-chat-marker) [data-testid="stChatInput"] textarea,
div[data-testid="stLayoutWrapper"] > div[data-testid="stVerticalBlock"]:has(.ciq-chat-marker) [data-testid="stChatInput"] textarea {
    font-family: var(--font-sans);
    font-size: 0.9rem;
    color: var(--ink);
}
div[data-testid="stVerticalBlockBorderWrapper"]:has(.ciq-chat-marker) [data-testid="stChatInput"] button,
div[data-testid="stLayoutWrapper"] > div[data-testid="stVerticalBlock"]:has(.ciq-chat-marker) [data-testid="stChatInput"] button {
    background: var(--ink) !important;
    color: var(--paper) !important;
    border-radius: 8px !important;
    min-height: 2rem !important;
    height: 2rem !important;
    width: 2rem !important;
}
div[data-testid="stVerticalBlockBorderWrapper"]:has(.ciq-chat-marker) .ciq-chat-body-marker,
div[data-testid="stLayoutWrapper"] > div[data-testid="stVerticalBlock"]:has(.ciq-chat-marker) .ciq-chat-body-marker { display: block; height: 0; overflow: hidden; }

/* Hide the tiny helper iframe that binds the hero pointer interaction */
div[data-testid="stElementContainer"]:has(iframe[data-testid="stIFrame"]) { display: none !important; }

/* ---------- Responsive / accessibility ---------- */
@media (max-width: 900px) {
    .ciq-hero { grid-template-columns: 1fr; min-height: auto; padding: 2.5rem 0; }
    .ciq-hero-text { padding: 0 1.5rem; }
    .ciq-hero-img { margin-top: 1.75rem; }
        .ciq-feature-head { grid-template-columns: 1fr; gap: 0.75rem; }
    .ciq-pv-body, .ciq-pv-decision { flex-direction: column; display: flex; }
    .ciq-pv-docpane { width: 100%; }
    div[data-testid="stVerticalBlockBorderWrapper"]:has(.ciq-chat-marker),
    div[data-testid="stLayoutWrapper"] > div[data-testid="stVerticalBlock"]:has(.ciq-chat-marker) { margin: 0.5rem 0; max-width: 100%; }
}
.ciq-short { display: none; }

/* ---------- Tablet and phone: stacked cards ---------- */
@media (max-width: 900px) {
    .ciq-feature-panel {
        height: min(600px, calc(100vh - 10rem));
        height: min(600px, calc(100svh - 10rem));
        top: calc(6.4rem + env(safe-area-inset-top, 0px) + (var(--stack-index, 0) * 0.75rem));
        margin-bottom: calc((2 - var(--stack-index, 0)) * 0.75rem);
        padding: 1.15rem;
        gap: 0.9rem;
    }
    .ciq-feature-preview { min-height: 0; }
}
@media (max-width: 640px) {
    .ciq-hero { padding: 4.5rem 0 1.5rem; }
    .ciq-hero-text { padding: 0 0.25rem; }
    .stApp .ciq-title { font-size: clamp(2.8rem, 14vw, 4rem); }
    .stApp .ciq-feature-title { font-size: 1.5rem; }
    .stApp .ciq-feature-desc { font-size: 0.88rem; line-height: 1.45; }
    /* Simpler previews so each card fits */
    .ciq-pv-docpane, .ciq-pv-score, .ciq-pv-status, .ciq-pv-topbar span { display: none; }
    .ciq-pv-body { padding: 0.6rem; }
    .ciq-pv-field { padding: 0.3rem 0.5rem; }

    .ciq-signin, .ciq-float-link { top: calc(0.6rem + env(safe-area-inset-top, 0px)) !important; }
    .ciq-signin { right: 0.75rem; }
    .ciq-signin summary, .stApp a.ciq-float-link { min-height: 44px; box-sizing: border-box; display: flex; align-items: center; }
    .stApp a.ciq-float-link { left: auto; right: 6.5rem; max-width: none; transform: translateY(-0.8rem); }
    .stApp a.ciq-float-link.is-visible { transform: none; }
    .ciq-float-tagline {
        top: calc(3.7rem + env(safe-area-inset-top, 0px));
        left: 50%;
        max-width: none;
        white-space: nowrap;
        padding: 0;
        font-size: 1rem;
    }
    .ciq-long { display: none; }
    .ciq-short { display: inline; }
}
/* Very short screens (phone held sideways): normal scrolling */
@media (max-width: 900px) and (max-height: 599px) {
    .ciq-feature-panel { position: static; height: auto; margin-bottom: 0; }
    .ciq-feature-preview { flex: none; }
    .ciq-feature-stack::after { display: none; }
}

/* Shorter laptop screens: keep the stack, fit the card under the top items */
@media (min-width: 901px) and (max-height: 700px) {
    .ciq-feature-panel { height: calc(100vh - 8.5rem); min-height: 470px; padding-block: 1.25rem; gap: 1rem; }
}
@media (prefers-reduced-motion: reduce) {
    .ciq-float { transition: none !important; }
    .ciq-title, .ciq-hero-img img, .ciq-chat-open-body { animation: none !important; transition: none !important; }
}
</style>
"""


def inject_theme(workspace: bool = False) -> None:
    st.markdown(_CSS, unsafe_allow_html=True)


def _bind_landing_interactions() -> None:
    """Title spotlight and scroll-revealed top items (the title itself never moves)."""
    script = """
<script>
(function () {
  var win = window.parent, doc = win.document;
  if (win.__ciqCleanup) { try { win.__ciqCleanup(); } catch (e) {} }

  function spotlight(e) {
    var title = doc.querySelector('.ciq-title');
    if (!title || e.pointerType === 'touch') return;
    var inHero = e.target.closest && e.target.closest('.ciq-hero');
    if (inHero) {
      title.style.setProperty('--ciq-mx', (e.clientX - title.getBoundingClientRect().left) + 'px');
    }
    title.style.setProperty('--ciq-glow', inHero ? '0.9' : '0');
  }
  function reveal() {
    var hero = doc.querySelector('.ciq-hero');
    if (!hero) return;
    var show = hero.getBoundingClientRect().bottom < hero.offsetHeight * 0.7;
    doc.querySelectorAll('.ciq-float').forEach(function (el) {
      el.classList.toggle('is-visible', show);
    });
  }
  doc.addEventListener('pointermove', spotlight, { passive: true });
  doc.addEventListener('scroll', reveal, { capture: true, passive: true });
  win.__ciqCleanup = function () {
    doc.removeEventListener('pointermove', spotlight);
    doc.removeEventListener('scroll', reveal, { capture: true });
  };
  setTimeout(reveal, 300);
})();
</script>
"""
    st.iframe(script, height=1, width=1)


def render_hero() -> None:
    img_html = ""
    if HERO_IMAGE.exists():
        b64 = base64.b64encode(HERO_IMAGE.read_bytes()).decode()
        img_html = f'<div class="ciq-hero-img"><img src="data:image/png;base64,{b64}" alt="Contract iQ preview"/></div>'

    # No indentation / blank lines: markdown would treat them as a code block.
    html = (
        '<details class="ciq-signin"><summary>Sign in</summary><span>Sign-in is coming soon</span></details>'
        '<span class="ciq-float ciq-float-tagline">Built for confident decisions</span>'
        '<a class="ciq-float ciq-float-link" href="#ciq-upload" target="_self"><span class="ciq-long">Try on your contracts ↓</span><span class="ciq-short">Try it ↓</span></a>'
        '<section class="ciq-hero">'
        '<div class="ciq-hero-text">'
        '<h1 class="ciq-title">ContractIQ</h1>'
        '<p class="ciq-sub">contract intelligence and review</p>'
        '<p class="ciq-tagline"><strong>Every clause has a story.</strong> '
        'Make sure you understand the risks.</p>'
        '</div>'
        f'{img_html}'
        '</section>'
    )
    st.markdown(html, unsafe_allow_html=True)
    _bind_landing_interactions()


def _preview_understand() -> str:
    return (
        '<div class="ciq-feature-preview"><div class="ciq-pv-shell">'
        '<div class="ciq-pv-topbar"><strong>Contract overview</strong><span>Extraction complete</span></div>'
        '<div class="ciq-pv-body">'
        '<div class="ciq-pv-docpane">'
        '<div class="ciq-pv-doc-title">Mutual NDA · Page 1</div>'
        '<span></span><span></span><span></span><span></span><span></span>'
        '<span></span><span></span><span></span>'
        '</div>'
        '<div class="ciq-pv-fields">'
        '<div class="ciq-pv-field"><div><small>Agreement</small>Non-Disclosure Agreement</div><span class="ciq-pv-tag">Identified</span></div>'
        '<div class="ciq-pv-field"><div><small>Parties</small>Disclosing &amp; Receiving Party</div><span class="ciq-pv-tag">2 found</span></div>'
        '<div class="ciq-pv-field"><div><small>Key provisions</small>Confidentiality, term, liability</div><span class="ciq-pv-tag">Organised</span></div>'
        '<div class="ciq-pv-field"><div><small>Structure</small>14 clauses mapped across pages</div><span class="ciq-pv-tag">Indexed</span></div>'
        '</div></div></div></div>'
    )


def _preview_assess() -> str:
    return (
        '<div class="ciq-feature-preview"><div class="ciq-pv-shell">'
        '<div class="ciq-pv-topbar"><strong>Specialist review</strong><span>4 perspectives</span></div>'
        '<div class="ciq-pv-body"><div class="ciq-pv-list">'
        '<div class="ciq-pv-row"><div>Liability<small>Scope, caps, indemnities</small></div>'
        '<span class="ciq-pv-pill pv-med">Medium</span><span class="ciq-pv-status">Validated</span></div>'
        '<div class="ciq-pv-row"><div>Financial terms<small>Fees, payment, renewal</small></div>'
        '<span class="ciq-pv-pill pv-low">Low</span><span class="ciq-pv-status">Validated</span></div>'
        '<div class="ciq-pv-row"><div>Termination &amp; IP<small>Exit rights, ownership</small></div>'
        '<span class="ciq-pv-pill pv-high">High</span><span class="ciq-pv-status">Validated</span></div>'
        '<div class="ciq-pv-row"><div>Compliance<small>Obligations, restrictions</small></div>'
        '<span class="ciq-pv-pill pv-ok">Complete</span><span class="ciq-pv-status">Validated</span></div>'
        '</div></div></div></div>'
    )


def _preview_decide() -> str:
    return (
        '<div class="ciq-feature-preview"><div class="ciq-pv-shell">'
        '<div class="ciq-pv-topbar"><strong>Risk summary</strong><span>Cited findings</span></div>'
        '<div class="ciq-pv-body"><div class="ciq-pv-decision">'
        '<div class="ciq-pv-score"><small>Overall risk</small><strong>Medium</strong>'
        '<small>Score 9 · 3 findings</small><span class="ciq-pv-pill pv-med">Review priorities</span></div>'
        '<div class="ciq-pv-findings">'
        '<div class="ciq-pv-finding"><strong>Limitation of liability</strong>'
        '<p>Liability cap applies to direct losses only.</p><span class="ciq-pv-cite">Page 4 · View source</span></div>'
        '<div class="ciq-pv-finding"><strong>Confidentiality term</strong>'
        '<p>Obligations continue beyond termination.</p><span class="ciq-pv-cite">Page 6 · View source</span></div>'
        '</div></div></div></div></div>'
    )


_FEATURE_PANELS = (
    (
        "ciq-panel-understand",
        "01 — UNDERSTAND",
        "The whole agreement, clearly in view.",
        "Upload a contract and ContractIQ extracts essential details, organises its provisions, "
        "and highlights the terms that shape obligations, rights, and commercial exposure.",
        _preview_understand,
    ),
    (
        "ciq-panel-assess",
        "02 — ASSESS",
        "Look past the summary. Examine what carries risk.",
        "Specialist reviewers examine liability, financial terms, termination, intellectual property, "
        "and compliance from separate perspectives, then bring validated findings together with evidence you can check.",
        _preview_assess,
    ),
    (
        "ciq-panel-decide",
        "03 — DECIDE",
        "Turn complex findings into clearer decisions.",
        "See consolidated risk scores, prioritised findings, and the exact page behind each result, "
        "so you can decide which provisions deserve closer attention before you act.",
        _preview_decide,
    ),
)


def render_landing_features() -> None:
    panels = []
    for index, (panel_cls, kicker, title, desc, preview_fn) in enumerate(_FEATURE_PANELS):
        panels.append(
            f'<section class="ciq-feature-panel {panel_cls}" style="--stack-index: {index};">'
            '<div class="ciq-feature-head">'
            f'<div><p class="ciq-feature-kicker">{kicker}</p>'
            f'<h2 class="ciq-feature-title">{title}</h2></div>'
            f'<p class="ciq-feature-desc">{desc}</p>'
            '</div>'
            f'{preview_fn()}'
            '</section>'
        )
    st.markdown(f'<div class="ciq-feature-stack">{"".join(panels)}</div>', unsafe_allow_html=True)


def _document_stack_uri() -> str:
    """Three fanned document sheets, drawn as an inline SVG."""
    def bars(rows):
        return "".join(
            f"<rect x='{x}' y='{y}' width='{w}' height='5' rx='2.5' fill='#DCD8D0'/>" for x, y, w in rows
        )

    def sheet(x, y, w, h, angle, rows):
        cx, cy = x + w / 2, y + h / 2
        return (
            f"<g transform='rotate({angle} {cx} {cy})' filter='url(#s)'>"
            f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='6' fill='#FDFCFA' stroke='#E7E3DB'/></g>"
            f"<g transform='rotate({angle} {cx} {cy})'>{bars(rows)}</g>"
        )

    def side(x, angle):
        rows = [(x + 10, 50, 26), (x + 10, 59, 16)]
        rows += [(x + 12, 83 + 12 * n, 96) for n in range(5)]
        rows.append((x + 12, 170, 48))
        return sheet(x, 36, 130, 164, angle, rows)

    front = [(137, 38, 32), (137, 48, 19)]
    front += [(137, 78 + 14 * n, 126) for n in range(4)]
    front += [(137, 134, 92), (137, 190, 58)]
    svg = (
        "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 400 240'>"
        "<filter id='s' x='-30%' y='-30%' width='160%' height='160%'>"
        "<feDropShadow dx='0' dy='6' stdDeviation='10' flood-color='#1C1B18' flood-opacity='0.08'/></filter>"
        f"{side(64, -6)}{side(206, 6)}{sheet(123, 16, 154, 202, 0, front)}</svg>"
    )
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


_UPLOAD_CSS = """
<style>
[data-testid="stToolbar"] { display: none; }
#ciq-upload { scroll-margin-top: 4.5rem; height: 1px; border-top: 1px dashed var(--line); margin-top: 1.5rem; }
.stApp [data-testid="stFileUploader"] {
    max-width: 640px;
    margin: 0 auto max(2rem, calc((100vh - 500px) / 2));
}
.stApp [data-testid="stFileUploader"] [data-testid="stWidgetLabel"] { display: none; }
.stApp [data-testid="stFileUploaderDropzone"] {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 0.75rem;
    padding: 1.5rem 1rem;
    background: transparent;
    border: 1px dashed transparent;
    border-radius: 14px;
    cursor: pointer;
}
.stApp [data-testid="stFileUploaderDropzone"]:hover { border-color: rgba(28, 27, 24, 0.28); }
.stApp [data-testid="stFileUploaderDropzone"]::before {
    content: "";
    width: min(100%, 420px);
    aspect-ratio: 5 / 3;
    background: url("__STACK__") center / contain no-repeat;
}
.stApp [data-testid="stFileUploaderDropzoneInstructions"] {
    order: 1;
    display: block;
    margin: 0;
    text-align: center;
}
.stApp [data-testid="stFileUploaderDropzoneInstructions"] > * { display: none; }
.stApp [data-testid="stFileUploaderDropzoneInstructions"]::after {
    content: "Drag and drop your contract";
    font-size: 1.15rem;
    font-weight: 700;
    color: var(--ink);
}
.stApp [data-testid="stFileUploaderDropzone"] > span { order: 2; margin: 0; }
.stApp [data-testid="stFileUploaderDropzone"] button span:has(> [data-testid="stIconMaterial"]) { display: none; }
.stApp [data-testid="stFileUploaderDropzone"] button p { font-size: 0; }
.stApp [data-testid="stFileUploaderDropzone"] button p::after { content: "or browse files"; font-size: 0.9rem; }
@media (max-width: 640px) {
    .stApp [data-testid="stFileUploaderDropzone"]::before { width: min(100%, 320px); }
    .stApp [data-testid="stFileUploaderDropzoneInstructions"]::after { content: "Tap to upload your contract"; font-size: 1.05rem; }
    .stApp [data-testid="stFileUploaderDropzone"] button { min-height: 48px; padding: 0 1.75rem; }
    .stApp [data-testid="stFileUploaderDropzone"] button p::after { content: "Choose file"; }
}
</style>
"""


def render_upload_section_intro() -> None:
    st.markdown(_UPLOAD_CSS.replace("__STACK__", _document_stack_uri()), unsafe_allow_html=True)
    st.markdown('<div id="ciq-upload"></div>', unsafe_allow_html=True)


def render_workspace_header() -> None:
    st.markdown(
        '<span class="ciq-workspace-marker"></span>'
        '<div class="ciq-workspace-head">'
        '<div><span class="ciq-workspace-title">ContractIQ</span>'
        '<span class="ciq-workspace-sub">contract intelligence and review</span></div>'
        '<span class="ciq-workspace-badge">Document workspace</span>'
        '</div>',
        unsafe_allow_html=True,
    )