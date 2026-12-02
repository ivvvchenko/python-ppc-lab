# Reference solution for task m14-t4
# Run from the project root:  python solutions/m14/t4_warehouse.py

import sqlite3
from pathlib import Path

import pandas as pd

DB = Path("output/warehouse.db")
SCHEMA = """
CREATE TABLE IF NOT EXISTS google_daily (
    date TEXT NOT NULL, campaign TEXT NOT NULL, campaign_type TEXT,
    impressions INTEGER, clicks INTEGER, cost REAL, conversions REAL, conv_value REAL,
    PRIMARY KEY (date, campaign));
CREATE TABLE IF NOT EXISTS meta_daily (
    date TEXT NOT NULL, campaign TEXT NOT NULL, adset TEXT NOT NULL,
    spend REAL, impressions INTEGER, clicks INTEGER, purchases REAL, purchase_value REAL,
    PRIMARY KEY (date, campaign, adset));
CREATE TABLE IF NOT EXISTS campaign_settings (
    campaign TEXT PRIMARY KEY, monthly_budget REAL, target_roas REAL, owner TEXT);

DROP VIEW IF EXISTS v_channel_daily;
CREATE VIEW v_channel_daily AS
    SELECT date, 'google' AS platform, campaign, cost, conversions, conv_value FROM google_daily
    UNION ALL
    SELECT date, 'meta', campaign, spend, purchases, purchase_value FROM meta_daily;

DROP VIEW IF EXISTS v_campaign_month;
CREATE VIEW v_campaign_month AS
    SELECT strftime('%Y-%m', d.date) AS month, d.platform, d.campaign,
           SUM(d.cost) AS cost, SUM(d.conversions) AS conversions, SUM(d.conv_value) AS conv_value,
           SUM(d.conv_value) / NULLIF(SUM(d.cost), 0) AS roas,
           s.target_roas, s.monthly_budget,
           CASE WHEN s.target_roas IS NULL THEN 'no target'
                WHEN SUM(d.conv_value) / NULLIF(SUM(d.cost), 0) < s.target_roas THEN 'below target'
                ELSE 'ok' END AS status
    FROM v_channel_daily AS d
    LEFT JOIN campaign_settings AS s ON s.campaign = d.campaign AND d.platform = 'google'
    GROUP BY month, d.platform, d.campaign;
"""


def upsert_df(con, table: str, df: pd.DataFrame, keys: list[str]) -> None:
    cols = list(df.columns)
    updates = ", ".join(f"{c} = excluded.{c}" for c in cols if c not in keys)
    sql = (f"INSERT INTO {table} ({', '.join(cols)}) VALUES ({', '.join('?' * len(cols))}) "
           f"ON CONFLICT ({', '.join(keys)}) DO UPDATE SET {updates}")
    with con:
        con.executemany(sql, df.astype(object).where(df.notna(), None).values.tolist())


def load_google(con) -> None:
    upsert_df(con, "google_daily", pd.read_csv("data/desknest_google_ads_daily.csv"), ["date", "campaign"])


def load_meta(con) -> None:
    m = pd.read_csv("data/desknest_meta_ads_daily.csv").rename(columns={
        "Reporting starts": "date", "Campaign name": "campaign", "Ad set name": "adset",
        "Amount spent (USD)": "spend", "Impressions": "impressions", "Link clicks": "clicks",
        "Purchases": "purchases", "Purchases conversion value": "purchase_value"})
    m[["purchases", "purchase_value"]] = m[["purchases", "purchase_value"]].fillna(0)
    cols = ["date", "campaign", "adset", "spend", "impressions", "clicks", "purchases", "purchase_value"]
    upsert_df(con, "meta_daily", m[cols], ["date", "campaign", "adset"])


def load_settings(con) -> None:
    upsert_df(con, "campaign_settings", pd.read_csv("data/desknest_campaign_settings.csv"), ["campaign"])


DATA_QUALITY = """
SELECT campaign, MIN(date) AS first_day, MAX(date) AS last_day,
       COUNT(DISTINCT date) AS days_with_data,
       CAST(julianday(MAX(date)) - julianday(MIN(date)) + 1 AS INTEGER) - COUNT(DISTINCT date) AS missing_days
FROM google_daily GROUP BY campaign ORDER BY missing_days DESC, campaign
"""


def report(con, month: str) -> str:
    channels = pd.read_sql("""
        SELECT platform, SUM(cost) AS cost, SUM(conversions) AS conversions, SUM(conv_value) AS conv_value,
               SUM(conv_value) / NULLIF(SUM(cost), 0) AS roas
        FROM v_channel_daily WHERE strftime('%Y-%m', date) = ? GROUP BY platform""", con, params=(month,))
    campaigns = pd.read_sql("SELECT * FROM v_campaign_month WHERE month = ? ORDER BY cost DESC", con, params=(month,))
    quality = pd.read_sql(DATA_QUALITY, con)
    path = f"output/warehouse_report_{month}.xlsx"
    with pd.ExcelWriter(path) as writer:
        channels.round(2).to_excel(writer, sheet_name="Channels", index=False)
        campaigns.round(2).to_excel(writer, sheet_name="Campaigns", index=False)
        quality.to_excel(writer, sheet_name="Data quality", index=False)
    print(channels.round(2).to_string(index=False))
    print(campaigns[["platform", "campaign", "cost", "roas", "status"]].round(2).to_string(index=False))
    print(quality.to_string(index=False))
    return path


def main() -> None:
    DB.parent.mkdir(exist_ok=True)
    con = sqlite3.connect(DB)
    con.executescript(SCHEMA)
    for loader in (load_google, load_meta, load_settings):
        loader(con)
    counts = {t: con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
              for t in ("google_daily", "meta_daily", "campaign_settings")}
    print("Row counts:", counts)
    print("Saved", report(con, "2026-10"))
    con.close()


if __name__ == "__main__":
    main()
