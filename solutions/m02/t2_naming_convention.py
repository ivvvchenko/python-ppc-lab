# Reference solution for task m02-t2
# Run from the project root:  python solutions/m02/t2_naming_convention.py

import re

NAME = re.compile(r"""
    ^(?P<client>[A-Z]{2,4})
    \s*\|\s*
    (?P<channel>Search|PMax|Shopping|Display|Video)
    \s*\|\s*
    (?P<theme>.+?)
    \s*\|\s*
    (?P<geo>[A-Z]{2})$
""", re.VERBOSE)


def parse_name(name: str) -> dict | None:
    m = NAME.match(name)
    return m.groupdict() if m else None


def main() -> None:
    names = [
        "DN | Search | Standing Desks | US",
        "DN | PMax | All Products | US",
        "DN|Search|Brand|US",
        "dn | Search | Chairs | US",
        "CL | Search | Accounting Software | GB",
        "DN | Facebook | Retargeting | US",
        "DN | Shopping | Desks | USA",
    ]
    for name in names:
        parts = parse_name(name)
        status = "OK" if parts else "BROKEN"
        detail = " · ".join(parts.values()) if parts else ""
        print(f"{name:<42}{status:<8}{detail}")


if __name__ == "__main__":
    main()
