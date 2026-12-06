"""Unit tests for the APMC Market Rates & Best Price Selling Centers module."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from streamlit.testing.v1 import AppTest
from districts import DISTRICTS
import mandi_data


def test_mandi_crops_data_integrity():
    crops = mandi_data.get_all_crops()
    assert len(crops) >= 20
    for crop in crops:
        assert "id" in crop
        assert "name_kn" in crop
        assert "name_en" in crop
        assert "today_modal" in crop
        assert crop["today_modal"] > 0
        assert "avg_30d" in crop
        assert crop["avg_30d"] > 0
        assert "trend" in crop
        assert crop["trend"] in ("up", "down", "stable")
        assert "verdict_type" in crop
        assert crop["verdict_type"] in ("sell_now", "hold", "sell_msp")


def test_mandi_history_and_prediction_generation():
    crop = mandi_data.get_crop_data("paddy")
    history, forecast = mandi_data.generate_crop_history(crop)
    # 30 days past + today = 31 records
    assert len(history) == 31
    # 14 days future prediction = 14 records
    assert len(forecast) == 14

    for pt in history:
        assert "date" in pt
        assert "price" in pt
        assert pt["price"] > 0

    for pt in forecast:
        assert "date" in pt
        assert "price" in pt
        assert pt["price"] > 0


def test_selling_centers_filtering_and_sorting():
    all_centers = mandi_data.get_selling_centers()
    assert len(all_centers) >= 50

    # Filter by crop
    paddy_centers = mandi_data.get_selling_centers(crop_id="paddy")
    assert len(paddy_centers) > 0
    for c in paddy_centers:
        assert "paddy" in c["crops_accepted"]

    # Filter by district
    rc_centers = mandi_data.get_selling_centers(district="Raichur")
    assert len(rc_centers) >= 2
    for c in rc_centers:
        assert c["district"] == "Raichur"

    # Sort by highest rate
    tur_centers_sorted = mandi_data.get_selling_centers(crop_id="tur", sort_by="highest_rate")
    rates = [c["rates"].get("tur", 0) for c in tur_centers_sorted]
    assert rates == sorted(rates, reverse=True)


def test_every_karnataka_district_has_selling_centers():
    """Verify that every single one of Karnataka's 31 districts has verified selling centers."""
    all_centers = mandi_data.SELLING_CENTERS
    center_districts = {c["district"] for c in all_centers}
    for dist in DISTRICTS:
        assert dist in center_districts, f"Missing selling centers for district: {dist}"
        centers_for_dist = mandi_data.get_selling_centers(district=dist)
        assert len(centers_for_dist) >= 1, f"No centers returned for {dist}"


def test_selling_centers_search_query():
    """Verify keyword searching by town or center name."""
    tiptur_centers = mandi_data.get_selling_centers(search_query="Tiptur")
    assert len(tiptur_centers) >= 1
    assert any("Tiptur" in c["name_en"] or "Tiptur" in c["taluk"] for c in tiptur_centers)

    gangavathi_centers = mandi_data.get_selling_centers(search_query="Gangavathi")
    assert len(gangavathi_centers) >= 1
    assert any("Gangavathi" in c["name_en"] or "Gangavathi" in c["taluk"] for c in gangavathi_centers)


def test_market_rates_page_renders_cleanly():
    at = AppTest.from_file(str(ROOT / "views" / "market_rates.py"), default_timeout=60).run()
    assert not at.exception
    text = " ".join(m.value for m in at.markdown)
    assert "Market Rates" in text or "ಮಾರುಕಟ್ಟೆ ದರ" in text


def test_krishi_marata_vahini_data_integrity():
    import re
    import krishi_marata_vahini as kmv
    bundle = kmv.fetch_latest_krama_prices()
    assert bundle["total_items"] >= 250
    assert bundle["markets_count"] >= 50
    assert re.search(r"\d{2}/\d{2}/\d{4}", bundle["report_date"])

    for item in bundle["data"][:50]:
        assert item["min_price"] <= item["max_price"]
        assert item["modal_price"] > 0
        assert len(item["commodity_kn"]) > 0
        assert len(item["variety_kn"]) > 0


def test_krama_categories_and_search():
    import krishi_marata_vahini as kmv
    cats = kmv.get_krama_categories()
    assert len(cats) >= 8

    # Search for Byadgi
    byadgi = kmv.search_krama_prices(search_query="ಬ್ಯಾಡಗಿ")
    assert len(byadgi) >= 1

    # Search by Category Cereals
    cereals = kmv.search_krama_prices(category_en="Cereals")
    assert len(cereals) >= 40

    # Sort modal descending
    sorted_items = kmv.search_krama_prices(sort_by="modal_desc")
    modals = [x["modal_price"] for x in sorted_items]
    assert modals == sorted(modals, reverse=True)


