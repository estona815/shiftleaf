"""Run python3 -B error_summary.py with Playwright Chromium and WebKit installed.
Synthetic keyboard replay only. No screen reader or user study. OpenAI Codex assisted.
"""
from pathlib import Path
from playwright.sync_api import sync_playwright
import os
import sys

html = Path(__file__).resolve().with_name("index.html")


def replay(page, live):
    page.set_default_timeout(5000)
    response = page.goto("https://estona815.github.io/shiftleaf/" if live else html.as_uri())
    if live:
        assert response.ok and response.body() == html.read_bytes()
    key = page.keyboard.press

    def reach(selector):
        for _ in range(40):
            if page.locator(selector + ":focus").count():
                return
            key(tab)
        raise AssertionError(selector)

    def write(text):
        key("ControlOrMeta+a")
        page.keyboard.insert_text(text)

    # WebKit on macOS can skip buttons with normal Tab. Probe first.
    tab = "Tab"
    key(tab)
    if not page.locator("#large:focus").count():
        tab = "Alt+Tab"
    print("Focus navigation:", tab, flush=True)
    reach("#large")
    key("Enter")
    reach("#edit")
    key("Enter")
    reach("[name=subject]")
    write("A" * 66)
    reach("[name=b1]")
    write("Lab\u200b 4")
    reach("#editor .primary")
    key("Enter")
    page.wait_for_selector("#issueCount:focus")
    summary = page.locator("#issueLinks")
    assert summary.locator("button").count() == 2
    assert "Currently 66" in summary.inner_text()
    assert "Check character 4." in summary.inner_text()
    assert "Lab" not in summary.inner_text()
    key(tab)
    key("Enter")
    assert page.locator("[name=subject]:focus").count()
    write("A" * 67)
    assert "Currently 67" in summary.inner_text()
    write("Art\u200b")
    assert "Currently" not in summary.inner_text()
    assert summary.inner_text().count("Check character 4.") == 2
    write("Design studio")
    assert summary.locator("button").count() == 1
    key("Enter")
    page.wait_for_selector("#issueCount:focus")
    key(tab)
    key("Enter")
    assert page.locator("[name=b1]:focus").count()
    write("Library 104")
    assert page.is_hidden("#issues")
    key("Enter")
    page.wait_for_selector("#changes:focus")
    assert "Library 104" in page.inner_text("#view")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    with sync_playwright() as pw:
        for engine in (pw.chromium, pw.webkit):
            browser = engine.launch(executable_path=os.getenv("PLAYWRIGHT_WEBKIT_PATH") if engine == pw.webkit else None)
            try:
                for width in (360, 1280):
                    page = browser.new_page(viewport={"width": width, "height": 800})
                    replay(page, "--live" in sys.argv)
                    print(engine.name, width, "PASS", flush=True)
            finally:
                browser.close()
