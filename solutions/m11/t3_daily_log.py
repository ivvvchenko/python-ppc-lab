# Reference solution for task m11-t3
# Run from the project root:  python solutions/m11/t3_daily_log.py

import os
import sys

import gspread
import pandas as pd

CREDS = "secrets/service_account.json"
SHEET_KEY = os.environ.get("SHEET_KEY", "PASTE_YOUR_SHEET_KEY_HERE")
COLUMNS = ["date", "campaign", "impressions", "clicks", "cost", "conversions", "conv_value"]


def new_rows(df: pd.DataFrame, existing_dates: set[str]) -> pd.DataFrame:
    return df[~df["date"].isin(existing_dates)].sort_values(["date", "campaign"])


def test_new_rows():
    df = pd.DataFrame({"date": ["2026-07-01", "2026-07-02", "2026-07-02"], "campaign": ["A", "A", "B"]})
    assert len(new_rows(df, {"2026-07-01"})) == 2
    assert new_rows(df, {"2026-07-01", "2026-07-02"}).empty


def main(until: str) -> None:
    df = pd.read_csv("data/desknest_google_ads_daily.csv", dtype={"date": str})
    df = df[df["date"] <= until][COLUMNS]

    sh = gspread.service_account(filename=CREDS).open_by_key(SHEET_KEY)
    try:
        ws = sh.worksheet("Daily log")
    except gspread.exceptions.WorksheetNotFound:
        ws = sh.add_worksheet(title="Daily log", rows=5000, cols=len(COLUMNS))
    existing = ws.col_values(1)
    if not existing:
        ws.append_row(COLUMNS)
    todo = new_rows(df, set(existing[1:]))
    if todo.empty:
        print("Up to date")
        return
    ws.append_rows(todo.values.tolist(), value_input_option="USER_ENTERED")
    print(f"Appended {len(todo)} rows for {todo['date'].nunique()} new dates")


if __name__ == "__main__":
    test_new_rows()
    main(sys.argv[1] if len(sys.argv) > 1 else "2026-07-31")
