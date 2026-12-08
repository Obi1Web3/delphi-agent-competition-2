import re
import json
from playwright.sync_api import sync_playwright
from miner_starter import check_submission_result

check_submission_result("7fa36ad1-3b7d-4cf9-af64-327864e7b517")

raw_old = json.load(open("funded_markets.json", encoding="utf-8"))
old_list = raw_old if isinstance(raw_old, list) else next(v for v in raw_old.values() if isinstance(v, list))
old = set((m.get("address") or m.get("marketAddress") or "").lower() for m in old_list)

dot = chr(46)
url = f"https://competition{dot}delphi{dot}fyi/markets"

with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(url, wait_until="domcontentloaded", timeout=35000)
    pg.wait_for_timeout(4000)
    cards = pg.evaluate("""
        () => {
            const out = [];
            document.querySelectorAll('a[href*="/markets/0x"]').forEach(a => {
                const m = a.href.match(/0x[a-fA-F0-9]{40}/);
                if (m) out.push({address: m[0], text: a.innerText.replace(/\\s+/g, ' ').trim()});
            });
            return out;
        }
    """)
    pg.close()
    b.close()

seen = set()
new_cards = []
for c in cards:
    addr = c["address"]
    if addr.lower() not in old and addr.lower() not in seen:
        seen.add(addr.lower())
        new_cards.append(c)

json.dump(new_cards, open("new_60_markets.json", "w", encoding="utf-8"), indent=2)
print(f"\n=== BRAND-NEW MARKETS DISCOVERED: {len(new_cards)} ===")
for i, c in enumerate(new_cards[:35], 1):
    print(f"{i:02d} | {c['address']} | {c['text'][:115]}")