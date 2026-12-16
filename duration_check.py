"""Run next to index.html. Playwright text insertion, no clipboard access.
Generated with OpenAI Codex. Synthetic examples only.
"""
import os
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

source = Path(__file__).with_name("index.html").resolve()
url = "https://estona815.github.io/shiftleaf/" if "--live" in sys.argv else source.as_uri()
with sync_playwright() as pw:
    for engine in (pw.chromium, pw.webkit):
        path = os.getenv("PLAYWRIGHT_WEBKIT_PATH") if engine == pw.webkit else None
        browser = engine.launch(executable_path=path)
        for width in (320, 1280):
            page = browser.new_page(viewport={"width": width, "height": 810})
            page.set_default_timeout(4000)
            assert page.goto(url).body() == source.read_bytes()
            page.context.set_offline(True)
            page.click("#next")
            page.click("#edit")
            field = page.locator("[name=travel]")
            cases = ["1:05", "1h30", "1,5", "1 5", "15 min", "1\n5",
                     "0x10", "0b11", " ", "1.2", "1e-400", "15.00000000000000001"]
            for value in cases:
                field.select_text()
                page.keyboard.insert_text(value)
                assert field.input_value() == value.replace("\n", " "), repr(value)
                page.click("#editor .primary")
                page.wait_for_selector("#issues")
                assert "enter 65" in page.inner_text("#required-travel")
                assert page.is_hidden("#view")
                page.click("#issueLinks button")
                assert field.evaluate("f=>f===document.activeElement")
            field.fill("65")
            assert field.get_attribute("aria-describedby") == "minutes-help"
            page.keyboard.press("Enter")
            assert "08:35" in page.inner_text("#step")
            assert "Step 2" in page.text_content("#counter")
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
            print(engine.name, width, len(cases), "invalid entries and correction passed")
        browser.close()
