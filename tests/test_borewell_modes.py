"""
Tests for Borewell Advisory dual location modes (Real-Time Mobile GPS & Paste Coordinates),
farmer field inputs, ISRO Bhuvan-Bhujal integration, and Streamlit page options.
"""
from pathlib import Path
from streamlit.testing.v1 import AppTest

import borewell_model
import isro_bhuvan

ROOT = Path(__file__).resolve().parent.parent


def test_parse_coordinates_formats():
    # Plain comma-separated decimal
    p1 = isro_bhuvan.parse_coordinates_input("15.850123, 74.501234")
    assert p1["valid"] is True
    assert p1["lat"] == 15.850123
    assert p1["lon"] == 74.501234
    assert p1["in_karnataka"] is True

    # Space-separated decimal
    p2 = isro_bhuvan.parse_coordinates_input("15.4611 75.0122")
    assert p2["valid"] is True
    assert p2["lat"] == 15.4611
    assert p2["lon"] == 75.0122

    # Google Maps @lat,lon URL
    p3 = isro_bhuvan.parse_coordinates_input("https://www.google.com/maps/place/Dharwad/@15.458924,75.007809,17z")
    assert p3["valid"] is True
    assert p3["lat"] == 15.458924
    assert p3["lon"] == 75.007809

    # Google Maps ?q=lat,lon URL
    p4 = isro_bhuvan.parse_coordinates_input("https://maps.google.com/?q=16.1855,75.6961")
    assert p4["valid"] is True
    assert p4["lat"] == 16.1855
    assert p4["lon"] == 75.6961

    # DMS format
    p5 = isro_bhuvan.parse_coordinates_input("""15°51'00.0"N 74°30'00.0"E""")
    assert p5["valid"] is True
    assert abs(p5["lat"] - 15.85) < 0.001
    assert abs(p5["lon"] - 74.50) < 0.001

    # Swapped lon, lat in India auto-corrected
    p6 = isro_bhuvan.parse_coordinates_input("75.0123, 15.4612")
    assert p6["valid"] is True
    assert p6["lat"] == 15.4612
    assert p6["lon"] == 75.0123

    # Invalid & out-of-India
    assert isro_bhuvan.parse_coordinates_input("not coordinates")["valid"] is False
    assert isro_bhuvan.parse_coordinates_input("51.5074, -0.1278")["valid"] is False


def test_gps_mode_uses_only_gps_points_and_farmer_inputs():
    # Walked 4 corners around ~15.8505, 74.5005
    gps_pts = [
        {"lat": 15.8500, "lon": 74.5000, "acc": 4.0},
        {"lat": 15.8500, "lon": 74.5010, "acc": 4.0},
        {"lat": 15.8510, "lon": 74.5010, "acc": 4.0},
        {"lat": 15.8510, "lon": 74.5000, "acc": 4.0},
    ]
    res_good = borewell_model.calculate_borewell_feasibility(
        district="Belagavi",
        location_mode="gps",
        gps_points=gps_pts,
        survey_no="142/2A",  # Should be ignored in strict GPS mode
        topography="valley",
        soil_type="red",
        nearby_working=3,
        nearby_working_depth_ft=240,
        nearby_dry=0,
        has_water_body=True,
        surface_moisture="green_moist",
        rock_outcrop="weathered",
        use_isro_bhuvan=False,
    )
    assert res_good["location_mode"] == "gps"
    assert abs(res_good["user_lat"] - 15.8505) < 0.0001
    assert abs(res_good["user_lon"] - 74.5005) < 0.0001
    assert res_good["cadastral_info"]["valid"] is False
    assert res_good["gps_summary"]["est_acres"] > 2.0

    # Compare against risky farmer inputs at the exact same GPS points
    res_risky = borewell_model.calculate_borewell_feasibility(
        district="Belagavi",
        location_mode="gps",
        gps_points=gps_pts,
        topography="upland",
        soil_type="black",
        nearby_working=0,
        nearby_dry=3,
        nearby_dry_depth_ft=450,
        has_water_body=False,
        surface_moisture="dry",
        rock_outcrop="hard_boulder",
        use_isro_bhuvan=False,
    )
    assert res_good["final_prob"] > res_risky["final_prob"]
    assert res_good["est_max_ft"] < res_risky["est_max_ft"]
    assert res_good["final_prob"] <= 95


