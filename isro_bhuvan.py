"""
ISRO Bhuvan-Bhujal (Ground Water Prospects & Hydrogeomorphology) Integration,
Coordinate Parser (paste lat/lon or Google Maps URLs), and Multi-Point GPS Geometry.

Official ISRO Bhuvan portals:
- Bhuvan-Bhujal (GWIS): https://bhuvan-app1.nrsc.gov.in/gwis/
- Bhuvan WMS Service:   https://bhuvan-vec1.nrsc.gov.in/bhuvan/wms
  - gw:KA_LGEOM : Karnataka Hydrogeomorphology & Lithology (1:50,000)
  - gw:KA_STRU1 : Karnataka Geological Structures / Fracture Lineaments
"""
from __future__ import annotations

import math
import re
from functools import lru_cache
from typing import Any

import requests
import urllib3

BHUVAN_WMS_URL = "https://bhuvan-vec1.nrsc.gov.in/bhuvan/wms"
BHUVAN_GWIS_URL = "https://bhuvan-app1.nrsc.gov.in/gwis/"

# Geomorphology code -> (prospect_en, prospect_kn, prob_delta, depth_factor)
GEOM_PROSPECT_MAP: dict[str, tuple[str, str, int, float]] = {
    "VF": ("Very Good (Valley Fill)", "ಅತ್ಯುತ್ತಮ (ಕಣಿವೆ ಭರ್ತಿ / Valley Fill)", 10, 0.85),
    "VFS": ("Good to Very Good (Shallow Valley Fill)", "ಉತ್ತಮ (ಆಳವಿಲ್ಲದ ಕಣಿವೆ ಭರ್ತಿ)", 8, 0.88),
    "VFD": ("Very Good (Deep Valley Fill)", "ಅತ್ಯುತ್ತಮ (ಆಳವಾದ ಕಣಿವೆ ಭರ್ತಿ)", 11, 0.84),
    "AP": ("Very Good (Alluvial Plain)", "ಅತ್ಯುತ್ತಮ (ಮೆಕ್ಕಲು ಬಯಲು)", 9, 0.86),
    "FP": ("Very Good (Flood Plain)", "ಅತ್ಯುತ್ತಮ (ಪ್ರವಾಹ ಬಯಲು)", 9, 0.85),
    "PPD": ("Good (Pediplain Deep Weathered)", "ಉತ್ತಮ (ಆಳವಾಗಿ ಶಿಥಿಲಗೊಂಡ ಪೆಡಿಪ್ಲೇನ್)", 8, 0.90),
    "PPM": ("Moderate to Good (Pediplain Moderately Weathered)", "ಮಧ್ಯಮ-ಉತ್ತಮ (ಪೆಡಿಪ್ಲೇನ್ ಮಧ್ಯಮ)", 4, 0.97),
    "PPS": ("Moderate (Pediplain Shallow Weathered)", "ಸಾಧಾರಣ (ಆಳವಿಲ್ಲದ ಪೆಡಿಪ್ಲೇನ್)", 0, 1.03),
    "LPM": ("Moderate to Good (Lower Plateau - Moderately Dissected)", "ಮಧ್ಯಮ-ಉತ್ತಮ (ಕೆಳ ಪ್ರಸ್ಥಭೂಮಿ)", 3, 0.98),
    "LPD": ("Good (Lower Plateau - Deeply Dissected)", "ಉತ್ತಮ (ಪ್ರಸ್ಥಭೂಮಿ ಬಿರುಕು ವಲಯ)", 5, 0.94),
    "LPU": ("Poor to Moderate (Lower Plateau - Undissected)", "ಕಡಿಮೆ-ಸಾಧಾರಣ (ಸಮತಟ್ಟಾದ ಪ್ರಸ್ಥಭೂಮಿ)", -5, 1.10),
    "PD": ("Poor to Moderate (Pediment)", "ಕಡಿಮೆ-ಸಾಧಾರಣ (ಪೆಡಿಮೆಂಟ್ ಶಿಲೆ)", -4, 1.08),
    "PI": ("Poor (Pediment-Inselberg Complex)", "ಕಡಿಮೆ (ಬಂಡೆ ದಿಬ್ಬದ ಸಂಕೀರ್ಣ)", -10, 1.16),
    "DH": ("Poor / Runoff Zone (Denudational Hill)", "ಕಡಿಮೆ / ಹರಿವು ವಲಯ (ಬೆಟ್ಟದ ಪ್ರದೇಶ)", -14, 1.22),
    "RH": ("Poor / Runoff Zone (Residual Hill)", "ಕಡಿಮೆ / ಹರಿವು ವಲಯ (ಉಳಿದ ಬೆಟ್ಟ)", -14, 1.22),
    "SH": ("Poor / Fracture-Only (Structural Hill)", "ಕಡಿಮೆ / ಬಿರುಕು ಆಧಾರಿತ (ರಚನಾತ್ಮಕ ಬೆಟ್ಟ)", -12, 1.18),
    "UP": ("Poor to Moderate (Upper Plateau)", "ಕಡಿಮೆ-ಸಾಧಾರಣ (ಮೇಲ್ಮೈ ಪ್ರಸ್ಥಭೂಮಿ)", -6, 1.12),
    "CITY": ("Urban / Built-up Area (Check Recharge)", "ನಗರ / ವಸತಿ ಪ್ರದೇಶ (ಮರುಪೂರಣ ಪರಿಶೀಲಿಸಿ)", -4, 1.08),
    "WB": ("Surface Water Body / Tank Bed", "ಕೆರೆ / ಜಲಮೂಲ ಪ್ರದೇಶ", 10, 0.85),
    "WATER": ("Surface Water Body / Reservoir", "ಕೆರೆ / ಜಲಾಶಯ ಪ್ರದೇಶ", 10, 0.85),
}

