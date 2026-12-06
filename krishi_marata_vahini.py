"""
Krishi Marata Vahini (ಕೃಷಿ ಮಾರಾಟ ವಾಹಿನಿ) - Government of Karnataka APMC Daily Mandi Rates Integration.
Official Portal: https://www.krama.karnataka.gov.in/Home
Karnataka State Agricultural Marketing Board (KSAMB) / ಕೃಷಿ ಮಾರಾಟ ಇಲಾಖೆ

Extracts and synchronizes day-to-day APMC mandi commodity prices across all 31 districts:
- 122+ agricultural commodities and 288+ varieties
- Cereals, Pulses, Oil Seeds, Fibre Crops, Spices, Vegetables, Fruits, Flowers, Commercial
- Daily Minimum Price, Maximum Price, Modal Price, and Unit
- Live reporting APMC markets count and reporting date
- Full Kannada localization with technical terms in braces {...}
"""

from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import re
import ssl
import sys
import urllib.request

import requests
import urllib3

IST = timezone(timedelta(hours=5, minutes=30))
AUTO_REFRESH_TTL_SECONDS = 3600  # Refresh live KRAMA APMC rates every 1 hour automatically


def _ist_now() -> datetime:
    """Return current time in IST (Asia/Kolkata) regardless of server timezone."""
    return datetime.now(IST)


def _today_ist_str() -> str:
    """Return today's date string in DD/MM/YYYY (IST)."""
    return _ist_now().strftime("%d/%m/%Y")


def _running_under_pytest() -> bool:
    """Avoid unmocked external network calls during offline unit test runs."""
    return bool(os.environ.get("PYTEST_CURRENT_TEST"))


def _is_cache_stale(bundle: dict, target_date: str = None, ttl_seconds: int = AUTO_REFRESH_TTL_SECONDS) -> bool:
    """Return True if cached bundle is missing, for an older date, or past TTL."""
    if not bundle or bundle.get("total_items", 0) <= 0:
        return True
    expected_date = target_date or _today_ist_str()
    if bundle.get("report_date") != expected_date:
        return True
    fetched_at = bundle.get("fetched_at")
    if not fetched_at:
        return True
    try:
        dt = datetime.fromisoformat(str(fetched_at))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=IST)
        age = (_ist_now() - dt).total_seconds()
        return age >= ttl_seconds
    except Exception:
        return True

ROOT_DIR = Path(__file__).resolve().parent
CACHE_FILE = ROOT_DIR / "krama_daily_cache.json"
MARKET_CACHE_FILE = ROOT_DIR / "krama_market_daily_cache.json"

KRAMA_HOME_URL = "https://www.krama.karnataka.gov.in/Home"
KRAMA_KAN_URL = "https://www.krama.karnataka.gov.in/Home_kan.aspx"
KRAMA_REPORTS_URL = "https://www.krama.karnataka.gov.in/Reports/Main_rep"
KRAMA_MSP_URL = "https://www.krama.karnataka.gov.in/Markets/MinimumSupportPrice"
KRAMA_WEEKLY_URL = "https://www.krama.karnataka.gov.in/Markets/WeeklyAnalysis"
KRAMA_NOTIFIED_URL = "https://www.krama.karnataka.gov.in/Markets/NotifiedCommodity"

CAT_KN_MAP = {
    "Cereals": "ಧಾನ್ಯಗಳು {Cereals}",
    "Pulses": "ಕಾಳುಗಳು / ಬೇಳೆಕಾಳು {Pulses}",
    "Oil Seeds": "ಎಣ್ಣೆಕಾಳುಗಳು {Oil Seeds}",
    "Fibre Crops": "ನಾರಿನ ಬೆಳೆಗಳು {Fibre Crops}",
    "Spices": "ಮಸಾಲೆ ಬೆಳೆಗಳು {Spices}",
    "Vegetables": "ತರಕಾರಿಗಳು {Vegetables}",
    "Fruits": "ಹಣ್ಣುಗಳು {Fruits}",
    "Flowers": "ಹೂಗಳು {Flowers}",
    "Commercial Crops": "ವಾಣಿಜ್ಯ ಬೆಳೆಗಳು {Commercial}",
    "Other": "ಇತರೆ ಕೃಷಿ ಉತ್ಪನ್ನಗಳು {Other}"
}


