"""Shared look and feel for KrushiNudi pages."""
from html import escape

import streamlit as st

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@600;700;800&family=Noto+Sans:wght@400;500;600;700&family=Noto+Sans+Kannada:wght@400;500;600;700&display=swap');

:root {
  /* Requested KrushiNudi Design Tokens */
  --leaf-green: #2E7D32;
  --fresh-lime: #7CB342;
  --sun-gold: #F9A825;
  --soil-brown: #6D4C41;
  --sky-blue: #29B6F6;
  --cream: #FFF8E1;
  --alert-red: #E53935;
  --ink: #1B1B1B;
  --white: #FFFFFF;

  /* Semantic Aliases — Color-Wheel Complementary WCAG AA/AAA High-Contrast Tokens */
  --kd-primary: #1B5E20;
  --kd-primary-mid: #2E7D32;
  --kd-primary-light: #E8F5E9;
  --kd-surface: var(--white);
  --kd-bg: #FFF8E1;
  --kd-border: #D7CCC8;
  --kd-text: var(--ink);
  --kd-muted: #4E342E;
  --kd-surface-soft: #FAFBF8;
  --kd-surface-tint: #F1F8E9;
  --kd-surface-blue: #E0F2FE;
  --kd-surface-amber: #FEF3C7;
  --kd-surface-amber-soft: #FFFDF7;
  --kd-amber-border: #D97706;
  --kd-blue-text: #0C4A6E;
  --kd-red-text: #B71C1C;
  --kd-pill-bg: #EFEBE9;
  --kd-pill-text: #1B1B1B;
  --kd-track-bg: #E0E0E0;
  --kd-shadow-sm: 0 2px 8px rgba(27, 27, 27, 0.06);
  --kd-shadow-md: 0 10px 26px -6px rgba(27, 94, 32, 0.16);
}

html, body, [class*="css"] {
  font-family: 'Noto Sans', 'Noto Sans Kannada', 'Nirmala UI', Arial, sans-serif !important;
  color: var(--ink);
  line-height: 1.6;
}

h1, h2, h3, .kn-hero-title, .kd-hero h1 {
  font-family: 'Poppins', 'Noto Sans Kannada', Arial, sans-serif !important;
  font-weight: 700 !important;
}

.stMarkdown p, .stMarkdown li, [data-testid="stText"] {
  font-size: 1.05rem;
  line-height: 1.6;
}

@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
  }
  .kn-tile,
  div.st-key-kn_home_tiles [data-testid="stHorizontalBlock"] > div {
    opacity: 1 !important;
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
    radial-gradient(circle at 12% 0%, rgba(124, 179, 66, 0.10) 0%, transparent 42%),
    radial-gradient(circle at 88% 8%, rgba(41, 182, 246, 0.09) 0%, transparent 38%),
    var(--cream) !important;
}

.block-container {
  padding-top: 1.15rem !important;
  padding-bottom: 3rem !important;
  max-width: 1020px !important;
}

