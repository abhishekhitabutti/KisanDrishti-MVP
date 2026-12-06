"""
KrushiNudi Market Rates & Best-Price Selling Centers.
Author: Abhishek Hitabutti
Copyright: © 2026 Abhishek Hitabutti. All rights reserved.

Daily mandi rates for 22+ Karnataka crops, 30-day price trend graphs,
14-day statistical forecasts, and verified government/APMC/private centers
where farmers can sell their harvest for the highest price.
"""

from datetime import date, datetime
from html import escape
from pathlib import Path
import sys

# Ensure root directory is in sys.path
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

from districts import DISTRICTS, DISTRICTS_KN
import i18n
import mandi_data
import ui
from i18n import t

try:
    import krishi_marata_vahini as kmv
except Exception:
    kmv = None

is_kn = (i18n.current_lang() == "kn")

# Page Header
hero_title = "ಮಾರುಕಟ್ಟೆ ದರ & ಗರಿಷ್ಠ ಬೆಲೆ ಮಾರಾಟ ಕೇಂದ್ರಗಳು {Market Rates & Selling Centers}" if is_kn else "Market Rates & Best-Price Selling Centers"
hero_desc = (
    "ಕರ್ನಾಟಕ ಸರ್ಕಾರದ ಕೃಷಿ ಮಾರಾಟ ವಾಹಿನಿ {Krishi Marata Vahini} ದೈನಂದಿನ ಎಪಿಎಂಸಿ ದರಗಳು, ಬೆಲೆ ಏರಿಕೆ/ಇಳಿಕೆ ಮುನ್ಸೂಚನಾ ಗ್ರಾಫ್ ಹಾಗೂ "
    "ಮಧ್ಯವರ್ತಿಗಳಿಲ್ಲದೆ ಗರಿಷ್ಠ ಬೆಲೆಗೆ ಬೆಳೆ ಮಾರಾಟ ಮಾಡಲು ನಿಮ್ಮ ಜಿಲ್ಲೆಯ ಅಧಿಕೃತ ಖರೀದಿ ಕೇಂದ್ರಗಳು."
    if is_kn else
    "Daily APMC mandi rates from Government of Karnataka's Krishi Marata Vahini, 30-day price trend graphs, 14-day predictive forecasts, "
    "and verified government MSP depots, APMCs, and processing centers to sell your crop at the highest price."
)
ui.hero(hero_title, hero_desc, "📈")

# High-Impact Performance Metrics Strip
m1, m2, m3, m4 = st.columns(4)
m1.metric("ಕೃಷಿ ಮಾರಾಟ ವಾಹಿನಿ" if is_kn else "Krishi Marata Vahini", "73+ ಎಪಿಎಂಸಿಗಳು" if is_kn else "73+ APMC Mandis", "ಕರ್ನಾಟಕ ಸರ್ಕಾರ {KSAMB}")
m2.metric("ದೈನಂದಿನ ಬೆಳೆಗಳು" if is_kn else "Crops & Varieties", "122+ ಬೆಳೆಗಳು" if is_kn else "122+ Commodities", "288+ ತಳಿಗಳ ಲೈವ್ ದರ")
m3.metric("ಖರೀದಿ ಕೇಂದ್ರಗಳು & ಮಳಿಗೆಗಳು" if is_kn else "Selling Centers & Shops", "60+ ಕೇಂದ್ರಗಳು" if is_kn else "60+ Verified Hubs", "31 ಜಿಲ್ಲೆಗಳು · ಸರ್ಕಾರಿ, ಎಪಿಎಂಸಿ & FPO" if is_kn else "All 31 Districts · MSP, APMC & FPOs")
m4.metric("ರೈತರ ಸರಾಸರಿ ಉಳಿತಾಯ" if is_kn else "Farmer Extra Profit", "+15% ರಿಂದ 35%" if is_kn else "+15% to 35%", "ಮಧ್ಯವರ್ತಿ ರಹಿತ {Direct}")

# Marketplace Tabs
tab_krama, tab_district, tab_rates, tab_centers, tab_guide = st.tabs([
    "🏛️ ಕೃಷಿ ಮಾರಾಟ ವಾಹಿನಿ {Krishi Marata Vahini APMC Rates}" if is_kn else "🏛️ Krishi Marata Vahini APMC Rates",
    "📍 ಜಿಲ್ಲಾವಾರು ದೈನಂದಿನ ಎಪಿಎಂಸಿ {District-Wise Daily APMC}" if is_kn else "📍 District-Wise Daily APMC",
    "📊 ದೈನಂದಿನ ದರ & ಬೆಲೆ ಮುನ್ಸೂಚನಾ ಗ್ರಾಫ್ {Price Trends & Graphs}" if is_kn else "📊 Price Trends & Graphs",
    "🏢 ಗರಿಷ್ಠ ಬೆಲೆ ಮಾರಾಟ ಕೇಂದ್ರಗಳು {Best Price Selling Centers}" if is_kn else "🏢 Best Price Selling Centers & Mandis",
    "📋 ರೈತರ ಮಾರಾಟ ಮಾರ್ಗದರ್ಶಿ {Smart Selling Guide}" if is_kn else "📋 Smart Selling Guide & Checklist"
])

