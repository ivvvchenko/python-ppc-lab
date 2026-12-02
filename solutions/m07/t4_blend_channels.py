# Reference solution for task m07-t4
# Run from the project root:  python solutions/m07/t4_blend_channels.py

import numpy as np
import pandas as pd

COLUMNS = ["date", "campaign", "cost", "impressions", "clicks", "conversions", "conv_value"]
META_RENAME = {
    "Reporting starts": "date", "Campaign name": "campaign", "Amount spent (USD)": "cost",
    "Impressions": "impressions", "Link clicks": "clicks", "Purchases": "conversions",
    "Purchases conversion value": "conv_value",
}


def load_meta(path: str) -> pd.DataFrame:
    meta = pd.read_csv(path, parse_dates=["Reporting starts"]).rename(columns=META_RENAME)
    meta[["conversions", "conv_value"]] = meta[["conversions", "conv_value"]].fillna(0)
    return meta[COLUMNS].assign(platform="meta")


def load_google(path: str, start: str, end: str) -> pd.DataFrame:
    g = pd.read_csv(path, parse_dates=["date"])
    g = g[g["date"].between(start, end)]
    return g[COLUMNS].assign(platform="google")


def main() -> None:
    start, end = "2026-09-01", "2026-10-31"
    meta = load_meta("data/desknest_meta_ads_daily.csv")
    meta = meta[meta["date"].between(start, end)]
    blended = pd.concat([load_google("data/desknest_google_ads_daily.csv", start, end), meta], ignore_index=True)

    summary = blended.groupby("platform")[["cost", "conversions", "conv_value"]].sum()
    summary.loc["Total"] = summary.sum()
    summary["cpa"] = summary["cost"] / summary["conversions"].replace(0, np.nan)
    summary["roas"] = summary["conv_value"] / summary["cost"].replace(0, np.nan)
    total = summary.loc["Total"]
    summary["cost_share"] = summary["cost"] / total["cost"]
    summary["value_share"] = summary["conv_value"] / total["conv_value"]
    print(summary.round(2).to_string())


if __name__ == "__main__":
    main()
