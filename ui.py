"""Shared look and feel for KrushiNudi pages."""
from html import escape

import streamlit as st

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Noto+Sans+Kannada:wght@400;500;600;700&display=swap');

:root {
  --kd-primary: #1B5E20;
  --kd-primary-mid: #2E7D32;
  --kd-primary-light: #E8F5E9;
  --kd-surface: #FFFFFF;
  --kd-bg: #F5F9F5;
  --kd-border: #DCE8DC;
  --kd-text: #142416;
  --kd-muted: #4D6250;
  --kd-surface-soft: #F8FBF8;
  --kd-surface-tint: #F1F8E9;
  --kd-surface-blue: #E3F2FD;
  --kd-surface-amber: #FFF8E1;
  --kd-surface-amber-soft: #FFFDF7;
  --kd-amber-border: #FFE082;
  --kd-blue-text: #1565C0;
  --kd-red-text: #C62828;
  --kd-pill-bg: #ECEFF1;
  --kd-pill-text: #37474F;
  --kd-track-bg: #E0E0E0;
  --kd-shadow-sm: 0 2px 8px rgba(16, 44, 20, 0.045);
  --kd-shadow-md: 0 10px 26px -6px rgba(20, 64, 26, 0.12);
}

html, body, [class*="css"] {
  font-family: 'Plus Jakarta Sans', 'Noto Sans Kannada', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif !important;
  color: var(--kd-text);
}

@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
  }
}

@keyframes kdFadeSlideUp {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}

@keyframes kdFloat {
  0%, 100% { transform: translateY(0px) rotate(0deg); }
  50% { transform: translateY(-6px) rotate(3deg); }
}

@keyframes kdPulseRing {
  0% { box-shadow: 0 0 0 0 rgba(255, 255, 255, 0.35); }
  70% { box-shadow: 0 0 0 14px rgba(255, 255, 255, 0); }
  100% { box-shadow: 0 0 0 0 rgba(255, 255, 255, 0); }
}

@keyframes kdGradientFlow {
  0% { background-position: 0% 50%; }
  50% { background-position: 100% 50%; }
  100% { background-position: 0% 50%; }
}

@keyframes kdShimmer {
  0% { transform: translateX(-120%) skewX(-18deg); }
  60%, 100% { transform: translateX(260%) skewX(-18deg); }
}

.stApp {
  background:
    radial-gradient(circle at 10% 0%, rgba(46, 125, 50, 0.09) 0%, transparent 40%),
    radial-gradient(circle at 90% 10%, rgba(2, 136, 209, 0.08) 0%, transparent 36%),
    radial-gradient(circle at 50% 95%, rgba(245, 158, 11, 0.06) 0%, transparent 40%),
    var(--kd-bg) !important;
}

.block-container {
  padding-top: 1.15rem !important;
  padding-bottom: 3rem !important;
  max-width: 1020px !important;
}

.kd-hero {
  background: linear-gradient(135deg, #0D3B16 0%, #1B5E20 48%, #2E7D32 100%);
  background-size: 160% 160%;
  animation: kdFadeSlideUp 0.45s cubic-bezier(0.16, 1, 0.3, 1), kdGradientFlow 12s ease infinite;
  color: #ffffff;
  padding: 1.75rem 1.85rem;
  border-radius: 22px;
  margin-bottom: 1.4rem;
  border: 1px solid rgba(255, 255, 255, 0.18);
  box-shadow: 0 14px 34px -10px rgba(13, 59, 22, 0.38);
  position: relative;
  overflow: hidden;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 18px;
}
.kd-hero::before {
  content: "";
  position: absolute;
  top: 0;
  left: 0;
  width: 45%;
  height: 100%;
  background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.10), transparent);
  animation: kdShimmer 7s ease-in-out infinite;
  pointer-events: none;
}
.kd-hero::after {
  content: "";
  position: absolute;
  top: -45%;
  right: -10%;
  width: 280px;
  height: 280px;
  background: radial-gradient(circle, rgba(255, 255, 255, 0.16) 0%, transparent 70%);
  pointer-events: none;
}
.kd-hero-text {
  position: relative;
  z-index: 1;
  flex: 1;
}
.kd-hero-orb {
  position: relative;
  z-index: 1;
  width: 64px;
  height: 64px;
  min-width: 64px;
  border-radius: 18px;
  background: rgba(255, 255, 255, 0.16);
  border: 1px solid rgba(255, 255, 255, 0.28);
  backdrop-filter: blur(8px);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 2rem;
  animation: kdFloat 3.6s ease-in-out infinite, kdPulseRing 3s ease-out infinite;
}

