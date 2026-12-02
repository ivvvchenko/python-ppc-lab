# Reference solution for task m08-t4
# Run from the project root:  python solutions/m08/t4_anomaly_detector.py

import pandas as pd

DROP, KEEP_SPEND, MIN_BASE, MIN_CAMPAIGNS = 0.4, 0.7, 3.0, 3


def baseline(s: pd.Series) -> pd.Series:
    return s.shift(1).rolling(7, min_periods=5).median()


def campaign_flags(df: pd.DataFrame) -> pd.DataFrame:
    df = df.sort_values(["campaign", "date"]).copy()
    g = df.groupby("campaign")
    for m in ["conversions", "cost", "clicks"]:
        df[f"{m}_base"] = g[m].transform(baseline)
    drop = (
        (df["conversions_base"] >= MIN_BASE)
        & (df["conversions"] < DROP * df["conversions_base"])
        & (df["cost"] >= KEEP_SPEND * df["cost_base"])
    )
    return df[drop]


def account_check(df: pd.DataFrame) -> pd.DataFrame:
    acc = df.groupby("date")[["clicks", "conversions"]].sum()
    acc["clicks_ratio"] = acc["clicks"] / baseline(acc["clicks"])
    acc["conv_ratio"] = acc["conversions"] / baseline(acc["conversions"])
    return acc


def main() -> None:
    df = pd.read_csv("data/desknest_google_ads_daily.csv", parse_dates=["date"])
    flags = campaign_flags(df)
    acc = account_check(df)

    by_date = flags.groupby("date")["campaign"].apply(list)
    if by_date.empty:
        print("No anomalies.")
    for date, campaigns in by_date.items():
        a = acc.loc[date]
        strong = a["clicks_ratio"] >= 0.8 and a["conv_ratio"] < DROP
        if len(campaigns) >= MIN_CAMPAIGNS:
            print(f"{date:%a %d %b}  TRACKING?  {len(campaigns)} campaigns dropped together · "
                  f"account clicks {a['clicks_ratio']:.0%} of normal, conversions {a['conv_ratio']:.0%}"
                  f"{'  ← strong signal' if strong else ''}")
        else:
            for c in campaigns:
                row = flags[(flags["date"] == date) & (flags["campaign"] == c)].iloc[0]
                print(f"{date:%a %d %b}  CAMPAIGN   {c}: {row['conversions']:.1f} conv vs "
                      f"baseline {row['conversions_base']:.1f}, cost {row['cost']:.0f} vs {row['cost_base']:.0f}")


if __name__ == "__main__":
    main()