def load_cached_krama_data() -> dict:
    """Load pre-cached day-to-day APMC mandi rates."""
    if CACHE_FILE.exists():
        try:
            with open(CACHE_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {
        "report_date": "02/11/2026",
        "markets_count": 73,
        "source": KRAMA_HOME_URL,
        "title": "Krishi Marata Vahini - Karnataka State Agricultural Marketing Board (KSAMB)",
        "total_items": 0,
        "data": []
    }


def parse_krama_html(html_text: str) -> dict:
    """Parse Krishi Marata Vahini homepage HTML table."""
    m = re.search(r'<table[^>]*latest-price-table[^>]*>(.*?)</table>', html_text, re.I | re.S)
    if not m:
        m = re.search(r'<table[^>]*_ctl0_MainContent_Table2[^>]*>(.*?)</table>', html_text, re.I | re.S)

    if not m:
        return None

    table_content = m.group(1)
    rows = re.findall(r'<tr[^>]*>(.*?)</tr>', table_content, re.I | re.S)

    report_date = "02/11/2026"
    markets_count = 73
    m_date = re.search(r'Markets Reported For.*?(\d{2}/\d{2}/\d{4}).*?(\d+)', html_text, re.I | re.S)
    if m_date:
        report_date = m_date.group(1)
        rep_cnt = int(m_date.group(2))
        if rep_cnt > 0:
            markets_count = rep_cnt

    current_category = "Cereals"
    current_commodity = "Wheat / ಗೋಧಿ"

    items = []

    for r in rows:
        cells = re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', r, re.I | re.S)
        clean = [re.sub(r'<[^>]+>', '', c).strip().replace('&nbsp;', ' ') for c in cells]
        clean = [c for c in clean if c]
        if not clean:
            continue

        if len(clean) == 1:
            txt = clean[0]
            if "Markets Reported For" in txt or txt in ["Commodity", "Minimum Price", "Maximum Price"]:
                continue
            if txt in ["Cereals", "Pulses", "Oil Seeds", "Fibre Crops", "Spices", "Fruits", "Vegetables", "Other", "Commercial Crops", "Medicinal Crops", "Flowers"]:
                current_category = txt
            elif "/" in txt or not any(char.isdigit() for char in txt):
                current_commodity = txt
        elif len(clean) >= 3:
            var_name = clean[0]
            min_p = clean[1].replace(',', '')
            max_p = clean[2].replace(',', '')
            if min_p.isdigit() and max_p.isdigit():
                min_val = int(min_p)
                max_val = int(max_p)
                modal_val = int((min_val + max_val) / 2)

                comm_parts = current_commodity.split('/')
                comm_en = comm_parts[0].strip()
                comm_kn = comm_parts[1].strip() if len(comm_parts) > 1 else comm_en

                clean_var = var_name.replace('(*)', '').strip()
                var_parts = clean_var.split('/')
                var_en = var_parts[0].strip()
                var_kn = var_parts[1].strip() if len(var_parts) > 1 else var_en

                unit_str = "₹ / ಕ್ವಿಂಟಾಲ್"
                if "1000" in comm_en:
                    unit_str = "₹ / 1000 ಕಾಯಿಗಳು"
                elif "Each" in comm_en or "ಪ್ರಾಣಿ" in comm_kn:
                    unit_str = "₹ / ಪ್ರತಿ ಪ್ರಾಣಿ"

                items.append({
                    "category_en": current_category,
                    "category_kn": CAT_KN_MAP.get(current_category, current_category),
                    "commodity_en": comm_en,
                    "commodity_kn": comm_kn,
                    "variety_en": var_en,
                    "variety_kn": var_kn,
                    "variety_raw": var_name,
                    "min_price": min_val,
                    "max_price": max_val,
                    "modal_price": modal_val,
                    "unit": unit_str,
                    "report_date": report_date
                })

    return {
        "report_date": report_date,
        "markets_count": markets_count,
        "source": KRAMA_HOME_URL,
        "title": "Krishi Marata Vahini - Karnataka State Agricultural Marketing Board (KSAMB)",
        "total_items": len(items),
        "data": items
    }


def fetch_latest_krama_prices(force_refresh: bool = False) -> dict:
    """
    Fetch daily day-to-day APMC prices from Krishi Marata Vahini.
    Automatically refreshes once per hour (or whenever cached report_date != today IST),
    and carries forward yesterday/last-date prices for any crop not listed in today's table.
    """
    cached = load_cached_krama_data()
    today_str = _today_ist_str()
    should_fetch = force_refresh or (
        not _running_under_pytest() and _is_cache_stale(cached, target_date=today_str)
    )

    if should_fetch:
        try:
            urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
            resp = requests.get(
                KRAMA_HOME_URL,
                headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) KrushiNudi/2.0"},
                timeout=8,
                verify=False,
            )
            if resp.status_code == 200:
                html_data = resp.text
                m_rep = re.search(r'Markets Reported For.*?(\d{2}/\d{2}/\d{4}).*?(\d+)', html_data, re.I | re.S)
                live_reported_today = int(m_rep.group(2)) if m_rep else 0

                parsed = parse_krama_html(html_data)
                if parsed and parsed.get("total_items", 0) > 50:
                    # Preserve realistic active APMC count if portal shows 0 markets reported so far today
                    if live_reported_today == 0:
                        parsed["markets_count"] = max(cached.get("markets_count", 73), 73)
                    parsed["live_reported_markets"] = live_reported_today
                    parsed["fetched_at"] = _ist_now().isoformat(timespec="seconds")

                    # Sync/read DailyMar to accurately tag which commodities traded today vs last reported date
                    dm_cached = (
                        load_cached_district_apmc_data()
                        if _running_under_pytest()
                        else fetch_district_apmc_daily_prices(force_refresh=force_refresh)
                    )
                    dm_today_comms = {
                        x.get("commodity_en", "").strip().lower()
                        for x in dm_cached.get("data", [])
                        if x.get("report_date") == parsed.get("report_date")
                    }
                    dm_last_date_by_comm = {}
                    for x in dm_cached.get("data", []):
                        ck = x.get("commodity_en", "").strip().lower()
                        rd = x.get("report_date", "")
                        if ck and rd and ck not in dm_last_date_by_comm:
                            dm_last_date_by_comm[ck] = rd

                    # Carry forward any crop/variety from prior cache missing in today's Home table
                    cached_by_key = {
                        (x.get("commodity_en", "").lower(), x.get("variety_en", "").lower()): x
                        for x in cached.get("data", [])
                    }
                    live_keys = set()
                    today_updated = 0
                    fallback_carried = 0

                    for item in parsed["data"]:
                        key = (item["commodity_en"].lower(), item["variety_en"].lower())
                        live_keys.add(key)
                        ck = item["commodity_en"].lower()
                        prev = cached_by_key.get(key)
                        traded_today = (
                            live_reported_today > 0
                            and "(*)" not in item.get("variety_raw", "")
                        ) or (ck in dm_today_comms)

                        if traded_today:
                            item["is_today"] = True
                            item["price_source"] = "today"
                            today_updated += 1
                        else:
                            # Crop wasn't reported today -> keep KRAMA's latest/yesterday price and record last date
                            last_dt = dm_last_date_by_comm.get(ck)
                            if not last_dt and prev and prev.get("min_price") == item["min_price"] and prev.get("max_price") == item["max_price"]:
                                last_dt = prev.get("report_date")
                            if last_dt:
                                item["report_date"] = last_dt
                            item["is_today"] = (item["report_date"] == today_str and live_reported_today > 0)
                            item["price_source"] = "today" if item["is_today"] else "last_report"
                            if item["is_today"]:
                                today_updated += 1
                            else:
                                fallback_carried += 1

                    # Preserve any extra crops/varieties from yesterday's cache absent from today's table
                    for key, prev_item in cached_by_key.items():
                        if key not in live_keys:
                            carried = dict(prev_item)
                            carried["is_today"] = False
                            carried["price_source"] = "last_report"
                            parsed["data"].append(carried)
                            fallback_carried += 1

                    parsed["total_items"] = len(parsed["data"])
                    parsed["today_items_count"] = today_updated
                    parsed["fallback_items_count"] = fallback_carried

                    try:
                        with open(CACHE_FILE, "w", encoding="utf-8") as f:
                            json.dump(parsed, f, ensure_ascii=False, indent=2)
                    except Exception:
                        pass
                    return parsed
        except Exception:
            pass

    return cached


