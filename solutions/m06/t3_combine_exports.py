# Reference solution for task m06-t3
# Run from the project root:  python solutions/m06/t3_combine_exports.py

import csv
import logging
import re
from datetime import date
from pathlib import Path

log = logging.getLogger(__name__)
DATE_IN_NAME = re.compile(r"(\d{4})-?(\d{2})-?(\d{2})")
COLUMNS = ["date", "campaign", "impressions", "clicks", "cost", "conversions", "conv_value"]


def date_from_name(path: Path) -> date | None:
    m = DATE_IN_NAME.search(path.name)
    return date(*map(int, m.groups())) if m else None


def read_rows(path: Path) -> list[dict]:
    with open(path, encoding="utf-8-sig", newline="") as f:
        return [{
            "date": r["date"],
            "campaign": r["campaign"],
            "impressions": int(r["impressions"]),
            "clicks": int(r["clicks"]),
            "cost": float(r["cost"].replace(",", "")),
            "conversions": float(r["conversions"]),
            "conv_value": float(r["conv_value"]),
        } for r in csv.DictReader(f)]


def combine(folder: Path) -> list[dict]:
    loaded: dict[date, list[dict]] = {}
    for path in sorted(folder.iterdir()):
        if path.suffix.lower() != ".csv":
            log.info("not a CSV, ignored: %s", path.name)
            continue
        day = date_from_name(path)
        if day is None:
            log.warning("no date in file name, ignored: %s", path.name)
            continue
        if day in loaded:
            log.info("skipped duplicate for %s: %s", day, path.name)
            continue
        rows = read_rows(path)
        if not rows:
            log.warning("empty file for %s: %s", day, path.name)
            continue
        loaded[day] = rows
    return [r for day in sorted(loaded) for r in sorted(loaded[day], key=lambda r: r["campaign"])]


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)-7s %(message)s")
    rows = combine(Path("data/exports"))

    out = Path("output/october_combined.csv")
    out.parent.mkdir(exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)

    days = {date.fromisoformat(r["date"]) for r in rows}
    october = {date(2026, 10, d) for d in range(1, 32)}
    print(f"\n{len(days)} days, {len(rows)} rows → {out}")
    print("Missing dates:", sorted(d.isoformat() for d in october - days) or "none")

    with open("data/desknest_google_ads_daily.csv", encoding="utf-8") as f:
        reference = sum(float(r["cost"]) for r in csv.DictReader(f) if r["date"].startswith("2026-10"))
    combined = sum(r["cost"] for r in rows)
    print(f"Cost: combined {combined:,.2f} vs daily file {reference:,.2f} → difference {reference - combined:,.2f}")


if __name__ == "__main__":
    main()
