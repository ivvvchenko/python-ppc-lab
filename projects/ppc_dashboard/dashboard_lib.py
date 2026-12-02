"""Data logic for the PPC dashboard – pure functions, no Streamlit, fully testable."""
from __future__ import annotations

import io

import numpy as np
import pandas as pd

SUMS = ["impressions", "clicks", "cost", "conversions", "conv_value"]
REQUIRED = {"date", "campaign", "impressions", "clicks", "cost", "conversions", "conv_value"}
BRAND = r"\b(?:desk[\s-]?nest|desknset)\b"
JUNK = r"\b(?:jobs?|diy|free|used|craigslist|manual|repair|rental|png|drawing)\b"


def load_daily(source) -> pd.DataFrame:
    """Read a daily campaign CSV (path or uploaded file). Raises ValueError with a clear message."""
    df = pd.read_csv(source, thousands=",", encoding="utf-8-sig")
    df.columns = df.columns.str.strip().str.lower()
    missing = REQUIRED - set(df.columns)
    if missing:
        raise ValueError(f"The file is missing these columns: {', '.join(sorted(missing))}")
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    if df["date"].isna().any():
        raise ValueError(f"{int(df['date'].isna().sum())} rows have an invalid date")
    if "campaign_type" not in df.columns:
        df["campaign_type"] = "Unknown"
    return df


def add_ratios(t: pd.DataFrame) -> pd.DataFrame:
    t = t.copy()
    t["ctr"] = t["clicks"] / t["impressions"].replace(0, np.nan)
    t["cpc"] = t["cost"] / t["clicks"].replace(0, np.nan)
    t["cpa"] = t["cost"] / t["conversions"].replace(0, np.nan)
    t["roas"] = t["conv_value"] / t["cost"].replace(0, np.nan)
    return t


def filter_df(df: pd.DataFrame, start, end, types: list[str] | None = None) -> pd.DataFrame:
    out = df[df["date"].between(pd.Timestamp(start), pd.Timestamp(end))]
    if types:
        out = out[out["campaign_type"].isin(types)]
    return out


def previous_period(df: pd.DataFrame, start, end, types=None) -> pd.DataFrame:
    start, end = pd.Timestamp(start), pd.Timestamp(end)
    days = (end - start).days + 1
    return filter_df(df, start - pd.Timedelta(days=days), start - pd.Timedelta(days=1), types)


def kpis(df: pd.DataFrame) -> dict:
    t = df[SUMS].sum()
    return {"Cost": t["cost"], "Conversions": t["conversions"], "Revenue": t["conv_value"],
            "ROAS": t["conv_value"] / t["cost"] if t["cost"] else np.nan,
            "CPA": t["cost"] / t["conversions"] if t["conversions"] else np.nan}


def delta(now: float, before: float) -> float | None:
    if before in (0, None) or pd.isna(before) or pd.isna(now):
        return None
    return now / before - 1


def by_campaign(df: pd.DataFrame) -> pd.DataFrame:
    return add_ratios(df.groupby(["campaign_type", "campaign"], as_index=False)[SUMS].sum()) \
        .sort_values("cost", ascending=False)


def daily_series(df: pd.DataFrame) -> pd.DataFrame:
    d = add_ratios(df.groupby("date", as_index=False)[SUMS].sum())
    d["cost_7d"] = d["cost"].rolling(7, min_periods=1).mean()
    d["conv_7d"] = d["conversions"].rolling(7, min_periods=1).mean()
    return d


def triage(terms: pd.DataFrame, min_cost: float = 30, promote_conv: float = 2, promote_roas: float = 4) -> pd.DataFrame:
    t = terms.copy()
    t["roas"] = t["conv_value"] / t["cost"].replace(0, np.nan)
    text = t["search_term"].str.replace("free shipping", "", regex=False)
    is_brand = t["search_term"].str.contains(BRAND, case=False, regex=True)
    is_junk = text.str.contains(JUNK, case=False, regex=True)
    wasted = (t["cost"] >= min_cost) & (t["conversions"] == 0)
    exact = "[" + t["search_term"] + "]" == t["keyword"]
    winner = (t["conversions"] >= promote_conv) & (t["roas"] >= promote_roas) & ~exact
    t["action"] = np.select([is_brand, wasted | is_junk, winner], ["brand", "negative", "promote"], default="ok")
    return t


def to_excel_bytes(sheets: dict[str, pd.DataFrame]) -> bytes:
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        for name, frame in sheets.items():
            frame.to_excel(writer, sheet_name=name[:31], index=False)
    return buf.getvalue()
