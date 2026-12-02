# Reference solution for task m04-t3
# Run from the project root:  python solutions/m04/t3_safe_loader.py

import csv
import logging
from datetime import date
from pathlib import Path

import pytest

log = logging.getLogger(__name__)
REQUIRED = {"date", "campaign", "impressions", "clicks", "cost", "conversions"}


class DataError(Exception):
    """The input file can't be used."""


def parse_row(row: dict) -> dict:
    return {
        "date": date.fromisoformat(row["date"]),
        "campaign": row["campaign"].strip(),
        "impressions": int(row["impressions"]),
        "clicks": int(row["clicks"]),
        "cost": float(row["cost"]),
        "conversions": float(row["conversions"]),
    }


def load_daily(path: Path) -> list[dict]:
    rows, skipped = [], 0
    with open(path, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        missing = REQUIRED - set(reader.fieldnames or [])
        if missing:
            raise DataError(f"{path.name}: missing columns {sorted(missing)}")
        for line_no, raw in enumerate(reader, start=2):
            try:
                rows.append(parse_row(raw))
            except ValueError as err:
                skipped += 1
                log.warning("%s line %d skipped: %s", path.name, line_no, err)
    log.info("Loaded %d rows from %s, skipped %d", len(rows), path.name, skipped)
    return rows


BROKEN = """date,campaign,impressions,clicks,cost,conversions
2026-10-01,Brand,1000,200,150.5,12
2026-10-02,Brand,1000,200,--,12
2026-13-01,Brand,1000,200,150.5,12
2026-10-04,Brand,lots,200,150.5,12
2026-10-05,Brand,1100,210,160.0,14
"""


def test_real_file_loads():
    rows = load_daily(Path("data/desknest_google_ads_daily.csv"))
    assert len(rows) == 849
    assert isinstance(rows[0]["date"], date)


def test_broken_rows_are_skipped(tmp_path, caplog):
    f = tmp_path / "broken.csv"
    f.write_text(BROKEN, encoding="utf-8")
    rows = load_daily(f)
    assert [r["date"].day for r in rows] == [1, 5]
    assert "line 3 skipped" in caplog.text


def test_missing_column_raises(tmp_path):
    f = tmp_path / "nocost.csv"
    f.write_text("date,campaign,impressions,clicks,conversions\n", encoding="utf-8")
    with pytest.raises(DataError, match="cost"):
        load_daily(f)


if __name__ == "__main__":
    import sys
    Path("output").mkdir(exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)-8s %(message)s",
        handlers=[logging.FileHandler("output/loader.log", encoding="utf-8"), logging.StreamHandler()],
    )
    sys.exit(pytest.main([__file__, "-q"]))