# ==============================================================================
# TAB 1: KRISHI MARATA VAHINI (GOVT OF KARNATAKA APMC DAILY COMMODITY RATES)
# ==============================================================================
with tab_krama:
    # Auto-refresh daily/hourly from Krishi Marata Vahini (+ carry forward missing crops)
    krama_bundle = kmv.fetch_latest_krama_prices() if kmv else {}
    krama_data = krama_bundle.get("data", [])
    rep_date = krama_bundle.get("report_date", "06/12/2026")
    mkts_count = krama_bundle.get("markets_count", 73)
    total_count = krama_bundle.get("total_items", len(krama_data))
    fetched_at = krama_bundle.get("fetched_at", "")
    today_cnt_home = krama_bundle.get("today_items_count", 0)
    fallback_cnt_home = krama_bundle.get("fallback_items_count", 0)

    # Official Government Header & Live Refresh Strip
    with st.container(border=True):
        col_hdr1, col_hdr2 = st.columns([3.2, 1.3])
        with col_hdr1:
            st.markdown(
                "### 🏛️ " + (
                    "ಕರ್ನಾಟಕ ರಾಜ್ಯ ಕೃಷಿ ಮಾರಾಟ ಮಂಡಳಿ {KSAMB} — ಕೃಷಿ ಮಾರಾಟ ವಾಹಿನಿ"
                    if is_kn else
                    "Karnataka State Agricultural Marketing Board (KSAMB) — Krishi Marata Vahini"
                )
            )
            st.caption(
                "ಭಾರತ ಸರ್ಕಾರ ಹಾಗೂ ಕರ್ನಾಟಕ ಸರ್ಕಾರದ ಅಧಿಕೃತ ಕೃಷಿ ಮಾರುಕಟ್ಟೆ ಪೋರ್ಟಲ್‌ನಿಂದ ನೇರ ದೈನಂದಿನ ಎಪಿಎಂಸಿ ಬೆಳೆ ದರಗಳು (ಇಂದಿನ ದರ ಇಲ್ಲದ ಬೆಳೆಗಳಿಗೆ ನಿನ್ನೆ / ಕೊನೆಯ ವರದಿ ದಿನಾಂಕದ ದರ ಸ್ವಯಂಚಾಲಿತವಾಗಿ ತೋರಿಸಲಾಗುತ್ತದೆ)."
                if is_kn else
                "Auto-updated daily APMC commodity prices from Krishi Marata Vahini (if today's trade is not reported for a crop, yesterday's / last reported rate is shown automatically)."
            )
            sync_time_tag = f" &nbsp;|&nbsp; ⏱️ `{fetched_at[11:16]} IST`" if len(fetched_at) >= 16 else ""
            st.markdown(
                f"📅 **{'ವರದಿ ದಿನಾಂಕ:' if is_kn else 'Report Date:'}** `{rep_date}` &nbsp;|&nbsp; "
                f"🏬 **{'ವರದಿ ಮಾಡಿದ ಮಾರುಕಟ್ಟೆಗಳು:' if is_kn else 'Reporting APMCs:'}** `{mkts_count} APMCs` &nbsp;|&nbsp; "
                f"🌾 **{'ದಾಖಲಾದ ತಳಿಗಳು:' if is_kn else 'Varieties Tracked:'}** `{total_count} Varieties`{sync_time_tag}"
            )
            if today_cnt_home or fallback_cnt_home:
                st.caption(
                    f"🟢 ಇಂದು ನವೀಕರಿಸಲ್ಪಟ್ಟ ತಳಿಗಳು: {today_cnt_home} · 🕒 ನಿನ್ನೆ/ಕೊನೆಯ ವರದಿ ದಿನಾಂಕದಿಂದ: {fallback_cnt_home}"
                    if is_kn
                    else f"🟢 Reported Today: {today_cnt_home} · 🕒 Carried Forward (Yesterday / Last Report): {fallback_cnt_home}"
                )
        with col_hdr2:
            st.link_button(
                "🌐 " + ("ಅಧಿಕೃತ ಪೋರ್ಟಲ್ {KRAMA}" if is_kn else "Official KRAMA Portal"),
                "https://www.krama.karnataka.gov.in/Home",
                use_container_width=True
            )
            st.link_button(
                "📜 " + ("ಕನ್ನಡ ಪೋರ್ಟಲ್ {Home_kan}" if is_kn else "Kannada Portal View"),
                "https://www.krama.karnataka.gov.in/Home_kan.aspx",
                use_container_width=True
            )

    # Refresh Action
    col_ref1, col_ref2 = st.columns([2.5, 1.5])
    with col_ref1:
        st.markdown(
            "💡 *" +
            ("ಪ್ರತಿದಿನ ಕರ್ನಾಟಕದ ಎಲ್ಲಾ 73+ ಎಪಿಎಂಸಿ ಪ್ರಾಂಗಣಗಳಲ್ಲಿ ರೈತರು ಮಾರಾಟ ಮಾಡಿದ ಅಸಲಿ ಕನಿಷ್ಠ, ಗರಿಷ್ಠ ಮತ್ತು ಮಾದರಿ ದರಗಳ ನೇರ ಪಟ್ಟಿ:"
             if is_kn else
             "Real-time daily minimum, maximum, and modal trading prices reported directly by APMC mandi yards across Karnataka:") +
            "*"
        )
    with col_ref2:
        if st.button("🔄 " + ("ಇಂದಿನ ಲೈವ್ ದರ ನವೀಕರಿಸಿ {Sync Live KRAMA Data}" if is_kn else "Sync Live KRAMA Data"), key="sync_krama_btn", use_container_width=True):
            if kmv:
                with st.spinner("ಕೃಷಿ ಮಾರಾಟ ವಾಹಿನಿ ಪೋರ್ಟಲ್‌ನಿಂದ ದರಗಳನ್ನು ಪಡೆಯಲಾಗುತ್ತಿದೆ..." if is_kn else "Fetching live rates from Krishi Marata Vahini..."):
                    updated = kmv.fetch_latest_krama_prices(force_refresh=True)
                    st.session_state["krama_dist_bundle"] = kmv.fetch_district_apmc_daily_prices(force_refresh=False)
                    krama_bundle = updated
                    krama_data = updated.get("data", krama_data)
                    rep_date = updated.get("report_date", rep_date)
                    mkts_count = updated.get("markets_count", mkts_count)
                    total_count = updated.get("total_items", total_count)
                    st.success("✅ ಕೃಷಿ ಮಾರಾಟ ವಾಹಿನಿ ಇಂದಿನ ಲೈವ್ ದರಗಳು ಯಶಸ್ವಿಯಾಗಿ ನವೀಕರಿಸಲ್ಪಟ್ಟಿವೆ!" if is_kn else "✅ Krishi Marata Vahini live rates successfully refreshed!")

    # Top Staple Crops Spotlight Bar
    st.markdown("#### 🌟 " + ("ಇಂದಿನ ಪ್ರಮುಖ ಕೃಷಿ ಉತ್ಪನ್ನಗಳ ಸರಾಸರಿ ದರಗಳು {Staple Crop Highlights}" if is_kn else "Today's Staple Crop Highlights"))
    spotlights = kmv.get_spotlight_crops(krama_data) if kmv else []
    if spotlights:
        spot_cols = st.columns(min(6, len(spotlights)))
        for i, s_item in enumerate(spotlights[:6]):
            with spot_cols[i]:
                with st.container(border=True):
                    c_title = s_item["commodity_kn"] if is_kn else s_item["commodity_en"]
                    v_title = s_item["variety_kn"] if is_kn else s_item["variety_en"]
                    st.markdown(f"**{c_title}**")
                    st.caption(f"{v_title}")
                    st.markdown(f"<div class='kn-price-spot'>₹{s_item['modal_price']:,}</div>", unsafe_allow_html=True)
                    st.caption(f"ವ್ಯಾಪ್ತಿ: ₹{s_item['min_price']:,} - ₹{s_item['max_price']:,}")

    # Search & Category Filters
    st.markdown("---")
    st.markdown("#### 🔍 " + ("ಬೆಳೆ ಮತ್ತು ವರ್ಗವಾರು ಮಾರುಕಟ್ಟೆ ದರ ಶೋಧನೆ {Search & Filter}" if is_kn else "Search & Filter APMC Crop Rates"))

    f1, f2, f3, f4 = st.columns([1.5, 1.5, 2.0, 1.5])

    # 1. Category selector
    cat_objs = kmv.get_krama_categories(krama_data) if kmv else []
    cat_options = [("All", "ಎಲ್ಲಾ ವರ್ಗಗಳು {All Categories}" if is_kn else "All Categories")] + [
        (c["category_en"], f"{c['category_kn']} ({c['count']})") for c in cat_objs
    ]

    with f1:
        sel_cat_en = st.selectbox(
            "ವರ್ಗ {Category}:" if is_kn else "Category:",
            [opt[0] for opt in cat_options],
            format_func=lambda x: dict(cat_options).get(x, x),
            key="krama_filter_cat"
        )

    # 2. Commodity selector within category
    comm_objs = kmv.get_krama_commodities(sel_cat_en, krama_data) if kmv else []
    comm_options = [("All", "ಎಲ್ಲಾ ಬೆಳೆಗಳು {All Crops}" if is_kn else "All Crops")] + [
        (c["commodity_en"], f"{c['commodity_kn']} ({c['commodity_en']})") for c in comm_objs
    ]

    with f2:
        sel_comm_en = st.selectbox(
            "ಬೆಳೆ {Commodity}:" if is_kn else "Commodity:",
            [opt[0] for opt in comm_options],
            format_func=lambda x: dict(comm_options).get(x, x),
            key="krama_filter_comm"
        )

    # 3. Live search query
    with f3:
        krama_query = st.text_input(
            "ಬೆಳೆ / ತಳಿ ಹುಡುಕಿ {Search Crop or Variety}:" if is_kn else "Search Crop or Variety:",
            placeholder="ಉದಾ: ಬ್ಯಾಡಗಿ, Sona, ಅಡಿಕೆ, Ragi, Cotton, Onion..." if is_kn else "e.g., Byadgi, Sona, Rashi, Ragi, Cotton, Onion...",
            key="krama_search_kw"
        )

    # 4. Sort By
    sort_opts = {
        "modal_desc": "💰 ಗರಿಷ್ಠ ದರ ಮೊದಲು {Highest Rate}" if is_kn else "💰 Highest Rate First",
        "modal_asc": "📉 ಕನಿಷ್ಠ ದರ ಮೊದಲು {Lowest Rate}" if is_kn else "📉 Lowest Rate First",
        "spread_desc": "↕️ ಗರಿಷ್ಠ-ಕನಿಷ್ಠ ವ್ಯತ್ಯಾಸ {Price Spread}" if is_kn else "↕️ Price Spread First",
        "name_asc": "🔤 ಬೆಳೆಯ ಹೆಸರು {Name A-Z}" if is_kn else "🔤 Commodity Name (A-Z)"
    }
    with f4:
        sel_krama_sort = st.selectbox(
            "ವಿಂಗಡಿಸಿ {Sort By}:" if is_kn else "Sort By:",
            list(sort_opts.keys()),
            format_func=lambda k: sort_opts.get(k, str(k)),
            key="krama_sort_by"
        )

    # Filtered dataset
    filtered_krama = kmv.search_krama_prices(
        category_en=sel_cat_en,
        commodity_en=sel_comm_en,
        search_query=krama_query,
        sort_by=sel_krama_sort,
        data_list=krama_data
    ) if kmv else []

    res_lbl = (
        f"{len(filtered_krama)} ಕೃಷಿ ಉತ್ಪನ್ನ ತಳಿಗಳ ದರ ಲಭ್ಯವಿದೆ ({rep_date} · {mkts_count} ಎಪಿಎಂಸಿಗಳು)"
        if is_kn else
        f"{len(filtered_krama)} Crop Varieties Found ({rep_date} · {mkts_count} APMC Yards)"
    )
    ui.render_search_badge(res_lbl)

    if not filtered_krama:
        st.warning(
            "ಹುಡುಕಾಟಕ್ಕೆ ತಕ್ಕಂತೆ ಯಾವುದೇ ಬೆಳೆಗಳು ಕಂಡುಬಂದಿಲ್ಲ. ದಯವಿಟ್ಟು ಫಿಲ್ಟರ್ ಮರುಹೊಂದಿಸಿ."
            if is_kn else
            "No crops found matching your search. Please reset filters."
        )
    else:
        # Build clean formatted table
        krama_table_rows = []
        for item in filtered_krama:
            spread = item["max_price"] - item["min_price"]
            krama_table_rows.append({
                ("ವರ್ಗ {Category}" if is_kn else "Category"): item["category_kn"] if is_kn else item["category_en"],
                ("ಬೆಳೆ {Commodity}" if is_kn else "Commodity"): item["commodity_kn"] if is_kn else item["commodity_en"],
                ("ತಳಿ / ಗುಣಮಟ್ಟ {Variety}" if is_kn else "Variety / Grade"): item["variety_kn"] if is_kn else item["variety_en"],
                ("ಕನಿಷ್ಠ ಬೆಲೆ {Min}" if is_kn else "Min Price"): f"₹{item['min_price']:,}",
                ("ಗರಿಷ್ಠ ಬೆಲೆ {Max}" if is_kn else "Max Price"): f"₹{item['max_price']:,}",
                ("ಮಾದರಿ ದರ {Modal}" if is_kn else "Modal Rate"): f"₹{item['modal_price']:,}",
                ("ವ್ಯತ್ಯಾಸ {Spread}" if is_kn else "Spread"): f"₹{spread:,}",
                ("ಪ್ರಮಾಣ {Unit}" if is_kn else "Unit"): item["unit"],
                ("ದಿನಾಂಕ {Date}" if is_kn else "Report Date"): (
                    f"{item['report_date']} 🟢" if item.get("is_today") else f"{item['report_date']} 🕒"
                ),
            })

        df_krama = pd.DataFrame(krama_table_rows)
        st.dataframe(df_krama, use_container_width=True, hide_index=True)

        # Download CSV button
        csv_data = df_krama.to_csv(index=False).encode('utf-8')
        st.download_button(
            "📥 " + ("ಇಂದಿನ ದರಗಳ ಪಟ್ಟಿಯನ್ನು CSV ಡೌನ್‌ಲೋಡ್ ಮಾಡಿ {Download CSV}" if is_kn else "Download Today's Rates CSV"),
            data=csv_data,
            file_name=f"krishi_marata_vahini_apmc_rates_{rep_date.replace('/', '-')}.csv",
            mime="text/csv",
            key="dl_krama_csv"
        )

    # Official KSAMB External Reference Resources Strip
    st.markdown("---")
    st.markdown("#### 🌐 " + ("ಕರ್ನಾಟಕ ಕೃಷಿ ಮಾರಾಟ ವಾಹಿನಿ ಅಧಿಕೃತ ಲಿಂಕ್‌ಗಳು {Official KRAMA Links}" if is_kn else "Official Krishi Marata Vahini Links"))
    k_link1, k_link2, k_link3, k_link4 = st.columns(4)
    with k_link1:
        st.link_button(
            "📊 " + ("ದೈನಂದಿನ ಬೆಲೆ & ಆವಕ ವರದಿ {Daily Reports}" if is_kn else "Daily Reports (Main_rep)"),
            "https://www.krama.karnataka.gov.in/Reports/Main_rep",
            use_container_width=True
        )
    with k_link2:
        st.link_button(
            "⚖️ " + ("ಸರ್ಕಾರಿ ಬೆಂಬಲ ಬೆಲೆ ಪಟ್ಟಿ {Govt MSP Rates}" if is_kn else "Minimum Support Prices"),
            "https://www.krama.karnataka.gov.in/Markets/MinimumSupportPrice",
            use_container_width=True
        )
    with k_link3:
        st.link_button(
            "📈 " + ("ವಾರದ ಮಾರುಕಟ್ಟೆ ವಿಶ್ಲೇಷಣೆ {Weekly Analysis}" if is_kn else "Weekly Market Analysis"),
            "https://www.krama.karnataka.gov.in/Markets/WeeklyAnalysis",
            use_container_width=True
        )
    with k_link4:
        st.link_button(
            "📜 " + ("ಅಧಿಸೂಚಿತ ಕೃಷಿ ಸರಕುಗಳು {Notified Commodities}" if is_kn else "Notified Commodities"),
            "https://www.krama.karnataka.gov.in/Markets/NotifiedCommodity",
            use_container_width=True
        )

