# Reference solution for task m18-t3
# Run from the project root:  python solutions/m18/t3_rsa_generator.py

import json
import re
import sys
from pathlib import Path

import pandas as pd

import llm

BRIEF = json.loads(Path("data/rsa_brief.json").read_text(encoding="utf-8"))
CAPS = re.compile(r"\b[A-Z]{4,}\b")
SYSTEM = "You write Google Ads Responsive Search Ads. You follow character limits exactly. Return only JSON."


def first_prompt() -> str:
    return (f"<brief>\n{json.dumps(BRIEF, indent=2)}\n</brief>\n\n"
            "Write 15 headlines (max 30 characters each) and 4 descriptions (max 90 characters each). "
            "No exclamation marks in headlines. Never use the banned words. At least 3 headlines must mention "
            "the offer or the price. All headlines must be different.\n"
            'Return JSON: {"headlines": ["..."], "descriptions": ["..."]}')


def check(ad: dict) -> list[tuple[str, int, str, str]]:
    problems, banned = [], [w.lower() for w in BRIEF["banned_words"]]
    for kind, limit in (("headlines", 30), ("descriptions", 90)):
        seen = set()
        for i, text in enumerate(ad.get(kind, [])):
            reasons = []
            if len(text) > limit:
                reasons.append(f"{len(text)} characters, max {limit}")
            if kind == "headlines" and "!" in text:
                reasons.append("exclamation mark")
            if any(re.search(rf"(?<!\w){re.escape(b)}(?!\w)", text.lower()) for b in banned):
                reasons.append("banned word")
            if CAPS.search(text):
                reasons.append("excessive capitals")
            if text.lower() in seen:
                reasons.append("duplicate")
            seen.add(text.lower())
            if reasons:
                problems.append((kind, i, text, "; ".join(reasons)))
    offer_terms = ("15%", "$449", "dec")
    if sum(any(o in h.lower() for o in offer_terms) for h in ad.get("headlines", [])) < 3:
        problems.append(("headlines", -1, "", "fewer than 3 headlines mention the offer or price"))
    if len(ad.get("headlines", [])) != 15 or len(ad.get("descriptions", [])) != 4:
        problems.append(("ad", -1, "", "need exactly 15 headlines and 4 descriptions"))
    return problems


def repair_prompt(ad: dict, problems) -> str:
    lines = [f'- {k}[{i}] "{t}": {r}' for k, i, t, r in problems if i >= 0]
    general = [r for k, i, t, r in problems if i < 0]
    return (f"<brief>\n{json.dumps(BRIEF)}\n</brief>\n<current_ad>\n{json.dumps(ad, indent=1)}\n</current_ad>\n"
            "Fix ONLY these problems:\n" + "\n".join(lines + [f"- {g}" for g in general]) +
            '\nReturn JSON with replacements by index: {"headlines": {"3": "new"}, "descriptions": {"0": "new"}}')


def apply_fixes(ad: dict, fixes: dict) -> dict:
    new = {k: list(v) for k, v in ad.items()}
    for kind in ("headlines", "descriptions"):
        for idx, text in fixes.get(kind, {}).items():
            new[kind][int(idx)] = text
    return new


FAKE_ROUND1 = {"headlines": ["DeskNest Pro Standing Desk", "Dual Motor, Lifts 120 kg", "Whisper-Quiet Under 45 dB",
                             "10-Year Warranty Included", "Free 2-Day Shipping!", "30-Night Home Trial",
                             "4 Memory Presets Built In", "The Best Desk For Your Home Office Setup",
                             "Save 15% Until December 1", "From $449 Today", "Sit Less, Move More",
                             "Electric Desk That Lasts", "Upgrade Your Workday", "Built For Long Workdays",
                             "Order Online In Minutes"],
               "descriptions": ["Dual motors lift 120 kg quietly. Four memory presets for sitting and standing.",
                                "Try it at home for 30 nights. Free 2-day shipping and a 10-year warranty.",
                                "Save 15% on the DeskNest Pro until December 1. Prices from $449.",
                                "A sturdy electric standing desk for your home office. Order online today."]}


def fake_responder(prompt: str) -> str:
    if "<current_ad>" not in prompt:
        return json.dumps(FAKE_ROUND1)
    return json.dumps({"headlines": {"4": "Free 2-Day Shipping", "7": "Pro Desk From $449",
                                     "12": "15% Off Until Dec 1"}, "descriptions": {}})


def main() -> None:
    provider = "fake" if "--fake" in sys.argv else None
    if provider:
        llm.FAKE_RESPONDER = fake_responder
    ad, _ = llm.ask_json(first_prompt(), system=SYSTEM, provider=provider)
    rounds = 0
    while (problems := check(ad)) and rounds < 3:
        rounds += 1
        print(f"Round {rounds}: {len(problems)} problem(s):", *[f"  {p}" for p in problems], sep="\n")
        fixes, _ = llm.ask_json(repair_prompt(ad, problems), system=SYSTEM, provider=provider)
        ad = apply_fixes(ad, fixes)
    problems = check(ad)
    print(f"\nFinished after {rounds} repair round(s); remaining problems: {problems or 'none'}")
    row = {f"Headline {i + 1}": h for i, h in enumerate(ad["headlines"])}
    row.update({f"Description {i + 1}": d for i, d in enumerate(ad["descriptions"])})
    Path("output").mkdir(exist_ok=True)
    pd.DataFrame([row]).to_csv("output/rsa_DeskNest_Pro.csv", index=False)
    for h in ad["headlines"]:
        print(f"  {len(h):>2}  {h}")


if __name__ == "__main__":
    main()
