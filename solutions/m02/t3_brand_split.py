# Reference solution for task m02-t3
# Run from the project root:  python solutions/m02/t3_brand_split.py

import csv
import re

BRAND = re.compile(r"\b(?:desk[\s-]?nest|desknset)\b", re.IGNORECASE)

MUST_MATCH = ["desknest", "desk nest desk", "desk-nest chair", "desknset", "www desknest com"]
MUST_NOT = ["standing desk", "nest thermostat", "desk nesting tables", "nesting desk", "desk for nest box"]


def test_pattern() -> None:
    for t in MUST_MATCH:
        assert BRAND.search(t), f"should match: {t}"
    for t in MUST_NOT:
        assert not BRAND.search(t), f"should NOT match: {t}"


def summary(rows: list[dict]) -> dict:
    cost = sum(float(r["cost"]) for r in rows)
    conv = sum(float(r["conversions"]) for r in rows)
    value = sum(float(r["conv_value"]) for r in rows)
    return {"terms": len(rows), "cost": cost, "conv": conv, "value": value,
            "cpa": cost / conv if conv else None, "roas": value / cost if cost else None}


def main() -> None:
    test_pattern()
    with open("data/desknest_search_terms.csv", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    brand = [r for r in rows if BRAND.search(r["search_term"])]
    non_brand = [r for r in rows if not BRAND.search(r["search_term"])]

    print(f"{'Segment':<10}{'terms':>6}{'cost':>11}{'conv':>7}{'value':>12}{'CPA':>8}{'ROAS':>7}")
    for name, part in [("Brand", brand), ("Non-brand", non_brand)]:
        s = summary(part)
        cpa = f"{s['cpa']:.2f}" if s["cpa"] else "–"
        roas = f"{s['roas']:.1f}x" if s["roas"] else "–"
        print(f"{name:<10}{s['terms']:>6}{s['cost']:>11,.2f}{s['conv']:>7.0f}{s['value']:>12,.2f}{cpa:>8}{roas:>7}")

    suspicious = [r["search_term"] for r in non_brand if re.search(r"nest", r["search_term"], re.I)]
    print("\nNon-brand terms containing 'nest':", suspicious or "none")


if __name__ == "__main__":
    main()