/* Topic-Matched Vibrant Hero Gradients */
.kd-hero--water   { background: linear-gradient(135deg, #013A63 0%, #0277BD 52%, #00ACC1 100%); box-shadow: 0 14px 34px -10px rgba(2, 119, 189, 0.42); }
.kd-hero--market  { background: linear-gradient(135deg, #14532D 0%, #15803D 48%, #D97706 100%); box-shadow: 0 14px 34px -10px rgba(21, 128, 61, 0.40); }
.kd-hero--crop    { background: linear-gradient(135deg, #14532D 0%, #16A34A 52%, #65A30D 100%); box-shadow: 0 14px 34px -10px rgba(22, 163, 74, 0.40); }
.kd-hero--weed    { background: linear-gradient(135deg, #064E3B 0%, #0D9488 52%, #16A34A 100%); box-shadow: 0 14px 34px -10px rgba(13, 148, 136, 0.40); }
.kd-hero--doctor  { background: linear-gradient(135deg, #0F4C5C 0%, #00897B 52%, #2E7D32 100%); box-shadow: 0 14px 34px -10px rgba(0, 137, 123, 0.40); }
.kd-hero--spray   { background: linear-gradient(135deg, #311B92 0%, #5E35B1 52%, #8E24AA 100%); box-shadow: 0 14px 34px -10px rgba(94, 53, 177, 0.42); }
.kd-hero--planner { background: linear-gradient(135deg, #7C2D12 0%, #D97706 52%, #EA580C 100%); box-shadow: 0 14px 34px -10px rgba(217, 119, 6, 0.40); }
.kd-hero--weather { background: linear-gradient(135deg, #0F172A 0%, #1D4ED8 52%, #0284C7 100%); box-shadow: 0 14px 34px -10px rgba(29, 78, 216, 0.42); }
.kd-hero--schemes { background: linear-gradient(135deg, #1E3A8A 0%, #2563EB 52%, #0891B2 100%); box-shadow: 0 14px 34px -10px rgba(37, 99, 235, 0.40); }
.kd-hero--guide   { background: linear-gradient(135deg, #134E4A 0%, #0F766E 52%, #2E7D32 100%); box-shadow: 0 14px 34px -10px rgba(15, 118, 110, 0.38); }

@media (max-width: 640px) {
  .kd-hero { padding: 1.3rem 1.2rem; }
  .kd-hero-orb { width: 48px; height: 48px; min-width: 48px; font-size: 1.45rem; }
}
.kd-hero h1 {
  color: #ffffff !important;
  margin: 0;
  font-size: 1.95rem;
  line-height: 1.22;
  font-weight: 800;
  letter-spacing: -0.025em;
}
.kd-hero p {
  margin: 0.5rem 0 0;
  opacity: 0.94;
  font-size: 0.98rem;
  line-height: 1.5;
  max-width: 780px;
}

.kn-brand-banner {
  background: linear-gradient(135deg, #0D3B16 0%, #1B5E20 50%, #2E7D32 100%);
  border-radius: 20px;
  padding: 26px 22px 24px 22px;
  text-align: center;
  color: #ffffff;
  box-shadow: 0 10px 28px -8px rgba(13, 59, 22, 0.34);
  margin-bottom: 18px;
  position: relative;
  overflow: hidden;
}
.kn-brand-title {
  font-size: 2.45rem;
  font-weight: 800;
  letter-spacing: -0.5px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
  color: #ffffff !important;
  text-shadow: 0 2px 4px rgba(0, 0, 0, 0.12);
}
.kn-brand-tagline {
  color: #E8F5E9;
  font-size: 1rem;
  font-weight: 600;
  margin-top: 4px;
  letter-spacing: 0.5px;
}

.kn-weather-ribbon {
  background: #ffffff;
  border: 1px solid #C8E6C9;
  border-left: 6px solid #2E7D32;
  border-radius: 16px;
  padding: 16px 20px;
  margin-bottom: 18px;
  box-shadow: var(--kd-shadow-sm);
}

.kn-card-badge {
  background: #2E7D32;
  color: #ffffff;
  font-size: 0.78rem;
  font-weight: 700;
  padding: 3px 9px;
  border-radius: 12px;
  float: right;
}

.kn-footer {
  background: linear-gradient(135deg, #0D3B16 0%, #1B5E20 65%, #246828 100%);
  color: #E8F5E9;
  border-radius: 20px;
  padding: 26px 20px;
  text-align: center;
  margin-top: 28px;
  border: 1px solid rgba(255, 255, 255, 0.12);
  box-shadow: 0 10px 28px -10px rgba(13, 59, 22, 0.35);
}

/* --- Unified Hero Section --- */
.kn-hero-unified {
  background: linear-gradient(125deg, #0D3B16 0%, #1B5E20 42%, #0277BD 78%, #15803D 100%);
  background-size: 200% 200%;
  animation: kdFadeSlideUp 0.45s cubic-bezier(0.16, 1, 0.3, 1), kdGradientFlow 14s ease infinite;
  border-radius: 22px;
  padding: 28px 30px;
  color: #ffffff;
  border: 1px solid rgba(255, 255, 255, 0.18);
  box-shadow: 0 16px 36px -10px rgba(13, 59, 22, 0.42);
  margin-bottom: 16px;
  position: relative;
  overflow: hidden;
}
.kn-hero-unified::before {
  content: "";
  position: absolute;
  top: 0;
  left: 0;
  width: 40%;
  height: 100%;
  background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.12), transparent);
  animation: kdShimmer 8s ease-in-out infinite;
  pointer-events: none;
}
.kn-hero-unified::after {
  content: "";
  position: absolute;
  top: -35%;
  right: -8%;
  width: 300px;
  height: 300px;
  background: radial-gradient(circle, rgba(200, 230, 201, 0.22) 0%, transparent 70%);
  pointer-events: none;
}
.kn-hero-leaf {
  animation: kdFloat 3.4s ease-in-out infinite;
}
.kn-hero-title {
  font-size: 2.35rem;
  font-weight: 800;
  letter-spacing: -0.03em;
  color: #ffffff !important;
  line-height: 1.15;
  margin: 0;
}
.kn-hero-tagline {
  font-size: 0.88rem;
  font-weight: 700;
  color: #C8E6C9;
  letter-spacing: 0.8px;
  text-transform: uppercase;
  margin-bottom: 4px;
}
.kn-hero-desc {
  font-size: 0.95rem;
  color: #E8F5E9;
  opacity: 0.95;
  margin-top: 8px;
  margin-bottom: 6px;
  font-weight: 500;
}
.kn-hero-cta-group {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
  align-items: center;
}
.kn-btn-cta-primary {
  background: #FFFFFF;
  color: #1B5E20 !important;
  font-weight: 700;
  font-size: 0.9rem;
  padding: 9px 20px;
  border-radius: 24px;
  text-decoration: none;
  box-shadow: 0 3px 10px rgba(0, 0, 0, 0.15);
  transition: all 0.2s cubic-bezier(0.16, 1, 0.3, 1);
  display: inline-flex;
  align-items: center;
  gap: 6px;
}
.kn-btn-cta-primary:hover {
  background: #E8F5E9;
  transform: translateY(-1px);
  box-shadow: 0 5px 14px rgba(0, 0, 0, 0.22);
  color: #0A3D0E !important;
}
.kn-btn-cta-secondary {
  background: rgba(255, 255, 255, 0.15);
  color: #FFFFFF !important;
  font-weight: 600;
  font-size: 0.9rem;
  padding: 9px 18px;
  border-radius: 24px;
  text-decoration: none;
  border: 1px solid rgba(255, 255, 255, 0.35);
  transition: all 0.2s cubic-bezier(0.16, 1, 0.3, 1);
  display: inline-flex;
  align-items: center;
  gap: 6px;
}
.kn-btn-cta-secondary:hover {
  background: rgba(255, 255, 255, 0.26);
  transform: translateY(-1px);
}
@media (max-width: 640px) {
  .kn-hero-unified {
    padding: 20px 18px;
  }
  .kn-hero-title {
    font-size: 1.85rem;
  }
  .kn-hero-cta-group {
    flex-direction: column;
    align-items: stretch;
  }
  .kn-btn-cta-primary, .kn-btn-cta-secondary {
    justify-content: center;
  }
}

.kd-card {
  background: #ffffff;
  border: 1px solid #DCE8DC;
  border-radius: 16px;
  padding: 1.1rem 1.2rem;
  margin: 0.7rem 0;
  box-shadow: 0 2px 6px rgba(0,0,0,0.04);
}
.kd-card h4 {
  margin: 0 0 0.4rem 0;
  color: #1B5E20;
  font-weight: 700;
}

.kd-badge {
  display: inline-block;
  padding: 0.2rem 0.7rem;
  border-radius: 999px;
  font-size: 0.78rem;
  font-weight: 700;
  color: #fff;
  margin: 0 0.35rem 0.25rem 0;
}

.kd-steps {display: flex; gap: .6rem; margin: .7rem 0 1.1rem 0;}
.kd-step {
  flex: 1;
  background: linear-gradient(180deg, #F4FAF4 0%, #FFFFFF 100%);
  border-radius: 14px;
  padding: .75rem .6rem;
  text-align: center;
  font-size: .85rem;
  border: 1px solid #DCE8DC;
  border-top: 3px solid #2E7D32;
  box-shadow: var(--kd-shadow-sm);
  transition: transform 0.2s ease, box-shadow 0.2s ease;
  animation: kdFadeSlideUp 0.45s cubic-bezier(0.16, 1, 0.3, 1);
}
.kd-step:hover { transform: translateY(-3px); box-shadow: var(--kd-shadow-md); }
.kd-step b {display: block; font-size: 1.4rem; margin-bottom: 2px;}

.kd-stats {
  display: flex;
  gap: 0.85rem;
  margin: 0.65rem 0 1.25rem 0;
  animation: kdFadeSlideUp 0.5s cubic-bezier(0.16, 1, 0.3, 1);
}
.kd-stat {
  flex: 1;
  background: linear-gradient(180deg, #FFFFFF 0%, #F9FCF9 100%);
  border: 1px solid #DCE8DC;
  border-top: 4px solid #2E7D32;
  border-radius: 16px;
  padding: 0.85rem 0.7rem;
  text-align: center;
  box-shadow: var(--kd-shadow-sm);
  transition: transform 0.2s ease, box-shadow 0.2s ease;
}
.kd-stat:nth-child(2) { border-top-color: #0288D1; }
.kd-stat:nth-child(2) b { color: #0277BD !important; }
.kd-stat:nth-child(3) { border-top-color: #D97706; }
.kd-stat:nth-child(3) b { color: #B45309 !important; }
.kd-stat:hover {
  transform: translateY(-3px);
  box-shadow: var(--kd-shadow-md);
}
.kd-stat b {
  display: block;
  font-size: 1.7rem;
  color: #1B5E20;
  line-height: 1.15;
}
.kd-stat span {
  font-size: 0.82rem;
  color: #4A5A4A;
  font-weight: 600;
}

.kn-safety-strip {
  display: flex;
  gap: 10px;
  margin: 12px 0 16px 0;
  flex-wrap: wrap;
}
.kn-safety-card {
  flex: 1;
  min-width: 105px;
  background: linear-gradient(180deg, #FFFFFF 0%, #F4FAF4 100%);
  border: 1px solid #DCE8DC;
  border-radius: 14px;
  padding: 12px 8px;
  text-align: center;
  font-size: 0.79rem;
  font-weight: 600;
  color: #2E4B2E;
  box-shadow: var(--kd-shadow-sm);
  transition: transform 0.18s ease, border-color 0.18s ease;
}
.kn-safety-card:hover {
  transform: translateY(-2px);
  border-color: #81C784;
}
.kn-safety-card div {
  font-size: 1.35rem;
  margin-bottom: 4px;
}

.kd-card-icon {font-size: 1.6rem; line-height: 1;}
[data-testid="stSidebar"] {background: #F4F8F4 !important; border-right: 1px solid #E0EAE0 !important;}
.kd-warn {background: #FFF8E1; border-left: 5px solid #F9A825; padding: .7rem .9rem; border-radius: 8px; margin: .6rem 0;}
.kd-stop {background: #FDECEA; border-left: 5px solid #C62828; padding: .7rem .9rem; border-radius: 8px; margin: .6rem 0;}

/* --- Completely Hide Developer Toolbar, Cloud Badges & Watermarks for Visitors --- */
header[data-testid="stHeader"] {
  background: transparent !important;
  color: transparent !important;
}

header[data-testid="stHeader"] > div:not([data-testid="stSidebarCollapsedControl"]) {
  display: none !important;
  visibility: hidden !important;
  opacity: 0 !important;
  pointer-events: none !important;
  width: 0 !important;
  height: 0 !important;
  overflow: hidden !important;
}

[data-testid="stSidebarCollapsedControl"] {
  display: block !important;
  visibility: visible !important;
  z-index: 99999 !important;
}

#GithubIcon,
header a[href*="github.com"],
header a[href*="github"],
header button,
header [data-testid="stToolbarActions"],
[data-testid="stToolbar"],
[data-testid="stToolbarActions"],
[data-testid="stHeaderActions"],
[data-testid="stHeaderActionElements"],
[data-testid="stDecoration"],
[data-testid="stStatusWidget"],
.stAppDeployButton,
.stDeployButton,
button[data-testid="stToolbarActionButton"],
button[data-testid="baseButton-headerNoPadding"],
button[title="Fork this app"],
button[title="Star this app"],
button[title="Share this app"],
button[title="View source code"],
div[class*="stAppToolbar"],
div[class*="Toolbar"],
div[class*="toolbar"],
div[class*="headerActions"],
div[data-testid="stToolbarActions"],
div[data-testid="stToolbarFloatingFrame"],
#MainMenu,
footer,
[data-testid="stFooter"],
#manage-app-button,
[data-testid="manage-app-button"],
div[class*="viewerBadge_container"],
div[class*="viewerBadge"],
div[class*="manageApp"],
div[class*="floatingBadge"],
div[class*="StreamlitBranding"],
a[class*="viewerBadge"],
.viewerBadge_container__r5y7m,
.viewerBadge_link__qRIco {
  display: none !important;
  visibility: hidden !important;
  opacity: 0 !important;
  height: 0 !important;
  width: 0 !important;
  pointer-events: none !important;
  overflow: hidden !important;
  position: absolute !important;
  left: -9999px !important;
  top: -9999px !important;
}

/* --- Enterprise Agricultural Theme Polish --- */
div[data-testid="stVerticalBlockBorderWrapper"] > div {
  border-radius: 16px !important;
  border-color: #DCE8DC !important;
  background-color: #FFFFFF !important;
  box-shadow: var(--kd-shadow-sm) !important;
  animation: kdFadeSlideUp 0.42s cubic-bezier(0.16, 1, 0.3, 1);
  transition: transform 0.2s cubic-bezier(0.16, 1, 0.3, 1), box-shadow 0.22s ease, border-color 0.2s ease !important;
}
div[data-testid="stVerticalBlockBorderWrapper"] > div:hover {
  border-color: #81C784 !important;
  transform: translateY(-2px) !important;
  box-shadow: var(--kd-shadow-md) !important;
}

/* Colorful Semantic Metric Cards */
div[data-testid="stMetric"] {
  background: linear-gradient(180deg, #FFFFFF 0%, #F9FCF9 100%) !important;
  border: 1px solid #DCE8DC !important;
  border-top: 4px solid #2E7D32 !important;
  border-radius: 16px !important;
  padding: 13px 16px !important;
  box-shadow: var(--kd-shadow-sm) !important;
  animation: kdFadeSlideUp 0.4s cubic-bezier(0.16, 1, 0.3, 1);
  transition: transform 0.18s ease, box-shadow 0.18s ease !important;
}
div[data-testid="stMetric"]:hover {
  transform: translateY(-2px) !important;
  box-shadow: var(--kd-shadow-md) !important;
}
div[data-testid="stHorizontalBlock"] > div:nth-child(2) div[data-testid="stMetric"] { border-top-color: #0288D1 !important; }
div[data-testid="stHorizontalBlock"] > div:nth-child(2) div[data-testid="stMetricValue"] { color: #0277BD !important; }
div[data-testid="stHorizontalBlock"] > div:nth-child(3) div[data-testid="stMetric"] { border-top-color: #D97706 !important; }
div[data-testid="stHorizontalBlock"] > div:nth-child(3) div[data-testid="stMetricValue"] { color: #B45309 !important; }
div[data-testid="stHorizontalBlock"] > div:nth-child(4) div[data-testid="stMetric"] { border-top-color: #7C3AED !important; }
div[data-testid="stHorizontalBlock"] > div:nth-child(4) div[data-testid="stMetricValue"] { color: #6D28D9 !important; }
div[data-testid="stMetricValue"] {
  color: #1B5E20 !important;
  font-weight: 800 !important;
  font-variant-numeric: tabular-nums !important;
}

/* Buttons & Primary Actions */
.stButton > button, .stDownloadButton > button, [data-testid="stLinkButton"] > a {
  border-radius: 11px !important;
  font-weight: 700 !important;
  border: 1px solid #C8E6C9 !important;
  box-shadow: 0 2px 6px rgba(27, 94, 32, 0.06) !important;
  transition: all 0.18s cubic-bezier(0.16, 1, 0.3, 1) !important;
}
.stButton > button[kind="primary"] {
  background: linear-gradient(135deg, #1B5E20 0%, #2E7D32 100%) !important;
  color: #FFFFFF !important;
  border: 1px solid #1B5E20 !important;
  box-shadow: 0 4px 12px rgba(27, 94, 32, 0.22) !important;
}
.stButton > button:hover, .stDownloadButton > button:hover, [data-testid="stLinkButton"] > a:hover {
  border-color: #2E7D32 !important;
  background-color: #E8F5E9 !important;
  color: #1B5E20 !important;
  transform: translateY(-1px) !important;
  box-shadow: 0 5px 14px rgba(27, 94, 32, 0.14) !important;
}
.stButton > button[kind="primary"]:hover {
  background: linear-gradient(135deg, #144A18 0%, #246828 100%) !important;
  color: #FFFFFF !important;
}

/* Navigation & Page Links */
[data-testid="stPageLink-NavLink"] {
  border-radius: 11px !important;
  padding: 8px 14px !important;
  font-weight: 600 !important;
  border: 1px solid #E3EFE3 !important;
  background: #F9FCF9 !important;
  transition: all 0.18s ease !important;
}
[data-testid="stPageLink-NavLink"]:hover {
  background-color: #E8F5E9 !important;
  border-color: #81C784 !important;
  color: #1B5E20 !important;
  transform: translateY(-1px) !important;
}

/* Sidebar Nav Polish */
[data-testid="stSidebar"] {
  background: linear-gradient(180deg, #F1F8F1 0%, #FFFFFF 100%) !important;
  border-right: 1px solid #DCE8DC !important;
}
[data-testid="stSidebarNavLink"] {
  border-radius: 10px !important;
  margin: 2px 6px !important;
  transition: background-color 0.15s ease !important;
}
[data-testid="stSidebarNavLink"][aria-current="page"] {
  background: #E2F2E3 !important;
  color: #1B5E20 !important;
  font-weight: 700 !important;
  border-left: 4px solid #2E7D32 !important;
}

/* Modern Pill Tabs */
div[data-baseweb="tab-list"] {
  background: #EBF3EB !important;
  padding: 5px !important;
  border-radius: 14px !important;
  gap: 6px !important;
  border: 1px solid #D8E8D8 !important;
  margin-bottom: 14px !important;
  flex-wrap: wrap !important;
}
button[data-baseweb="tab"] {
  font-weight: 600 !important;
  font-size: 0.9rem !important;
  border-radius: 10px !important;
  padding: 8px 14px !important;
  color: #355038 !important;
  transition: all 0.18s ease !important;
}
button[data-baseweb="tab"][aria-selected="true"] {
  background: #FFFFFF !important;
  color: #1B5E20 !important;
  font-weight: 700 !important;
  box-shadow: 0 2px 8px rgba(20, 64, 26, 0.1) !important;
}
div[data-baseweb="tab-highlight"] {
  display: none !important;
}

/* Inputs, Selectboxes, Expanders, DataFrames */
div[data-baseweb="select"] > div,
div[data-baseweb="input"] > div {
  border-radius: 10px !important;
  border-color: #D2E2D2 !important;
  background-color: #FFFFFF !important;
}
div[data-baseweb="select"] > div:focus-within,
div[data-baseweb="input"] > div:focus-within {
  border-color: #2E7D32 !important;
  box-shadow: 0 0 0 3px rgba(46, 125, 50, 0.14) !important;
}
details[data-testid="stExpander"] {
  border-radius: 14px !important;
  border: 1px solid #DCE8DC !important;
  background: #FFFFFF !important;
  box-shadow: var(--kd-shadow-sm) !important;
}
div[data-testid="stDataFrame"] {
  border-radius: 12px !important;
  overflow: hidden !important;
  border: 1px solid #DCE8DC !important;
}

/* ====================================================================
   PREMIUM SEGMENTED LANGUAGE SWITCHER (TOP BAR & SIDEBAR)
   ==================================================================== */
/* Top bar language buttons */
div.st-key-top_bar_en, div.st-key-top_bar_kn {
  display: flex !important;
}

div.st-key-top_bar_en button, div.st-key-top_bar_kn button {
  border-radius: 24px !important;
  font-size: 0.85rem !important;
  font-weight: 700 !important;
  height: 36px !important;
  min-height: 36px !important;
  padding: 4px 14px !important;
  transition: all 0.22s cubic-bezier(0.16, 1, 0.3, 1) !important;
  display: flex !important;
  align-items: center !important;
  justify-content: center !important;
  letter-spacing: 0.2px !important;
}

/* Active Selected Language: Luxurious Emerald Gradient with Soft Ambient Glow */
div.st-key-top_bar_en button:disabled, div.st-key-top_bar_kn button:disabled,
div.st-key-top_bar_en button[kind="primary"], div.st-key-top_bar_kn button[kind="primary"] {
  background: linear-gradient(135deg, #1B5E20 0%, #2E7D32 100%) !important;
  color: #FFFFFF !important;
  border: 1px solid #1B5E20 !important;
  box-shadow: 0 3px 10px rgba(27, 94, 32, 0.28) !important;
  opacity: 1 !important;
  cursor: default !important;
  pointer-events: none !important;
}

/* Inactive Clickable Language: Crisp Clean Pill with Soft Border & Hover Feedback */
div.st-key-top_bar_en button[kind="secondary"], div.st-key-top_bar_kn button[kind="secondary"] {
  background: #FFFFFF !important;
  color: #2E7D32 !important;
  border: 1.5px solid #C8E6C9 !important;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.04) !important;
  cursor: pointer !important;
}

div.st-key-top_bar_en button[kind="secondary"]:hover, div.st-key-top_bar_kn button[kind="secondary"]:hover {
  background: #E8F5E9 !important;
  border-color: #2E7D32 !important;
  color: #1B5E20 !important;
  transform: translateY(-1px) !important;
  box-shadow: 0 4px 10px rgba(46, 125, 50, 0.16) !important;
}

/* Sidebar Modern Segmented Control for Radio */
div[data-testid="stSidebar"] div[role="radiogroup"] {
  display: flex !important;
  background: #F1F8F1 !important;
  border: 1.5px solid #C8E6C9 !important;
  border-radius: 28px !important;
  padding: 4px !important;
  gap: 4px !important;
  margin-top: 4px !important;
  margin-bottom: 8px !important;
}

div[data-testid="stSidebar"] div[role="radiogroup"] > label {
  flex: 1 !important;
  margin: 0 !important;
  padding: 6px 12px !important;
  border-radius: 22px !important;
  justify-content: center !important;
  text-align: center !important;
  background: transparent !important;
  transition: all 0.2s cubic-bezier(0.16, 1, 0.3, 1) !important;
  cursor: pointer !important;
  border: none !important;
}

div[data-testid="stSidebar"] div[role="radiogroup"] > label > div:first-child {
  display: none !important; /* Discard old-fashioned radio circles */
}

div[data-testid="stSidebar"] div[role="radiogroup"] > label p {
  margin: 0 !important;
  font-weight: 600 !important;
  font-size: 0.85rem !important;
  color: #2E7D32 !important;
}

div[data-testid="stSidebar"] div[role="radiogroup"] > label[data-checked="true"],
div[data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked) {
  background: linear-gradient(135deg, #1B5E20 0%, #2E7D32 100%) !important;
  box-shadow: 0 3px 8px rgba(27, 94, 32, 0.25) !important;
}

div[data-testid="stSidebar"] div[role="radiogroup"] > label[data-checked="true"] p,
div[data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked) p {
  color: #FFFFFF !important;
  font-weight: 700 !important;
}

/* Unobtrusive Floating Side Back-to-Home Pill (only rendered on sub-pages) */
div.st-key-kd_side_home_pill {
  position: fixed !important;
  left: 14px !important;
  bottom: 16px !important;
  width: auto !important;
  z-index: 999 !important;
  margin: 0 !important;
}
div.st-key-kd_side_home_pill a {
  display: inline-flex !important;
  align-items: center !important;
  gap: 5px !important;
  background: rgba(255, 255, 255, 0.92) !important;
  backdrop-filter: blur(6px) !important;
  color: #1B5E20 !important;
  border: 1px solid #C8E6C9 !important;
  border-radius: 999px !important;
  padding: 5px 12px !important;
  font-size: 0.8rem !important;
  font-weight: 700 !important;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1) !important;
  opacity: 0.85 !important;
  transition: all 0.18s ease !important;
  width: auto !important;
}
div.st-key-kd_side_home_pill a:hover {
  background: #E8F5E9 !important;
  border-color: #2E7D32 !important;
  opacity: 1 !important;
  transform: translateY(-1px) !important;
  box-shadow: 0 4px 12px rgba(27, 94, 32, 0.18) !important;
}

/* Theme-aware semantic card classes for inline HTML panels */
.kn-diag-card {
  background: var(--kd-surface);
  border: 1px solid var(--kd-border);
  border-radius: 16px;
  padding: 18px 20px;
  margin: 12px 0;
  box-shadow: var(--kd-shadow-sm);
  color: var(--kd-text);
}
.kn-diag-label {
  font-size: 0.8rem;
  font-weight: 700;
  color: var(--kd-red-text);
  text-transform: uppercase;
  letter-spacing: 0.5px;
}
.kn-diag-title {
  font-size: 1.85rem;
  font-weight: 800;
  color: var(--kd-primary);
  margin: 6px 0 10px 0;
}
.kn-diag-meta {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 0.88rem;
  font-weight: 600;
  color: var(--kd-muted);
  margin-bottom: 5px;
}
.kn-diag-val {
  color: var(--kd-primary-mid);
  font-weight: 700;
}
.kn-diag-track {
  background: var(--kd-track-bg);
  border-radius: 10px;
  height: 8px;
  width: 100%;
  overflow: hidden;
}
.kn-diag-foot {
  font-size: 0.82rem;
  color: var(--kd-muted);
  margin-top: 8px;
}

.kn-rx-slip {
  background-color: var(--kd-surface-soft);
  border: 2px solid var(--kd-primary-mid);
  border-radius: 12px;
  padding: 1.2rem;
  color: var(--kd-text);
}
.kn-rx-head {
  display: flex;
  justify-content: space-between;
  border-bottom: 2px solid var(--kd-primary-mid);
  padding-bottom: 0.5rem;
  margin-bottom: 1rem;
  flex-wrap: wrap;
  gap: 8px;
}
.kn-rx-head h3 {
  color: var(--kd-primary) !important;
  margin: 0;
}
.kn-rx-meta {
  color: var(--kd-muted);
  font-size: 0.9rem;
}
.kn-rx-note {
  background: var(--kd-primary-light);
  border-left: 4px solid var(--kd-primary-mid);
  padding: 0.6rem 0.8rem;
  border-radius: 6px;
  margin-top: 0.8rem;
  color: var(--kd-text);
}

.kn-wx-hero {
  background: linear-gradient(135deg, var(--kd-primary-light) 0%, var(--kd-surface) 100%);
  border: 1px solid var(--kd-border);
  border-radius: 14px;
  padding: 16px 20px;
  margin: 8px 0 14px 0;
  color: var(--kd-text);
}
.kn-wx-hero-temp {
  font-size: 2rem;
  font-weight: 800;
  color: var(--kd-primary);
}
.kn-wx-hero-sub {
  font-size: 0.92rem;
  color: var(--kd-muted);
  margin-top: 2px;
}
.kn-wx-subcard {
  background: var(--kd-surface);
  border: 1px solid var(--kd-border);
  border-radius: 12px;
  padding: 12px 14px;
  text-align: center;
  color: var(--kd-text);
}
.kn-wx-precaution {
  background: var(--kd-surface-amber-soft);
  border: 1px solid var(--kd-amber-border);
  border-left: 4px solid #F9A825;
  border-radius: 10px;
  padding: 12px 16px;
  margin: 8px 0 16px 0;
  color: var(--kd-text);
}
.kn-wx-day {
  border: 1px solid var(--kd-border);
  border-radius: 12px;
  padding: 10px 8px;
  text-align: center;
  min-height: 155px;
  color: var(--kd-text);
}
.kn-wx-day--rain { background: var(--kd-surface-amber); }
.kn-wx-day--clear { background: var(--kd-surface-tint); }
.kn-wx-day-title { font-weight: 700; font-size: 0.86rem; color: var(--kd-primary); }
.kn-wx-day-temp { font-weight: 800; font-size: 0.95rem; color: var(--kd-text); margin: 4px 0; }
.kn-wx-day-meta { font-size: 0.78rem; color: var(--kd-muted); }

.kn-rate-strip {
  background: var(--kd-surface-soft);
  border-left: 4px solid var(--kd-primary-mid);
  padding: 8px 12px;
  border-radius: 8px;
  margin: 8px 0;
  font-size: 0.88rem;
  color: var(--kd-text);
}
.kn-price-primary { font-size: 1.75rem; font-weight: 800; color: var(--kd-primary); }
.kn-price-spot { font-size: 1.3rem; font-weight: 800; color: var(--kd-primary); }
.kn-price-muted { font-size: 1.75rem; font-weight: 700; color: var(--kd-muted); }
.kn-price-blue { font-size: 1.75rem; font-weight: 700; color: var(--kd-blue-text); }
.kn-price-range { font-size: 1.45rem; font-weight: 700; color: var(--kd-muted); }
.kn-phone-link { font-size: 1.15rem; font-weight: 800; color: var(--kd-blue-text); margin-bottom: 8px; }
.kn-verified-pill {
  background: var(--kd-primary-light);
  color: var(--kd-primary);
  border: 1px solid var(--kd-border);
  font-size: 0.75rem;
  font-weight: 700;
  padding: 2px 8px;
  border-radius: 10px;
  margin-left: 6px;
}
.kn-fac-pill {
  background: var(--kd-pill-bg);
  color: var(--kd-pill-text);
  border: 1px solid var(--kd-border);
  font-size: 0.74rem;
  padding: 2px 6px;
  border-radius: 6px;
  margin-right: 5px;
  display: inline-block;
  margin-bottom: 4px;
}
a.kn-maps-link {
  background: var(--kd-surface) !important;
  color: var(--kd-primary) !important;
  text-decoration: none;
  text-align: center;
  padding: 8px 12px;
  border-radius: 10px;
  font-weight: 700;
  font-size: 0.85rem;
  border: 1px solid var(--kd-border) !important;
  display: block;
}
.kn-verdict-box {
  border-radius: 14px;
  padding: 18px 20px;
  margin-top: 14px;
  margin-bottom: 20px;
  color: var(--kd-text);
}
.kn-verdict-box--sell { background: var(--kd-primary-light); border: 2px solid #2E7D32; }
.kn-verdict-box--wait { background: var(--kd-surface-amber); border: 2px solid #F57C00; }
.kn-verdict-box--hold { background: var(--kd-surface-blue); border: 2px solid #1976D2; }
.kn-verdict-title { font-size: 1.15rem; font-weight: 800; color: var(--kd-text); margin-bottom: 6px; }
.kn-verdict-body { font-size: 0.95rem; color: var(--kd-text); line-height: 1.5; font-weight: 500; }
.kn-verdict-target { margin-top: 10px; font-size: 0.85rem; color: var(--kd-muted); }

/* Mobile viewport adjustments */
@media (max-width: 640px) {
  div.st-key-top_bar_en button, div.st-key-top_bar_kn button {
    font-size: 0.78rem !important;
    height: 34px !important;
    min-height: 34px !important;
    padding: 2px 8px !important;
  }
  div.st-key-kd_side_home_pill {
    left: 10px !important;
    bottom: 12px !important;
  }
  div.st-key-kd_side_home_pill a {
    font-size: 0.74rem !important;
    padding: 4px 10px !important;
  }
}
</style>
"""

DARK_CSS = """
<style>
:root {
  --kd-primary: #81C784;
  --kd-primary-mid: #66BB6A;
  --kd-primary-light: #1B3B24;
  --kd-surface: #131E18;
  --kd-bg: #0B120E;
  --kd-border: #284232;
  --kd-text: #EDF6EF;
  --kd-muted: #B6CEBC;
  --kd-surface-soft: #17261E;
  --kd-surface-tint: #192B20;
  --kd-surface-blue: #13283B;
  --kd-surface-amber: #2B2210;
  --kd-surface-amber-soft: #221C10;
  --kd-amber-border: #6D5217;
  --kd-blue-text: #64B5F6;
  --kd-red-text: #EF9A9A;
  --kd-pill-bg: #1E2E24;
  --kd-pill-text: #CFE2D4;
  --kd-track-bg: #263A2E;
  --kd-shadow-sm: 0 2px 10px rgba(0, 0, 0, 0.35);
  --kd-shadow-md: 0 12px 28px -6px rgba(0, 0, 0, 0.55);
}

html, body, [class*="css"], .stApp {
  color-scheme: dark !important;
  color: #EDF6EF !important;
}

.stApp {
  background:
    radial-gradient(circle at 12% 0%, rgba(46, 125, 50, 0.16) 0%, transparent 44%),
    radial-gradient(circle at 90% 18%, rgba(21, 101, 192, 0.1) 0%, transparent 38%),
    #0B120E !important;
}

header[data-testid="stHeader"] {
  background: rgba(11, 18, 14, 0.88) !important;
  color: #EDF6EF !important;
}
header[data-testid="stHeader"] svg {
  fill: #EDF6EF !important;
  color: #EDF6EF !important;
}

h1, h2, h3, h4, h5, h6,
[data-testid="stMarkdownContainer"],
[data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] li,
[data-testid="stText"] {
  color: #EDF6EF;
}
[data-testid="stMarkdownContainer"] a:not(.kn-maps-link) {
  color: #64B5F6 !important;
}
[data-testid="stWidgetLabel"], [data-testid="stWidgetLabel"] *,
[data-testid="stCheckbox"] label, [data-testid="stCheckbox"] label *,
[data-testid="stRadio"] label, [data-testid="stRadio"] label *,
[data-testid="stToggle"] label, [data-testid="stToggle"] label * {
  color: #EDF6EF !important;
}
small, .stCaption, [data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] * {
  color: #B6CEBC !important;
}

/* Heroes & Footer */
.kd-hero, .kn-hero-unified, .kn-brand-banner {
  border: 1px solid rgba(165, 214, 167, 0.24) !important;
  box-shadow: 0 14px 34px -10px rgba(0, 0, 0, 0.72) !important;
  color: #FFFFFF !important;
}
.kd-hero *, .kn-hero-unified *, .kn-brand-banner *, .kn-footer * {
  color: #FFFFFF !important;
}
.kd-hero .kn-hero-eyebrow, .kn-hero-unified .kn-hero-eyebrow {
  color: #E2F4E5 !important;
}
.kn-hero-unified, .kn-brand-banner {
  background: linear-gradient(125deg, #071E0C 0%, #103A17 48%, #0C3554 100%) !important;
}
.kd-hero--water   { background: linear-gradient(135deg, #041E32 0%, #014F86 55%, #006D77 100%) !important; }
.kd-hero--market  { background: linear-gradient(135deg, #082914 0%, #14532D 52%, #92400E 100%) !important; }
.kd-hero--crop    { background: linear-gradient(135deg, #072A14 0%, #14532D 55%, #3F6212 100%) !important; }
.kd-hero--weed    { background: linear-gradient(135deg, #042920 0%, #065F46 55%, #0F766E 100%) !important; }
.kd-hero--doctor  { background: linear-gradient(135deg, #082B36 0%, #0F4C5C 55%, #166534 100%) !important; }
.kd-hero--spray   { background: linear-gradient(135deg, #1E1054 0%, #3B1F8E 55%, #6B21A8 100%) !important; }
.kd-hero--planner { background: linear-gradient(135deg, #431407 0%, #9A3412 55%, #B45309 100%) !important; }
.kd-hero--weather { background: linear-gradient(135deg, #081229 0%, #1E3A8A 55%, #0369A1 100%) !important; }
.kd-hero--schemes { background: linear-gradient(135deg, #0F204D 0%, #1D4ED8 55%, #0E7490 100%) !important; }
.kd-hero--guide   { background: linear-gradient(135deg, #0A2E2B 0%, #115E59 55%, #166534 100%) !important; }

.kn-footer {
  background: linear-gradient(135deg, #071E0C 0%, #103A17 100%) !important;
  border: 1px solid #23492A !important;
  color: #D7ECD9 !important;
}

/* Cards, Containers, Metrics, Expanders */
div[data-testid="stVerticalBlockBorderWrapper"] > div,
.kd-card, .kd-stat, .kd-step, .kn-weather-ribbon, .kn-safety-card,
div[data-testid="stMetric"], details[data-testid="stExpander"] {
  background-color: #131E18 !important;
  border-color: #23372A !important;
  color: #EAF4EC !important;
  box-shadow: var(--kd-shadow-sm) !important;
}
div[data-testid="stVerticalBlockBorderWrapper"] > div:hover {
  border-color: #43A047 !important;
  box-shadow: var(--kd-shadow-md) !important;
}
.kd-card h4, .kd-stat b, div[data-testid="stMetricValue"] {
  color: #81C784 !important;
}
.kd-stat:nth-child(2) b, div[data-testid="stHorizontalBlock"] > div:nth-child(2) div[data-testid="stMetricValue"] {
  color: #4FC3F7 !important;
}
.kd-stat:nth-child(3) b, div[data-testid="stHorizontalBlock"] > div:nth-child(3) div[data-testid="stMetricValue"] {
  color: #FFB74D !important;
}
div[data-testid="stHorizontalBlock"] > div:nth-child(4) div[data-testid="stMetricValue"] {
  color: #B39DDB !important;
}
.kd-stat span, div[data-testid="stMetricLabel"] * {
  color: #A4BEAA !important;
}
.kd-warn {
  background: #2A220F !important;
  border-left-color: #FBC02D !important;
  color: #FFF3CD !important;
}
.kd-stop {
  background: #2C1215 !important;
  border-left-color: #EF5350 !important;
  color: #FFCDD2 !important;
}

/* Sidebar */
[data-testid="stSidebar"] {
  background: linear-gradient(180deg, #0F1813 0%, #0B120E 100%) !important;
  border-right: 1px solid #1F3025 !important;
}
[data-testid="stSidebar"] * {
  color: #DCEFE0;
}
[data-testid="stSidebarNavLink"][aria-current="page"] {
  background: #1B3B24 !important;
  color: #A5D6A7 !important;
  border-left: 4px solid #66BB6A !important;
}
[data-testid="stSidebarNavLink"]:hover {
  background: #182C1F !important;
}
div[data-testid="stSidebar"] div[role="radiogroup"] {
  background: #131E18 !important;
  border-color: #263D2E !important;
}
div[data-testid="stSidebar"] div[role="radiogroup"] > label p {
  color: #A5D6A7 !important;
}

/* Pill Tabs */
div[data-baseweb="tab-list"] {
  background: #101A14 !important;
  border-color: #23372A !important;
}
button[data-baseweb="tab"] {
  color: #A4BEAA !important;
}
button[data-baseweb="tab"][aria-selected="true"] {
  background: #1B3B24 !important;
  color: #FFFFFF !important;
}

/* Buttons, Links, Side Home Pill */
.stButton > button, .stDownloadButton > button, [data-testid="stLinkButton"] > a,
[data-testid="stPageLink-NavLink"] {
  background-color: #18261E !important;
  border-color: #2B4233 !important;
  color: #E2F2E4 !important;
}
.stButton > button:hover, .stDownloadButton > button:hover,
[data-testid="stLinkButton"] > a:hover, [data-testid="stPageLink-NavLink"]:hover {
  background-color: #203628 !important;
  border-color: #66BB6A !important;
  color: #FFFFFF !important;
}
.stButton > button[kind="primary"] {
  background: linear-gradient(135deg, #2E7D32 0%, #43A047 100%) !important;
  border-color: #43A047 !important;
  color: #FFFFFF !important;
}
div.st-key-top_bar_en button[kind="secondary"], div.st-key-top_bar_kn button[kind="secondary"],
div.st-key-theme_toggle_top button {
  background: #18261E !important;
  border: 1.5px solid #2B4233 !important;
  color: #DCEFE0 !important;
}
div.st-key-top_bar_en button[kind="secondary"]:hover, div.st-key-top_bar_kn button[kind="secondary"]:hover,
div.st-key-theme_toggle_top button:hover {
  background: #203628 !important;
  border-color: #66BB6A !important;
  color: #FFFFFF !important;
}
div.st-key-kd_side_home_pill a {
  background: rgba(19, 30, 24, 0.92) !important;
  color: #A5D6A7 !important;
  border-color: #2E5238 !important;
}
div.st-key-kd_side_home_pill a:hover {
  background: #1B3B24 !important;
  border-color: #66BB6A !important;
  color: #FFFFFF !important;
}

/* Inputs, Selects, Steppers, Uploader, Expanders, Popovers, Alerts, DataFrames */
div[data-baseweb="select"] > div,
div[data-baseweb="input"] > div,
textarea, input {
  background-color: #18261E !important;
  border-color: #2B4233 !important;
  color: #EDF6EF !important;
}
div[data-baseweb="select"] *,
div[data-baseweb="input"] input {
  color: #EDF6EF !important;
}
div[data-baseweb="select"] svg, [data-testid="stSelectbox"] svg {
  fill: #B6CEBC !important;
  color: #B6CEBC !important;
}
div[data-baseweb="tag"] {
  background-color: #1E3D28 !important;
  color: #EDF6EF !important;
  border: 1px solid #356343 !important;
}
input::placeholder, textarea::placeholder {
  color: #8FA895 !important;
  opacity: 1 !important;
}
[data-testid="stNumberInput"] button,
button[data-testid="stNumberInputStepDown"],
button[data-testid="stNumberInputStepUp"] {
  background-color: #1D3125 !important;
  color: #EDF6EF !important;
  border-color: #2E4A39 !important;
}
[data-testid="stNumberInput"] button svg {
  fill: #EDF6EF !important;
  color: #EDF6EF !important;
}
[data-testid="stFileUploader"] section,
[data-testid="stFileUploaderDropzone"] {
  background-color: #15231B !important;
  border-color: #2E5238 !important;
  color: #EDF6EF !important;
}
[data-testid="stFileUploaderDropzone"] * {
  color: #DCEFE0 !important;
}
[data-testid="stFileUploaderDropzone"] button {
  background-color: #1F3929 !important;
  color: #FFFFFF !important;
  border-color: #43A047 !important;
}
details[data-testid="stExpander"] summary,
details[data-testid="stExpander"] summary * {
  color: #EDF6EF !important;
  fill: #B6CEBC !important;
}
[data-testid="stTable"] table,
[data-testid="stTable"] th,
[data-testid="stTable"] td {
  background-color: #131E18 !important;
  color: #EDF6EF !important;
  border-color: #284232 !important;
}
[data-testid="stTable"] th {
  background-color: #1A2B21 !important;
  color: #81C784 !important;
}
div[data-baseweb="popover"], ul[role="listbox"], li[role="option"] {
  background-color: #16221B !important;
  color: #EDF6EF !important;
}
li[role="option"]:hover {
  background-color: #203628 !important;
}
[data-testid="stAlert"] {
  background-color: #15221B !important;
  border-color: #284232 !important;
  color: #EDF6EF !important;
}
[data-testid="stAlert"] * {
  color: #EDF6EF !important;
}
div[data-testid="stDataFrame"] {
  border-color: #23372A !important;
}
code {
  background-color: #1A2B21 !important;
  color: #A5D6A7 !important;
}
</style>
"""

BADGE_COLOURS = {
    "disease": "#C62828", "pest": "#E65100", "weed": "#6A1B9A",
    "nutrient_deficiency": "#1565C0", "abiotic_stress": "#00838F", "healthy": "#2E7D32",
    "unclear": "#616161", "high": "#2E7D32", "medium": "#B8860B", "low": "#C62828",
}


def current_theme() -> str:
    """Return active visual theme ('light' or 'dark')."""
    if st.session_state.get("theme_mode") in ("light", "dark"):
        return st.session_state["theme_mode"]
    try:
        qp = st.query_params.get("theme")
        if qp in ("light", "dark"):
            st.session_state["theme_mode"] = qp
            return qp
    except Exception:
        pass
    return "light"


def set_theme(mode: str):
    """Set visual theme ('light' or 'dark') cleanly via callback."""
    target = "dark" if mode == "dark" else "light"
    st.session_state["theme_mode"] = target
    st.session_state["theme_radio"] = target
    try:
        st.query_params["theme"] = target
    except Exception:
        pass


def toggle_theme():
    """Toggle between Day (light) and Night (dark) mode."""
    set_theme("light" if current_theme() == "dark" else "dark")


def inject_css():
    st.markdown(CSS, unsafe_allow_html=True)
    if current_theme() == "dark":
        st.markdown(DARK_CSS, unsafe_allow_html=True)


HERO_TOPIC_CLASS = {
    "💧": "kd-hero--water",
    "📈": "kd-hero--market",
    "🌱": "kd-hero--crop",
    "🌿": "kd-hero--weed",
    "🩺": "kd-hero--doctor",
    "💊": "kd-hero--spray",
    "🗓️": "kd-hero--planner",
    "⛈️": "kd-hero--weather",
    "📋": "kd-hero--schemes",
    "📖": "kd-hero--guide",
    "ℹ️": "kd-hero--guide",
}


def hero(title, subtitle="", icon=""):
    inject_css()
    topic_cls = HERO_TOPIC_CLASS.get(icon, "")
    orb_html = f'<div class="kd-hero-orb" aria-hidden="true">{escape(icon)}</div>' if icon else ""
    st.markdown(
        f'<div class="kd-hero {topic_cls}">'
        f'<div class="kd-hero-text"><h1>{escape(icon)} {escape(title)}</h1><p>{escape(subtitle)}</p></div>'
        f'{orb_html}'
        f'</div>',
        unsafe_allow_html=True,
    )


def badge(text, kind):
    colour = BADGE_COLOURS.get(kind, "#616161")
    return f'<span class="kd-badge" style="background:{colour}">{escape(text)}</span>'


def steps_row(steps):
    cells = "".join(f'<div class="kd-step"><b>{escape(icon)}</b>{escape(label)}</div>' for icon, label in steps)
    st.markdown(f'<div class="kd-steps">{cells}</div>', unsafe_allow_html=True)


def feedback_box():
    """Feedback link on every page. Set FEEDBACK_URL in Secrets to use a form; otherwise it opens an email."""
    import os
    from urllib.parse import quote

    from i18n import t
    try:
        url = st.secrets.get("FEEDBACK_URL")
    except Exception:
        url = None
    url = url or os.environ.get("FEEDBACK_URL")
    if not url:
        body = "Page I used:\nWhat was wrong or missing:\nI am a (farmer / agriculture officer / student):\n"
        url = "mailto:abhishekhitabutti@gmail.com?subject=" + quote("KrushiNudi feedback") + "&body=" + quote(body)
    with st.container(border=True):
        st.markdown("**" + t("Feedback") + "**")
        st.write(t("Something wrong or missing? Tell us. Farmers and agriculture officers: your feedback makes this app safer."))
        st.markdown(f"[{t('Send feedback')}]({url})")


def stat_row(items):
    cells = "".join(f'<div class="kd-stat"><b>{escape(str(v))}</b><span>{escape(l)}</span></div>' for v, l in items)
    st.markdown(f'<div class="kd-stats">{cells}</div>', unsafe_allow_html=True)


def page_link(path, label, icon=""):
    """A link to another page. Falls back to plain text when the page is not registered (for example in tests)."""
    try:
        st.page_link(path, label=label, icon=icon or None)
    except Exception:
        st.markdown(f"{icon} {label}")


def note(text, kind="warn"):
    st.markdown(f'<div class="kd-{kind}">{escape(text)}</div>', unsafe_allow_html=True)
