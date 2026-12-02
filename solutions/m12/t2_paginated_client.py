# Reference solution for task m12-t2
# Run from the project root:  python solutions/m12/t2_paginated_client.py

import json
import sys
from datetime import date
from pathlib import Path

import pandas as pd
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

BASE = "https://dummyjson.com/products"


def make_session() -> requests.Session:
    s = requests.Session()
    retry = Retry(total=5, backoff_factor=1, status_forcelist=[429, 500, 502, 503, 504])
    s.mount("https://", HTTPAdapter(max_retries=retry))
    s.headers["User-Agent"] = "python-ppc-lab/1.0"
    return s


def fetch_all_products(get_page, page_size: int = 50) -> list[dict]:
    items, skip, total = [], 0, None
    while total is None or skip < total:
        body = get_page(skip, page_size)
        total = body["total"]
        batch = body["products"]
        if not batch:                       # safety net: never loop forever
            break
        items.extend(batch)
        skip += len(batch)
    return items


def real_get_page_factory(session: requests.Session):
    def get_page(skip: int, limit: int) -> dict:
        resp = session.get(BASE, params={"skip": skip, "limit": limit}, timeout=15)
        resp.raise_for_status()
        return resp.json()
    return get_page


FAKE = [{"id": i, "title": f"Product {i}", "category": "test", "price": i * 1.5, "stock": i % 7} for i in range(1, 124)]


def fake_get_page(skip: int, limit: int) -> dict:
    return {"products": FAKE[skip:skip + limit], "total": len(FAKE), "skip": skip, "limit": limit}


def run_tests() -> None:
    for size in (10, 50, 200):
        items = fetch_all_products(fake_get_page, page_size=size)
        assert len(items) == 123 and len({p["id"] for p in items}) == 123, size
    print("Pagination tests passed for page sizes 10, 50, 200")


def main() -> None:
    products = fetch_all_products(real_get_page_factory(make_session()))
    raw = Path(f"output/raw/products_{date.today().isoformat()}.json")
    raw.parent.mkdir(parents=True, exist_ok=True)
    raw.write_text(json.dumps(products, indent=1), encoding="utf-8")
    df = pd.DataFrame(products)[["id", "title", "category", "price", "stock"]]
    df.to_csv("output/products.csv", index=False)
    print(f"{len(df)} products saved · raw JSON in {raw}")


if __name__ == "__main__":
    run_tests()
    if "--offline" not in sys.argv:
        main()
