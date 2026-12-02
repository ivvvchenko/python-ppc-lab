# Reference solution for task m05-t4
# Run from the project root:  python solutions/m05/t4_rule_engine.py

import csv
from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum

from account import Account, Campaign, Channel


class Severity(Enum):
    INFO = 1
    WARNING = 2
    CRITICAL = 3


@dataclass
class Alert:
    severity: Severity
    campaign: str
    rule: str
    message: str

    def __str__(self) -> str:
        return f"[{self.severity.name:<8}] {self.campaign:<26} {self.rule:<20} {self.message}"


class Rule(ABC):
    @property
    def name(self) -> str:
        return type(self).__name__

    @abstractmethod
    def check(self, c: Campaign) -> Alert | None: ...

    def alert(self, severity: Severity, c: Campaign, message: str) -> Alert:
        return Alert(severity, c.name, self.name, message)


class SpendNoConversions(Rule):
    def __init__(self, min_cost: float):
        self.min_cost = min_cost

    def check(self, c):
        if c.stats.cost >= self.min_cost and c.stats.conversions < 1:
            return self.alert(Severity.CRITICAL, c, f"spent {c.stats.cost:,.2f} with {c.stats.conversions:.1f} conversions")
        return None


class RoasBelowTarget(Rule):
    def __init__(self, targets: dict[str, float], tolerance: float = 0.2):
        self.targets, self.tolerance = targets, tolerance

    def check(self, c):
        target, roas = self.targets.get(c.name), c.stats.roas
        if target is None or roas is None:
            return None
        gap = 1 - roas / target
        if gap > 0.5:
            return self.alert(Severity.CRITICAL, c, f"ROAS {roas:.2f}x vs target {target:.1f}x ({gap:.0%} below)")
        if gap > self.tolerance:
            return self.alert(Severity.WARNING, c, f"ROAS {roas:.2f}x vs target {target:.1f}x ({gap:.0%} below)")
        return None


class HighCpc(Rule):
    def __init__(self, max_cpc: float):
        self.max_cpc = max_cpc

    def check(self, c):
        cpc = c.stats.cpc
        if cpc is not None and cpc > self.max_cpc:
            return self.alert(Severity.WARNING, c, f"CPC {cpc:.2f} above {self.max_cpc:.2f}")
        return None


class LowCtr(Rule):
    def __init__(self, min_ctr: float, channel: Channel):
        self.min_ctr, self.channel = min_ctr, channel

    def check(self, c):
        if c.channel is not self.channel or c.stats.ctr is None:
            return None
        if c.stats.ctr < self.min_ctr:
            return self.alert(Severity.INFO, c, f"CTR {c.stats.ctr:.2%} below {self.min_ctr:.0%}")
        return None


class RuleEngine:
    def __init__(self, rules: list[Rule]):
        self.rules = rules

    def run(self, account: Account) -> list[Alert]:
        alerts = [a for c in account for rule in self.rules if (a := rule.check(c)) is not None]
        return sorted(alerts, key=lambda a: (-a.severity.value, a.campaign))


def load_targets(path: str) -> dict[str, float]:
    with open(path, encoding="utf-8") as f:
        return {r["campaign"]: float(r["target_roas"]) for r in csv.DictReader(f)}


def main() -> None:
    engine = RuleEngine([
        SpendNoConversions(min_cost=500),
        RoasBelowTarget(load_targets("data/desknest_campaign_settings.csv")),
        HighCpc(max_cpc=2.50),
        LowCtr(0.03, Channel.SEARCH),
    ])
    for label, start, end in [("October 2026", "2026-10-01", "2026-10-31"),
                              ("14–16 October", "2026-10-14", "2026-10-16")]:
        account = Account.from_csv("DeskNest", "data/desknest_google_ads_daily.csv", start, end)
        alerts = engine.run(account)
        print(f"\n{label}: {len(alerts)} alert(s)")
        for a in alerts:
            print(" ", a)


if __name__ == "__main__":
    main()
