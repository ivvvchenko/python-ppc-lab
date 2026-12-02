# Reference solution for task m15-t3
# Run from the project root:  python solutions/m15/t3_pacing_alert.py

import argparse
import calendar
import logging
import sys
import tomllib
from datetime import date
from pathlib import Path

import pandas as pd

from notifier import notify

log = logging.getLogger("pacing")
DEFAULT_CONFIG = """\
tolerance = 0.10
min_budget = 1000
channels = ["telegram", "slack"]
ignore = ["Search | Competitors"]
"""


def load_config(path: Path) -> dict:
    if not path.exists():
        path.write_text(DEFAULT_CONFIG, encoding="utf-8")
    with open(path, "rb") as f:
        return tomllib.load(f)


def check(day: date, settings: pd.DataFrame, daily: pd.DataFrame, cfg: dict) -> list[dict]:
    days_in_month = calendar.monthrange(day.year, day.month)[1]
    passed = day.day - 1
    if passed == 0:
        return []
    month = daily[(daily["date"] >= day.replace(day=1).isoformat()) & (daily["date"] < day.isoformat())]
    spend = month.groupby("campaign")["cost"].sum()
    issues = []
    for _, s in settings.iterrows():
        if s["campaign"] in cfg["ignore"] or s["monthly_budget"] < cfg["min_budget"]:
            continue
        spent = float(spend.get(s["campaign"], 0))
        expected = s["monthly_budget"] * passed / days_in_month
        pace = spent / expected
        if abs(pace - 1) > cfg["tolerance"]:
            issues.append({"campaign": s["campaign"], "spent": spent, "expected": expected, "pace": pace,
                           "budget": s["monthly_budget"], "projected": spent / passed * days_in_month})
    return sorted(issues, key=lambda i: -i["pace"])


def message(day: date, issues: list[dict]) -> str:
    lines = [f"Budget pacing · {day:%d %b %Y}"]
    for title, group in [("Over pace", [i for i in issues if i["pace"] > 1]),
                         ("Under pace", [i for i in issues if i["pace"] < 1])]:
        if group:
            lines.append(f"\n{title}:")
            for i in group:
                lines.append(f"• {i['campaign']}: {i['pace']:.0%} of pace – spent {i['spent']:,.0f} vs "
                             f"{i['expected']:,.0f} expected; month projection {i['projected']:,.0f} "
                             f"of {i['budget']:,.0f}")
    return "\n".join(lines)


def main(argv=None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    p = argparse.ArgumentParser(description="Monthly budget pacing alerts")
    p.add_argument("--date", type=date.fromisoformat, default=date.today())
    p.add_argument("--config", type=Path, default=Path("output/pacing_config.toml"))
    p.add_argument("--dry-run", action="store_true")
    args = p.parse_args(argv)

    args.config.parent.mkdir(parents=True, exist_ok=True)
    cfg = load_config(args.config)
    settings = pd.read_csv("data/desknest_campaign_settings.csv")
    daily = pd.read_csv("data/desknest_google_ads_daily.csv", dtype={"date": str})
    issues = check(args.date, settings, daily, cfg)
    if not issues:
        log.info("All campaigns on pace – no message sent")
        return 0
    result = notify(message(args.date, issues), cfg["channels"], subject="⚠ Pacing alert", dry_run=args.dry_run)
    log.info("Notification result: %s", result)
    return 1 if any(v.startswith("failed") for v in result.values()) else 0


if __name__ == "__main__":
    sys.exit(main())
