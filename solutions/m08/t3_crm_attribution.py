# Reference solution for task m08-t3
# Run from the project root:  python solutions/m08/t3_crm_attribution.py

import numpy as np
import pandas as pd


def main() -> None:
    leads = pd.read_csv("data/cloudledger_crm_leads.csv")
    leads = leads[leads["utm_source"] == "google"].copy()
    leads["email"] = leads["email"].str.strip().str.lower()
    before = len(leads)
    leads = leads.drop_duplicates(subset="email", keep="first")
    print(f"Removed {before - len(leads)} duplicate leads")

    leads["utm_campaign"] = leads["utm_campaign"].str.replace("-", "_", regex=False)
    cmap = pd.read_csv("data/cloudledger_campaign_map.csv")
    leads = leads.merge(cmap, on="utm_campaign", how="left", validate="many_to_one", indicator=True)
    unmatched = leads[leads["_merge"] != "both"]
    print(f"Unmatched leads: {len(unmatched)}", unmatched["utm_campaign"].unique().tolist())

    leads["is_mql"] = leads["stage"].isin(["MQL", "SQL", "Won"])
    leads["is_sql"] = leads["stage"].isin(["SQL", "Won"])
    leads["is_won"] = leads["stage"] == "Won"
    funnel = leads.groupby("campaign").agg(
        leads=("lead_id", "count"), mqls=("is_mql", "sum"), sqls=("is_sql", "sum"),
        customers=("is_won", "sum"), revenue=("deal_value", "sum"),
    )

    ads = pd.read_csv("data/cloudledger_google_ads_daily.csv")
    cost = ads.groupby("campaign")[["cost", "conversions"]].sum()
    t = cost.join(funnel, how="left")

    nz = lambda s: s.replace(0, np.nan)
    t["cost_per_lead"] = t["cost"] / nz(t["leads"])
    t["cost_per_sql"] = t["cost"] / nz(t["sqls"])
    t["cost_per_customer"] = t["cost"] / nz(t["customers"])
    t["revenue_roas"] = t["revenue"] / nz(t["cost"])
    print(t.round(2).to_string())

    print("\nRanking by cost per lead:    ", t["cost_per_lead"].sort_values().index.tolist())
    print("Ranking by cost per customer:", t["cost_per_customer"].sort_values().index.tolist())


if __name__ == "__main__":
    main()
