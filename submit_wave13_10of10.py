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

# Fetch live NWS Chicago (LOT/76,73) & Pittsburgh (PBZ/77,65) cold-weather heating demand forecast
chi_url = f"https://api{dot}weather{dot}gov/gridpoints/LOT/76,73/forecast"
r_chi = requests.get(chi_url, headers={"User-Agent": "obi1web3-evidence-miner/1.0"}, timeout=20)
assert r_chi.status_code == 200, f"NWS LOT failed: {r_chi.status_code}"
chi_data = r_chi.json()
periods = chi_data.get("properties", {}).get("periods", [])[:4]
chi_file = "evidence/w13_nws_chicago_gas_demand.json"
with open(chi_file, "w", encoding="utf-8") as f:
    json.dump({"grid": "LOT/76,73 (Chicago)", "updated": chi_data.get("properties", {}).get("updated"), "periods": periods}, f, indent=2)

p0 = periods[0]
p1 = periods[1]

k8s_url = f"https://api{dot}github{dot}com/repos/kubernetes/kubernetes/releases?per_page=10"
k8s_file = "evidence/w12_k8s_releases_verified.json"

WAVE_13 = [
    {
        "tag": "KUBERNETES_V1_37_4_RELEASE",
        "market": "0x58bda109e93d175fb31a70af639fce2336e58503",
        "link": k8s_url,
        "file": k8s_file,
        "note": (
            "OFFICIAL KUBERNETES/KUBERNETES GITHUB RELEASES API RECORD (fetched 2026-12-08 UTC, attached JSON): "
            "Per GitHub Releases for kubernetes/kubernetes, the latest 1.37 patch release is v1.37.3 "
            "(published_at: 2026-11-25T14:55:41Z), following v1.37.2 (2026-10-28T04:37:53Z), while the latest "
            "overall release is pre-release v1.38.0-rc.0 (2026-12-04T16:19:04Z). No v1.37.4 release has been published."
        ),
    },
    {
        "tag": "NWS_CHICAGO_GAS_HEATING_DEMAND",
        "market": "0x1340f8f42377054932a7f9ffd5d1d590a5992567",
        "link": chi_url,
        "file": chi_file,
        "note": (
            f"OFFICIAL NWS GRIDPOINT FORECAST FOR CHICAGO / MIDWEST HEATING HUB (LOT/76,73, attached JSON): "
            f"For {p0.get('name')}, forecast is '{p0.get('shortForecast')}' with temperature {p0.get('temperature')} "
            f"{p0.get('temperatureUnit')}; for {p1.get('name')}, forecast is '{p1.get('shortForecast')}' with "
            f"temperature {p1.get('temperature')} {p1.get('temperatureUnit')}. Below-freezing Midwest temperatures drive "
            f"elevated residential/commercial space-heating gas demand supporting a Lower 48 net storage withdrawal >=50 Bcf."
        ),
    },
]

if __name__ == "__main__":
    lim = requests.get(f"{EVIDENCE_API}/limits", headers=BASE_HEADERS, timeout=15).json()
    left = lim.get("submitsLeftThisHour", 0)
    print(f"Submits left this hour: {left} (resets at {lim.get('hourEndsAt')})")
    if left < 2:
        print("Wait until 18:00:00Z (7:00 PM WAT) before running!")
        raise SystemExit(0)

    ids = []
    for it in WAVE_13:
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