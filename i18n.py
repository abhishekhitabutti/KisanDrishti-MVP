"""Simple English/Kannada switch. English text is the key; a missing translation falls back to English."""
import base64
import json
from pathlib import Path

import streamlit as st

import ui

HERE = Path(__file__).resolve().parent
LANGS = {"en": "English", "kn": "ಕನ್ನಡ"}
REVIEW_NOTICE = ("This Kannada translation was made with machine help and has not been checked by an expert. "
                 "If anything is unclear, switch to English or ask your agriculture officer.")
UNTRANSLATED = "This page is not translated into Kannada yet."


@st.cache_resource
def _kannada():
    for base in (HERE, Path.cwd()):
        path = base / "translations" / "kn.json"
        if path.exists():
            return json.loads(path.read_text(encoding="utf-8"))
    return {}


UNTRANSLATED_PAGES = set()


@st.cache_resource
def _karnataka_icon_css():
    """Inject Karnataka map emblem right before 'ಕನ್ನಡ' in both language pickers."""
    for base in (HERE, Path.cwd()):
        path = base / "images" / "karnataka_map_icon.png"
        if path.exists():
            b64 = base64.b64encode(path.read_bytes()).decode("ascii")
            return f"""
            <style>
            div.st-key-top_bar_kn button p,
            div[data-testid="stSidebar"] div[role="radiogroup"] > label:nth-child(2) p {{
              display: inline-flex !important;
              align-items: center !important;
              justify-content: center !important;
              gap: 6px !important;
            }}
            div.st-key-top_bar_kn button p::before,
            div[data-testid="stSidebar"] div[role="radiogroup"] > label:nth-child(2) p::before {{
              content: "" !important;
              display: inline-block !important;
              width: 20px !important;
              height: 20px !important;
              min-width: 20px !important;
              border-radius: 50% !important;
              background-image: url("data:image/png;base64,{b64}") !important;
              background-size: cover !important;
              background-position: center !important;
              border: 1.5px solid rgba(255, 255, 255, 0.75) !important;
              box-shadow: 0 1px 3px rgba(0, 0, 0, 0.25) !important;
            }}
            </style>
            """
    return ""


def set_language(target_lang):
    """Switch active language between 'en' and 'kn'.
    Invoked safely via on_click callback before widgets are instantiated.
    """
    st.session_state["lang"] = target_lang
    st.session_state["lang_radio"] = LANGS.get(target_lang, "English")
    try:
        st.query_params["lang"] = target_lang
    except Exception:
        pass


def _on_lang_radio_change():
    choice = st.session_state.get("lang_radio")
    target = "kn" if choice == LANGS["kn"] else "en"
    st.session_state["lang"] = target
    try:
        st.query_params["lang"] = target
    except Exception:
        pass


def current_lang():
    radio = st.session_state.get("lang_radio")
    if radio is not None:
        return "kn" if radio == LANGS["kn"] else "en"
    if "lang" in st.session_state:
        return st.session_state["lang"]
    try:
        qp = st.query_params.get("lang")
        if qp in ("kn", "en"):
            st.session_state["lang"] = qp
            st.session_state["lang_radio"] = LANGS[qp]
            return qp
    except Exception:
        pass
    return "en"


def t(text, **kw):
    """Translate an English string, then fill in {placeholders}."""
    out = _kannada().get(text, text) if current_lang() == "kn" else text
    return out.format(**kw) if kw else out


def crop(name):
    """Crop name: in Kannada mode show Kannada name with English reference."""
    if current_lang() == "kn":
        kn = _kannada().get(f"crop:{name}")
        if kn:
            return f"{kn} ({name})"
    return name