def get_krama_categories(data_list: list = None) -> list:
    """Get unique categories with English and Kannada labels."""
    if data_list is None:
        data_list = load_cached_krama_data().get("data", [])

    cats = []
    seen = set()
    for item in data_list:
        c_en = item["category_en"]
        if c_en not in seen:
            seen.add(c_en)
            cats.append({
                "category_en": c_en,
                "category_kn": item["category_kn"],
                "count": sum(1 for x in data_list if x["category_en"] == c_en)
            })
    return cats


def get_krama_commodities(category_en: str = "All", data_list: list = None) -> list:
    """Get unique commodities for a selected category."""
    if data_list is None:
        data_list = load_cached_krama_data().get("data", [])

    if category_en and category_en != "All":
        filtered = [x for x in data_list if x["category_en"] == category_en]
    else:
        filtered = data_list

    comm_map = {}
    for item in filtered:
        c_en = item["commodity_en"]
        if c_en not in comm_map:
            comm_map[c_en] = {
                "commodity_en": c_en,
                "commodity_kn": item["commodity_kn"],
                "category_en": item["category_en"],
                "variety_count": 0,
                "min_price": item["min_price"],
                "max_price": item["max_price"],
                "modal_price": item["modal_price"],
            }
        comm_map[c_en]["variety_count"] += 1
        comm_map[c_en]["min_price"] = min(comm_map[c_en]["min_price"], item["min_price"])
        comm_map[c_en]["max_price"] = max(comm_map[c_en]["max_price"], item["max_price"])

    return sorted(list(comm_map.values()), key=lambda x: x["commodity_en"])


def search_krama_prices(
    category_en: str = "All",
    commodity_en: str = "All",
    search_query: str = "",
    sort_by: str = "modal_desc",
    data_list: list = None
) -> list:
    """
    Search and filter daily APMC crops from Krishi Marata Vahini.
    sort_by options:
    - 'modal_desc': Highest modal rate first
    - 'modal_asc': Lowest modal rate first
    - 'spread_desc': Highest price spread (max - min) first
    - 'name_asc': Alphabetical by commodity name
    """
    if data_list is None:
        data_list = load_cached_krama_data().get("data", [])

    results = list(data_list)

    # 1. Filter by category
    if category_en and category_en != "All":
        results = [x for x in results if x["category_en"] == category_en]

    # 2. Filter by commodity
    if commodity_en and commodity_en != "All":
        results = [x for x in results if x["commodity_en"] == commodity_en]

    # 3. Filter by text search
    if search_query and search_query.strip():
        q = search_query.strip().lower()
        results = [
            x for x in results
            if q in x["commodity_en"].lower()
            or q in x["commodity_kn"].lower()
            or q in x["variety_en"].lower()
            or q in x["variety_kn"].lower()
            or q in x["category_en"].lower()
            or q in x["category_kn"].lower()
        ]

    # 4. Sorting
    if sort_by == "modal_desc":
        results.sort(key=lambda x: x["modal_price"], reverse=True)
    elif sort_by == "modal_asc":
        results.sort(key=lambda x: x["modal_price"])
    elif sort_by == "spread_desc":
        results.sort(key=lambda x: (x["max_price"] - x["min_price"]), reverse=True)
    elif sort_by == "name_asc":
        results.sort(key=lambda x: (x["commodity_en"], x["variety_en"]))

    return results


def get_spotlight_crops(data_list: list = None) -> list:
    """
    Return key highlighted Karnataka commercial & staple crops with today's APMC modal rate.
    """
    if data_list is None:
        data_list = load_cached_krama_data().get("data", [])

    spotlight_names = [
        ("Paddy", "Sona"),
        ("Ragi", ""),
        ("Maize", "Hybrid"),
        ("Tur", "Red"),
        ("Cotton", "DCH-32"),
        ("Arecanut", "Rashi"),
        ("Dry Chillies", "Byadgi"),
        ("Groundnut", ""),
        ("Onion", ""),
        ("Tomato", ""),
        ("Copra", ""),
        ("Jaggery", "")
    ]

    spotlights = []
    for comm_sub, var_sub in spotlight_names:
        matches = [
            x for x in data_list
            if comm_sub.lower() in x["commodity_en"].lower()
            and (not var_sub or var_sub.lower() in x["variety_en"].lower())
        ]
        if matches:
            spotlights.append(matches[0])

    return spotlights


# ==============================================================================
# DISTRICT-WISE & MARKET-WISE DAY-TO-DAY APMC DAILY RATES (KRAMA DailyMar)
# ==============================================================================

