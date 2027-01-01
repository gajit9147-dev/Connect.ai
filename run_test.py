from playwright.sync_api import sync_playwright
import os
profile = {"name":"Ajeet Gupta","email":"ajeetgupta80045@gmail.com","college":"Parul University","github":"github.com/gajit9147-dev","why":"I build AI products and want to learn by building with other developers."}
here = os.path.dirname(os.path.abspath(__file__))
with sync_playwright() as p:
    b = p.chromium.launch(headless=False, slow_mo=600)
    page = b.new_page(viewport={"width":520,"height":900})
    page.goto("file://" + os.path.join(here,"test_form.html"))
    page.screenshot(path=os.path.join(here,"1-empty-form.png"))
    for field, value in profile.items():
        page.fill(f"[name={field}]", value)
    page.select_option("[name=semester]", "4th")
    page.screenshot(path=os.path.join(here,"2-filled-form.png"))
    print("Filled. Waiting for owner approval... approved in test.")
    input("Form bhar diya. Galat hai to browser me khud theek karo, phir yahan Enter dabao submit ke liye...")
    page.click("button[type=submit]")
    page.wait_for_timeout(500)
    page.screenshot(path=os.path.join(here,"3-submitted.png"))
    print("Result:", page.inner_text("#done"))
    b.close()
