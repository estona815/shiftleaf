"""Replay a keyboard-only correction in Shiftleaf with Chromium's accessibility tree.

Install Playwright and its Chromium browser, then run python3 -B keyboard_tree.py
next to index.html. Pass --live to check that GitHub Pages serves identical HTML.
The browser goes offline after opening the page. All names and times are fictional.
This tests computed focus, names and descriptions. It cannot measure what a screen
reader actually speaks or how usable the app is. Generated with OpenAI Codex.
"""
from pathlib import Path
from playwright.sync_api import sync_playwright
import sys

html = Path(__file__).resolve().with_name("index.html")
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    for width in (360, 1280):
        page = browser.new_page(viewport={"width": width, "height": 800})
        live = "--live" in sys.argv
        response = page.goto("https://estona815.github.io/shiftleaf/" if live else html.as_uri())
        if live:
            assert response.ok and response.body() == html.read_bytes()
        page.context.set_offline(True)
        session = page.context.new_cdp_session(page)
        session.send("Accessibility.enable")
        key = page.keyboard.press

        def focused():
            nodes = session.send("Accessibility.getFullAXTree")["nodes"]
            found = [(n["role"]["value"], n.get("name", {}).get("value", ""),
                      n.get("description", {}).get("value", "")) for n in nodes
                     if n["role"]["value"] != "RootWebArea" and
                     any(a["name"] == "focused" and a["value"]["value"]
                         for a in n.get("properties", []))]
            assert len(found) == 1, found
            return found[0]

        def check(role, name, *details):
            current = focused()
            assert current[:2] == (role, name), current
            assert all(d in current[2] for d in details), current
            print(width, *current)

        def tab_to(role, name, *details):
            for _ in range(30):
                key("Tab")
                if focused()[:2] == (role, name):
                    return check(role, name, *details)
            raise AssertionError(name)

        tab_to("button", "Larger text")
        if width == 360:
            key("Space")
            assert page.locator("#large").get_attribute("aria-pressed") == "true"
        tab_to("button", "Edit plans")
        key("Enter")
        check("heading", "Compare two plans")
        for name, room in (("Original room", "Library 104"), ("Updated room", "Library 140")):
            tab_to("textbox", name)
            key("ControlOrMeta+a")
            page.keyboard.type(room)
        tab_to("checkbox", "Same room")
        key("Space")
        check("checkbox", "Same room", "Library 140", "Uncheck to restore")
        key("Space")
        check("checkbox", "Same room")
        assert not focused()[2]
        tab_to("button", "Make my card")
        key("Enter")
        check("heading", "What changed", "Library 140", "Previously Library 104",
              "Two digits switched places", "Sketchbook", "Leave by 09:25")
        tab_to("button", "Done, next", "Find Library 140")
        key("Enter")
        check("heading", "Leave by 09:25", "Library 140", "09:40")
        tab_to("button", "Back", "Uncheck step 1: Find Library 140")
        key("Enter")
        check("heading", "Find Library 140", "Previously Library 104")
        for name in ("Done, next", "Done"):
            tab_to("button", name)
            key("Enter")
        check("heading", "All checked.", "Library 140", "Sketchbook")
        tab_to("button", "Start again", "clearing all checkmarks")
        key("Enter")
        check("button", "Keep my checks")
        key("Escape")
        check("button", "Start again")
        assert page.locator("#step").inner_text() == "All checked."
        page.close()
    browser.close()

