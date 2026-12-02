# Reference solution for task m13-t4
# Run from the project root:  python solutions/m13/t4_price_monitor.py

import json
import re
import shutil
import sys
from datetime import date
from pathlib import Path

import pandas as pd
from bs4 import BeautifulSoup

HISTORY = Path("output/price_history.csv")
PROMO = re.compile(r"\bcode\s+([A-Z0-9]{4,})", re.IGNORECASE)
COMPETITORS = [
    {"name": "DeskNest Pro (us)", "source": "data/landing_pages/desknest_pro_desk.html", "css": ".price .amount"},
    {"name": "FlexiRise E7", "source": "data/landing_pages/flexirise_e7.html", "css": ".price .amount"},
    {"name": "Elevato One", "source": "data/landing_pages/elevato_one.html", "css": ".price .amount"},
]


def load_html(source: str) -> str:
    if source.startswith("http"):
        import requests
        resp = requests.get(source, timeout=15, headers={"User-Agent": "python-ppc-lab-monitor/1.0"})
        resp.raise_for_status()
        return resp.text
    return Path(source).read_text(encoding="utf-8")


def observe(comp: dict, run_date: str) -> dict:
    row = {"run_date": run_date, "competitor": comp["name"], "price": None, "currency": "",
           "promo": "", "rating": None, "method": "", "error": ""}
    try:
        soup = BeautifulSoup(load_html(comp["source"]), "lxml")
        for tag in soup.select('script[type="application/ld+json"]'):
            data = json.loads(tag.string or "{}")
            if data.get("@type") == "Product":
                row["price"] = float(data["offers"]["price"])
                row["currency"] = data["offers"].get("priceCurrency", "")
                row["rating"] = data.get("aggregateRating", {}).get("ratingValue")
                row["method"] = "json-ld"
        if row["price"] is None:
            el = soup.select_one(comp["css"])
            if el:
                row["price"] = float(re.sub(r"[^\d.]", "", el.get_text()))
                row["method"] = "css"
        promo = PROMO.search(soup.get_text(" ", strip=True))
        row["promo"] = promo.group(1).upper() if promo else ""
        if row["price"] is None:
            row["error"] = "price not found"
    except Exception as err:           # one broken site must not stop the monitor
        row["error"] = f"{type(err).__name__}: {err}"
    return row


def save_run(rows: list[dict], run_date: str) -> pd.DataFrame:
    new = pd.DataFrame(rows)
    if HISTORY.exists():
        old = pd.read_csv(HISTORY, dtype={"run_date": str}, keep_default_na=False)
        old = old[old["run_date"] != run_date]
        hist = pd.concat([old, new], ignore_index=True)
    else:
        hist = new
    HISTORY.parent.mkdir(parents=True, exist_ok=True)
    hist.to_csv(HISTORY, index=False)
    return hist


def changes(hist: pd.DataFrame) -> list[str]:
    ok = hist[hist["error"].fillna("") == ""].copy()
    ok["price"] = pd.to_numeric(ok["price"])
    ok["promo"] = ok["promo"].fillna("").astype(str)
    out = []
    for name, g in ok.sort_values("run_date").groupby("competitor"):
        if len(g) < 2:
            continue
        prev, last = g.iloc[-2], g.iloc[-1]
        if last["price"] != prev["price"]:
            diff = last["price"] - prev["price"]
            out.append(f"{name}: price {prev['price']:.2f} → {last['price']:.2f} ({diff:+.2f}, {diff / prev['price']:+.1%})")
        if last["promo"] != prev["promo"]:
            if not prev["promo"]:
                out.append(f"{name}: new promo code {last['promo']}")
            elif not last["promo"]:
                out.append(f"{name}: promo {prev['promo']} ended")
            else:
                out.append(f"{name}: promo changed {prev['promo']} → {last['promo']}")
    return out or ["No changes."]


def run(competitors: list[dict], run_date: str) -> None:
    rows = [observe(c, run_date) for c in competitors]
    hist = save_run(rows, run_date)
    print(f"\nRun {run_date}:")
    for r in rows:
        print(f"  {r['competitor']:<20} {r['price']} {r['currency']} promo={r['promo'] or '-'} via {r['method'] or r['error']}")
    print("Changes:", *changes(hist), sep="\n  ")


def demo() -> None:
    if HISTORY.exists():
        HISTORY.unlink()
    run(COMPETITORS, "2026-11-01")
    folder = Path("output/demo_pages")
    folder.mkdir(parents=True, exist_ok=True)
    day2 = []
    for c in COMPETITORS:
        target = folder / Path(c["source"]).name
        shutil.copy(c["source"], target)
        day2.append({**c, "source": str(target)})
    flexi = folder / "flexirise_e7.html"
    flexi.write_text(flexi.read_text(encoding="utf-8").replace("499.99", "479.99"), encoding="utf-8")
    elevato = folder / "elevato_one.html"
    elevato.write_text(re.sub(r'<p class="promo">.*?</p>', "", elevato.read_text(encoding="utf-8")), encoding="utf-8")
    run(day2, "2026-11-02")
    run(day2, "2026-11-02")       # same day again: replaces, doesn't duplicate
    print(f"\nHistory rows: {len(pd.read_csv(HISTORY))} (expected 6)")


if __name__ == "__main__":
    if "--demo" in sys.argv:
        demo()
    else:
        run(COMPETITORS, date.today().isoformat())
