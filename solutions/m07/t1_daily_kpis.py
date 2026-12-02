# Reference solution for task m07-t1
# Run from the project root:  python solutions/m07/t1_daily_kpis.py

import numpy as np
import pandas as pd


def add_kpis(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["ctr"] = df["clicks"] / df["impressions"].replace(0, np.nan)
    df["cpc"] = df["cost"] / df["clicks"].replace(0, np.nan)
    df["conv_rate"] = df["conversions"] / df["clicks"].replace(0, np.nan)
    df["cpa"] = df["cost"] / df["conversions"].replace(0, np.nan)
    df["roas"] = df["conv_value"] / df["cost"].replace(0, np.nan)
    return df


def main() -> None:
    df = pd.read_csv("data/desknest_google_ads_daily.csv", parse_dates=["date"])
    df = add_kpis(df)
    df["weekday"] = df["date"].dt.day_name().str[:3]

    oct_df = df[df["date"].between("2026-10-01", "2026-10-31")].copy()

    top = oct_df.nlargest(5, "cost")[["date", "weekday", "campaign", "cost", "conversions", "cpa"]]
    print(top.round(2).to_string(index=False))

    totals = oct_df[["cost", "conversions", "conv_value"]].sum()
    print("\nOctober totals:")
    print(totals.round(2).to_string())
    print(f"Account ROAS: {totals['conv_value'] / totals['cost']:.2f}x")
    print(f"(Wrong way – mean of daily ROAS: {oct_df['roas'].mean():.2f}x)")

    print("\nInfinite values:")
    print(np.isinf(oct_df[["cpa", "roas"]]).sum().to_string())


if __name__ == "__main__":
    main()
