# Reference solution for task m07-t2
# Run from the project root:  python solutions/m07/t2_wasted_days.py

import pandas as pd


def main() -> None:
    df = pd.read_csv("data/desknest_google_ads_daily.csv", parse_dates=["date"])
    wasted = df[(df["cost"] > 300) & (df["conversions"] < 1)].sort_values("date")

    print(wasted[["date", "campaign", "cost", "conversions"]].to_string(index=False))
    print("\nWasted days per campaign:")
    print(wasted["campaign"].value_counts().to_string())

    per_date = wasted["date"].value_counts().sort_index()
    suspicious = per_date[per_date >= 3]
    print("\nDates with 3+ campaigns at zero conversions (check tracking!):")
    for d, n in suspicious.items():
        print(f"  {d:%a %d %b %Y}: {n} campaigns")


if __name__ == "__main__":
    main()
