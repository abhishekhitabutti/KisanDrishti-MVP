"""
Borewell Water Advisory & Exact GPS Borewell Point Locator for KrushiNudi.
Supports two explicit location modes:
1. Real-Time Mobile GPS (auto-captures single or multi-point field GPS from farmer's phone)
2. Paste Coordinates (decimal lat/lon, DMS, or Google Maps share URLs)

Integrates:
- ISRO Bhuvan-Bhujal WMS (gw:KA_LGEOM Hydrogeomorphology + gw:KA_STRU1 Fracture Lineaments)
- Government of India (India-WRIS / CGWB) groundwater observation stations
- Farmer field observations (topography, soil, moisture, rock outcrop, neighbor well depths)
"""
import math
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

import borewell_model
import gps_component
import i18n
import isro_bhuvan
import ui
from districts import DISTRICTS_KN

is_kn = (i18n.current_lang() == "kn")


def _sync_pasted_coords():
    """Callback when user edits or pastes into the coordinate box."""
    raw = st.session_state.get("paste_coords_raw", "")
    parsed = isro_bhuvan.parse_coordinates_input(raw)
    if parsed["valid"]:
        st.session_state["input_user_lat"] = parsed["lat"]
        st.session_state["input_user_lon"] = parsed["lon"]
        st.session_state["paste_coords_status"] = parsed
    else:
        st.session_state["paste_coords_status"] = parsed


