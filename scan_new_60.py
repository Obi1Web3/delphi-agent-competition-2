import re
import json
import requests
from miner_starter import check_submission_result

check_submission_result("7fa36ad1-3b7d-4cf9-af64-327864e7b517")

dot = chr(46)
html = requests.get(f"https://competition{dot}delphi{dot}fyi/markets", headers={"User-Agent": "obi1web3/1.0"}, timeout=20).text

raw_old = json.load(open("funded_markets.json", encoding="utf-8"))
old_list = raw_old if isinstance(raw_old, list) else next(v for v in raw_old.values() if isinstance(v, list))
old = set(m.get("address") or m.get("marketAddress") for m in old_list)

pairs = re.findall(r'(0x[a-fA-F0-9]{40})[^A-Za-z0-9]{1,120}([A-Z][^<>"\\]{18,160}\?)', html)
seen = set()
new_p = [(a, q) for a, q in pairs if a not in old and not (a in seen or seen.add(a))]

json.dump([{"address": a, "question": q} for a, q in new_p], open("new_60_markets.json", "w", encoding="utf-8"), indent=2)
print(f"\n=== BRAND-NEW MARKETS FOUND: {len(new_p)} ===")
for i, (a, q) in enumerate(new_p[:30], 1):
    print(f"{i:02d} | {a} | {q[:105]}")