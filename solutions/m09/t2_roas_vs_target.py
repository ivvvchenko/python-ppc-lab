# Reference solution for task m09-t2
# Run from the project root:  python solutions/m09/t2_roas_vs_target.py

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import pandas as pd

BLUE, RED, GREY = "#2d6aa6", "#d64545", "#9aa5b1"


def main() -> None:
    df = pd.read_csv("data/desknest_google_ads_daily.csv", parse_dates=["date"])
    octo = df[df["date"].dt.month == 10].groupby("campaign")[["cost", "conv_value"]].sum()
    octo["roas"] = octo["conv_value"] / octo["cost"]
    t = octo.join(pd.read_csv("data/desknest_campaign_settings.csv").set_index("campaign"))
    t["gap"] = t["roas"] / t["target_roas"] - 1
    t = t.sort_values("gap").reset_index()

    y = range(len(t))
    below = t["roas"] < t["target_roas"]
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.hlines(y, t[["roas", "target_roas"]].min(axis=1), t[["roas", "target_roas"]].max(axis=1), color=GREY, linewidth=2)
    ax.scatter(t["target_roas"], y, marker="|", s=250, color=GREY, zorder=3)
    ax.scatter(t["roas"], y, s=90, color=[RED if b else BLUE for b in below], zorder=4)
    for i, row in t.iterrows():
        is_below = row["roas"] < row["target_roas"]
        ax.text(row["roas"] * (0.92 if is_below else 1.08), i, f"{row['roas']:.1f}x", va="center",
                ha="right" if is_below else "left", fontsize=9, fontweight="bold")
        ax.text(row["target_roas"] * 0.93, i + 0.28, f"target {row['target_roas']:g}x", ha="right", fontsize=8, color=GREY)

    ax.set_xscale("log")
    ax.set_xticks([1, 2, 5, 10, 20])
    ax.xaxis.set_major_formatter(mtick.FuncFormatter(lambda v, _: f"{v:g}x"))
    ax.xaxis.set_minor_formatter(mtick.NullFormatter())
    ax.set_xlim(0.8, 35)
    ax.set_yticks(list(y), t["campaign"])
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.set_title(f"{below.sum()} of {len(t)} campaigns missed their ROAS target in October",
                 loc="left", fontweight="bold")
    fig.tight_layout()
    fig.savefig("output/roas_vs_target.png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(t[["campaign", "roas", "target_roas", "gap"]].round(2).to_string(index=False))


if __name__ == "__main__":
    import os
    os.makedirs("output", exist_ok=True)
    main()