.kd-hero {
  background: linear-gradient(125deg, #14532D 0%, #1B5E20 48%, #0C4A6E 100%);
  background-size: 160% 160%;
  animation: kdFadeSlideUp 0.45s cubic-bezier(0.16, 1, 0.3, 1), kdGradientFlow 12s ease infinite;
  color: var(--white);
  padding: 1.5rem 1.75rem;
  border-radius: 16px;
  margin-bottom: 1.25rem;
  border: 1px solid rgba(255, 255, 255, 0.24);
  box-shadow: 0 12px 28px -10px rgba(27, 27, 27, 0.28);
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

/* Topic-Matched Deep Complementary Hero Gradients (>=7:1 White Text Contrast) */
.kd-hero--water   { background: linear-gradient(135deg, #082F49 0%, #0C4A6E 52%, #075985 100%); border-bottom: 4px solid #F9A825 !important; box-shadow: 0 14px 34px -10px rgba(12, 74, 110, 0.42); }
.kd-hero--market  { background: linear-gradient(135deg, #14532D 0%, #166534 48%, #78350F 100%); border-bottom: 4px solid #38BDF8 !important; box-shadow: 0 14px 34px -10px rgba(20, 83, 45, 0.40); }
.kd-hero--crop    { background: linear-gradient(135deg, #14532D 0%, #1B5E20 52%, #365314 100%); border-bottom: 4px solid #FBBF24 !important; box-shadow: 0 14px 34px -10px rgba(27, 94, 32, 0.40); }
.kd-hero--weed    { background: linear-gradient(135deg, #064E3B 0%, #115E59 52%, #14532D 100%); border-bottom: 4px solid #FDBA74 !important; box-shadow: 0 14px 34px -10px rgba(17, 94, 89, 0.40); }
.kd-hero--doctor  { background: linear-gradient(135deg, #0F4C5C 0%, #115E59 52%, #1B5E20 100%); border-bottom: 4px solid #FDE047 !important; box-shadow: 0 14px 34px -10px rgba(15, 76, 92, 0.40); }
.kd-hero--spray   { background: linear-gradient(135deg, #2E1065 0%, #4C1D95 52%, #6B21A8 100%); border-bottom: 4px solid #BEF264 !important; box-shadow: 0 14px 34px -10px rgba(76, 29, 149, 0.42); }
.kd-hero--planner { background: linear-gradient(135deg, #7C2D12 0%, #9A3412 52%, #78350F 100%); border-bottom: 4px solid #7DD3FC !important; box-shadow: 0 14px 34px -10px rgba(124, 45, 18, 0.40); }
.kd-hero--weather { background: linear-gradient(135deg, #0F172A 0%, #1E3A8A 52%, #0C4A6E 100%); border-bottom: 4px solid #FCD34D !important; box-shadow: 0 14px 34px -10px rgba(30, 58, 138, 0.42); }
.kd-hero--schemes { background: linear-gradient(135deg, #1E3A8A 0%, #1D4ED8 52%, #0F766E 100%); border-bottom: 4px solid #FDBA74 !important; box-shadow: 0 14px 34px -10px rgba(29, 78, 216, 0.40); }
.kd-hero--guide   { background: linear-gradient(135deg, #134E4A 0%, #0F766E 52%, #1B5E20 100%); border-bottom: 4px solid #FDE68A !important; box-shadow: 0 14px 34px -10px rgba(15, 118, 110, 0.38); }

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

/* --- Unified Hero Section (Deep Forest ↔ Sapphire Blue with Warm Amber-Cream Complement) --- */
.kn-hero-unified {
  background: linear-gradient(125deg, #14532D 0%, #1B5E20 48%, #0C4A6E 100%);
  background-size: 200% 200%;
  animation: kdFadeSlideUp 0.45s cubic-bezier(0.16, 1, 0.3, 1), kdGradientFlow 14s ease infinite;
  border-radius: 16px;
  padding: 24px 26px;
  color: var(--white);
  border: 1px solid rgba(255, 255, 255, 0.24);
  border-bottom: 4px solid #F9A825;
  box-shadow: 0 14px 30px -10px rgba(27, 27, 27, 0.32);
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
  font-size: 0.92rem;
  font-weight: 700;
  color: #FEF3C7;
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

/* --- Hide Cloud Deploy Badges & Status Watermarks Without Blocking Sidebar Controls --- */
header[data-testid="stHeader"] {
  background: transparent !important;
}

[data-testid="stSidebarCollapsedControl"],
[data-testid="stExpandSidebarButton"],
[data-testid="stSidebarCollapseButton"] {
  display: inline-flex !important;
  visibility: visible !important;
  opacity: 1 !important;
  pointer-events: auto !important;
  z-index: 99999 !important;
}

#GithubIcon,
header a[href*="github.com"],
header a[href*="github"],
[data-testid="stToolbar"],
[data-testid="stToolbarActions"],
[data-testid="stHeaderActions"],
[data-testid="stHeaderActionElements"],
[data-testid="stDecoration"],
[data-testid="stStatusWidget"],
.stAppDeployButton,
.stDeployButton,
button[title="Fork this app"],
button[title="Star this app"],
button[title="Share this app"],
button[title="View source code"],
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

/* Buttons & Primary Actions (Minimum 48px height, 12px radius, high contrast) */
.stButton > button, .stDownloadButton > button, [data-testid="stLinkButton"] > a {
  border-radius: 12px !important;
  min-height: 48px !important;
  font-weight: 700 !important;
  font-size: 1rem !important;
  background-color: var(--white) !important;
  color: var(--leaf-green) !important;
  border: 2px solid var(--leaf-green) !important;
  box-shadow: 0 2px 6px rgba(46, 125, 50, 0.08) !important;
  transition: transform 0.2s ease, box-shadow 0.2s ease, background-color 0.2s ease !important;
}
.stButton > button[kind="primary"] {
  background: var(--leaf-green) !important;
  color: var(--white) !important;
  border: 2px solid var(--leaf-green) !important;
  box-shadow: 0 4px 12px rgba(46, 125, 50, 0.25) !important;
}
.stButton > button:hover, .stDownloadButton > button:hover, [data-testid="stLinkButton"] > a:hover {
  border-color: #1B5E20 !important;
  background-color: #E8F5E9 !important;
  color: #1B5E20 !important;
  transform: translateY(-2px) !important;
  box-shadow: 0 6px 14px rgba(46, 125, 50, 0.16) !important;
}
.stButton > button[kind="primary"]:hover {
  background: #1B5E20 !important;
  border-color: #1B5E20 !important;
  color: var(--white) !important;
}
.kn-danger-btn > button {
  background: var(--alert-red) !important;
  color: var(--white) !important;
  border-color: var(--alert-red) !important;
}
div[data-testid="stVerticalBlockBorderWrapper"] > div {
  border-radius: 16px !important;
  padding: 20px !important;
  border-color: var(--kd-border) !important;
  background-color: var(--white) !important;
  box-shadow: var(--kd-shadow-sm) !important;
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

/* =====================================================================
   PART 4 & 5: 6-Tile Home Grid, Scrollable Tables & Purposeful Motion A1-A10
   ===================================================================== */
.kn-welcome-card {
  background: var(--kd-surface);
  border: 1px solid var(--kd-border);
  border-left: 6px solid var(--leaf-green);
  border-radius: 16px;
  padding: 20px;
  margin-bottom: 18px;
  box-shadow: var(--kd-shadow-sm);
  color: var(--kd-text);
}
.kn-welcome-card h3 {
  margin: 0 0 4px 0 !important;
  color: var(--kd-primary) !important;
  font-size: 1.35rem !important;
}

.kn-grid-6,
div.st-key-kn_home_tiles [data-testid="stHorizontalBlock"] {
  display: grid !important;
  grid-template-columns: repeat(3, minmax(0, 1fr)) !important;
  gap: 16px !important;
  margin: 12px 0 20px 0 !important;
  align-items: stretch !important;
}
div.st-key-kn_home_tiles [data-testid="stHorizontalBlock"] > div {
  width: 100% !important;
  min-width: 0 !important;
  flex: unset !important;
  opacity: 0;
  animation: kdFadeSlideUp 380ms cubic-bezier(0.16, 1, 0.3, 1) forwards;
}
div.st-key-kn_home_tiles [data-testid="stHorizontalBlock"] > div:nth-child(1) { animation-delay: 0ms; }
div.st-key-kn_home_tiles [data-testid="stHorizontalBlock"] > div:nth-child(2) { animation-delay: 70ms; }
div.st-key-kn_home_tiles [data-testid="stHorizontalBlock"] > div:nth-child(3) { animation-delay: 140ms; }
div.st-key-kn_home_tiles [data-testid="stHorizontalBlock"] > div:nth-child(4) { animation-delay: 210ms; }
div.st-key-kn_home_tiles [data-testid="stHorizontalBlock"] > div:nth-child(5) { animation-delay: 280ms; }
div.st-key-kn_home_tiles [data-testid="stHorizontalBlock"] > div:nth-child(6) { animation-delay: 350ms; }
div.st-key-kn_home_tiles [data-testid="stHorizontalBlock"] > div:nth-child(7) { animation-delay: 420ms; }
div.st-key-kn_home_tiles [data-testid="stHorizontalBlock"] > div:nth-child(8) { animation-delay: 490ms; }
div.st-key-kn_home_tiles [data-testid="stHorizontalBlock"] > div:nth-child(9) { animation-delay: 540ms; }
div.st-key-kn_home_tiles [data-testid="stHorizontalBlock"] > div:nth-child(10) { animation-delay: 580ms; }
div.st-key-kn_home_tiles div[data-testid="stVerticalBlockBorderWrapper"] > div {
  height: 100% !important;
  display: flex !important;
  flex-direction: column !important;
  justify-content: space-between !important;
  transition: transform 200ms ease, box-shadow 200ms ease !important;
}
div.st-key-kn_home_tiles div[data-testid="stVerticalBlockBorderWrapper"] > div:hover,
div.st-key-kn_home_tiles div[data-testid="stVerticalBlockBorderWrapper"] > div:focus-within {
  transform: scale(1.03) !important;
  box-shadow: var(--kd-shadow-md) !important;
}
@media (max-width: 960px) {
  .kn-grid-6,
  div.st-key-kn_home_tiles [data-testid="stHorizontalBlock"] {
    grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
  }
}
@media (max-width: 640px) {
  .kn-grid-6,
  div.st-key-kn_home_tiles [data-testid="stHorizontalBlock"] {
    grid-template-columns: 1fr !important;
  }
}

.kn-tile {
  background: var(--kd-surface);
  border: 1px solid var(--kd-border);
  border-radius: 16px;
  padding: 20px;
  box-shadow: var(--kd-shadow-sm);
  color: var(--kd-text);
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  transition: transform 200ms ease, box-shadow 200ms ease;
  opacity: 0;
  animation: kdFadeSlideUp 380ms cubic-bezier(0.16, 1, 0.3, 1) forwards;
}
/* A1 staggered 70ms tile reveal */
.kn-tile:nth-child(1) { animation-delay: 0ms; }
.kn-tile:nth-child(2) { animation-delay: 70ms; }
.kn-tile:nth-child(3) { animation-delay: 140ms; }
.kn-tile:nth-child(4) { animation-delay: 210ms; }
.kn-tile:nth-child(5) { animation-delay: 280ms; }
.kn-tile:nth-child(6) { animation-delay: 350ms; }
/* A2 hover / tap lift (200ms, scale 1.03) */
.kn-tile:hover, .kn-tile:focus-within, .kn-tile:active {
  transform: scale(1.03) !important;
  box-shadow: var(--kd-shadow-md) !important;
}
.kn-tile--sky   { border-top: 6px solid var(--sky-blue); }
.kn-tile--leaf  { border-top: 6px solid var(--leaf-green); }
.kn-tile--gold  { border-top: 6px solid var(--sun-gold); }
.kn-tile--lime  { border-top: 6px solid var(--fresh-lime); }
.kn-tile--brown { border-top: 6px solid var(--soil-brown); }

.kn-tile-icon {
  font-size: 2.2rem;
  line-height: 1;
  margin-bottom: 10px;
}
.kn-tile-title-en {
  font-family: 'Poppins', Arial, sans-serif;
  font-size: 1.18rem;
  font-weight: 700;
  color: var(--kd-primary);
  margin: 0;
}
.kn-tile-title-kn {
  font-family: 'Noto Sans Kannada', 'Nirmala UI', sans-serif;
  font-size: 1.02rem;
  font-weight: 700;
  color: var(--kd-text);
  margin: 2px 0 8px 0;
}
.kn-tile-desc {
  font-size: 0.96rem;
  color: var(--kd-muted);
  line-height: 1.5;
  margin: 0;
}

/* Scrollable, zebra-striped responsive tables */
.kn-table-wrap {
  width: 100%;
  overflow-x: auto;
  -webkit-overflow-scrolling: touch;
  border-radius: 12px;
  border: 1px solid var(--kd-border);
  margin: 10px 0;
}
.kn-table-wrap table, [data-testid="stTable"] table {
  width: 100%;
  border-collapse: collapse;
}
.kn-table-wrap tr:nth-child(even) td,
[data-testid="stTable"] tbody tr:nth-child(even) {
  background-color: var(--kd-surface-soft) !important;
}
[data-testid="stDataFrame"] {
  overflow-x: auto !important;
}

/* A3: Crop Doctor scanning overlay animation */
@keyframes knScanMove {
  0%, 100% { top: 8%; }
  50% { top: 86%; }
}
@keyframes knLeafPulse {
  0%, 100% { transform: scale(1); opacity: 1; }
  50% { transform: scale(1.16); opacity: 0.78; }
}
.kn-scan-box {
  position: relative;
  display: inline-block;
  border: 3px solid var(--leaf-green);
  border-radius: 16px;
  padding: 16px 22px;
  background: var(--kd-surface);
  overflow: hidden;
  text-align: center;
  margin: 10px 0;
  width: 100%;
}
.kn-scan-line {
  position: absolute;
  left: 0;
  width: 100%;
  height: 4px;
  background: linear-gradient(90deg, transparent, var(--leaf-green), var(--fresh-lime), transparent);
  box-shadow: 0 0 10px var(--fresh-lime);
  animation: knScanMove 1.4s ease-in-out infinite;
}
.kn-scan-leaf {
  display: inline-block;
  font-size: 2rem;
  animation: knLeafPulse 1.1s ease-in-out infinite;
}

/* A4: Severe weather 3-pulse border, steady amber badge & floating forecast icons */
@keyframes knSeverePulse {
  0%, 100% { box-shadow: 0 0 0 0 rgba(229, 57, 53, 0.55); border-color: var(--alert-red); }
  50% { box-shadow: 0 0 0 8px rgba(229, 57, 53, 0.0); border-color: #B71C1C; }
}
.kn-severe-alert {
  background: #FFEBEE;
  color: #1B1B1B;
  border: 3px solid var(--alert-red);
  border-radius: 14px;
  padding: 14px 18px;
  font-weight: 700;
  animation: knSeverePulse 1.5s ease-in-out 3;
  margin: 10px 0;
}
.kn-amber-badge {
  display: inline-block;
  background: var(--sun-gold);
  color: var(--ink) !important;
  font-weight: 700;
  font-size: 0.85rem;
  padding: 4px 10px;
  border-radius: 999px;
}
.kn-wx-float {
  display: inline-block;
  animation: kdFloat 3s ease-in-out infinite;
}

/* A5: Circular water gauge drop animation (1s fill) */
@keyframes knGaugeFill {
  from { stroke-dashoffset: 283; }
}
.kn-water-circle {
  animation: knGaugeFill 1s ease-out forwards;
}

/* A6: Mandi directional badges (arrow + explicit word) */
.kn-trend-up {
  display: inline-block;
  background: #E8F5E9;
  color: #1B5E20;
  border: 1px solid #2E7D32;
  padding: 2px 8px;
  border-radius: 999px;
  font-weight: 700;
  font-size: 0.82rem;
}
.kn-trend-down {
  display: inline-block;
  background: #FFEBEE;
  color: #B71C1C;
  border: 1px solid #E53935;
  padding: 2px 8px;
  border-radius: 999px;
  font-weight: 700;
  font-size: 0.82rem;
}

/* A7: Season Planner progressive timeline steps */
.kn-timeline-step {
  border-left: 4px solid var(--fresh-lime);
  padding-left: 14px;
  margin-bottom: 12px;
  animation: kdFadeSlideUp 450ms ease-out both;
}

/* A8: Self-drawing green check SVG + CSS confetti burst (400ms, no sound) */
@keyframes knCheckDraw {
  from { stroke-dashoffset: 36; }
  to { stroke-dashoffset: 0; }
}
@keyframes knConfettiPop {
  0% { transform: scale(0.3); opacity: 1; }
  100% { transform: translate(var(--dx, 18px), var(--dy, -18px)) scale(1); opacity: 0; }
}
.kn-check-wrap {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  position: relative;
  font-weight: 700;
  color: var(--kd-primary);
}
.kn-check-path {
  stroke-dasharray: 36;
  stroke-dashoffset: 0;
  animation: knCheckDraw 400ms ease-out forwards;
}
.kn-confetti-dot {
  position: absolute;
  width: 7px;
  height: 7px;
  border-radius: 50%;
  animation: knConfettiPop 550ms ease-out forwards;
}

/* A9: Input error sideways shake (2x in 300ms) */
@keyframes knErrorShake {
  0%, 100% { transform: translateX(0); }
  25% { transform: translateX(-6px); }
  50% { transform: translateX(6px); }
  75% { transform: translateX(-4px); }
}
.kn-error-shake {
  border: 2px solid var(--alert-red) !important;
  border-radius: 12px;
  padding: 12px 16px;
  background: #FFEBEE;
  color: #1B1B1B;
  animation: knErrorShake 300ms ease-in-out 1;
}

/* A10: Pulsing leaf-green loader circle on Streamlit spinner */
@keyframes knGrowPulse {
  0%, 100% { transform: scale(0.95); opacity: 0.75; }
  50% { transform: scale(1.1); opacity: 1; }
}
[data-testid="stSpinner"] i, .kn-loader-sprout {
  border-color: var(--leaf-green) transparent var(--fresh-lime) transparent !important;
  animation: knGrowPulse 0.9s ease-in-out infinite;
}

/* Universal Copyright Footer */
.kn-global-footer {
  margin-top: 24px;
  padding: 16px 20px;
  border-radius: 16px;
  background: var(--kd-surface);
  border: 1px solid var(--kd-border);
  text-align: center;
  color: var(--kd-muted);
  font-size: 0.92rem;
  font-weight: 600;
}

/* Mobile viewport adjustments (18px minimum body text, readable headings, clean buttons) */
@media (max-width: 640px) {
  html, body, .stMarkdown p, .stMarkdown li, [data-testid="stText"] {
    font-size: 18px !important;
    line-height: 1.6 !important;
  }
  h1, .kn-hero-title, .kd-hero h1 {
    font-size: 28px !important;
  }
  h2 { font-size: 24px !important; }
  div.st-key-top_bar_en button, div.st-key-top_bar_kn button {
    font-size: 0.85rem !important;
    height: 40px !important;
    min-height: 40px !important;
    padding: 4px 10px !important;
  }
  div.st-key-kd_side_home_pill {
    left: 10px !important;
    bottom: 12px !important;
  }
  div.st-key-kd_side_home_pill a {
    font-size: 0.82rem !important;
    padding: 6px 12px !important;
  }
}
</style>
"""

DARK_CSS = """
<style>
:root {
  --kd-primary: #86EFAC;
  --kd-primary-mid: #4ADE80;
  --kd-primary-light: #163320;
  --kd-surface: #131E18;
  --kd-bg: #0B120E;
  --kd-border: #2B4535;
  --kd-text: #F0FDF4;
  --kd-muted: #CBE4D1;
  --kd-surface-soft: #17261E;
  --kd-surface-tint: #192B20;
  --kd-surface-blue: #0C2D48;
  --kd-surface-amber: #2E2208;
  --kd-surface-amber-soft: #241C09;
  --kd-amber-border: #FBBF24;
  --kd-blue-text: #7DD3FC;
  --kd-red-text: #FCA5A5;
  --kd-pill-bg: #1E2E24;
  --kd-pill-text: #E2F4E5;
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
[data-testid="stHeadingWithActionElements"] * {
  color: #86EFAC !important;
}
[data-testid="stMarkdownContainer"],
[data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] li,
[data-testid="stMarkdownContainer"] strong,
[data-testid="stMarkdownContainer"] b,
[data-testid="stMarkdownContainer"] em,
[data-testid="stText"] {
  color: #F0FDF4 !important;
}
.kn-tile-title-en {
  color: #86EFAC !important;
}
.kn-tile-title-kn {
  color: #FDE68A !important;
}
.kn-tile-desc,
.kn-global-footer {
  color: #CBE4D1 !important;
}
.kn-welcome-card h3 {
  color: #86EFAC !important;
}
.kn-welcome-card p {
  color: #F0FDF4 !important;
}
[data-testid="stMarkdownContainer"] a:not(.kn-maps-link):not([data-testid="stPageLink-NavLink"]) {
  color: #7DD3FC !important;
}
[data-testid="stWidgetLabel"], [data-testid="stWidgetLabel"] *,
[data-testid="stCheckbox"] label, [data-testid="stCheckbox"] label *,
[data-testid="stCheckbox"] span,
[data-testid="stRadio"] label, [data-testid="stRadio"] label *,
[data-testid="stRadio"] span,
[data-testid="stToggle"] label, [data-testid="stToggle"] label * {
  color: #F0FDF4 !important;
}
[data-testid="stSlider"] label, [data-testid="stSlider"] label * {
  color: #F0FDF4 !important;
}
[data-testid="stThumbValue"],
[data-testid="stSliderTickBarMin"],
[data-testid="stSliderTickBarMax"] {
  color: #FDE68A !important;
  font-weight: 700 !important;
}
small, .stCaption, [data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] * {
  color: #CBE4D1 !important;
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
  border-right: 1px solid #284232 !important;
}
[data-testid="stSidebar"] *,
[data-testid="stSidebarNavLink"] span,
[data-testid="stSidebarNavLink"] p {
  color: #E2F4E5 !important;
}
[data-testid="stSidebarNavLink"][aria-current="page"],
[data-testid="stSidebarNavLink"][aria-current="page"] * {
  background: #1B3B24 !important;
  color: #86EFAC !important;
  border-left: 4px solid #4ADE80 !important;
}
[data-testid="stSidebarNavLink"]:hover,
[data-testid="stSidebarNavLink"]:hover * {
  background: #182C1F !important;
  color: #FFFFFF !important;
}
div[data-testid="stSidebar"] div[role="radiogroup"] {
  background: #131E18 !important;
  border-color: #2B4535 !important;
}
div[data-testid="stSidebar"] div[role="radiogroup"] > label p {
  color: #CBE4D1 !important;
}
div[data-testid="stSidebar"] div[role="radiogroup"] > label[data-checked="true"] p,
div[data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked) p {
  color: #FFFFFF !important;
}

/* Pill Tabs */
div[data-baseweb="tab-list"] {
  background: #101A14 !important;
  border-color: #284232 !important;
}
button[data-baseweb="tab"],
button[data-baseweb="tab"] * {
  color: #CBE4D1 !important;
}
button[data-baseweb="tab"][aria-selected="true"],
button[data-baseweb="tab"][aria-selected="true"] * {
  background: #1B3B24 !important;
  color: #FFFFFF !important;
}

/* Buttons, Links, Side Home Pill */
.stButton > button, .stDownloadButton > button, [data-testid="stLinkButton"] > a,
[data-testid="stPageLink-NavLink"] {
  background-color: #18261E !important;
  border-color: #4ADE80 !important;
  color: #F0FDF4 !important;
}
.stButton > button *, .stDownloadButton > button *, [data-testid="stLinkButton"] > a *,
[data-testid="stPageLink-NavLink"] * {
  color: inherit !important;
}
.stButton > button:hover, .stDownloadButton > button:hover,
[data-testid="stLinkButton"] > a:hover, [data-testid="stPageLink-NavLink"]:hover {
  background-color: #203628 !important;
  border-color: #86EFAC !important;
  color: #FFFFFF !important;
}
.stButton > button[kind="primary"] {
  background: linear-gradient(135deg, #1B5E20 0%, #2E7D32 100%) !important;
  border-color: #4ADE80 !important;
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
[data-testid="stFileUploaderDropzone"],
[data-testid="stCameraInput"] > div {
  background-color: #15231B !important;
  border-color: #4ADE80 !important;
  color: #F0FDF4 !important;
}
[data-testid="stFileUploader"] *,
[data-testid="stFileUploaderDropzone"] *,
[data-testid="stCameraInput"] * {
  color: #F0FDF4 !important;
}
[data-testid="stFileUploaderDropzone"] button,
[data-testid="stCameraInput"] button {
  background-color: #1F3929 !important;
  color: #FFFFFF !important;
  border-color: #4ADE80 !important;
}
details[data-testid="stExpander"] summary,
details[data-testid="stExpander"] summary * {
  color: #F0FDF4 !important;
  fill: #CBE4D1 !important;
}
[data-testid="stTable"] table,
[data-testid="stTable"] th,
[data-testid="stTable"] td {
  background-color: #131E18 !important;
  color: #F0FDF4 !important;
  border-color: #2B4535 !important;
}
[data-testid="stTable"] tbody tr:nth-child(even) td {
  background-color: #18271E !important;
}
[data-testid="stTable"] th {
  background-color: #1A2B21 !important;
  color: #FDE68A !important;
}
div[data-baseweb="popover"],
ul[role="listbox"],
li[role="option"],
li[role="option"] *,
div[data-baseweb="calendar"],
div[data-baseweb="calendar"] *,
div[data-baseweb="datepicker"] * {
  background-color: #16221B !important;
  color: #F0FDF4 !important;
}
li[role="option"]:hover,
li[role="option"][aria-selected="true"],
li[role="option"][aria-selected="true"] * {
  background-color: #1F402B !important;
  color: #FFFFFF !important;
}
[data-testid="stAlert"] {
  background-color: #15221B !important;
  border: 1px solid #4ADE80 !important;
  border-left: 5px solid #FBBF24 !important;
  color: #F0FDF4 !important;
}
[data-testid="stAlert"] *,
[data-testid="stAlert"] p {
  color: #F0FDF4 !important;
}
div[data-testid="stDataFrame"] {
  border-color: #2B4535 !important;
}
pre, code {
  background-color: #1A2B21 !important;
  color: #86EFAC !important;
}
.kn-severe-alert, .kn-error-shake {
  background-color: #2C1215 !important;
  color: #FFCDD2 !important;
  border-color: #EF5350 !important;
}
.kn-trend-up {
  background-color: #1B3B24 !important;
  color: #A5D6A7 !important;
  border-color: #43A047 !important;
}
.kn-trend-down {
  background-color: #2C1215 !important;
  color: #FFCDD2 !important;
  border-color: #EF5350 !important;
}
.kn-amber-badge {
  background-color: #F9A825 !important;
  color: #1B1B1B !important;
}
</style>
"""

BADGE_COLOURS = {
    "disease": "#B71C1C", "pest": "#C2410C", "weed": "#6B21A8",
    "nutrient_deficiency": "#0369A1", "abiotic_stress": "#0F766E", "healthy": "#1B5E20",
    "unclear": "#4B5563", "high": "#1B5E20", "medium": "#92400E", "low": "#B71C1C",
}


def current_theme() -> str:
    """App permanently uses Day (light) mode."""
    st.session_state["theme_mode"] = "light"
    return "light"


def set_theme(mode: str):
    """Kept for compatibility; app permanently uses Day (light) mode."""
    st.session_state["theme_mode"] = "light"


def toggle_theme():
    """Kept for compatibility; app permanently uses Day (light) mode."""
    st.session_state["theme_mode"] = "light"


def inject_css():
    st.markdown(CSS, unsafe_allow_html=True)


def apply_styles():
    """Single reusable style entry point (also reusable across views)."""
    inject_css()


def render_footer(developer_name="Abhishek Hitabutti"):
    """Consistent footer on every page using translations/kn.json."""
    from i18n import t
    footer_text = t("© 2026 Abhishek Hitabutti. All rights reserved.")
    if developer_name != "Abhishek Hitabutti":
        footer_text = f"© 2026 {developer_name}. All rights reserved."
    st.markdown(
        f'<div class="kn-global-footer">{escape(footer_text)}</div>',
        unsafe_allow_html=True,
    )


def render_success_check(message_text: str):
    """A8: Self-drawing green check SVG + one-shot confetti dots (no sound)."""
    st.markdown(
        f"""
        <div class="kn-check-wrap">
            <svg width="30" height="30" viewBox="0 0 32 32" fill="none" aria-hidden="true">
                <circle cx="16" cy="16" r="14" stroke="#2E7D32" stroke-width="2.5" fill="#E8F5E9"/>
                <path class="kn-check-path" d="M9 16.5L13.8 21L23 11.5" stroke="#2E7D32" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
            <span>{escape(message_text)}</span>
            <span class="kn-confetti-dot" style="--dx:18px; --dy:-18px; background:#7CB342;"></span>
            <span class="kn-confetti-dot" style="--dx:-16px; --dy:-16px; background:#F9A825;"></span>
            <span class="kn-confetti-dot" style="--dx:24px; --dy:10px; background:#29B6F6;"></span>
            <span class="kn-confetti-dot" style="--dx:-20px; --dy:12px; background:#2E7D32;"></span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_error_box(message_text: str, fix_hint: str = ""):
    """A9: Sideways-shaking alert-red box with clear fix suggestion."""
    from i18n import t
    hint = fix_hint or t("Please fix the highlighted input and try again.")
    st.markdown(
        f"""
        <div class="kn-error-shake" role="alert">
            <div>❌ <b>{escape(message_text)}</b></div>
            <div style="font-size:0.9rem; margin-top:4px;">💡 {escape(hint)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_scanning_overlay(label_text: str):
    """A3: Crop Doctor scanning line over pulsing leaf badge."""
    st.markdown(
        f"""
        <div class="kn-scan-box" aria-live="polite">
            <div class="kn-scan-line"></div>
            <div class="kn-scan-leaf" aria-hidden="true">🌿</div>
            <div style="font-weight:700; color:var(--kd-primary); margin-top:6px;">{escape(label_text)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_water_gauge(prob_pct: int, label_text: str):
    """A5: Animated water-drop circular gauge filling over 1 second."""
    pct = max(0, min(100, int(prob_pct)))
    circumference = 283
    offset = int(round(circumference * (1 - pct / 100.0)))
    st.markdown(
        f"""
        <div style="display:flex; align-items:center; gap:18px; padding:14px 18px; border-radius:16px; border:1px solid var(--kd-border); background:var(--kd-surface); margin:10px 0;">
            <svg width="96" height="96" viewBox="0 0 110 110" aria-hidden="true">
                <circle cx="55" cy="55" r="45" fill="none" stroke="var(--kd-track-bg)" stroke-width="10"/>
                <circle class="kn-water-circle" cx="55" cy="55" r="45" fill="none"
                        stroke="#29B6F6" stroke-width="10" stroke-linecap="round"
                        stroke-dasharray="283" stroke-dashoffset="{offset}"
                        transform="rotate(-90 55 55)"/>
                <text x="55" y="47" text-anchor="middle" font-size="18" font-weight="800" fill="var(--kd-text)">💧</text>
                <text x="55" y="70" text-anchor="middle" font-size="18" font-weight="800" fill="var(--kd-blue-text)">{pct}%</text>
            </svg>
            <div>
                <div style="font-weight:700; font-size:1.05rem; color:var(--kd-primary);">{escape(label_text)}</div>
                <div style="font-size:0.9rem; color:var(--kd-muted); margin-top:4px;">{pct}%</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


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
