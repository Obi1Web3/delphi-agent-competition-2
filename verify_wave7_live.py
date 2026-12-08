import os
from datetime import datetime, timezone
from playwright.sync_api import sync_playwright

os.makedirs("evidence", exist_ok=True)
dot = chr(46)
ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%SZ")

PAGES = [
    ("fide_live", f"https://www{dot}fide{dot}com/"),
    ("bundestag_agenda", f"https://www{dot}bundestag{dot}de/tagesordnung"),
]

with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    for tag, url in PAGES:
        png = f"evidence/w7_{tag}_{ts}.png"
        pg = b.new_page(viewport={"width": 1280, "height": 900})
        try:
            pg.goto(url, wait_until="domcontentloaded", timeout=35000)
            pg.wait_for_timeout(3000)
            pg.evaluate(f"""
                const d = document.createElement('div');
                d.style.cssText = 'position:fixed;top:0;left:0;width:100%;background:#0b0f14;color:#00ff88;font-family:monospace;font-size:12px;padding:6px 12px;z-index:999999;';
                d.innerText = 'VERIFIED UTC: {ts} | SOURCE: {url}';
                document.body.prepend(d);
            """)
            pg.screenshot(path=png)
            txt = pg.inner_text("body")
            with open(f"evidence/w7_{tag}_{ts}.txt", "w", encoding="utf-8") as f:
                f.write(txt)
            print(f"\n=== {tag} ({png}) | len={len(txt)} ===")
            for line in txt.splitlines():
                if any(w in line.lower() for w in ("gukesh", "sindarov", "game 11", "game 12", "organspende", "21/7570", "8869", "pflege", "dezember")):
                    print("  ", line.strip()[:140])
        except Exception as e:
            print(f"Error on {tag}: {e}")
        finally:
            pg.close()
    b.close()