import os
import json
from datetime import datetime, timezone
import requests
from playwright.sync_api import sync_playwright

os.makedirs("evidence", exist_ok=True)
dot = chr(46)
ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%SZ")
HEADERS = {"User-Agent": "obi1web3-evidence-miner/1.0"}

# 1. Riigikogu Open Data API for Draft 1037 SE (Market #39 - $10.36 pot)
rk_api = f"https://api{dot}riigikogu{dot}ee/api/drafts?search=1037"
r1 = requests.get(rk_api, headers=HEADERS, timeout=20)
print("1. Riigikogu API status:", r1.status_code, "| len:", len(r1.text))
if r1.status_code == 200 and r1.text.strip():
    with open("evidence/w9_riigikogu_1037.json", "w", encoding="utf-8") as f:
        f.write(r1.text)
    print("   Saved w9_riigikogu_1037.json ->", r1.text[:350])

# 2. Japan House of Councillors (Sangiin) Schedule PNG (Market #35 - $11.62 pot)
sg_url = f"https://www{dot}sangiin{dot}go{dot}jp/eng/index{dot}htm"
png_path = f"evidence/w9_sangiin_{ts}.png"
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    try:
        pg.goto(sg_url, wait_until="domcontentloaded", timeout=35000)
        pg.wait_for_timeout(2500)
        pg.screenshot(path=png_path)
        txt = pg.inner_text("body")
        print("\n2. Sangiin PNG saved:", png_path, "| len:", len(txt))
        for line in txt.splitlines():
            if any(w in line.lower() for w in ("session", "diet", "plenary", "december", "2026", "bill", "tax")):
                print("  ", line.strip()[:140])
    except Exception as e:
        print("Sangiin error:", e)
    finally:
        pg.close()
        b.close()