WRIS_GW_API_URL = "https://indiawris.gov.in/Dataset/Ground%20Water%20Level"

DISTRICT_WRIS_ALIASES: dict[str, list[str]] = {
    "Belagavi": ["Belgaum", "Belagavi"],
    "Bagalkote": ["Bagalkote", "Bagalkot"],
    "Vijayapura": ["Vijayapura", "Bijapur"],
    "Kalaburagi": ["Kalaburagi", "Gulbarga"],
    "Mysuru": ["Mysuru", "Mysore"],
    "Shivamogga": ["Shivamogga", "Shimoga"],
    "Tumakuru": ["Tumakuru", "Tumkur"],
    "Ballari": ["Ballari", "Bellary"],
    "Chikkamagaluru": ["Chikkamagaluru", "Chikmagalur"],
    "Bengaluru Rural": ["Bangalore Rural", "Bengaluru Rural"],
    "Bengaluru Urban": ["Bangalore Urban", "Bengaluru Urban"],
    "Chamarajanagar": ["Chamarajanagar", "Chamrajnagar"],
    "Davanagere": ["Davanagere", "Davangere"],
}


def _dms_to_decimal(deg: float, mins: float, secs: float, hemi: str) -> float:
    val = abs(deg) + mins / 60.0 + secs / 3600.0
    if hemi.upper() in ("S", "W"):
        val = -val
    return round(val, 6)


def _expand_short_map_url(text: str, timeout: float = 3.0) -> str:
    """Expand maps.app.goo.gl or goo.gl/maps short URLs safely when online."""
    m_short = re.search(r"https?://(?:maps\.app\.goo\.gl|goo\.gl/maps)/\S+", text, re.IGNORECASE)
    if not m_short:
        return text
    try:
        resp = requests.head(m_short.group(0), allow_redirects=True, timeout=timeout)
        if resp.url and resp.url != m_short.group(0):
            return resp.url
        resp2 = requests.get(m_short.group(0), allow_redirects=True, timeout=timeout)
        return resp2.url or text
    except Exception:
        return text


