# Reference solution for task m12-t4
# Run from the project root:  python solutions/m12/t4_meta_client.py

import json
import sys
from unittest.mock import Mock

import pandas as pd
import pytest
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


class MetaApiError(Exception):
    """An error returned by the Meta Graph API."""


class MetaInsightsClient:
    FIELDS = "campaign_name,adset_name,spend,impressions,clicks,actions,action_values"

    def __init__(self, token: str, account_id: str, version: str = "v24.0", session=None):
        self.base = f"https://graph.facebook.com/{version}/{account_id}/insights"
        self.session = session or self._make_session(token)

    @staticmethod
    def _make_session(token: str) -> requests.Session:
        s = requests.Session()
        s.mount("https://", HTTPAdapter(max_retries=Retry(total=5, backoff_factor=2,
                                                          status_forcelist=[429, 500, 502, 503])))
        s.headers["Authorization"] = f"Bearer {token}"
        return s

    def insights(self, start: str, end: str, level: str = "campaign", daily: bool = True) -> list[dict]:
        url = self.base
        params = {"level": level, "fields": self.FIELDS, "limit": 500,
                  "time_range": json.dumps({"since": start, "until": end})}
        if daily:
            params["time_increment"] = 1
        rows = []
        while url:
            resp = self.session.get(url, params=params, timeout=60)
            try:
                resp.raise_for_status()
            except requests.HTTPError as err:
                try:
                    message = resp.json()["error"]["message"]
                except Exception:
                    message = str(err)
                raise MetaApiError(message) from err
            body = resp.json()
            rows.extend(body.get("data", []))
            url, params = body.get("paging", {}).get("next"), None
        return rows

    @staticmethod
    def parse_row(row: dict, purchase_type: str = "purchase") -> dict:
        def action_value(items: list | None) -> float:
            for a in items or []:
                if a.get("action_type") == purchase_type:
                    return float(a.get("value", 0))
            return 0.0

        return {"date": row.get("date_start"), "campaign": row.get("campaign_name", ""),
                "spend": float(row.get("spend", 0)), "impressions": int(row.get("impressions", 0)),
                "clicks": int(row.get("clicks", 0)),
                "purchases": action_value(row.get("actions")),
                "purchase_value": action_value(row.get("action_values"))}

    def dataframe(self, start: str, end: str) -> pd.DataFrame:
        df = pd.DataFrame([self.parse_row(r) for r in self.insights(start, end)])
        if not df.empty:
            df["date"] = pd.to_datetime(df["date"])
        return df


# ------------------------------ tests ------------------------------
def fake_response(body: dict, error: bool = False) -> Mock:
    resp = Mock()
    resp.json.return_value = body
    resp.raise_for_status.side_effect = requests.HTTPError("400") if error else None
    return resp


ROW = {"date_start": "2026-10-01", "campaign_name": "DN | Retargeting", "spend": "35.10",
       "impressions": "2900", "clicks": "70",
       "actions": [{"action_type": "purchase", "value": "3"},
                   {"action_type": "offsite_conversion.fb_pixel_purchase", "value": "3"}],
       "action_values": [{"action_type": "purchase", "value": "1350.00"}]}


def test_parse_counts_purchases_once():
    p = MetaInsightsClient.parse_row(ROW)
    assert p["purchases"] == 3 and p["purchase_value"] == 1350.0 and p["spend"] == pytest.approx(35.1)


def test_parse_without_actions():
    p = MetaInsightsClient.parse_row({"date_start": "2026-10-02", "spend": "10"})
    assert p["purchases"] == 0 and p["clicks"] == 0


def test_insights_follows_pages():
    session = Mock()
    session.get.side_effect = [fake_response({"data": [ROW], "paging": {"next": "https://next-page"}}),
                               fake_response({"data": [ROW, ROW], "paging": {}})]
    client = MetaInsightsClient("token", "act_1", session=session)
    rows = client.insights("2026-10-01", "2026-10-31")
    assert len(rows) == 3 and session.get.call_count == 2
    assert session.get.call_args_list[1].args[0] == "https://next-page"


def test_api_error_message():
    session = Mock()
    session.get.return_value = fake_response({"error": {"message": "Invalid OAuth access token."}}, error=True)
    with pytest.raises(MetaApiError, match="Invalid OAuth"):
        MetaInsightsClient("bad", "act_1", session=session).insights("2026-10-01", "2026-10-31")


if __name__ == "__main__":
    if "--test" in sys.argv:
        sys.exit(pytest.main([__file__, "-q"]))
    import os
    from dotenv import load_dotenv
    load_dotenv()
    client = MetaInsightsClient(os.environ["META_ACCESS_TOKEN"], os.environ["META_AD_ACCOUNT_ID"])
    print(client.dataframe("2026-10-01", "2026-10-31").head())
