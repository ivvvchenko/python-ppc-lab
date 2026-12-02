# Reference solution for task m11-t1
# Run from the project root:  python solutions/m11/t1_read_budgets.py

import json
import os
import sys

import gspread
import pandas as pd

CREDS = "secrets/service_account.json"
SHEET_KEY = os.environ.get("SHEET_KEY", "PASTE_YOUR_SHEET_KEY_HERE")


def open_sheet(key: str):
    gc = gspread.service_account(filename=CREDS)
    try:
        return gc.open_by_key(key)
    except gspread.exceptions.SpreadsheetNotFound:
        robot = json.load(open(CREDS, encoding="utf-8"))["client_email"]
        sys.exit(f"Sheet not found. Is the key right, and is the sheet shared with {robot}?")


def main() -> None:
    sh = open_sheet(SHEET_KEY)
    try:
        ws = sh.worksheet("Budgets")
    except gspread.exceptions.WorksheetNotFound:
        sys.exit(f"No 'Budgets' tab. Tabs are: {[w.title for w in sh.worksheets()]}")

    formatted = pd.DataFrame(ws.get_all_records())
    raw = pd.DataFrame(ws.get_all_records(value_render_option="UNFORMATTED_VALUE"))
    print(formatted.dtypes, "\n", raw.dtypes)
    # FORMATTED values arrive as the text you see in the cell (e.g. "1,800" if the
    # cell has a thousands format), so pandas may keep them as str. UNFORMATTED
    # values are the real numbers, and the Total formulas arrive as their results.

    df = raw[raw["Campaign"] != "Total"].rename(columns=str.lower)
    print(df.groupby("owner")["november"].sum())


if __name__ == "__main__":
    main()