def language_picker(translated=True):
    lang = current_lang()
    icon_css = _karnataka_icon_css()
    if icon_css:
        st.markdown(icon_css, unsafe_allow_html=True)
    with st.sidebar:
        brand_sub = t("The Voice of Intelligent Agriculture.")
        st.markdown(
            f"""
            <div style="background: linear-gradient(125deg, #14532D 0%, #1B5E20 55%, #0C4A6E 100%); border-bottom: 3px solid #F9A825; padding: 14px; border-radius: 14px; text-align: center; color: #FFFFFF; margin-bottom: 12px; box-shadow: 0 3px 10px rgba(20, 83, 45, 0.25);">
                <div style="font-size: 1.25rem; font-weight: 800; letter-spacing: -0.3px;">
                    🌾 {"ಕೃಷಿನುಡಿ" if lang == "kn" else "KrushiNudi"}
                </div>
                <div style="font-size: 0.78rem; color: #FEF3C7; margin-top: 2px; font-weight: 600;">
                    {brand_sub}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown(
            "<div style='font-size:0.86rem; font-weight:700; color:var(--kd-primary); margin-bottom:4px; display:flex; align-items:center; gap:6px;'>"
            "<span>🌐 ಭಾಷೆ / Language</span>"
            "</div>",
            unsafe_allow_html=True
        )
        radio_kw = {
            "label": "Language / ಭಾಷೆ",
            "options": list(LANGS.values()),
            "horizontal": True,
            "key": "lang_radio",
            "on_change": _on_lang_radio_change,
            "label_visibility": "collapsed",
        }
        if "lang_radio" not in st.session_state:
            radio_kw["index"] = 0 if lang == "en" else 1

        choice = st.radio(**radio_kw)
        st.session_state["lang"] = "kn" if choice == LANGS["kn"] else "en"
        if st.session_state["lang"] == "kn":
            st.caption(t(REVIEW_NOTICE))
            if not translated:
                st.info(t(UNTRANSLATED))
        st.markdown("---")
    return st.session_state["lang"]


def top_language_bar():
    """Prominent, compact, and accessible segmented language switcher rendered at the top."""
    lang = current_lang()
    is_kn = (lang == "kn")
    icon_css = _karnataka_icon_css()
    if icon_css:
        st.markdown(icon_css, unsafe_allow_html=True)

    with st.container():
        col_l1, col_l2 = st.columns([2.6, 1.4], gap="small")
        with col_l1:
            brand_sub = t("The Voice of Intelligent Agriculture.")
            brand_title = "🌾 ಕೃಷಿನುಡಿ · KrushiNudi" if is_kn else "🌾 KrushiNudi · ಕೃಷಿನುಡಿ"
            st.markdown(
                f"<div style='display:flex; align-items:center; flex-wrap:wrap; gap:8px; min-height:36px; padding:2px 4px;'>"
                f"<span style='font-size:1.15rem; font-weight:800; color:var(--kd-primary); letter-spacing:-0.3px;'>{brand_title}</span>"
                f"<span style='font-size:0.76rem; font-weight:700; color:var(--kd-primary); background:var(--kd-primary-light); border:1px solid var(--kd-border); padding:4px 12px; border-radius:999px;'>{brand_sub}</span>"
                f"</div>",
                unsafe_allow_html=True
            )
        with col_l2:
            b1, b2 = st.columns([1.0, 1.0], gap="small")
            with b1:
                st.button(
                    "🇬🇧 English",
                    key="top_bar_en",
                    type="primary" if not is_kn else "secondary",
                    on_click=set_language,
                    args=("en",),
                    use_container_width=True,
                    disabled=(not is_kn),
                    help="Switch application language to English"
                )
            with b2:
                st.button(
                    "ಕನ್ನಡ",
                    key="top_bar_kn",
                    type="primary" if is_kn else "secondary",
                    on_click=set_language,
                    args=("kn",),
                    use_container_width=True,
                    disabled=is_kn,
                    help="ಅಪ್ಲಿಕೇಶನ್ ಭಾಷೆಯನ್ನು ಕನ್ನಡಕ್ಕೆ ಬದಲಾಯಿಸಿ"
                )
        st.markdown("<div style='border-bottom: 1px solid var(--kd-border); margin-bottom: 12px; margin-top: 2px;'></div>", unsafe_allow_html=True)

