# Reference solution for task m08-t2
# Run from the project root:  python solutions/m08/t2_wow.py

import numpy as np
import pandas as pd

METRICS = ["impressions", "clicks", "cost", "conversions", "conv_value"]


def summarize(df, by):
    out = df.groupby(by)[METRICS].sum()
    out["cpa"] = out["cost"] / out["conversions"].replace(0, np.nan)
    out["roas"] = out["conv_value"] / out["cost"].replace(0, np.nan)
    return out


def with_total(df: pd.DataFrame) -> pd.DataFrame:
    total = df.groupby(lambda _: "Account total")[METRICS].sum()   # one-group trick
    return pd.concat([df, total])


def main() -> None:
    df = pd.read_csv("data/desknest_google_ads_daily.csv", parse_dates=["date"])
    df["week"] = df["date"].dt.to_period("W-SUN").dt.start_time
    days = df.groupby("week")["date"].nunique()
    prev_week, this_week = days[days == 7].index[-2:]

    def week_table(week):
        part = df[df["week"] == week]
        base = with_total(part.groupby("campaign")[METRICS].sum())
        base["cpa"] = base["cost"] / base["conversions"].replace(0, np.nan)
        base["roas"] = base["conv_value"] / base["cost"].replace(0, np.nan)
        return base[["cost", "conversions", "conv_value", "cpa", "roas"]]

    t = week_table(prev_week).join(week_table(this_week), lsuffix="_prev", rsuffix="_this", how="outer")
    for m in ["cost", "conversions", "roas"]:
        t[f"{m}_chg"] = t[f"{m}_this"] - t[f"{m}_prev"]
        t[f"{m}_chg_pct"] = t[f"{m}_chg"] / t[f"{m}_prev"].replace(0, np.nan)

    big = (t["conversions_chg_pct"].abs() > 0.30) & (t[["conversions_prev", "conversions_this"]].max(axis=1) >= 5)
    t["flag"] = np.where(big & (t["conversions_chg"] > 0), "▲ big rise",
                         np.where(big, "▼ big drop", ""))

    cols = ["cost_prev", "cost_this", "cost_chg_pct", "conversions_prev", "conversions_this",
            "conversions_chg_pct", "roas_prev", "roas_this", "flag"]
    out = t[cols].sort_values("cost_this", ascending=False)
    print(f"Week of {this_week:%d %b} vs week of {prev_week:%d %b}\n")
    print(out.round(2).to_string())


if __name__ == "__main__":
    main()

# Why the big rises? The previous week (12–18 Oct) contains the tracking break
# of 14–16 Oct. The "rise" is the recovery from broken tracking, not better
# performance. Always check the comparison period for anomalies before you
# celebrate (or panic).