def test_krama_spotlights():
    import krishi_marata_vahini as kmv
    spots = kmv.get_spotlight_crops()
    assert len(spots) >= 8
    spot_comms = {x["commodity_en"] for x in spots}
    assert "Paddy" in spot_comms or "Arecanut" in spot_comms


def test_district_apmc_daily_data_and_filters():
    import krishi_marata_vahini as kmv

    bundle = kmv.fetch_district_apmc_daily_prices(force_refresh=False)
    assert bundle["total_items"] >= 400
    assert bundle["markets_count"] >= 50
    assert bundle["districts_count"] >= 20

    for row in bundle["data"]:
        assert row["district"] != "Other / State", f"Unmapped market: {row['market']}"
        assert row["min_price"] <= row["max_price"]
        assert row["modal_price"] > 0

    # Filter by district
    belagavi_rows = kmv.search_district_apmc_prices(district="Belagavi", data_list=bundle["data"])
    assert len(belagavi_rows) >= 1
    assert all(r["district"] == "Belagavi" for r in belagavi_rows)

    # Filter by district + market
    mkts = kmv.get_district_apmc_markets("Bagalkote", bundle["data"])
    assert "BAGALKOT" in mkts
    bagalkot_rows = kmv.search_district_apmc_prices(
        district="Bagalkote", market="BAGALKOT", data_list=bundle["data"]
    )
    assert len(bagalkot_rows) >= 1
    assert all(r["market"] == "BAGALKOT" for r in bagalkot_rows)

    # Summary table covers reporting districts
    summary = kmv.get_district_apmc_summary(bundle["data"])
    assert len(summary) >= 20


def test_district_apmc_market_resolution_and_html_parser():
    import krishi_marata_vahini as kmv

    assert kmv.resolve_market_district("HUBBALLI") == "Dharwad"
    assert kmv.resolve_market_district("YARAHALLI") == "Mysuru"
    assert kmv.resolve_market_district("HAGARI BOMMANA HALLI") == "Vijayanagara"

    sample_html = """
    <html><body>
    <table><tr><td>Commoditywise Daily Market Report For 05/12/2026</td></tr></table>
    1] MARKET: HUBBALLI
    <table>
      <tr><td>Maize</td><td>Hybrid</td><td>Average</td><td>500</td><td>Quintal</td><td>2200</td><td>2500</td><td>2350</td></tr>
    </table>
    </body></html>
    """
    parsed = kmv.parse_krama_daily_market_html(sample_html)
    assert parsed["total_items"] == 1
    assert parsed["data"][0]["district"] == "Dharwad"
    assert parsed["data"][0]["market"] == "HUBBALLI"
    assert parsed["data"][0]["modal_price"] == 2350


def test_market_rates_district_filters_and_kannada():
    at = AppTest.from_file(str(ROOT / "views" / "market_rates.py"), default_timeout=60)
    at.session_state["lang"] = "kn"
    at.run()
    assert not at.exception
    # Verify district selector exists and works
    dist_sb = [s for s in at.selectbox if "dist_apmc_filter_dist" in (s.key or "")]
    assert len(dist_sb) == 1
    dist_sb[0].set_value("Dharwad").run()
    assert not at.exception


