# Reference solution for task m01-t5
# Run from the project root:  python solutions/m01/t5_negative_conflicts.py

import csv
from collections import defaultdict
from pathlib import Path


def parse_negative(line: str) -> tuple[list[str], str]:
    line = line.strip().lower()
    if line.startswith("["):
        return line.strip("[]").split(), "Exact"
    if line.startswith('"'):
        return line.strip('"').split(), "Phrase"
    return line.split(), "Broad"


def blocks(neg: list[str], match_type: str, query: list[str]) -> bool:
    if match_type == "Exact":
        return query == neg
    if match_type == "Phrase":
        n = len(neg)
        return any(query[i:i + n] == neg for i in range(len(query) - n + 1))
    return set(neg) <= set(query)          # Broad: all words, any order


def clean(kw: str) -> str:
    kw = kw.lower()
    for symbol in '[]"+':
        kw = kw.replace(symbol, "")
    return " ".join(kw.replace("-", " ").split())


def label(neg: list[str], mt: str) -> str:
    text = " ".join(neg)
    return {"Exact": f"[{text}]", "Phrase": f'"{text}"', "Broad": text}[mt]


def main() -> None:
    negatives = [parse_negative(x) for x in
                 Path("data/negative_keywords.txt").read_text(encoding="utf-8").splitlines() if x.strip()]
    keywords = sorted({clean(x) for x in
                       Path("data/keywords_raw.txt").read_text(encoding="utf-8").splitlines() if clean(x)})
    with open("data/desknest_search_terms.csv", encoding="utf-8") as f:
        terms = list(csv.DictReader(f))

    print("CONFLICTS WITH POSITIVE KEYWORDS")
    conflicts = defaultdict(list)
    for neg, mt in negatives:
        for kw in keywords:
            if blocks(neg, mt, kw.split()):
                conflicts[label(neg, mt)].append(kw)
    for neg, kws in conflicts.items():
        print(f"  {neg:<28} blocks {len(kws)} keyword(s): {', '.join(kws[:4])}{' …' if len(kws) > 4 else ''}")

    print("\nTRAFFIC BLOCKED IN OCTOBER SEARCH TERMS")
    report = []
    for neg, mt in negatives:
        hit = [t for t in terms if blocks(neg, mt, t["search_term"].split())]
        report.append((label(neg, mt), len(hit),
                       sum(float(t["cost"]) for t in hit),
                       sum(float(t["conversions"]) for t in hit),
                       sum(float(t["conv_value"]) for t in hit)))
    report.sort(key=lambda r: r[4], reverse=True)
    print(f"  {'negative':<28}{'terms':>6}{'cost':>11}{'conv':>7}{'value':>12}  verdict")
    for name, n, cost, conv, value in report:
        verdict = "REMOVE" if name in conflicts or conv > 0 else "OK"
        print(f"  {name:<28}{n:>6}{cost:>11,.2f}{conv:>7.0f}{value:>12,.2f}  {verdict}")


if __name__ == "__main__":
    main()
