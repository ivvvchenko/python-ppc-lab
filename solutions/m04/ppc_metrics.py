# Reference solution for task m03-t1
# Run from the project root:  python solutions/m03/t1_ppc_metrics.py

"""PPC metric helpers. Every metric returns None when it is not defined."""


def safe_div(a: float, b: float) -> float | None:
    """Return a / b, or None when b is 0."""
    return None if b == 0 else a / b


def ctr(clicks: float, impressions: float) -> float | None:
    """Click-through rate as a fraction (0.05 = 5%)."""
    return safe_div(clicks, impressions)


def cpc(cost: float, clicks: float) -> float | None:
    """Average cost per click."""
    return safe_div(cost, clicks)


def conv_rate(conversions: float, clicks: float) -> float | None:
    """Conversions per click as a fraction."""
    return safe_div(conversions, clicks)


def cpa(cost: float, conversions: float) -> float | None:
    """Cost per conversion."""
    return safe_div(cost, conversions)


def roas(conv_value: float, cost: float) -> float | None:
    """Conversion value / cost as a ratio (5.0 = 500%)."""
    return safe_div(conv_value, cost)


def aov(conv_value: float, conversions: float) -> float | None:
    """Average order value."""
    return safe_div(conv_value, conversions)


FORMATS = {"money": "{:,.2f}", "pct": "{:.2%}", "x": "{:.1f}x", "int": "{:,.0f}"}


def fmt(value: float | None, kind: str) -> str:
    """Format a metric for reports; None becomes an en dash."""
    if value is None:
        return "–"
    return FORMATS[kind].format(value)


if __name__ == "__main__":
    imp, clicks, cost, conv, value = 88_488, 22_028, 24_158.42, 1_272.95, 530_964.68
    print(
        f"CTR {fmt(ctr(clicks, imp), 'pct')} · CPC {fmt(cpc(cost, clicks), 'money')} · "
        f"CR {fmt(conv_rate(conv, clicks), 'pct')} · CPA {fmt(cpa(cost, conv), 'money')} · "
        f"ROAS {fmt(roas(value, cost), 'x')} · AOV {fmt(aov(value, conv), 'money')}"
    )
    print("CPA with no conversions:", fmt(cpa(100, 0), "money"))
