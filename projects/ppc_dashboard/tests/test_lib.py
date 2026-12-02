"""Run from this folder:  python -m pytest -q"""
import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import dashboard_lib as lib  # noqa: E402

DATA = Path(__file__).resolve().parents[3] / "data"


@pytest.fixture(scope="module")
def df():
    return lib.load_daily(DATA / "desknest_google_ads_daily.csv")


def test_load_and_october_totals(df):
    octo = lib.filter_df(df, "2026-10-01", "2026-10-31")
    assert round(lib.kpis(octo)["Cost"], 2) == 118973.37


def test_previous_period_has_same_length(df):
    prev = lib.previous_period(df, "2026-10-01", "2026-10-31")
    assert prev["date"].min() == pd.Timestamp("2026-08-31") and prev["date"].max() == pd.Timestamp("2026-09-30")


def test_missing_columns_message(tmp_path):
    f = tmp_path / "bad.csv"
    f.write_text("date,campaign,cost\n2026-10-01,A,1\n")
    with pytest.raises(ValueError, match="missing"):
        lib.load_daily(f)


def test_delta_handles_zero():
    assert lib.delta(10, 0) is None and lib.delta(12, 10) == pytest.approx(0.2)


def test_triage_never_negates_revenue():
    t = lib.triage(pd.read_csv(DATA / "desknest_search_terms.csv"))
    assert t.loc[t["action"] == "negative", "conv_value"].sum() == 0


def test_excel_bytes():
    assert lib.to_excel_bytes({"A": pd.DataFrame({"x": [1]})})[:2] == b"PK"   # xlsx files are zip archives
