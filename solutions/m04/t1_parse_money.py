# Reference solution for task m04-t1
# Run from the project root:  python solutions/m04/t1_parse_money.py

import pytest

EMPTY = {"", "--", "-", "n/a"}


def parse_money(text: str) -> float | None:
    """Parse '$1,234.56'-style money text. Empty markers return None."""
    cleaned = text.strip()
    if cleaned.lower() in EMPTY:
        return None
    for token in ("USD", "$", ",", " "):
        cleaned = cleaned.replace(token, "")
    try:
        return float(cleaned)
    except ValueError as err:
        raise ValueError(f"not a money value: {text!r}") from err


@pytest.mark.parametrize("text, expected", [
    ("1234.5", 1234.5),
    ("1,234.56", 1234.56),
    ("$1,234.56", 1234.56),
    (" 99 ", 99.0),
    ("USD 2,000", 2000.0),
    ("-15.20", -15.2),
    ("--", None),
    ("", None),
    (" ", None),
])
def test_parse_money(text, expected):
    result = parse_money(text)
    if expected is None:
        assert result is None
    else:
        assert result == pytest.approx(expected)


@pytest.mark.parametrize("bad", ["12abc", "1.2.3"])
def test_parse_money_rejects_garbage(bad):
    with pytest.raises(ValueError, match=bad.replace(".", r"\.")):
        parse_money(bad)


if __name__ == "__main__":
    import sys
    sys.exit(pytest.main([__file__, "-q"]))
