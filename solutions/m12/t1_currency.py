# Reference solution for task m12-t1
# Run from the project root:  python solutions/m12/t1_currency.py

import json
import logging
from pathlib import Path

import pandas as pd
import requests

log = logging.getLogger(__name__)
SAMPLE = Path("data/api_samples/frankfurter_latest_usd.json")


def get_rates(base: str, symbols: list[str]) -> tuple[dict, str]:
    try:
        resp = requests.get("https://api.frankfurter.dev/v1/latest",
                            params={"base": base, "symbols": ",".join(symbols)}, timeout=10)
        resp.raise_for_status()
        return resp.json(), "live API"
    except requests.exceptions.RequestException as err:
        log.warning("Rates API failed (%s) – using saved sample", type(err).__name__)
        return json.loads(SAMPLE.read_text(encoding="utf-8")), "offline sample"


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    data, source = get_rates("USD", ["EUR", "PLN"])
    rates = data["rates"]
    print(f"Rates from {source}, dated {data['date']}: {rates}")

    df = pd.read_csv("data/desknest_google_ads_daily.csv", parse_dates=["date"])
    octo = df[df["date"].dt.month == 10].groupby("campaign_type")["cost"].sum().to_frame("USD")
    octo.loc["Total"] = octo["USD"].sum()
    for cur in ("EUR", "PLN"):
        octo[cur] = octo["USD"] * rates[cur]
    print(octo.round(2).to_string())

    Path("output").mkdir(exist_ok=True)
    Path("output/rates_used.json").write_text(json.dumps({**data, "source": source}, indent=2))


if __name__ == "__main__":
    main()