def test_district_apmc_yesterday_fallback_merge():
    """Verify today's crop prices take priority while missing crops carry forward from yesterday/last date."""
    import krishi_marata_vahini as kmv

    today_batch = {
        "report_date": "06/12/2026",
        "data": [
            {
                "district": "Koppal",
                "market": "KUSTAGI",
                "commodity_en": "Maize",
                "commodity_kn": "ಮೆಕ್ಕೆಜೋಳ {Maize}",
                "variety": "Hybrid",
                "grade": "Average",
                "arrivals": 120,
                "unit": "Quintal",
                "min_price": 3010,
                "max_price": 3200,
                "modal_price": 3113,
                "report_date": "06/12/2026",
            }
        ],
    }
    yesterday_batch = {
        "report_date": "05/12/2026",
        "data": [
            {
                "district": "Koppal",
                "market": "KUSTAGI",
                "commodity_en": "Maize",
                "commodity_kn": "ಮೆಕ್ಕೆಜೋಳ {Maize}",
                "variety": "Hybrid",
                "grade": "Average",
                "arrivals": 90,
                "unit": "Quintal",
                "min_price": 2800,
                "max_price": 3000,
                "modal_price": 2900,
                "report_date": "05/12/2026",
            },
            {
                "district": "Gadag",
                "market": "GADAG",
                "commodity_en": "Onion",
                "commodity_kn": "ಈರುಳ್ಳಿ {Onion}",
                "variety": "Bellary",
                "grade": "Medium",
                "arrivals": 450,
                "unit": "Quintal",
                "min_price": 2900,
                "max_price": 3600,
                "modal_price": 3300,
                "report_date": "05/12/2026",
            },
        ],
    }

    merged = kmv.merge_district_apmc_batches([today_batch, yesterday_batch], target_date="06/12/2026")
    assert merged["report_date"] == "06/12/2026"
    assert merged["today_items_count"] == 1
    assert merged["fallback_items_count"] == 1
    assert merged["total_items"] == 2

    maize = [x for x in merged["data"] if x["commodity_en"] == "Maize"][0]
    assert maize["modal_price"] == 3113
    assert maize["is_today"] is True
    assert maize["report_date"] == "06/12/2026"

    onion = [x for x in merged["data"] if x["commodity_en"] == "Onion"][0]
    assert onion["modal_price"] == 3300
    assert onion["is_today"] is False
    assert onion["report_date"] == "05/12/2026"


def test_cache_staleness_and_apmc_aliases():
    """Verify daily/hourly staleness detection and spelling aliases resolve cleanly."""
    from datetime import timedelta
    import krishi_marata_vahini as kmv

    today = kmv._today_ist_str()
    fresh_ts = kmv._ist_now().isoformat(timespec="seconds")
    stale_ts = (kmv._ist_now() - timedelta(hours=3)).isoformat(timespec="seconds")

    assert kmv._is_cache_stale({"report_date": today, "total_items": 100, "fetched_at": fresh_ts}, target_date=today) is False
    assert kmv._is_cache_stale({"report_date": "01/01/2025", "total_items": 100, "fetched_at": fresh_ts}, target_date=today) is True
    assert kmv._is_cache_stale({"report_date": today, "total_items": 100, "fetched_at": stale_ts}, target_date=today) is True
    assert kmv._is_cache_stale({"report_date": today, "total_items": 0, "fetched_at": fresh_ts}, target_date=today) is True

    expected_aliases = {
        "BELTHANGADI": "Dakshina Kannada",
        "C.R.NAGAR": "Chamarajanagar",
        "C.R.PATNA": "Hassan",
        "DHARWAR": "Dharwad",
        "GOWRIBIDNUR": "Chikkaballapura",
        "HOOVINAHADAGALI": "Vijayanagara",
        "HULIYAR": "Tumakuru",
        "KARTAGI": "Koppal",
        "MUNDAGOD": "Uttara Kannada",
        "NANDAGAD": "Belagavi",
        "PERIYAPATNA": "Mysuru",
        "SANTHESARGUR": "Mysuru",
        "SAVADATTI": "Belagavi",
        "SORABHA": "Shivamogga",
        "SULYA": "Dakshina Kannada",
        "T.NARSIPUR": "Mysuru",
    }
    for mkt, dist in expected_aliases.items():
        assert kmv.resolve_market_district(mkt) == dist


def test_mandi_data_sync_with_live_today_and_yesterday_fallback():
    """Verify mandi_data crop intelligence updates from today's rates or falls back per crop."""
    import krishi_marata_vahini as kmv

    today = kmv._today_ist_str()
    dist_bundle = {
        "data": [
            {"market": "KOLAR", "commodity_en": "Tomato", "variety": "Hybrid", "min_price": 2000, "max_price": 2600, "modal_price": 2400, "report_date": today},
            {"market": "GADAG", "commodity_en": "Onion", "variety": "Bellary", "min_price": 2900, "max_price": 3500, "modal_price": 3250, "report_date": "05/12/2026"},
        ]
    }

    tomato_synced = mandi_data.sync_crop_with_live_krama(mandi_data.get_crop_data("tomato", live=False), dist_bundle=dist_bundle)
    assert tomato_synced["today_modal"] == 2400
    assert tomato_synced["live_is_today"] is True
    assert tomato_synced["live_report_date"] == today

    onion_synced = mandi_data.sync_crop_with_live_krama(mandi_data.get_crop_data("onion", live=False), dist_bundle=dist_bundle)
    assert onion_synced["today_modal"] == 3250
    assert onion_synced["live_is_today"] is False
    assert onion_synced["live_report_date"] == "05/12/2026"

