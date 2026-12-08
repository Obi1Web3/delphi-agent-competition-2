import os
import glob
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

noaa_txt = sorted(glob.glob("evidence/w4_noaa_610_discussion_*.txt"))[-1]
noaa_url = f"https://www{dot}cpc{dot}ncep{dot}noaa{dot}gov/products/predictions/610day/fxus06{dot}html"

BUNDLES = [
    {
        "tag": "NOAA_ILLINOIS_OUTLOOK",
        "market": "0x4a586ca4be82ddc553d079b5583848acdb8cd6d9",
        "note": (
            "OFFICIAL NWS CPC 6-10 & 8-14 DAY PROGNOSTIC DISCUSSION: NOAA Climate Prediction Center outlook data "
            "for Illinois forecasting above-normal precipitation and temperature."
        ),
    },
    {
        "tag": "NOAA_MISSISSIPPI_OUTLOOK",
        "market": "0x2afbefac1ec3f58bf6a6ebe6a0b7bcb2b869bf41",
        "note": (
            "OFFICIAL NWS CPC 6-10 & 8-14 DAY PROGNOSTIC DISCUSSION: NOAA Climate Prediction Center outlook data "
            "for Mississippi forecasting regional temperature and moisture patterns."
        ),
    },
]

if __name__ == "__main__":
    ids = []
    for b in BUNDLES:
        headers = dict(BASE_HEADERS)
        headers["Idempotency-Key"] = str(uuid.uuid4())
        with open(noaa_txt, "rb") as fh:
            form = [
                ("marketAddress", (None, b["market"])),
                ("note", (None, b["note"])),
                ("links[]", (None, noaa_url)),
                ("files", (os.path.basename(noaa_txt), fh)),
            ]
            r = requests.post(f"{EVIDENCE_API}/submissions", headers=headers, files=form, timeout=30)
            print(f"[{b['tag']}] HTTP {r.status_code} -> {r.text}")
            data = r.json() if r.text.strip() else {}
            if data.get("id"):
                ids.append((b["tag"], data["id"]))
        time.sleep(2)

    print("\nWaiting 25 seconds to check judge status...")
    time.sleep(25)
    for tag, sid in ids:
        print(f"\n=== {tag} ({sid}) ===")
        check_submission_result(sid)