# ==============================================================================
# TAB 2: DISTRICT-WISE & DAY-TO-DAY APMC MARKET RATES FOR EVERY CROP
# ==============================================================================
with tab_district:
    st.markdown(
        "### 📍 "
        + (
            "ಜಿಲ್ಲಾವಾರು ಮತ್ತು ದಿನನಿತ್ಯದ ಎಪಿಎಂಸಿ ಮಾರುಕಟ್ಟೆ ಬೆಳೆ ದರಗಳು {District-Wise Daily APMC}"
            if is_kn
            else "District-Wise Day-to-Day APMC Market Rates (Every Crop Marketed)"
        )
    )
    st.caption(
        "ನಿಮ್ಮ ಜಿಲ್ಲೆ, ಎಪಿಎಂಸಿ ಮಾರುಕಟ್ಟೆ ಮತ್ತು ದಿನಾಂಕವನ್ನು ಆಯ್ಕೆಮಾಡಿ ಆ ದಿನ ಮಾರಾಟವಾದ ಪ್ರತಿಯೊಂದು ಬೆಳೆಯ ಕನಿಷ್ಠ, ಗರಿಷ್ಠ, ಮಾದರಿ ದರ ಮತ್ತು ಆವಕವನ್ನು ನೋಡಿ."
        if is_kn
        else "Select a date, Karnataka district, and APMC yard to inspect every crop marketed on that day with arrivals, min, max, and modal prices."
    )

    if kmv and (
        "krama_dist_bundle" not in st.session_state
        or (not kmv._running_under_pytest() and kmv._is_cache_stale(st.session_state["krama_dist_bundle"]))
    ):
        st.session_state["krama_dist_bundle"] = kmv.fetch_district_apmc_daily_prices(force_refresh=False)
    elif "krama_dist_bundle" not in st.session_state:
        st.session_state["krama_dist_bundle"] = {}

    dist_bundle = st.session_state["krama_dist_bundle"]
    default_dt_str = dist_bundle.get("report_date") or date.today().strftime("%d/%m/%Y")
    try:
        default_dt_obj = datetime.strptime(default_dt_str, "%d/%m/%Y").date()
    except Exception:
        default_dt_obj = date.today()
    max_dt_allowed = max(date.today(), default_dt_obj)

    today_lots_cnt = dist_bundle.get("today_items_count", 0)
    fallback_lots_cnt = dist_bundle.get("fallback_items_count", 0)
    latest_full_dt = dist_bundle.get("latest_full_report_date", default_dt_str)
    if dist_bundle.get("total_items", 0) > 0:
        if today_lots_cnt > 0 and fallback_lots_cnt > 0:
            st.info(
                (
                    f"📅 **{default_dt_str}:** ಇಂದು ವರದಿಯಾದ ಬೆಳೆ ಲಾಟ್‌ಗಳು: **{today_lots_cnt}** · "
                    f"ಇಂದು ವರದಿಯಾಗದ ಬೆಳೆ/ಮಾರುಕಟ್ಟೆಗಳಿಗೆ ಹಿಂದಿನ ವರದಿ ದಿನಾಂಕದಿಂದ ({latest_full_dt}) **{fallback_lots_cnt}** ಲಾಟ್‌ಗಳನ್ನು ತೋರಿಸಲಾಗುತ್ತಿದೆ."
                )
                if is_kn
                else (
                    f"📅 **{default_dt_str}:** **{today_lots_cnt}** crop lots reported today · "
                    f"**{fallback_lots_cnt}** crop/market lots not traded today are automatically shown from yesterday / last reported date (**{latest_full_dt}**)."
                )
            )
        elif today_lots_cnt == 0 and fallback_lots_cnt > 0:
            st.info(
                (
                    f"📅 **{default_dt_str}** ರಂದು ಇನ್ನೂ ಎಪಿಎಂಸಿ ವಹಿವಾಟು ವರದಿಯಾಗಿಲ್ಲ — "
                    f"ಇತ್ತೀಚಿನ ವರದಿ ದಿನಾಂಕದ (**{latest_full_dt}**) **{fallback_lots_cnt}** ಲಾಟ್‌ಗಳ ದರಗಳನ್ನು ತೋರಿಸಲಾಗುತ್ತಿದೆ."
                )
                if is_kn
                else (
                    f"📅 No APMC trades reported yet on **{default_dt_str}** — "
                    f"automatically showing **{fallback_lots_cnt}** latest rates from last reported date (**{latest_full_dt}**)."
                )
            )

    col_dt, col_sync = st.columns([1.8, 1.5])
    with col_dt:
        sel_apmc_date = st.date_input(
            "ವರದಿ ದಿನಾಂಕ {Report Date}:" if is_kn else "APMC Report Date:",
            value=default_dt_obj,
            max_value=max_dt_allowed,
            format="DD/MM/YYYY",
            key="dist_apmc_date",
        )
        sel_date_str = sel_apmc_date.strftime("%d/%m/%Y")

    with col_sync:
        st.markdown("<div style='height:26px'></div>", unsafe_allow_html=True)
        if st.button(
            "🔄 " + (f"{sel_date_str} ಲೈವ್ ದರ ಪಡೆಯಿರಿ {{Sync Date}}" if is_kn else f"Sync Live APMC for {sel_date_str}"),
            key="sync_dist_apmc_btn",
            use_container_width=True,
        ):
            if kmv:
                with st.spinner(
                    "ಎಲ್ಲಾ ಜಿಲ್ಲೆಗಳ ಎಪಿಎಂಸಿ ಮಾರುಕಟ್ಟೆ ದರಗಳನ್ನು ಪಡೆಯಲಾಗುತ್ತಿದೆ..."
                    if is_kn
                    else "Fetching live market-wise daily APMC rates from Krishi Marata Vahini..."
                ):
                    live_bundle = kmv.fetch_district_apmc_daily_prices(
                        date_str=sel_date_str, force_refresh=True
                    )
                    st.session_state["krama_dist_bundle"] = live_bundle
                    dist_bundle = live_bundle
                    if live_bundle.get("total_items", 0) > 0:
                        t_cnt = live_bundle.get("today_items_count", 0)
                        f_cnt = live_bundle.get("fallback_items_count", 0)
                        st.success(
                            f"✅ {live_bundle['report_date']} — {live_bundle['markets_count']} APMC yards, {live_bundle['total_items']} crop lots loaded (Today: {t_cnt}, Last Report Carry-Forward: {f_cnt})!"
                        )
                    else:
                        st.warning(
                            f"⚠️ {sel_date_str} ರಂದು ಯಾವುದೇ ಎಪಿಎಂಸಿ ವರದಿ ಲಭ್ಯವಿಲ್ಲ (ರಜೆ ದಿನವಾಗಿರಬಹುದು)."
                            if is_kn
                            else f"⚠️ No APMC trades reported around {sel_date_str}. Try another date."
                        )

    dist_rows_all = dist_bundle.get("data", [])
    dist_rep_date = dist_bundle.get("report_date", sel_date_str)

    # District / Market / Commodity / Search / Sort filters
    df1, df2, df3, df4, df5 = st.columns([1.5, 1.5, 1.4, 1.6, 1.3])

    dist_counts = {}
    for r in dist_rows_all:
        dname = r.get("district", "Other / State")
        dist_counts[dname] = dist_counts.get(dname, 0) + 1

    dist_select_opts = ["All"] + sorted(DISTRICTS)
    with df1:
        sel_apmc_dist = st.selectbox(
            "ಜಿಲ್ಲೆ {District}:" if is_kn else "District:",
            dist_select_opts,
            format_func=lambda d: (
                ("ಎಲ್ಲಾ 31 ಜಿಲ್ಲೆಗಳು {All Districts}" if d == "All" else f"{DISTRICTS_KN.get(d, d)} ({dist_counts.get(d, 0)})")
                if is_kn
                else ("All 31 Districts" if d == "All" else f"{d} ({dist_counts.get(d, 0)})")
            ),
            key="dist_apmc_filter_dist",
        )

    avail_markets = kmv.get_district_apmc_markets(sel_apmc_dist, dist_rows_all) if kmv else []
    mkt_opts = ["All"] + avail_markets
    with df2:
        sel_apmc_mkt = st.selectbox(
            "ಎಪಿಎಂಸಿ ಮಾರುಕಟ್ಟೆ {APMC Yard}:" if is_kn else "APMC Market Yard:",
            mkt_opts,
            format_func=lambda m: ("ಎಲ್ಲಾ ಎಪಿಎಂಸಿಗಳು {All Yards}" if is_kn else "All APMC Yards") if m == "All" else m,
            key="dist_apmc_filter_mkt",
        )

    avail_comms = kmv.get_district_apmc_commodities(sel_apmc_dist, sel_apmc_mkt, dist_rows_all) if kmv else []
    comm_opts = ["All"] + avail_comms
    with df3:
        sel_apmc_comm = st.selectbox(
            "ಬೆಳೆ {Commodity}:" if is_kn else "Crop Marketed:",
            comm_opts,
            format_func=lambda c: ("ಎಲ್ಲಾ ಬೆಳೆಗಳು {All Crops}" if is_kn else "All Crops") if c == "All" else c,
            key="dist_apmc_filter_comm",
        )

    with df4:
        dist_search_q = st.text_input(
            "ಹುಡುಕಿ {Search}:" if is_kn else "Search Crop / Yard:",
            placeholder="ಉದಾ: Maize, Hubballi, Tur..." if is_kn else "e.g., Maize, Onion, Hubballi...",
            key="dist_apmc_search",
        )

    dist_sort_opts = {
        "modal_desc": "💰 ಗರಿಷ್ಠ ದರ {Highest Rate}" if is_kn else "💰 Highest Rate",
        "arrivals_desc": "📦 ಗರಿಷ್ಠ ಆವಕ {Highest Arrivals}" if is_kn else "📦 Highest Arrivals",
        "modal_asc": "📉 ಕನಿಷ್ಠ ದರ {Lowest Rate}" if is_kn else "📉 Lowest Rate",
        "market_asc": "🏬 ಮಾರುಕಟ್ಟೆ A-Z {Yard A-Z}" if is_kn else "🏬 Market Yard (A-Z)",
        "name_asc": "🔤 ಬೆಳೆ A-Z {Crop A-Z}" if is_kn else "🔤 Crop (A-Z)",
    }
    with df5:
        sel_dist_sort = st.selectbox(
            "ವಿಂಗಡಿಸಿ {Sort}:" if is_kn else "Sort By:",
            list(dist_sort_opts.keys()),
            format_func=lambda k: dist_sort_opts.get(k, str(k)),
            key="dist_apmc_sort",
        )

    filtered_dist_rows = (
        kmv.search_district_apmc_prices(
            district=sel_apmc_dist,
            market=sel_apmc_mkt,
            commodity=sel_apmc_comm,
            search_query=dist_search_q,
            sort_by=sel_dist_sort,
            data_list=dist_rows_all,
        )
        if kmv
        else []
    )

    # 4 Summary KPIs
    rep_mkts_n = len({x["market"] for x in filtered_dist_rows})
    total_arr = sum(int(x.get("arrivals", 0)) for x in filtered_dist_rows)
    top_row = max(filtered_dist_rows, key=lambda x: x["modal_price"]) if filtered_dist_rows else None

    dm1, dm2, dm3, dm4 = st.columns(4)
    dm1.metric(
        "ವರದಿ ಮಾಡಿದ ಎಪಿಎಂಸಿಗಳು" if is_kn else "Reporting APMC Yards",
        f"{rep_mkts_n}",
        dist_rep_date,
    )
    dm2.metric(
        "ಮಾರಾಟವಾದ ಬೆಳೆ ಲಾಟ್‌ಗಳು" if is_kn else "Crop Lots Traded",
        f"{len(filtered_dist_rows)}",
        f"{len({x['commodity_en'] for x in filtered_dist_rows})} " + ("ಬೆಳೆಗಳು" if is_kn else "crops"),
    )
    dm3.metric(
        "ಒಟ್ಟು ಆವಕ {Arrivals}" if is_kn else "Total Arrivals",
        f"{total_arr:,}",
        "ಕ್ವಿಂಟಾಲ್ / ಘಟಕಗಳು" if is_kn else "Quintals / Units",
    )
    dm4.metric(
        "ಗರಿಷ್ಠ ಮಾದರಿ ದರ" if is_kn else "Highest Modal Rate",
        f"₹{top_row['modal_price']:,}" if top_row else "—",
        (f"{top_row['commodity_en']} ({top_row['market']})" if top_row else ""),
    )

    if not filtered_dist_rows:
        st.info(
            f"ℹ️ **{dist_rep_date}** ರಂದು ಆಯ್ಕೆ ಮಾಡಿದ ಜಿಲ್ಲೆ/ಫಿಲ್ಟರ್‌ಗೆ ಯಾವುದೇ ಎಪಿಎಂಸಿ ವಹಿವಾಟು ದಾಖಲಾಗಿಲ್ಲ. "
            "ಕೆಳಗಿನ ಜಿಲ್ಲಾವಾರು ಸಾರಾಂಶದಲ್ಲಿ ಸಕ್ರಿಯ ಮಾರುಕಟ್ಟೆಗಳನ್ನು ನೋಡಿ ಅಥವಾ ಬೇರೆ ದಿನಾಂಕ ಸಿಂಕ್ ಮಾಡಿ."
            if is_kn
            else f"ℹ️ No APMC trades reported for this district/filter on **{dist_rep_date}**. "
            "Check active reporting districts in the summary below or sync another date."
        )
    else:
        table_rows = []
        for item in filtered_dist_rows:
            d_label = (
                f"{DISTRICTS_KN.get(item['district'], item['district'])} ({item['district']})"
                if is_kn
                else item["district"]
            )
            table_rows.append({
                ("ಜಿಲ್ಲೆ {District}" if is_kn else "District"): d_label,
                ("ಎಪಿಎಂಸಿ ಮಾರುಕಟ್ಟೆ {APMC}" if is_kn else "APMC Market"): item["market"],
                ("ಬೆಳೆ {Commodity}" if is_kn else "Crop"): item["commodity_kn"] if is_kn else item["commodity_en"],
                ("ತಳಿ {Variety}" if is_kn else "Variety"): item["variety"],
                ("ಗ್ರೇಡ್ {Grade}" if is_kn else "Grade"): item["grade"],
                ("ಆವಕ {Arrivals}" if is_kn else "Arrivals"): item["arrivals"],
                ("ಘಟಕ {Unit}" if is_kn else "Unit"): item["unit"],
                ("ಕನಿಷ್ಠ ₹ {Min}" if is_kn else "Min ₹"): f"₹{item['min_price']:,}",
                ("ಗರಿಷ್ಠ ₹ {Max}" if is_kn else "Max ₹"): f"₹{item['max_price']:,}",
                ("ಮಾದರಿ ದರ ₹ {Modal}" if is_kn else "Modal Rate ₹"): f"₹{item['modal_price']:,}",
                ("ದಿನಾಂಕ {Date}" if is_kn else "Date"): (
                    f"{item['report_date']} (Today)" if item.get("is_today") else f"{item['report_date']} (Last Report)"
                ),
            })
        df_dist = pd.DataFrame(table_rows)
        st.dataframe(df_dist, width="stretch", hide_index=True)

        dist_csv = df_dist.to_csv(index=False).encode("utf-8")
        st.download_button(
            "📥 " + ("ಜಿಲ್ಲಾವಾರು ಎಪಿಎಂಸಿ ದರ CSV ಡೌನ್‌ಲೋಡ್ {Download CSV}" if is_kn else "Download District APMC Rates CSV"),
            data=dist_csv,
            file_name=f"district_apmc_rates_{dist_rep_date.replace('/', '-')}.csv",
            mime="text/csv",
            key="dl_dist_apmc_csv",
        )

    # All-Districts Daily Summary Expander
    with st.expander(
        "🗺️ " + (f"ಎಲ್ಲಾ ಜಿಲ್ಲೆಗಳ ಎಪಿಎಂಸಿ ದೈನಂದಿನ ಸಾರಾಂಶ ({dist_rep_date})" if is_kn else f"All Reporting Districts Summary ({dist_rep_date})"),
        expanded=(not filtered_dist_rows),
    ):
        summary_list = kmv.get_district_apmc_summary(dist_rows_all) if kmv else []
        if summary_list:
            sum_rows = [
                {
                    ("ಜಿಲ್ಲೆ" if is_kn else "District"): f"{DISTRICTS_KN.get(s['district'], s['district'])} ({s['district']})" if is_kn else s["district"],
                    ("ಎಪಿಎಂಸಿ ಸಂಖ್ಯೆ" if is_kn else "APMC Yards"): s["markets_count"],
                    ("ಮಾರುಕಟ್ಟೆಗಳು" if is_kn else "Reporting Markets"): s["markets_list"],
                    ("ಬೆಳೆಗಳ ಸಂಖ್ಯೆ" if is_kn else "Crops Traded"): s["commodities_count"],
                    ("ಒಟ್ಟು ಲಾಟ್‌ಗಳು" if is_kn else "Total Lots"): s["lots"],
                    ("ಒಟ್ಟು ಆವಕ" if is_kn else "Total Arrivals"): f"{s['total_arrivals']:,}",
                    ("ಗರಿಷ್ಠ ಬೆಳೆ" if is_kn else "Top Crop & Rate"): f"{s['top_crop']} (₹{s['top_modal']:,})",
                }
                for s in summary_list
            ]
            st.dataframe(pd.DataFrame(sum_rows), width="stretch", hide_index=True)