def generate_leaflet_map_html(
    center_lat: float,
    center_lon: float,
    exact_points: list,
    plot_acres: float = 2.0,
    is_kn: bool = True,
    cadastral_info: dict | None = None,
    farmer_gps_points: list | None = None,
    plot_radius_override_m: float | None = None,
) -> str:
    """Generate interactive Leaflet map with Esri Satellite, ISRO Bhuvan WMS overlays, and borewell pins."""
    plot_radius_m = (
        round(float(plot_radius_override_m), 1)
        if plot_radius_override_m
        else round(math.sqrt(max(0.5, plot_acres) * 4046.86) * 0.45, 1)
    )

    p1, p2, p3 = exact_points[0], exact_points[1], exact_points[2]

    p1_title = "🎯 ಪಾಯಿಂಟ್ 1: ಪ್ರಮುಖ ಜಲಬಿಂದು" if is_kn else "🎯 Point 1: Primary Target"
    p2_title = "📍 ಪಾಯಿಂಟ್ 2: ಪರ್ಯಾಯ ಜಲಬಿಂದು" if is_kn else "📍 Point 2: Secondary Alternate"
    p3_title = "⚠️ ಪಾಯಿಂಟ್ 3: ಅಧಿಕ ಅಪಾಯದ ವಲಯ" if is_kn else "⚠️ Point 3: High Risk Zone"

    has_cadastral = cadastral_info and cadastral_info.get("valid", False)
    if has_cadastral:
        sy_display = cadastral_info.get("display_code", "")
        center_title = f"🏡 ಜಮೀನು ({sy_display})" if is_kn else f"🏡 Plot ({sy_display})"
        boundary_label = (
            f"ಕಂದಾಯ ಸರ್ವೆ {sy_display} ಜಮೀನಿನ ಅಂದಾಜು ಗಡಿ"
            if is_kn
            else f"Cadastral Parcel Boundary ({sy_display})"
        )
        stone_label = (
            f"<br>🪨 {cadastral_info.get('boundary_stone_ref_kn', '')}"
            if is_kn
            else f"<br>🪨 {cadastral_info.get('boundary_stone_ref_en', '')}"
        )
    else:
        center_title = "🏡 ನಿಮ್ಮ ಜಮೀನಿನ ಕೇಂದ್ರ" if is_kn else "🏡 Your Field Anchor"
        boundary_label = "ಜಮೀನಿನ ಅಂದಾಜು ಗಡಿ" if is_kn else "Field Plot Boundary"
        stone_label = ""

    gps_poly_js = "[]"
    if farmer_gps_points and len(farmer_gps_points) >= 1:
        pts_str = ", ".join(f"[{float(p['lat']):.6f}, {float(p['lon']):.6f}]" for p in farmer_gps_points)
        gps_poly_js = f"[{pts_str}]"

    sat_label = "🛰️ ಉಪಗ್ರಹ ನೋಟ {Satellite}" if is_kn else "🛰️ Satellite Imagery"
    osm_label = "🗺️ ರಸ್ತೆ ನಕ್ಷೆ {Street Map}" if is_kn else "🗺️ Street Map"
    isro_geom_label = "🏛️ ಇಸ್ರೋ ಭುವನ್ ಭೂರೂಪಶಾಸ್ತ್ರ {ISRO Geomorphology}" if is_kn else "🏛️ ISRO Bhuvan Hydrogeomorphology"
    isro_stru_label = "⚡ ಇಸ್ರೋ ಶಿಲಾ ಬಿರುಕುಗಳು {ISRO Lineaments}" if is_kn else "⚡ ISRO Bhuvan Fracture Lineaments"

    yield_lbl = "ಜಲಬಲ:" if is_kn else "Yield:"
    depth_lbl = "ಆಳ:" if is_kn else "Depth:"
    nav_lbl = "ಗೂಗಲ್ ಮ್ಯಾಪ್‌ನಲ್ಲಿ ನಡೆಯಿರಿ" if is_kn else "Navigate in Google Maps"
    area_lbl = "ವಿಸ್ತೀರ್ಣ:" if is_kn else "Area:"
    acres_unit = "ಎಕರೆ" if is_kn else "Acres"
    avoid_badge = "ಕೊರೆಯಬೇಡಿ - ಅಧಿಕ ವಿಫಲತೆ" if is_kn else "Avoid - High Failure Risk"
    avoid_desc = "ಗಟ್ಟಿಯಾದ ಒಂಟಿ ಬಂಡೆ, ಬಿರುಕುಗಳಿಲ್ಲದ ಪ್ರದೇಶ." if is_kn else "Shallow monolithic rock, dry hole risk."

    p1_yield = p1.get("yield_inches_kn" if is_kn else "yield_inches_en", p1["yield_inches"])
    p2_yield = p2.get("yield_inches_kn" if is_kn else "yield_inches_en", p2["yield_inches"])
    p1_depth = p1.get("est_depth_ft_kn" if is_kn else "est_depth_ft_en", p1["est_depth_ft"])
    p2_depth = p2.get("est_depth_ft_kn" if is_kn else "est_depth_ft_en", p2["est_depth_ft"])

    return f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
    <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
    <style>
        body {{ margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }}
        #map {{ height: 470px; width: 100%; border-radius: 12px; }}
        .leaflet-popup-content-wrapper {{ border-radius: 8px; box-shadow: 0 4px 12px rgba(0,0,0,0.25); }}
        .popup-box {{ padding: 4px; font-size: 13px; line-height: 1.4; color: #1B1B1B; }}
        .popup-title {{ font-weight: bold; font-size: 14px; margin-bottom: 4px; }}
        .badge-tag {{ display: inline-block; padding: 2px 8px; border-radius: 10px; font-size: 11px; font-weight: bold; color: #fff; }}
        .nav-btn {{ display: inline-block; margin-top: 6px; padding: 5px 10px; border-radius: 4px; color: #fff; text-decoration: none; font-weight: bold; font-size: 12px; }}
        @keyframes pulse {{
            0% {{ box-shadow: 0 0 0 0 rgba(46, 125, 50, 0.7); }}
            70% {{ box-shadow: 0 0 0 14px rgba(46, 125, 50, 0); }}
            100% {{ box-shadow: 0 0 0 0 rgba(46, 125, 50, 0); }}
        }}
        .pulse-pin {{ animation: pulse 2s infinite; }}
    </style>
</head>
<body>
    <div id="map"></div>
    <script>
        var centerLat = {center_lat:.6f};
        var centerLon = {center_lon:.6f};
        var map = L.map('map', {{
            center: [centerLat, centerLon],
            zoom: 18,
            maxZoom: 20
        }});

        var esriSat = L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{{z}}/{{y}}/{{x}}', {{
            maxZoom: 19,
            attribution: 'Esri Satellite'
        }}).addTo(map);

        var osmStreet = L.tileLayer('https://{{s}}.tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png', {{
            maxZoom: 19,
            attribution: 'OpenStreetMap'
        }});

        var isroLgeom = L.tileLayer.wms('https://bhuvan-vec1.nrsc.gov.in/bhuvan/wms', {{
            layers: 'gw:KA_LGEOM',
            format: 'image/png',
            transparent: true,
            opacity: 0.45,
            attribution: 'ISRO Bhuvan-Bhujal'
        }});

        var isroStru = L.tileLayer.wms('https://bhuvan-vec1.nrsc.gov.in/bhuvan/wms', {{
            layers: 'gw:KA_STRU1',
            format: 'image/png',
            transparent: true,
            opacity: 0.85,
            attribution: 'ISRO Bhuvan Lineaments'
        }}).addTo(map);

        var baseMaps = {{
            "{sat_label}": esriSat,
            "{osm_label}": osmStreet
        }};
        var overlayMaps = {{
            "{isro_stru_label}": isroStru,
            "{isro_geom_label}": isroLgeom
        }};
        L.control.layers(baseMaps, overlayMaps).addTo(map);

        var farmerPts = {gps_poly_js};
        if (farmerPts.length >= 3) {{
            L.polygon(farmerPts, {{
                color: '#FF9800',
                weight: 2.5,
                fillColor: '#FFE082',
                fillOpacity: 0.18
            }}).addTo(map).bindPopup("<b>{'ರೈತರ ಜಿಪಿಎಸ್ ಜಮೀನು ಗಡಿ' if is_kn else 'Farmer GPS Plot Boundary'}</b>");
        }} else {{
            L.circle([centerLat, centerLon], {{
                radius: {plot_radius_m},
                color: '#2E7D32',
                weight: 2,
                dashArray: '6, 6',
                fillColor: '#81C784',
                fillOpacity: 0.15
            }}).addTo(map).bindPopup("<b>{boundary_label}</b><br>{area_lbl} {plot_acres} {acres_unit}");
        }}

        farmerPts.forEach(function(pt, idx) {{
            L.circleMarker(pt, {{
                radius: 5,
                color: '#E65100',
                fillColor: '#FFB300',
                fillOpacity: 0.9
            }}).addTo(map).bindPopup("📡 GPS #" + (idx + 1) + ": " + pt[0].toFixed(6) + ", " + pt[1].toFixed(6));
        }});

        function makeDivIcon(emoji, bg, border, isPulse) {{
            var cls = isPulse ? 'pulse-pin' : '';
            return L.divIcon({{
                className: 'custom-pin',
                html: '<div class=\"' + cls + '\" style=\"background:' + bg + ';color:#fff;width:34px;height:34px;border-radius:50%;display:flex;align-items:center;justify-content:center;border:2px solid ' + border + ';box-shadow:0 3px 6px rgba(0,0,0,0.5);font-size:16px;\">' + emoji + '</div>',
                iconSize: [34, 34],
                iconAnchor: [17, 17],
                popupAnchor: [0, -18]
            }});
        }}

        L.marker([centerLat, centerLon], {{ icon: makeDivIcon('🏡', '#1565C0', '#ffffff', false) }})
            .addTo(map)
            .bindPopup("<div class='popup-box'><div class='popup-title' style='color:#1565C0;'>{center_title}</div>📍 {center_lat:.6f}° N, {center_lon:.6f}° E{stone_label}<br>{area_lbl} {plot_acres} {acres_unit}</div>");

        L.marker([{p1['lat']:.6f}, {p1['lon']:.6f}], {{ icon: makeDivIcon('🎯', '#2E7D32', '#A5D6A7', true) }})
            .addTo(map)
            .bindPopup("<div class='popup-box'><div class='popup-title' style='color:#2E7D32;'>{p1_title}</div><span class='badge-tag' style='background:#2E7D32;'>{p1['grade']}</span><br><br>📍 <b>{p1['lat']:.6f}° N, {p1['lon']:.6f}° E</b><br>🌊 {yield_lbl} <b>{p1_yield}</b><br>⛏️ {depth_lbl} <b>{p1_depth}</b><br>📏 {p1['direction_kn' if is_kn else 'direction_en']}<br><a class='nav-btn' style='background:#2E7D32;' href='{p1['nav_url']}' target='_blank'>🧭 {nav_lbl}</a></div>")
            .openPopup();

        L.marker([{p2['lat']:.6f}, {p2['lon']:.6f}], {{ icon: makeDivIcon('📍', '#0288D1', '#B3E5FC', false) }})
            .addTo(map)
            .bindPopup("<div class='popup-box'><div class='popup-title' style='color:#0288D1;'>{p2_title}</div><span class='badge-tag' style='background:#0288D1;'>{p2['grade']}</span><br><br>📍 <b>{p2['lat']:.6f}° N, {p2['lon']:.6f}° E</b><br>🌊 {yield_lbl} <b>{p2_yield}</b><br>⛏️ {depth_lbl} <b>{p2_depth}</b><br>📏 {p2['direction_kn' if is_kn else 'direction_en']}<br><a class='nav-btn' style='background:#0288D1;' href='{p2['nav_url']}' target='_blank'>🧭 {nav_lbl}</a></div>");

        L.marker([{p3['lat']:.6f}, {p3['lon']:.6f}], {{ icon: makeDivIcon('⚠️', '#C62828', '#FFCDD2', false) }})
            .addTo(map)
            .bindPopup("<div class='popup-box'><div class='popup-title' style='color:#C62828;'>{p3_title}</div><span class='badge-tag' style='background:#C62828;'>{avoid_badge}</span><br><br>📍 <b>{p3['lat']:.6f}° N, {p3['lon']:.6f}° E</b><br>⚠️ {avoid_desc}</div>");
    </script>
</body>
</html>"""


# --- HERO SECTION ---
hero_title = "ಬೋರ್‌ವೆಲ್ ನೀರು ಲಭ್ಯತೆ & ಪಾಯಿಂಟ್ ಸಲಹೆಗಾರ {Borewell Water Advisory}" if is_kn else "Borewell Water Advisory & Point Locator"
hero_sub = (
    "ಮೊಬೈಲ್ ಲೈವ್ ಜಿಪಿಎಸ್ {GPS} ಅಥವಾ ನಿರ್ದೇಶಾಂಕ ಅಂಟಿಸುವಿಕೆ {Paste Coordinates}, ಇಸ್ರೋ ಭುವನ್-ಭೂಜಲ್ {ISRO Bhuvan-Bhujal} ಉಪಗ್ರಹ "
    "ಭೂರೂಪಶಾಸ್ತ್ರ/ಬಿರುಕು ರೇಖೆಗಳು, India-WRIS ಅಂತರ್ಜಲ ದತ್ತಾಂಶ ಮತ್ತು ರೈತರ ಜಮೀನಿನ ವೀಕ್ಷಣೆಗಳನ್ನು ಒಗ್ಗೂಡಿಸಿ ನಿಖರ ವಿಶ್ಲೇಷಣೆ."
    if is_kn
    else
    "Combines farmer real-time mobile GPS or pasted coordinates with ISRO Bhuvan-Bhujal satellite hydrogeomorphology, "
    "lineament fractures, India-WRIS water table trends, and farmer field observations."
)
ui.hero(hero_title, hero_sub, "💧")

# --- CHECK URL QUERY PARAMS FOR EXTERNAL GPS HANDOFF ---
if "bw_gps_points" not in st.session_state:
    st.session_state["bw_gps_points"] = []
if "bw_last_gps_nonce" not in st.session_state:
    st.session_state["bw_last_gps_nonce"] = None

try:
    if hasattr(st, "query_params") and "gps_lat" in st.query_params and "gps_lon" in st.query_params:
        qlat = float(st.query_params["gps_lat"])
        qlon = float(st.query_params["gps_lon"])
        qacc = float(st.query_params.get("gps_acc", "5.0"))
        if not st.session_state["bw_gps_points"]:
            st.session_state["bw_gps_points"] = [{"lat": round(qlat, 6), "lon": round(qlon, 6), "acc": round(qacc, 1)}]
except Exception:
    pass

# --- LOCATION MODE SELECTION ---
bw_step_slot = st.empty()
bw_step_slot.progress(50, text=i18n.t("Step 1: Choose Location Mode"))
st.subheader(i18n.t("Step 1: Choose Location Mode"))

mode_labels = {
    "gps": "📡 ಮೊಬೈಲ್ ಲೈವ್ ಜಿಪಿಎಸ್ {Real-Time Mobile GPS}" if is_kn else "📡 Real-Time Mobile GPS (Farmer On-Site)",
    "coords": "📋 ನಿರ್ದೇಶಾಂಕ ಅಂಟಿಸಿ {Paste Coordinates / Map Link}" if is_kn else "📋 Paste Coordinates / Google Maps Link",
}

location_mode = st.radio(
    "ಸ್ಥಳ ವಿಧಾನ" if is_kn else "Location Mode",
    options=["gps", "coords"],
    format_func=lambda m: mode_labels[m],
    horizontal=True,
    label_visibility="collapsed",
    key="bw_location_mode",
)

custom_lat = None
custom_lon = None
gps_points_active = []
active_survey_no = ""
is_ready_to_analyze = False

c_loc, c_farm = st.columns([1.1, 1.0])

with c_loc:
    if location_mode == "gps":
        st.info(
            "📡 **ಜಿಪಿಎಸ್ ಮೋಡ್:** ಈ ವಿಧಾನದಲ್ಲಿ ಕೇವಲ ನಿಮ್ಮ ಮೊಬೈಲ್‌ನಿಂದ ತೆಗೆದ ಜಿಪಿಎಸ್ ಬಿಂದು(ಗಳು) ಮತ್ತು ಕೆಳಗೆ ನೀವು ನೀಡುವ ಜಮೀನಿನ ಮಾಹಿತಿಯನ್ನು ಮಾತ್ರ ಬಳಸಲಾಗುತ್ತದೆ."
            if is_kn
            else "📡 **GPS Mode:** Point detection uses **only** the GPS point(s) captured from your phone and the additional farmer field inputs you provide."
        )

        gps_val = gps_component.render_gps_locator(
            is_kn=is_kn,
            point_count=len(st.session_state["bw_gps_points"]),
            key="krushinudi_gps_widget",
            is_dark=(ui.current_theme() == "dark"),
        )

        if isinstance(gps_val, dict) and gps_val.get("nonce") and gps_val["nonce"] != st.session_state["bw_last_gps_nonce"]:
            st.session_state["bw_last_gps_nonce"] = gps_val["nonce"]
            new_pt = {
                "lat": round(float(gps_val["lat"]), 6),
                "lon": round(float(gps_val["lon"]), 6),
                "acc": round(float(gps_val.get("acc", 5.0)), 1),
            }
            if gps_val.get("mode") == "append":
                st.session_state["bw_gps_points"].append(new_pt)
            else:
                st.session_state["bw_gps_points"] = [new_pt]

        gps_points_active = list(st.session_state["bw_gps_points"])
        gps_sum = isro_bhuvan.summarize_farmer_gps_points(gps_points_active)

        if gps_sum["count"] > 0:
            custom_lat = gps_sum["lat"]
            custom_lon = gps_sum["lon"]
            is_ready_to_analyze = True

            st.success(
                (
                    f"✅ **{gps_sum['count']} ಜಿಪಿಎಸ್ ಬಿಂದು(ಗಳು) ದಾಖಲಾಗಿವೆ!** "
                    f"ಕೇಂದ್ರ: `{custom_lat:.6f}° N, {custom_lon:.6f}° E` (ನಿಖರತೆ: ±{gps_sum['avg_acc_m']}m)"
                    if is_kn
                    else
                    f"✅ **{gps_sum['count']} Mobile GPS point(s) captured!** "
                    f"Center: `{custom_lat:.6f}° N, {custom_lon:.6f}° E` (Accuracy: ±{gps_sum['avg_acc_m']}m)"
                )
            )
            if gps_sum.get("est_acres"):
                st.caption(
                    f"📐 ಜಿಪಿಎಸ್ ಬಿಂದುವಿನಿಂದ ಅಂದಾಜು ವಿಸ್ತೀರ್ಣ: ~{gps_sum['est_acres']} ಎಕರೆ"
                    if is_kn
                    else f"📐 Plot area estimated from your GPS corners: ~{gps_sum['est_acres']} acres"
                )
            with st.expander("📋 " + ("ದಾಖಲಾದ ಜಿಪಿಎಸ್ ಬಿಂದುಗಳು" if is_kn else "Captured GPS Points"), expanded=False):
                for idx, pt in enumerate(gps_points_active, 1):
                    st.write(f"Point #{idx}: `{pt['lat']:.6f}° N, {pt['lon']:.6f}° E` (±{pt.get('acc', 5.0)}m)")
                if st.button("🗑️ " + ("ಜಿಪಿಎಸ್ ಬಿಂದುಗಳನ್ನು ತೆರವುಗೊಳಿಸಿ" if is_kn else "Clear GPS Points"), key="clear_gps_pts"):
                    st.session_state["bw_gps_points"] = []
                    st.rerun()
        else:
            st.warning(
                "👆 ಮೇಲಿನ ಹಸಿರು ಬಟನ್ ಒತ್ತಿ ನಿಮ್ಮ ಜಮೀನಿನ ಲೈವ್ ಜಿಪಿಎಸ್ ಸ್ಥಳವನ್ನು ಪಡೆಯಿರಿ. (ನೀವು 1 ಕೇಂದ್ರ ಬಿಂದು ಅಥವಾ ಜಮೀನಿನ 3–4 ಮೂಲೆಗಳ ಬಿಂದುಗಳನ್ನು ಸೇರಿಸಬಹುದು.)"
                if is_kn
                else "👆 Tap the green GPS button above while standing on your plot (you can capture 1 spot or walk 3–4 corners). Or switch to **Paste Coordinates**."
            )

    else:
        st.text_input(
            "ನಿರ್ದೇಶಾಂಕ ಅಥವಾ ಗೂಗಲ್ ಮ್ಯಾಪ್ಸ್ ಲಿಂಕ್ ಅಂಟಿಸಿ {Paste Coordinates / Map Link}:"
            if is_kn
            else "Paste Coordinates or Google Maps Link:",
            placeholder="15.850123, 74.501234  or  https://maps.google.com/?q=15.85,74.50",
            key="paste_coords_raw",
            on_change=_sync_pasted_coords,
        )

        paste_status = st.session_state.get("paste_coords_status")
        if paste_status and st.session_state.get("paste_coords_raw", "").strip():
            if paste_status["valid"]:
                st.success(
                    f"✅ {'ನಿರ್ದೇಶಾಂಕ ಗುರುತಿಸಲಾಗಿದೆ:' if is_kn else 'Parsed coordinates:'} "
                    f"`{paste_status['lat']:.6f}° N, {paste_status['lon']:.6f}° E`"
                )
                if not paste_status["in_karnataka"]:
                    st.warning(
                        "⚠️ ಈ ನಿರ್ದೇಶಾಂಕಗಳು ಕರ್ನಾಟಕದ ಹೊರಗಿವೆ; ISRO Bhuvan & CGWB ಕರ್ನಾಟಕ ದತ್ತಾಂಶ ಪೂರ್ಣವಾಗಿ ಅನ್ವಯವಾಗದಿರಬಹುದು."
                        if is_kn
                        else "⚠️ Coordinates are outside Karnataka; ISRO Bhuvan & CGWB Karnataka layers may have limited coverage."
                    )
            else:
                st.error("❌ " + (paste_status["error_kn"] if is_kn else paste_status["error_en"]))

        col_g1, col_g2 = st.columns(2)
        with col_g1:
            if "input_user_lat" not in st.session_state:
                st.session_state["input_user_lat"] = 15.850000
            custom_lat = st.number_input(
                "ಅಕ್ಷಾಂಶ {Latitude °N}:" if is_kn else "Latitude (°N):",
                min_value=6.0,
                max_value=38.0,
                step=0.0001,
                format="%.6f",
                key="input_user_lat",
            )
        with col_g2:
            if "input_user_lon" not in st.session_state:
                st.session_state["input_user_lon"] = 74.500000
            custom_lon = st.number_input(
                "ರೇಖಾಂಶ {Longitude °E}:" if is_kn else "Longitude (°E):",
                min_value=68.0,
                max_value=98.0,
                step=0.0001,
                format="%.6f",
                key="input_user_lon",
            )

        active_survey_no = st.text_input(
            "ಸರ್ವೆ ನಂಬರ್ {Survey No.} (ಐಚ್ಛಿಕ):" if is_kn else "Survey No. / Plot ID (Optional):",
            placeholder="ಉದಾ: Sy No 142/2A" if is_kn else "e.g., Sy No 142/2A or 88/1",
            key="cadastral_survey_no",
        ).strip()
        is_ready_to_analyze = True

    # Show detected regional district whenever coordinates are ready
    if is_ready_to_analyze and custom_lat is not None and custom_lon is not None:
        detected_district = borewell_model.find_nearest_district(custom_lat, custom_lon)
        st.info(
            f"📍 **{'ಪ್ರಾದೇಶಿಕ ಅಂತರ್ಜಲ ವಲಯ {Nearest District}:' if is_kn else 'Detected Regional Zone:'}** "
            f"**{DISTRICTS_KN.get(detected_district, detected_district)} ({detected_district})**"
        )
    else:
        detected_district = "Belagavi"

with c_farm:
    st.markdown(
        "**🌾 2. ರೈತರು ನೀಡುವ ಜಮೀನಿನ ಹೆಚ್ಚುವರಿ ಮಾಹಿತಿ {Additional Farmer Field Inputs}**"
        if is_kn
        else "**🌾 2. Additional Farmer Field Observations**"
    )

    col_ac, col_topo = st.columns(2)
    with col_ac:
        land_acres_options = {
            0.5: "0.5 ಎಕರೆ {20 Guntas}" if is_kn else "0.5 Acre (20 Guntas)",
            1.0: "1.0 ಎಕರೆ {1 Acre}" if is_kn else "1.0 Acre",
            2.0: "2.0 ಎಕರೆ {2 Acres}" if is_kn else "2.0 Acres",
            3.0: "3.0 ಎಕರೆ {3 Acres}" if is_kn else "3.0 Acres",
            5.0: "5.0 ಎಕರೆ {5 Acres}" if is_kn else "5.0 Acres",
            10.0: "10.0+ ಎಕರೆ {10+ Acres}" if is_kn else "10.0+ Acres",
        }
        sel_acres = st.selectbox(
            "ಜಮೀನಿನ ವಿಸ್ತೀರ್ಣ {Plot Size}:" if is_kn else "Field Plot Size (Acres):",
            list(land_acres_options.keys()),
            index=2,
            format_func=lambda x: land_acres_options[x],
        )
    with col_topo:
        topo_options = {
            "plain": "ಸಾಮಾನ್ಯ ಬಯಲು {Plain / Mid-slope}" if is_kn else "Plain / Mid-slope",
            "valley": "ಕಣಿವೆ / ತಗ್ಗು {Valley / Lowland}" if is_kn else "Valley / Lowland (High Recharge)",
            "upland": "ಎತ್ತರದ ದಿಣ್ಣೆ {Upland / Ridge}" if is_kn else "Upland / Ridge (Fast Runoff)",
        }
        topo_choice = st.selectbox(
            "ಭೂಮಿಯ ಇಳಿಜಾರು {Topography}:" if is_kn else "Land Topography:",
            list(topo_options.keys()),
            format_func=lambda x: topo_options[x],
            index=0,
        )

    col_soil, col_moist = st.columns(2)
    with col_soil:
        soil_options = {
            "red": "ಕೆಂಪು ಮಣ್ಣು {Red Sandy Loam}" if is_kn else "Red Sandy Loam",
            "black": "ಕಪ್ಪು ಜೇಡಿ ಮಣ್ಣು {Black Clay}" if is_kn else "Deep Black Clay Soil",
            "laterite": "ಜಂಬಿಟ್ಟಿಗೆ ಮಣ್ಣು {Laterite}" if is_kn else "Laterite Crust Soil",
            "alluvial": "ಮೆಕ್ಕಲು ಮಣ್ಣು {River Alluvial}" if is_kn else "River Alluvial Soil",
        }
        soil_choice = st.selectbox(
            "ಮಣ್ಣಿನ ವಿಧ {Soil Type}:" if is_kn else "Soil Profile:",
            list(soil_options.keys()),
            format_func=lambda x: soil_options[x],
            index=0,
        )
    with col_moist:
        moist_options = {
            "normal": "ಸಾಮಾನ್ಯ ಭೂಮಿ {Normal}" if is_kn else "Normal Ground",
            "green_moist": "ಹಸಿರು / ತೇವಾಂಶ / ಹುತ್ತ {Moist / Green Patch}" if is_kn else "Year-round Green / Damp / Termite Mounds",
            "dry": "ಒಣ / ಕಲ್ಲಿನ ನೆಲ {Dry / Parched}" if is_kn else "Very Dry / Parched Surface",
        }
        moisture_choice = st.selectbox(
            "ಮೇಲ್ಮೈ ತೇವಾಂಶ {Surface Moisture}:" if is_kn else "Surface Moisture / Vegetation:",
            list(moist_options.keys()),
            format_func=lambda x: moist_options[x],
            index=0,
        )

    rock_options = {
        "none": "ಬಂಡೆ ಕಾಣಿಸುವುದಿಲ್ಲ {Deep Soil Cover}" if is_kn else "No Exposed Rock (Soil Cover)",
        "weathered": "ಶಿಥಿಲಗೊಂಡ ಬಿರುಕು ಬಂಡೆ {Weathered/Cracked}" if is_kn else "Weathered / Cracked Rock Visible",
        "hard_boulder": "ಗಟ್ಟಿ ಒಂಟಿ ಬಂಡೆ ಹೊರಚಾಚಿದೆ {Massive Hard Rock}" if is_kn else "Massive Unjointed Hard Boulder",
    }
    rock_choice = st.selectbox(
        "ಮೇಲ್ಮೈ ಶಿಲೆ {Surface Rock Observation}:" if is_kn else "Surface Rock Outcrop:",
        list(rock_options.keys()),
        format_func=lambda x: rock_options[x],
        index=0,
    )

    col_w1, col_w2 = st.columns(2)
    with col_w1:
        working_wells = st.slider(
            "500m ಒಳಗೆ ನೀರಿರುವ ಬೋರ್‌ವೆಲ್" if is_kn else "Working borewells (<500m)",
            min_value=0,
            max_value=5,
            value=1,
        )
        working_depth_ft = st.number_input(
            "ಪಕ್ಕದ ಬೋರ್‌ನಲ್ಲಿ ನೀರು ಸಿಕ್ಕ ಆಳ (ft, ಗೊತ್ತಿದ್ದರೆ):" if is_kn else "Neighbor working well depth (ft, 0 if unknown):",
            min_value=0,
            max_value=1500,
            value=0,
            step=20,
        )
    with col_w2:
        dry_wells = st.slider(
            "500m ಒಳಗೆ ಬತ್ತಿದ ಬೋರ್‌ವೆಲ್" if is_kn else "Dry/failed borewells (<500m)",
            min_value=0,
            max_value=5,
            value=0,
        )
        dry_depth_ft = st.number_input(
            "ವಿಫಲ ಬೋರ್‌ವೆಲ್ ಕೊರೆದ ಆಳ (ft, ಗೊತ್ತಿದ್ದರೆ):" if is_kn else "Neighbor dry well depth (ft, 0 if unknown):",
            min_value=0,
            max_value=1500,
            value=0,
            step=20,
        )

    water_body = st.checkbox(
        "500 ಮೀಟರ್ ಒಳಗೆ ಕೆರೆ, ಹಳ್ಳ ಅಥವಾ ಕಾಲುವೆ ಇದೆ" if is_kn else "Lake, stream, pond or canal within 500m",
        value=False,
    )

if is_ready_to_analyze:
    bw_step_slot.progress(100, text=i18n.t("Step 3: Results & Borewell Map"))
    # --- RUN HYDROGEOLOGICAL & BOREWELL CALCULATION ---
    res = borewell_model.calculate_borewell_feasibility(
        district=detected_district,
        topography=topo_choice,
        nearby_working=working_wells,
        nearby_dry=dry_wells,
        has_water_body=water_body,
        soil_type=soil_choice,
        custom_lat=custom_lat,
        custom_lon=custom_lon,
        survey_no=active_survey_no,
        land_acres=sel_acres,
        location_mode=location_mode,
        gps_points=gps_points_active,
        nearby_working_depth_ft=working_depth_ft if working_depth_ft > 0 else None,
        nearby_dry_depth_ft=dry_depth_ft if dry_depth_ft > 0 else None,
        surface_moisture=moisture_choice,
        rock_outcrop=rock_choice,
        use_isro_bhuvan=True,
    )

    exact_points = res["exact_points"]
    primary_station = res["primary_station"]
    bhuvan = res.get("isro_bhuvan") or {}

    # --- GOVERNMENT ISRO BHUVAN + INDIA-WRIS OBSERVATION SOURCE BANNER ---
    st.markdown("---")
    col_src1, col_src2 = st.columns(2)

    with col_src1:
        with st.container(border=True):
            st.markdown(
                f"🛰️ **{'ಇಸ್ರೋ ಭುವನ್-ಭೂಜಲ್ {ISRO Bhuvan-Bhujal 1:50,000}:' if is_kn else 'ISRO Bhuvan-Bhujal Satellite Hydrogeology:'}**"
            )
            if bhuvan.get("available"):
                geom_txt = bhuvan.get("geomorphology") or "Mapped"
                lith_txt = bhuvan.get("lithology") or primary_station["aquifer_rock"]
                st.markdown(f"**{bhuvan.get('prospect_kn' if is_kn else 'prospect_en')}**")
                st.caption(f"Geomorphology: `{geom_txt}` | Rock: `{lith_txt}`")
                lin = bhuvan.get("nearest_lineament")
                if lin:
                    st.success(
                        f"⚡ {'ಹತ್ತಿರದ ಶಿಲಾ ಬಿರುಕು ರೇಖೆ:' if is_kn else 'Nearest ISRO Fracture Lineament:'} "
                        f"**{int(lin['distance_m'])} m** ({int(lin['bearing_deg'])}°) — {lin.get('sub_stru')}"
                    )
                else:
                    st.caption(
                        "5 ಕಿ.ಮೀ ವ್ಯಾಪ್ತಿಯಲ್ಲಿ ಪ್ರಮುಖ ಇಸ್ರೋ ಲೈನ್‌ಮೆಂಟ್ ಗುರುತಿಲ್ಲ."
                        if is_kn
                        else "No major ISRO-mapped lineament within 5 km search radius."
                    )
            else:
                st.markdown(f"**{bhuvan.get('prospect_kn' if is_kn else 'prospect_en')}**")
                st.caption(
                    "ಲೈವ್ ಇಸ್ರೋ ಭುವನ್ ಸಂಪರ್ಕ ಸಿಗದ ಕಾರಣ CGWB/India-WRIS ಆಧಾರ ಬಳಸಲಾಗಿದೆ."
                    if is_kn
                    else "Using local CGWB / India-WRIS baseline (ISRO Bhuvan WMS unavailable or outside coverage)."
                )
            st.markdown(
                f"[🌐 {'ಇಸ್ರೋ ಭುವನ್-ಭೂಜಲ್ ಪೋರ್ಟಲ್' if is_kn else 'Open ISRO Bhuvan-Bhujal'}](https://bhuvan-app1.nrsc.gov.in/gwis/)"
            )

    with col_src2:
        with st.container(border=True):
            st.markdown(
                f"🏛️ **{'ಭಾರತ ಸರ್ಕಾರದ ವೀಕ್ಷಣಾ ಕೇಂದ್ರ {India-WRIS / CGWB}:' if is_kn else 'India-WRIS / CGWB Observation Station:'}**"
            )
            st.markdown(
                f"**{primary_station['station_name_kn'] if is_kn else primary_station['station_name']}** "
                f"(`{primary_station['cgwb_well_id']}`) | {'ಅಂತರ:' if is_kn else 'Distance:'} **{res['distance_to_station_km']} km**"
            )
            st.caption(
                f"ಅಂತರ್ಜಲ ಮಟ್ಟ: ಬೇಸಿಗೆ {primary_station['water_level_pre_m']}m ({int(primary_station['water_level_pre_m']*3.28)} ft) | "
                f"ಮಳೆಗಾಲ {primary_station['water_level_post_m']}m ({int(primary_station['water_level_post_m']*3.28)} ft) | "
                f"ಪ್ರವೃತ್ತಿ: {primary_station['decadal_trend_m_yr']:+.2f} m/yr"
                if is_kn
                else
                f"Water Table: Pre-monsoon {primary_station['water_level_pre_m']}m ({int(primary_station['water_level_pre_m']*3.28)} ft) | "
                f"Post-monsoon {primary_station['water_level_post_m']}m ({int(primary_station['water_level_post_m']*3.28)} ft) | "
                f"10-Yr Trend: {primary_station['decadal_trend_m_yr']:+.2f} m/yr"
            )
            st.markdown(
                f"[🌐 {'India-WRIS ಪೋರ್ಟಲ್' if is_kn else 'Open India-WRIS Portal'}](https://indiawris.gov.in/wris/#/groundWater)"
            )
            wris_live = res.get("wris_live") or {}
            if wris_live.get("available"):
                st.success(
                    (
                        f"📡 **ಲೈವ್ CGWB ಟೆಲಿಮೆಟ್ರಿ ({wris_live['stationCode']}):** "
                        f"{wris_live['stationName']} ({wris_live['distance_km']} km) — "
                        f"ನೀರಿನ ಮಟ್ಟ: **{wris_live['water_depth_m']}m** ({wris_live['dataTime']})"
                        if is_kn
                        else
                        f"📡 **Live CGWB Telemetry ({wris_live['stationCode']}):** "
                        f"{wris_live['stationName']} ({wris_live['distance_km']} km) — "
                        f"Depth to water: **{wris_live['water_depth_m']}m** ({wris_live['dataTime']})"
                    )
                )

    # --- A5: WATER-DROP CIRCULAR PROBABILITY GAUGE ---
    ui.render_water_gauge(res["final_prob"], i18n.t("Estimated Water Success"))

    # --- 4 KEY STATS ROW ---
    col_m1, col_m2, col_m3, col_m4 = st.columns(4)

    with col_m1:
        with st.container(border=True):
            st.markdown(f"**{'ನೀರು ಸಿಗುವ ಅಂದಾಜು ಆಳ' if is_kn else 'Estimated Depth Range'}**")
            st.markdown(f"### {res['est_min_ft']} - {res['est_max_ft']} {'ಅಡಿ {ft}' if is_kn else 'feet'}")
            st.caption(f"{int(res['est_min_ft']*0.3048)} - {int(res['est_max_ft']*0.3048)} m")

    with col_m2:
        with st.container(border=True):
            st.markdown(f"**{'ನೀರಿನ ಜಲಬಲ {Yield}' if is_kn else 'Water Force & Yield'}**")
            st.markdown(f"### {res['yield_inches']} {'ಇಂಚು' if is_kn else 'Inches'}")
            st.caption(f"{res['yield_lpm']} LPM ({res['rec_pump_hp']})")

    with col_m3:
        with st.container(border=True):
            st.markdown(f"**{'ವೈಜ್ಞಾನಿಕ ಸಾಧ್ಯತೆ %' if is_kn else 'Scientific Probability'}**")
            st.markdown(f"### {res['final_prob']}%")
            st.caption(res["prob_category_kn"] if is_kn else res["prob_category"])

    with col_m4:
        with st.container(border=True):
            st.markdown(f"**{'CGWB ತಾಲೂಕು ಸ್ಥಿತಿ' if is_kn else 'CGWB Taluk Status'}**")
            st.markdown(f"### {res['cgwb_status_kn'].split('{')[0].strip() if is_kn else res['cgwb_status']}")
            st.caption(f"ಬಳಕೆ: {res['extraction_pct']}%" if is_kn else f"Extraction: {res['extraction_pct']}%")

    st.info("ℹ️ " + (res["confidence_note_kn"] if is_kn else res["confidence_note_en"]))

    # ==============================================================================
    # CADASTRAL SURVEY VERIFICATION (ONLY IN COORDINATES MODE WHEN SURVEY NO GIVEN)
    # ==============================================================================
    cad_info = res.get("cadastral_info")
    if cad_info and cad_info.get("valid"):
        with st.container(border=True):
            st.markdown(
                "### 🪨 "
                + (
                    f"ಕಂದಾಯ ಸರ್ವೆ ನಕ್ಷೆ ಉಲ್ಲೇಖ: **{cad_info['display_code']}**"
                    if is_kn
                    else f"Cadastral Survey Reference: **{cad_info['display_code']}**"
                )
            )
            cad_c1, cad_c2, cad_c3 = st.columns(3)
            with cad_c1:
                st.markdown(f"**{'ಸರ್ವೆ ನಂಬರ್:' if is_kn else 'Survey Number:'}** {cad_info['display_code']}")
            with cad_c2:
                st.markdown(f"**{'ವಲಯ:' if is_kn else 'Sector:'}** {cad_info['sector_kn'] if is_kn else cad_info['sector_en']}")
            with cad_c3:
                st.markdown(
                    f"**{'ಗಡಿ ಕಲ್ಲು:' if is_kn else 'Boundary Stone:'}** "
                    f"{cad_info['boundary_stone_ref_kn'] if is_kn else cad_info['boundary_stone_ref_en']}"
                )

    # ==============================================================================
    # EXACT BOREWELL POINTS & FIELD MARKS SECTION
    # ==============================================================================
    st.markdown("---")
    st.markdown(
        f"### 🎯 {'ಜಮೀನಿನಲ್ಲಿ ಶಿಫಾರಸು ಮಾಡಿದ ಬೋರ್‌ವೆಲ್ ಪಾಯಿಂಟ್‌ಗಳು' if is_kn else 'Recommended Borewell Points on Your Field'}"
    )
    mode_desc = (
        ("ರೈತರ ಲೈವ್ ಜಿಪಿಎಸ್ + ಜಮೀನು ಮಾಹಿತಿ" if is_kn else "Farmer Live Mobile GPS + Field Inputs")
        if location_mode == "gps"
        else ("ಅಂಟಿಸಿದ ನಿರ್ದೇಶಾಂಕಗಳು" if is_kn else "Pasted Coordinates")
    )
    st.caption(
        f"📍 {mode_desc}: `{res['user_lat']:.6f}° N, {res['user_lon']:.6f}° E` | "
        f"{DISTRICTS_KN.get(res['district'], res['district'])} ({res['district']})"
    )

    for pt in exact_points:
        is_p3 = (pt["point_id"] == 3)
        with st.container(border=True):
            col_hdr1, col_hdr2 = st.columns([3, 1.2])
            with col_hdr1:
                st.markdown(f"#### {pt['name_kn'] if is_kn else pt['name_en']}")
                st.markdown(
                    f"<span style='background:{pt['badge_color']}; color:#ffffff; padding:0.25rem 0.75rem; border-radius:12px; font-weight:bold; font-size:0.85rem;'>"
                    f"{pt['tag_kn'] if is_kn else pt['tag_en']} — {'ಗ್ರೇಡ್:' if is_kn else 'Grade:'} {pt['grade']}</span>",
                    unsafe_allow_html=True,
                )
            with col_hdr2:
                st.link_button(
                    f"🧭 {'ಗೂಗಲ್ ಮ್ಯಾಪ್‌ನಲ್ಲಿ ನಡೆಯಿರಿ' if is_kn else 'Navigate in Google Maps'}",
                    pt["nav_url"],
                    width="stretch",
                )

            st.markdown("<br>", unsafe_allow_html=True)
            d1, d2, d3, d4 = st.columns(4)
            with d1:
                st.markdown(f"**📍 {'ನಿಖರ ಜಿಪಿಎಸ್ ನಿರ್ದೇಶಾಂಕಗಳು' if is_kn else 'Exact Coordinates'}**")
                st.code(f"{pt['lat']:.6f}° N\n{pt['lon']:.6f}° E", language=None)
            with d2:
                st.markdown(f"**📏 {'ದಿಕ್ಕು & ಅಂತರ' if is_kn else 'Direction & Distance'}**")
                st.markdown(f"### {pt['distance_m']}m")
                st.caption(pt["direction_kn"] if is_kn else pt["direction_en"])
            with d3:
                st.markdown(f"**🌊 {'ಅಂದಾಜು ಜಲಬಲ {Yield}' if is_kn else 'Estimated Yield'}**")
                st.markdown(f"### {pt['yield_inches_kn'] if is_kn else pt['yield_inches_en']}")
                st.caption(pt["yield_lpm"] + f" ({pt['yield_force_kn'] if is_kn else pt['yield_force_en']})")
            with d4:
                st.markdown(f"**⛏️ {'ಜಲಸೆಲೆ ಸಿಗುವ ಆಳ' if is_kn else 'Aquifer Strike Depth'}**")
                st.markdown(f"### {pt['main_strike_ft_kn'] if is_kn else pt['main_strike_ft_en']}")
                first_lbl = f"1ನೇ ಸೆಲೆ: {pt['first_water_ft_kn']}" if is_kn else f"1st Strike: {pt['first_water_ft_en']}"
                avoid_lbl = "ಆಳ ಕೊರೆದರೂ ಅಪಾಯ" if is_kn else "High dry-hole risk"
                st.caption(first_lbl if not is_p3 else avoid_lbl)

            st.markdown(
                f"**🚩 {'ಜಮೀನಿನಲ್ಲಿ ಗುರುತು ಮಾಡುವ ವಿಧಾನ {Field Marking}:' if is_kn else 'Physical Field Marking Guide:'}** "
                f"{pt['field_marking_kn'] if is_kn else pt['field_marking_en']}"
            )
            st.markdown(
                f"🔬 **{'ಜಲಭೂವಿಜ್ಞಾನ ವಿವರಣೆ {Hydrogeology}:' if is_kn else 'Scientific Hydrogeology:'}** "
                f"{pt['hydro_reason_kn'] if is_kn else pt['hydro_reason_en']}"
            )

    # ==============================================================================
    # INTERACTIVE MAPS (STREAMLIT NATIVE MAP + SATELLITE & ISRO BHUVAN WMS OVERLAYS)
    # ==============================================================================
    st.markdown("---")
    st.subheader("🗺️ " + ("ಜಮೀನಿನ ಪಾಯಿಂಟ್‌ಗಳು & ಇಸ್ರೋ ಭುವನ್ ನಕ್ಷೆ {Field & ISRO Map}" if is_kn else "Field Points & ISRO Bhuvan Map"))

    map_pts = [{"lat": res["user_lat"], "lon": res["user_lon"]}] + [
        {"lat": p["lat"], "lon": p["lon"]} for p in exact_points
    ] + [{"lat": p["lat"], "lon": p["lon"]} for p in gps_points_active]
    st.map(pd.DataFrame(map_pts), latitude="lat", longitude="lon", zoom=16)

    with st.expander(
        "🛰️ " + ("ಉಪಗ್ರಹ ಚಿತ್ರ + ಇಸ್ರೋ ಭುವನ್ ಭೂರೂಪಶಾಸ್ತ್ರ & ಶಿಲಾ ಬಿರುಕು ನಕ್ಷೆ {Satellite + ISRO Overlay}" if is_kn else "Satellite Map with ISRO Bhuvan Hydrogeomorphology & Lineament Overlays"),
        expanded=True,
    ):
        leaflet_html = generate_leaflet_map_html(
            center_lat=res["user_lat"],
            center_lon=res["user_lon"],
            exact_points=exact_points,
            plot_acres=res["farmer_inputs"]["land_acres"],
            is_kn=is_kn,
            cadastral_info=cad_info,
            farmer_gps_points=gps_points_active,
            plot_radius_override_m=(res.get("gps_summary") or {}).get("plot_radius_m"),
        )
        components.html(leaflet_html, height=490)

        pts_table = [
            {
                ("ಸ್ಥಳ / ಪಾಯಿಂಟ್" if is_kn else "Borewell Point"): pt["name_kn"] if is_kn else pt["name_en"],
                ("ಅಕ್ಷಾಂಶ {Latitude}" if is_kn else "Latitude"): f"{pt['lat']:.6f}° N",
                ("ರೇಖಾಂಶ {Longitude}" if is_kn else "Longitude"): f"{pt['lon']:.6f}° E",
                ("ಅಂತರ & ದಿಕ್ಕು" if is_kn else "Distance & Bearing"): pt["direction_kn"] if is_kn else pt["direction_en"],
                ("ಅಂದಾಜು ಜಲಬಲ" if is_kn else "Expected Yield"): pt["yield_inches_kn"] if is_kn else pt["yield_inches_en"],
                ("ಸಾಧ್ಯತೆ %" if is_kn else "Probability %"): f"{pt['assurance_pct']}%",
                ("ಗ್ರೇಡ್" if is_kn else "Grade"): pt["grade"],
            }
            for pt in exact_points
        ]
        st.dataframe(pd.DataFrame(pts_table), width="stretch", hide_index=True)

    # --- WATER FORCE & BUDGET ---
    with st.container(border=True):
        ycol1, ycol2 = st.columns([2, 1])
        with ycol1:
            st.markdown(
                f"#### 🌊 {'ನೀರಿನ ಸಾಮರ್ಥ್ಯ & ನೀರಾವರಿ ವಿಸ್ತೀರ್ಣ {Water Force & Irrigation}:' if is_kn else 'Water Force & Irrigation Capacity:'}"
            )
            st.write(
                f"- **ಅಂದಾಜು ನೀರಿನ ಜಲಬಲ:** **{res['yield_inches']} ಇಂಚು** ({res['yield_lpm']} LPM)\n"
                f"- **ಶಿಫಾರಸು ಮಾಡಿದ ಪಂಪ್:** **{res['rec_pump_hp']} ಸಬ್‌ಮರ್ಸಿಬಲ್ ಪಂಪ್‌ಸೆಟ್**\n"
                f"- **ನೀರಾವರಿ ವಿಸ್ತೀರ್ಣ:** **{res['drip_capacity_acres_kn']}**"
                if is_kn
                else
                f"- **Estimated Water Discharge:** **{res['yield_inches']} Inches** ({res['yield_lpm']} LPM - {res['yield_force_category']})\n"
                f"- **Recommended Pump:** **{res['rec_pump_hp']} Submersible Pump**\n"
                f"- **Feasible Irrigation Area:** **{res['drip_capacity_acres']}**"
            )
        with ycol2:
            if res["final_prob"] >= 70:
                st.success("✅ " + ("ಉತ್ತಮ ಜಲಬಲದ ನಿರೀಕ್ಷೆ" if is_kn else "High Water Potential"))
            elif res["final_prob"] >= 50:
                st.warning("⚠️ " + ("ಸಾಧಾರಣ ನೀರು - ಹನಿ ನೀರಾವರಿ ಸೂಕ್ತ" if is_kn else "Moderate Potential - Use Drip"))
            else:
                st.error("❌ " + ("ಕಡಿಮೆ ನೀರು - ಅಧಿಕ ಹಣಕಾಸಿನ ಅಪಾಯ" if is_kn else "Low Potential - High Risk"))

    with st.container(border=True):
        bcol1, bcol2 = st.columns([2, 1])
        with bcol1:
            st.markdown(f"**💰 {'ಅಂದಾಜು ಒಟ್ಟು ಹೂಡಿಕೆ ವೆಚ್ಚ' if is_kn else 'Estimated Investment Budget'}**")
            st.write(
                f"ಕೊರೆಯುವ ವೆಚ್ಚ, {res['casing_ft']} ಅಡಿ ಕೇಸಿಂಗ್ ಪೈಪ್, ಪಂಪ್ ಮತ್ತು ವಿದ್ಯುತ್ ಸಂಪರ್ಕ ಒಳಗೊಂಡಂತೆ:\n"
                f"**₹{res['total_cost_min']:,} ರಿಂದ ₹{res['total_cost_max']:,}**"
                if is_kn
                else
                f"Includes drilling charges, {res['casing_ft']} ft casing pipe, submersible pump, and electrical fitting:\n"
                f"**₹{res['total_cost_min']:,} to ₹{res['total_cost_max']:,}**"
            )
        with bcol2:
            st.info(
                f"**{'ಬೇಸಿಗೆ ಬತ್ತುವಿಕೆ ಅಪಾಯ:' if is_kn else 'Summer Dry Risk:'}**\n\n"
                f"{res['summer_risk_kn'] if is_kn else res['summer_risk']}"
            )

    st.warning(
        f"🛑 **{'ಅತಿಯಾಗಿ ಕೊರೆಯುವುದನ್ನು ನಿಲ್ಲಿಸುವ ಮಿತಿ {Hard Stop Rule}:' if is_kn else 'Maximum Economic Drilling Stop Rule:'}** "
        + (
            f"ನಿಮ್ಮ ಭಾಗದಲ್ಲಿ **{res['hard_stop_ft']} ಅಡಿಗಿಂತ** ಆಳವಾಗಿ ಕೊರೆಯಬೇಡಿ. ಈ ಆಳ ದಾಟಿದ ನಂತರ ಬಂಡೆಗಳಲ್ಲಿ ಬಿರುಕುಗಳು ಕಡಿಮೆಯಾಗಿ ವೆಚ್ಚ ಮಾತ್ರ ಹೆಚ್ಚಾಗುತ್ತದೆ."
            if is_kn
            else f"Do not drill beyond **{res['hard_stop_ft']} feet**. Deep fracture permeability drops sharply beyond this depth in hard rock."
        )
    )

    with st.expander(
        "🔬 " + ("ಬೋರ್‌ವೆಲ್ ಕೊರೆಯುವ ಮುನ್ನ ವೈಜ್ಞಾನಿಕ ಸಲಹೆಗಳು {Pre-Drilling Checklist}" if is_kn else "Pre-Drilling Scientific Checklist & Recharge"),
        expanded=False,
    ):
        st.markdown(
            "- **ವಿದ್ಯುತ್ ರೋಧಕತೆ ಪರೀಕ್ಷೆ (VES):** ಡ್ರಿಲ್ಲಿಂಗ್ ರಿಗ್ ಕರೆಯುವ ಮುನ್ನ ಗುರುತು ಮಾಡಿದ ಗೂಟದ ಮೇಲೆ ಜಲಭೂವಿಜ್ಞಾನಿಗಳಿಂದ ₹2,000–₹3,000 ವೆಚ್ಚದಲ್ಲಿ VES ಪರೀಕ್ಷೆ ಮಾಡಿಸಿ.\n"
            "- **100 ಮೀಟರ್ ಅಂತರ ನಿಯಮ:** ಪಕ್ಕದ ಹಾಲಿ ಬೋರ್‌ವೆಲ್‌ನಿಂದ ಕನಿಷ್ಠ 100 ಮೀಟರ್ (330 ಅಡಿ) ಅಂತರ ಕಾಪಾಡಿ.\n"
            f"- **ಮಳೆನೀರು ಮರುಪೂರಣ ಗುಂಡಿ:** ಬೇಸಿಗೆಯಲ್ಲಿ ~{res['summer_drop_ft']} ಅಡಿ ನೀರು ಇಳಿಯುವುದರಿಂದ ಕೇಸಿಂಗ್ ಸುತ್ತ ಮರುಪೂರಣ ಗುಂಡಿ ನಿರ್ಮಿಸಿ."
            if is_kn
            else
            "- **Electrical Resistivity (VES) Survey:** Before calling a rig, get a certified hydrogeologist to run a VES sounding directly on the marked peg.\n"
            "- **100-Meter Isolation Rule:** Maintain at least 100 meters (330 ft) spacing from active neighbor borewells.\n"
            f"- **Rainwater Recharge Pit:** Build a filter recharge pit around the casing to offset ~{res['summer_drop_ft']} ft summer drawdown."
        )

# --- FEEDBACK & FOOTER ---
ui.feedback_box()
ui.render_footer("Abhishek Hitabutti")
