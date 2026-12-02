# Reference solution for task m01-t3
# Run from the project root:  python solutions/m01/t3_ngrams.py

import csv
from collections import Counter


def ngrams(text: str, n: int) -> list[str]:
    words = text.split()
    return [" ".join(words[i:i + n]) for i in range(len(words) - n + 1)]


def load_rows(path: str) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def aggregate(rows: list[dict], n: int) -> tuple[Counter, Counter]:
    cost, conv = Counter(), Counter()
    for row in rows:
        for gram in set(ngrams(row["search_term"], n)):
            cost[gram] += float(row["cost"])
            conv[gram] += float(row["conversions"])
    return cost, conv


def print_table(title: str, cost: Counter, conv: Counter, top: int = 15) -> None:
    print(f"\n{title}")
    print(f"{'n-gram':<28}{'cost':>10}{'conv':>7}{'CPA':>9}")
    for gram, c in cost.most_common(top):
        cpa = f"{c / conv[gram]:,.2f}" if conv[gram] else "–"
        print(f"{gram:<28}{c:>10,.2f}{conv[gram]:>7.0f}{cpa:>9}")


def main() -> None:
    rows = load_rows("data/desknest_search_terms.csv")
    cost1, conv1 = aggregate(rows, 1)
    cost2, conv2 = aggregate(rows, 2)
    print_table("Top 1-grams by cost", cost1, conv1)
    print_table("Top 2-grams by cost", cost2, conv2)

    candidates = sorted(
        (g for g, c in cost1.items() if c > 100 and conv1[g] == 0),
        key=lambda g: cost1[g], reverse=True,
    )
    print("\nNegative keyword candidates (cost > 100, 0 conversions):")
    for g in candidates:
        print(f"  {g:<20}{cost1[g]:>10,.2f}")


if __name__ == "__main__":
    main()
