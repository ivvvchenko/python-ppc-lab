# Reference solution for task m01-t2
# Run from the project root:  python solutions/m01/t2_match_types.py

NOTATION = {"Exact": "[{}]", "Phrase": '"{}"', "Broad": "{}"}


def expand(keywords: list[str], match_types: list[str]) -> list[tuple[str, str]]:
    return [(kw, mt) for kw in keywords for mt in match_types]


def main() -> None:
    keywords = ["standing desk", "office chair", "desk converter"]
    rows = expand(keywords, ["Exact", "Phrase"])
    print("Keyword,Criterion Type,Notation")
    for kw, mt in rows:
        print(f"{kw},{mt},{NOTATION[mt].format(kw)}")
    print(f"\n{len(rows)} rows")


if __name__ == "__main__":
    main()
