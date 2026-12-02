# Reference solution for task m08-t5
# Run from the project root:  python solutions/m08/t5_ngram_pandas.py

import numpy as np
import pandas as pd

BRAND = r"\b(?:desk[\s-]?nest|desknset)\b"
SUMS = ["impressions", "clicks", "cost", "conversions", "conv_value", "zero_conv_cost"]


def ngram_list(text: str, n: int) -> list[str]:
    w = text.split()
    return [" ".join(w[i:i + n]) for i in range(len(w) - n + 1)]


def ngram_table(terms: pd.DataFrame, n: int) -> pd.DataFrame:
    t = terms.assign(gram=terms["search_term"].apply(ngram_list, n=n))
    t = t.explode("gram").dropna(subset=["gram"]).drop_duplicates(["search_term", "gram"])
    out = t.groupby("gram").agg(terms=("search_term", "count"), **{m: (m, "sum") for m in SUMS})
    out["cpa"] = out["cost"] / out["conversions"].replace(0, np.nan)
    out["roas"] = out["conv_value"] / out["cost"].replace(0, np.nan)
    return out.assign(n=n)


def main() -> None:
    terms = pd.read_csv("data/desknest_search_terms.csv")
    terms = terms[~terms["search_term"].str.contains(BRAND, case=False, regex=True)].copy()
    terms["zero_conv_cost"] = terms["cost"].where(terms["conversions"] == 0, 0)

    tables = {n: ngram_table(terms, n) for n in (1, 2, 3)}
    allgrams = pd.concat(tables.values())
    allgrams["waste_share"] = allgrams["zero_conv_cost"] / allgrams["cost"].replace(0, np.nan)
    top = allgrams[allgrams["cost"] >= 100].sort_values("waste_share", ascending=False).head(15)
    print(top[["n", "terms", "cost", "conversions", "zero_conv_cost", "waste_share"]].round(2).to_string())

    print("\nExamples for the 5 worst n-grams:")
    for gram in top.index[:5]:
        hits = terms[terms["search_term"].apply(lambda s: gram in ngram_list(s, len(gram.split())))]
        examples = hits.nlargest(3, "cost")["search_term"].tolist()
        print(f"  {gram!r}: {examples}")

    loop_cost = sum(c for s, c in zip(terms["search_term"], terms["cost"]) if "desk" in set(s.split()))
    assert abs(tables[1].loc["desk", "cost"] - loop_cost) < 0.01
    print(f"\nCheck vs plain loop for 'desk': {loop_cost:,.2f} ✓")


if __name__ == "__main__":
    main()
