# Reference solution for task m15-t1
# Run from the project root:  python solutions/m15/t1_kpi_cli.py

import argparse
import sys
from datetime import date

import numpy as np
import pandas as pd

TYPES = ["Search", "Performance Max", "Shopping", "Display"]


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="DeskNest KPI report for a date range.")
    p.add_argument("start", type=date.fromisoformat, help="first day, YYYY-MM-DD")
    p.add_argument("end", type=date.fromisoformat, help="last day, YYYY-MM-DD")
    p.add_argument("--type", choices=TYPES, help="only this campaign type")
    p.add_argument("--out", help="also save the full table as CSV")
    p.add_argument("--top", type=int, default=10, help="campaigns to show (default 10)")
    return p


def kpi_table(df: pd.DataFrame) -> pd.DataFrame:
    t = df.groupby("campaign")[["cost", "conversions", "conv_value"]].sum()
    t["cpa"] = t["cost"] / t["conversions"].replace(0, np.nan)
    t["roas"] = t["conv_value"] / t["cost"].replace(0, np.nan)
    return t.sort_values("cost", ascending=False)


def test_defaults() -> None:
    args = build_parser().parse_args(["2026-10-01", "2026-10-31"])
    assert args.top == 10 and args.type is None and args.start == date(2026, 10, 1)


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.end < args.start:
        parser.error("end date is before start date")

    df = pd.read_csv("data/desknest_google_ads_daily.csv", parse_dates=["date"])
    df = df[df["date"].between(pd.Timestamp(args.start), pd.Timestamp(args.end))]
    if args.type:
        df = df[df["campaign_type"] == args.type]
    if df.empty:
        print("No data for this selection.")
        return 1

    table = kpi_table(df)
    print(f"{args.start} – {args.end}{' · ' + args.type if args.type else ''}")
    print(table.head(args.top).round(2).to_string())
    if args.out:
        table.to_csv(args.out)
        print("Saved", args.out)
    return 0


if __name__ == "__main__":
    test_defaults()
    sys.exit(main())
