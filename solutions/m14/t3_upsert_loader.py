# Reference solution for task m14-t3
# Run from the project root:  python solutions/m14/t3_upsert_loader.py

import sqlite3
from datetime import datetime
from pathlib import Path

import pandas as pd

DB = Path("output/ppc_upsert.db")
COLUMNS = ["date", "campaign", "campaign_type", "impressions", "clicks", "cost", "conversions", "conv_value"]
SCHEMA = """
CREATE TABLE IF NOT EXISTS google_daily (
    date TEXT NOT NULL, campaign TEXT NOT NULL, campaign_type TEXT,
    impressions INTEGER NOT NULL DEFAULT 0, clicks INTEGER NOT NULL DEFAULT 0,
    cost REAL NOT NULL DEFAULT 0, conversions REAL NOT NULL DEFAULT 0, conv_value REAL NOT NULL DEFAULT 0,
    PRIMARY KEY (date, campaign));
CREATE TABLE IF NOT EXISTS load_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT, loaded_at TEXT, source TEXT,
    rows_in INTEGER, rows_total_after INTEGER);
"""
UPSERT = f"""
INSERT INTO google_daily ({", ".join(COLUMNS)}) VALUES ({", ".join("?" * len(COLUMNS))})
ON CONFLICT (date, campaign) DO UPDATE SET
    campaign_type = COALESCE(excluded.campaign_type, google_daily.campaign_type),
    impressions = excluded.impressions, clicks = excluded.clicks, cost = excluded.cost,
    conversions = excluded.conversions, conv_value = excluded.conv_value
"""


def upsert(con: sqlite3.Connection, df: pd.DataFrame, source: str) -> int:
    df = df.copy()
    if "campaign_type" not in df:
        df["campaign_type"] = None
    df["date"] = pd.to_datetime(df["date"]).dt.strftime("%Y-%m-%d")
    rows = df[COLUMNS].astype(object).where(df[COLUMNS].notna(), None).values.tolist()
    with con:
        con.executemany(UPSERT, rows)
        total = con.execute("SELECT COUNT(*) FROM google_daily").fetchone()[0]
        con.execute("INSERT INTO load_log (loaded_at, source, rows_in, rows_total_after) VALUES (?, ?, ?, ?)",
                    (datetime.now().isoformat(timespec="seconds"), source, len(rows), total))
    return total


def october_update() -> tuple[pd.DataFrame, str]:
    path = Path("output/october_combined.csv")
    if path.exists():
        return pd.read_csv(path), str(path)
    df = pd.read_csv("data/desknest_google_ads_daily.csv")
    df = df[df["date"].str.startswith("2026-10")].copy()
    df["conversions"] = (df["conversions"] * 1.1).round(2)
    return df, "simulated October update (+10% conversions)"


def conv_on(con, day: str, campaign: str) -> float:
    return con.execute("SELECT conversions FROM google_daily WHERE date = ? AND campaign = ?",
                       (day, campaign)).fetchone()[0]


def main() -> None:
    DB.parent.mkdir(exist_ok=True)
    if DB.exists():
        DB.unlink()
    con = sqlite3.connect(DB)
    con.executescript(SCHEMA)
    daily = pd.read_csv("data/desknest_google_ads_daily.csv")
    oct_df, oct_source = october_update()

    steps = [(daily, "daily CSV"), (oct_df, oct_source), (daily, "daily CSV again")]
    for df, source in steps:
        total = upsert(con, df, source)
        print(f"{source:<45} rows after load: {total} · Brand on 2026-10-05: "
              f"{conv_on(con, '2026-10-05', 'Search | Brand'):.2f} conv")
        assert total == 849

    print("\nLoad log:")
    for row in con.execute("SELECT * FROM load_log"):
        print(" ", row)
    con.close()


if __name__ == "__main__":
    main()
