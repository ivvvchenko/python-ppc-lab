# Reference solution for task m09-t5
# Run from the project root:  python solutions/m09/t5_plotly_explorer.py

from pathlib import Path

import pandas as pd
import plotly.express as px


def main() -> None:
    df = pd.read_csv("data/desknest_google_ads_daily.csv", parse_dates=["date"])
    df["week"] = df["date"].dt.to_period("W-SUN").dt.start_time
    full = df.groupby("week")["date"].nunique()
    df = df[df["week"].isin(full[full == 7].index)]

    weekly = df.groupby(["week", "campaign"], as_index=False)[["cost", "conversions", "conv_value"]].sum()
    weekly["roas"] = weekly["conv_value"] / weekly["cost"]
    fig1 = px.line(weekly, x="week", y="roas", color="campaign", markers=True,
                   title="Weekly ROAS by campaign",
                   hover_data={"cost": ":,.0f", "conversions": ":,.1f", "roas": ":.2f"})
    fig1.update_xaxes(rangeslider_visible=True, title="")
    fig1.update_layout(hovermode="x unified", legend_title_text="", yaxis_title="ROAS")

    octo = (df[df["date"].dt.month == 10].groupby(["campaign", "campaign_type"], as_index=False)["cost"].sum()
              .sort_values("cost"))
    fig2 = px.bar(octo, x="cost", y="campaign", color="campaign_type", orientation="h",
                  title="October cost by campaign", text_auto=",.0f")
    fig2.update_layout(legend_title_text="", xaxis_title="Cost (USD)", yaxis_title="")

    html = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><title>DeskNest campaign explorer</title>
<style>body{{font-family:system-ui,sans-serif;max-width:1100px;margin:24px auto;padding:0 16px}}</style></head>
<body><h1>DeskNest campaign explorer</h1>
{fig1.to_html(full_html=False, include_plotlyjs=True)}
{fig2.to_html(full_html=False, include_plotlyjs=False)}
</body></html>"""
    out = Path("output/campaign_explorer.html")
    out.write_text(html, encoding="utf-8")
    print("Open", out.resolve())


if __name__ == "__main__":
    main()
