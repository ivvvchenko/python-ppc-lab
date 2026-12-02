# Reference solution for task m02-t4
# Run from the project root:  python solutions/m02/t4_rsa_validator.py

import re

DKI = re.compile(r"\{(?:keyword|Keyword|KeyWord|KEYWORD):([^}]*)\}")
REPEATED_PUNCT = re.compile(r"([!?.,$%*])\1")
CAPS_WORD = re.compile(r"\b[A-Z]{4,}\b")
PHONE = re.compile(r"\b\d{3}[\s.-]?\d{3}[\s.-]?\d{4}\b")
ALLOWED_CAPS = {"USA", "LED", "USB", "ROAS"}
MAX_LEN = 30


def effective_text(text: str) -> str:
    return DKI.sub(r"\1", text)


def check_headline(text: str) -> list[str]:
    problems = []
    visible = effective_text(text)
    if len(visible) > MAX_LEN:
        problems.append(f"too long ({len(visible)}/{MAX_LEN})")
    if "!" in text:
        problems.append("exclamation mark not allowed in headlines")
    if REPEATED_PUNCT.search(text):
        problems.append("repeated punctuation")
    caps = set(CAPS_WORD.findall(visible)) - ALLOWED_CAPS
    if caps:
        problems.append(f"excessive capitals: {', '.join(sorted(caps))}")
    if PHONE.search(visible):
        problems.append("phone number in text")
    if "  " in text or text != text.strip():
        problems.append("extra spaces")
    return problems


def main() -> None:
    headlines = [
        "DeskNest Pro Standing Desk",
        "Free 2-Day Shipping!",
        "BEST Desks in the USA",
        "Call 555-123-4567 Today",
        "{KeyWord:Standing Desks} on Sale",
        "Dual Motor Electric Standing Desk Pro",
        "Save 15%  Until Dec 1",
        "Really?? Only $449",
    ]
    for h in headlines:
        problems = check_headline(h)
        n = len(effective_text(h))
        print(f"{h:<40}{n:>3}  {'OK' if not problems else '; '.join(problems)}")


if __name__ == "__main__":
    main()
