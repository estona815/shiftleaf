"""Synthetic Shiftleaf save and reopen regression. Run with Playwright. OpenAI Codex assisted."""
import os
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

source = Path(__file__).with_name('index.html').resolve()
url = 'https://estona815.github.io/shiftleaf/' if '--live' in sys.argv else source.as_uri()
with sync_playwright() as pw:
    for engine, width in [(pw.chromium, 320), (pw.webkit, 1100)]:
        browser = engine.launch(executable_path=os.getenv('PLAYWRIGHT_WEBKIT_PATH') if engine == pw.webkit else None)
        page = browser.new_page(viewport={'width': width, 'height': 780})
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        assert page.goto(url).body() == source.read_bytes()
        page.context.set_offline(True)
        def press(selector, key='Enter'):
            page.focus(selector)
            page.keyboard.press(key)
        def toggle(i):
            press('#same' + str(i), 'Space')
        def updates():
            return [page.input_value(f'[name=b{i}]') for i in range(3)]
        original = ['10:00', 'Studio 2', 'Sketchbook']
        changed = ['11:30', 'Hall 14', 'Laptop']
        press('#edit')
        for i in range(3):
            toggle(i)
        press('#editor .primary')
        press('#edit')
        assert updates() == original
        for i in range(3):
            toggle(i)
        assert updates() == original and not page.locator('input:invalid').count()
        for i in range(3):
            page.fill(f'[name=b{i}]', changed[i])
            toggle(i)
            toggle(i)
        assert updates() == changed
        for i in range(3):
            toggle(i)
        press('#editor .primary')
        press('#edit')
        for i in range(3):
            page.fill(f'[name=a{i}]', changed[i])
            assert page.input_value(f'[name=b{i}]') == changed[i]
            assert original[i] in page.inner_text('#linked-change-' + str(i))
            toggle(i)
        assert updates() == original
        press('#cancel')
        press('#discard')
        press('#edit')
        assert updates() == original
        for i in range(3):
            assert page.is_checked('#same' + str(i))
        press('#cancel')
        press('#new')
        for i in range(3):
            toggle(i)
            toggle(i)
        assert updates() == ['', '', ''] and not errors, errors
        print(engine.name, 'reopen, unsaved edits, correction, discard and blank isolation passed')
        browser.close()
