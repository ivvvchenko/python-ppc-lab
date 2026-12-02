# Reference solution for task m05-t1
# Run from the project root:  python solutions/m05/t1_stats.py

import csv
from dataclasses import dataclass


def _f(value: float | None, pattern: str) -> str:
    return "–" if value is None else pattern.format(value)


def _div(a: float, b: float) -> float | None:
    return a / b if b else None


@dataclass
class Stats:
    impressions: int = 0
    clicks: int = 0
    cost: float = 0.0
    conversions: float = 0.0
    conv_value: float = 0.0

    @classmethod
    def from_row(cls, row: dict) -> "Stats":
        return cls(int(row["impressions"]), int(row["clicks"]), float(row["cost"]),
                   float(row["conversions"]), float(row["conv_value"]))

    def __add__(self, other: "Stats") -> "Stats":
        return Stats(self.impressions + other.impressions, self.clicks + other.clicks,
                     self.cost + other.cost, self.conversions + other.conversions,
                     self.conv_value + other.conv_value)

    @property
    def ctr(self) -> float | None:
        return _div(self.clicks, self.impressions)

    @property
    def cpc(self) -> float | None:
        return _div(self.cost, self.clicks)

    @property
    def conv_rate(self) -> float | None:
        return _div(self.conversions, self.clicks)

    @property
    def cpa(self) -> float | None:
        return _div(self.cost, self.conversions)

    @property
    def roas(self) -> float | None:
        return _div(self.conv_value, self.cost)

    def __str__(self) -> str:
        return (f"cost {self.cost:,.2f} · conv {self.conversions:,.0f} · "
                f"CPA {_f(self.cpa, '{:,.2f}')} · ROAS {_f(self.roas, '{:.1f}x')}")


def main() -> None:
    with open("data/desknest_google_ads_daily.csv", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    october_brand = (Stats.from_row(r) for r in rows
                     if r["campaign"] == "Search | Brand" and r["date"].startswith("2026-10"))
    total = sum(october_brand, Stats())
    print("Search | Brand, October:", total)
    print(f"CTR {total.ctr:.2%}")


if __name__ == "__main__":
    main()
