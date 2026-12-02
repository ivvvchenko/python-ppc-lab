# Reference solution for task m13-t2
# Run from the project root:  python solutions/m13/t2_books_scraper.py

import re
import time
from pathlib import Path
from urllib.parse import urljoin
from urllib.robotparser import RobotFileParser

import pandas as pd
import requests
from bs4 import BeautifulSoup

START = "https://books.toscrape.com/"
UA = "python-ppc-lab/1.0 (learning project)"
CACHE = Path("output/cache/books")
RATING = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}


def get_html(session: requests.Session, url: str, n: int) -> str:
    path = CACHE / f"page-{n}.html"
    if path.exists():
        return path.read_text(encoding="utf-8")
    resp = session.get(url, timeout=15)
    resp.raise_for_status()
    resp.encoding = "utf-8"
    CACHE.mkdir(parents=True, exist_ok=True)
    path.write_text(resp.text, encoding="utf-8")
    time.sleep(1)                       # be polite – only when we really hit the site
    return resp.text


def parse_listing(html: str, page_url: str) -> tuple[list[dict], str | None]:
    soup = BeautifulSoup(html, "lxml")
    books = []
    for card in soup.select("article.product_pod"):
        link = card.select_one("h3 a")
        stars = card.select_one("p.star-rating")["class"][1]
        books.append({
            "title": link["title"],
            "price": float(re.search(r"[\d.]+", card.select_one(".price_color").get_text()).group()),
            "rating": RATING.get(stars),
            "availability": card.select_one(".availability").get_text(strip=True),
            "url": urljoin(page_url, link["href"]),
        })
    nxt = soup.select_one("li.next a")
    return books, urljoin(page_url, nxt["href"]) if nxt else None


def main() -> None:
    rp = RobotFileParser(urljoin(START, "/robots.txt"))
    rp.read()
    if not rp.can_fetch(UA, START):
        raise SystemExit("robots.txt disallows scraping this site")

    session = requests.Session()
    session.headers["User-Agent"] = UA
    url, n, all_books = START, 1, []
    while url:
        books, url = parse_listing(get_html(session, url, n), url)
        all_books.extend(books)
        print(f"page {n}: {len(books)} books")
        n += 1

    df = pd.DataFrame(all_books)
    df.to_csv("output/books.csv", index=False)
    print(f"\n{len(df)} books · average price £{df['price'].mean():.2f}")
    print(df[df["rating"] == 5].nlargest(5, "price")[["title", "price"]].to_string(index=False))


if __name__ == "__main__":
    main()
