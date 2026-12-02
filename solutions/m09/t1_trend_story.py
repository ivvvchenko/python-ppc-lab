# Reference solution for task m09-t1
# Run from the project root:  python solutions/m09/t1_trend_story.py

import matplotlib

matplotlib.use("Agg")          # draw to files only (no window) – safe for scripts
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import pandas as pd

BLUE, GREY = "#2d6aa6", "#b8c0c8"
EVENTS = [("2026-09-04", "2026-09-07", "#2e9e5b", "Labor Day sale"),
          ("2026-10-14", "2026-10-16", "#d64545", "Tracking break")]


def main() -> None:
    df = pd.read_csv("data/desknest_google_ads_daily.csv", parse_dates=["date"])
    daily = df.groupby("date")[["cost", "conversions"]].sum()

    fig, axes = plt.subplots(2, 1, figsize=(11, 6.5), sharex=True)
    for ax, col, label in zip(axes, ["cost", "conversions"], ["Cost", "Conversions"]):
        ax.plot(daily.index, daily[col], color=GREY, linewidth=1)
        ax.plot(daily.index, daily[col].rolling(7).mean(), color=BLUE, linewidth=2.5)
        ax.set_ylabel(label)
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", alpha=0.25)
        for start, end, color, _ in EVENTS:
            ax.axvspan(pd.Timestamp(start), pd.Timestamp(end) + pd.Timedelta(hours=23), color=color, alpha=0.13)

    top = axes[0]
    top.yaxis.set_major_formatter(mtick.FuncFormatter(lambda v, _: f"${v / 1000:.0f}k"))
    ymax = top.get_ylim()[1]
    for start, _, color, text in EVENTS:
        top.text(pd.Timestamp(start), ymax * 0.97, f" {text}", color=color, va="top", fontsize=9)

    axes[1].xaxis.set_major_locator(mdates.MonthLocator())
    axes[1].xaxis.set_major_formatter(mdates.DateFormatter("%b"))
    fig.suptitle("Spend grew all summer; conversions followed – until tracking broke on 14 Oct",
                 x=0.01, ha="left", fontsize=13, fontweight="bold")
    fig.tight_layout()
    fig.savefig("output/trend_story.png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    print("Saved output/trend_story.png")


if __name__ == "__main__":
    import os
    os.makedirs("output", exist_ok=True)
    main()
