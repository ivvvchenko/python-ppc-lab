# Reference solution for task m07-t5
# Run from the project root:  python solutions/m07/t5_search_term_triage.py

import numpy as np
import pandas as pd

BRAND = r"\b(?:desk[\s-]?nest|desknset)\b"
JUNK = r"\b(?:jobs?|diy|free|used|craigslist|manual|repair|rental|png|drawing)\b"


def classify(terms: pd.DataFrame) -> pd.DataFrame:
    t = terms.copy()
    t["roas"] = t["conv_value"] / t["cost"].replace(0, np.nan)
    text = t["search_term"].str.replace("free shipping", "", regex=False)

    is_brand = t["search_term"].str.contains(BRAND, case=False, regex=True)
    is_junk = text.str.contains(JUNK, case=False, regex=True)
    wasted = (t["cost"] >= 30) & (t["conversions"] == 0)
    already_exact = "[" + t["search_term"] + "]" == t["keyword"]
    winner = (t["conversions"] >= 2) & (t["roas"] >= 4) & ~already_exact
    weak = (t["cost"] >= 30) & (t["roas"] < 2)

    t["action"] = np.select(
        [is_brand, wasted | is_junk, winner, weak],
        ["brand", "negative", "promote", "watch"],
        default="ok",
    )
    return t


def main() -> None:
    terms = pd.read_csv("data/desknest_search_terms.csv")
    t = classify(terms)

    summary = (t.groupby("action")
                 .agg(terms=("search_term", "count"), cost=("cost", "sum"),
                      conversions=("conversions", "sum"), conv_value=("conv_value", "sum"))
                 .sort_values("cost", ascending=False))
    print(summary.round(2).to_string(), "\n")

    neg = t[t["action"] == "negative"]
    (neg.assign(**{"Ad group": "", "Criterion Type": "Negative exact"})
        .rename(columns={"campaign": "Campaign", "search_term": "Keyword"})
        [["Campaign", "Ad group", "Keyword", "Criterion Type"]]
        .to_csv("output/editor_negatives.csv", index=False))

    promo = t[t["action"] == "promote"].sort_values("conv_value", ascending=False)
    (promo.assign(**{"Criterion Type": "Exact"})
          .rename(columns={"campaign": "Campaign", "ad_group": "Ad group", "search_term": "Keyword"})
          [["Campaign", "Ad group", "Keyword", "Criterion Type"]]
          .to_csv("output/editor_promotions.csv", index=False))

    print(f"{len(neg)} negatives → output/editor_negatives.csv (saves {neg['cost'].sum():,.2f}/month)")
    print(f"{len(promo)} promotions → output/editor_promotions.csv")
    print(f"Revenue at risk from negatives: {neg['conv_value'].sum():,.2f}")


if __name__ == "__main__":
    import os
    os.makedirs("output", exist_ok=True)
    main()
