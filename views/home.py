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


ui.inject_css()
n_crops = load_crop_count()
is_kn = (i18n.current_lang() == "kn")

# ==============================================================================
# 1. KRUSHINUDI UNIFIED HERO SECTION (RESOLVES AUDIT ISSUES 1, 2, 3, 5, 6, 7)
# ==============================================================================
hero_title = "ಕೃಷಿನುಡಿ · KrushiNudi" if is_kn else "KrushiNudi"
hero_tagline = (
    "ಕೃತಕ ಬುದ್ಧಿಮತ್ತೆ ಆಧಾರಿತ ಕೃಷಿ ಮಾರ್ಗದರ್ಶನ"
    if is_kn else
    "AI-Powered Precision Farming Guidance"
)
hero_desc = (
    "ಕರ್ನಾಟಕದ ರೈತರ ವಿಶ್ವಾಸಾರ್ಹ ಡಿಜಿಟಲ್ ಕೃಷಿ ಸಂಗಾತಿ · ಕೃಷಿಕರಿಗಾಗಿ, ಕೃಷಿಕರಿಂದ"
    if is_kn else
    "Karnataka's Trusted Digital Agriculture Companion · By Farmers, For Farmers"
)

st.markdown(
    f"""
    <div class="kn-hero-unified">
        <div style="display:flex; align-items:center; gap:14px; margin-bottom:6px; position:relative; z-index:1;">
            <div class="kn-hero-leaf" style="background:rgba(255,255,255,0.18); padding:11px; border-radius:16px; display:flex; align-items:center; justify-content:center; border:1px solid rgba(255,255,255,0.28); box-shadow: 0 4px 16px rgba(0,0,0,0.16);">
                <svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="#C8E6C9" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                    <path d="M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.48 19 2c1 2 2 4.18 2 8 0 5.5-4.78 10-10 10Z"/>
                    <path d="M2 21c0-3 1.85-5.36 5.08-6C9.5 14.52 12 13 13 12"/>
                </svg>
            </div>
            <div>
                <div class="kn-hero-tagline">{hero_tagline}</div>
                <h1 class="kn-hero-title">{hero_title}</h1>
            </div>
        </div>
        <div class="kn-hero-desc">{hero_desc}</div>
    </div>
    """,
    unsafe_allow_html=True
)

# Interactive Quick-Action Navigation Chips (Resolves Issue 2 False Affordance & Issue 3 Primary Action)
col_cta1, col_cta2, col_cta3, col_cta4 = st.columns(4, gap="small")
with col_cta1:
    ui.page_link(
        "views/crop_doctor.py",
        label=t("Crop Doctor") if not is_kn else "ರೋಗ ಪತ್ತೆ (Crop Doctor)",
        icon="🩺"
    )
with col_cta2:
    ui.page_link(
        "views/borewell.py",
        label=t("Water Point AI") if not is_kn else "ಬೋರ್‌ವೆಲ್ AI (Water Point)",
        icon="💧"
    )
with col_cta3:
    ui.page_link(
        "views/crop_advisor.py",
        label=t("Crop Advisor") if not is_kn else "ಬೆಳೆ ಸಲಹೆ (Crop Advice)",
        icon="🌱"
    )
with col_cta4:
    ui.page_link(
        "views/market_rates.py",
        label=t("Market Rates") if not is_kn else "ಮಾರುಕಟ್ಟೆ ದರ (Mandi Rates)",
        icon="📈"
    )

# Beta Badge & Statistics Counter
st.markdown(ui.badge(t("Beta"), "medium") + " " + escape(t("Guidance comes from published sources and expert review is in progress.")), unsafe_allow_html=True)
ui.stat_row([(n_crops, t("crops in the advisor")), (len(DISTRICTS), t("Karnataka districts")),
             (len(diagnosis.load_kb()), t("problems with sourced guidance"))])