KRAMA_MAIN_REP_URL = "https://www.krama.karnataka.gov.in/Reports/Main_rep"

MARKET_TO_DISTRICT = {
    "BAGALKOT": "Bagalkote",
    "BAGALKOTE": "Bagalkote",
    "BILAGI": "Bagalkote",
    "HUNGUND": "Bagalkote",
    "JAMKHANDI": "Bagalkote",
    "MUDHOL": "Bagalkote",
    "BADAMI": "Bagalkote",
    "ILKAL": "Bagalkote",
    "MAHALINGAPUR": "Bagalkote",
    "BALLARI": "Ballari",
    "KAMPLI": "Ballari",
    "SIRUGUPPA": "Ballari",
    "KURUGODU": "Ballari",
    "SANDURU": "Ballari",
    "HAGARI BOMMANA HALLI": "Vijayanagara",
    "KOTTUR": "Vijayanagara",
    "HARAPANAHALLI": "Vijayanagara",
    "HOSAPETE": "Vijayanagara",
    "KUDLIGI": "Vijayanagara",
    "HUVINA HADAGALI": "Vijayanagara",
    "HOOVINAHADAGALI": "Vijayanagara",
    "BELAGAVI": "Belagavi",
    "BAILHONGAL": "Belagavi",
    "CHIKKODI": "Belagavi",
    "GOKAK": "Belagavi",
    "ATHANI": "Belagavi",
    "KUDCHI": "Belagavi",
    "NIPPANI": "Belagavi",
    "RAMDURGA": "Belagavi",
    "RAMDURG": "Belagavi",
    "SAUNDATTI": "Belagavi",
    "SAVADATTI": "Belagavi",
    "SANKESHWAR": "Belagavi",
    "HUKKERI": "Belagavi",
    "YARAGATTI": "Belagavi",
    "RAIBAG": "Belagavi",
    "KHANAPUR": "Belagavi",
    "NANDGAD": "Belagavi",
    "NANDAGAD": "Belagavi",
    "BENGALURU": "Bengaluru Urban",
    "BINNY MILL (F&V)": "Bengaluru Urban",
    "BINNY MILL": "Bengaluru Urban",
    "KR PURAM": "Bengaluru Urban",
    "DODDABALLAPUR": "Bengaluru Rural",
    "HOSKOTE": "Bengaluru Rural",
    "DEVANAHALLI": "Bengaluru Rural",
    "NELAMANGALA": "Bengaluru Rural",
    "BIDAR": "Bidar",
    "BASAVAKALYANA": "Bidar",
    "BASAVAKALYAN": "Bidar",
    "BHALKI": "Bidar",
    "HUMNABAD": "Bidar",
    "AURAD": "Bidar",
    "CHAMARAJANAGARA": "Chamarajanagar",
    "CHAMARAJANAGAR": "Chamarajanagar",
    "C.R.NAGAR": "Chamarajanagar",
    "GUNDLUPET": "Chamarajanagar",
    "KOLLEGAL": "Chamarajanagar",
    "BAGEPALLI": "Chikkaballapura",
    "CHIKKABALLAPURA": "Chikkaballapura",
    "CHINTAMANI": "Chikkaballapura",
    "GOWRIBIDANUR": "Chikkaballapura",
    "GOWRIBIDNUR": "Chikkaballapura",
    "SIDLAGHATTA": "Chikkaballapura",
    "KADUR": "Chikkamagaluru",
    "CHIKKAMAGALURU": "Chikkamagaluru",
    "TARIKERE": "Chikkamagaluru",
    "KOPPA": "Chikkamagaluru",
    "MUDIGERE": "Chikkamagaluru",
    "SRINGERI": "Chikkamagaluru",
    "HIRIYUR": "Chitradurga",
    "HOLALKERE": "Chitradurga",
    "CHALLAKERE": "Chitradurga",
    "CHITRADURGA": "Chitradurga",
    "HOSADURGA": "Chitradurga",
    "MOLAKALMURU": "Chitradurga",
    "BANTWALA": "Dakshina Kannada",
    "PUTTUR": "Dakshina Kannada",
    "MANGALURU": "Dakshina Kannada",
    "BELTHANGADY": "Dakshina Kannada",
    "BELTHANGADI": "Dakshina Kannada",
    "SULLIA": "Dakshina Kannada",
    "SULYA": "Dakshina Kannada",
    "DAVANAGERE": "Davanagere",
    "HONNALI": "Davanagere",
    "JAGALUR": "Davanagere",
    "CHANNAGIRI": "Davanagere",
    "HARIHARA": "Davanagere",
    "NYAMATHI": "Davanagere",
    "HUBBALLI": "Dharwad",
    "DHARWAD": "Dharwad",
    "DHARWAR": "Dharwad",
    "KALGHATGI": "Dharwad",
    "KUNDGOL": "Dharwad",
    "ANNIGERI": "Dharwad",
    "NAVALGUND": "Dharwad",
    "GADAG": "Gadag",
    "LAXMESHWAR": "Gadag",
    "LAKSHMESHWAR": "Gadag",
    "MUNDARGI": "Gadag",
    "RONA": "Gadag",
    "RON": "Gadag",
    "NARGUND": "Gadag",
    "SHIRHATTI": "Gadag",
    "ARASIKERE": "Hassan",
    "HASSAN": "Hassan",
    "BELUR": "Hassan",
    "CHANNARAYAPATNA": "Hassan",
    "C.R.PATNA": "Hassan",
    "HOLENARASIPURA": "Hassan",
    "SAKALESHAPURA": "Hassan",
    "ARKALGUD": "Hassan",
    "HANGAL": "Haveri",
    "HAVERI": "Haveri",
    "RANIBENNUR": "Haveri",
    "BYADGI": "Haveri",
    "HIREKERUR": "Haveri",
    "SAVANUR": "Haveri",
    "SHIGGAON": "Haveri",
    "CHINCOLI": "Kalaburagi",
    "CHINCHOLI": "Kalaburagi",
    "KALABURAGI": "Kalaburagi",
    "ALAND": "Kalaburagi",
    "AFZALPUR": "Kalaburagi",
    "CHITTAPUR": "Kalaburagi",
    "JEVARGI": "Kalaburagi",
    "SEDAM": "Kalaburagi",
    "GONIKOPPAL": "Kodagu",
    "MADIKERI": "Kodagu",
    "SOMWARPET": "Kodagu",
    "KUSHALNAGAR": "Kodagu",
    "BANGARPET": "Kolar",
    "MALUR": "Kolar",
    "SRINIVASPUR": "Kolar",
    "KOLAR": "Kolar",
    "MULBAGAL": "Kolar",
    "GANGAVATI": "Koppal",
    "GANGAVATHI": "Koppal",
    "KANAKAGIRI": "Koppal",
    "KUSTAGI": "Koppal",
    "KUSHTAGI": "Koppal",
    "KOPPAL": "Koppal",
    "YELBURGA": "Koppal",
    "KARATAGI": "Koppal",
    "KARTAGI": "Koppal",
    "K.R.PET": "Mandya",
    "KRISHNARAJPET": "Mandya",
    "MANDYA": "Mandya",
    "PANDAVAPURA": "Mandya",
    "MADDUR": "Mandya",
    "MALAVALLI": "Mandya",
    "NAGAMANGALA": "Mandya",
    "SRIRANGAPATNA": "Mandya",
    "MYSURU": "Mysuru",
    "NANJANGUD": "Mysuru",
    "YARAHALLI": "Mysuru",
    "HUNSUR": "Mysuru",
    "K.R.NAGAR": "Mysuru",
    "PIRIYAPATNA": "Mysuru",
    "PERIYAPATNA": "Mysuru",
    "SANTHESARGUR": "Mysuru",
    "T.NARASIPURA": "Mysuru",
    "T.NARSIPUR": "Mysuru",
    "LINGASARGUR": "Raichur",
    "LINGSUGUR": "Raichur",
    "MASKI": "Raichur",
    "RAICHUR": "Raichur",
    "SINDHANUR": "Raichur",
    "MANVI": "Raichur",
    "DEVADURGA": "Raichur",
    "RAMANAGARA": "Ramanagara",
    "CHANNAPATNA": "Ramanagara",
    "KANAKAPURA": "Ramanagara",
    "MAGADI": "Ramanagara",
    "SHIKARIPUR": "Shivamogga",
    "SHIKARIPURA": "Shivamogga",
    "TIRTHAHALLI": "Shivamogga",
    "THIRTHAHALLI": "Shivamogga",
    "SHIVAMOGGA": "Shivamogga",
    "BHADRAVATHI": "Shivamogga",
    "SAGAR": "Shivamogga",
    "SORABA": "Shivamogga",
    "SORABHA": "Shivamogga",
    "MADHUGIRI": "Tumakuru",
    "TUMAKURU": "Tumakuru",
    "TIPTUR": "Tumakuru",
    "SIRA": "Tumakuru",
    "GUBBI": "Tumakuru",
    "KUNIGAL": "Tumakuru",
    "PAVAGADA": "Tumakuru",
    "TURUVEKERE": "Tumakuru",
    "KORATAGERE": "Tumakuru",
    "HULIYAR": "Tumakuru",
    "KUNDAPUR": "Udupi",
    "UDIPI": "Udupi",
    "KARKALA": "Udupi",
    "HALIYALA": "Uttara Kannada",
    "HONNAVAR": "Uttara Kannada",
    "KUMTA": "Uttara Kannada",
    "SIRSI": "Uttara Kannada",
    "YELLAPURA": "Uttara Kannada",
    "KARWAR": "Uttara Kannada",
    "SIDDAPUR": "Uttara Kannada",
    "MUNDGOD": "Uttara Kannada",
    "MUNDAGOD": "Uttara Kannada",
    "TALIKOTE": "Vijayapura",
    "VIJAYAPURA": "Vijayapura",
    "INDI": "Vijayapura",
    "MUDDEBIHAL": "Vijayapura",
    "SINDAGI": "Vijayapura",
    "BASAVANA BAGEWADI": "Vijayapura",
    "YADGIR": "Yadgir",
    "SHAHAPUR": "Yadgir",
    "SHORAPUR": "Yadgir",
}


