# Reference solution for task m13-t5
# Run from the project root:  python solutions/m13/t5_quotes_playwright.py

from collections import Counter
from pathlib import Path

import pandas as pd
import requests
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright

URL = "https://quotes.toscrape.com/js/"


def main() -> None:
    html = requests.get(URL, timeout=15).text
    print("Quotes visible to requests:", len(BeautifulSoup(html, "lxml").select(".quote")))

    rows = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(URL)
        page.wait_for_selector(".quote")
        Path("output").mkdir(exist_ok=True)
        page.screenshot(path="output/quotes_page1.png", full_page=True)
        n = 1
        while True:
            for q in page.locator(".quote").all():
                rows.append({"page": n, "text": q.locator(".text").inner_text(),
                             "author": q.locator(".author").inner_text(),
                             "tags": ",".join(t.inner_text() for t in q.locator(".tag").all())})
            if page.locator("li.next a").count() == 0:
                break
            page.locator("li.next a").click()
            page.wait_for_selector(".quote")
            n += 1
        browser.close()

    df = pd.DataFrame(rows)
    df.to_csv("output/quotes.csv", index=False)
    tags = Counter(t for ts in df["tags"] for t in ts.split(",") if t)
    print(f"{len(df)} quotes from {n} pages. Top tags:", tags.most_common(5))


if __name__ == "__main__":
    main()

# Bonus: the page source contains the quotes as a JavaScript array (var data = [...])
# inside a <script> tag. You could extract it with requests + a regex + json.loads –
# step 2 of the scraping ladder, no browser needed.
