import base64
from pathlib import Path

import streamlit as st

HERO_IMAGE = Path(__file__).resolve().parent.parent / "assets" / "hero.png"

_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@500;700;800&display=swap');

:root {
    --paper: #FAF9F6;
    --paper-deep: #F1EEE7;
    --ink: #2B2722;
    --muted: #6B645A;
    --accent: #B4532A;
}

html, [data-testid="stMain"] { scroll-behavior: smooth; }

.stApp {
    background:
        radial-gradient(1100px 520px at 8% 4%, rgba(235, 223, 208, 0.55), transparent 62%),
        radial-gradient(900px 480px at 94% 10%, rgba(214, 226, 232, 0.48), transparent 60%),
        radial-gradient(850px 520px at 52% 96%, rgba(220, 232, 224, 0.45), transparent 64%),
        var(--paper);
    color: var(--ink);
}

[data-testid="stHeader"],
[data-testid="stAppViewContainer"],
[data-testid="stMain"] { background: transparent !important; }

[data-testid="stMain"] { overflow-x: hidden; }
.block-container { padding-top: 0 !important; }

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

/* ---------- Hero ---------- */
.ciq-hero {
    position: relative;
    width: 100vw;
    left: 50%;
    transform: translateX(-50%);
    min-height: 88vh;
    display: grid;
    grid-template-columns: minmax(0, 0.8fr) minmax(0, 1.2fr);
    align-items: center;
}
.ciq-hero-text { padding: 0 1rem 0 max(5vw, 2rem); }

.ciq-title {
    font-family: 'JetBrains Mono', monospace;
    font-weight: 800;
    font-size: clamp(2.4rem, 5.2vw, 4.6rem);
    letter-spacing: -0.04em;
    line-height: 1.05;
    margin: 0;
    color: var(--ink);
}
.ciq-sub {
    font-family: 'JetBrains Mono', monospace;
    font-weight: 500;
    font-size: clamp(0.8rem, 1.15vw, 1.05rem);
    white-space: nowrap;
    color: var(--muted);
    margin: 1.1rem 0 2.2rem;
}
a.ciq-cta {
    display: inline-block;
    font-family: 'JetBrains Mono', monospace;
    font-weight: 700;
    font-size: 1rem;
    padding: 0.85rem 1.8rem;
    border-radius: 8px;
    background: var(--ink);
    color: var(--paper) !important;
    text-decoration: none !important;
    transition: background 0.2s ease, transform 0.2s ease;
}
a.ciq-cta:hover { background: var(--accent); transform: translateY(-2px); }

.ciq-hero-img { height: 100%; display: flex; align-items: center; justify-content: flex-end; overflow: visible; }
.ciq-hero-img img {
    width: 100%;
    height: auto;
    display: block;
    filter: contrast(1.03) saturate(1.04);
    /* warm paper background dissolves cleanly into the app canvas */
    mix-blend-mode: multiply;
    /* soft feather on every border plus an airy bottom-left fade */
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

@media (max-width: 900px) {
    .ciq-hero { grid-template-columns: 1fr; min-height: auto; padding: 3rem 0; }
    .ciq-hero-text { padding: 0 1.5rem; }
    .ciq-sub { white-space: normal; }
    .ciq-hero-img { margin-top: 2rem; }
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
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: linear-gradient(160deg, rgba(255, 254, 251, 0.86), rgba(244, 239, 232, 0.72));
    border: 1px solid rgba(43, 39, 34, 0.10) !important;
    border-radius: 13px !important;
    padding: 0.65rem 0.95rem !important;
    box-shadow: 0 5px 16px rgba(43, 39, 34, 0.04), inset 0 1px 0 rgba(255, 255, 255, 0.85);
    transition: transform 0.2s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.2s ease, border-color 0.2s ease;
}
div[data-testid="stVerticalBlockBorderWrapper"]:hover {
    transform: translateY(-2px);
    box-shadow: 0 10px 24px rgba(43, 39, 34, 0.08), inset 0 1px 0 rgba(255, 255, 255, 0.9);
    border-color: rgba(180, 83, 42, 0.34) !important;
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
</style>
"""


def inject_theme() -> None:
    st.markdown(_CSS, unsafe_allow_html=True)


def render_hero() -> None:
    img_html = ""
    if HERO_IMAGE.exists():
        b64 = base64.b64encode(HERO_IMAGE.read_bytes()).decode()
        img_html = f'<div class="ciq-hero-img"><img src="data:image/png;base64,{b64}" alt="Contract iQ preview"/></div>'

    # No indentation / blank lines: markdown would treat them as a code block.
    html = (
        '<section class="ciq-hero">'
        '<div class="ciq-hero-text">'
        '<h1 class="ciq-title">ContractIQ</h1>'
        '<p class="ciq-sub">AI-contract intelligence and review system</p>'
        '<a class="ciq-cta" href="#main-content" target="_self">Try now !</a>'
        '</div>'
        f'{img_html}'
        '</section>'
    )
    st.markdown(html, unsafe_allow_html=True)
    st.markdown('<div id="main-content"></div>', unsafe_allow_html=True)