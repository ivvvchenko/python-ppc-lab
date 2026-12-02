# Reference solution for task m15-t2
# Run from the project root:  python solutions/m15/t2_notifier.py

import logging
import os
import smtplib
import sys
from email.message import EmailMessage

import requests

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

log = logging.getLogger(__name__)
REQUIRED = {
    "telegram": ["TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID"],
    "slack": ["SLACK_WEBHOOK_URL"],
    "email": ["SMTP_USER", "SMTP_APP_PASSWORD", "ALERT_EMAIL_TO"],
}


def send_telegram(text: str, subject: str) -> None:
    token, chat = os.environ["TELEGRAM_BOT_TOKEN"], os.environ["TELEGRAM_CHAT_ID"]
    r = requests.post(f"https://api.telegram.org/bot{token}/sendMessage",
                      json={"chat_id": chat, "text": f"{subject}\n\n{text}", "disable_web_page_preview": True},
                      timeout=15)
    r.raise_for_status()


def send_slack(text: str, subject: str) -> None:
    r = requests.post(os.environ["SLACK_WEBHOOK_URL"], json={"text": f"*{subject}*\n{text}"}, timeout=15)
    r.raise_for_status()


def send_email(text: str, subject: str) -> None:
    msg = EmailMessage()
    msg["Subject"], msg["From"], msg["To"] = subject, os.environ["SMTP_USER"], os.environ["ALERT_EMAIL_TO"]
    msg.set_content(text)
    with smtplib.SMTP_SSL(os.environ.get("SMTP_HOST", "smtp.gmail.com"), 465, timeout=30) as smtp:
        smtp.login(os.environ["SMTP_USER"], os.environ["SMTP_APP_PASSWORD"])
        smtp.send_message(msg)


SENDERS = {"telegram": send_telegram, "slack": send_slack, "email": send_email}


def notify(text: str, channels: list[str], subject: str = "PPC alert", dry_run: bool = False) -> dict[str, str]:
    results = {}
    for ch in channels:
        if ch not in SENDERS:
            results[ch] = "failed: unknown channel"
            continue
        if dry_run:
            print(f"[dry-run] {ch}: {subject} | {text[:200]}")
            results[ch] = "dry-run"
            continue
        missing = [v for v in REQUIRED[ch] if not os.environ.get(v)]
        if missing:
            results[ch] = "skipped: not configured"
            continue
        try:
            SENDERS[ch](text, subject)
            results[ch] = "sent"
        except Exception as err:               # one channel failing must not stop the others
            log.error("%s failed: %s", ch, err)
            results[ch] = f"failed: {type(err).__name__}"
    return results


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    result = notify("Test message from the Python Lab notifier ✅", ["telegram", "slack", "email"],
                    subject="Notifier test", dry_run="--dry-run" in sys.argv)
    print(result)