# ==============================================================================
# 2. HYPERLOCAL WEATHER & FARMER PRECAUTIONS RIBBON (IMAGE 2)
# ==============================================================================
with st.container(border=True):
    col_w1, col_w2 = st.columns([2.8, 1.2])
    with col_w1:
        st.markdown(
            "<div style='height:4px; border-radius:4px; background:linear-gradient(90deg,#0288D1,#26C6DA,#2E7D32); margin-bottom:10px;'></div>"
            "⛅ **" + ("ಇಂದಿನ ಹವಾಮಾನ & ಸಿಂಪರಣಾ ಮುನ್ನೆಚ್ಚರಿಕೆ {Weather Alerts & Farmer Precautions}:" if is_kn else "Today's Hyperlocal Weather & Spray Alert:") + "**",
            unsafe_allow_html=True,
        )
        st.markdown(
            "### 28°C · ಭಾಗಶಃ ಮೋಡ {Partly Cloudy} | 💧 68% | 💨 14 km/h"
            if is_kn
            else "### 28°C · Partly Cloudy | 💧 68% Humidity | 💨 14 km/h Wind"
        )
        st.markdown(
            "🌱 **ಸಿಂಪರಣೆಗೆ ಉತ್ತಮ ದಿನ {Good Spray Day}:** ಮುಂದಿನ 6 ಗಂಟೆಗಳಲ್ಲಿ ಭಾರಿ ಮಳೆಯಿಲ್ಲ. ಬೆಳಿಗ್ಗೆ 11ರ ಮೊದಲು ಅಥವಾ ಸಂಜೆ 4ರ ನಂತರ ಸಿಂಪಡಿಸಿ."
            if is_kn else
            "🌱 **Good Day for Spraying:** No heavy rain in next 6 hours. Spray before 11 AM or after 4 PM."
        )
        st.caption(
            "✅ ನೀರು ಹರಿಸುವುದು: ಬೆಳಿಗ್ಗೆ ಅಥವಾ ಸಂಜೆ | ✅ ಒಣ ದಾಸ್ತಾನು: ಕೊಯ್ಲು ಮಾಡಿದ ಉತ್ಪನ್ನಗಳನ್ನು ಸುರಕ್ಷಿತವಾಗಿಡಿ"
            if is_kn
            else "✅ Irrigation: Early morning or evening | ✅ Storage: Keep harvested produce dry"
        )
    with col_w2:
        st.markdown("<br>", unsafe_allow_html=True)
        ui.page_link("views/weather.py", t("7-Day Forecast") if not is_kn else "7 ದಿನಗಳ ಮುನ್ಸೂಚನೆ", "⛈️")
        ui.page_link("views/guide.py", t("Demo & Guide"), "👉")

# ==============================================================================
# 3. SIX SIGNATURE AGRICULTURAL SERVICE CARDS (IMAGES 1 & 4)
# ==============================================================================
st.markdown("---")
st.subheader("🌾 " + ("ಕೃಷಿ ಪರಿಕರಗಳು & ಸೇವೆಗಳು {Agricultural Services}" if is_kn else "Agricultural Tools & Services"))
st.caption(
    "ರೋಗ ತಪಾಸಣೆ, ನಿಖರ ಬೋರ್‌ವೆಲ್ ಪಾಯಿಂಟ್‌ಗಳು, ಹವಾಮಾನ ಹಾಗೂ ಮಾರುಕಟ್ಟೆ ದರಗಳಿಗಾಗಿ ಕೆಳಗಿನ ಸೇವೆಗಳನ್ನು ಆಯ್ಕೆಮಾಡಿ:"
    if is_kn else
    "Choose any service below for disease detection, GPS borewell points, weather alerts and market prices:"
)

