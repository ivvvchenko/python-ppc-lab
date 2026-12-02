# Reference solution for task m13-t3
# Run from the project root:  python solutions/m13/t3_lp_audit.py

import sys
import time
from pathlib import Path

import pandas as pd
import requests
from bs4 import BeautifulSoup

from landing_audit_offline import audit

UA = "python-ppc-lab-audit/1.0"


def fetch(session: requests.Session, url: str) -> dict:
    try:
        resp = session.get(url, timeout=15, allow_redirects=True)
        return {"url": url, "final_url": resp.url, "status": resp.status_code,
                "redirects": len(resp.history), "seconds": round(resp.elapsed.total_seconds(), 2),
                "kb": round(len(resp.content) / 1024, 1), "html": resp.text, "error": ""}
    except requests.exceptions.RequestException as err:
        return {"url": url, "final_url": "", "status": None, "redirects": 0, "seconds": None,
                "kb": None, "html": "", "error": type(err).__name__}


def fetch_local(path: Path) -> dict:
    start = time.perf_counter()
    html = path.read_text(encoding="utf-8")
    return {"url": str(path), "final_url": str(path), "status": 200, "redirects": 0,
            "seconds": round(time.perf_counter() - start, 3), "kb": round(len(html.encode()) / 1024, 1),
            "html": html, "error": ""}


def full_row(net: dict) -> dict:
    row = {k: v for k, v in net.items() if k != "html"}
    if net["html"]:
        content = audit(net["html"], net["url"])
        robots = BeautifulSoup(net["html"], "lxml").select_one('meta[name="robots"]')
        row["noindex"] = bool(robots and "noindex" in robots.get("content", "").lower())
        issues = [content.pop("issues")] if content.get("issues") else []
        row.update({k: v for k, v in content.items() if k != "file"})
    else:
        row["noindex"], issues = False, []
    if net["error"]:
        issues.append(f"request failed: {net['error']}")
    elif net["status"] != 200:
        issues.append(f"status {net['status']}")
    if net["redirects"] > 1:
        issues.append(f"{net['redirects']} redirects")
    if net["seconds"] and net["seconds"] > 2:
        issues.append(f"slow ({net['seconds']} s)")
    if row["noindex"]:
        issues.append("noindex")
    row["issues"] = "; ".join(i for i in issues if i)
    return row


def main() -> None:
    if "--offline" in sys.argv:
        nets = [fetch_local(p) for p in sorted(Path("data/landing_pages").glob("*.html"))]
    else:
        urls = [u.strip() for u in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines() if u.strip()]
        session = requests.Session()
        session.headers["User-Agent"] = UA
        nets = []
        for u in urls:
            nets.append(fetch(session, u))
            time.sleep(0.5)
    df = pd.DataFrame([full_row(n) for n in nets])
    Path("output").mkdir(exist_ok=True)
    df.to_csv("output/lp_audit.csv", index=False)
    print(df[["url", "status", "redirects", "seconds", "kb", "price", "issues"]].to_string(index=False))


if __name__ == "__main__":
    main()
