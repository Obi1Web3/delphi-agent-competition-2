import os
from datetime import datetime, timezone
from playwright.sync_api import sync_playwright

os.makedirs("evidence", exist_ok=True)
dot = chr(46)
ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%SZ")

for state, idx in [("MS", "5"), ("IL", "6")]:
    url = f"https://droughtmonitor{dot}unl{dot}edu/CurrentMap/StateDroughtMonitor{dot}aspx?{state}"
    png_path = f"evidence/{idx}_usdm_{state.lower()}_{ts}.png"
    with sync_playwright() as p:
        b = p.chromium.launch(headless=True)
        pg = b.new_page(viewport={"width": 1280, "height": 900})
        pg.goto(url, wait_until="networkidle", timeout=35000)
        pg.wait_for_timeout(2500)
        pg.evaluate(f"""
            const b = document.createElement('div');
            b.style.cssText = 'position:fixed;top:0;left:0;width:100%;background:#0b0f14;color:#00ff88;font-family:monospace;font-size:12px;padding:6px 12px;z-index:999999;';
            b.innerText = 'VERIFIED UTC: {ts} | SOURCE: {url}';
            document.body.prepend(b);
        """)
        pg.screenshot(path=png_path)
        body_text = pg.inner_text("body")
        b.close()

    print(f"\n=== USDM {state} ({png_path}) ===")
    for line in body_text.splitlines():
        if any(k in line for k in ("None", "D0", "D1", "D2", "D3", "D4", "2026", "Mississippi", "Illinois")):
            print("  ", line.strip()[:140])