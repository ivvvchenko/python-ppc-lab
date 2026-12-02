# Reference solution for task m11-t2
# Run from the project root:  python solutions/m11/t2_push_weekly.py

import os
from datetime import datetime

import gspread
import numpy as np
import pandas as pd

CREDS = "secrets/service_account.json"
SHEET_KEY = os.environ.get("SHEET_KEY", "PASTE_YOUR_SHEET_KEY_HERE")
SUMS = ["cost", "conversions", "conv_value"]


def df_to_rows(df: pd.DataFrame) -> list[list]:
    out = df.copy()
    for col in out.columns:
        if pd.api.types.is_datetime64_any_dtype(out[col]):
            out[col] = out[col].dt.strftime("%Y-%m-%d")
    out = out.astype(object).where(out.notna(), "")
    return [out.columns.tolist()] + out.values.tolist()


def weekly(path: str) -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=["date"])
    df = df[df["date"].between("2026-09-01", "2026-10-31")]
    df = df.assign(week=df["date"].dt.to_period("W-SUN").dt.start_time)
    days = df.groupby("week")["date"].nunique()
    w = df[df["week"].isin(days[days == 7].index)].groupby("week", as_index=False)[SUMS].sum()
    w["cpa"] = w["cost"] / w["conversions"].replace(0, np.nan)
    w["roas"] = w["conv_value"] / w["cost"].replace(0, np.nan)
    return w.round(2)


def get_or_create(sh, title: str):
    try:
        return sh.worksheet(title)
    except gspread.exceptions.WorksheetNotFound:
        return sh.add_worksheet(title=title, rows=200, cols=12)


def main() -> None:
    rows = df_to_rows(weekly("data/desknest_google_ads_daily.csv"))
    calls = 0
    sh = gspread.service_account(filename=CREDS).open_by_key(SHEET_KEY); calls += 1
    ws = get_or_create(sh, "Weekly report"); calls += 1
    ws.clear(); calls += 1
    ws.batch_update([
        {"range": "A1", "values": [[f"Last updated: {datetime.now():%Y-%m-%d %H:%M}"]]},
        {"range": "A3", "values": rows},
    ], value_input_option="USER_ENTERED"); calls += 1
    n = len(rows) + 2
    ws.format("A3:F3", {"textFormat": {"bold": True, "foregroundColor": {"red": 1, "green": 1, "blue": 1}},
                        "backgroundColor": {"red": 0.12, "green": 0.31, "blue": 0.5}}); calls += 1
    ws.format(f"B4:B{n}", {"numberFormat": {"type": "CURRENCY", "pattern": "$#,##0"}}); calls += 1
    ws.format(f"F4:F{n}", {"numberFormat": {"type": "NUMBER", "pattern": '0.00"x"'}}); calls += 1
    ws.freeze(rows=3); calls += 1
    sh.batch_update({"requests": [{"autoResizeDimensions": {"dimensions": {
        "sheetId": ws.id, "dimension": "COLUMNS", "startIndex": 0, "endIndex": 6}}}]}); calls += 1
    print(f"Wrote {len(rows) - 1} weeks in {calls} API calls")


if __name__ == "__main__":
    test = pd.DataFrame({"d": pd.to_datetime(["2026-10-01"]), "x": [np.nan], "n": [np.int64(3)]})
    assert df_to_rows(test) == [["d", "x", "n"], ["2026-10-01", "", 3]]
    main()
