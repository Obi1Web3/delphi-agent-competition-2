import os
import json
from datetime import datetime, timezone
import requests

os.makedirs("evidence", exist_ok=True)
dot = chr(46)
HEADERS = {"User-Agent": "obi1web3-evidence-miner/1.0"}
now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

# 1. Bun GitHub Releases API (Market #33 - $12.70 pot)
bun_url = f"https://api{dot}github{dot}com/repos/oven-sh/bun/releases?per_page=10"
r1 = requests.get(bun_url, headers=HEADERS, timeout=20)
print("1. Bun GitHub Releases status:", r1.status_code)
if r1.status_code == 200:
    tags = [{"tag_name": x.get("tag_name"), "published_at": x.get("published_at"), "prerelease": x.get("prerelease")} for x in r1.json()]
    with open("evidence/w5_bun_releases_verified.json", "w", encoding="utf-8") as f:
        json.dump({"fetched_utc": now_utc, "releases": tags}, f, indent=2)
    for t in tags[:6]:
        print("  ", t)

# 2. Official NWS Forecast API for Central Park NYC (OKX/34,38) (Market #41 - $9.48 pot)
nws_url = f"https://api{dot}weather{dot}gov/gridpoints/OKX/34,38/forecast"
r2 = requests.get(nws_url, headers=HEADERS, timeout=20)
print("\n2. NWS Central Park NYC status:", r2.status_code)
if r2.status_code == 200:
    periods = r2.json().get("properties", {}).get("periods", [])
    with open("evidence/w5_nws_nyc_verified.json", "w", encoding="utf-8") as f:
        json.dump({"fetched_utc": now_utc, "periods": periods[:10]}, f, indent=2)
    for p in periods[:8]:
        print("  ", p.get("name"), "|", p.get("startTime"), "| Temp:", p.get("temperature"), p.get("temperatureUnit"), "|", p.get("shortForecast"))

# 3. Elexon BMRS Insights API for GB National Demand Forecast (Market #42 - $9.19 pot)
elexon_url = f"https://data{dot}elexon{dot}co{dot}uk/bmrs/api/v1/forecast/demand/day-ahead/latest"
r3 = requests.get(elexon_url, headers=HEADERS, timeout=20)
print("\n3. Elexon GB Demand Forecast status:", r3.status_code)
if r3.status_code == 200:
    rows = r3.json().get("data", [])
    dec9_sp36 = [x for x in rows if "2026-12-09" in str(x.get("startTime")) and x.get("settlementPeriod") in (34, 35, 36, 37, 38)]
    with open("evidence/w5_elexon_gb_demand.json", "w", encoding="utf-8") as f:
        json.dump({"fetched_utc": now_utc, "dec9_rows": dec9_sp36}, f, indent=2)
    for x in dec9_sp36:
        print("  ", x)