def parse_coordinates_input(raw_text: str, resolve_short_urls: bool = True) -> dict[str, Any]:
    """
    Parse pasted GPS coordinates or Google Maps share links into (lat, lon).
    Supports:
    - "15.850123, 74.501234" or "15.850123 74.501234"
    - "15.850123° N, 74.501234° E"
    - Google Maps URLs (@lat,lon, ?q=lat,lon, ?ll=lat,lon, !3dLAT!4dLON) & short links
    - geo:lat,lon URIs
    - DMS format like 15°51'00.4"N 74°30'04.5"E
    """
    text = (raw_text or "").strip()
    if resolve_short_urls and ("maps.app.goo.gl" in text or "goo.gl/maps" in text):
        text = _expand_short_map_url(text)
    if not text:
        return {
            "valid": False,
            "lat": None,
            "lon": None,
            "in_karnataka": False,
            "source_format": "empty",
            "error_en": "Please paste latitude and longitude coordinates.",
            "error_kn": "ದಯವಿಟ್ಟು ಅಕ್ಷಾಂಶ ಮತ್ತು ರೇಖಾಂಶ ನಿರ್ದೇಶಾಂಕಗಳನ್ನು ಅಂಟಿಸಿ.",
        }

    lat = None
    lon = None
    fmt = "decimal"

    # 1. Google Maps !3dLAT!4dLON
    m_3d4d = re.search(r"!3d(-?\d+(?:\.\d+)?)!4d(-?\d+(?:\.\d+)?)", text)
    if m_3d4d:
        lat, lon = float(m_3d4d.group(1)), float(m_3d4d.group(2))
        fmt = "google_maps_data"

    # 2. Google Maps @lat,lon or ?q=lat,lon or ?ll=lat,lon or geo:lat,lon
    if lat is None:
        m_url = re.search(
            r"(?:@|[?&](?:q|ll|center)=|geo:)\s*(-?\d+(?:\.\d+)?)\s*[, ]\s*(-?\d+(?:\.\d+)?)",
            text,
            re.IGNORECASE,
        )
        if m_url:
            lat, lon = float(m_url.group(1)), float(m_url.group(2))
            fmt = "map_url"

    # 3. DMS format e.g. 15°51'00.4"N 74°30'04.5"E
    if lat is None:
        dms_matches = re.findall(
            r"(\d{1,3})\s*[°d]\s*(\d{1,2})\s*[′'m]\s*(\d{1,2}(?:\.\d+)?)\s*[″\"s]?\s*([NSEW])",
            text,
            re.IGNORECASE,
        )
        if len(dms_matches) >= 2:
            d1, m1, s1, h1 = dms_matches[0]
            d2, m2, s2, h2 = dms_matches[1]
            v1 = _dms_to_decimal(float(d1), float(m1), float(s1), h1)
            v2 = _dms_to_decimal(float(d2), float(m2), float(s2), h2)
            if h1.upper() in ("N", "S"):
                lat, lon = v1, v2
            else:
                lat, lon = v2, v1
            fmt = "dms"

    # 4. Plain decimal numbers (with optional °N / °E suffixes)
    if lat is None:
        m_pair = re.search(
            r"(-?\d{1,2}\.\d+|-?\d{1,2})\s*(?:°\s*[NS]?)?\s*[,;\s/|]+\s*(-?\d{1,3}\.\d+|-?\d{1,3})\s*(?:°\s*[EW]?)?",
            text,
            re.IGNORECASE,
        )
        if m_pair:
            lat, lon = float(m_pair.group(1)), float(m_pair.group(2))
            fmt = "decimal"

    if lat is None or lon is None:
        return {
            "valid": False,
            "lat": None,
            "lon": None,
            "in_karnataka": False,
            "source_format": "unrecognized",
            "error_en": "Could not read coordinates. Try e.g. '15.850123, 74.501234' or a Google Maps link.",
            "error_kn": "ನಿರ್ದೇಶಾಂಕಗಳನ್ನು ಓದಲಾಗಲಿಲ್ಲ. ಉದಾ: '15.850123, 74.501234' ಅಥವಾ ಗೂಗಲ್ ಮ್ಯಾಪ್ಸ್ ಲಿಂಕ್ ಅಂಟಿಸಿ.",
        }

    # Handle swapped lon, lat if user accidentally pasted (74.5, 15.85) in India
    if 65.0 <= lat <= 98.0 and 5.0 <= lon <= 38.0:
        lat, lon = lon, lat

    if not (-90.0 <= lat <= 90.0 and -180.0 <= lon <= 180.0):
        return {
            "valid": False,
            "lat": None,
            "lon": None,
            "in_karnataka": False,
            "source_format": fmt,
            "error_en": "Coordinates are out of valid latitude/longitude range.",
            "error_kn": "ಅಕ್ಷಾಂಶ/ರೇಖಾಂಶ ಮೌಲ್ಯಗಳು ಮಾನ್ಯ ವ್ಯಾಪ್ತಿಯಲ್ಲಿಲ್ಲ.",
        }

    if not (6.0 <= lat <= 38.0 and 68.0 <= lon <= 98.0):
        return {
            "valid": False,
            "lat": round(lat, 6),
            "lon": round(lon, 6),
            "in_karnataka": False,
            "source_format": fmt,
            "error_en": f"Coordinates ({lat:.4f}, {lon:.4f}) appear outside India. Please check lat/lon order.",
            "error_kn": f"ಈ ನಿರ್ದೇಶಾಂಕಗಳು ({lat:.4f}, {lon:.4f}) ಭಾರತದ ಹೊರಗೆ ಕಾಣಿಸುತ್ತಿವೆ. ದಯವಿಟ್ಟು ಪರಿಶೀಲಿಸಿ.",
        }

    in_karnataka = (11.5 <= lat <= 18.6) and (74.0 <= lon <= 78.7)
    return {
        "valid": True,
        "lat": round(lat, 6),
        "lon": round(lon, 6),
        "in_karnataka": in_karnataka,
        "source_format": fmt,
        "error_en": "",
        "error_kn": "",
    }


