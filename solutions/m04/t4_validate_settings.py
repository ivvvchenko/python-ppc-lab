# Reference solution for task m04-t4
# Run from the project root:  python solutions/m04/t4_validate_settings.py

import csv
import sys
from collections import Counter
from pathlib import Path
from typing import NamedTuple

import pytest

COLUMNS = ["campaign", "monthly_budget", "target_roas", "owner"]
OWNERS = {"Pavel", "Margo"}
MAX_BUDGET = 50_000


class Problem(NamedTuple):
    line: int
    column: str
    message: str


def to_number(text: str) -> float | None:
    try:
        return float(text)
    except (TypeError, ValueError):
        return None


def check_names(rows: list[dict]) -> list[Problem]:
    problems = []
    counts = Counter(r["campaign"].strip() for r in rows)
    for r in rows:
        name = r["campaign"].strip()
        if not name:
            problems.append(Problem(r["_line"], "campaign", "campaign name is empty"))
        elif counts[name] > 1:
            problems.append(Problem(r["_line"], "campaign", f"'{name}' appears {counts[name]} times"))
    return problems


def check_budget(rows: list[dict]) -> list[Problem]:
    problems = []
    for r in rows:
        value = to_number(r["monthly_budget"])
        if value is None:
            problems.append(Problem(r["_line"], "monthly_budget", f"'{r['monthly_budget']}' is not a number"))
        elif not 0 < value <= MAX_BUDGET:
            problems.append(Problem(r["_line"], "monthly_budget", f"{value:,.0f} is outside 0–{MAX_BUDGET:,}"))
    return problems


def check_roas(rows: list[dict]) -> list[Problem]:
    problems = []
    for r in rows:
        value = to_number(r["target_roas"])
        if value is None or not 0.5 <= value <= 50:
            problems.append(Problem(r["_line"], "target_roas", f"'{r['target_roas']}' must be a number from 0.5 to 50"))
    return problems


def check_owner(rows: list[dict]) -> list[Problem]:
    return [Problem(r["_line"], "owner", f"unknown owner '{r['owner']}'")
            for r in rows if r["owner"].strip() not in OWNERS]


RULES = [check_names, check_budget, check_roas, check_owner]


def validate(rows: list[dict]) -> list[Problem]:
    return sorted(p for rule in RULES for p in rule(rows))


def read_rows(path: Path) -> tuple[list[str], list[dict]]:
    with open(path, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = [{**row, "_line": n} for n, row in enumerate(reader, start=2)]
        return list(reader.fieldnames or []), rows


def validate_file(path: Path) -> list[Problem]:
    columns, rows = read_rows(path)
    if columns != COLUMNS:
        return [Problem(1, "header", f"expected columns {COLUMNS}, got {columns}")]
    return validate(rows)


# ---------------- tests ----------------
def row(line=2, campaign="A", budget="100", roas="4", owner="Pavel"):
    return {"_line": line, "campaign": campaign, "monthly_budget": budget, "target_roas": roas, "owner": owner}


def test_clean_rows_have_no_problems():
    assert validate([row(2, "A"), row(3, "B")]) == []


def test_duplicate_and_empty_names():
    problems = check_names([row(2, "A"), row(3, "A"), row(4, " ")])
    assert [p.line for p in problems] == [2, 3, 4]


@pytest.mark.parametrize("budget, ok", [("100", True), ("0", False), ("1150O", False), ("210000", False)])
def test_budget(budget, ok):
    assert (check_budget([row(budget=budget)]) == []) is ok


def test_roas_and_owner():
    assert check_roas([row(roas="0.2")]) and check_owner([row(owner="Olga")])


def test_real_file_is_clean():
    assert validate_file(Path("data/desknest_campaign_settings.csv")) == []


BROKEN = """campaign,monthly_budget,target_roas,owner
Search | Brand,1800,8,Pavel
Search | Brand,1900,8,Pavel
,500,4,Margo
Shopping | Desks,1150O,5,Margo
PMax | All Products,210000,4.5,Pavel
Display | Remarketing,8000,0.2,Olga
"""


def main() -> int:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("output/settings_broken.csv")
    if not path.exists():
        path.parent.mkdir(exist_ok=True)
        path.write_text(BROKEN, encoding="utf-8")
    problems = validate_file(path)
    if not problems:
        print(f"{path}: OK")
        return 0
    print(f"{path}: {len(problems)} problem(s)")
    for p in problems:
        print(f"  line {p.line:<3} {p.column:<15} {p.message}")
    return 1


if __name__ == "__main__":
    if "--test" in sys.argv:
        sys.exit(pytest.main([__file__, "-q"]))
    sys.exit(main())
