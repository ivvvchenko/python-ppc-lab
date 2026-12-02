# Reference solution for task m18-t5
# Run from the project root:  python solutions/m18/t5_data_assistant.py

import json
import logging
import os

import pandas as pd
from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()
log = logging.getLogger("assistant")
MODEL = os.getenv("LLM_MODEL", "claude-sonnet-5-5")
DF = pd.read_csv("data/desknest_google_ads_daily.csv", parse_dates=["date"])
SYSTEM = ("You answer questions about DeskNest's Google Ads performance. Data covers 2026-07-01 to 2026-10-31. "
          "Always use the tools for numbers – never guess. If a tool returns an error, fix the arguments or "
          "explain what's missing. Answer in 2–5 sentences.")


def list_campaigns() -> dict:
    return {"campaigns": sorted(DF["campaign"].unique())}


def get_campaign_stats(campaign: str, start: str, end: str) -> dict:
    if campaign not in set(DF["campaign"]):
        return {"error": f"unknown campaign {campaign!r}; call list_campaigns"}
    try:
        part = DF[(DF["campaign"] == campaign) & DF["date"].between(start, end)]
    except (TypeError, ValueError):
        return {"error": "dates must be YYYY-MM-DD"}
    t = part[["cost", "conversions", "conv_value", "clicks"]].sum()
    return {"campaign": campaign, "start": start, "end": end, "days": int(part["date"].nunique()),
            "cost": round(t["cost"], 2), "clicks": int(t["clicks"]), "conversions": round(t["conversions"], 1),
            "revenue": round(t["conv_value"], 2), "roas": round(t["conv_value"] / t["cost"], 2) if t["cost"] else None}


def compare_periods(campaign: str, start1: str, end1: str, start2: str, end2: str) -> dict:
    a, b = get_campaign_stats(campaign, start1, end1), get_campaign_stats(campaign, start2, end2)
    if "error" in a or "error" in b:
        return a if "error" in a else b
    return {"period_1": a, "period_2": b,
            "change_percent": {k: round((b[k] / a[k] - 1) * 100, 1) for k in ("cost", "clicks", "conversions", "revenue")
                               if a[k]}}


FUNCTIONS = {"list_campaigns": list_campaigns, "get_campaign_stats": get_campaign_stats,
             "compare_periods": compare_periods}
DATE = {"type": "string", "description": "YYYY-MM-DD"}
TOOLS = [
    {"name": "list_campaigns", "description": "List all campaign names exactly as they appear in the data.",
     "input_schema": {"type": "object", "properties": {}}},
    {"name": "get_campaign_stats",
     "description": "Cost, clicks, conversions, revenue and ROAS for one campaign between two dates (inclusive).",
     "input_schema": {"type": "object", "properties": {"campaign": {"type": "string"}, "start": DATE, "end": DATE},
                      "required": ["campaign", "start", "end"]}},
    {"name": "compare_periods",
     "description": "Compare one campaign between period 1 and period 2, with % changes. Use for week-over-week.",
     "input_schema": {"type": "object", "properties": {"campaign": {"type": "string"}, "start1": DATE, "end1": DATE,
                                                       "start2": DATE, "end2": DATE},
                      "required": ["campaign", "start1", "end1", "start2", "end2"]}},
]


def answer(client: Anthropic, question: str, max_calls: int = 8) -> str:
    messages = [{"role": "user", "content": question}]
    calls = 0
    while True:
        resp = client.messages.create(model=MODEL, max_tokens=2000, system=SYSTEM, tools=TOOLS, messages=messages)
        if resp.stop_reason != "tool_use":
            return "".join(b.text for b in resp.content if b.type == "text")
        messages.append({"role": "assistant", "content": resp.content})
        results = []
        for block in resp.content:
            if block.type != "tool_use":
                continue
            calls += 1
            output = FUNCTIONS[block.name](**block.input) if calls <= max_calls else {"error": "tool call limit reached"}
            log.info("tool %s(%s) → %d chars", block.name, block.input, len(json.dumps(output)))
            results.append({"type": "tool_result", "tool_use_id": block.id, "content": json.dumps(output)})
        messages.append({"role": "user", "content": results})


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="  · %(message)s")
    client = Anthropic(max_retries=5)
    while (q := input("\nAsk (or 'exit'): ").strip()).lower() != "exit":
        if q:
            print(answer(client, q))


if __name__ == "__main__":
    main()