def resolve_market_district(market_name: str) -> str:
    """Resolve an APMC market yard name to its Karnataka district."""
    clean = re.sub(r"\s+", " ", (market_name or "").strip().upper())
    if clean in MARKET_TO_DISTRICT:
        return MARKET_TO_DISTRICT[clean]
    for key, dist in MARKET_TO_DISTRICT.items():
        if key in clean or clean in key:
            return dist
    try:
        import karnataka_hoblis_data as kh
        for dist, taluks in kh.KARNATAKA_HOBLIS.items():
            for taluk in taluks:
                if taluk.upper() in clean or clean in taluk.upper():
                    return dist
    except Exception:
        pass
    return "Other / State"


def _commodity_kn_lookup() -> dict[str, str]:
    """Build English -> Kannada commodity lookup from cached KRAMA commodities."""
    lookup: dict[str, str] = {}
    for item in load_cached_krama_data().get("data", []):
        c_en = item.get("commodity_en", "").strip().lower()
        c_kn = item.get("commodity_kn", "").strip()
        if c_en and c_kn and c_en not in lookup:
            lookup[c_en] = c_kn
    # Extra common KRAMA spellings
    lookup.setdefault("cucumbar", "ಸೌತೆಕಾಯಿ")
    lookup.setdefault("green chilly", "ಹಸಿ ಮೆಣಸಿನಕಾಯಿ")
    lookup.setdefault("ladies finger", "ಬೆಂಡೆಕಾಯಿ")
    lookup.setdefault("raddish", "ಮೂಲಂಗಿ")
    lookup.setdefault("ridgeguard", "ಹೀರೆಕಾಯಿ")
    lookup.setdefault("bitter gourd", "ಹಾಗಲಕಾಯಿ")
    lookup.setdefault("bottle gourd", "ಸೋರೆಕಾಯಿ")
    lookup.setdefault("snake gourd", "ಪಡವಲಕಾಯಿ")
    lookup.setdefault("ashgourd", "ಬೂದುಗುಂಬಳಕಾಯಿ")
    lookup.setdefault("knool-khol", "ನವಿಲುಕೋಸು")
    lookup.setdefault("sweet potato", "ಗೆಣಸು")
    lookup.setdefault("arecanut", "ಅಡಿಕೆ")
    lookup.setdefault("coconut", "ತೆಂಗಿನಕಾಯಿ")
    lookup.setdefault("tur", "ತೊಗರಿ")
    lookup.setdefault("paddy", "ಭತ್ತ")
    lookup.setdefault("maize", "ಮೆಕ್ಕೆಜೋಳ")
    lookup.setdefault("bajra", "ಸಜ್ಜೆ")
    lookup.setdefault("jowar", "ಜೋಳ")
    lookup.setdefault("ragi", "ರಾಗಿ")
    lookup.setdefault("cotton", "ಹತ್ತಿ")
    lookup.setdefault("groundnut", "ಶೇಂಗಾ")
    lookup.setdefault("sunflower", "ಸೂರ್ಯಕಾಂತಿ")
    lookup.setdefault("onion", "ಈರುಳ್ಳಿ")
    lookup.setdefault("tomato", "ಟೊಮೆಟೊ")
    lookup.setdefault("potato", "ಆಲೂಗಡ್ಡೆ")
    return lookup


