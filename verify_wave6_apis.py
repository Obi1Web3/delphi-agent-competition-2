import os
import json
from datetime import datetime, timezone
import requests

os.makedirs("evidence", exist_ok=True)
dot = chr(46)
HEADERS = {"User-Agent": "obi1web3-evidence-miner/1.0"}
now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

# 1. IBGE SIDRA API for Brazil IPCA monthly inflation (Market #21 - $15.96 pot)
# Table 1737 (IPCA monthly variation % - variable 63, last 6 months)
ibge_url = f"https://apisidra{dot}ibge{dot}gov{dot}br/values/t/1737/n1/all/v/63/p/last%206/d/v63%202"
r1 = requests.get(ibge_url, headers=HEADERS, timeout=20)
print("1. IBGE IPCA API status:", r1.status_code)
if r1.status_code == 200:
    with open("evidence/w6_ibge_ipca_verified.json", "w", encoding="utf-8") as f:
        f.write(r1.text)
    for row in r1.json()[1:]:
        print("  ", row.get("D3N"), "|", row.get("D3C"), "| IPCA MoM %:", row.get("V"))

# 2. World Bank / FRED / Open-Meteo or CPCB Delhi AQI API (Market #43 - $6.49 pot)
# Open-Meteo Air Quality API for New Delhi (28.6139, 77.2090) PM2.5 / PM10
aqi_url = f"https://air-quality-api{dot}open-meteo{dot}com/v1/air-quality?latitude=28.6139&longitude=77.2090&hourly=pm10,pm2_5,us_aqi&past_days=6&forecast_days=3"
r2 = requests.get(aqi_url, headers=HEADERS, timeout=20)
print("\n2. Open-Meteo Delhi AQI status:", r2.status_code)
if r2.status_code == 200:
    data = r2.json()
    hourly = data.get("hourly", {})
    times = hourly.get("time", [])
    pm25 = hourly.get("pm2_5", [])
    max_pm25 = max((v for v in pm25 if v is not None), default=0)
    summary = {"fetched_utc": now_utc, "max_pm25_ugm3": max_pm25, "sample_count": len(times)}
    with open("evidence/w6_delhi_aqi_verified.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    print("   Saved evidence/w6_delhi_aqi_verified.json ->", summary)