def summarize_farmer_gps_points(points: list[dict[str, Any]]) -> dict[str, Any]:
    """
    Compute centroid, bounding span, and estimated plot radius purely from
    one or more GPS points captured by the farmer on their field.
    """
    valid_pts = []
    for p in points or []:
        try:
            plat = float(p["lat"])
            plon = float(p["lon"])
            pacc = float(p.get("acc", 5.0))
            if -90.0 <= plat <= 90.0 and -180.0 <= plon <= 180.0:
                valid_pts.append({"lat": plat, "lon": plon, "acc": pacc})
        except (KeyError, TypeError, ValueError):
            continue

    if not valid_pts:
        return {"count": 0, "lat": None, "lon": None, "avg_acc_m": None, "plot_radius_m": None}

    c_lat = sum(p["lat"] for p in valid_pts) / len(valid_pts)
    c_lon = sum(p["lon"] for p in valid_pts) / len(valid_pts)
    avg_acc = sum(p["acc"] for p in valid_pts) / len(valid_pts)

    m_lat = 110600.0
    m_lon = 111320.0 * max(0.2, math.cos(math.radians(c_lat)))

    plot_radius_m = None
    est_acres = None
    if len(valid_pts) >= 2:
        dists = [
            math.hypot((p["lat"] - c_lat) * m_lat, (p["lon"] - c_lon) * m_lon)
            for p in valid_pts
        ]
        max_d = max(dists)
        if max_d >= 8.0:
            plot_radius_m = round(max(20.0, min(180.0, max_d * 0.9)), 1)
    if len(valid_pts) >= 3:
        # Shoelace area in square meters
        coords_xy = [((p["lon"] - c_lon) * m_lon, (p["lat"] - c_lat) * m_lat) for p in valid_pts]
        area_m2 = 0.0
        for i in range(len(coords_xy)):
            x1, y1 = coords_xy[i]
            x2, y2 = coords_xy[(i + 1) % len(coords_xy)]
            area_m2 += x1 * y2 - x2 * y1
        area_m2 = abs(area_m2) * 0.5
        if area_m2 >= 200.0:
            est_acres = round(area_m2 / 4046.86, 2)

    return {
        "count": len(valid_pts),
        "lat": round(c_lat, 6),
        "lon": round(c_lon, 6),
        "avg_acc_m": round(avg_acc, 1),
        "plot_radius_m": plot_radius_m,
        "est_acres": est_acres,
        "points": valid_pts,
    }


