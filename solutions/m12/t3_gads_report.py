# Reference solution for task m12-t3
# Run from the project root:  python solutions/m12/t3_gads_report.py

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd


def build_query(start: str, end: str) -> str:
    return f"""
        SELECT campaign.name, campaign.advertising_channel_type, segments.date,
               metrics.impressions, metrics.clicks, metrics.cost_micros,
               metrics.conversions, metrics.conversions_value
        FROM campaign
        WHERE segments.date BETWEEN '{start}' AND '{end}'
          AND campaign.status != 'REMOVED'
        ORDER BY segments.date"""


def fetch_rows(client, customer_id: str, query: str) -> list[dict]:
    service = client.get_service("GoogleAdsService")
    rows = []
    for batch in service.search_stream(customer_id=customer_id, query=query):
        for r in batch.results:
            rows.append({
                "date": r.segments.date, "campaign": r.campaign.name,
                "channel": r.campaign.advertising_channel_type.name,
                "impressions": r.metrics.impressions, "clicks": r.metrics.clicks,
                "cost": r.metrics.cost_micros / 1_000_000,
                "conversions": r.metrics.conversions, "conv_value": r.metrics.conversions_value,
            })
    return rows


def json_row_to_dict(r: dict) -> dict:
    m = r["metrics"]
    return {"date": r["segments"]["date"], "campaign": r["campaign"]["name"],
            "channel": r["campaign"].get("advertisingChannelType", ""),
            "impressions": int(m.get("impressions", 0)), "clicks": int(m.get("clicks", 0)),
            "cost": int(m.get("costMicros", 0)) / 1_000_000,
            "conversions": float(m.get("conversions", 0)), "conv_value": float(m.get("conversionsValue", 0))}


def to_dataframe(rows: list[dict]) -> pd.DataFrame:
    df = pd.DataFrame(rows)
    df["date"] = pd.to_datetime(df["date"])
    df["ctr"] = df["clicks"] / df["impressions"].replace(0, np.nan)
    df["cpa"] = df["cost"] / df["conversions"].replace(0, np.nan)
    df["roas"] = df["conv_value"] / df["cost"].replace(0, np.nan)
    return df.sort_values(["date", "campaign"]).reset_index(drop=True)


def offline_check() -> None:
    rows = [json_row_to_dict(r) for r in json.loads(Path("data/api_samples/google_ads_rows.json").read_text())]
    df = to_dataframe(rows)
    assert abs(df.loc[df["campaign"] == "Search | Brand", "cost"].iloc[0] - 402.11) < 1e-9
    print(df.round(2).to_string(index=False))


def main(customer_id: str, start: str, end: str) -> None:
    from google.ads.googleads.client import GoogleAdsClient
    from google.ads.googleads.errors import GoogleAdsException

    client = GoogleAdsClient.load_from_storage("google-ads.yaml")
    try:
        rows = fetch_rows(client, customer_id, build_query(start, end))
    except GoogleAdsException as ex:
        print(f"Request {ex.request_id} failed:")
        for err in ex.failure.errors:
            print("  ", err.message)
        sys.exit(1)
    df = to_dataframe(rows)
    out = Path(f"output/gads_{customer_id}_{start}_{end}.csv")
    out.parent.mkdir(exist_ok=True)
    df.to_csv(out, index=False)
    print(f"{len(df)} rows → {out}")


if __name__ == "__main__":
    if "--offline" in sys.argv:
        offline_check()
    else:
        main(*sys.argv[1:4])
