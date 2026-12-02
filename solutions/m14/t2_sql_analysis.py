# Reference solution for task m14-t2
# Run from the project root:  python solutions/m14/t2_sql_analysis.py

import pandas as pd

from create_db import connect, load


def main() -> None:
    con = connect()
    load(con, "data/desknest_google_ads_daily.csv")

    wow = pd.read_sql("""
        WITH weekly AS (
            SELECT campaign, date(date, 'weekday 0', '-6 days') AS week,
                   SUM(cost) AS cost, SUM(conversions) AS conv
            FROM google_daily
            GROUP BY campaign, week
            HAVING COUNT(DISTINCT date) = 7
        )
        SELECT campaign, week, cost, conv,
               LAG(conv) OVER (PARTITION BY campaign ORDER BY week) AS conv_prev,
               conv / NULLIF(LAG(conv) OVER (PARTITION BY campaign ORDER BY week), 0) - 1 AS conv_change
        FROM weekly ORDER BY campaign, week""", con)
    print(wow[wow["week"] >= "2026-10-05"].round(2).to_string(index=False))

    pd.read_csv("data/desknest_search_terms.csv").to_sql("search_terms", con, if_exists="replace", index=False)
    waste = pd.read_sql("""
        SELECT search_term, campaign, cost, clicks
        FROM search_terms
        WHERE conversions = 0 AND search_term NOT LIKE '%desknest%' AND search_term NOT LIKE '%desk nest%'
        ORDER BY cost DESC LIMIT 10""", con)
    print("\n", waste.to_string(index=False))

    by_match = pd.read_sql("""
        SELECT match_type, SUM(cost) AS cost, SUM(conversions) AS conv,
               SUM(conv_value) / NULLIF(SUM(cost), 0) AS roas,
               SUM(cost) / SUM(SUM(cost)) OVER () AS cost_share
        FROM search_terms GROUP BY match_type ORDER BY cost DESC""", con)
    print("\n", by_match.round(3).to_string(index=False))

    check = pd.read_csv("data/desknest_search_terms.csv").groupby("match_type")["cost"].sum()
    for _, r in by_match.iterrows():
        assert abs(r["cost"] - check[r["match_type"]]) < 0.01
    print("\nSQL and pandas agree ✓")
    con.close()


if __name__ == "__main__":
    main()