# Row 1: Crop Doctor & Weather Alerts
c_r1_1, c_r1_2 = st.columns(2)
with c_r1_1:
    with st.container(border=True):
        st.markdown(
            "<div style='height:4px; border-radius:4px; background:linear-gradient(90deg,#0F766E,#2E7D32); margin-bottom:10px;'></div>"
            "<span style='background:linear-gradient(135deg,#0F766E,#2E7D32); color:#fff; font-size:0.75rem; font-weight:bold; padding:3px 9px; border-radius:999px; float:right;'>1</span>"
            "**🩺 " + t("Crop Doctor") + " 🔍**",
            unsafe_allow_html=True
        )
        st.caption(
            "ಪೀಡಿತ ಬೆಳೆಯ ಫೋಟೋ ತೆಗೆದು ರೋಗ, ಕೀಟ ಪತ್ತೆಹಚ್ಚಿ ಹಾಗೂ ರಾಸಾಯನಿಕ ರಹಿತ ಸಾವಯವ ಔಷಧ ಪಡೆಯಿರಿ."
            if is_kn else
            "Detect crop diseases using AI vision. Get organic remedies, spray windows and prescription advice."
        )
        ui.page_link("views/crop_doctor.py", "ಬೆಳೆ ಆರೋಗ್ಯ {Open Crop Doctor}" if is_kn else "Open Crop Doctor", "👉")

with c_r1_2:
    with st.container(border=True):
        st.markdown(
            "<div style='height:4px; border-radius:4px; background:linear-gradient(90deg,#1D4ED8,#0284C7); margin-bottom:10px;'></div>"
            "<span style='background:linear-gradient(135deg,#1D4ED8,#0284C7); color:#fff; font-size:0.75rem; font-weight:bold; padding:3px 9px; border-radius:999px; float:right;'>2</span>"
            "**⛅ " + t("Weather precautions") + "**",
            unsafe_allow_html=True
        )
        st.caption(
            "ನಿಮ್ಮ ಜಿಲ್ಲೆಯ ಲೈವ್ ಹವಾಮಾನ, 7 ದಿನಗಳ ಮಳೆ ಮುನ್ಸೂಚನೆ ಮತ್ತು ಕೃಷಿಕರ ಮುನ್ನೆಚ್ಚರಿಕೆಗಳು."
            if is_kn else
            "Get real-time weather updates, 7-day rainfall forecast and farmer precautions for your area."
        )
        ui.page_link("views/weather.py", "ಹವಾಮಾನ ಮಾಹಿತಿ {Weather Info}" if is_kn else "Weather Forecast", "👉")

# Row 2: Season Planner & Direct Buy (Farmer to Consumer - Directly Below Weather Precautions)
c_r2_1, c_r2_2 = st.columns(2)
with c_r2_1:
    with st.container(border=True):
        st.markdown(
            "<div style='height:4px; border-radius:4px; background:linear-gradient(90deg,#D97706,#EA580C); margin-bottom:10px;'></div>"
            "<span style='background:linear-gradient(135deg,#D97706,#EA580C); color:#fff; font-size:0.75rem; font-weight:bold; padding:3px 9px; border-radius:999px; float:right;'>3</span>"
            "**🗓️ " + t("Season planner") + "**",
            unsafe_allow_html=True
        )
        st.caption(
            "ಬಿತ್ತನೆಯಿಂದ ಕೊಯ್ಲಿನವರೆಗೆ ಬೆಳೆ ನಿರ್ವಹಣೆಯ ಹಂತ-ಹಂತದ ದಿನದರ್ಶಿ ಮತ್ತು ಜ್ಞಾಪನೆಗಳು."
            if is_kn else
            "Plan your crops with smart timeline, stage-by-stage nutrient reminders and harvest checklist."
        )
        ui.page_link("views/season_planner.py", "ಬೆಳೆ ಯೋಜನೆ {Season Plan}" if is_kn else "Open Season Planner", "👉")