def _wms_get_feature_info(layer: str, lat: float, lon: float, half_box_deg: float, timeout: float = 3.5) -> dict:
    """Query ISRO Bhuvan WMS GetFeatureInfo for GeoJSON features."""
    bbox = f"{lon - half_box_deg:.6f},{lat - half_box_deg:.6f},{lon + half_box_deg:.6f},{lat + half_box_deg:.6f}"
    params = {
        "SERVICE": "WMS",
        "VERSION": "1.1.1",
        "REQUEST": "GetFeatureInfo",
        "LAYERS": layer,
        "QUERY_LAYERS": layer,
        "STYLES": "",
        "BBOX": bbox,
        "FEATURE_COUNT": "8",
        "HEIGHT": "201",
        "WIDTH": "201",
        "FORMAT": "image/png",
        "INFO_FORMAT": "application/json",
        "SRS": "EPSG:4326",
        "X": "100",
        "Y": "100",
    }
    try:
        resp = requests.get(BHUVAN_WMS_URL, params=params, timeout=timeout)
    except requests.exceptions.SSLError:
        urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
        resp = requests.get(BHUVAN_WMS_URL, params=params, timeout=timeout, verify=False)
    resp.raise_for_status()
    return resp.json()


def _nearest_point_on_segment(px: float, py: float, ax: float, ay: float, bx: float, by: float) -> tuple[float, float]:
    dx, dy = bx - ax, by - ay
    denom = dx * dx + dy * dy
    if denom <= 1e-12:
        return ax, ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / denom))
    return ax + t * dx, ay + t * dy


def _extract_lines(geom: dict[str, Any]) -> list[list[tuple[float, float]]]:
    gtype = (geom or {}).get("type", "")
    coords = (geom or {}).get("coordinates") or []
    if gtype == "LineString":
        return [[(float(c[1]), float(c[0])) for c in coords if len(c) >= 2]]
    if gtype == "MultiLineString":
        return [[(float(c[1]), float(c[0])) for c in line if len(c) >= 2] for line in coords]
    return []


def _nearest_lineament_from_features(lat: float, lon: float, features: list[dict[str, Any]]) -> dict[str, Any] | None:
    """Compute distance (m) and compass bearing (deg) from (lat, lon) to nearest ISRO fracture lineament."""
    m_lat = 110600.0
    m_lon = 111320.0 * max(0.2, math.cos(math.radians(lat)))
    best: dict[str, Any] | None = None

    for feat in features or []:
        props = feat.get("properties") or {}
        lines = _extract_lines(feat.get("geometry") or {})
        for line in lines:
            if len(line) < 2:
                continue
            for idx in range(len(line) - 1):
                a_lat, a_lon = line[idx]
                b_lat, b_lon = line[idx + 1]
                ax, ay = (a_lon - lon) * m_lon, (a_lat - lat) * m_lat
                bx, by = (b_lon - lon) * m_lon, (b_lat - lat) * m_lat
                nx, ny = _nearest_point_on_segment(0.0, 0.0, ax, ay, bx, by)
                dist_m = math.hypot(nx, ny)
                if best is None or dist_m < best["distance_m"]:
                    bearing = (math.degrees(math.atan2(nx, ny)) + 360.0) % 360.0
                    best = {
                        "distance_m": round(dist_m, 1),
                        "bearing_deg": round(bearing, 1),
                        "stru": props.get("STRU") or "Fracture/Lineament",
                        "sub_stru": props.get("SUB_STRU") or props.get("STRU") or "Fracture/Lineament",
                        "length_m": props.get("LENGTH"),
                    }
    return best