def test_isro_bhuvan_lineament_steers_primary_point():
    mock_isro = {
        "available": True,
        "source": "ISRO Bhuvan-Bhujal WMS",
        "portal_url": isro_bhuvan.BHUVAN_GWIS_URL,
        "geom_code": "VF",
        "geomorphology": "Valley Fill (VF)",
        "lithology": "Weathered Gneiss",
        "alnum_code": "VF-1",
        "prospect_en": "Very Good (Valley Fill)",
        "prospect_kn": "ಅತ್ಯುತ್ತಮ",
        "prob_delta": 10,
        "depth_factor": 0.85,
        "nearest_lineament": {
            "distance_m": 250.0,
            "bearing_deg": 270.0,  # West
            "stru": "Fracture/Lineament",
            "sub_stru": "Fracture/Lineament (confirmed) - minor",
        },
        "lineament_bonus": 10,
        "error": None,
    }
    res = borewell_model.calculate_borewell_feasibility(
        district="Dharwad",
        custom_lat=15.46,
        custom_lon=75.01,
        location_mode="coords",
        use_isro_bhuvan=False,
        isro_data=mock_isro,
    )
    p1 = res["exact_points"][0]
    assert "270°" in p1["bearing"]
    assert "West" in p1["direction_en"]
    assert "ISRO Bhuvan" in p1["hydro_reason_en"]


def test_borewell_page_all_modes_render(monkeypatch):
    monkeypatch.setattr(
        isro_bhuvan,
        "query_isro_bhuvan_groundwater",
        lambda lat, lon, enabled=True, timeout=3.5: {
            "available": False,
            "source": "mock",
            "portal_url": isro_bhuvan.BHUVAN_GWIS_URL,
            "geom_code": None,
            "geomorphology": None,
            "lithology": None,
            "alnum_code": None,
            "prospect_en": "Mocked offline",
            "prospect_kn": "ಆಫ್‌ಲೈನ್",
            "prob_delta": 0,
            "depth_factor": 1.0,
            "nearest_lineament": None,
            "lineament_bonus": 0,
            "error": None,
        },
    )
    monkeypatch.setattr(
        isro_bhuvan,
        "query_india_wris_live",
        lambda district, lat, lon, enabled=True, timeout=3.5: {"available": False},
    )

    # 1. Default GPS mode (no GPS captured yet) renders cleanly with feedback link
    at = AppTest.from_file(str(ROOT / "views" / "borewell.py"), default_timeout=30).run()
    assert not at.exception
    assert any("[Send feedback]" in m.value for m in at.markdown)

    # 2. Switch to Paste Coordinates mode and paste Google Maps URL
    at.radio[0].set_value("coords").run()
    assert not at.exception
    at.text_input[0].set_value("https://maps.google.com/?q=15.360000,75.120000").run()
    assert not at.exception
    assert any("15.360000" in s.value for s in at.success)

    # 3. Switch back to GPS mode with captured farmer GPS points in session_state
    at.session_state["bw_gps_points"] = [{"lat": 15.8512, "lon": 74.5023, "acc": 4.2}]
    at.radio[0].set_value("gps").run()
    assert not at.exception
    assert any("Mobile GPS point(s) captured" in s.value for s in at.success)
    # Test changing farmer field options in GPS mode
    at.selectbox[1].set_value("valley").run()
    at.selectbox[2].set_value("black").run()
    at.selectbox[3].set_value("green_moist").run()
    at.selectbox[4].set_value("weathered").run()
    assert not at.exception


def test_borewell_page_kannada_mode(monkeypatch):
    monkeypatch.setattr(
        isro_bhuvan,
        "query_isro_bhuvan_groundwater",
        lambda lat, lon, enabled=True, timeout=3.5: {
            "available": False,
            "source": "mock",
            "portal_url": isro_bhuvan.BHUVAN_GWIS_URL,
            "geom_code": None,
            "geomorphology": None,
            "lithology": None,
            "alnum_code": None,
            "prospect_en": "Mocked",
            "prospect_kn": "ಆಫ್‌ಲೈನ್",
            "prob_delta": 0,
            "depth_factor": 1.0,
            "nearest_lineament": None,
            "lineament_bonus": 0,
            "error": None,
        },
    )
    monkeypatch.setattr(
        isro_bhuvan,
        "query_india_wris_live",
        lambda district, lat, lon, enabled=True, timeout=3.5: {"available": False},
    )
    at = AppTest.from_file(str(ROOT / "views" / "borewell.py"), default_timeout=30)
    at.session_state["lang"] = "kn"
    at.session_state["bw_gps_points"] = [{"lat": 15.85, "lon": 74.50, "acc": 4.0}]
    at.run()
    assert not at.exception
    assert any("ಜಿಪಿಎಸ್ ಬಿಂದು(ಗಳು) ದಾಖಲಾಗಿವೆ" in s.value for s in at.success)


def test_backend_borewell_advisory_handler():
    from backend.main import BorewellRequest, get_borewell_advisory

    resp = get_borewell_advisory(BorewellRequest(district="Belagavi", custom_lat=15.85, custom_lon=74.50))
    assert resp.district == "Belagavi"
    assert len(resp.candidate_points) == 3
    assert resp.final_prob >= 18


def test_calculate_borewell_feasibility_without_prepassed_isro_data():
    res = borewell_model.calculate_borewell_feasibility(
        district="Belagavi",
        custom_lat=15.85,
        custom_lon=74.50,
        location_mode="coords",
        use_isro_bhuvan=False,
    )
    assert res["district"] == "Belagavi"
    assert len(res["exact_points"]) == 3

