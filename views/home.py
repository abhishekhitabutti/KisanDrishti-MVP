"""
KrushiNudi: Main Portal & Digital Agriculture Hub.
Author: Abhishek Hitabutti
Copyright: © 2026 Abhishek Hitabutti. All rights reserved.

The signature landing experience of KrushiNudi inspired by the production mobile design:
- Curved lush agricultural green hero banner
- Hyperlocal weather alert & farmer precautions ribbon
- 6 Signature Agricultural Service cards with numbered badges and quick links
- Sourced guidance metrics & farmer trust credentials
- Professional bottom footer
"""

import json
import pickle
import sys
from html import escape
from pathlib import Path

# Ensure root directory is in sys.path
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import streamlit as st

import diagnosis
import i18n
import ui
from districts import DISTRICTS, DISTRICTS_KN
from i18n import t

HERE = Path(__file__).resolve().parent.parent
BASE = HERE if (HERE / "crop_profiles.pkl").exists() else Path.cwd()


@st.cache_resource
def load_crop_count():
    try:
        with open(BASE / "crop_profiles.pkl", "rb") as f:
            profiles = pickle.load(f)
            return len(profiles)
    except Exception:
        return 22


ui.apply_styles()
n_crops = load_crop_count()
is_kn = (i18n.current_lang() == "kn")

# ==============================================================================
# 1. KRUSHINUDI HEADER BANNER & WELCOME CARD
# ==============================================================================
hero_tagline = t("The Voice of Intelligent Agriculture.")
hero_desc = t("Smart Farm Advisory")

st.markdown(
    f"""
    <div class="kn-hero-unified">
        <div style="display:flex; align-items:center; gap:14px; margin-bottom:6px; position:relative; z-index:1;">
            <div class="kn-hero-leaf" style="background:rgba(255,255,255,0.18); padding:11px; border-radius:16px; display:flex; align-items:center; justify-content:center; border:1px solid rgba(255,255,255,0.28);">
                <span style="font-size:2rem;" aria-hidden="true">🌾</span>
            </div>
            <div>
                <h1 class="kn-hero-title">KrushiNudi</h1>
                <div style="font-size:1.25rem; font-weight:700; color:#FFFFFF; margin-top:2px;">ಕೃಷಿನುಡಿ</div>
                <div class="kn-hero-tagline" style="margin-top:4px;">{escape(hero_tagline)}</div>
            </div>
        </div>
        <div class="kn-hero-desc">{escape(hero_desc)}</div>
    </div>
    <div class="kn-welcome-card">
        <h3>🙏 {escape(t("Welcome to KrushiNudi"))}</h3>
        <p style="margin:0;">{escape(t("Free, simple farm guidance for small farmers in Karnataka — choose a service below to begin."))}</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ==============================================================================
# 2. ALL MODULE TILES (1 col phone, 2 cols tablet, 3 cols desktop)
# ==============================================================================
TILES = [
    (
        "⛅", "#0369A1", "var(--kd-surface-blue)",
        "Weather Precautions", "ಹವಾಮಾನ ಮುನ್ನೆಚ್ಚರಿಕೆಗಳು",
        t("Check rain, heat and spray timing for your district."),
        "views/weather.py", t("Weather precautions"),
    ),
    (
        "🩺", "#1B5E20", "var(--kd-primary-light)",
        "Crop Doctor", "ಬೆಳೆ ವೈದ್ಯ",
        t("Take a crop photo for disease detection and remedies."),
        "views/crop_doctor.py", t("Crop Doctor"),
    ),
    (
        "💧", "#0277BD", "var(--kd-surface-blue)",
        "Borewell Advisory", "ಬೋರ್‌ವೆಲ್ ಸಲಹೆಗಾರ",
        t("Find water probability, strike depth and GPS field points."),
        "views/borewell.py", t("Borewell advisory"),
    ),
    (
        "📈", "#B45309", "var(--kd-surface-amber)",
        "Mandi Prices", "ಮಂಡಿ ದರಗಳು",
        t("Daily APMC rates, price changes and selling centers."),
        "views/market_rates.py", t("Mandi Prices"),
    ),
    (
        "🗓️", "#4D7C0F", "var(--kd-surface-tint)",
        "Season Planner", "ಋತು ಯೋಜಕ",
        t("Stage-by-stage crop calendar and seed germination check."),
        "views/season_planner.py", t("Season planner"),
    ),
    (
        "📋", "#5D4037", "var(--kd-pill-bg)",
        "Schemes and Insurance", "ಯೋಜನೆಗಳು ಮತ್ತು ವಿಮೆ",
        t("Check documents for PM-KISAN, crop insurance and loans."),
        "views/schemes.py", t("Schemes and Insurance"),
    ),
    (
        "🌱", "#15803D", "var(--kd-primary-light)",
        "Crop Advisor", "ಬೆಳೆ ಸಲಹೆಗಾರ",
        t("Match soil N-P-K, pH and rainfall to 22 Karnataka crops."),
        "views/crop_advisor.py", t("Crop advisor"),
    ),
    (
        "🌿", "#0F766E", "var(--kd-surface-tint)",
        "Weed & Nutrient Advisory", "ಕಳೆ & ಸಾವಯವ ಪೋಷಕಾಂಶ",
        t("Manage 20+ weeds naturally and calculate organic compost needs."),
        "views/weed_nutrient.py", t("Weed & nutrient advisory"),
    ),
    (
        "💊", "#6B21A8", "var(--kd-surface-soft)",
        "Spray & Nutrition Prescription", "ಔಷಧ & ಪೋಷಕಾಂಶ ಚೀಟಿ",
        t("Calculate exact spray tank doses and generate a prescription slip."),
        "views/spray_prescription.py", t("Spray & nutrition prescription"),
    ),
    (
        "📖", "#1E3A8A", "var(--kd-surface-blue)",
        "How to Use", "ಬಳಸುವ ವಿಧಾನ",
        t("Step-by-step illustrated guide for every KrushiNudi tool."),
        "views/guide.py", t("How to use"),
    ),
]

with st.container(key="kn_home_tiles"):
    tile_cols = st.columns(len(TILES), gap="medium")
    for idx, (icon_em, accent_hex, chip_bg, title_en, title_kn, desc_txt, pg_path, pg_lbl) in enumerate(TILES):
        with tile_cols[idx]:
            with st.container(border=True):
                st.markdown(
                    f'<div style="height:6px; border-radius:6px; background:{accent_hex}; margin-bottom:12px;"></div>'
                    f'<div class="kn-tile-icon" style="display:inline-flex; align-items:center; justify-content:center; width:54px; height:54px; border-radius:14px; background:{chip_bg}; border:1px solid var(--kd-border);" aria-hidden="true">{icon_em}</div>'
                    f'<div class="kn-tile-title-en">{escape(title_en)}</div>'
                    f'<div class="kn-tile-title-kn">{escape(title_kn)}</div>'
                    f'<p class="kn-tile-desc" style="margin-bottom:14px;">{escape(desc_txt)}</p>',
                    unsafe_allow_html=True,
                )
                ui.page_link(pg_path, label=f"{pg_lbl} ({title_en})" if is_kn else pg_lbl, icon=icon_em)

st.markdown("---")
st.markdown(ui.badge(t("Beta"), "medium") + " " + escape(t("Guidance comes from published sources and expert review is in progress.")), unsafe_allow_html=True)
ui.stat_row([(n_crops, t("crops in the advisor")), (len(DISTRICTS), t("Karnataka districts")),
             (len(diagnosis.load_kb()), t("problems with sourced guidance"))])

ui.feedback_box()
ui.render_footer("Abhishek Hitabutti")
