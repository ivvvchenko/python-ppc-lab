# Reference solution for task m09-t3
# Run from the project root:  python solutions/m09/t3_pareto.py

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import pandas as pd

BRAND = r"\b(?:desk[\s-]?nest|desknset)\b"
BLUE, RED, INK = "#2d6aa6", "#d64545", "#333333"


def main() -> None:
    terms = pd.read_csv("data/desknest_search_terms.csv")
    terms = terms[~terms["search_term"].str.contains(BRAND, case=False, regex=True)]
    terms = terms.sort_values("cost", ascending=False).reset_index(drop=True)
    terms["share"] = terms["cost"].cumsum() / terms["cost"].sum()
    n80 = int((terms["share"] <= 0.8).sum()) + 1
    pct = n80 / len(terms)

    top = terms.head(40)
    fig, ax = plt.subplots(figsize=(13, 5.5))
    colors = [RED if c == 0 else BLUE for c in top["conversions"]]
    ax.bar(range(len(top)), top["cost"], color=colors)
    ax.set_xticks(range(len(top)), top["search_term"], rotation=90, fontsize=7.5)
    ax.yaxis.set_major_formatter(mtick.StrMethodFormatter("${x:,.0f}"))
    ax.spines[["top"]].set_visible(False)

    ax2 = ax.twinx()
    ax2.plot(range(len(top)), top["share"], color=INK, linewidth=2)
    ax2.axhline(0.8, color=INK, linestyle="--", linewidth=1)
    ax2.set_ylim(0, 1)
    ax2.yaxis.set_major_formatter(mtick.PercentFormatter(xmax=1))
    ax2.spines[["top"]].set_visible(False)

    ax.set_title(f"{n80} of {len(terms):,} terms ({pct:.0%}) make 80% of non-brand spend · "
                 f"red = no conversions", loc="left", fontweight="bold")
    fig.tight_layout()
    fig.savefig("output/pareto.png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"{n80} terms = 80% of cost ({pct:.1%} of all terms)")


if __name__ == "__main__":
    import os
    os.makedirs("output", exist_ok=True)
    main()
