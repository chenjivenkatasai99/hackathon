import html
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

from charts3d import build_3d_pillars_html
from core import (
    additional_needed,
    coverage_summary,
    find_gaps,
    highlight_keywords_regex,
    markdown_report,
    report,
    scan_notes,
    scan_notes_grouped,
)
from i18n import LANGUAGES, tr, tr_outreach, tr_rule, tr_status

BASE_DIR = Path(__file__).parent

SCENARIOS = {
    "original": {
        "label": "📱 App Service Survey (Original Demo)",
        "responses": BASE_DIR / "sample_responses.csv",
        "population": BASE_DIR / "sample_population.csv",
        "notes": BASE_DIR / "sample_notes.txt",
        "finding": None,  # uses localized demo_finding
    },
    "digital_health": {
        "label": "🏥 Digital Health Survey (Telemedicine)",
        "responses": BASE_DIR / "datasets" / "digital_health" / "responses.csv",
        "population": BASE_DIR / "datasets" / "digital_health" / "population.csv",
        "notes": BASE_DIR / "datasets" / "digital_health" / "notes.txt",
        "finding": "75% of patients prefer app-based doctor consultations over clinic visits",
    },
    "scholarship_portal": {
        "label": "🎓 Scholarship Portal (Survivorship Bias)",
        "responses": BASE_DIR / "datasets" / "scholarship_portal" / "responses.csv",
        "population": BASE_DIR / "datasets" / "scholarship_portal" / "population.csv",
        "notes": BASE_DIR / "datasets" / "scholarship_portal" / "notes.txt",
        "finding": "77% of students find the online scholarship portal easy to use",
    },
    "municipal_water": {
        "label": "💧 Municipal Water Survey (Balanced · 0 Gaps)",
        "responses": BASE_DIR / "datasets" / "municipal_water" / "responses.csv",
        "population": BASE_DIR / "datasets" / "municipal_water" / "population.csv",
        "notes": BASE_DIR / "datasets" / "municipal_water" / "notes.txt",
        "finding": "60% of households report satisfactory morning water pressure",
    },
}

# ---------------------------------------------------------------------------
# Page configuration
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Hackathon — Representation Audit",
    page_icon="◎",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Design system (editorial research studio + 3D tactile depth + Indic fonts)
# ---------------------------------------------------------------------------
CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Noto+Sans+Devanagari:wght@400;600;700&family=Noto+Sans+Kannada:wght@400;600;700&family=Noto+Sans+Tamil:wght@400;600;700&family=Noto+Sans+Telugu:wght@400;600;700&family=Outfit:wght@500;600;700;800&display=swap');

:root {
    --bs-bg: #06050D;
    --bs-surface: rgba(18, 14, 28, 0.78);
    --bs-border: rgba(251, 191, 36, 0.26);
    --bs-border-strong: rgba(251, 191, 36, 0.48);
    --bs-ink: #F8FAFC;
    --bs-ink-2: #E2E8F0;
    --bs-muted: #CBD5E1;
    --bs-gold: #FBBF24;
    --bs-gold-light: #FEF08A;
    --bs-gold-deep: #D97706;
    --bs-accent: #FBBF24;
    --bs-critical: #FB7185;
    --bs-critical-ink: #FFE4E6;
    --bs-critical-bg: rgba(244, 63, 94, 0.24);
    --bs-critical-border: rgba(251, 113, 133, 0.55);
    --bs-warn: #FBBF24;
    --bs-warn-ink: #FEF3C7;
    --bs-warn-bg: rgba(245, 158, 11, 0.22);
    --bs-warn-border: rgba(251, 191, 36, 0.50);
    --bs-ok: #2DD4BF;
    --bs-ok-ink: #CCFBF1;
    --bs-ok-bg: rgba(20, 184, 166, 0.20);
    --bs-ok-border: rgba(45, 212, 191, 0.48);
    --bs-neutral-bg: rgba(139, 92, 246, 0.20);
    --bs-neutral-ink: #DDD6FE;
    --bs-radius: 16px;
    --bs-shadow: 0 10px 30px rgba(0, 0, 0, 0.48), 0 0 28px -12px rgba(139, 92, 246, 0.28);
}

html, body, [class*="css"] {
    font-family: 'DM Sans', 'Noto Sans Telugu', 'Noto Sans Devanagari', 'Noto Sans Tamil', 'Noto Sans Kannada', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    color: var(--bs-ink);
}