def _parse_int_safe(val: str, default: int = 0) -> int:
    digits = re.sub(r"[^\d]", "", str(val or ""))
    return int(digits) if digits else default


def parse_krama_daily_market_html(html_text: str, report_date: str = "") -> dict:
    """
    Parse KRAMA Marketwise Daily Report (DailyMar) HTML containing every APMC yard
    and every commodity traded on that date.
    """
    if not report_date:
        m_dt = re.search(r"For\s+(\d{2}/\d{2}/\d{4})", html_text, re.I)
        report_date = m_dt.group(1) if m_dt else ""

    comm_kn_map = _commodity_kn_lookup()
    parts = re.split(r"\d+\s*\]\s*MARKET:\s*([^<\n\r]+)", html_text, flags=re.I)

    items = []
    markets_seen = set()
    districts_seen = set()

    for i in range(1, len(parts), 2):
        mkt_name = re.sub(r"\s+", " ", parts[i]).replace("&amp;", "&").strip()
        block = parts[i + 1] if i + 1 < len(parts) else ""
        district = resolve_market_district(mkt_name)
        markets_seen.add(mkt_name)
        if district != "Other / State":
            districts_seen.add(district)

        for row in re.findall(r"<tr[^>]*>(.*?)</tr>", block, re.I | re.S):
            cells = [
                re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", c)).replace("&nbsp;", " ").replace("&amp;", "&").strip()
                for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", row, re.I | re.S)
            ]
            if len(cells) < 8:
                continue
            min_s = cells[5].replace(",", "")
            max_s = cells[6].replace(",", "")
            if not (min_s.isdigit() and max_s.isdigit()):
                continue

            comm_en = cells[0]
            variety = cells[1]
            grade = cells[2]
            arrivals = _parse_int_safe(cells[3], 0)
            unit = cells[4] or "Quintal"
            min_p = int(min_s)
            max_p = int(max_s)
            mod_s = cells[7].replace(",", "")
            modal_p = int(mod_s) if mod_s.isdigit() else int((min_p + max_p) / 2)

            c_kn = comm_kn_map.get(comm_en.lower())
            if not c_kn:
                for k_en, v_kn in comm_kn_map.items():
                    if k_en in comm_en.lower() or comm_en.lower() in k_en:
                        c_kn = v_kn
                        break

            items.append({
                "district": district,
                "market": mkt_name,
                "commodity_en": comm_en,
                "commodity_kn": f"{c_kn} {{{comm_en}}}" if c_kn else comm_en,
                "variety": variety,
                "grade": grade,
                "arrivals": arrivals,
                "unit": unit,
                "min_price": min_p,
                "max_price": max_p,
                "modal_price": modal_p,
                "report_date": report_date,
            })

    return {
        "report_date": report_date,
        "markets_count": len(markets_seen),
        "districts_count": len(districts_seen),
        "total_items": len(items),
        "source": "https://www.krama.karnataka.gov.in/reports/DailyMar",
        "data": items,
    }


