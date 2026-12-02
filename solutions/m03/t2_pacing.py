# Reference solution for task m03-t2
# Run from the project root:  python solutions/m03/t2_pacing.py

import calendar
import csv
from datetime import date


def pacing(spend_to_date: float, monthly_budget: float, today: date, tolerance: float = 0.1) -> dict:
    days_in_month = calendar.monthrange(today.year, today.month)[1]
    days_passed = today.day - 1
    days_left = days_in_month - days_passed
    expected = monthly_budget * days_passed / days_in_month
    pace = spend_to_date / expected if expected else None
    projected = spend_to_date / days_passed * days_in_month if days_passed else None
    daily_left = max(0.0, (monthly_budget - spend_to_date) / days_left)

    if pace is None:
        status = "on track"
    elif pace > 1 + tolerance:
        status = "over"
    elif pace < 1 - tolerance:
        status = "under"
    else:
        status = "on track"
    return {"days_in_month": days_in_month, "days_passed": days_passed, "expected_spend": expected,
            "pace": pace, "projected_spend": projected, "daily_budget_left": daily_left, "status": status}


def main() -> None:
    today = date(2026, 11, 17)
    print(pacing(20_200, 38_000, today))

    spend = {"Search | Brand": 12_600, "Search | Standing Desks": 21_900, "Search | Office Chairs": 14_800,
             "Search | Competitors": 0, "PMax | All Products": 6_100, "Shopping | Desks": 2_950,
             "Display | Remarketing": 1_700}
    with open("data/desknest_campaign_settings.csv", encoding="utf-8") as f:
        settings = list(csv.DictReader(f))

    print(f"\n{'Campaign':<26}{'budget':>9}{'spent':>9}{'pace':>7}{'projected':>11}{'daily left':>11}  status")
    for row in settings:
        name, budget = row["campaign"], float(row["monthly_budget"])
        p = pacing(spend[name], budget, today)
        pace = f"{p['pace']:.0%}" if p["pace"] is not None else "–"
        print(f"{name:<26}{budget:>9,.0f}{spend[name]:>9,.0f}{pace:>7}"
              f"{p['projected_spend']:>11,.0f}{p['daily_budget_left']:>11,.0f}  {p['status']}")


if __name__ == "__main__":
    main()
