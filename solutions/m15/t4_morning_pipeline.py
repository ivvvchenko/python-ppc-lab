# Reference solution for task m15-t4
# Run from the project root:  python solutions/m15/t4_morning_pipeline.py

import argparse
import logging
import sqlite3
import sys
import time
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

from notifier import notify

OUT = Path("output")
LOCK, DB, LOG = OUT / "pipeline.lock", OUT / "pipeline.db", OUT / "pipeline.log"
log = logging.getLogger("pipeline")


def step_load(ctx: dict) -> dict:
    con = sqlite3.connect(DB)
    con.execute("""CREATE TABLE IF NOT EXISTS google_daily (date TEXT, campaign TEXT, campaign_type TEXT,
        impressions INTEGER, clicks INTEGER, cost REAL, conversions REAL, conv_value REAL,
        PRIMARY KEY (date, campaign))""")
    df = pd.read_csv("data/desknest_google_ads_daily.csv")
    df = df[df["date"] < ctx["date"].isoformat()]           # data available on the run date
    cols = list(df.columns)
    with con:
        con.executemany(
            f"INSERT INTO google_daily ({','.join(cols)}) VALUES ({','.join('?' * len(cols))}) "
            "ON CONFLICT (date, campaign) DO UPDATE SET " + ", ".join(f"{c}=excluded.{c}" for c in cols[2:]),
            df.values.tolist())
    ctx["rows"] = con.execute("SELECT COUNT(*) FROM google_daily").fetchone()[0]
    con.close()
    return ctx


def step_check(ctx: dict) -> dict:
    day = ctx["date"] - timedelta(days=1)
    df = pd.read_sql("SELECT * FROM google_daily WHERE date >= ? ORDER BY campaign, date",
                     sqlite3.connect(DB), params=((day - timedelta(days=10)).isoformat(),), parse_dates=["date"])
    g = df.groupby("campaign")
    for m in ("conversions", "cost"):
        df[f"{m}_base"] = g[m].transform(lambda s: s.shift(1).rolling(7, min_periods=5).median())
    today = df[df["date"] == pd.Timestamp(day)]
    drops = today[(today["conversions_base"] >= 3) & (today["conversions"] < 0.4 * today["conversions_base"])
                  & (today["cost"] >= 0.7 * today["cost_base"])]
    if len(drops) >= 3:
        ctx["findings"] = [f"TRACKING? {len(drops)} campaigns lost conversions on {day:%d %b} while spend continued"]
    else:
        ctx["findings"] = [f"{r.campaign}: {r.conversions:.1f} conv vs ~{r.conversions_base:.1f} normal"
                           for r in drops.itertuples()]
    return ctx


def step_report(ctx: dict) -> dict:
    if ctx["date"].weekday() != 0 and not ctx["force_report"]:
        ctx["report"] = None
        return ctx
    end = ctx["date"] - timedelta(days=1)
    start = end - timedelta(days=6)
    df = pd.read_sql("SELECT * FROM google_daily WHERE date BETWEEN ? AND ?", sqlite3.connect(DB),
                     params=(start.isoformat(), end.isoformat()))
    t = df.groupby("campaign")[["cost", "conversions", "conv_value"]].sum()
    t["roas"] = t["conv_value"] / t["cost"]
    path = OUT / f"weekly_{start}_{end}.xlsx"
    t.round(2).to_excel(path)
    ctx["report"] = str(path)
    return ctx


def step_notify(ctx: dict) -> dict:
    lines = [f"Morning run {ctx['date']:%a %d %b}: {ctx['rows']} rows in database."]
    lines += ["Findings:", *[f"• {f}" for f in ctx["findings"]]] if ctx["findings"] else ["No anomalies found."]
    if ctx.get("report"):
        lines.append(f"Weekly report: {ctx['report']}")
    ctx["notify"] = notify("\n".join(lines), ["telegram"], subject="DeskNest morning run", dry_run=ctx["dry_run"])
    return ctx


STEPS = [("load", step_load), ("check", step_check), ("report", step_report), ("notify", step_notify)]


def run(ctx: dict) -> int:
    for name, func in STEPS:
        t0 = time.perf_counter()
        log.info("step %s started", name)
        try:
            ctx = func(ctx)
        except Exception as err:
            log.exception("step %s failed", name)
            notify(f"❌ Step '{name}' failed: {type(err).__name__}: {err}", ["telegram"],
                   subject="Pipeline FAILED", dry_run=ctx["dry_run"])
            return 1
        log.info("step %s done in %.2f s", name, time.perf_counter() - t0)
    return 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--date", type=date.fromisoformat, default=date.today())
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--force-report", action="store_true")
    args = p.parse_args(argv)
    OUT.mkdir(exist_ok=True)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
                        handlers=[logging.FileHandler(LOG, encoding="utf-8"), logging.StreamHandler()])
    if LOCK.exists():
        log.error("Another run is in progress (lock file %s). Exiting.", LOCK)
        return 1
    LOCK.write_text(str(time.time()))
    try:
        return run({"date": args.date, "dry_run": args.dry_run, "force_report": args.force_report})
    finally:
        LOCK.unlink(missing_ok=True)


if __name__ == "__main__":
    sys.exit(main())

# Windows Task Scheduler: Program  C:\...\python-ppc-lab\.venv\Scripts\python.exe
#                         Arguments lab\m15\morning_pipeline.py
#                         Start in  C:\...\python-ppc-lab           Trigger: daily 07:00
# cron (macOS/Linux):     0 7 * * * cd ~/python-ppc-lab && .venv/bin/python lab/m15/morning_pipeline.py >> output/cron.log 2>&1
