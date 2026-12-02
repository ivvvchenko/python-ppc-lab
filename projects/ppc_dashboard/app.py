"""PPC dashboard – reference project for Module 17.

Run from this folder:   streamlit run app.py
"""
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

import dashboard_lib as lib

DATA = Path(__file__).resolve().parents[2] / "data"     # the practice pack's data folder
st.set_page_config(page_title="DeskNest PPC dashboard", layout="wide")


# ---------------------------------------------------------------- password gate
def check_password() -> bool:
    """Ask for a password if one is configured in .streamlit/secrets.toml (key: password)."""
    try:
        expected = st.secrets.get("password")
    except Exception:          # no secrets file at all → open access (fine for local use)
        expected = None
    if not expected or st.session_state.get("auth_ok"):
        return True
    with st.form("login"):
        pwd = st.text_input("Password", type="password")
        if st.form_submit_button("Enter"):
            st.session_state["auth_ok"] = pwd == expected
            if not st.session_state["auth_ok"]:
                st.error("Wrong password")
            st.rerun()
    return False


if not check_password():
    st.stop()


# ---------------------------------------------------------------- data
@st.cache_data(show_spinner="Loading data…")
def load_sample() -> pd.DataFrame:
    return lib.load_daily(DATA / "desknest_google_ads_daily.csv")


@st.cache_data
def load_terms() -> pd.DataFrame:
    return pd.read_csv(DATA / "desknest_search_terms.csv")


st.sidebar.title("DeskNest PPC")
uploaded = st.sidebar.file_uploader("Upload your own daily CSV (optional)", type=["csv"])
try:
    df = lib.load_daily(uploaded) if uploaded else load_sample()
except ValueError as err:
    st.error(f"Can't use this file: {err}")
    st.stop()

min_d, max_d = df["date"].min().date(), df["date"].max().date()
default_start = max(min_d, max_d.replace(day=1))
period = st.sidebar.date_input("Period", value=(default_start, max_d), min_value=min_d, max_value=max_d)
if not isinstance(period, tuple) or len(period) != 2:
    st.info("Pick a start and an end date.")
    st.stop()
start, end = period
types = st.sidebar.multiselect("Campaign types", sorted(df["campaign_type"].unique()))

now = lib.filter_df(df, start, end, types)
before = lib.previous_period(df, start, end, types)
if now.empty:
    st.warning("No data for this selection.")
    st.stop()

st.title("DeskNest · Google Ads")
st.caption(f"{start:%d %b %Y} – {end:%d %b %Y} · compared with the previous {(end - start).days + 1} days"
           + (" · sample data" if not uploaded else f" · {uploaded.name}"))

tab_overview, tab_campaigns, tab_terms = st.tabs(["Overview", "Campaigns", "Search terms"])

with tab_overview:
    k_now, k_before = lib.kpis(now), lib.kpis(before)
    fmt = {"Cost": "${:,.0f}", "Conversions": "{:,.0f}", "Revenue": "${:,.0f}", "ROAS": "{:.2f}x", "CPA": "${:,.2f}"}
    for col, (name, value) in zip(st.columns(5), k_now.items()):
        d = lib.delta(value, k_before[name])
        col.metric(name, fmt[name].format(value), f"{d:+.1%}" if d is not None else None,
                   delta_color="inverse" if name == "CPA" else ("off" if name == "Cost" else "normal"))
    daily = lib.daily_series(now)
    left, right = st.columns(2)
    left.plotly_chart(px.line(daily, x="date", y=["cost", "cost_7d"], title="Daily cost and 7-day average"))
    right.plotly_chart(px.line(daily, x="date", y=["conversions", "conv_7d"], title="Daily conversions"))

with tab_campaigns:
    table = lib.by_campaign(now)
    st.dataframe(
        table.style.format({"cost": "${:,.0f}", "conv_value": "${:,.0f}", "ctr": "{:.2%}", "cpc": "${:.2f}",
                            "cpa": "${:.2f}", "roas": "{:.2f}x", "impressions": "{:,.0f}", "clicks": "{:,.0f}",
                            "conversions": "{:,.1f}"}, na_rep="–")
             .background_gradient(subset=["roas"], cmap="RdYlGn"),
        hide_index=True,
    )
    st.download_button("Download as Excel", lib.to_excel_bytes({"Campaigns": table}),
                       file_name=f"campaigns_{start}_{end}.xlsx",
                       mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

with tab_terms:
    st.write("October search terms (sample data). Move the sliders to change the triage rules.")
    c1, c2, c3 = st.columns(3)
    min_cost = c1.slider("Negative: minimum cost with 0 conversions", 10, 100, 30, step=5)
    promote_conv = c2.slider("Promote: minimum conversions", 1, 5, 2)
    promote_roas = c3.slider("Promote: minimum ROAS", 1.0, 10.0, 4.0, step=0.5)
    t = lib.triage(load_terms(), min_cost, promote_conv, promote_roas)
    summary = t.groupby("action", as_index=False).agg(terms=("search_term", "count"), cost=("cost", "sum"),
                                                      conv_value=("conv_value", "sum"))
    st.dataframe(summary, hide_index=True)
    action = st.radio("Show", ["negative", "promote", "brand", "ok"], horizontal=True)
    st.dataframe(t[t["action"] == action][["search_term", "campaign", "cost", "conversions", "conv_value", "roas"]]
                 .sort_values("cost", ascending=False), hide_index=True)
