"""Send latest.csv and history.csv to a Google Sheet through an Apps Script web app.

Secrets SHEET_WEBAPP_URL (web app /exec URL) and SHEET_SECRET (shared secret) are required;
missing -> NotConfigured. The script writes tabs 'latest' and 'history' (standard library only).
"""
import csv
import json
import os
import urllib.request


class NotConfigured(Exception):
    pass


def _read(path):
    with open(path, newline="", encoding="utf-8") as f:
        return [row for row in csv.reader(f)]


def push(latest_path, history_path, extra=None):
    """extra: optional {tab_name: csv_path} (tab names a-z and underscore only), e.g. skills tabs."""
    url = os.environ.get("SHEET_WEBAPP_URL", "").strip()
    secret = os.environ.get("SHEET_SECRET", "").strip()
    if not url or not secret:
        raise NotConfigured("SHEET_WEBAPP_URL / SHEET_SECRET not set")
    body = {"secret": secret, "latest": _read(latest_path), "history": _read(history_path)}
    for tab, path in (extra or {}).items():
        if os.path.exists(path):
            body[tab] = _read(path)
    req = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"),
                                 headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=90) as r:  # Apps Script answers via a redirect
        reply = r.read().decode("utf-8", "replace").strip()
    if not reply.startswith("ok"):
        raise RuntimeError("web app replied: " + reply[:120])
    return "sheets: " + reply
