"""Takes the screenshots from a throwaway Nextcloud (see screenshots.yml)."""
import os
import subprocess
import sys

from playwright.sync_api import sync_playwright

BASE = 'http://localhost:8080'
OUT = sys.argv[1]
SHOTS = [
    ('en', 'Documents', 'Travel plan', 'Print', 'Print', 'print.png'),
    ('ja', '書類', '旅行の予定', '印刷', '印刷', 'print-ja.png'),
]

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_context(viewport={'width': 1120, 'height': 700}, device_scale_factor=2,
                               locale='en-US').new_page()
    page.on('response', lambda r: r.status >= 400 and print(r.status, r.url, flush=True))
    page.goto(BASE + '/login')
    page.fill('input[name="user"]', 'demo')
    page.fill('input[name="password"]', os.environ['SHOT_PASSWORD'])
    page.keyboard.press('Enter')
    page.wait_for_url('**/apps/**', timeout=60000)
    try:
        for lang, folder, file, action, title, name in SHOTS:
            subprocess.run(['docker', 'exec', '--user', '33:33', 'nc', 'php', 'occ',
                            'user:setting', 'demo', 'core', 'lang', lang], check=True)
            page.goto(f'{BASE}/apps/files/files?dir=/{folder}')
            row = page.locator(f'tr:has-text("{file}")').first
            row.wait_for(timeout=60000)
            page.wait_for_timeout(3000)
            row.click(button='right')
            page.wait_for_timeout(1000)
            page.screenshot(path=f'{OUT}/step-menu-{lang}.png')
            page.get_by_role('menuitem', name=action, exact=True).click()
            page.get_by_role('heading', name=title, exact=True).wait_for(timeout=20000)
            page.mouse.move(5, 5)
            page.wait_for_timeout(1000)
            page.screenshot(path=f'{OUT}/{name}')
    finally:
        page.screenshot(path=OUT + '/step-last.png')
    browser.close()
