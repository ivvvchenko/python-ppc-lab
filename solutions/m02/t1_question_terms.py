# Reference solution for task m02-t1
# Run from the project root:  python solutions/m02/t1_question_terms.py

import csv
import re

QUESTION = re.compile(r"^(how|what|why|when|where|which|who|is|are|can|does|do)\b", re.IGNORECASE)


def main() -> None:
    with open("data/desknest_search_terms.csv", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    questions = [r for r in rows if QUESTION.search(r["search_term"])]
    questions.sort(key=lambda r: float(r["cost"]), reverse=True)

    for r in questions:
        print(f"{r['search_term']:<45}{float(r['cost']):>9,.2f}{float(r['conversions']):>5.0f}")

    q_cost = sum(float(r["cost"]) for r in questions)
    q_conv = sum(float(r["conversions"]) for r in questions)
    all_cost = sum(float(r["cost"]) for r in rows)
    print(f"\n{len(questions)} question terms · cost {q_cost:,.2f} · "
          f"conversions {q_conv:.0f} · {q_cost / all_cost:.1%} of all search-term cost")


if __name__ == "__main__":
    main()
