"""Run python correction_test.py next to index.html with Playwright and its Chromium and WebKit installed.
Synthetic edits only. Compares two workflows in the same build. No participant data.
"""
import os
from pathlib import Path
from itertools import product
from playwright.sync_api import sync_playwright

original = ['08:15', 'Library 104', 'Map']
update = ['08:35', 'Library 204', 'Compass']
mistyped = ['08:51', 'Library 140', 'Mat']

def card(page, changes, fix=None, linked=False):
    page.locator('#new').click()
    def fill(key, value):
        page.locator('[name='+key+']').fill(value)
    fill('subject','Cartography')
    fill('travel','10')
    for i, changed in enumerate(changes):
        a = mistyped[i] if fix == i else original[i]
        fill('a'+str(i), a)
        if linked and not changed:
            page.locator('#same'+str(i)).check()
        else:
            fill('b'+str(i), update[i] if changed else a)
    if fix is not None:
        # Only the original is corrected after discovering the initial mistake.
        fill('a'+str(fix), original[fix])
    page.locator('#editor .primary').click()
    assert page.locator('#editor').is_hidden()
    return tuple(page.locator('#'+k).text_content() for k in ['count','items','anchor','list','step'])

with sync_playwright() as pw:
    for engine in [pw.chromium, pw.webkit]:
        b = engine.launch(executable_path=os.getenv('PLAYWRIGHT_WEBKIT_PATH') if engine == pw.webkit else None)
        p = b.new_page(viewport={'width':390,'height':800})
        p.set_default_timeout(3000)
        p.goto(Path(__file__).with_name('index.html').resolve().as_uri())
        p.context.set_offline(True)
        for bits in product([False,True],repeat=3):
            expected = card(p,bits)
            assert expected[0] == str(sum(bits))+' of 3'
            assert expected == card(p,bits,linked=True)
            for i in range(3):
                manual = card(p,bits,i)
                connected = card(p,bits,i,True)
                assert connected == expected
                if bits[i]:
                    assert manual == expected
                else:
                    assert manual[0] == str(sum(bits)+1)+' of 3'
                    assert mistyped[i] in manual[1] and mistyped[i] not in expected[1]
                print(engine.name, ''.join(str(int(x)) for x in bits), original[i],
                      'expected / typed / linked',expected[0],manual[0],connected[0])
        b.close()
