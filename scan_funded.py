import os
import re
import json
import time
import requests
from dotenv import load_dotenv
from playwright.sync_api import sync_playwright

load_dotenv()

k = os.getenv("DELPHI_API_KEY")
h = {"Authorization": f"Bearer {k}", "User-Agent": "obi1web3-evidence-miner/1.0"}
base_v1 = "https://" + "delphi.fyi" + "/v1/" + "markets/"
base_api = "https://" + "api.delphi.fyi" + "/markets/"

with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page()
    pg.goto("https://" + "competition.delphi.fyi" + "/markets", wait_until="networkidle", timeout=35000)
    pg.wait_for_timeout(3000)
    addrs = sorted(set(re.findall(r"0x[a-fA-F0-9]{40}", pg.content())))
    b.close()

print(f"Scanning {len(addrs)} addresses from competition.delphi.fyi/markets...\n")

funded = []
open_all = []

for a in addrs:
    r = requests.get(base_v1 + a + "/entry-state", headers=h, timeout=10)
    if r.status_code != 200 or not r.text.strip():
        continue
    es = r.json()
    if not es.get("canSubmit"):
        continue

    pot_usdc = int(es.get("judgementPotRemainingBaseUnits") or 0) / 1_000_000
    slots = es.get("remainingOnMarket", 3)

    mr = requests.get(base_api + a, headers={"x-api-key": k, "User-Agent": "obi1web3/1.0"}, timeout=10)
    mdata = mr.json() if (mr.status_code == 200 and mr.text.strip()) else {}
    q = (mdata.get("metadata") or {}).get("question") or mdata.get("question") or "(check competition page)"
    cat = mdata.get("category") or "N/A"
    settles = mdata.get("settlesAt") or "N/A"

    row = {
        "potUSDC": round(pot_usdc, 4),
        "slotsLeft": slots,
        "marketAddress": a,
        "category": cat,
        "settlesAt": settles,
        "question": q,
    }
    open_all.append(row)
    if pot_usdc > 0:
        funded.append(row)
    time.sleep(0.1)

funded.sort(key=lambda x: (-x["potUSDC"], x["settlesAt"]))
open_all.sort(key=lambda x: (-x["potUSDC"], x["settlesAt"]))

with open("funded_markets.json", "w", encoding="utf-8") as f:
    json.dump({"funded": funded, "all_open": open_all}, f, indent=2)

print(f"=== {len(funded)} FUNDED OPEN MARKETS (Out of {len(open_all)} Open) ===\n")
for idx, x in enumerate(funded, 1):
    print(f"{idx:02d}. ${x['potUSDC']:.2f} USDC.e | Slots: {x['slotsLeft']}/3 | {x['marketAddress']} | [{x['category']}]")
    print(f"    Settles: {x['settlesAt']}")
    print(f"    Q: {x['question']}\n")