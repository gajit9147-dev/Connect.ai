"""Connect: give a form link, it opens in front of you, reads the
fields, asks Gemini which profile value goes where, fills slowly,
then waits for your approval before submit. You can fix anything
in the browser yourself before pressing Enter.

Usage:
  copy .env.example to .env and add GEMINI_API_KEY
  python fill_form.py <form-link>
"""

import json
import os
import sys

from dotenv import load_dotenv
from playwright.sync_api import Error as PlaywrightError, sync_playwright

load_dotenv()


def load_profile():
    path = "profile.json" if os.path.exists("profile.json") else "profile.example.json"
    with open(path) as f:
        return json.load(f)


def ask_gemini(fields, profile):
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise SystemExit(
            "GEMINI_API_KEY is missing. Copy .env.example to .env and add your "
            "Gemini API key, or set it in your current PowerShell session."
        )

    from google import genai

    client = genai.Client(api_key=api_key)
    prompt = f"""You fill web forms for this person:
{json.dumps(profile, indent=2)}

Form fields found on the page:
{json.dumps(fields, indent=2)}

Return ONLY a JSON list like [{{"selector": "...", "value": "..."}}].
Use each field's selector exactly. Fill only fields you are sure about
from the profile. Skip passwords, OTP, payment, and anything unknown.
For dropdowns use one of the given options exactly."""
    reply = client.models.generate_content(
        model="gemini-3.5-flash-lite", contents=prompt
    )
    text = reply.text.strip().strip("`").removeprefix("json").strip()
    return json.loads(text)


def main(url):
    profile = load_profile()
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False, slow_mo=500)
        page = browser.new_page()
        page.goto(url, wait_until="domcontentloaded")
        page.wait_for_timeout(2000)
        fields = page.evaluate("""() => {
          const els = [...document.querySelectorAll('input, textarea, select')];
          return els.filter(e => e.offsetParent !== null && e.type !== 'hidden').map((e, i) => {
            e.dataset.connectId = i;
            return {
              selector: `[data-connect-id="${i}"]`,
              tag: e.tagName, type: e.type || '',
              name: e.name || '', placeholder: e.placeholder || '',
              label: (e.labels && e.labels[0] ? e.labels[0].innerText : '') ||
                     (e.closest('label') ? e.closest('label').innerText : ''),
              options: e.tagName === 'SELECT' ? [...e.options].map(o => o.text) : []
            };
          });
        }""")
        print(f"Fields mile: {len(fields)}")
        plan = ask_gemini(fields, profile)
        for item in plan:
            try:
                el = page.locator(item["selector"])
                tag = el.evaluate("e => e.tagName")
                if tag == "SELECT":
                    el.select_option(label=item["value"])
                else:
                    el.fill(str(item["value"]))
                print("Bhara:", item["value"][:60])
            except PlaywrightError as e:
                print("Nahi bhara:", item, e)
        input(
            "\nForm bhar diya. Galat ho to browser me theek karo. Submit ke liye Enter dabao, band karne ke liye Ctrl+C..."
        )
        btn = page.locator("button[type=submit], input[type=submit]").first
        if btn.count():
            btn.click()
            page.wait_for_timeout(3000)
            print("Submit kar diya. Page ab:", page.title())
        else:
            print("Submit button nahi mila, khud dabao.")
            input("Ho jaye to Enter dabao...")
        browser.close()


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python fill_form.py <form-link>")
        raise SystemExit(1)
    main(sys.argv[1])
