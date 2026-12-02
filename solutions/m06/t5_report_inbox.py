# Reference solution for task m06-t5
# Run from the project root:  python solutions/m06/t5_report_inbox.py

import csv
import hashlib
import json
import re
import shutil
import sys
from dataclasses import asdict, dataclass
from datetime import date, datetime
from pathlib import Path

BASE = Path("output/inbox_demo")
INBOX, ARCHIVE, REJECTED = BASE / "inbox", BASE / "archive", BASE / "rejected"
MANIFEST = BASE / "manifest.json"
REQUIRED = {"date", "campaign", "impressions", "clicks", "cost", "conversions"}
DATE_IN_NAME = re.compile(r"(\d{4})-?(\d{2})-?(\d{2})")


@dataclass
class Action:
    file: str
    action: str           # "archive" or "reject"
    target: str
    reason: str = ""
    hash: str = ""


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validate(path: Path) -> str | None:
    """Return None if the file is valid, otherwise the reason."""
    if path.suffix.lower() != ".csv":
        return "not a CSV file"
    try:
        with open(path, encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            missing = REQUIRED - set(reader.fieldnames or [])
            if missing:
                return f"missing columns: {', '.join(sorted(missing))}"
            if next(reader, None) is None:
                return "no data rows"
    except UnicodeError:
        return "not UTF-8 text"
    return None


def plan(path: Path, known_hashes: dict[str, str]) -> Action:
    m = DATE_IN_NAME.search(path.name)
    reason = validate(path) or (None if m else "no date in file name")
    if reason:
        return Action(path.name, "reject", str(REJECTED / path.name), reason)
    day = date(*map(int, m.groups()))
    digest = sha256(path)
    if digest in known_hashes:
        return Action(path.name, "reject", str(REJECTED / path.name), f"duplicate of {known_hashes[digest]}", digest)
    target = ARCHIVE / f"{day:%Y-%m}" / f"google_ads_daily_{day.isoformat()}.csv"
    if target.exists():
        return Action(path.name, "reject", str(REJECTED / path.name), f"{target.name} already archived with other content", digest)
    return Action(path.name, "archive", str(target), "", digest)


def execute(action: Action) -> None:
    src, dst = INBOX / action.file, Path(action.target)
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(src, dst)
    if action.action == "reject":
        Path(f"{dst}.reason.txt").write_text(action.reason + "\n", encoding="utf-8")


def load_manifest() -> dict:
    if MANIFEST.exists():
        return json.loads(MANIFEST.read_text(encoding="utf-8"))
    return {"hashes": {}, "log": []}


def main() -> None:
    dry_run, demo = "--dry-run" in sys.argv, "--demo" in sys.argv
    for folder in (INBOX, ARCHIVE, REJECTED):
        folder.mkdir(parents=True, exist_ok=True)
    if demo and not dry_run:
        for p in Path("data/exports").iterdir():
            shutil.copy2(p, INBOX / p.name)
    manifest = load_manifest()
    files = sorted(Path("data/exports").iterdir()) if (demo and dry_run) else sorted(INBOX.iterdir())
    if not files:
        print("inbox empty – nothing to do")
        return

    for path in files:
        action = plan(path, manifest["hashes"])
        print(f"{action.action:<8}{action.file:<45}{action.reason or action.target}")
        if dry_run:
            if action.action == "archive":
                manifest["hashes"][action.hash] = action.target    # so the plan shows duplicates too
            continue
        execute(action)
        if action.action == "archive":
            manifest["hashes"][action.hash] = action.target
        manifest["log"].append({"time": datetime.now().isoformat(timespec="seconds"), **asdict(action)})

    if not dry_run:
        MANIFEST.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        archived = sum(1 for a in manifest["log"] if a["action"] == "archive")
        print(f"\nDone. {archived} files archived in total; manifest: {MANIFEST}")
    else:
        print("\nDry run: nothing was moved.")


if __name__ == "__main__":
    main()
