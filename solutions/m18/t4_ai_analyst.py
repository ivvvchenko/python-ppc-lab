# Reference solution for task m18-t4
# Run from the project root:  python solutions/m18/t4_ai_analyst.py

import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

import llm

NUM = re.compile(r"(?<![\w.])\$?\d[\d,]*(?:\.\d+)?%?")
DATE_NUM = re.compile(r"\b\d{1,2}\s+(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)\w*", re.I)
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
PHONE = re.compile(r"\b\d{3}[\s.-]?\d{3}[\s.-]?\d{4}\b")
SYSTEM = ("You are a senior PPC analyst writing a short weekly update for an e-commerce client. "
          "Plain language, no jargon, no bullet points.")


def facts() -> dict:
    df = pd.read_csv("data/desknest_google_ads_daily.csv", parse_dates=["date"])
    df["week"] = df["date"].dt.to_period("W-SUN").dt.start_time
    days = df.groupby("week")["date"].nunique()
    prev_w, this_w = days[days == 7].index[-2:]

    def totals(w):
        t = df[df["week"] == w][["cost", "conversions", "conv_value"]].sum()
        return {"cost": round(t["cost"]), "conversions": round(t["conversions"]), "revenue": round(t["conv_value"]),
                "roas": round(t["conv_value"] / t["cost"], 2), "cpa": round(t["cost"] / t["conversions"], 2)}

    now, before = totals(this_w), totals(prev_w)
    change = {k: round((now[k] / before[k] - 1) * 100, 1) for k in now}
    camp = df[df["week"].isin([prev_w, this_w])].pivot_table(index="campaign", columns="week",
                                                              values="conversions", aggfunc="sum")
    camp["change"] = camp[this_w] - camp[prev_w]
    movers = [{"campaign": c, "conversions_change": round(v)} for c, v in
              camp["change"].abs().sort_values(ascending=False).head(3).items()]
    for m in movers:
        m["conversions_change"] = round(camp.loc[m["campaign"], "change"])
    return {"week": f"{this_w:%d %b} – {this_w + pd.Timedelta(days=6):%d %b %Y}",
            "previous_week": f"{prev_w:%d %b}", "this_week": now, "previous": before,
            "change_percent": change, "top_movers": movers,
            "note": "The previous week contained a conversion tracking outage on 14–16 Oct."}


def allowed_numbers(f: dict) -> set[float]:
    out = set()

    def walk(x):
        if isinstance(x, dict):
            for v in x.values():
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
        elif isinstance(x, (int, float)):
            out.update({float(x), abs(float(x)), round(abs(float(x)) / 100, 4)})
        elif isinstance(x, str):
            for n in NUM.findall(x):
                out.add(float(n.strip("$%").replace(",", "")))
    walk(f)
    return out


def check_text(text: str, allowed: set[float]) -> list[str]:
    problems = []
    if EMAIL.search(text) or PHONE.search(text):
        problems.append("contains personal contact data")
    clean = DATE_NUM.sub("", text)
    for raw in NUM.findall(clean):
        value = float(raw.strip("$%").replace(",", ""))
        if 2000 <= value <= 2100 and raw.isdigit():
            continue                                         # a year
        if not any(np.isclose(value, a, rtol=0.005, atol=0.01) for a in allowed):
            problems.append(f"number {raw} is not in the facts")
    return problems


def fake_responder(prompt: str) -> str:
    f = json.loads(prompt.split("<facts>", 1)[1].split("</facts>", 1)[0])
    wrong = "<fix>" not in prompt
    n, c = f["this_week"], f["change_percent"]
    roas = 9.99 if wrong else n["roas"]                     # deliberate mistake in the first draft
    return (f"Last week ({f['week']}) brought {n['conversions']:,} conversions and ${n['revenue']:,} in revenue "
            f"from ${n['cost']:,} of spend, a ROAS of {roas}. Conversions changed by {c['conversions']}% "
            f"compared with the week of {f['previous_week']}, mostly because tracking was broken for three days "
            f"that week. Cost per conversion is now ${n['cpa']}. The biggest mover was "
            f"{f['top_movers'][0]['campaign']} with {f['top_movers'][0]['conversions_change']:+} conversions.")


def main() -> None:
    provider = "fake" if "--fake" in sys.argv else None
    if provider:
        llm.FAKE_RESPONDER = fake_responder
    f = facts()
    allowed = allowed_numbers(f)
    prompt = (f"<facts>{json.dumps(f)}</facts>\nWrite 4–6 sentences for the client. Start with the most "
              "important change. Use ONLY numbers that appear in the facts, formatted as they appear.")
    text = llm.ask(prompt, system=SYSTEM, provider=provider).text
    for round_no in (1, 2):
        problems = check_text(text, allowed)
        if not problems:
            break
        print(f"Guardrail round {round_no}: {problems}")
        text = llm.ask(prompt + f"\n<draft>{text}</draft>\n<fix>Problems: {'; '.join(problems)}. "
                       "Rewrite the draft fixing only these problems.</fix>", system=SYSTEM, provider=provider).text
    problems = check_text(text, allowed)
    header = "" if not problems else f"**NEEDS REVIEW:** {'; '.join(problems)}\n\n"
    facts_md = "\n".join(f"| {k} | {f['this_week'][k]:,} | {f['previous'][k]:,} | {f['change_percent'][k]:+}% |"
                         for k in f["this_week"])
    Path("output").mkdir(exist_ok=True)
    Path("output/weekly_commentary.md").write_text(
        f"{header}{text}\n\n---\n\n| metric | this week | previous | change |\n|---|---|---|---|\n{facts_md}\n",
        encoding="utf-8")
    print(f"\n{header}{text}")


if __name__ == "__main__":
    main()
