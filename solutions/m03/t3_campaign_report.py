# Reference solution for task m03-t3
# Run from the project root:  python solutions/m03/t3_campaign_report.py

import csv
from collections import Counter, defaultdict

from ppc_metrics import cpa, cpc, ctr, fmt, roas

FIELDS = ["impressions", "clicks", "cost", "conversions", "conv_value"]


def load_totals(path: str, start: str, end: str) -> dict[str, Counter]:
    totals: dict[str, Counter] = defaultdict(Counter)
    with open(path, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if start <= row["date"] <= end:
                for field in FIELDS:
                    totals[row["campaign"]][field] += float(row[field])
    return totals


def metric_row(name: str, t: Counter) -> str:
    return (f"{name:<26}{fmt(t['cost'], 'money'):>12}{fmt(ctr(t['clicks'], t['impressions']), 'pct'):>8}"
            f"{fmt(cpc(t['cost'], t['clicks']), 'money'):>7}{fmt(t['conversions'], 'int'):>7}"
            f"{fmt(cpa(t['cost'], t['conversions']), 'money'):>9}{fmt(roas(t['conv_value'], t['cost']), 'x'):>7}")


def main() -> None:
    totals = load_totals("data/desknest_google_ads_daily.csv", "2026-10-01", "2026-10-31")
    print(f"{'Campaign':<26}{'Cost':>12}{'CTR':>8}{'CPC':>7}{'Conv':>7}{'CPA':>9}{'ROAS':>7}")
    for name, t in sorted(totals.items(), key=lambda kv: kv[1]["cost"], reverse=True):
        print(metric_row(name, t))
    account = sum(totals.values(), Counter())
    print("-" * 76)
    print(metric_row("Account total", account))


if __name__ == "__main__":
    main()