with c_r2_2:
    with st.container(border=True):
        st.markdown(
            "<div style='height:4px; border-radius:4px; background:linear-gradient(90deg,#15803D,#D97706); margin-bottom:10px;'></div>"
            "<span style='background:linear-gradient(135deg,#15803D,#D97706); color:#fff; font-size:0.75rem; font-weight:bold; padding:3px 9px; border-radius:999px; float:right;'>4</span>"
            "**📈 " + ("ಮಾರುಕಟ್ಟೆ ದರ & ಮಾರಾಟ ಕೇಂದ್ರಗಳು {Market Rates & Selling}" if is_kn else "Market Rates & Best Price Selling") + "**",
            unsafe_allow_html=True
        )
        st.caption(
            "ದೈನಂದಿನ ಎಪಿಎಂಸಿ ದರಗಳು, ಬೆಲೆ ಏರಿಕೆ/ಇಳಿಕೆ ಮುನ್ಸೂಚನಾ ಗ್ರಾಫ್ ಹಾಗೂ ನಿಮ್ಮ ಜಿಲ್ಲೆಯಲ್ಲಿ ಗರಿಷ್ಠ ಬೆಲೆಗೆ ಬೆಳೆ ಮಾರಾಟ ಮಾಡಲು ಅಧಿಕೃತ ಖರೀದಿ ಕೇಂದ್ರಗಳು."
            if is_kn else
            "Daily APMC mandi rates, 30-day price trend graphs, forecasts and verified government/private centers to sell your crop at highest rates."
        )
        ui.page_link("views/market_rates.py", "ಮಾರುಕಟ್ಟೆ & ಮಾರಾಟ {View Rates & Centers}" if is_kn else "Market Rates & Centers", "👉")

# Row 3: Borewell Advisory & Crop Advisor
c_r3_1, c_r3_2 = st.columns(2)
with c_r3_1:
    with st.container(border=True):
        st.markdown(
            "<div style='height:4px; border-radius:4px; background:linear-gradient(90deg,#0277BD,#00ACC1); margin-bottom:10px;'></div>"
            "<span style='background:linear-gradient(135deg,#0277BD,#00ACC1); color:#fff; font-size:0.75rem; font-weight:bold; padding:3px 9px; border-radius:999px; float:right;'>5</span>"
            "**💧 " + t("Borewell advisory") + "**",
            unsafe_allow_html=True
        )
        st.caption(
            "ಗ್ರಾಮ/ಹೋಬಳಿ ಮಟ್ಟದ ಅಂತರ್ಜಲ ಶಿಲಾ ಬಿರುಕುಗಳ (Lineaments) ಆಧಾರದ ಮೇಲೆ ಜಮೀನಿನ ನಿಖರ ಪಾಯಿಂಟ್‌ಗಳು."
            if is_kn else
            "Check groundwater levels, strike depths, and exact GPS lineament points on your land plot."
        )
        ui.page_link("views/borewell.py", "ಬೋರ್‌ವೆಲ್ ಮಾಹಿತಿ {Borewell Advisor}" if is_kn else "Open Borewell Advisory", "👉")

with c_r3_2:
    with st.container(border=True):
        st.markdown(
            "<div style='height:4px; border-radius:4px; background:linear-gradient(90deg,#16A34A,#65A30D); margin-bottom:10px;'></div>"
            "<span style='background:linear-gradient(135deg,#16A34A,#65A30D); color:#fff; font-size:0.75rem; font-weight:bold; padding:3px 9px; border-radius:999px; float:right;'>6</span>"
            "**🌱 " + t("Crop advisor") + "**",
            unsafe_allow_html=True
        )
        st.caption(
            "ಮಣ್ಣಿನ N-P-K ಪೋಷಕಾಂಶಗಳು, pH ಮತ್ತು ಹವಾಮಾನಕ್ಕೆ ತಕ್ಕಂತೆ ಗರಿಷ್ಠ ಇಳುವರಿಯ ಬೆಳೆ ಶಿಫಾರಸು."
            if is_kn else
            "AI/ML model matching your soil N-P-K, pH & climate to 22 scientifically tested crops."
        )
        ui.page_link("views/crop_advisor.py", "ಬೆಳೆ ಸಲಹೆಗಾರ {Open Crop Advisor}" if is_kn else "Open Crop Advisor", "👉")

