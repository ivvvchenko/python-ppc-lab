# Reference solution for task m05-t3
# Run from the project root:  python solutions/m05/t3_keyword_model.py

from dataclasses import dataclass
from enum import Enum
from pathlib import Path


class MatchType(Enum):
    EXACT = "Exact"
    PHRASE = "Phrase"
    BROAD = "Broad"


MAX_CHARS, MAX_WORDS = 80, 10


@dataclass(frozen=True)
class Keyword:
    text: str
    match_type: MatchType = MatchType.BROAD

    def __post_init__(self):
        cleaned = " ".join(self.text.lower().split())
        if not cleaned:
            raise ValueError("keyword text is empty")
        if len(cleaned) > MAX_CHARS:
            raise ValueError(f"'{cleaned[:30]}…' has {len(cleaned)} characters (max {MAX_CHARS})")
        if len(cleaned.split()) > MAX_WORDS:
            raise ValueError(f"'{cleaned}' has more than {MAX_WORDS} words")
        object.__setattr__(self, "text", cleaned)

    @property
    def notation(self) -> str:
        return {MatchType.EXACT: "[{}]", MatchType.PHRASE: '"{}"', MatchType.BROAD: "{}"}[self.match_type].format(self.text)

    @classmethod
    def from_notation(cls, s: str) -> "Keyword":
        s = s.strip()
        if s.startswith("[") and s.endswith("]"):
            return cls(s[1:-1], MatchType.EXACT)
        if s.startswith('"') and s.endswith('"'):
            return cls(s[1:-1], MatchType.PHRASE)
        return cls(s, MatchType.BROAD)


def main() -> None:
    assert Keyword.from_notation("[Standing  Desk]") == Keyword("standing desk", MatchType.EXACT)
    try:
        Keyword(" ".join(["desk"] * 11))
    except ValueError as err:
        print("Rejected:", err)

    lines = Path("data/keywords_raw.txt").read_text(encoding="utf-8").splitlines()
    keywords = {Keyword.from_notation(x) for x in lines if x.strip() and "+" not in x}
    print(f"{len(keywords)} unique keyword/match-type pairs")
    for kw in sorted(keywords, key=lambda k: (k.text, k.match_type.value)):
        print(f"  {kw.notation}")


if __name__ == "__main__":
    main()