.stApp {
    background: linear-gradient(145deg, #06050D 0%, #100B1C 45%, #08090E 100%);
    color: var(--bs-ink);
    overflow-x: hidden;
}

/* Continuously animated shimmer rainbow-gold top ribbon */
.stApp::before {
    content: "";
    position: fixed;
    top: 0; left: 0; right: 0;
    height: 4px;
    background: linear-gradient(90deg, #FBBF24, #F43F5E, #A855F7, #2DD4BF, #FBBF24, #F43F5E);
    background-size: 300% 100%;
    animation: bs-shimmer-bar 7s linear infinite;
    box-shadow: 0 0 18px rgba(251, 191, 36, 0.6);
    z-index: 99999;
}
@keyframes bs-shimmer-bar {
    0%   { background-position: 0% 50%; }
    100% { background-position: 300% 50%; }
}

/* Living aurora mesh glow orbs + iridescent bubbles + twinkle stars */
.bs-bubbles {
    position: fixed;
    inset: 0;
    overflow: hidden;
    pointer-events: none;
    z-index: 0;
}
.bs-aurora {
    position: absolute;
    border-radius: 50%;
    filter: blur(78px);
    opacity: 0.40;
    will-change: transform;
    animation: bs-aurora-drift 18s ease-in-out infinite alternate;
}
.bs-aurora-gold   { width: 46vw; height: 46vw; top: -12%; left: -8%;  background: radial-gradient(circle, #F59E0B 0%, transparent 70%); animation-duration: 16s; }
.bs-aurora-violet { width: 48vw; height: 48vw; top: -6%;  right: -12%; background: radial-gradient(circle, #7C3AED 0%, transparent 70%); animation-duration: 21s; animation-delay: -5s; }
.bs-aurora-teal   { width: 44vw; height: 44vw; bottom: -14%; left: 10%; background: radial-gradient(circle, #0D9488 0%, transparent 70%); animation-duration: 19s; animation-delay: -9s; }
.bs-aurora-rose   { width: 40vw; height: 40vw; bottom: -10%; right: 4%; background: radial-gradient(circle, #E11D48 0%, transparent 70%); animation-duration: 23s; animation-delay: -3s; }

@keyframes bs-aurora-drift {
    0%   { transform: translate3d(0, 0, 0) scale(1); }
    50%  { transform: translate3d(4vw, 3vh, 0) scale(1.12); }
    100% { transform: translate3d(-3vw, -2vh, 0) scale(0.96); }
}

.bs-bubble {
    position: absolute;
    bottom: -140px;
    border-radius: 50%;
    border: 1px solid rgba(255, 245, 200, 0.34);
    animation: bs-sway-rise ease-in-out infinite;
    will-change: transform, opacity;
}
.bs-b-gold {
    background: radial-gradient(circle at 30% 26%, rgba(255,250,210,0.72), rgba(251,191,36,0.34) 38%, rgba(217,119,6,0.12) 72%, transparent 100%);
    box-shadow: 0 0 24px rgba(251, 191, 36, 0.34), inset 0 0 12px rgba(255, 245, 200, 0.36);
}
.bs-b-rose {
    background: radial-gradient(circle at 30% 26%, rgba(255,228,230,0.68), rgba(244,63,94,0.30) 40%, rgba(168,85,247,0.12) 72%, transparent 100%);
    box-shadow: 0 0 24px rgba(244, 63, 94, 0.30), inset 0 0 12px rgba(255, 228, 230, 0.32);
}
.bs-b-cyan {
    background: radial-gradient(circle at 30% 26%, rgba(204,251,241,0.70), rgba(45,212,191,0.28) 40%, rgba(56,189,248,0.12) 72%, transparent 100%);
    box-shadow: 0 0 24px rgba(45, 212, 191, 0.30), inset 0 0 12px rgba(204, 251, 241, 0.32);
}
.bs-b-violet {
    background: radial-gradient(circle at 30% 26%, rgba(237,233,254,0.68), rgba(139,92,246,0.30) 40%, rgba(251,191,36,0.10) 74%, transparent 100%);
    box-shadow: 0 0 24px rgba(139, 92, 246, 0.32), inset 0 0 12px rgba(237, 233, 254, 0.32);
}
@keyframes bs-sway-rise {
    0%   { transform: translate3d(0, 0, 0) scale(0.75); opacity: 0; }
    12%  { opacity: 0.78; }
    35%  { transform: translate3d(38px, -36vh, 0) scale(1.06); }
    68%  { transform: translate3d(-34px, -78vh, 0) scale(0.95); opacity: 0.62; }
    100% { transform: translate3d(22px, -118vh, 0) scale(1.18); opacity: 0; }
}

.bs-spark {
    position: absolute;
    border-radius: 50%;
    background: #FEF08A;
    box-shadow: 0 0 10px #FBBF24, 0 0 20px rgba(251, 191, 36, 0.65);
    animation: bs-twinkle ease-in-out infinite;
}
@keyframes bs-twinkle {
    0%, 100% { opacity: 0.15; transform: scale(0.6); }
    50%      { opacity: 1;    transform: scale(1.35); }
}

@keyframes bs-card-in {
    0%   { opacity: 0; transform: perspective(1000px) translateY(18px) rotateX(6deg); }
    100% { opacity: 1; transform: perspective(1000px) translateY(0) rotateX(0deg); }
}
@keyframes bs-pulse-risk {
    0%, 100% { box-shadow: 0 0 0 0 rgba(244, 63, 94, 0.55); }
    50%      { box-shadow: 0 0 0 8px rgba(244, 63, 94, 0); }
}
@keyframes bs-title-flow {
    0%   { background-position: 0% 50%; }
    50%  { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}

@media (prefers-reduced-motion: reduce) {
    .bs-bubble, .bs-aurora, .bs-spark, .stApp::before, .bs-title, .bs-pill-critical, .bs-hero, .bs-kpi {
        animation: none !important;
    }
}

.block-container {
    position: relative;
    z-index: 2;
    padding-top: 1.5rem !important;
    padding-bottom: 3rem !important;
    max-width: 1240px;
}

#MainMenu { visibility: hidden; }
footer { visibility: hidden; }
header[data-testid="stHeader"] {
    background: rgba(6, 5, 13, 0.68);
    backdrop-filter: blur(12px);
    border-bottom: 1px solid rgba(251, 191, 36, 0.16);
}

section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, rgba(19, 14, 30, 0.94) 0%, rgba(10, 8, 18, 0.97) 100%);
    border-right: 1px solid rgba(251, 191, 36, 0.24);
    z-index: 3;
}
section[data-testid="stSidebar"] > div:first-child {
    padding-top: 1.25rem;
}
.bs-sidebar-brand {
    display: flex;
    align-items: center;
    gap: 10px;
    padding-bottom: 14px;
    margin-bottom: 14px;
    border-bottom: 1px solid var(--bs-border);
}
.bs-sidebar-brand-title {
    font-family: 'Outfit', 'DM Sans', sans-serif;
    font-size: 18px;
    font-weight: 700;
    color: var(--bs-gold-light);
    letter-spacing: -0.01em;
    line-height: 1.1;
}
.bs-sidebar-brand-sub {
    font-family: 'DM Sans', 'Noto Sans Telugu', sans-serif;
    font-size: 11px;
    color: var(--bs-muted);
    font-weight: 500;
    letter-spacing: 0.01em;
}
.bs-sidebar-section {
    font-family: 'DM Sans', 'Noto Sans Telugu', 'Noto Sans Devanagari', 'Noto Sans Tamil', 'Noto Sans Kannada', sans-serif;
    font-size: 11px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: #FDE68A;
    margin: 15px 0 6px 0;
}
.bs-sidebar-note {
    font-size: 12px;
    color: var(--bs-muted);
    background: rgba(245, 197, 66, 0.07);
    border: 1px solid rgba(245, 197, 66, 0.24);
    border-radius: 10px;
    padding: 10px 12px;
    line-height: 1.5;
    margin-top: 12px;
}

/* 3D depth system & header bar */
.bs-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
    margin-bottom: 16px;
    flex-wrap: wrap;
}
.bs-header-left {
    display: flex;
    align-items: center;
    gap: 14px;
}
.bs-logo-box {
    width: 46px;
    height: 46px;
    border-radius: 13px;
    background: linear-gradient(135deg, #FBBF24 0%, #F43F5E 52%, #8B5CF6 100%);
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow:
        0 1px 0 rgba(255, 255, 255, 0.55) inset,
        0 -2px 0 rgba(30, 10, 40, 0.45) inset,
        0 10px 26px -4px rgba(244, 63, 94, 0.48);
    transform: perspective(400px) rotateX(6deg) rotateY(-6deg);
    transition: transform 0.3s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.3s ease;
    flex-shrink: 0;
}
.bs-logo-box:hover {
    transform: perspective(400px) rotateX(-5deg) rotateY(10deg) translateY(-3px) scale(1.07);
    box-shadow:
        0 1px 0 rgba(255, 255, 255, 0.7) inset,
        0 16px 34px -4px rgba(251, 191, 36, 0.62);
}
.bs-title {
    font-family: 'Outfit', 'DM Sans', sans-serif;
    font-size: 30px;
    font-weight: 800;
    letter-spacing: -0.02em;
    background: linear-gradient(90deg, #FEF08A 0%, #F59E0B 28%, #FDA4AF 56%, #5EEAD4 82%, #FEF08A 100%);
    background-size: 260% 100%;
    animation: bs-title-flow 6s ease infinite;
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    line-height: 1.1;
    margin: 0;
    filter: drop-shadow(0 3px 14px rgba(251, 191, 36, 0.22));
}
.bs-subtitle {
    font-family: 'DM Sans', 'Noto Sans Telugu', 'Noto Sans Devanagari', 'Noto Sans Tamil', 'Noto Sans Kannada', sans-serif;
    font-size: 13.5px;
    color: #CBD5E1;
    font-weight: 400;
    margin: 2px 0 0 0;
}

/* Badges / pills */
.bs-pill {
    font-family: 'DM Sans', 'Noto Sans Telugu', 'Noto Sans Devanagari', 'Noto Sans Tamil', 'Noto Sans Kannada', sans-serif;
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 4px 11px;
    border-radius: 999px;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.03em;
    text-transform: uppercase;
    white-space: nowrap;
}
.bs-pill-critical { background: var(--bs-critical-bg); color: var(--bs-critical-ink); border: 1px solid var(--bs-critical-border); animation: bs-pulse-risk 2.4s ease-in-out infinite; }
.bs-pill-warning  { background: var(--bs-warn-bg);     color: var(--bs-warn-ink);     border: 1px solid var(--bs-warn-border); }
.bs-pill-ok       { background: var(--bs-ok-bg);       color: var(--bs-ok-ink);       border: 1px solid var(--bs-ok-border); }
.bs-pill-neutral  { background: var(--bs-neutral-bg);  color: var(--bs-neutral-ink);  border: 1px solid var(--bs-border); }
.bs-dot { width: 7px; height: 7px; border-radius: 50%; display: inline-block; }

/* Hero verdict banner (3D animated entrance + jewel-gold glass) */
.bs-hero {
    border-radius: 18px;
    padding: 20px 24px;
    margin-bottom: 18px;
    border: 1px solid rgba(251, 191, 36, 0.32);
    backdrop-filter: blur(16px);
    background: var(--bs-surface);
    box-shadow:
        0 1px 0 rgba(255, 238, 173, 0.26) inset,
        0 12px 32px rgba(0, 0, 0, 0.50),
        0 0 42px -16px rgba(139, 92, 246, 0.38);
    border-left-width: 5px;
    animation: bs-card-in 0.55s cubic-bezier(0.22, 1, 0.36, 1) both;
    transition: transform 0.32s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.32s ease;
}
.bs-hero:hover {
    transform: perspective(1200px) translateY(-4px) rotateX(1.2deg);
    box-shadow:
        0 1px 0 rgba(255, 238, 173, 0.38) inset,
        0 18px 40px rgba(0, 0, 0, 0.62),
        0 0 48px -10px rgba(251, 191, 36, 0.38);
}
.bs-hero-critical { border-left-color: #FB7185; background: linear-gradient(110deg, rgba(190, 18, 60, 0.42) 0%, rgba(46, 16, 101, 0.38) 54%, rgba(16, 13, 24, 0.88) 100%); }
.bs-hero-warning  { border-left-color: #FBBF24; background: linear-gradient(110deg, rgba(180, 83, 9, 0.42) 0%, rgba(46, 16, 101, 0.34) 54%, rgba(16, 13, 24, 0.88) 100%); }
.bs-hero-ok       { border-left-color: #2DD4BF; background: linear-gradient(110deg, rgba(13, 148, 136, 0.40) 0%, rgba(46, 16, 101, 0.34) 54%, rgba(16, 13, 24, 0.88) 100%); }
.bs-hero-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 8px;
    margin-bottom: 10px;
}
.bs-hero-kicker {
    font-family: 'DM Sans', 'Noto Sans Telugu', 'Noto Sans Devanagari', 'Noto Sans Tamil', 'Noto Sans Kannada', sans-serif;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: #FDE68A;
}
.bs-hero-quote {
    font-family: 'Outfit', 'Noto Sans Telugu', 'Noto Sans Devanagari', 'Noto Sans Tamil', 'Noto Sans Kannada', sans-serif;
    font-style: normal;
    font-size: 23px;
    font-weight: 600;
    color: #FFFBEB;
    letter-spacing: -0.01em;
    line-height: 1.35;
    margin: 2px 0 9px 0;
}
.bs-hero-verdict {
    font-size: 14px;
    color: var(--bs-ink-2);
    line-height: 1.55;
    margin: 0;
}

/* KPI grid (3D tactile tilt cards) */
.bs-kpi-grid {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 14px;
    margin-bottom: 20px;
    perspective: 1100px;
}
@media (max-width: 900px) {
    .bs-kpi-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
.bs-kpi {
    position: relative;
    overflow: hidden;
    backdrop-filter: blur(14px);
    border: 1px solid rgba(255, 255, 255, 0.14);
    border-bottom: 2px solid rgba(251, 191, 36, 0.40);
    border-radius: 16px;
    padding: 18px 18px 16px 18px;
    box-shadow:
        0 1px 0 rgba(255, 255, 255, 0.18) inset,
        0 10px 26px rgba(0, 0, 0, 0.46);
    transform-style: preserve-3d;
    animation: bs-card-in 0.6s cubic-bezier(0.22, 1, 0.36, 1) both;
    transition: transform 0.28s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.28s ease, border-color 0.28s ease;
}
.bs-kpi::before {
    content: "";
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 4px;
    background: linear-gradient(90deg, #10B981, #2DD4BF, #38BDF8);
}
.bs-kpi::after {
    content: "";
    position: absolute;
    top: -40%; left: -120%;
    width: 65%; height: 180%;
    background: linear-gradient(115deg, transparent 20%, rgba(255, 255, 255, 0.16) 50%, transparent 80%);
    transform: skewX(-18deg);
    transition: left 0.65s ease;
    pointer-events: none;
}
.bs-kpi:hover::after { left: 140%; }
.bs-kpi:nth-child(1) { background: linear-gradient(150deg, rgba(13, 148, 136, 0.34) 0%, rgba(15, 13, 24, 0.88) 65%); animation-delay: 0.04s; }
.bs-kpi:nth-child(2) { background: linear-gradient(150deg, rgba(109, 40, 217, 0.36) 0%, rgba(15, 13, 24, 0.88) 65%); animation-delay: 0.10s; border-bottom-color: rgba(167, 139, 250, 0.50); }
.bs-kpi:nth-child(2)::before { background: linear-gradient(90deg, #8B5CF6, #38BDF8, #818CF8); }
.bs-kpi:nth-child(3) { background: linear-gradient(150deg, rgba(225, 29, 72, 0.34) 0%, rgba(15, 13, 24, 0.88) 65%); animation-delay: 0.16s; border-bottom-color: rgba(251, 113, 133, 0.50); }
.bs-kpi:nth-child(3)::before { background: linear-gradient(90deg, #F43F5E, #FB923C, #FBBF24); }
.bs-kpi:nth-child(4) { background: linear-gradient(150deg, rgba(217, 119, 6, 0.36) 0%, rgba(15, 13, 24, 0.88) 65%); animation-delay: 0.22s; border-bottom-color: rgba(251, 191, 36, 0.54); }
.bs-kpi:nth-child(4)::before { background: linear-gradient(90deg, #F59E0B, #FEF08A, #FB923C); }
.bs-kpi:hover {
    transform: translateY(-6px) rotateX(5deg) rotateY(-2deg) scale(1.015);
    border-color: rgba(254, 240, 138, 0.62);
    box-shadow:
        0 1px 0 rgba(255, 255, 255, 0.30) inset,
        0 18px 36px rgba(0, 0, 0, 0.60),
        0 0 32px -8px rgba(251, 191, 36, 0.42);
}
.bs-kpi-label {
    font-family: 'DM Sans', 'Noto Sans Telugu', 'Noto Sans Devanagari', 'Noto Sans Tamil', 'Noto Sans Kannada', sans-serif;
    font-size: 12px;
    font-weight: 600;
    letter-spacing: 0.01em;
    color: #E2E8F0;
    margin-bottom: 8px;
}
.bs-kpi-val {
    font-family: 'Outfit', 'DM Sans', sans-serif;
    font-size: 32px;
    font-weight: 700;
    color: var(--bs-gold-light);
    letter-spacing: -0.02em;
    font-variant-numeric: tabular-nums;
    line-height: 1.08;
}
.bs-kpi-sub { font-size: 12px; color: #D7C59A; margin-top: 6px; line-height: 1.35; }
.bs-progress-track { width: 100%; height: 6px; background: rgba(245, 197, 66, 0.16); border-radius: 999px; overflow: hidden; margin-top: 10px; }
.bs-progress-fill { height: 100%; border-radius: 999px; }

.bs-card {
    background: var(--bs-surface);
    border: 1px solid var(--bs-border);
    border-radius: var(--bs-radius);
    padding: 18px 20px;
    box-shadow: var(--bs-shadow);
    margin-bottom: 14px;
}
.bs-card-title {
    font-family: 'Outfit', 'DM Sans', 'Noto Sans Telugu', 'Noto Sans Devanagari', 'Noto Sans Tamil', 'Noto Sans Kannada', sans-serif;
    font-size: 16px;
    font-weight: 600;
    color: #FEF08A;
    margin: 0 0 3px 0;
}
.bs-card-sub { font-size: 12px; color: var(--bs-muted); margin: 0 0 12px 0; }

/* Spotlight gap rows (3D dark gold lift) */
.bs-spot {
    backdrop-filter: blur(10px);
    border: 1px solid rgba(245, 197, 66, 0.22);
    border-bottom: 2px solid rgba(245, 197, 66, 0.34);
    border-radius: 12px;
    padding: 12px 14px;
    margin-bottom: 10px;
    background: linear-gradient(145deg, rgba(24, 20, 13, 0.88) 0%, rgba(12, 11, 8, 0.92) 100%);
    box-shadow: 0 1px 0 rgba(255, 232, 154, 0.14) inset, 0 8px 20px rgba(0, 0, 0, 0.44);
    transition: transform 0.24s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.24s ease;
}
.bs-spot:hover {
    transform: perspective(800px) translateY(-3px) translateX(2px) rotateY(-2deg);
    box-shadow: 0 1px 0 rgba(255, 232, 154, 0.25) inset, 0 14px 28px rgba(0, 0, 0, 0.56), 0 0 22px -8px rgba(245, 197, 66, 0.28);
}
.bs-spot-critical { border-left: 4px solid #FB7185; background: linear-gradient(135deg, rgba(136, 19, 55, 0.28) 0%, rgba(16, 13, 10, 0.92) 66%); }
.bs-spot-warning  { border-left: 4px solid #F5C542; background: linear-gradient(135deg, rgba(120, 82, 12, 0.28) 0%, rgba(16, 13, 10, 0.92) 66%); }
.bs-spot-neutral  { border-left: 4px solid #94A3B8; background: linear-gradient(135deg, rgba(51, 65, 85, 0.28) 0%, rgba(16, 13, 10, 0.92) 66%); }
.bs-spot-head { display: flex; align-items: center; justify-content: space-between; gap: 8px; margin-bottom: 8px; }
.bs-spot-name { font-size: 13px; font-weight: 700; color: var(--bs-ink); }
.bs-bar-row { display: flex; align-items: center; gap: 8px; font-size: 11px; color: var(--bs-muted); margin-top: 4px; font-variant-numeric: tabular-nums; }
.bs-bar-lbl { width: 58px; font-weight: 600; flex-shrink: 0; }
.bs-bar-track { flex: 1; height: 7px; background: rgba(245, 197, 66, 0.14); border-radius: 999px; overflow: hidden; }
.bs-bar-val { width: 38px; text-align: right; font-weight: 600; color: var(--bs-ink); flex-shrink: 0; }
.bs-spot-foot { margin-top: 7px; font-size: 11px; color: var(--bs-muted); font-variant-numeric: tabular-nums; }

/* Notes cards (3D dark gold lift) */
.bs-note-card {
    backdrop-filter: blur(12px);
    background: linear-gradient(145deg, rgba(24, 20, 13, 0.88) 0%, rgba(12, 11, 8, 0.92) 100%);
    border: 1px solid rgba(245, 197, 66, 0.22);
    border-bottom: 2px solid rgba(245, 197, 66, 0.34);
    border-radius: 14px;
    padding: 16px 18px;
    margin-bottom: 12px;
    box-shadow: 0 1px 0 rgba(255, 232, 154, 0.14) inset, 0 8px 22px rgba(0, 0, 0, 0.45);
    border-left: 4px solid #F5C542;
    transition: transform 0.24s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.24s ease;
}
.bs-note-card:hover {
    transform: perspective(900px) translateY(-3px) rotateX(1.5deg);
    box-shadow: 0 1px 0 rgba(255, 232, 154, 0.26) inset, 0 16px 30px rgba(0, 0, 0, 0.58), 0 0 22px -8px rgba(245, 197, 66, 0.24);
}
.bs-note-critical { border-left-color: #FB7185; background: linear-gradient(135deg, rgba(136, 19, 55, 0.30) 0%, rgba(14, 12, 9, 0.92) 48%); }
.bs-note-medium   { border-left-color: #38BDF8; background: linear-gradient(135deg, rgba(12, 74, 110, 0.28) 0%, rgba(14, 12, 9, 0.92) 48%); }
.bs-note-quote {
    font-family: 'DM Sans', 'Noto Sans Telugu', 'Noto Sans Devanagari', 'Noto Sans Tamil', 'Noto Sans Kannada', sans-serif;
    font-style: normal;
    font-size: 15.5px;
    font-weight: 500;
    color: #FFFBEB;
    line-height: 1.55;
    margin-bottom: 11px;
}
.bs-hl { background: linear-gradient(90deg, #F5C542, #FFE89A); color: #141006; padding: 1px 5px; border-radius: 4px; font-weight: 800; }
.bs-chip-row { display: flex; flex-wrap: wrap; gap: 8px; }
.bs-flag-chip {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 5px 10px;
    border-radius: 8px;
    font-size: 12px;
    font-weight: 600;
    background: rgba(245, 197, 66, 0.08);
    border: 1px solid rgba(245, 197, 66, 0.22);
    color: var(--bs-ink);
}

/* Action cards (3D dark gold lift) */
.bs-action-card {
    backdrop-filter: blur(12px);
    background: linear-gradient(135deg, rgba(44, 34, 14, 0.34) 0%, rgba(14, 12, 9, 0.92) 46%, rgba(28, 22, 11, 0.88) 100%);
    border: 1px solid rgba(245, 197, 66, 0.26);
    border-bottom: 2px solid rgba(245, 197, 66, 0.38);
    border-left: 4px solid #F5C542;
    border-radius: 14px;
    padding: 16px 20px;
    margin-bottom: 12px;
    box-shadow: 0 1px 0 rgba(255, 232, 154, 0.14) inset, 0 8px 22px rgba(0, 0, 0, 0.45);
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 18px;
    flex-wrap: wrap;
    transition: transform 0.24s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.24s ease;
}
.bs-action-card:hover {
    transform: perspective(900px) translateY(-3px) rotateX(1.5deg);
    box-shadow: 0 1px 0 rgba(255, 232, 154, 0.28) inset, 0 16px 32px rgba(0, 0, 0, 0.60), 0 0 26px -10px rgba(245, 197, 66, 0.30);
}
.bs-action-main { flex: 1; min-width: 260px; }
.bs-action-title {
    font-family: 'Outfit', 'DM Sans', 'Noto Sans Telugu', 'Noto Sans Devanagari', 'Noto Sans Tamil', 'Noto Sans Kannada', sans-serif;
    font-size: 16px;
    font-weight: 600;
    color: var(--bs-ink);
    margin: 7px 0 4px 0;
}
.bs-action-channel {
    font-family: 'DM Sans', 'Noto Sans Telugu', sans-serif;
    font-size: 12px;
    font-weight: 700;
    color: var(--bs-gold-light);
    margin-bottom: 5px;
}
.bs-action-desc { font-size: 13px; color: var(--bs-ink-2); line-height: 1.55; margin: 0; }
.bs-action-stat {
    min-width: 148px;
    text-align: right;
    background: rgba(245, 197, 66, 0.10);
    border: 1px solid rgba(245, 197, 66, 0.32);
    border-radius: 10px;
    padding: 10px 14px;
}
.bs-action-num {
    font-family: 'Outfit', 'DM Sans', sans-serif;
    font-size: 25px;
    font-weight: 700;
    color: var(--bs-gold-light);
    font-variant-numeric: tabular-nums;
    line-height: 1.08;
}
.bs-action-lbl { font-size: 11px; color: #D7C59A; margin-top: 3px; line-height: 1.35; }

div[data-testid="stTabs"] button[role="tab"] { font-weight: 600 !important; font-size: 13px !important; padding: 10px 16px !important; color: #BFA979 !important; }
div[data-testid="stTabs"] button[role="tab"][aria-selected="true"] { color: #FFE89A !important; }
div[data-testid="stTabs"] [data-baseweb="tab-list"] { gap: 4px; border-bottom: 1px solid rgba(245, 197, 66, 0.24); margin-bottom: 16px; }
div.stDownloadButton > button[kind="primary"] {
    background: linear-gradient(135deg, #F59E0B 0%, #EC4899 50%, #8B5CF6 100%) !important;
    background-size: 200% 100% !important;
    border: none !important;
    color: #FFFFFF !important;
    font-weight: 800 !important;
    box-shadow: 0 6px 22px -4px rgba(236, 72, 153, 0.52) !important;
    transition: transform 0.22s ease, box-shadow 0.22s ease, background-position 0.35s ease !important;
}
div.stDownloadButton > button[kind="primary"]:hover {
    background-position: 100% 50% !important;
    transform: translateY(-3px) scale(1.02) !important;
    box-shadow: 0 12px 28px -4px rgba(251, 191, 36, 0.60) !important;
}
div.stDownloadButton > button { border-radius: 10px !important; font-weight: 600 !important; font-size: 13px !important; padding: 0.45rem 0.95rem !important; }
div[data-testid="stVegaLiteChart"] {
    background: rgba(16, 14, 10, 0.90);
    border: 1px solid rgba(245, 197, 66, 0.26);
    border-radius: 14px;
    padding: 14px 16px 6px 12px;
    box-shadow: var(--bs-shadow);
}

.bs-empty {
    background: rgba(6, 78, 59, 0.28);
    border: 1px solid rgba(52, 211, 153, 0.40);
    border-radius: var(--bs-radius);
    padding: 18px 20px;
    color: #D1FAE5;
    font-size: 14px;
    line-height: 1.55;
}
.bs-legend { display: flex; flex-wrap: wrap; gap: 14px; font-size: 12px; color: var(--bs-muted); margin: 4px 0 10px 2px; }
.bs-legend-item { display: inline-flex; align-items: center; gap: 6px; }
.bs-ring { width: 10px; height: 10px; border-radius: 50%; border: 2.5px solid #F5C542; background: #14110B; display: inline-block; }
.bs-report-box {
    background: linear-gradient(145deg, #0D0B07 0%, #171209 100%);
    color: #F8F0DA;
    border-radius: 14px;
    padding: 18px 22px;
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    font-size: 12.5px;
    line-height: 1.7;
    white-space: pre-wrap;
    overflow-x: auto;
    border: 1px solid rgba(245, 197, 66, 0.34);
    border-top: 3px solid #F5C542;
    box-shadow: 0 14px 32px rgba(0, 0, 0, 0.58), 0 0 28px -12px rgba(245, 197, 66, 0.22);
}
@media (prefers-reduced-motion: reduce) {
    .bs-logo-box, .bs-hero, .bs-kpi, .bs-spot, .bs-note-card, .bs-action-card {
        transition: none !important;
        transform: none !important;
    }
}
</style>
"""

st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# Living aurora mesh + multi-color iridescent bubbles + twinkling gold stars
BUBBLES_HTML = """<div class="bs-bubbles" aria-hidden="true">
<span class="bs-aurora bs-aurora-gold"></span>
<span class="bs-aurora bs-aurora-violet"></span>
<span class="bs-aurora bs-aurora-teal"></span>
<span class="bs-aurora bs-aurora-rose"></span>
<span class="bs-bubble bs-b-gold"   style="left:4%;width:38px;height:38px;animation-duration:17s;animation-delay:0s;"></span>
<span class="bs-bubble bs-b-violet" style="left:12%;width:84px;height:84px;animation-duration:26s;animation-delay:-6s;"></span>
<span class="bs-bubble bs-b-cyan"   style="left:21%;width:28px;height:28px;animation-duration:14s;animation-delay:-3s;"></span>
<span class="bs-bubble bs-b-rose"   style="left:30%;width:62px;height:62px;animation-duration:23s;animation-delay:-11s;"></span>
<span class="bs-bubble bs-b-gold"   style="left:39%;width:108px;height:108px;animation-duration:31s;animation-delay:-15s;"></span>
<span class="bs-bubble bs-b-cyan"   style="left:48%;width:32px;height:32px;animation-duration:16s;animation-delay:-4s;"></span>
<span class="bs-bubble bs-b-rose"   style="left:56%;width:72px;height:72px;animation-duration:25s;animation-delay:-9s;"></span>
<span class="bs-bubble bs-b-gold"   style="left:65%;width:44px;height:44px;animation-duration:19s;animation-delay:-13s;"></span>
<span class="bs-bubble bs-b-violet" style="left:74%;width:92px;height:92px;animation-duration:29s;animation-delay:-2s;"></span>
<span class="bs-bubble bs-b-cyan"   style="left:82%;width:26px;height:26px;animation-duration:15s;animation-delay:-8s;"></span>
<span class="bs-bubble bs-b-gold"   style="left:89%;width:58px;height:58px;animation-duration:21s;animation-delay:-12s;"></span>
<span class="bs-bubble bs-b-rose"   style="left:94%;width:40px;height:40px;animation-duration:18s;animation-delay:-5s;"></span>
<span class="bs-spark" style="top:14%;left:18%;width:4px;height:4px;animation-duration:2.6s;animation-delay:0s;"></span>
<span class="bs-spark" style="top:22%;left:72%;width:5px;height:5px;animation-duration:3.4s;animation-delay:-1.1s;"></span>
<span class="bs-spark" style="top:41%;left:88%;width:3px;height:3px;animation-duration:2.2s;animation-delay:-0.6s;"></span>
<span class="bs-spark" style="top:64%;left:12%;width:4px;height:4px;animation-duration:3.1s;animation-delay:-2.0s;"></span>
<span class="bs-spark" style="top:78%;left:54%;width:5px;height:5px;animation-duration:2.8s;animation-delay:-0.9s;"></span>
<span class="bs-spark" style="top:32%;left:44%;width:3px;height:3px;animation-duration:3.7s;animation-delay:-1.7s;"></span>
<span class="bs-spark" style="top:86%;left:84%;width:4px;height:4px;animation-duration:2.5s;animation-delay:-0.4s;"></span>
<span class="bs-spark" style="top:10%;left:58%;width:4px;height:4px;animation-duration:3.2s;animation-delay:-1.4s;"></span>
</div>"""
st.markdown(BUBBLES_HTML, unsafe_allow_html=True)

LOGO_SVG = """<svg width="24" height="24" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
<path d="M12 3a9 9 0 1 0 9 9" stroke="#FFFFFF" stroke-width="2.5" stroke-linecap="round"/>
<path d="M14.5 3.35A9 9 0 0 1 20.65 9.5" stroke="#FEF08A" stroke-width="2.5" stroke-linecap="round" stroke-dasharray="2.5 3"/>
<circle cx="12" cy="12" r="3.4" fill="#FFFFFF"/>
</svg>"""

STATUS_COLORS = {
    "Missing": "#DC2626",
    "Underrepresented": "#D97706",
    "OK": "#059669",
    "No data": "#64748B",
}


def esc(text):
    return html.escape(str(text))


def read_uploaded_csv(uploaded_file):
    """Read an uploaded CSV robustly across encodings and delimiters."""
    raw = uploaded_file.getvalue()
    last_err = None
    for enc in ("utf-8-sig", "utf-8", "cp1252", "latin-1"):
        try:
            text = raw.decode(enc)
            from io import StringIO
            return pd.read_csv(StringIO(text), sep=None, engine="python")
        except Exception as exc:
            last_err = exc
    raise last_err


def build_equal_population(df):
    """Build an equal-share benchmark from categorical columns (2-12 unique values)."""
    rows = []
    for col in df.columns:
        vals = df[col].dropna().astype(str).str.strip()
        vals = vals[vals != ""]
        uniq = sorted(vals.unique().tolist())
        if 2 <= len(uniq) <= 12:
            pct = round(100.0 / len(uniq), 1)
            for grp in uniq:
                rows.append({"column": col, "group": grp, "percent": pct})
    return pd.DataFrame(rows, columns=["column", "group", "percent"])


POP_ALIASES = {
    "column": {"column", "col", "dimension", "dim", "variable", "attribute", "field", "demographic"},
    "group": {"group", "grp", "category", "value", "segment", "subgroup", "label", "class"},
    "percent": {"percent", "percentage", "pct", "target", "target_percent", "target_pct", "share", "population_percent", "%"},
}


def normalize_population_df(df):
    """Normalize column names and map common benchmark synonyms to column/group/percent."""
    out = df.copy()
    out.columns = [str(c).strip().lower() for c in out.columns]
    rename_map = {}
    for canonical, aliases in POP_ALIASES.items():
        if canonical not in out.columns:
            for col in out.columns:
                if col in aliases and col not in rename_map:
                    rename_map[col] = canonical
                    break
    if rename_map:
        out = out.rename(columns=rename_map)
    return out


def highlight_line(line, keywords):
    regex = highlight_keywords_regex(keywords)
    if not regex:
        return esc(line)
    parts = []
    pos = 0
    for m in regex.finditer(line):
        parts.append(esc(line[pos : m.start()]))
        parts.append(f'<span class="bs-hl">{esc(m.group(0))}</span>')
        pos = m.end()
    parts.append(esc(line[pos:]))
    return "".join(parts)


def make_dumbbell_chart(df, lang):
    plot_df = df.dropna(subset=["sample"]).copy()
    if plot_df.empty:
        return None

    y_order = plot_df["label"].tolist()
    plot_df["gap_text"] = plot_df["gap"].apply(lambda g: f"{g:+.1f} pp")
    plot_df["label_x"] = plot_df[["target", "sample"]].max(axis=1) + 2.5
    max_x = max(100, float(plot_df["label_x"].max()) + 14)

    base = alt.Chart(plot_df).encode(
        y=alt.Y(
            "label:N",
            sort=y_order,
            title=None,
            axis=alt.Axis(
                labelFont="Inter, sans-serif",
                labelFontSize=12.5,
                labelFontWeight=500,
                labelColor="#F8F3E6",
                labelLimit=200,
                domain=False,
                ticks=False,
                labelPadding=12,
            ),
        )
    )
    color_scale = alt.Scale(
        domain=["Missing", "Underrepresented", "OK"],
        range=["#FB7185", "#FBBF24", "#34D399"],
    )
    connectors = base.mark_rule(strokeWidth=4, strokeCap="round", opacity=0.92).encode(
        x=alt.X(
            "target:Q",
            scale=alt.Scale(domain=[-2, max_x]),
            title=tr(lang, "c3d_share_axis"),
            axis=alt.Axis(
                grid=True,
                gridColor="rgba(245, 197, 66, 0.16)",
                gridDash=[3, 3],
                domainColor="rgba(245, 197, 66, 0.36)",
                labelColor="#D9C38C",
                titleColor="#F5C542",
                titleFontSize=11.5,
                titleFontWeight=600,
                titlePadding=10,
                values=[0, 20, 40, 60, 80, 100],
            ),
        ),
        x2="sample:Q",
        color=alt.Color("status:N", scale=color_scale, legend=None),
        tooltip=[
            alt.Tooltip("label:N", title=tr(lang, "col_group")),
            alt.Tooltip("target:Q", title=tr(lang, "col_target"), format=".1f"),
            alt.Tooltip("sample:Q", title=tr(lang, "col_sample"), format=".1f"),
            alt.Tooltip("gap:Q", title=tr(lang, "col_gap"), format="+.1f"),
            alt.Tooltip("status:N", title=tr(lang, "col_status")),
        ],
    )
    target_points = base.mark_point(
        size=130, filled=True, fill="#110F0B", stroke="#F5C542", strokeWidth=2.4
    ).encode(x="target:Q")
    sample_points = base.mark_circle(size=165, opacity=1.0).encode(
        x="sample:Q",
        color=alt.Color("status:N", scale=color_scale, legend=None),
        tooltip=[
            alt.Tooltip("label:N", title=tr(lang, "col_group")),
            alt.Tooltip("target:Q", title=tr(lang, "col_target"), format=".1f"),
            alt.Tooltip("sample:Q", title=tr(lang, "col_sample"), format=".1f"),
            alt.Tooltip("count:Q", title=tr(lang, "col_count")),
            alt.Tooltip("gap:Q", title=tr(lang, "col_gap"), format="+.1f"),
            alt.Tooltip("status:N", title=tr(lang, "col_status")),
        ],
    )
    gap_labels = base.mark_text(
        align="left", baseline="middle", fontSize=11.5, fontWeight=700, font="Inter, sans-serif"
    ).encode(
        x="label_x:Q",
        text="gap_text:N",
        color=alt.Color("status:N", scale=color_scale, legend=None),
    )
    return (
        alt.layer(connectors, target_points, sample_points, gap_labels)
        .properties(height=max(240, len(plot_df) * 52))
        .configure_view(stroke=None, fill="transparent")
        .configure(background="transparent")
    )


def make_grouped_bar_chart(df, lang):
    plot_df = df.dropna(subset=["sample"]).copy()
    if plot_df.empty:
        return None

    y_order = plot_df["label"].tolist()
    lbl_target = tr(lang, "legend_target")
    lbl_sample = tr(lang, "legend_sample")
    melted = plot_df.melt(
        id_vars=["label", "status", "gap"],
        value_vars=["target", "sample"],
        var_name="series",
        value_name="percent",
    )
    melted["series"] = melted["series"].map({"target": lbl_target, "sample": lbl_sample})

    return (
        alt.Chart(melted)
        .mark_bar(cornerRadiusEnd=4, height=14)
        .encode(
            y=alt.Y(
                "label:N",
                sort=y_order,
                title=None,
                axis=alt.Axis(
                    labelFont="Inter, sans-serif",
                    labelFontSize=12.5,
                    labelColor="#F8F3E6",
                    labelLimit=200,
                    domain=False,
                    ticks=False,
                    labelPadding=12,
                ),
            ),
            yOffset=alt.YOffset("series:N", sort=[lbl_target, lbl_sample]),
            x=alt.X(
                "percent:Q",
                title=tr(lang, "c3d_share_axis"),
                scale=alt.Scale(domain=[0, 108]),
                axis=alt.Axis(
                    grid=True,
                    gridColor="rgba(245, 197, 66, 0.16)",
                    gridDash=[3, 3],
                    labelColor="#D9C38C",
                    titleColor="#F5C542",
                    titleFontSize=11.5,
                ),
            ),
            color=alt.Color(
                "series:N",
                scale=alt.Scale(domain=[lbl_target, lbl_sample], range=["rgba(245, 197, 66, 0.34)", "#F5C542"]),
                legend=alt.Legend(
                    orient="top", title=None, labelFontSize=12, labelColor="#F8F3E6", symbolType="square"
                ),
            ),
            tooltip=[
                alt.Tooltip("label:N", title=tr(lang, "col_group")),
                alt.Tooltip("series:N", title=tr(lang, "col_status")),
                alt.Tooltip("percent:Q", title="%", format=".1f"),
            ],
        )
        .properties(height=max(260, len(plot_df) * 56))
        .configure_view(stroke=None, fill="transparent")
        .configure(background="transparent")
    )


def status_pill_html(lang, status):
    label = esc(tr_status(lang, status))
    if status == "Missing":
        return f'<span class="bs-pill bs-pill-critical"><span class="bs-dot" style="background:#DC2626"></span>{label}</span>'
    if status == "Underrepresented":
        return f'<span class="bs-pill bs-pill-warning"><span class="bs-dot" style="background:#D97706"></span>{label}</span>'
    if status == "OK":
        return f'<span class="bs-pill bs-pill-ok"><span class="bs-dot" style="background:#059669"></span>{label}</span>'
    return f'<span class="bs-pill bs-pill-neutral"><span class="bs-dot" style="background:#64748B"></span>{label}</span>'


# ---------------------------------------------------------------------------
# Sidebar: Language + Data & Audit Controls
# ---------------------------------------------------------------------------
with st.sidebar:
    # Language selector at the very top so the whole UI updates instantly
    lang_keys = list(LANGUAGES.keys())
    lang = st.selectbox(
        "🌐 Language / భాష",
        options=lang_keys,
        format_func=lambda code: LANGUAGES[code],
        index=0,
        key="bs_lang",
    )

    st.markdown(
        f'<div class="bs-sidebar-brand">'
        f'<div class="bs-logo-box" style="width:32px;height:32px;border-radius:8px;">{LOGO_SVG}</div>'
        f'<div><div class="bs-sidebar-brand-title">Hackathon</div>'
        f'<div class="bs-sidebar-brand-sub">{esc(tr(lang, "brand_sub"))}</div></div></div>',
        unsafe_allow_html=True,
    )

    st.markdown(f'<div class="bs-sidebar-section">{esc(tr(lang, "dataset_source"))}</div>', unsafe_allow_html=True)
    source = st.segmented_control(
        "Dataset source",
        options=["demo", "upload"],
        format_func=lambda v: tr(lang, "demo_data") if v == "demo" else tr(lang, "upload_csvs"),
        default="demo",
        label_visibility="collapsed",
        width="stretch",
        key="bs_source",
    )
    use_demo = source != "upload"

    data = None
    pop = None
    default_notes = ""
    scenario_key = "original"
    default_finding = ""

    if use_demo:
        scenario_key = st.selectbox(
            "Real-life scenario",
            options=list(SCENARIOS.keys()),
            format_func=lambda k: SCENARIOS[k]["label"],
            index=1,
            key="bs_scenario",
        )
        sc = SCENARIOS[scenario_key]
        data = pd.read_csv(sc["responses"])
        pop = pd.read_csv(sc["population"])
        with open(sc["notes"], encoding="utf-8") as fh:
            default_notes = fh.read()
        default_finding = sc["finding"] if sc["finding"] else tr(lang, "demo_finding")

        with st.expander(tr(lang, "download_templates")):
            st.download_button(
                f"{scenario_key}_responses.csv",
                sc["responses"].read_bytes(),
                f"{scenario_key}_responses.csv",
                "text/csv",
                width="stretch",
            )
            st.download_button(
                f"{scenario_key}_population.csv",
                sc["population"].read_bytes(),
                f"{scenario_key}_population.csv",
                "text/csv",
                width="stretch",
            )
            st.download_button(
                f"{scenario_key}_notes.txt",
                sc["notes"].read_bytes(),
                f"{scenario_key}_notes.txt",
                "text/plain",
                width="stretch",
            )
    else:
        f1 = st.file_uploader(tr(lang, "upload_responses"), type="csv", key="bs_up_resp")
        f2 = st.file_uploader(tr(lang, "upload_pop"), type="csv", help=tr(lang, "upload_pop_help"), key="bs_up_pop")
        if f1 is not None:
            try:
                data = read_uploaded_csv(f1)
                st.caption(f"✓ {f1.name}: {len(data)} rows, {len(data.columns)} cols")
            except Exception as exc:
                st.error(f"{tr(lang, 'err_read')} ({f1.name}): {exc}")
                st.stop()
        if f2 is not None:
            try:
                pop = normalize_population_df(read_uploaded_csv(f2))
                st.caption(f"✓ {f2.name}: {len(pop)} benchmark rows")
            except Exception as exc:
                st.error(f"{tr(lang, 'err_read')} ({f2.name}): {exc}")
                st.stop()

        # Auto-correct if user accidentally swapped Responses and Population uploaders
        if data is not None and pop is not None:
            data_norm = normalize_population_df(data)
            req = {"column", "group", "percent"}
            if not (req <= set(pop.columns)) and (req <= set(data_norm.columns)):
                data, pop = pop, data_norm
                st.info("Swapped files detected — automatically matched Responses and Population CSVs.")

        if data is not None and pop is None:
            auto_bench = st.checkbox(
                "Auto-create equal benchmark (if you don't have a Population CSV)",
                value=True,
                key="bs_auto_bench",
            )
            if auto_bench:
                pop = build_equal_population(data)
                if pop.empty:
                    st.warning("No categorical columns (2–12 groups) found to auto-benchmark. Please upload a Population CSV.")
                    pop = None

        with st.expander(tr(lang, "download_templates")):
            st.download_button(
                "digital_health_responses.csv",
                SCENARIOS["digital_health"]["responses"].read_bytes(),
                "digital_health_responses.csv",
                "text/csv",
                width="stretch",
            )
            st.download_button(
                "digital_health_population.csv",
                SCENARIOS["digital_health"]["population"].read_bytes(),
                "digital_health_population.csv",
                "text/csv",
                width="stretch",
            )

    st.markdown(f'<div class="bs-sidebar-section">{esc(tr(lang, "claim_section"))}</div>', unsafe_allow_html=True)
    finding = st.text_area(
        "Finding",
        value=default_finding if use_demo else "",
        height=76,
        placeholder=tr(lang, "claim_placeholder"),
        label_visibility="collapsed",
        key=f"bs_finding_{lang}_{scenario_key if use_demo else 'up'}",
    ).strip()

    st.markdown(f'<div class="bs-sidebar-section">{esc(tr(lang, "notes_section"))}</div>', unsafe_allow_html=True)
    notes = st.text_area(
        "Sampling notes",
        value=default_notes,
        height=130,
        placeholder=tr(lang, "notes_placeholder"),
        label_visibility="collapsed",
        key=f"bs_notes_{scenario_key if use_demo else 'up'}",
    )

    with st.expander(tr(lang, "sensitivity")):
        ratio_pct = st.slider(
            tr(lang, "cutoff_label"),
            min_value=20,
            max_value=90,
            value=50,
            step=5,
            help=tr(lang, "cutoff_help"),
        )
        ratio_threshold = ratio_pct / 100.0

    st.markdown(
        f'<div class="bs-sidebar-note">'
        f'<strong>{esc(tr(lang, "sidebar_note_title"))}</strong> '
        f'{esc(tr(lang, "sidebar_note_body"))}'
        f'</div>',
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Guard for uploaded CSV mode
# ---------------------------------------------------------------------------
if data is None or pop is None:
    st.markdown(
        f'<div class="bs-header"><div class="bs-header-left">'
        f'<div class="bs-logo-box">{LOGO_SVG}</div>'
        f'<div><div class="bs-title">Hackathon</div>'
        f'<div class="bs-subtitle">{esc(tr(lang, "subtitle"))}</div></div>'
        f'</div></div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        f'<div class="bs-card">'
        f'<div class="bs-card-title">{esc(tr(lang, "upload_empty_title"))}</div>'
        f'<div class="bs-card-sub">{esc(tr(lang, "upload_empty_sub"))}</div>'
        f'<div style="font-size:13px;color:#E6DAC0;line-height:1.7;">'
        f'• {esc(tr(lang, "upload_resp_desc"))}<br>'
        f'• {esc(tr(lang, "upload_pop_desc"))}'
        f'</div></div>',
        unsafe_allow_html=True,
    )
    st.stop()

required_cols = {"column", "group", "percent"}
if not required_cols <= set(pop.columns) or data.empty:
    st.error(tr(lang, "err_cols"))
    st.caption(f"Population CSV columns found: `{list(pop.columns)}` · Responses rows: `{len(data)}`")
    st.stop()

pop_clean = pop.copy()
pop_clean["percent"] = pd.to_numeric(pop_clean["percent"], errors="coerce")
if pop_clean["percent"].isna().any():
    st.error(tr(lang, "err_num"))
    st.stop()

# ---------------------------------------------------------------------------
# Core computation
# ---------------------------------------------------------------------------
gaps = find_gaps(data, pop_clean, ratio_threshold=ratio_threshold)
summary = coverage_summary(gaps)
flags_flat = scan_notes(notes)
grouped_flags = scan_notes_grouped(notes)
bad = gaps[gaps["status"] != "OK"]
n_responses = len(data)
n_dimensions = int(gaps["column"].nunique()) if not gaps.empty else 0

txt_report = report(finding, n_responses, gaps, flags_flat)
md_report = markdown_report(finding, n_responses, gaps, grouped_flags)

# ---------------------------------------------------------------------------
# Top Header Bar
# ---------------------------------------------------------------------------
tone = summary["risk_tone"]
if tone == "critical":
    risk_pill = (
        f'<span class="bs-pill bs-pill-critical"><span class="bs-dot" style="background:#DC2626"></span>'
        f'{esc(tr(lang, "risk_critical"))} • {summary["gaps"]} {esc(tr(lang, "gaps_word"))}</span>'
    )
elif tone == "warning":
    risk_pill = (
        f'<span class="bs-pill bs-pill-warning"><span class="bs-dot" style="background:#D97706"></span>'
        f'{esc(tr(lang, "risk_warning"))} • {summary["gaps"]} {esc(tr(lang, "gaps_word"))}</span>'
    )
else:
    risk_pill = (
        f'<span class="bs-pill bs-pill-ok"><span class="bs-dot" style="background:#059669"></span>'
        f'{esc(tr(lang, "risk_ok"))}</span>'
    )

h_left, h_right = st.columns([4, 1.4], vertical_alignment="center")
with h_left:
    st.markdown(
        f'<div class="bs-header" style="margin-bottom:4px;">'
        f'<div class="bs-header-left">'
        f'<div class="bs-logo-box">{LOGO_SVG}</div>'
        f'<div><div class="bs-title">Hackathon</div>'
        f'<div class="bs-subtitle">{esc(tr(lang, "hero_subtitle"))}</div></div>'
        f'</div>'
        f'{risk_pill}'
        f'</div>',
        unsafe_allow_html=True,
    )
with h_right:
    st.download_button(
        tr(lang, "download_report"),
        txt_report,
        file_name="blindspot_report.txt",
        mime="text/plain",
        type="primary",
        width="stretch",
        icon=":material/download:",
    )

# ---------------------------------------------------------------------------
# Hero Verdict Banner
# ---------------------------------------------------------------------------
claim_display = f"“{esc(finding)}”" if finding else esc(tr(lang, "no_claim"))
if summary["gaps"] > 0 or grouped_flags:
    parts = []
    if summary["missing"]:
        parts.append(f'<strong>{esc(tr(lang, "verdict_missing", c=summary["missing"]))}</strong>')
    if summary["underrepresented"]:
        parts.append(f'<strong>{esc(tr(lang, "verdict_under", c=summary["underrepresented"]))}</strong>')
    if summary["no_data"]:
        parts.append(f'<strong>{esc(tr(lang, "verdict_nodata", c=summary["no_data"]))}</strong>')
    if grouped_flags:
        parts.append(f'<strong>{esc(tr(lang, "verdict_notes", c=len(flags_flat)))}</strong>')
    joined = ", ".join(parts)
    verdict_msg = (
        f'<strong>{esc(tr(lang, "verdict_hold"))}</strong> {joined}. '
        f'{esc(tr(lang, "verdict_limit", n=n_responses))}'
    )
else:
    verdict_msg = esc(tr(lang, "verdict_ok", total=summary["total"], pct=ratio_pct))

hero_class = f"bs-hero-{tone}" if (summary["gaps"] > 0 or not grouped_flags) else "bs-hero-warning"
demo_tag = (
    f'<span class="bs-pill bs-pill-neutral">{esc(tr(lang, "tag_demo"))}</span>'
    if use_demo
    else f'<span class="bs-pill bs-pill-neutral">{esc(tr(lang, "tag_upload"))}</span>'
)

st.markdown(
    f'<div class="bs-hero {hero_class}">'
    f'<div class="bs-hero-top">'
    f'<span class="bs-hero-kicker">{esc(tr(lang, "hero_kicker"))}</span>'
    f'{demo_tag}'
    f'</div>'
    f'<div class="bs-hero-quote">{claim_display}</div>'
    f'<p class="bs-hero-verdict">{verdict_msg}</p>'
    f'</div>',
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# KPI Summary Strip
# ---------------------------------------------------------------------------
score_color = "#34D399" if summary["score"] >= 85 else ("#F5C542" if summary["score"] >= 50 else "#FB7185")
gap_sub_parts = []
if summary["missing"]:
    gap_sub_parts.append(f'{summary["missing"]} {tr_status(lang, "Missing")}')
if summary["underrepresented"]:
    gap_sub_parts.append(f'{summary["underrepresented"]} {tr_status(lang, "Underrepresented")}')
if summary["no_data"]:
    gap_sub_parts.append(f'{summary["no_data"]} {tr_status(lang, "No data")}')
gap_sub = " · ".join(gap_sub_parts) if gap_sub_parts else tr(lang, "kpi_gaps_none")

st.markdown(
    f'<div class="bs-kpi-grid">'
    f'<div class="bs-kpi">'
    f'<div class="bs-kpi-label">{esc(tr(lang, "kpi_coverage"))}</div>'
    f'<div class="bs-kpi-val">{summary["score"]}%</div>'
    f'<div class="bs-progress-track"><div class="bs-progress-fill" style="width:{summary["score"]}%;background:{score_color};"></div></div>'
    f'<div class="bs-kpi-sub">{esc(tr(lang, "kpi_coverage_sub", ok=summary["ok"], total=summary["total"]))}</div>'
    f'</div>'
    f'<div class="bs-kpi">'
    f'<div class="bs-kpi-label">{esc(tr(lang, "kpi_responses"))}</div>'
    f'<div class="bs-kpi-val">{n_responses:,}</div>'
    f'<div class="bs-kpi-sub">{esc(tr(lang, "kpi_responses_sub", dims=n_dimensions))}</div>'
    f'</div>'
    f'<div class="bs-kpi">'
    f'<div class="bs-kpi-label">{esc(tr(lang, "kpi_gaps"))}</div>'
    f'<div class="bs-kpi-val" style="color:{"#FDA4AF" if summary["missing"] else ("#FDE68A" if summary["gaps"] else "#6EE7B7")};">{summary["gaps"]}</div>'
    f'<div class="bs-kpi-sub">{esc(gap_sub)}</div>'
    f'</div>'
    f'<div class="bs-kpi">'
    f'<div class="bs-kpi-label">{esc(tr(lang, "kpi_notes"))}</div>'
    f'<div class="bs-kpi-val" style="color:{"#FDE68A" if flags_flat else "#6EE7B7"};">{len(flags_flat)}</div>'
    f'<div class="bs-kpi-sub">{esc(tr(lang, "kpi_notes_sub", lines=len(grouped_flags)))}</div>'
    f'</div>'
    f'</div>',
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Tabbed Workspace
# ---------------------------------------------------------------------------
tab_overview, tab_notes, tab_action, tab_export = st.tabs(
    [
        tr(lang, "tab_overview"),
        tr(lang, "tab_notes", c=len(grouped_flags)),
        tr(lang, "tab_action", c=len(bad)),
        tr(lang, "tab_export"),
    ]
)

# ========================= TAB 1: OVERVIEW & GAPS ==========================
with tab_overview:
    f_col, v_col = st.columns([1.9, 1.45], vertical_alignment="center")
    with f_col:
        dims = sorted(gaps["column"].unique().tolist())
        all_key = "__all__"
        selected_dim = st.pills(
            "Filter dimension",
            options=[all_key] + dims,
            format_func=lambda v: tr(lang, "all_dims") if v == all_key else v,
            default=all_key,
            label_visibility="collapsed",
        )
    with v_col:
        view_labels = {
            "3d": tr(lang, "view_3d"),
            "dumbbell": tr(lang, "view_dumbbell"),
            "bars": tr(lang, "view_bars"),
        }
        chart_mode = st.segmented_control(
            "Chart view",
            options=["3d", "dumbbell", "bars"],
            format_func=lambda v: view_labels[v],
            default="3d",
            label_visibility="collapsed",
            width="stretch",
            key="bs_chart_mode",
        )

    view_df = gaps if (not selected_dim or selected_dim == all_key) else gaps[gaps["column"] == selected_dim]

    c_chart, c_spot = st.columns([1.65, 1], gap="medium")

    with c_chart:
        st.markdown(
            f'<div style="font-family:\'Outfit\',sans-serif;font-size:17px;font-weight:600;color:#FEF08A;margin-bottom:6px;">{esc(tr(lang, "chart_title"))}</div>',
            unsafe_allow_html=True,
        )
        if chart_mode == "3d" or chart_mode is None:
            if not view_df.dropna(subset=["sample"]).empty:
                c3d_labels = {
                    "target": tr(lang, "col_target"),
                    "missing": tr_status(lang, "Missing"),
                    "low": tr(lang, "legend_low"),
                    "ok": tr_status(lang, "OK"),
                    "iso": tr(lang, "c3d_iso"),
                    "front": tr(lang, "c3d_front"),
                    "top": tr(lang, "c3d_top"),
                    "orbit": tr(lang, "c3d_orbit"),
                    "hint": tr(lang, "c3d_hint"),
                    "tt_target": tr(lang, "legend_target"),
                    "tt_sample": tr(lang, "legend_sample"),
                    "tt_gap": tr(lang, "lbl_gap"),
                    "status_map": {
                        "Missing": tr_status(lang, "Missing"),
                        "Underrepresented": tr_status(lang, "Underrepresented"),
                        "OK": tr_status(lang, "OK"),
                    },
                }
                st.iframe(
                    build_3d_pillars_html(view_df, n_responses, labels=c3d_labels),
                    width="stretch",
                    height=395,
                )
            else:
                st.info(tr(lang, "no_plot_data"))
        elif chart_mode == "bars":
            chart = make_grouped_bar_chart(view_df, lang)
            if chart is not None:
                st.altair_chart(chart, width="stretch", theme=None)
            else:
                st.info(tr(lang, "no_plot_data"))
        else:
            st.markdown(
                f'<div class="bs-legend">'
                f'<span class="bs-legend-item"><span class="bs-ring"></span>{esc(tr(lang, "legend_target"))}</span>'
                f'<span class="bs-legend-item"><span class="bs-dot" style="background:#DC2626;width:9px;height:9px;"></span>{esc(tr(lang, "legend_missing"))}</span>'
                f'<span class="bs-legend-item"><span class="bs-dot" style="background:#D97706;width:9px;height:9px;"></span>{esc(tr(lang, "legend_under"))}</span>'
                f'<span class="bs-legend-item"><span class="bs-dot" style="background:#059669;width:9px;height:9px;"></span>{esc(tr(lang, "legend_ok"))}</span>'
                f'</div>',
                unsafe_allow_html=True,
            )
            chart = make_dumbbell_chart(view_df, lang)
            if chart is not None:
                st.altair_chart(chart, width="stretch", theme=None)
            else:
                st.info(tr(lang, "no_plot_data"))

    with c_spot:
        st.markdown(
            f'<div style="font-family:\'Outfit\',sans-serif;font-size:17px;font-weight:600;color:#FEF08A;margin-bottom:10px;">{esc(tr(lang, "who_missing"))}</div>',
            unsafe_allow_html=True,
        )
        view_bad = view_df[view_df["status"] != "OK"]
        if view_bad.empty:
            st.markdown(
                f'<div class="bs-empty"><strong>{esc(tr(lang, "no_gaps_title"))}</strong><br>'
                f'{esc(tr(lang, "no_gaps_body"))}</div>',
                unsafe_allow_html=True,
            )
        else:
            cards_html = []
            for r in view_bad.itertuples():
                spot_cls = (
                    "bs-spot-critical"
                    if r.status == "Missing"
                    else ("bs-spot-warning" if r.status == "Underrepresented" else "bs-spot-neutral")
                )
                bar_col = STATUS_COLORS.get(r.status, "#64748B")
                if pd.isna(r.sample):
                    body = f'<div class="bs-spot-foot">{esc(tr(lang, "col_missing_note"))}</div>'
                else:
                    body = (
                        f'<div class="bs-bar-row"><span class="bs-bar-lbl">{esc(tr(lang, "lbl_target"))}</span>'
                        f'<div class="bs-bar-track"><div style="width:{min(100, r.target)}%;background:#94A3B8;height:100%;border-radius:999px;"></div></div>'
                        f'<span class="bs-bar-val">{r.target:.0f}%</span></div>'
                        f'<div class="bs-bar-row"><span class="bs-bar-lbl">{esc(tr(lang, "lbl_sample"))}</span>'
                        f'<div class="bs-bar-track"><div style="width:{min(100, r.sample)}%;background:{bar_col};height:100%;border-radius:999px;"></div></div>'
                        f'<span class="bs-bar-val">{r.sample:.1f}%</span></div>'
                        f'<div class="bs-spot-foot">{esc(tr(lang, "lbl_gap"))}: <strong>{r.gap:+.1f} pp</strong> · {esc(tr(lang, "lbl_of_responses", c=int(r.count), n=n_responses))}</div>'
                    )
                cards_html.append(
                    f'<div class="bs-spot {spot_cls}">'
                    f'<div class="bs-spot-head"><span class="bs-spot-name">{esc(r.label)}</span>{status_pill_html(lang, r.status)}</div>'
                    f'{body}</div>'
                )
            st.markdown("".join(cards_html), unsafe_allow_html=True)

    st.markdown(
        f'<div style="font-family:\'Outfit\',sans-serif;font-size:17px;font-weight:600;color:#FEF08A;margin:18px 0 8px 0;">{esc(tr(lang, "full_table_title"))}</div>',
        unsafe_allow_html=True,
    )
    table_df = view_df[["column", "group", "target", "sample", "gap", "count", "status"]].copy()
    table_df["status"] = table_df["status"].apply(lambda s: tr_status(lang, s))
    st.dataframe(
        table_df,
        width="stretch",
        hide_index=True,
        column_config={
            "column": st.column_config.TextColumn(tr(lang, "col_dim"), width="small"),
            "group": st.column_config.TextColumn(tr(lang, "col_group"), width="small"),
            "target": st.column_config.ProgressColumn(tr(lang, "col_target"), min_value=0, max_value=100, format="%.1f%%"),
            "sample": st.column_config.ProgressColumn(tr(lang, "col_sample"), min_value=0, max_value=100, format="%.1f%%"),
            "gap": st.column_config.NumberColumn(tr(lang, "col_gap"), format="%+.1f"),
            "count": st.column_config.NumberColumn(tr(lang, "col_count"), format="%d"),
            "status": st.column_config.TextColumn(tr(lang, "col_status")),
        },
    )


# ======================== TAB 2: METHODOLOGY NOTES =========================
with tab_notes:
    st.markdown(
        f'<div class="bs-card-title" style="font-size:16px;margin-bottom:4px;">{esc(tr(lang, "notes_title"))}</div>'
        f'<div class="bs-card-sub" style="margin-bottom:14px;">{esc(tr(lang, "notes_sub"))}</div>',
        unsafe_allow_html=True,
    )
    if not notes.strip():
        st.info(tr(lang, "notes_empty"))
    elif not grouped_flags:
        st.markdown(
            f'<div class="bs-empty"><strong>{esc(tr(lang, "notes_clean_title"))}</strong><br>'
            f'{esc(tr(lang, "notes_clean_body"))}</div>',
            unsafe_allow_html=True,
        )
    else:
        for item in grouped_flags:
            sev_cls = (
                "bs-note-critical"
                if item["severity"] == "critical"
                else ("bs-note-medium" if item["severity"] == "medium" else "")
            )
            sev_pill = (
                f'<span class="bs-pill bs-pill-critical">{esc(tr(lang, "sev_critical"))}</span>'
                if item["severity"] == "critical"
                else (
                    f'<span class="bs-pill bs-pill-warning">{esc(tr(lang, "sev_high"))}</span>'
                    if item["severity"] == "high"
                    else f'<span class="bs-pill bs-pill-neutral">{esc(tr(lang, "sev_medium"))}</span>'
                )
            )
            chip_parts = []
            for m in item["matches"]:
                lbl, msg = tr_rule(lang, m["key"])
                dot_col = "#DC2626" if m["severity"] == "critical" else ("#D97706" if m["severity"] == "high" else "#0284C7")
                chip_parts.append(
                    f'<span class="bs-flag-chip" title="{esc(msg)}">'
                    f'<span class="bs-dot" style="background:{dot_col}"></span>'
                    f'{esc(lbl)}: <span style="font-weight:400;color:#D7C59A;">{esc(msg)}</span></span>'
                )
            st.markdown(
                f'<div class="bs-note-card {sev_cls}">'
                f'<div style="display:flex;justify-content:space-between;align-items:center;gap:10px;margin-bottom:8px;">'
                f'<span style="font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:0.05em;color:#D9C38C;">{esc(tr(lang, "source_note_line"))}</span>'
                f'{sev_pill}</div>'
                f'<div class="bs-note-quote">“{highlight_line(item["line"], item["keywords"])}”</div>'
                f'<div class="bs-chip-row">{"".join(chip_parts)}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )


# =========================== TAB 3: ACTION PLAN ============================
with tab_action:
    st.markdown(
        f'<div class="bs-card-title" style="font-size:16px;margin-bottom:4px;">{esc(tr(lang, "action_title"))}</div>'
        f'<div class="bs-card-sub" style="margin-bottom:14px;">{esc(tr(lang, "action_sub"))}</div>',
        unsafe_allow_html=True,
    )
    if bad.empty:
        st.markdown(
            f'<div class="bs-empty"><strong>{esc(tr(lang, "action_clean_title"))}</strong><br>'
            f'{esc(tr(lang, "action_clean_body"))}</div>',
            unsafe_allow_html=True,
        )
    else:
        for r in bad.itertuples():
            channel, action = tr_outreach(lang, r.column, r.group, r.status)
            need = (
                None
                if r.status == "No data"
                else additional_needed(int(r.count), n_responses, float(r.target))
            )
            prio_pill = (
                f'<span class="bs-pill bs-pill-critical">{esc(tr(lang, "prio_p1"))}</span>'
                if r.status == "Missing"
                else (
                    f'<span class="bs-pill bs-pill-warning">{esc(tr(lang, "prio_p2"))}</span>'
                    if r.status == "Underrepresented"
                    else f'<span class="bs-pill bs-pill-neutral">{esc(tr(lang, "prio_p3"))}</span>'
                )
            )
            stat_num = "—" if need is None else f"+{need}"
            stat_lbl = (
                esc(tr(lang, "add_col_lbl"))
                if r.status == "No data"
                else tr(lang, "targeted_lbl", pct=r.target)
            )
            current_txt = (
                esc(tr(lang, "missing_col_txt"))
                if pd.isna(r.sample)
                else esc(tr(lang, "currently_txt", s=r.sample, t=r.target, g=r.gap))
            )
            st.markdown(
                f'<div class="bs-action-card">'
                f'<div class="bs-action-main">'
                f'{prio_pill}'
                f'<div class="bs-action-title">{esc(r.label)} <span style="font-weight:500;color:#D7C59A;font-size:13px;">· {current_txt}</span></div>'
                f'<div class="bs-action-channel">{esc(tr(lang, "rec_channel"))} {esc(channel)}</div>'
                f'<p class="bs-action-desc">{esc(action)}</p>'
                f'</div>'
                f'<div class="bs-action-stat">'
                f'<div class="bs-action-num">{stat_num}</div>'
                f'<div class="bs-action-lbl">{stat_lbl}</div>'
                f'</div></div>',
                unsafe_allow_html=True,
            )


# ========================= TAB 4: REPORT & EXPORT ==========================
with tab_export:
    st.markdown(
        f'<div class="bs-card-title" style="font-size:16px;margin-bottom:4px;">{esc(tr(lang, "export_title"))}</div>'
        f'<div class="bs-card-sub" style="margin-bottom:14px;">{esc(tr(lang, "export_sub"))}</div>',
        unsafe_allow_html=True,
    )
    e1, e2, e3 = st.columns(3)
    with e1:
        st.download_button(
            tr(lang, "dl_txt"),
            txt_report,
            file_name="blindspot_report.txt",
            mime="text/plain",
            type="primary",
            width="stretch",
            icon=":material/description:",
        )
    with e2:
        st.download_button(
            tr(lang, "dl_md"),
            md_report,
            file_name="blindspot_report.md",
            mime="text/markdown",
            width="stretch",
            icon=":material/article:",
        )
    with e3:
        st.download_button(
            tr(lang, "dl_csv"),
            gaps[["column", "group", "target", "sample", "gap", "count", "status"]].to_csv(index=False),
            file_name="blindspot_gaps.csv",
            mime="text/csv",
            width="stretch",
            icon=":material/table_view:",
        )

    st.markdown(
        f'<div style="font-size:12px;font-weight:700;text-transform:uppercase;letter-spacing:0.05em;color:#D9C38C;margin:16px 0 8px 0;">{esc(tr(lang, "preview_title"))}</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        f'<div class="bs-report-box">{esc(txt_report)}</div>',
        unsafe_allow_html=True,
    )