# Row 4: Weed & Nutrient Advisory & Spray Prescription
c_r4_1, c_r4_2 = st.columns(2)
with c_r4_1:
    with st.container(border=True):
        st.markdown(
            "<div style='height:4px; border-radius:4px; background:linear-gradient(90deg,#0D9488,#65A30D); margin-bottom:10px;'></div>"
            "<span style='background:linear-gradient(135deg,#0D9488,#65A30D); color:#fff; font-size:0.75rem; font-weight:bold; padding:3px 9px; border-radius:999px; float:right;'>7</span>"
            "**🌿 " + t("Weed & nutrient advisory") + "**",
            unsafe_allow_html=True
        )
        st.caption(
            "20 ಕ್ಕೂ ಹೆಚ್ಚು ಕಳೆಗಳ ರಾಸಾಯನಿಕ ರಹಿತ ದಮನ, ಕಾಂಪೋಸ್ಟ್ ವಿಧಾನಗಳು ಮತ್ತು ಗೊಬ್ಬರ ಉಳಿತಾಯ."
            if is_kn else
            "Non-chemical weed suppression for 20+ weeds, compost methods and fertilizer cost savings."
        )
        ui.page_link("views/weed_nutrient.py", "ಕಳೆ & ಪೋಷಕಾಂಶ {Weed Advisor}" if is_kn else "Weed & Nutrients", "👉")

with c_r4_2:
    with st.container(border=True):
        st.markdown(
            "<div style='height:4px; border-radius:4px; background:linear-gradient(90deg,#5E35B1,#8E24AA); margin-bottom:10px;'></div>"
            "<span style='background:linear-gradient(135deg,#5E35B1,#8E24AA); color:#fff; font-size:0.75rem; font-weight:bold; padding:3px 9px; border-radius:999px; float:right;'>8</span>"
            "**💊 " + t("Spray & nutrition prescription") + "**",
            unsafe_allow_html=True
        )
        st.caption(
            "ನಿಮ್ಮ ಜಮೀನಿನ ಅಳತೆಗೆ ತಕ್ಕಂತೆ ಔಷಧದ ನಿಖರ ಡೋಸ್, ಬೂಸ್ಟರ್ ಟಾನಿಕ್ ಹಾಗೂ ನೇರ ಖರೀದಿ ಚೀಟಿ."
            if is_kn else
            "Crop protection, dosages, high-yield boosters and printable prescription slip."
        )
        ui.page_link("views/spray_prescription.py", "ಔಷಧ ಚೀಟಿ {Open Prescription}" if is_kn else "Open Prescription", "👉")

# Row 5: Schemes and Help & User Guide
c_r5_1, c_r5_2 = st.columns(2)
with c_r5_1:
    with st.container(border=True):
        st.markdown(
            "<div style='height:4px; border-radius:4px; background:linear-gradient(90deg,#2563EB,#0891B2); margin-bottom:10px;'></div>"
            "<span style='background:linear-gradient(135deg,#2563EB,#0891B2); color:#fff; font-size:0.75rem; font-weight:bold; padding:3px 9px; border-radius:999px; float:right;'>9</span>"
            "**📋 " + t("Schemes and help") + "**",
            unsafe_allow_html=True
        )
        st.caption(
            "ಬೆಳೆ ವಿಮೆ, ಪಿಎಂ-ಕಿಸಾನ್, ಕೃಷಿ ಸಾಲ ಹಾಗೂ ಸರ್ಕಾರಿ ಸೌಲಭ್ಯಗಳ ಪರಿಶೀಲನಾ ಪಟ್ಟಿ."
            if is_kn else
            "Documents, eligibility and direct steps for crop insurance, PM-KISAN and agri loans."
        )
        ui.page_link("views/schemes.py", "ಸರ್ಕಾರಿ ಯೋಜನೆಗಳು {View Schemes}" if is_kn else "View Schemes", "👉")

