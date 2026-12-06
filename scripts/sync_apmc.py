"""Daily Karnataka APMC Krishi Marata Vahini price synchronization script.

Fetches today's live APMC rates from Krishi Marata Vahini and automatically
carries forward yesterday's / last reported date's prices for any crop or
APMC market not reported today. Exits cleanly (code 0) if the remote portal
is temporarily unreachable so scheduled automation remains resilient.
"""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import krishi_marata_vahini as kmv


def main() -> int:
    dist_bundle = kmv.fetch_district_apmc_daily_prices(force_refresh=True)
    home_bundle = kmv.fetch_latest_krama_prices(force_refresh=True)

    print(
        f"[APMC Sync] District DailyMar: date={dist_bundle.get('report_date')} "
        f"total={dist_bundle.get('total_items')} "
        f"(today={dist_bundle.get('today_items_count', 0)}, "
        f"fallback={dist_bundle.get('fallback_items_count', 0)}), "
        f"markets={dist_bundle.get('markets_count')}, "
        f"districts={dist_bundle.get('districts_count')}"
    )
    print(
        f"[APMC Sync] Home Summary: date={home_bundle.get('report_date')} "
        f"total={home_bundle.get('total_items')} "
        f"(today={home_bundle.get('today_items_count', 0)}, "
        f"fallback={home_bundle.get('fallback_items_count', 0)}), "
        f"markets={home_bundle.get('markets_count')}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
