import os
from datetime import datetime, timezone
from playwright.sync_api import sync_playwright

os.makedirs("evidence", exist_ok=True)
dot = chr(46)
ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%SZ")

PAGES = [
    ("fide_news", f"https://www{dot}fide{dot}com/news"),
    ("zurich_487", f"https://www{dot}gemeinderat-zuerich{dot}ch/geschaefte?search=2026/487"),
]

with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    for tag, url in PAGES:
        png = f"evidence/w8_{tag}_{ts}.png"
        pg = b.new_page(viewport={"width": 1280, "height": 900})
        try:
            pg.goto(url, wait_until="domcontentloaded", timeout=35000)
            pg.wait_for_timeout(3000)
            pg.screenshot(path=png)
            txt = pg.inner_text("body")
            with open(f"evidence/w8_{tag}_{ts}.txt", "w", encoding="utf-8") as f:
                f.write(txt)
            print(f"\n=== {tag} ({png}) | len={len(txt)} ===")
            for line in txt.splitlines():
                if any(w in line.lower() for w in ("game 12", "gukesh", "sindarov", "2026/487", "budget", "kommission", "antrag", "rpk")):
                    print("  ", line.strip()[:140])
        except Exception as e:
            print(f"Error on {tag}: {e}")
        finally:
            pg.close()
    b.close()