# Reference solution for task m13-t1
# Run from the project root:  python solutions/m13/t1_landing_audit_offline.py

import json
import re
from pathlib import Path

import pandas as pd
from bs4 import BeautifulSoup

PROMO = re.compile(r"\bcode\s+([A-Z0-9]{4,})", re.IGNORECASE)


def json_ld(soup) -> list[dict]:
    items = []
    for tag in soup.select('script[type="application/ld+json"]'):
        try:
            data = json.loads(tag.string or "")
        except json.JSONDecodeError:
            continue
        items.extend(data if isinstance(data, list) else [data])
    return items


def audit(html: str, name: str) -> dict:
    soup = BeautifulSoup(html, "lxml")
    title = soup.title.get_text(strip=True) if soup.title else ""
    desc = soup.select_one('meta[name="description"]')
    canonical = soup.select_one('link[rel="canonical"]')
    h1s = soup.select("h1")
    product = next((d for d in json_ld(soup) if d.get("@type") == "Product"), {})
    offer, rating = product.get("offers", {}), product.get("aggregateRating", {})
    promo = PROMO.search(soup.get_text(" ", strip=True))

    row = {
        "file": name, "title": title, "title_length": len(title),
        "meta_description": desc.get("content", "") if desc else "",
        "h1_count": len(h1s), "h1": h1s[0].get_text(strip=True) if h1s else "",
        "canonical": canonical.get("href", "") if canonical else "",
        "price": float(offer["price"]) if offer.get("price") else None,
        "currency": offer.get("priceCurrency", ""),
        "rating": rating.get("ratingValue"), "reviews": rating.get("reviewCount"),
        "has_cta": bool(soup.select_one("form, .btn-buy, button[type=submit]")),
        "promo_code": promo.group(1) if promo else "",
    }
    issues = []
    if row["title_length"] > 60:
        issues.append(f"title {row['title_length']} chars")
    if not row["meta_description"]:
        issues.append("no meta description")
    if row["h1_count"] != 1:
        issues.append(f"{row['h1_count']} h1 tags")
    if row["price"] is None:
        issues.append("no price in JSON-LD")
    row["issues"] = "; ".join(issues)
    return row


def main() -> None:
    rows = [audit(p.read_text(encoding="utf-8"), p.name) for p in sorted(Path("data/landing_pages").glob("*.html"))]
    df = pd.DataFrame(rows)
    print(df[["file", "title_length", "h1_count", "price", "rating", "promo_code", "issues"]].to_string(index=False))
    Path("output").mkdir(exist_ok=True)
    df.to_csv("output/landing_audit.csv", index=False)


if __name__ == "__main__":
    main()
