# Reference solution for task m09-t4
# Run from the project root:  python solutions/m09/t4_onepager.py

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import pandas as pd

BLUE, GREY, GREEN, RED = "#2d6aa6", "#c5ccd4", "#2e9e5b", "#d64545"
SUMS = ["cost", "conversions", "conv_value"]


def period(df, start, end):
    return df[df["date"].between(start, end)]


def kpis(part: pd.DataFrame) -> dict:
    t = part[SUMS].sum()
    return {"Cost": t["cost"], "Conversions": t["conversions"], "Revenue": t["conv_value"],
            "ROAS": t["conv_value"] / t["cost"], "CPA": t["cost"] / t["conversions"]}


def draw_kpis(ax, now: dict, before: dict) -> None:
    ax.axis("off")
    fmt = {"Cost": "${:,.0f}", "Conversions": "{:,.0f}", "Revenue": "${:,.0f}", "ROAS": "{:.2f}x", "CPA": "${:,.2f}"}
    for i, (name, value) in enumerate(now.items()):
        x = 0.1 + i * 0.2
        change = value / before[name] - 1
        good = change < 0 if name == "CPA" else change > 0
        color = "#555" if name == "Cost" else (GREEN if good else RED)     # spend is neither good nor bad
        ax.text(x, 0.75, name, ha="center", fontsize=10, color="#555", transform=ax.transAxes)
        ax.text(x, 0.38, fmt[name].format(value), ha="center", fontsize=18, fontweight="bold", transform=ax.transAxes)
        ax.text(x, 0.08, f"{change:+.1%} vs prev.", ha="center", fontsize=9, color=color, transform=ax.transAxes)


def draw_weekly(ax, part: pd.DataFrame) -> None:
    w = part.assign(week=part["date"].dt.to_period("W-SUN").dt.start_time).groupby("week")[SUMS].sum()
    ax.bar(w.index, w["cost"], width=5, color=GREY)
    ax.set_xticks(w.index, [f"wk {d:%d %b}" for d in w.index])
    ax.yaxis.set_major_formatter(mtick.FuncFormatter(lambda v, _: f"${v / 1000:.0f}k"))
    ax2 = ax.twinx()
    ax2.plot(w.index, w["conv_value"] / w["cost"], color=BLUE, marker="o", linewidth=2)
    ax2.yaxis.set_major_formatter(mtick.FuncFormatter(lambda v, _: f"{v:.0f}x"))
    ax2.set_ylim(bottom=0)
    ax.set_title("Weekly cost (bars) and ROAS (line)", loc="left", fontsize=10, fontweight="bold")
    for a in (ax, ax2):
        a.spines[["top"]].set_visible(False)


def draw_channels(ax, part: pd.DataFrame) -> None:
    c = part.groupby("campaign_type")["cost"].sum().sort_values()
    bars = ax.barh(c.index, c.values, color=[BLUE if v == c.max() else GREY for v in c.values])
    ax.bar_label(bars, labels=[f"${v:,.0f}" for v in c.values], padding=3, fontsize=8)
    ax.xaxis.set_visible(False)
    ax.spines[["top", "right", "bottom"]].set_visible(False)
    ax.set_title("Cost by channel", loc="left", fontsize=10, fontweight="bold")


def draw_table(ax, part: pd.DataFrame, settings: pd.DataFrame) -> None:
    t = part.groupby("campaign")[["cost", "conv_value"]].sum()
    t["roas"] = t["conv_value"] / t["cost"]
    t = t.join(settings.set_index("campaign")["target_roas"]).sort_values("cost", ascending=False)
    rows = [[name.replace("Search | ", "S | "), f"${r.cost:,.0f}", f"{r.roas:.1f}x", f"{r.target_roas:g}x",
             "below" if r.roas < r.target_roas else "ok"] for name, r in t.iterrows()]
    ax.axis("off")
    table = ax.table(cellText=rows, colLabels=["Campaign", "Cost", "ROAS", "Target", "Status"],
                     loc="upper center", cellLoc="left", colWidths=[0.40, 0.17, 0.13, 0.14, 0.16])
    table.auto_set_font_size(False)
    table.set_fontsize(8)
    table.scale(1, 1.4)
    for (r, c), cell in table.get_celld().items():
        cell.set_edgecolor("#e3e7eb")
        if r > 0 and c == 4 and rows[r - 1][4] == "below":
            cell.get_text().set_color(RED)
    ax.set_title("Campaigns vs target ROAS", loc="left", fontsize=10, fontweight="bold")


def build_onepager(df, settings, start: str, end: str, path_stem: str) -> None:
    s, e = pd.Timestamp(start), pd.Timestamp(end)
    days = (e - s).days + 1
    prev = period(df, s - pd.Timedelta(days=days), s - pd.Timedelta(days=1))
    part = period(df, s, e)

    fig, axd = plt.subplot_mosaic([["kpi", "kpi"], ["weekly", "weekly"], ["channels", "table"]],
                                  figsize=(11.7, 8.3), height_ratios=[0.6, 1.4, 1.4])
    draw_kpis(axd["kpi"], kpis(part), kpis(prev))
    draw_weekly(axd["weekly"], part)
    draw_channels(axd["channels"], part)
    draw_table(axd["table"], part, settings)
    fig.suptitle(f"DeskNest · Google Ads · {s:%d %b} – {e:%d %b %Y}", x=0.02, ha="left",
                 fontsize=15, fontweight="bold")
    fig.tight_layout()
    for ext in ("pdf", "png"):
        fig.savefig(f"{path_stem}_{s:%Y-%m-%d}_{e:%Y-%m-%d}.{ext}", dpi=150, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    df = pd.read_csv("data/desknest_google_ads_daily.csv", parse_dates=["date"])
    settings = pd.read_csv("data/desknest_campaign_settings.csv")
    for start, end in [("2026-09-01", "2026-09-30"), ("2026-10-01", "2026-10-31")]:
        build_onepager(df, settings, start, end, "output/onepager")
        print("Report written for", start, "–", end)


if __name__ == "__main__":
    import os
    os.makedirs("output", exist_ok=True)
    main()
