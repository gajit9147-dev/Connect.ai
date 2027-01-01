"""Connect - personal browser agent (Day 1 skeleton).

Usage: python connect.py <url>
Opens the page, lists form fields, and waits. Filling and approval
come in the next version.
"""
import sys
from playwright.sync_api import sync_playwright

def main(url: str) -> None:
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()
        page.goto(url, wait_until="domcontentloaded")
        fields = page.eval_on_selector_all(
            "input, textarea, select",
            "els => els.map(e => ({tag: e.tagName, type: e.type || '', name: e.name || '', placeholder: e.placeholder || '', label: e.labels?.[0]?.innerText || ''}))",
        )
        print(f"Page: {page.title()}")
        print(f"Form fields found: {len(fields)}")
        for f in fields:
            print(" -", f)
        input("Press Enter to close...")
        browser.close()

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python connect.py <url>")
        raise SystemExit(1)
    main(sys.argv[1])

# --- Learning from mistakes ---
# Connect keeps a local memory file (connect_memory.json). Every task
# result is saved: site, fields, what worked, what failed. Before a new
# task, past failures on the same site are loaded as warnings so the
# same mistake is not repeated.
import json, os
MEMORY_FILE = os.path.join(os.path.dirname(__file__), "connect_memory.json")

def load_memory():
    if os.path.exists(MEMORY_FILE):
        with open(MEMORY_FILE) as f:
            return json.load(f)
    return {"tasks": [], "lessons": []}

def save_result(site, success, note):
    mem = load_memory()
    mem["tasks"].append({"site": site, "success": success, "note": note})
    if not success:
        mem["lessons"].append(f"{site}: {note}")
    with open(MEMORY_FILE, "w") as f:
        json.dump(mem, f, indent=2)

def lessons_for(site):
    return [l for l in load_memory()["lessons"] if site in l]

# --- Reminders from a timetable photo ---
# Send Connect a timetable photo: Gemini reads it, Connect saves the
# schedule, and reminders are sent before each class/task.
# Reminder delivery: WhatsApp/email hook is added in the next version;
# for now reminders are stored and printed by `python connect.py reminders`.
def save_timetable(entries):
    mem = load_memory()
    mem["timetable"] = entries  # [{day, time, title}]
    with open(MEMORY_FILE, "w") as f:
        json.dump(mem, f, indent=2)

def upcoming_reminders():
    from datetime import datetime
    now = datetime.now()
    today = now.strftime("%A")
    items = [e for e in load_memory().get("timetable", []) if e["day"] == today]
    return sorted(items, key=lambda e: e["time"])

# --- Email reading ---
# Connect can read the owner's Gmail (read-only) to spot important
# mail: deadlines, interview invites, security alerts. It never sends
# or deletes mail without approval.
# Setup: Google Cloud project -> enable Gmail API -> OAuth consent ->
# download credentials.json next to this file. First run opens a
# browser for the owner to approve read-only access.
GMAIL_SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]

def read_important_emails(max_results=10):
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build
    creds = None
    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file("token.json", GMAIL_SCOPES)
    if not creds or not creds.valid:
        flow = InstalledAppFlow.from_client_secrets_file("credentials.json", GMAIL_SCOPES)
        creds = flow.run_local_server(port=0)
        with open("token.json", "w") as f:
            f.write(creds.to_json())
    service = build("gmail", "v1", credentials=creds)
    result = service.users().messages().list(userId="me", maxResults=max_results, q="is:unread").execute()
    emails = []
    for msg in result.get("messages", []):
        data = service.users().messages().get(userId="me", id=msg["id"], format="metadata").execute()
        headers = {h["name"]: h["value"] for h in data["payload"]["headers"]}
        emails.append({"from": headers.get("From", ""), "subject": headers.get("Subject", ""), "snippet": data.get("snippet", "")})
    return emails