@lru_cache(maxsize=128)
def _cached_bhuvan_query(lat_key: float, lon_key: float, timeout: float) -> dict[str, Any]:
    result: dict[str, Any] = {
        "available": False,
        "source": "ISRO Bhuvan-Bhujal WMS (gw:KA_LGEOM, gw:KA_STRU1)",
        "portal_url": BHUVAN_GWIS_URL,
        "geom_code": None,
        "geomorphology": None,
        "lithology": None,
        "alnum_code": None,
        "prospect_en": "Not fetched (using CGWB/India-WRIS baseline)",
        "prospect_kn": "ಲಭ್ಯವಾಗಲಿಲ್ಲ (CGWB/India-WRIS ಆಧಾರ ಬಳಸಲಾಗಿದೆ)",
        "prob_delta": 0,
        "depth_factor": 1.0,
        "nearest_lineament": None,
        "lineament_bonus": 0,
        "error": None,
    }

    try:
        lgeom_json = _wms_get_feature_info("gw:KA_LGEOM", lat_key, lon_key, half_box_deg=0.004, timeout=timeout)
        feats = lgeom_json.get("features") or []
        if feats:
            props = feats[0].get("properties") or {}
            geom_code = str(props.get("GEOM") or "").strip().upper()
            lg1 = str(props.get("LG1") or "").strip()
            lg2 = str(props.get("LG2") or "").strip()
            alnum = str(props.get("ALNUM_CODE") or props.get("ALNUM_CO_1") or "").strip()

            p_en, p_kn, p_delta, d_fac = GEOM_PROSPECT_MAP.get(
                geom_code,
                ("Moderate (Mapped Hydrogeomorphology)", "ಸಾಧಾರಣ (ಉಪಗ್ರಹ ಭೂರೂಪಶಾಸ್ತ್ರ)", 0, 1.0),
            )
            result.update(
                {
                    "available": True,
                    "geom_code": geom_code,
                    "geomorphology": lg2 or geom_code,
                    "lithology": lg1,
                    "alnum_code": alnum,
                    "prospect_en": p_en,
                    "prospect_kn": p_kn,
                    "prob_delta": p_delta,
                    "depth_factor": d_fac,
                }
            )
    except Exception as exc:
        result["error"] = str(exc)

    try:
        stru_json = _wms_get_feature_info("gw:KA_STRU1", lat_key, lon_key, half_box_deg=0.045, timeout=timeout)
        nearest_lin = _nearest_lineament_from_features(lat_key, lon_key, stru_json.get("features") or [])
        if nearest_lin:
            d_m = nearest_lin["distance_m"]
            if d_m <= 500:
                l_bonus = 10
            elif d_m <= 1500:
                l_bonus = 6
            elif d_m <= 3000:
                l_bonus = 3
            else:
                l_bonus = 1
            result["available"] = True
            result["nearest_lineament"] = nearest_lin
            result["lineament_bonus"] = l_bonus
    except Exception as exc:
        if not result.get("error"):
            result["error"] = str(exc)

    return result


