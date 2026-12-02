# Reference solution for task m04-t2
# Run from the project root:  python solutions/m04/t2_test_metrics.py

from datetime import date

import pytest

from ppc_metrics import aov, conv_rate, cpa, cpc, ctr, fmt, roas, safe_div


def pacing(spend_to_date: float, monthly_budget: float, today: date, tolerance: float = 0.1) -> dict:
    import calendar
    days_in_month = calendar.monthrange(today.year, today.month)[1]
    days_passed = today.day - 1
    days_left = days_in_month - days_passed
    expected = monthly_budget * days_passed / days_in_month
    pace = spend_to_date / expected if expected else None
    daily_left = max(0.0, (monthly_budget - spend_to_date) / days_left)
    if pace is None or abs(pace - 1) <= tolerance:
        status = "on track"
    else:
        status = "over" if pace > 1 else "under"
    return {"days_in_month": days_in_month, "pace": pace, "daily_budget_left": daily_left, "status": status}


def test_ctr():
    assert ctr(50, 1000) == pytest.approx(0.05)


def test_cpc():
    assert cpc(120, 60) == pytest.approx(2.0)


def test_conv_rate():
    assert conv_rate(3, 150) == pytest.approx(0.02)


def test_cpa():
    assert cpa(1200, 48) == pytest.approx(25.0)


def test_roas():
    assert roas(5000, 1000) == pytest.approx(5.0)


def test_aov():
    assert aov(990, 2) == pytest.approx(495.0)


@pytest.mark.parametrize("func, args", [
    (safe_div, (1, 0)), (ctr, (5, 0)), (cpc, (10, 0)), (conv_rate, (1, 0)),
    (cpa, (100, 0)), (roas, (100, 0)), (aov, (100, 0)),
])
def test_zero_denominator_returns_none(func, args):
    assert func(*args) is None


@pytest.mark.parametrize("value, kind, expected", [
    (1234.5, "money", "1,234.50"), (0.0457, "pct", "4.57%"), (5.23, "x", "5.2x"), (None, "money", "–"),
])
def test_fmt(value, kind, expected):
    assert fmt(value, kind) == expected


def test_pacing_first_day_has_no_pace():
    p = pacing(0, 3000, date(2026, 11, 1))
    assert p["pace"] is None and p["status"] == "on track"
    assert p["daily_budget_left"] == pytest.approx(100.0)


def test_pacing_last_day():
    p = pacing(2900, 3100, date(2026, 10, 31))
    assert p["daily_budget_left"] == pytest.approx(200.0)


def test_pacing_leap_february():
    assert pacing(0, 2900, date(2028, 2, 10))["days_in_month"] == 29


def test_pacing_overspent_never_negative():
    p = pacing(5000, 3000, date(2026, 11, 20))
    assert p["daily_budget_left"] == 0
    assert p["status"] == "over"


if __name__ == "__main__":
    import sys
    sys.exit(pytest.main([__file__, "-q"]))
