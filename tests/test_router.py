"""Navigation, About page and camera behaviour."""
from pathlib import Path

from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parent.parent
ROUTER = str(ROOT / "app.py")
VIEWS = {
    "views/guide.py": "How to Use KrushiNudi",
    "views/borewell.py": "Borewell Water Advisory",
    "views/weed_nutrient.py": "Weed & Nutrient Advisor",
    "views/crop_doctor.py": "Crop Doctor",
    "views/spray_prescription.py": "Smart Spray Prescription",
    "views/season_planner.py": "Season planner",
    "views/weather.py": "Weather precautions",
    "views/schemes.py": "Schemes and help",
    "views/about.py": "About and privacy",
    "views/crop_advisor.py": "Crop Advisor",
    "views/market_rates.py": "Market Rates",
}


def element_types(node, found=None):
    found = set() if found is None else found
    for child in getattr(node, "children", {}).values():
        found.add(child.type)
        element_types(child, found)
    return found


def test_router_opens_every_page_with_its_own_heading():
    for view, title in VIEWS.items():
        at = AppTest.from_file(str(ROOT / view), default_timeout=60).run()
        assert not at.exception, view
        text = " ".join(m.value for m in at.markdown)
        assert (title in text or title.replace("&", "&amp;") in text), view


def test_home_page_has_landing_cards_and_the_advisor():
    at = AppTest.from_file(ROUTER, default_timeout=60).run()
    assert not at.exception
    text = " ".join(m.value for m in at.markdown)
    assert "Beta" in text and "crops in the advisor" in text and "Crop Doctor" in text
    adv_at = AppTest.from_file(str(ROOT / "views" / "crop_advisor.py"), default_timeout=60).run()
    assert len(adv_at.slider) == 7


def test_about_page_is_honest_about_privacy_and_limits():
    at = AppTest.from_file(ROUTER, default_timeout=60).run().switch_page("views/about.py").run()
    text = " ".join(m.value for m in at.markdown)
    assert "does **not store**" in text and "Gemini" in text and "not yet been reviewed" in text
    assert "gives no pesticide or fertilizer doses" in text


def test_camera_opens_only_when_the_person_chooses_it():
    at = AppTest.from_file(str(ROOT / "views" / "crop_doctor.py"), default_timeout=60).run()
    assert "camera_input" not in element_types(at.main)        # no camera request on page load
    assert "file_uploader" in element_types(at.main)
    at.radio[0].set_value("Use this device's webcam").run()
    assert "camera_input" in element_types(at.main)
    at.radio[0].set_value("Upload or take a photo with my phone").run()
    assert "camera_input" not in element_types(at.main)


def test_back_to_home_appears_only_on_subpages():
    at = AppTest.from_file(ROUTER, default_timeout=60).run()
    assert not at.exception
    home_links = [pl.proto.label for pl in at.get("page_link")]
    assert not any("Back to Home" in lbl for lbl in home_links)

    at = at.switch_page("views/borewell.py").run()
    assert not at.exception
    sub_links = [pl.proto.label for pl in at.get("page_link")]
    assert any("Back to Home" in lbl for lbl in sub_links)
    assert any("Home" in lbl for lbl in sub_links)

    at.button(key="top_bar_kn").click().run()
    assert not at.exception
    kn_links = [pl.proto.label for pl in at.get("page_link")]
    assert any("ಮುಖಪುಟ" in lbl for lbl in kn_links)


def test_day_and_night_dark_mode_toggle():
    at = AppTest.from_file(ROUTER, default_timeout=60).run()
    assert not at.exception
    assert at.session_state["theme_mode"] if "theme_mode" in at.session_state else "light" == "light"

    # Toggle Night / Dark mode from top header
    at.button(key="theme_toggle_top").click().run()
    assert not at.exception
    assert at.session_state["theme_mode"] == "dark"
    md_text = " ".join(m.value for m in at.markdown)
    assert "#0B120E" in md_text

    # Switch to a subpage while in Night mode
    at = at.switch_page("views/borewell.py").run()
    assert not at.exception
    assert at.session_state["theme_mode"] == "dark"

    # Toggle back to Day / Light mode
    at.button(key="theme_toggle_top").click().run()
    assert not at.exception
    assert at.session_state["theme_mode"] == "light"
