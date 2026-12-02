# Reference solution for task m06-t1
# Run from the project root:  python solutions/m06/t1_parse_raw_export.py

import csv
import math


def parse_value(text: str):
    t = text.strip()
    if t in ("", "--"):
        return None
    if t.endswith("%"):
        return float(t[:-1].replace(",", "")) / 100
    plain = t.replace(",", "")
    for convert in (int, float):
        try:
            return convert(plain)
        except ValueError:
            pass
    return t


def main() -> None:
    with open("data/desknest_campaigns_export_raw.csv", encoding="utf-8-sig", newline="") as f:
        print(next(f).strip(), "·", next(f).strip().strip('"'))
        rows = [{k: parse_value(v) for k, v in r.items()} for r in csv.DictReader(f)]

    totals = [r for r in rows if str(r["Campaign"]).startswith("Total:")]
    campaigns = [r for r in rows if r not in totals and (r["Impr."] or 0) > 0]

    print(f"{'Campaign':<26}{'Status':<9}{'Cost':>12}{'Conv':>9}{'CPA':>9}{'ROAS':>7}")
    for r in sorted(campaigns, key=lambda r: r["Cost"], reverse=True):
        cpa = f"{r['Cost / conv.']:,.2f}" if r["Cost / conv."] is not None else "–"
        roas = f"{r['Conv. value / cost']:.2f}" if r["Conv. value / cost"] is not None else "–"
        print(f"{r['Campaign']:<26}{r['Campaign status']:<9}{r['Cost']:>12,.2f}{r['Conversions']:>9,.2f}{cpa:>9}{roas:>7}")

    account = next(r for r in totals if r["Campaign"] == "Total: Account")
    diff = sum(r["Cost"] for r in campaigns) - account["Cost"]
    print("\nCheck vs Total: Account →", "OK" if math.isclose(diff, 0, abs_tol=0.01) else f"off by {diff:.2f}")


if __name__ == "__main__":
    main()
