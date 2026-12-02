# Reference solution for task m08-t1
# Run from the project root:  python solutions/m08/t1_weekly_report.py

import numpy as np
import pandas as pd

METRICS = ["impressions", "clicks", "cost", "conversions", "conv_value"]


def summarize(df: pd.DataFrame, by) -> pd.DataFrame:
    out = df.groupby(by)[METRICS].sum()
    out["ctr"] = out["clicks"] / out["impressions"].replace(0, np.nan)
    out["cpa"] = out["cost"] / out["conversions"].replace(0, np.nan)
    out["roas"] = out["conv_value"] / out["cost"].replace(0, np.nan)
    return out


def main() -> None:
    df = pd.read_csv("data/desknest_google_ads_daily.csv", parse_dates=["date"])
    df = df[df["date"].between("2026-09-01", "2026-10-31")].copy()
    df["week"] = df["date"].dt.to_period("W-SUN").dt.start_time

    weekly = summarize(df, "week")
    weekly["days"] = df.groupby("week")["date"].nunique()
    weekly["full_week"] = weekly["days"] == 7
    weekly = weekly[["days", "full_week", "cost", "conversions", "conv_value", "cpa", "roas"]]
    print(weekly.round(2).to_string())

    octo = df[df["date"].dt.month == 10]
    value = octo.pivot_table(index="campaign", columns="week", values="conv_value", aggfunc="sum")
    cost = octo.pivot_table(index="campaign", columns="week", values="cost", aggfunc="sum")
    roas = (value / cost).round(2)
    roas.columns = [c.strftime("%d %b") for c in roas.columns]
    print("\nROAS by campaign and week (October):")
    print(roas.to_string())

    with pd.ExcelWriter("output/weekly_report.xlsx") as writer:
        weekly.round(2).to_excel(writer, sheet_name="Weekly")
        roas.to_excel(writer, sheet_name="ROAS by week")
    print("\nSaved output/weekly_report.xlsx")


if __name__ == "__main__":
    import os
    os.makedirs("output", exist_ok=True)
    main()
