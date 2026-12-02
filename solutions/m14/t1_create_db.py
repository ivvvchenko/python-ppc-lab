# Reference solution for task m14-t1
# Run from the project root:  python solutions/m14/t1_create_db.py

import csv
import sqlite3
from pathlib import Path

DB = Path("output/ppc.db")
SCHEMA = """
CREATE TABLE IF NOT EXISTS google_daily (
    date TEXT NOT NULL, campaign TEXT NOT NULL, campaign_type TEXT,
    impressions INTEGER NOT NULL DEFAULT 0, clicks INTEGER NOT NULL DEFAULT 0,
    cost REAL NOT NULL DEFAULT 0, conversions REAL NOT NULL DEFAULT 0, conv_value REAL NOT NULL DEFAULT 0,
    PRIMARY KEY (date, campaign)
);
CREATE INDEX IF NOT EXISTS idx_google_campaign ON google_daily (campaign);
"""


def connect() -> sqlite3.Connection:
    DB.parent.mkdir(exist_ok=True)
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    con.executescript(SCHEMA)
    return con


def load(con: sqlite3.Connection, path: str) -> int:
    with open(path, encoding="utf-8") as f:
        rows = [(r["date"], r["campaign"], r["campaign_type"], int(r["impressions"]), int(r["clicks"]),
                 float(r["cost"]), float(r["conversions"]), float(r["conv_value"])) for r in csv.DictReader(f)]
    with con:
        con.execute("DELETE FROM google_daily")
        con.executemany("INSERT INTO google_daily VALUES (?, ?, ?, ?, ?, ?, ?, ?)", rows)
    return len(rows)


def show(con, title: str, sql: str, params: tuple = ()) -> None:
    rows = con.execute(sql, params).fetchall()
    print(f"\n{title}")
    if rows:
        print("".join(f"{k:>16}" for k in rows[0].keys()))
    for r in rows:
        print("".join(f"{v:>16,.2f}" if isinstance(v, float) else f"{str(v):>16.16}" for v in r))


def main() -> None:
    con = connect()
    print("Loaded", load(con, "data/desknest_google_ads_daily.csv"), "rows")
    show(con, "October by campaign", """
        SELECT campaign, SUM(cost) AS cost, SUM(conversions) AS conv,
               SUM(cost) / NULLIF(SUM(conversions), 0) AS cpa,
               SUM(conv_value) / NULLIF(SUM(cost), 0) AS roas
        FROM google_daily WHERE date BETWEEN ? AND ?
        GROUP BY campaign ORDER BY cost DESC""", ("2026-10-01", "2026-10-31"))
    show(con, "Top 5 days", """
        SELECT date, SUM(cost) AS cost, SUM(conversions) AS conv
        FROM google_daily GROUP BY date ORDER BY cost DESC LIMIT ?""", (5,))
    show(con, "Monthly by type", """
        SELECT strftime('%Y-%m', date) AS month, campaign_type, SUM(cost) AS cost,
               SUM(conv_value) / NULLIF(SUM(cost), 0) AS roas
        FROM google_daily GROUP BY month, campaign_type ORDER BY month, cost DESC""")
    con.close()


if __name__ == "__main__":
    main()