def load_cached_district_apmc_data() -> dict:
    """Load cached district/market-wise daily APMC data."""
    if MARKET_CACHE_FILE.exists():
        try:
            with open(MARKET_CACHE_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {
        "report_date": "05/12/2026",
        "markets_count": 0,
        "districts_count": 0,
        "total_items": 0,
        "source": KRAMA_MAIN_REP_URL,
        "data": [],
    }


def _extract_hidden_inputs(html_text: str) -> dict[str, str]:
    hiddens: dict[str, str] = {}
    for tag in re.findall(r'<input[^>]*type=["\']hidden["\'][^>]*>', html_text, re.I):
        nm = re.search(r'name=["\']([^"\']+)["\']', tag, re.I)
        vl = re.search(r'value=["\']([^"\']*)["\']', tag, re.I)
        if nm:
            hiddens[nm.group(1)] = vl.group(1) if vl else ""
    return hiddens


def _resolve_latest_krama_date(sess: requests.Session) -> str:
    """Read latest reporting date from KRAMA homepage, falling back to today's DD/MM/YYYY."""
    try:
        r_home = sess.get(KRAMA_HOME_URL, timeout=6, verify=False)
        m_dt = re.search(r"Lbl_CurDate[^>]*>\s*(?:<b>)?(\d{2}/\d{2}/\d{4})", r_home.text, re.I)
        if m_dt:
            return m_dt.group(1)
    except Exception:
        pass
    return datetime.now().strftime("%d/%m/%Y")


def _fetch_single_krama_daily_market_date(sess: requests.Session, date_str: str) -> dict:
    """Query KRAMA DailyMar for a single DD/MM/YYYY date and parse all APMC yards."""
    try:
        r1 = sess.get(KRAMA_MAIN_REP_URL, timeout=8, verify=False)
        if r1.status_code != 200:
            return {"report_date": date_str, "markets_count": 0, "districts_count": 0, "total_items": 0, "data": []}
        hiddens = _extract_hidden_inputs(r1.text)
        hiddens["_ctl0:MainContent:TxtDate"] = date_str
        hiddens["_ctl0:MainContent:RadBtnSel"] = "M"
        hiddens["_ctl0:MainContent:BtnRep"] = "Submit"

        r2 = sess.post(
            KRAMA_MAIN_REP_URL,
            data=hiddens,
            headers={"Referer": KRAMA_MAIN_REP_URL},
            timeout=10,
            verify=False,
        )
        cbs = re.findall(r'<input[^>]*type=["\']checkbox["\'][^>]*name=["\']([^"\']+)["\']', r2.text, re.I)
        if r2.status_code == 200 and cbs:
            h2 = _extract_hidden_inputs(r2.text)
            h2[cbs[0]] = "on"
            h2["_ctl0:MainContent:BtnRep"] = "View Report"
            r3 = sess.post(
                r2.url,
                data=h2,
                headers={"Referer": r2.url},
                timeout=14,
                verify=False,
            )
            if r3.status_code == 200:
                return parse_krama_daily_market_html(r3.text, report_date=date_str)
    except Exception:
        pass
    return {"report_date": date_str, "markets_count": 0, "districts_count": 0, "total_items": 0, "data": []}


def merge_district_apmc_batches(batches_newest_first: list[dict], target_date: str) -> dict:
    """
    Merge multiple DailyMar date batches ordered newest -> oldest.
    For every (APMC market, commodity, variety, grade) present on target_date, keeps target_date live prices.
    For any crop/market lot missing on target_date, automatically carries forward yesterday's or the
    most recent available date's report with its exact original report_date preserved.
    """
    merged_by_key: dict[tuple, dict] = {}
    today_count = 0
    fallback_count = 0
    dates_covered: list[str] = []
    markets_seen = set()
    districts_seen = set()

    for batch in batches_newest_first:
        rows = batch.get("data", []) if batch else []
        if not rows:
            continue
        batch_date = batch.get("report_date", "")
        is_target_day = (batch_date == target_date)
        added_this_batch = 0

        for raw in rows:
            row = dict(raw)
            row_date = row.get("report_date") or batch_date
            key = (
                (row.get("market") or "").strip().upper(),
                (row.get("commodity_en") or "").strip().lower(),
                (row.get("variety") or "").strip().lower(),
                (row.get("grade") or "").strip().lower(),
            )
            if key in merged_by_key:
                continue

            row["report_date"] = row_date
            row["is_today"] = is_target_day
            row["price_source"] = "today" if is_target_day else "last_report"
            merged_by_key[key] = row
            added_this_batch += 1

            markets_seen.add(row.get("market", ""))
            dist = row.get("district", "Other / State")
            if dist != "Other / State":
                districts_seen.add(dist)

            if is_target_day:
                today_count += 1
            else:
                fallback_count += 1

        if added_this_batch > 0 and batch_date and batch_date not in dates_covered:
            dates_covered.append(batch_date)

    items = list(merged_by_key.values())
    fallback_dates = [d for d in dates_covered if d != target_date]
    latest_full = fallback_dates[0] if (today_count < 100 and fallback_dates) else (dates_covered[0] if dates_covered else target_date)

    return {
        "report_date": target_date,
        "latest_full_report_date": latest_full,
        "dates_covered": dates_covered,
        "markets_count": len(markets_seen),
        "districts_count": len(districts_seen),
        "total_items": len(items),
        "today_items_count": today_count,
        "fallback_items_count": fallback_count,
        "source": "https://www.krama.karnataka.gov.in/reports/DailyMar",
        "fetched_at": _ist_now().isoformat(timespec="seconds"),
        "data": items,
    }


def fetch_district_apmc_daily_prices(date_str: str = None, force_refresh: bool = False) -> dict:
    """
    Fetch day-to-day market-wise & district-wise APMC crop rates from Krishi Marata Vahini.
    - Auto-refreshes live every day (and hourly via TTL) when not running under pytest.
    - If today (or date_str) is missing a crop or market, automatically carries forward
      yesterday's / last reported date's rates per (market, crop, variety, grade).
    """
    cached = load_cached_district_apmc_data()
    target_date = date_str or _today_ist_str()

    should_fetch = force_refresh or (
        not _running_under_pytest()
        and (
            _is_cache_stale(cached, target_date=target_date)
            or (date_str is not None and date_str != cached.get("report_date"))
        )
    )

    if not should_fetch and cached.get("total_items", 0) > 0:
        return cached

    if should_fetch:
        try:
            urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
            sess = requests.Session()
            sess.headers.update({"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) KrushiNudi/2.0"})

            try:
                target_dt = datetime.strptime(target_date, "%d/%m/%Y")
            except Exception:
                target_date = _today_ist_str()
                target_dt = datetime.strptime(target_date, "%d/%m/%Y")

            batches: list[dict] = []
            seen_keys = set()
            seen_mkts = set()
            seen_dists = set()

            for offset in range(0, 7):
                d_str = (target_dt - timedelta(days=offset)).strftime("%d/%m/%Y")
                batch = _fetch_single_krama_daily_market_date(sess, d_str)
                if batch and batch.get("total_items", 0) > 0:
                    batches.append(batch)
                    for row in batch["data"]:
                        seen_keys.add((
                            (row.get("market") or "").strip().upper(),
                            (row.get("commodity_en") or "").strip().lower(),
                            (row.get("variety") or "").strip().lower(),
                            (row.get("grade") or "").strip().lower(),
                        ))
                        seen_mkts.add(row.get("market", ""))
                        if row.get("district") != "Other / State":
                            seen_dists.add(row.get("district"))

                # Always inspect at least today (0) + yesterday (1) for missing crop fallback,
                # then stop once we have broad statewide APMC coverage.
                if offset >= 1 and len(seen_keys) >= 350 and len(seen_mkts) >= 50 and len(seen_dists) >= 20:
                    break

            if batches:
                merged = merge_district_apmc_batches(batches, target_date=target_date)
                # Preserve anything from prior cache only if still sparse (< 200 items)
                if merged["total_items"] < 200 and cached.get("data"):
                    merged = merge_district_apmc_batches([merged, cached], target_date=target_date)

                if merged["total_items"] > 0:
                    try:
                        with open(MARKET_CACHE_FILE, "w", encoding="utf-8") as f:
                            json.dump(merged, f, ensure_ascii=False, indent=2)
                    except Exception:
                        pass
                    return merged
        except Exception:
            pass

    return cached


def get_district_apmc_markets(district: str = "All", data_list: list = None) -> list[str]:
    """Return sorted APMC markets present in the dataset for a given district."""
    if data_list is None:
        data_list = load_cached_district_apmc_data().get("data", [])
    if district and district != "All":
        mkts = {x["market"] for x in data_list if x.get("district") == district}
    else:
        mkts = {x["market"] for x in data_list}
    return sorted(mkts)


def get_district_apmc_commodities(district: str = "All", market: str = "All", data_list: list = None) -> list[str]:
    """Return sorted commodities marketed in the selected district/APMC yard."""
    if data_list is None:
        data_list = load_cached_district_apmc_data().get("data", [])
    rows = data_list
    if district and district != "All":
        rows = [x for x in rows if x.get("district") == district]
    if market and market != "All":
        rows = [x for x in rows if x.get("market") == market]
    return sorted({x["commodity_en"] for x in rows})


def search_district_apmc_prices(
    district: str = "All",
    market: str = "All",
    commodity: str = "All",
    search_query: str = "",
    sort_by: str = "modal_desc",
    data_list: list = None,
) -> list[dict]:
    """Filter and sort day-to-day district & APMC market crop prices."""
    if data_list is None:
        data_list = load_cached_district_apmc_data().get("data", [])

    results = list(data_list)
    if district and district != "All":
        results = [x for x in results if x.get("district") == district]
    if market and market != "All":
        results = [x for x in results if x.get("market") == market]
    if commodity and commodity != "All":
        results = [x for x in results if x.get("commodity_en") == commodity]

    if search_query and search_query.strip():
        q = search_query.strip().lower()
        results = [
            x for x in results
            if q in x.get("commodity_en", "").lower()
            or q in x.get("commodity_kn", "").lower()
            or q in x.get("variety", "").lower()
            or q in x.get("market", "").lower()
            or q in x.get("district", "").lower()
        ]

    if sort_by == "modal_desc":
        results.sort(key=lambda x: x["modal_price"], reverse=True)
    elif sort_by == "modal_asc":
        results.sort(key=lambda x: x["modal_price"])
    elif sort_by == "arrivals_desc":
        results.sort(key=lambda x: x.get("arrivals", 0), reverse=True)
    elif sort_by == "market_asc":
        results.sort(key=lambda x: (x["market"], x["commodity_en"]))
    elif sort_by == "name_asc":
        results.sort(key=lambda x: (x["commodity_en"], x["market"]))

    return results


def get_district_apmc_summary(data_list: list = None) -> list[dict]:
    """Summarize daily APMC trading activity by district."""
    if data_list is None:
        data_list = load_cached_district_apmc_data().get("data", [])

    by_dist: dict[str, dict] = {}
    for row in data_list:
        d = row.get("district", "Other / State")
        entry = by_dist.setdefault(d, {
            "district": d,
            "markets": set(),
            "commodities": set(),
            "lots": 0,
            "total_arrivals": 0,
            "top_crop": "",
            "top_modal": 0,
        })
        entry["markets"].add(row["market"])
        entry["commodities"].add(row["commodity_en"])
        entry["lots"] += 1
        entry["total_arrivals"] += int(row.get("arrivals", 0))
        if row["modal_price"] > entry["top_modal"]:
            entry["top_modal"] = row["modal_price"]
            entry["top_crop"] = row["commodity_en"]

    summary = []
    for d, info in by_dist.items():
        summary.append({
            "district": d,
            "markets_count": len(info["markets"]),
            "markets_list": ", ".join(sorted(info["markets"])),
            "commodities_count": len(info["commodities"]),
            "lots": info["lots"],
            "total_arrivals": info["total_arrivals"],
            "top_crop": info["top_crop"],
            "top_modal": info["top_modal"],
        })
    summary.sort(key=lambda x: (x["district"] == "Other / State", x["district"]))
    return summary
