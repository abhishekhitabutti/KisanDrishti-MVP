import os
import sys
from pathlib import Path

ROOT_DIR = str(Path(__file__).resolve().parent)
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

import streamlit as st

import auth
import i18n
import ui
from i18n import t

st.set_page_config(
    page_title="KrushiNudi",
    page_icon="🌾",
    initial_sidebar_state="expanded"
)
if not hasattr(ui, "apply_styles") or not hasattr(ui, "render_footer"):
    import importlib
    try:
        ui = importlib.reload(ui)
    except Exception:
        pass
(ui.apply_styles if hasattr(ui, "apply_styles") else ui.inject_css)()


# Security Gate: Completely DEACTIVATED.
# Anyone can use KrushiNudi directly without any login or registration.
# auth.require_auth()

# Language picker positioned in the sidebar and top mobile bar for universal accessibility
i18n.language_picker()

if not hasattr(i18n, "top_language_bar"):
    import importlib
    try:
        i18n = importlib.reload(i18n)
    except Exception:
        pass

if hasattr(i18n, "top_language_bar"):
    try:
        i18n.top_language_bar()
    except Exception:
        pass

pages = [
    st.Page("views/home.py", title=t("KrushiNudi"), icon="🌾", default=True),
    st.Page("views/market_rates.py", title=t("Market Rates & Selling Centers"), icon="📈", url_path="market"),
    st.Page("views/crop_advisor.py", title=t("Crop advisor"), icon="🌱", url_path="advisor"),
    st.Page("views/borewell.py", title=t("Borewell advisory"), icon="💧", url_path="borewell"),
    st.Page("views/weed_nutrient.py", title=t("Weed & nutrient advisory"), icon="🌿", url_path="weed_nutrient"),
    st.Page("views/crop_doctor.py", title=t("Crop Doctor"), icon="🩺", url_path="doctor"),
    st.Page("views/spray_prescription.py", title=t("Spray & nutrition prescription"), icon="💊", url_path="spray_prescription"),
    st.Page("views/season_planner.py", title=t("Season planner"), icon="🗓️", url_path="season"),
    st.Page("views/weather.py", title=t("Weather precautions"), icon="⛈️", url_path="weather"),
    st.Page("views/schemes.py", title=t("Schemes and help"), icon="📋", url_path="schemes"),
    st.Page("views/guide.py", title=t("How to use"), icon="📖", url_path="guide"),
    st.Page("views/about.py", title=t("About and privacy"), icon="ℹ️", url_path="about"),
]
page = st.navigation(pages)

if page.url_path != "":
    is_kn_nav = (i18n.current_lang() == "kn")
    home_back_lbl = "← ಮುಖಪುಟಕ್ಕೆ ಹಿಂತಿರುಗಿ (Back to Home)" if is_kn_nav else "← Back to Home"
    home_pill_lbl = "← ಮುಖಪುಟ" if is_kn_nav else "← Home"
    with st.container():
        try:
            st.page_link("views/home.py", label=home_back_lbl, icon="🏠")
        except Exception:
            pass
    with st.sidebar:
        try:
            st.page_link("views/home.py", label=home_back_lbl, icon="🏠", width="stretch")
        except Exception:
            pass
    with st.container(key="kd_side_home_pill"):
        try:
            st.page_link("views/home.py", label=home_pill_lbl, icon="🏠")
        except Exception:
            pass

page.run()
