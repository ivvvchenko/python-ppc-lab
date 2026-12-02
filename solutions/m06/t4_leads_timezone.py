# Reference solution for task m06-t4
# Run from the project root:  python solutions/m06/t4_leads_timezone.py

import csv
from collections import Counter
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

NY = ZoneInfo("America/New_York")


def parse_utc(text: str) -> datetime:
    return datetime.fromisoformat(text.replace("Z", "+00:00"))


def main() -> None:
    with open("data/cloudledger_crm_leads.csv", encoding="utf-8") as f:
        leads = [r for r in csv.DictReader(f) if r["utm_source"] == "google"]

    pairs = []
    for lead in leads:
        ts = parse_utc(lead["created_at"])
        pairs.append((lead["lead_id"], ts, ts.date(), ts.astimezone(NY).date()))

    shifted = [p for p in pairs if p[2] != p[3]]
    print(f"{len(shifted)} of {len(pairs)} Google leads have a different date in New York than in UTC")
    for lead_id, ts, utc_d, ny_d in shifted[:3]:
        print(f"  {lead_id}: {ts:%Y-%m-%d %H:%M} UTC → {ny_d} in New York")

    by_ny = Counter(p[3] for p in pairs)
    by_utc = Counter(p[2] for p in pairs)
    with open("data/cloudledger_google_ads_daily.csv", encoding="utf-8") as f:
        ads = Counter()
        for r in csv.DictReader(f):
            ads[date.fromisoformat(r["date"])] += int(r["conversions"])

    print(f"\n{'date':<12}{'Ads conv':>9}{'CRM (NY)':>10}{'CRM (UTC)':>11}")
    for i in range(7):
        d = date(2026, 10, 1) + timedelta(days=i)
        print(f"{d.isoformat():<12}{ads[d]:>9}{by_ny[d]:>10}{by_utc[d]:>11}")


if __name__ == "__main__":
    main()