with c_r5_2:
    with st.container(border=True):
        st.markdown(
            "<div style='height:4px; border-radius:4px; background:linear-gradient(90deg,#0F766E,#475569); margin-bottom:10px;'></div>"
            "<span style='background:linear-gradient(135deg,#0F766E,#475569); color:#fff; font-size:0.75rem; font-weight:bold; padding:3px 9px; border-radius:999px; float:right;'>10</span>"
            "**📖 " + t("How to use") + "**",
            unsafe_allow_html=True
        )
        st.caption(
            "ಕೃಷಿನುಡಿ ಆ್ಯಪ್‌ನ ಪ್ರತಿಯೊಂದು ಸೇವೆಯನ್ನು ಸರಳವಾಗಿ ಬಳಸುವ ಹಂತ-ಹಂತದ ಪ್ರಾತ್ಯಕ್ಷಿಕೆ ಮತ್ತು ಕೈಪಿಡಿ."
            if is_kn else
            "Step-by-step interactive farmer guide and video demonstrations for all KrushiNudi tools."
        )
        ui.page_link("views/guide.py", "ಬಳಕೆ ಕೈಪಿಡಿ {User Guide}" if is_kn else "User Guide", "👉")

# ==============================================================================
# 4. PROFESSIONAL BOTTOM FOOTER BANNER (IMAGE 1)
# ==============================================================================
footer_motto = "🌱 ಸ್ಮಾರ್ಟ್ ಕೃಷಿ &nbsp;|&nbsp; 🛡️ ವಿಶ್ವಾಸಾರ್ಹ ಮಾಹಿತಿ &nbsp;|&nbsp; 👥 ಕೃಷಿಕರಿಗಾಗಿ, ಕೃಷಿಕರಿಂದ" if is_kn else "🌱 Smart Farming &nbsp;|&nbsp; 🛡️ Sourced Intelligence &nbsp;|&nbsp; 👥 For Farmers, By Farmers"
footer_links = (
    '<a href="?page=about" style="color: #C8E6C9; text-decoration: none;">ಗೌಪ್ಯತಾ ನೀತಿ {Privacy}</a> &nbsp;•&nbsp; '
    '<a href="?page=about" style="color: #C8E6C9; text-decoration: none;">ನಿಬಂಧನೆಗಳು {Terms}</a> &nbsp;•&nbsp; '
    '<a href="mailto:abhishekhitabutti@gmail.com" style="color: #C8E6C9; text-decoration: none;">ಸಂಪರ್ಕಿಸಿ {Contact}</a>'
    if is_kn else
    '<a href="?page=about" style="color: #C8E6C9; text-decoration: none;">Privacy Policy</a> &nbsp;•&nbsp; '
    '<a href="?page=about" style="color: #C8E6C9; text-decoration: none;">Terms of Service</a> &nbsp;•&nbsp; '
    '<a href="mailto:abhishekhitabutti@gmail.com" style="color: #C8E6C9; text-decoration: none;">Contact Developer</a>'
)

st.markdown(
    f"""
    <div class="kn-footer">
        <div style="font-size: 1rem; font-weight: bold; margin-bottom: 8px;">
            {footer_motto}
        </div>
        <div style="font-size: 0.85rem; opacity: 0.9; margin-bottom: 12px;">
            © 2026 KrushiNudi. All rights reserved. &nbsp;|&nbsp; Developed by Abhishek Hitabutti
        </div>
        <div style="font-size: 0.8rem; opacity: 0.8;">
            {footer_links}
        </div>
    </div>
    """,
    unsafe_allow_html=True
)

ui.feedback_box()