def query_isro_bhuvan_groundwater(lat: float, lon: float, enabled: bool = True, timeout: float = 3.5) -> dict[str, Any]:
    """
    Fetch live hydrogeomorphology & fracture lineament intelligence from ISRO Bhuvan WMS
    for Karnataka coordinates. Always returns a structured dict and never raises.
    """
    if not enabled or not (11.5 <= lat <= 18.6 and 74.0 <= lon <= 78.7):
        return {
            "available": False,
            "source": "ISRO Bhuvan-Bhujal WMS (Karnataka 1:50,000)",
            "portal_url": BHUVAN_GWIS_URL,
            "geom_code": None,
            "geomorphology": None,
            "lithology": None,
            "alnum_code": None,
            "prospect_en": "Outside Karnataka Bhuvan layer coverage" if enabled else "Live ISRO query skipped",
            "prospect_kn": "ಕರ್ನಾಟಕ ಭುವನ್ ವ್ಯಾಪ್ತಿಯ ಹೊರಗಿದೆ" if enabled else "ಲೈವ್ ಇಸ್ರೋ ಪರಿಶೀಲನೆ ಬಿಡಲಾಗಿದೆ",
            "prob_delta": 0,
            "depth_factor": 1.0,
            "nearest_lineament": None,
            "lineament_bonus": 0,
            "error": None,
        }
    return dict(_cached_bhuvan_query(round(float(lat), 4), round(float(lon), 4), timeout))


def _dist_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat / 2) ** 2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2) ** 2
    return round(r * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a)), 2)


@lru_cache(maxsize=64)
def _cached_wris_live(district_key: str, lat_key: float, lon_key: float, timeout: float) -> dict[str, Any]:
    candidates = DISTRICT_WRIS_ALIASES.get(district_key, [district_key])
    best_station: dict[str, Any] | None = None
    for d_name in candidates:
        params = {
            "stateName": "Karnataka",
            "districtName": d_name,
            "agencyName": "CGWB",
            "startdate": "2024-01-01",
            "enddate": "2026-12-31",
            "download": "false",
            "page": 0,
            "size": 40,
        }
        try:
            try:
                resp = requests.post(WRIS_GW_API_URL, params=params, timeout=timeout)
            except requests.exceptions.SSLError:
                urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
                resp = requests.post(WRIS_GW_API_URL, params=params, timeout=timeout, verify=False)
            if resp.status_code != 200:
                continue
            payload = resp.json()
            rows = payload.get("data") or []
            if not rows:
                continue

            # Keep latest reading per stationCode
            by_station: dict[str, dict[str, Any]] = {}
            for row in rows:
                scode = row.get("stationCode")
                slat = row.get("latitude")
                slon = row.get("longitude")
                val = row.get("dataValue")
                if not scode or slat is None or slon is None or val is None:
                    continue
                d_km = _dist_km(lat_key, lon_key, float(slat), float(slon))
                prev = by_station.get(scode)
                if prev is None or str(row.get("dataTime", "")) > str(prev.get("dataTime", "")):
                    by_station[scode] = {
                        "stationCode": scode,
                        "stationName": row.get("stationName") or scode,
                        "latitude": float(slat),
                        "longitude": float(slon),
                        "distance_km": d_km,
                        "water_depth_m": round(abs(float(val)), 2),
                        "dataTime": str(row.get("dataTime") or "")[:10],
                        "wellDepth_m": row.get("wellDepth"),
                        "wellAquiferType": row.get("wellAquiferType"),
                        "acquisitionMode": row.get("dataAcquisitionMode") or "CGWB",
                    }
            if by_station:
                nearest = min(by_station.values(), key=lambda x: x["distance_km"])
                if best_station is None or nearest["distance_km"] < best_station["distance_km"]:
                    best_station = nearest
                break
        except Exception:
            continue

    if best_station:
        return {"available": True, **best_station}
    return {"available": False}


def query_india_wris_live(
    district: str,
    lat: float,
    lon: float,
    enabled: bool = True,
    timeout: float = 3.5,
) -> dict[str, Any]:
    """
    Query live India-WRIS CGWB Ground Water Level telemetry for Karnataka districts.
    Returns nearest active station reading or {"available": False} on offline/miss.
    """
    if not enabled or not (11.5 <= lat <= 18.6 and 74.0 <= lon <= 78.7):
        return {"available": False}
    return dict(_cached_wris_live(district, round(float(lat), 3), round(float(lon), 3), timeout))
