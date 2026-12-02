# Reference solution for task m03-t4
# Run from the project root:  python solutions/m03/t4_forecast.py

def _check_rate(name: str, value: float) -> None:
    if not 0 <= value <= 1:
        raise ValueError(f"{name} must be between 0 and 1, got {value}")


def forecast(monthly_searches: float, impression_share: float, ctr: float,
             cpc: float, conv_rate: float, aov: float) -> dict:
    """One-month forecast for a keyword group.

    >>> f = forecast(10_000, 0.5, 0.05, 2.0, 0.02, 400)
    >>> f["clicks"], f["cost"], f["conversions"]
    (250.0, 500.0, 5.0)
    >>> round(f["roas"], 2)
    4.0
    """
    for name, rate in [("impression_share", impression_share), ("ctr", ctr), ("conv_rate", conv_rate)]:
        _check_rate(name, rate)
    for name, num in [("monthly_searches", monthly_searches), ("cpc", cpc), ("aov", aov)]:
        if num < 0:
            raise ValueError(f"{name} can't be negative, got {num}")

    impressions = monthly_searches * impression_share
    clicks = impressions * ctr
    cost = clicks * cpc
    conversions = clicks * conv_rate
    revenue = conversions * aov
    return {
        "impressions": impressions, "clicks": clicks, "cost": cost, "conversions": conversions,
        "revenue": revenue,
        "cpa": cost / conversions if conversions else None,
        "roas": revenue / cost if cost else None,
    }


def run_scenarios(base: dict, scenarios: dict[str, dict]) -> dict[str, dict]:
    return {name: forecast(**{**base, **changes}) for name, changes in scenarios.items()}


ROWS = [("impressions", "{:,.0f}"), ("clicks", "{:,.0f}"), ("cost", "${:,.0f}"),
        ("conversions", "{:,.1f}"), ("revenue", "${:,.0f}"), ("cpa", "${:,.2f}"), ("roas", "{:.2f}x")]


def main() -> None:
    base = dict(monthly_searches=40_000, impression_share=0.45, ctr=0.065, cpc=1.90, conv_rate=0.026, aov=495)
    scenarios = {
        "conservative": {"impression_share": 0.35, "cpc": 2.10},
        "base": {},
        "aggressive": {"impression_share": 0.70, "cpc": 2.60, "ctr": 0.07},
    }
    results = run_scenarios(base, scenarios)

    print(f"{'':<13}" + "".join(f"{name:>14}" for name in results))
    for metric, pattern in ROWS:
        cells = "".join(f"{pattern.format(r[metric]) if r[metric] is not None else '–':>14}" for r in results.values())
        print(f"{metric:<13}{cells}")

    try:
        forecast(40_000, 1.4, 0.065, 1.9, 0.026, 495)
    except ValueError as err:
        print(f"\nValidation works: {err}")


if __name__ == "__main__":
    main()
