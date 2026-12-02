# Reference solution for task m02-t5
# Run from the project root:  python solutions/m02/t5_url_audit.py

import re
from urllib.parse import parse_qs, urlparse

URLS = [
    ("Search | Brand", "https://desknest.example/?utm_source=google&utm_medium=cpc&utm_campaign=search_brand"),
    ("Search | Standing Desks", "https://desknest.example/desks?utm_source=google&utm_medium=cpc&utm_campaign=search_standing_desks&utm_term={keyword}"),
    ("Search | Office Chairs", "https://desknest.example/chairs?utm_source=Google&utm_medium=CPC&utm_campaign=search office chairs"),
    ("Search | Competitors", "http://desknest.example/compare?utm_source=google&utm_medium=cpc"),
    ("PMax | All Products", "https://desknest.example/?utm_source=google&utm_medium=cpc&utm_campaign=pmax_all&utm_campaign=pmax_all_products"),
    ("Shopping | Desks", "https://desknest.example/desks?utm_source=google&utm_medium=cpc&utm_campaign=shopping_desks&gclid=abc123"),
    ("Display | Remarketing", "https://desknest.example/sale?utm_source=google&utm_medium=display&utm_campaign=display_remarketing&utm_content={adid}&utm_campaign_id={campaignid}"),
]
REQUIRED = ["utm_source", "utm_medium", "utm_campaign"]
VALUETRACK = re.compile(r"\{[a-z_]+\}")
ALLOWED_TOKENS = {"{keyword}", "{campaignid}", "{adgroupid}", "{creative}", "{matchtype}", "{device}"}


def slug(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")


def audit(campaign: str, url: str) -> list[str]:
    problems = []
    parts = urlparse(url)
    params = parse_qs(parts.query, keep_blank_values=True)

    if parts.scheme != "https":
        problems.append(f"scheme is {parts.scheme}, not https")
    for key in REQUIRED:
        if key not in params:
            problems.append(f"missing {key}")
    for key, values in params.items():
        if len(values) > 1:
            problems.append(f"{key} appears {len(values)} times")
        for v in values:
            if VALUETRACK.fullmatch(v):
                if v not in ALLOWED_TOKENS:
                    problems.append(f"unknown ValueTrack token {v} in {key}")
                continue
            if key.startswith("utm_") and (v != v.lower() or " " in v):
                problems.append(f"{key}='{v}' has capitals or spaces")
    if "gclid" in params:
        problems.append("hard-coded gclid")
    campaign_values = params.get("utm_campaign", [])
    if campaign_values and campaign_values[0] != slug(campaign):
        problems.append(f"utm_campaign '{campaign_values[0]}' should be '{slug(campaign)}'")
    return problems


def main() -> None:
    clean = 0
    for campaign, url in URLS:
        problems = audit(campaign, url)
        print(f"\n{campaign}")
        if not problems:
            clean += 1
            print("  ✓ clean")
        for p in problems:
            print(f"  ✗ {p}")
    print(f"\n{clean} of {len(URLS)} URLs are clean")


if __name__ == "__main__":
    main()
