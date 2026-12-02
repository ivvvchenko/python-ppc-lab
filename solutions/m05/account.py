# Reference solution for task m05-t2
# Run from the project root:  python solutions/m05/t2_account.py

import csv
from collections import defaultdict
from dataclasses import dataclass, field
from enum import Enum

from stats import Stats


class Channel(Enum):
    SEARCH = "Search"
    PMAX = "Performance Max"
    SHOPPING = "Shopping"
    DISPLAY = "Display"


@dataclass
class Campaign:
    name: str
    channel: Channel
    stats: Stats


@dataclass
class Account:
    name: str
    campaigns: list[Campaign] = field(default_factory=list)

    @classmethod
    def from_csv(cls, name: str, path: str, start: str, end: str) -> "Account":
        stats: dict[str, Stats] = defaultdict(Stats)
        channels: dict[str, Channel] = {}
        with open(path, encoding="utf-8") as f:
            for row in csv.DictReader(f):
                if start <= row["date"] <= end:
                    stats[row["campaign"]] += Stats.from_row(row)
                    channels[row["campaign"]] = Channel(row["campaign_type"])
        return cls(name, [Campaign(n, channels[n], s) for n, s in stats.items()])

    def __len__(self) -> int:
        return len(self.campaigns)

    def __iter__(self):
        return iter(self.campaigns)

    def total(self) -> Stats:
        return sum((c.stats for c in self.campaigns), Stats())

    def by_channel(self) -> dict[Channel, Stats]:
        out: dict[Channel, Stats] = defaultdict(Stats)
        for c in self.campaigns:
            out[c.channel] += c.stats
        return dict(out)

    def top(self, n: int, key: str) -> list[Campaign]:
        def sort_key(c: Campaign):
            value = getattr(c.stats, key)
            return (value is None, -(value or 0))
        return sorted(self.campaigns, key=sort_key)[:n]


def main() -> None:
    acc = Account.from_csv("DeskNest", "data/desknest_google_ads_daily.csv", "2026-10-01", "2026-10-31")
    print(f"{acc.name}: {len(acc)} campaigns · {acc.total()}\n")
    for channel, s in sorted(acc.by_channel().items(), key=lambda kv: kv[1].cost, reverse=True):
        print(f"{channel.value:<17}{s}")
    print("\nTop 3 by ROAS:")
    for c in acc.top(3, "roas"):
        print(f"  {c.name:<26}{c.stats.roas:.1f}x")


if __name__ == "__main__":
    main()
