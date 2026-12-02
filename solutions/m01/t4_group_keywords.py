# Reference solution for task m01-t4
# Run from the project root:  python solutions/m01/t4_group_keywords.py

from collections import defaultdict
from pathlib import Path

RULES = {
    "Converters": ["converter"],
    "L-Shaped Desks": ["l shaped", "corner"],
    "Electric Desks": ["electric", "motor"],
    "Chairs": ["chair"],
    "Brand": ["desknest"],
}
DEFAULT_GROUP = "Generic Desks"


def clean(kw: str) -> str:
    kw = kw.lower()
    for symbol in '[]"+':
        kw = kw.replace(symbol, "")
    return " ".join(kw.replace("-", " ").split())


def assign(kw: str) -> str:
    for group, phrases in RULES.items():
        if any(p in kw for p in phrases):
            return group
    return DEFAULT_GROUP


def main() -> None:
    lines = Path("data/keywords_raw.txt").read_text(encoding="utf-8").splitlines()
    keywords = sorted({clean(x) for x in lines if clean(x)})

    groups: dict[str, list[str]] = defaultdict(list)
    for kw in keywords:
        groups[assign(kw)].append(kw)

    for group, kws in sorted(groups.items(), key=lambda kv: len(kv[1]), reverse=True):
        print(f"{group} ({len(kws)})")
        for kw in kws:
            print(f"  {kw}")


if __name__ == "__main__":
    main()
