# Reference solution for task m07-t3
# Run from the project root:  python solutions/m07/t3_clean_raw_export.py

import math

import pandas as pd

PERCENT_COLUMNS = ["ctr", "conv_rate"]


def _read(path, encoding: str, sep: str) -> pd.DataFrame:
    return pd.read_csv(path, skiprows=2, thousands=",", na_values=["--"], encoding=encoding, sep=sep)


def load_google_ads_export(path) -> pd.DataFrame:
    try:
        raw = _read(path, "utf-8-sig", ",")
        if raw.shape[1] == 1:
            raise ValueError("one column only – probably the wrong separator")
    except (UnicodeDecodeError, ValueError):
        raw = _read(path, "utf-16", "\t")

    raw.columns = (raw.columns.str.lower()
                   .str.replace(r"[^a-z0-9]+", "_", regex=True).str.strip("_"))
    for col in PERCENT_COLUMNS:
        raw[col] = raw[col].str.rstrip("%").astype(float) / 100

    is_total = raw["campaign"].str.startswith("Total:")
    account_total = raw.loc[raw["campaign"] == "Total: Account", "cost"].iloc[0]
    df = raw[~is_total & (raw["impr"] > 0)].reset_index(drop=True)

    if not math.isclose(df["cost"].sum(), account_total, abs_tol=0.01):
        raise ValueError(f"cost check failed: rows sum to {df['cost'].sum():,.2f}, "
                         f"export total is {account_total:,.2f}")
    return df


def main() -> None:
    df1 = load_google_ads_export("data/desknest_campaigns_export_raw.csv")
    df2 = load_google_ads_export("data/desknest_campaigns_export_utf16.csv")
    print("Both formats identical:", df1.equals(df2))
    print(df1.dtypes.to_string())
    df1.to_csv("output/campaigns_oct_clean.csv", index=False)
    print(df1[["campaign", "cost", "ctr", "conversions", "conv_value_cost"]].round(4).to_string(index=False))


if __name__ == "__main__":
    import os
    os.makedirs("output", exist_ok=True)
    main()
