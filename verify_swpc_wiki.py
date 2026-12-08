import os
import json
from datetime import datetime, timezone
import requests

os.makedirs("evidence", exist_ok=True)
dot = chr(46)
HEADERS = {"User-Agent": "obi1web3-evidence-miner/1.0"}
now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

# 1. NOAA SWPC Planetary K-index JSON (Dec 5 - Dec 10, 2026)
kp_url = f"https://services{dot}swpc{dot}noaa{dot}gov/products/noaa-planetary-k-index{dot}json"
r_kp = requests.get(kp_url, headers=HEADERS, timeout=20)
print("1. NOAA SWPC Kp status:", r_kp.status_code)
if r_kp.status_code == 200:
    rows = r_kp.json()
    header = list(rows[0].keys()) if isinstance(rows[0], dict) else rows[0]
    dec5_plus = [r for r in rows if str(r.get("time_tag") if isinstance(r, dict) else r[0]) >= "2026-12-05"]
    with open("evidence/w4_swpc_kp_verified.json", "w", encoding="utf-8") as f:
        json.dump({"fetched_utc": now_utc, "header": header, "dec5_plus_rows": dec5_plus}, f, indent=2)
    print("   Rows since Dec 5:", len(dec5_plus))
    for r in dec5_plus[-12:]:
        print("  ", r)
    max_kp = max((float(r.get("Kp") if isinstance(r, dict) else r[1]) for r in dec5_plus), default=0.0)
    print("   MAX Kp observed since Dec 5:", max_kp)

# 2. NOAA SWPC 3-Day Geomagnetic Forecast
fc_url = f"https://services{dot}swpc{dot}noaa{dot}gov/text/3-day-forecast{dot}txt"
r_fc = requests.get(fc_url, headers=HEADERS, timeout=20)
print("\n2. NOAA SWPC 3-Day Forecast status:", r_fc.status_code)
if r_fc.status_code == 200:
    with open("evidence/w4_swpc_3day_forecast.txt", "w", encoding="utf-8") as f:
        f.write(r_fc.text)
    for line in r_fc.text.splitlines()[:35]:
        print("  ", line)

# 3. English Wikipedia Live Siteinfo Statistics API
wiki_url = f"https://en{dot}wikipedia{dot}org/w/api{dot}php?action=query&meta=siteinfo&siprop=statistics&format=json"
r_wk = requests.get(wiki_url, headers=HEADERS, timeout=20)
print("\n3. Wikipedia Siteinfo status:", r_wk.status_code)
if r_wk.status_code == 200:
    stats = r_wk.json().get("query", {}).get("statistics", {})
    payload = {"fetched_utc": now_utc, "statistics": stats}
    with open("evidence/w4_wiki_siteinfo_verified.json", "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    print("   Saved evidence/w4_wiki_siteinfo_verified.json ->", payload)
