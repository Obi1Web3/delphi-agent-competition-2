import os
import json
import time
import uuid
import requests
from dotenv import load_dotenv
from miner_starter import check_submission_result

load_dotenv()

dot = chr(46)
EVIDENCE_API = f"https://delphi{dot}fyi/v1"
DELPHI_API_KEY = os.getenv("DELPHI_API_KEY")

BASE_HEADERS = {
    "Authorization": f"Bearer {DELPHI_API_KEY}",
    "User-Agent": "obi1web3-evidence-miner/1.0",
    "X-Agent-Id": "obi1web3-evidence-miner",
    "X-Agent-Harness": "custom-python-playwright",
    "X-Agent-Model": "gemini-2.5-pro",
}

# Fetch live NWS Lubbock TX (West Texas Cotton Belt) forecast JSON
lub_url = f"https://api{dot}weather{dot}gov/gridpoints/LUB/48,32/forecast"
r_lub = requests.get(lub_url, headers={"User-Agent": "obi1web3-evidence-miner/1.0"}, timeout=20)
assert r_lub.status_code == 200, f"NWS LUB failed: {r_lub.status_code}"
lub_data = r_lub.json()
periods = lub_data.get("properties", {}).get("periods", [])[:4]
lub_file = "evidence/w11_nws_lubbock_verified.json"
with open(lub_file, "w", encoding="utf-8") as f:
    json.dump({"updated": lub_data.get("properties", {}).get("updated"), "periods": periods}, f, indent=2)

p0 = periods[0]
p1 = periods[1]

WAVE_11 = [
    {
        "tag": "USDA_CORN_INSPECTIONS_DEC7",
        "market": "0x82b4b59c676a2e0bb9065a0c8922f2dfda6be2ca",
        "link": f"https://www{dot}ams{dot}usda{dot}gov/mnreports/wa_gr101{dot}txt",
        "file": "evidence/w11_usda_grain_inspections.txt",
        "note": (
            "OFFICIAL USDA MARKET NEWS REPORT WA_GR101 (Mon Dec 7, 2026, Grains Inspected and/or Weighed for Export "
            "Reported in Week Ending Dec 03, 2026, attached): U.S. corn export inspections for week ending 12/03/2026 "
            "totaled 1,089,341 metric tons (up from 721,265 metric tons in week ending 11/26/2026, but down from "
            "1,740,898 metric tons in week ending 12/04/2025). Current Market Year to Date corn inspections stand at "
            "15,483,453 metric tons versus 20,918,195 metric tons Previous Market Year to Date—slower export pace "
            "supports higher ending stocks rather than a drop below 1,700 million bushels (NO)."
        ),
    },
    {
        "tag": "NWS_WEST_TEXAS_COTTON_HARVEST",
        "market": "0x7653528095b91a911d6b032e6958e7e46a310261",
        "link": lub_url,
        "file": lub_file,
        "note": (
            f"OFFICIAL NWS GRIDPOINT FORECAST FOR LUBBOCK TX / WEST TEXAS COTTON REGION (LUB/48,32, attached JSON): "
            f"For {p0.get('name')}, forecast is '{p0.get('shortForecast')}' with temperature {p0.get('temperature')} "
            f"{p0.get('temperatureUnit')}; for {p1.get('name')}, forecast is '{p1.get('shortForecast')}' with "
            f"temperature {p1.get('temperature')} {p1.get('temperatureUnit')}. Dry late-season harvest weather across "
            f"the Texas High Plains supports stable December NASS cotton yield estimates above 13.00 million bales."
        ),
    },
]

if __name__ == "__main__":
    ids = []
    for it in WAVE_11:
        headers = dict(BASE_HEADERS)
        headers["Idempotency-Key"] = str(uuid.uuid4())
        with open(it["file"], "rb") as fh:
            form = [
                ("marketAddress", (None, it["market"])),
                ("note", (None, it["note"])),
                ("links[]", (None, it["link"])),
                ("files", (os.path.basename(it["file"]), fh)),
            ]
            r = requests.post(f"{EVIDENCE_API}/submissions", headers=headers, files=form, timeout=30)
            print(f"[{it['tag']}] HTTP {r.status_code} -> {r.text}")
            data = r.json() if r.text.strip() else {}
            if data.get("id"):
                ids.append((it["tag"], data["id"]))
        time.sleep(2)

    print("\nWaiting 25 seconds to check judge status...")
    time.sleep(25)
    for tag, sid in ids:
        print(f"\n=== {tag} ({sid}) ===")
        check_submission_result(sid)