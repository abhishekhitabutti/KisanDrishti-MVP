"""
Streamlit Custom Bidirectional Component wrapper for Real-Time Mobile GPS Capture.
Kept in an importable module (outside views/) so st.navigation page.run() exec()
resolves __module__ cleanly for components.declare_component.
"""
from pathlib import Path
import streamlit.components.v1 as components

_GPS_COMP_DIR = Path(__file__).resolve().parent / "components" / "gps_locator"
_gps_locator_component = components.declare_component(
    "krushinudi_gps_locator",
    path=str(_GPS_COMP_DIR),
)


def render_gps_locator(is_kn: bool, point_count: int = 0, key: str = "krushinudi_gps_widget", is_dark: bool = False):
    """Render the mobile GPS capture widget and return latest GPS payload dict or None."""
    return _gps_locator_component(is_kn=is_kn, point_count=point_count, is_dark=is_dark, key=key)
