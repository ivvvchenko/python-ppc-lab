# Reference solution for task m01-t1
# Run from the project root:  python solutions/m01/t1_clean_keywords.py

from pathlib import Path


def clean(kw: str) -> str:
    kw = kw.lower()
    for symbol in '[]"+':
        kw = kw.replace(symbol, "")
    kw = kw.replace("-", " ")
    return " ".join(kw.split())


def main() -> None:
    lines = Path("data/keywords_raw.txt").read_text(encoding="utf-8").splitlines()
    unique = sorted({clean(line) for line in lines if clean(line)})
    print(f"Read {len(lines)} lines → {len(unique)} unique keywords")
    for kw in unique:
        print(kw)


if __name__ == "__main__":
    main()
