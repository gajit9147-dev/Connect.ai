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
