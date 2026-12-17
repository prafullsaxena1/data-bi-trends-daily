"""Write latest.csv and history.csv into one Google Sheet (tabs 'latest' and 'history').

Needs secrets GOOGLE_SA_JSON (service-account key JSON) and SHEET_ID, plus the packages
google-auth and requests (installed by the workflow). Missing secrets -> NotConfigured.
"""
import csv
import json
import os


class NotConfigured(Exception):
    pass


def _read(path):
    with open(path, newline="", encoding="utf-8") as f:
        return [row for row in csv.reader(f)]


def push(latest_path, history_path):
    sa = os.environ.get("GOOGLE_SA_JSON", "").strip()
    sheet_id = os.environ.get("SHEET_ID", "").strip()
    if not sa or not sheet_id:
        raise NotConfigured("GOOGLE_SA_JSON / SHEET_ID not set")
    from google.oauth2 import service_account
    from google.auth.transport.requests import AuthorizedSession
    creds = service_account.Credentials.from_service_account_info(
        json.loads(sa), scopes=["https://www.googleapis.com/auth/spreadsheets"])
    s = AuthorizedSession(creds)
    base = "https://sheets.googleapis.com/v4/spreadsheets/" + sheet_id
    meta = s.get(base + "?fields=sheets.properties.title")
    meta.raise_for_status()
    have = {x["properties"]["title"] for x in meta.json()["sheets"]}
    need = [t for t in ("latest", "history") if t not in have]
    if need:
        r = s.post(base + ":batchUpdate", json={"requests": [
            {"addSheet": {"properties": {"title": t}}} for t in need]})
        r.raise_for_status()
    out = []
    for tab, path in (("latest", latest_path), ("history", history_path)):
        rows = _read(path)
        s.post("%s/values/%s:clear" % (base, tab), json={}).raise_for_status()
        r = s.put("%s/values/%s!A1?valueInputOption=USER_ENTERED" % (base, tab),
                  json={"range": tab + "!A1", "majorDimension": "ROWS", "values": rows})
        r.raise_for_status()
        out.append("%s=%d rows" % (tab, len(rows) - 1))
    return "sheets: wrote " + ", ".join(out)
