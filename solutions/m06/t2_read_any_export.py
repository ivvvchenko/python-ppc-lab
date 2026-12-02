# Reference solution for task m06-t2
# Run from the project root:  python solutions/m06/t2_read_any_export.py

import csv
from pathlib import Path

ENCODINGS = ("utf-8-sig", "utf-16")


def decode(path: Path) -> str:
    raw = path.read_bytes()
    for enc in ENCODINGS:
        try:
            text = raw.decode(enc)
        except UnicodeError:
            continue
        if "Campaign" in text:           # a wrong decoding may "work" but produce garbage
            return text
    raise ValueError(f"{path}: unknown encoding")


def read_export(path: Path) -> tuple[list[str], list[dict]]:
    lines = decode(path).splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith("Campaign status"))
    dialect = csv.Sniffer().sniff(lines[start], delimiters=",\t;")
    titles = [line.strip().strip('"') for line in lines[:start]]
    rows = list(csv.DictReader(lines[start:], delimiter=dialect.delimiter))
    return titles, rows


def main() -> None:
    t1, rows1 = read_export(Path("data/desknest_campaigns_export_raw.csv"))
    t2, rows2 = read_export(Path("data/desknest_campaigns_export_utf16.csv"))
    assert rows1 == rows2 and t1 == t2
    print(f"Both files: {t1} · {len(rows1)} rows · identical ✓")


if __name__ == "__main__":
    main()