# ==============================================================================
# TAB 3: DAILY MARKET RATES, 30-DAY GRAPHS & 14-DAY PRICE FORECASTS
# ==============================================================================
with tab_rates:
    st.markdown("### 🌾 " + ("ದೈನಂದಿನ ಮಾರುಕಟ್ಟೆ ದರಗಳು & ಬೆಲೆ ಏರಿಕೆ/ಇಳಿಕೆ ಗ್ರಾಫ್" if is_kn else "Daily Mandi Rates & Price Trend Forecasts"))
    st.caption(
        "ನಿಮ್ಮ ಬೆಳೆಯನ್ನು ಆಯ್ಕೆಮಾಡಿ ಇಂದಿನ ಮಾರುಕಟ್ಟೆ ದರ, 30 ದಿನಗಳ ಸರಾಸರಿ ಹಾಗೂ ಬೆಲೆ ಏರಿಕೆಯಾಗುವುದೇ ಅಥವಾ ಇಳಿಕೆಯಾಗುವುದೇ ಎಂಬ ಮುನ್ಸೂಚನೆಯನ್ನು ಪರಿಶೀಲಿಸಿ."
        if is_kn else
        "Select your crop below to see today's modal price, 30-day historical average, and AI/expert forecast on whether prices will rise or fall."
    )

    all_crops = mandi_data.get_all_crops()
    crop_options = {c["id"]: (f"{c['name_kn']} ({c['name_en']})" if is_kn else f"{c['name_en']} ({c['name_kn']})") for c in all_crops}

    # Crop selector with trend indicator badge
    sel_crop_id = st.selectbox(
        "ಬೆಳೆಯನ್ನು ಆಯ್ಕೆಮಾಡಿ {Select Crop}:" if is_kn else "Select Crop:",
        list(crop_options.keys()),
        index=0,
        format_func=lambda cid: crop_options[cid]
    )

    crop_data = mandi_data.get_crop_data(sel_crop_id)
    history, forecast = mandi_data.generate_crop_history(crop_data)

    # 4 Key Metrics Cards
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        with st.container(border=True):
            trend_icon = "📈" if crop_data["trend"] == "up" else ("📉" if crop_data["trend"] == "down" else "⚖️")
            rep_dt_lbl = crop_data.get("live_report_date", "")
            is_live_today = crop_data.get("live_is_today", False)
            if crop_data.get("is_live_apmc"):
                k1_hdr = (
                    ("ಇಂದಿನ ಎಪಿಎಂಸಿ ದರ" if is_live_today else f"ಕೊನೆಯ ವರದಿ ದರ ({rep_dt_lbl})")
                    if is_kn
                    else ("Today's Live APMC Rate" if is_live_today else f"Latest APMC Rate ({rep_dt_lbl})")
                )
            else:
                k1_hdr = "ಇಂದಿನ ಸರಾಸರಿ ದರ {Modal}" if is_kn else "Today's Modal Rate"
            st.markdown(f"**{trend_icon} {k1_hdr}**")
            if crop_data["trend"] == "up":
                dir_badge = f"<span class='kn-trend-up'>▲ {escape(i18n.t('Rose'))}</span>"
            elif crop_data["trend"] == "down":
                dir_badge = f"<span class='kn-trend-down'>▼ {escape(i18n.t('Fell'))}</span>"
            else:
                dir_badge = f"<span class='kn-amber-badge'>● {escape(i18n.t('Steady'))}</span>"
            st.markdown(f"<div class='kn-price-primary'>₹{crop_data['today_modal']:,}</div> {dir_badge}", unsafe_allow_html=True)
            cu_val_clr = "#1B5E20"
            cu_unit_clr = "#4E342E"
            components.html(
                f"""
                <div style="font-family:'Poppins',sans-serif;font-weight:800;font-size:16px;color:{cu_val_clr};">
                  <span id="cu">₹0</span> <small style="font-weight:600;color:{cu_unit_clr};">{crop_data['unit']}</small>
                </div>
                <script>
                  (function(){{
                    var el=document.getElementById('cu'), target={int(crop_data['today_modal'])};
                    if(window.matchMedia('(prefers-reduced-motion: reduce)').matches){{ el.textContent='₹'+target.toLocaleString(); return; }}
                    var start=null, dur=800;
                    function step(ts){{
                      if(!start) start=ts;
                      var p=Math.min(1,(ts-start)/dur);
                      el.textContent='₹'+Math.round(target*p).toLocaleString();
                      if(p<1) requestAnimationFrame(step);
                    }}
                    requestAnimationFrame(step);
                  }})();
                </script>
                """,
                height=34,
            )
            src_note = (
                f" · {'ಇಂದಿನ ವರದಿ' if crop_data.get('live_is_today') else 'ಕೊನೆಯ ವರದಿ'} {crop_data.get('live_report_date')}"
                if is_kn and crop_data.get("is_live_apmc")
                else (
                    f" · {'Today' if crop_data.get('live_is_today') else 'Last Report'} ({crop_data.get('live_report_date')})"
                    if crop_data.get("is_live_apmc")
                    else ""
                )
            )
            st.caption(f"{crop_data['unit']} · {crop_data['pct_change']} " + ("ಹಿಂದಿನ ವಾರಕ್ಕಿಂತ" if is_kn else "vs 30D avg") + src_note)

    with k2:
        with st.container(border=True):
            st.markdown("**📊 " + ("30 ದಿನಗಳ ಸರಾಸರಿ {30-Day Avg}" if is_kn else "30-Day Average Rate") + "**")
            st.markdown(f"<div class='kn-price-muted'>₹{crop_data['avg_30d']:,}</div>", unsafe_allow_html=True)
            diff_avg = crop_data['today_modal'] - crop_data['avg_30d']
            diff_sign = "+" if diff_avg >= 0 else ""
            diff_color = "var(--kd-primary)" if diff_avg >= 0 else "var(--kd-red-text)"
            st.markdown(f"<span style='color:{diff_color}; font-size:0.82rem; font-weight:600;'>{diff_sign}₹{diff_avg:,} " + ("ಸರಾಸರಿಗಿಂತ" if is_kn else "vs average") + "</span>", unsafe_allow_html=True)

    with k3:
        with st.container(border=True):
            msp_val = crop_data["msp"]
            msp_txt = f"₹{msp_val:,}" if msp_val > 0 else ("MSP ಅನ್ವಯಿಸುವುದಿಲ್ಲ" if is_kn else "No Govt MSP")
            st.markdown("**🏛️ " + ("ಸರ್ಕಾರಿ MSP ಬೆಂಬಲ ಬೆಲೆ" if is_kn else "Government MSP Rate") + "**")
            st.markdown(f"<div class='kn-price-blue'>{msp_txt}</div>", unsafe_allow_html=True)
            if msp_val > 0:
                diff_msp = crop_data['today_modal'] - msp_val
                sign_msp = "+" if diff_msp >= 0 else ""
                col_msp = "var(--kd-primary)" if diff_msp >= 0 else "var(--kd-red-text)"
                lbl_msp = "MSP ಗಿಂತ ಹೆಚ್ಚು" if diff_msp >= 0 else "MSP ಗಿಂತ ಕಡಿಮೆ!"
                st.markdown(f"<span style='color:{col_msp}; font-size:0.82rem; font-weight:600;'>{sign_msp}₹{abs(diff_msp):,} {lbl_msp}</span>", unsafe_allow_html=True)
            else:
                st.caption("ಮುಕ್ತ ಮಾರುಕಟ್ಟೆ ದರ {Market Driven}")

    with k4:
        with st.container(border=True):
            st.markdown("**↕️ " + ("ದೈನಂದಿನ ಬೆಲೆ ವ್ಯಾಪ್ತಿ {Min-Max}" if is_kn else "Today's Price Range") + "**")
            st.markdown(f"<div class='kn-price-range'>₹{crop_data['min_price']:,} - ₹{crop_data['max_price']:,}</div>", unsafe_allow_html=True)
            st.caption("ಕನಿಷ್ಠ ಮತ್ತು ಗರಿಷ್ಠ ಗುಣಮಟ್ಟದ ದರ" if is_kn else "Quality-based min & max range")

    # Interactive Visual Chart (Graph) of 30-Day History and 14-Day Prediction
    st.markdown("#### 📈 " + ("ಬೆಲೆ ಇತಿಹಾಸ & ಮುಂದಿನ 14 ದಿನಗಳ ಮುನ್ಸೂಚನಾ ಗ್ರಾಫ್" if is_kn else "30-Day Price Trend & 14-Day Predictive Graph"))
    
    # Legend strip with distinct color badges
    col_act_lbl = "ಹಿಂದಿನ 30 ದಿನಗಳ ವಾಸ್ತವಿಕ ದರ {Past Actual}" if is_kn else "Past 30 Days Actual Rate"
    col_fc_lbl = "ಮುಂದಿನ 14 ದಿನಗಳ ನಿರೀಕ್ಷಿತ ಮುನ್ಸೂಚನೆ {AI Forecast}" if is_kn else "14-Day Projected Forecast"
    col_avg_lbl = "30 ದಿನಗಳ ಸರಾಸರಿ {30-Day Avg}" if is_kn else "30-Day Moving Average"
    col_msp_lbl = "ಸರ್ಕಾರಿ MSP ಬೆಂಬಲ ಬೆಲೆ {Govt MSP}" if is_kn else "Government MSP Rate"
    avg_val = crop_data["avg_30d"]
    msp_val = crop_data["msp"] if crop_data["msp"] > 0 else None

    msp_pill = f"""
        <span style="background:var(--kd-surface-blue); color:var(--kd-blue-text); border:1px solid var(--kd-border); padding:3px 10px; border-radius:14px; display:inline-flex; align-items:center; gap:6px;">
            <span style="display:inline-block; width:10px; height:10px; background:#0284C7; border-radius:50%;"></span>
            {col_msp_lbl}: <b>₹{msp_val:,}</b>
        </span>
    """ if msp_val else ""

    st.markdown(
        f"""
        <div style="display:flex; flex-wrap:wrap; gap:8px; margin-bottom:10px; font-size:0.83rem; font-weight:600;">
            <span style="background:var(--kd-primary-light); color:var(--kd-primary); border:1px solid var(--kd-border); padding:3px 10px; border-radius:14px; display:inline-flex; align-items:center; gap:6px;">
                <span style="display:inline-block; width:10px; height:10px; background:#2E7D32; border-radius:50%;"></span>
                {col_act_lbl} (ಹಸಿರು ಗೆರೆ)
            </span>
            <span style="background:var(--kd-surface-amber); color:var(--kd-text); border:1px solid var(--kd-amber-border); padding:3px 10px; border-radius:14px; display:inline-flex; align-items:center; gap:6px;">
                <span style="display:inline-block; width:10px; height:10px; background:#E65100; border-radius:50%;"></span>
                {col_fc_lbl} (ಕಿತ್ತಳೆ ಗೆರೆ)
            </span>
            <span style="background:var(--kd-pill-bg); color:var(--kd-pill-text); border:1px solid var(--kd-border); padding:3px 10px; border-radius:14px; display:inline-flex; align-items:center; gap:6px;">
                <span style="display:inline-block; width:10px; height:10px; background:#78909C; border-radius:50%;"></span>
                {col_avg_lbl}: <b>₹{avg_val:,}</b>
            </span>
            {msp_pill}
        </div>
        """,
        unsafe_allow_html=True
    )

    # Multi-Series Continuous DataFrame
    import numpy as np
    chart_rows = []

    for h in history:
        row = {
            "Date": pd.to_datetime(h["date"]),
            col_act_lbl: float(h["price"]),
            col_fc_lbl: float(h["price"]) if h == history[-1] else np.nan,
            col_avg_lbl: float(avg_val),
        }
        if msp_val:
            row[col_msp_lbl] = float(msp_val)
        chart_rows.append(row)

    for f in forecast:
        row = {
            "Date": pd.to_datetime(f["date"]),
            col_act_lbl: np.nan,
            col_fc_lbl: float(f["price"]),
            col_avg_lbl: float(avg_val),
        }
        if msp_val:
            row[col_msp_lbl] = float(msp_val)
        chart_rows.append(row)

    df_chart = pd.DataFrame(chart_rows).set_index("Date")
    chart_colors = ["#2E7D32", "#E65100", "#78909C", "#1565C0"] if msp_val else ["#2E7D32", "#E65100", "#78909C"]

    # View Mode Toggle: Interactive Graph vs Daily Table Breakdown
    view_mode = st.radio(
        "ನೋಟ ಆಯ್ಕೆಮಾಡಿ {View Mode}:" if is_kn else "View Mode:",
        ["📈 ಬೆಲೆ ಏರಿಕೆ/ಇಳಿಕೆ ಗ್ರಾಫ್ {Price Trend Graph}" if is_kn else "📈 Price Trend Graph",
         "📋 ದೈನಂದಿನ ಬೆಲೆ ಕೋಷ್ಟಕ {Daily Price Table}" if is_kn else "📋 Daily Price Table"],
        horizontal=True,
        label_visibility="collapsed",
        key=f"chart_view_mode_{sel_crop_id}"
    )

    if "ಗ್ರಾಫ್" in view_mode or "Graph" in view_mode:
        st.line_chart(df_chart, height=360, color=chart_colors)
    else:
        # Build clean daily table for farmer reference
        table_rows = []
        for h in history[:-1]:
            diff = h["price"] - avg_val
            diff_sign = "+" if diff >= 0 else ""
            table_rows.append({
                "ದಿನಾಂಕ / Date": h["date"],
                "ಹಂತ / Status": "ವಾಸ್ತವಿಕ ದರ (Past Actual)" if is_kn else "Past Actual Rate",
                f"ದರ / Price ({crop_data['unit']})": f"₹{h['price']:,}",
                "ಸರಾಸರಿಗಿಂತ / vs 30D Avg": f"{diff_sign}₹{diff:,}"
            })
        
        # Today
        diff_today = crop_data["today_modal"] - avg_val
        diff_sign_today = "+" if diff_today >= 0 else ""
        table_rows.append({
            "ದಿನಾಂಕ / Date": history[-1]["date"] + (" (ಇಂದು)" if is_kn else " (Today)"),
            "ಹಂತ / Status": "⭐ ಇಂದಿನ ಸರಾಸರಿ (Today Modal)" if is_kn else "⭐ Today's Modal",
            f"ದರ / Price ({crop_data['unit']})": f"₹{crop_data['today_modal']:,}",
            "ಸರಾಸರಿಗಿಂತ / vs 30D Avg": f"{diff_sign_today}₹{diff_today:,}"
        })

        # Future 14 days
        for f in forecast:
            diff_f = f["price"] - avg_val
            diff_sign_f = "+" if diff_f >= 0 else ""
            table_rows.append({
                "ದಿನಾಂಕ / Date": f["date"],
                "ಹಂತ / Status": "🔮 ನಿರೀಕ್ಷಿತ ಮುನ್ಸೂಚನೆ (Forecast)" if is_kn else "🔮 Projected Forecast",
                f"ದರ / Price ({crop_data['unit']})": f"₹{f['price']:,}",
                "ಸರಾಸರಿಗಿಂತ / vs 30D Avg": f"{diff_sign_f}₹{diff_f:,}"
            })
        
        st.dataframe(pd.DataFrame(table_rows), use_container_width=True, hide_index=True)

    # AI / Statistical Price Trend Verdict Box
    verdict_type = crop_data["verdict_type"]
    if verdict_type == "sell_now":
        verdict_cls = "kn-verdict-box kn-verdict-box--sell"
        target_clr = "var(--kd-primary)"
        badge_icon = "🟢"
        badge_txt = "ಮಾರಾಟಕ್ಕೆ ಅತ್ಯುತ್ತಮ ಸಮಯ {Sell Now}" if is_kn else "Optimal Selling Window: Sell Now"
    elif verdict_type == "hold":
        verdict_cls = "kn-verdict-box kn-verdict-box--wait"
        target_clr = "#F9A825"
        badge_icon = "🟡"
        badge_txt = "ದಾಸ್ತಾನು ಮಾಡಿ ಕಾಯಿರಿ {Hold & Wait}" if is_kn else "Recommendation: Hold & Store"
    else:
        verdict_cls = "kn-verdict-box kn-verdict-box--hold"
        target_clr = "var(--kd-blue-text)"
        badge_icon = "🏛️"
        badge_txt = "ಸರ್ಕಾರಿ MSP ಕೇಂದ್ರಕ್ಕೆ ನೀಡಿ {Sell at Govt Depot}" if is_kn else "Sell at Government MSP Purchase Depot"

    verdict_title = crop_data["verdict_kn"] if is_kn else crop_data["verdict_en"]
    reason_txt = crop_data["forecast_reason_kn"] if is_kn else crop_data["forecast_reason_en"]

    st.markdown(
        f"""
        <div class="{verdict_cls}">
            <div class="kn-verdict-title">
                {badge_icon} {escape(verdict_title)}
            </div>
            <div class="kn-verdict-body">
                {escape(reason_txt)}
            </div>
            <div class="kn-verdict-target">
                🎯 <b>{"ಮುಂದಿನ 14 ದಿನಗಳ ನಿರೀಕ್ಷಿತ ದರ {Target Price}:" if is_kn else "Projected 14-Day Price Target:"}</b>
                <span style="font-size: 1.05rem; font-weight: 800; color: {target_clr}; margin-left: 6px;">₹{crop_data['target_14d']:,} {crop_data['unit']}</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    if kmv:
        crop_kw = crop_data["name_en"].split("/")[0].split("(")[0].strip()
        dist_crop_rows = kmv.search_district_apmc_prices(
            search_query=crop_kw,
            sort_by="modal_desc",
            data_list=st.session_state.get("krama_dist_bundle", {}).get("data"),
        )
        if dist_crop_rows:
            with st.expander(
                "📍 " + (f"{crop_data['name_kn']} — ಇಂದಿನ ಜಿಲ್ಲಾವಾರು ಎಪಿಎಂಸಿ ದರಗಳು ({len(dist_crop_rows)} ಮಾರುಕಟ್ಟೆಗಳು)" if is_kn else f"Today's District APMC Rates for {crop_data['name_en']} ({len(dist_crop_rows)} yards)"),
                expanded=False,
            ):
                dc_df = pd.DataFrame([
                    {
                        ("ಜಿಲ್ಲೆ" if is_kn else "District"): r["district"],
                        ("ಎಪಿಎಂಸಿ" if is_kn else "APMC Yard"): r["market"],
                        ("ತಳಿ" if is_kn else "Variety"): r["variety"],
                        ("ಆವಕ" if is_kn else "Arrivals"): r["arrivals"],
                        ("ಕನಿಷ್ಠ ₹" if is_kn else "Min ₹"): f"₹{r['min_price']:,}",
                        ("ಗರಿಷ್ಠ ₹" if is_kn else "Max ₹"): f"₹{r['max_price']:,}",
                        ("ಮಾದರಿ ದರ ₹" if is_kn else "Modal Rate ₹"): f"₹{r['modal_price']:,}",
                        ("ದಿನಾಂಕ" if is_kn else "Date"): r.get("report_date", ""),
                    }
                    for r in dist_crop_rows[:25]
                ])
                st.dataframe(dc_df, width="stretch", hide_index=True)

# ==============================================================================
# TAB 4: BEST PRICE SELLING CENTERS & MANDIS (SORT BY DISTRICT & RATE)
# ==============================================================================
with tab_centers:
    st.markdown("### 🏢 " + ("ನಿಮ್ಮ ಬೆಳೆಯನ್ನು ಗರಿಷ್ಠ ಬೆಲೆಗೆ ಖರೀದಿಸುವ ಅಧಿಕೃತ ಕೇಂದ್ರಗಳು" if is_kn else "Verified Centers & Mandis to Sell Your Crop at Highest Rates"))
    st.caption(
        "ದಲ್ಲಾಳಿಗಳಿಲ್ಲದೆ ನೇರವಾಗಿ ಎಪಿಎಂಸಿ ಪ್ರಾಂಗಣ, ಸರ್ಕಾರಿ MSP ಕೇಂದ್ರ, FPO ಸಹಕಾರಿ ಸಂಘ ಅಥವಾ ಪ್ರಮಾಣೀಕೃತ ಗಿರಣಿಗಳಿಗೆ ಮಾರಾಟ ಮಾಡಿ ಗರಿಷ್ಠ ಲಾಭ ಗಳಿಸಿ."
        if is_kn else
        "Sell directly to APMC yards, government MSP depots, FPOs, and certified mills to eliminate middleman margins."
    )

    # Search Box & District Filter Bar
    search_query = st.text_input(
        "🔍 ಕೇಂದ್ರ / ಮಳಿಗೆ / ತಾಲೂಕು ಹುಡುಕಿ {Search Center, Shop or Taluk}:" if is_kn else "🔍 Search Center, Shop, Town or Taluk:",
        placeholder="ಉದಾಹರಣೆಗೆ: ತಿಪಟೂರು, ಸಿರಗುಪ್ಪ, ಗಂಗಾವತಿ, Byadgi, Challakere, Tiptur, Siruguppa..." if is_kn else "e.g., Tiptur, Siruguppa, Gangavathi, Byadgi, Challakere, Mangaluru, Belagavi...",
        key="center_search_kw"
    )

    c_f1, c_f2, c_f3, c_f4 = st.columns([1.6, 1.5, 1.5, 1.8])

    with c_f1:
        dist_options = ["All"] + sorted(DISTRICTS)
        sel_dist = st.selectbox(
            "ಜಿಲ್ಲೆ {District}:" if is_kn else "District:",
            dist_options,
            format_func=lambda d: ("ಎಲ್ಲಾ 31 ಜಿಲ್ಲೆಗಳು {All 31 Districts}" if d == "All" else DISTRICTS_KN.get(d, d)) if is_kn else ("All 31 Districts" if d == "All" else d),
            key="center_filter_dist"
        )

    with c_f2:
        crop_sel_opts = [("all", "ಎಲ್ಲಾ ಬೆಳೆಗಳು {All Crops}" if is_kn else "All Crops")] + [
            (c["id"], c["name_kn"] if is_kn else c["name_en"]) for c in mandi_data.get_all_crops()
        ]
        sel_filter_crop = st.selectbox(
            "ಬೆಳೆ {Crop}:" if is_kn else "Crop:",
            [opt[0] for opt in crop_sel_opts],
            format_func=lambda cid: dict(crop_sel_opts)[cid],
            key="center_filter_crop"
        )

    with c_f3:
        cat_choices = {
            "all": "ಎಲ್ಲಾ ಕೇಂದ್ರಗಳು {All Types}" if is_kn else "All Center Types",
            "msp": "🏛️ ಸರ್ಕಾರಿ MSP ಕೇಂದ್ರಗಳು {Govt MSP}" if is_kn else "🏛️ Govt MSP Centers",
            "apmc": "🏬 ಎಪಿಎಂಸಿ ಪ್ರಾಂಗಣಗಳು {APMC Yards}" if is_kn else "🏬 APMC Main Yards",
            "fpo": "🏢 FPO / ಸಹಕಾರಿ ಸಂಘಗಳು {FPOs}" if is_kn else "🏢 FPOs & Cooperatives",
            "processor": "🌾 ಪ್ರಮಾಣೀಕೃತ ಗಿರಣಿಗಳು {Processors}" if is_kn else "🌾 Certified Mills"
        }
        sel_cat = st.selectbox(
            "ಕೇಂದ್ರದ ಪ್ರಕಾರ {Category}:" if is_kn else "Center Type:",
            list(cat_choices.keys()),
            format_func=lambda cid: cat_choices[cid],
            key="center_filter_cat"
        )

    with c_f4:
        sort_choices = {
            "highest_rate": "💰 ಗರಿಷ್ಠ ಬೆಲೆ ಮೊದಲು {Highest Rate}" if is_kn else "💰 Highest Rate First",
            "district": "📍 ಜಿಲ್ಲಾವಾರು {By District}" if is_kn else "📍 By District (A-Z)",
            "zero_commission": "⚡ ಶೂನ್ಯ ಕಮಿಷನ್ ಮೊದಲು {0% Commission}" if is_kn else "⚡ Zero Commission First"
        }
        sel_sort = st.selectbox(
            "ವಿಂಗಡಿಸಿ {Sort By}:" if is_kn else "Sort By:",
            list(sort_choices.keys()),
            format_func=lambda sid: sort_choices[sid],
            key="center_filter_sort"
        )

    # Fetch Filtered and Sorted Centers
    matching_centers = mandi_data.get_selling_centers(
        crop_id=sel_filter_crop,
        district=sel_dist,
        category=sel_cat,
        sort_by=sel_sort,
        search_query=search_query
    )

    st.markdown(f"**🔍 {len(matching_centers)} " + ("ಅಧಿಕೃತ ಖರೀದಿ ಕೇಂದ್ರಗಳು ಲಭ್ಯವಿದೆ" if is_kn else "Verified Centers Found") + "**")
    st.markdown("---")

    if not matching_centers:
        st.warning("ಆಯ್ಕೆ ಮಾಡಿದ ಜಿಲ್ಲೆ ಅಥವಾ ಬೆಳೆಗೆ ಸದ್ಯಕ್ಕೆ ಯಾವುದೇ ಕೇಂದ್ರಗಳು ಲಭ್ಯವಿಲ್ಲ. ದಯವಿಟ್ಟು 'All Karnataka' ಆಯ್ಕೆಮಾಡಿ."
                   if is_kn else
                   "No centers found matching your filters. Please select 'All Karnataka' or reset crop filter.")
    else:
        for center in matching_centers:
            with st.container(border=True):
                col_c1, col_c2 = st.columns([3.2, 1.8])

                with col_c1:
                    # Category Badge
                    cat_badge_style = {
                        "msp": ("#1565C0", "🏛️ ಸರ್ಕಾರಿ MSP ಖರೀದಿ ಕೇಂದ್ರ {Govt MSP}"),
                        "apmc": ("#2E7D32", "🏬 ಎಪಿಎಂಸಿ ಪ್ರಾಂಗಣ & ಇ-ನಾಮ್ {APMC Yard}"),
                        "fpo": ("#E65100", "🏢 ರೈತರ ಸಹಕಾರಿ / FPO {Cooperative}"),
                        "processor": ("#7B1FA2", "🌾 ಪ್ರಮಾಣೀಕೃತ ಸಂಸ್ಕರಣಾ ಗಿರಣಿ {Mill Direct}")
                    }.get(center["category"], ("#333", "ಖರೀದಿ ಕೇಂದ್ರ"))

                    dist_display = DISTRICTS_KN.get(center["district"], center["district"]) if is_kn else center["district"]
                    verified_badge_txt = "🛡️ ಅಧಿಕೃತ ಪರಿಶೀಲಿತ (Verified)" if is_kn else "🛡️ Verified Official"

                    st.markdown(
                        f"""
                        <span style="background:{cat_badge_style[0]}; color:white; font-size:0.75rem; font-weight:700; padding:2px 8px; border-radius:10px;">
                            {cat_badge_style[1]}
                        </span>
                        <span class="kn-verified-pill">
                            {verified_badge_txt}
                        </span>
                        """,
                        unsafe_allow_html=True
                    )

                    c_name = center["name_kn"] if is_kn else center["name_en"]
                    st.markdown(f"#### {c_name}")
                    st.caption(f"📍 {center['address']} · **{dist_display} ({center['taluk']})**")

                    # Rate Highlights
                    rates = center.get("rates", {})
                    if rates:
                        rate_badges = []
                        for cid, rval in rates.items():
                            c_info = mandi_data.get_crop_data(cid, live=False)
                            c_lbl = c_info["name_kn"] if is_kn else c_info["name_en"]
                            rate_badges.append(f"<b>{c_lbl}:</b> <span style='color:var(--kd-primary); font-weight:800;'>₹{rval:,}</span> /qtl")

                        st.markdown(
                            "<div class='kn-rate-strip'>"
                            + " &nbsp;|&nbsp; ".join(rate_badges[:4]) +
                            "</div>",
                            unsafe_allow_html=True
                        )

                    # Premium over local middlemen
                    st.markdown(f"⭐ **ಲಾಭದ ಅಂಶ:** <span style='color:var(--kd-primary); font-weight:700;'>{center['premium_vs_local']}</span>", unsafe_allow_html=True)
                    st.caption(f"💰 ಕಮಿಷನ್: **{center['commission']}** | ⚖️ ತೂಕ: **{center['weighing']}**")

                    # Facilities Badges
                    fac_pills = "".join(f"<span class='kn-fac-pill'>{f}</span>" for f in center["facilities"])
                    st.markdown(f"<div style='margin-top:4px;'>{fac_pills}</div>", unsafe_allow_html=True)

                with col_c2:
                    st.markdown("<div style='text-align:right;'>", unsafe_allow_html=True)
                    # Contact & Direct Action Buttons
                    st.markdown(f"📞 **ಸಹಾಯವಾಣಿ / Phone:**")
                    st.markdown(f"<div class='kn-phone-link'>{center['phone']}</div>", unsafe_allow_html=True)
                    st.caption(f"⏰ {center['timings']}")

                    call_href = f"tel:{center['phone'].replace(' ', '')}"
                    maps_href = center["maps_url"]
                    call_label = "📞 ಕರೆ ಮಾಡಿ (Call Center)" if is_kn else "📞 Call Center"
                    maps_label = "🗺️ ದಾರಿ ನೋಡಿ (Google Maps)" if is_kn else "🗺️ View on Google Maps"

                    st.markdown(
                        f"""
                        <div style="display:flex; flex-direction:column; gap:8px; margin-top:12px;">
                            <a href="{call_href}" style="background:#2E7D32; color:white; text-decoration:none; text-align:center; padding:9px 12px; border-radius:10px; font-weight:700; font-size:0.88rem; box-shadow:0 2px 6px rgba(46,125,50,0.25);">
                                {call_label}
                            </a>
                            <a href="{maps_href}" target="_blank" class="kn-maps-link">
                                {maps_label}
                            </a>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
                    st.markdown("</div>", unsafe_allow_html=True)

# ==============================================================================
# TAB 3: SMART SELLING CHECKLIST & MSP PROCESS
# ==============================================================================
with tab_guide:
    st.markdown("### 📋 " + ("ಬೆಳೆ ಮಾರಾಟದಲ್ಲಿ ಗರಿಷ್ಠ ಲಾಭ ಗಳಿಸಲು ರೈತರ ಸ್ಮಾರ್ಟ್ ಮಾರ್ಗದರ್ಶಿ" if is_kn else "Farmer's Smart Checklist to Secure the Best Selling Rate"))
    st.caption(
        "ಮಾರುಕಟ್ಟೆಗೆ ಬೆಳೆ ಕೊಂಡೊಯ್ಯುವ ಮುನ್ನ ಈ 4 ಸೂತ್ರಗಳನ್ನು ಪಾಲಿಸಿದರೆ ಕ್ವಿಂಟಾಲಿಗೆ ₹300 ರಿಂದ ₹600 ವರೆಗೆ ಹೆಚ್ಚುವರಿ ಲಾಭ ಗಳಿಸಬಹುದು."
        if is_kn else
        "Follow these 4 essential steps before taking your produce to the market to maximize your returns."
    )

    g1, g2 = st.columns(2)
    with g1:
        with st.container(border=True):
            st.markdown("#### 1️⃣ ತೇವಾಂಶ ನಿಯಂತ್ರಣ {Moisture Management}")
            st.write(
                "• ಭತ್ತ, ಮೆಕ್ಕೆಜೋಳ, ತೊಗರಿ ಮತ್ತು ಕಡಲೆಗೆ ತೇವಾಂಶ **12% ಗಿಂತ ಕಡಿಮೆ** ಇರಬೇಕು.\n"
                "• ಹತ್ತಿಗೆ ತೇವಾಂಶ **8-10%** ಇರಬೇಕು.\n"
                "• ತೇವಾಂಶ ಹೆಚ್ಚಿದ್ದರೆ ಎಪಿಎಂಸಿ ದಲ್ಲಾಳಿಗಳು ತೂಕದಲ್ಲಿ 2-5 ಕೆಜಿ ಕಡಿತ (ತಾರಾ ಕಡಿತ) ಮಾಡುತ್ತಾರೆ. ಕಣದಲ್ಲಿ 2 ದಿನ ಚೆನ್ನಾಗಿ ಒಣಗಿಸಿ ಕೊಂಡೊಯ್ಯಿರಿ."
                if is_kn else
                "• Keep grains and pulses moisture below 12% to prevent unfair weight deduction.\n"
                "• Cotton moisture should be strictly between 8-10% for Grade-A pricing.\n"
                "• Solar dry your harvest for 2 days on tarpaulin before bringing to market."
            )

        with st.container(border=True):
            st.markdown("#### 2️⃣ ಗ್ರೇಡಿಂಗ್ & ಕ್ಲೀನಿಂಗ್ {Grading & Cleaning}")
            st.write(
                "• ಕಲ್ಲು, ಮಣ್ಣು, ಜಳ್ಳು ಮತ್ತು ಮುರಿದ ಕಾಳುಗಳನ್ನು ತೂರಿ (Winnowing) ಬೇರ್ಪಡಿಸಿ.\n"
                "• ಏಕರೂಪದ ಗಾತ್ರ ಮತ್ತು ಹೊಳಪುಳ್ಳ ಪ್ರಥಮ ದರ್ಜೆ ಧಾನ್ಯಕ್ಕೆ ಮಾರುಕಟ್ಟೆಯಲ್ಲಿ **₹300 - ₹500 ಕ್ವಿಂಟಾಲಿಗೆ ಅಧಿಕ ಬೆಲೆ** ಸಿಗುತ್ತದೆ."
                if is_kn else
                "• Remove chaff, dust, broken grains, and stones using air winnowing.\n"
                "• Uniform, shining Grade-A lots fetch a direct ₹300-500/qtl premium in e-NAM bids."
            )

    with g2:
        with st.container(border=True):
            st.markdown("#### 3️⃣ ಸರ್ಕಾರಿ MSP ಕೇಂದ್ರಕ್ಕೆ ಬೇಕಾಗುವ ದಾಖಲೆಗಳು {MSP Center Checklist}")
            st.write(
                "• **FID / FRUITS ಸಂಖ್ಯೆ:** ಗ್ರಾಮ ಕೃಷಿ ಇಲಾಖೆ ನೀಡಿದ ಗುರುತಿನ ಚೀಟಿ.\n"
                "• **ಚಾಲ್ತಿ ಪಹಣಿ (RTC):** ಬೆಳೆ ನಮೂದಾಗಿರುವ ಇತ್ತೀಚಿನ ಪಹಣಿ ಪತ್ರ.\n"
                "• **ಆಧಾರ್ ಕಾರ್ಡ್ & ಬ್ಯಾಂಕ್ ಪಾಸ್‌ಬುಕ್ ಜೆರಾಕ್ಸ್** (ಆಧಾರ್ ಲಿಂಕ್ ಆದ ಖಾತೆ).\n"
                "• ನೋಂದಣಿ ದಿನಾಂಕದೊಳಗೆ ಸಮೀಪದ KSCMF ಕೇಂದ್ರಕ್ಕೆ ತೆರಳಿ ಟೋಕನ್ ಪಡೆಯಿರಿ."
                if is_kn else
                "• **FID / FRUITS ID:** Karnataka Agriculture Dept Farmer Identification.\n"
                "• **Current RTC / Pahani:** With crop entry shown.\n"
                "• **Aadhaar Card & Bank Passbook Copy:** Aadhaar-seeded account for direct DBT transfer.\n"
                "• Collect your verified registration token before the scheme window closes."
            )

        with st.container(border=True):
            st.markdown("#### 4️⃣ ದಲ್ಲಾಳಿಗಳ ಮೋಸದಿಂದ ಎಚ್ಚರ {Broker Safety Warnings}")
            st.write(
                "⚠️ **ಕಚ್ಚಾ ಚೀಟಿ (Kachha Slip) ತೆಗೆದುಕೊಳ್ಳಬೇಡಿ:** ಯಾವಾಗಲೂ ಅಧಿಕೃತ ಎಪಿಎಂಸಿ ಕಂಪ್ಯೂಟರ್ ರಶೀದಿ ಮಾತ್ರ ಪಡೆಯಿರಿ.\n"
                "⚠️ **ಅನಧಿಕೃತ ತೂಕ ಕಡಿತ:** ಸರ್ಕಾರಿ ಪ್ರಮಾಣಿತ ಧರ್ಮಕಾಂಟಾದಲ್ಲಿ ಮಾತ್ರ ವಾಹನದ ತೂಕ ಮಾಡಿಸಿ.\n"
                "⚠️ **ಇ-ನಾಮ್ ಖಾತರಿ:** ನಿಮ್ಮ ಬೆಳೆ ಇ-ನಾಮ್ ಪೋರ್ಟಲ್‌ನಲ್ಲಿ ನಮೂದಾಗಿದ್ದರೆ ಹಣ ನೇರವಾಗಿ ನಿಮ್ಮ ಬ್ಯಾಂಕ್ ಖಾತೆಗೆ ಜಮೆಯಾಗುತ್ತದೆ."
                if is_kn else
                "⚠️ **Never accept unprinted kachha slips:** Insist on official computer-generated APMC receipts.\n"
                "⚠️ **Verify Tare Weight:** Use only certified weigh-bridges inside APMC yard premises.\n"
                "⚠️ **e-NAM Guarantee:** Transparent electronic bids ensure payment settles within 24 hours into your bank."
            )

ui.feedback_box()
ui.render_footer("Abhishek Hitabutti")
