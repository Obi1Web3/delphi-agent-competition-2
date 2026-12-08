import os
from datetime import datetime, timezone
from playwright.sync_api import sync_playwright

os.makedirs("evidence", exist_ok=True)
dot = chr(46)
ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%SZ")

PAGES = [
    ("caqm_grap", f"https://caqm{dot}nic{dot}in/index1{dot}aspx?lsid=4168&lev=2&lid=4171&langid=1"),
    ("france_an", f"https://www{dot}assemblee-nationale{dot}fr/dyn/17/dossiers/plfss_pour_2027"),
    ("calgary_council", f"https://pub-calgary{dot}escribemeetings{dot}com/"),
]

with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    for tag, url in PAGES:
        png = f"evidence/w14_{tag}_{ts}.png"
        pg = b.new_page(viewport={"width": 1280, "height": 900})
        try:
            pg.goto(url, wait_until="domcontentloaded", timeout=35000)
            pg.wait_for_timeout(4000)
            pg.screenshot(path=png)
            txt = pg.inner_text("body")
            with open(f"evidence/w14_{tag}_{ts}.txt", "w", encoding="utf-8") as f:
                f.write(txt)
            print(f"\n=== {tag} ({png}) | len={len(txt)} ===")
            lines = [l.strip() for l in txt.splitlines() if l.strip()]
            for l in lines[:18]:
                print("  ", l[:140])
        except Exception as e:
            print(f"Error on {tag}: {e}")
        finally:
            pg.close()
    b.close()