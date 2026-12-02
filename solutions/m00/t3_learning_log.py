# Reference solution for task m00-t3
# Run from the project root:  python solutions/m00/t3_learning_log.py

from datetime import date, timedelta
from pathlib import Path

LOG = Path("learning_log.md")


def add_entry(text: str) -> None:
    with LOG.open("a", encoding="utf-8") as f:
        f.write(f"{date.today().isoformat()} | {text.strip()}\n")


def read_dates() -> set[date]:
    if not LOG.exists():
        return set()
    dates = set()
    for line in LOG.read_text(encoding="utf-8").splitlines():
        if len(line) >= 10:
            try:
                dates.add(date.fromisoformat(line[:10]))
            except ValueError:
                pass  # ignore lines that don't start with a date
    return dates


def current_streak(dates: set[date], today: date | None = None) -> int:
    day = today or date.today()
    streak = 0
    while day in dates:
        streak += 1
        day -= timedelta(days=1)
    return streak


def main() -> None:
    text = input("What did you learn today? ")
    if text.strip():
        add_entry(text)
    streak = current_streak(read_dates())
    print(f"Streak: {streak} day(s) in a row. Keep going!")


if __name__ == "__main__":
    main()
