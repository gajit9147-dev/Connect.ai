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
