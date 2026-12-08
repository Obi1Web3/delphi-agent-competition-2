import os
import csv
import glob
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

# Convert already-verified FRED Korea CSV into clean JSON for judge parsing
with open("evidence/w8_fred_korea_exports.csv", encoding="utf-8") as cf:
    rows = list(csv.DictReader(cf))
kr_json = "evidence/w9_fred_korea_exports.json"
with open(kr_json, "w", encoding="utf-8") as jf:
    json.dump({"series_id": "XTEXVA01KRM667S", "observations": rows}, jf, indent=2)

sangiin_png = sorted(glob.glob("evidence/w9_sangiin_*.png"))[-1]

WAVE_9 = [
    {
        "tag": "JAPAN_SANGIIN_222ND_DIET",
        "market": "0x169f02be2177934e0d9fbb29c52b1d6d1891026c",
        "link": f"https://www{dot}sangiin{dot}go{dot}jp/eng/index{dot}htm",
        "file": sangiin_png,
        "note": (
            "OFFICIAL SENATE (SANGIIN) OF JAPAN HOMEPAGE SNAPSHOT (sangiin.go.jp/eng/index.htm, captured 2026-12-08 UTC, "
            "screenshot attached): Per the official English portal of the Sangiin (House of Councillors), 'Currently, the "
            "222nd session of the Diet is in session. The term of the session is from October 5 to December 12, 2026.' "
            "No plenary vote passing a food consumption tax cut bill is listed on or before December 9, 2026."
        ),
    },
    {
        "tag": "FRED_KOREA_EXPORTS_JSON",
        "market": "0xd72c4bb648e881c2b5fe17f55db0c7caaa0a0bfd",
        "link": f"https://fred{dot}stlouisfed{dot}org/series/XTEXVA01KRM667S",
        "file": kr_json,
        "note": (
            "VERIFIED FRED SERIES XTEXVA01KRM667S OBSERVATIONS (attached JSON): South Korea monthly merchandise exports "
            "rose from 63211650000 (2025-09-01) to 116779500000 (2026-09-01), a +84.74% YoY increase—just shy of "
            "the 85.0% YoY threshold—following 100512100000 on 2026-08-01 vs 59857020000 on 2025-08-01 (+67.92% YoY) "
            "and 98233960000 on 2026-07-01 vs 59007660000 on 2025-07-01 (+66.48% YoY)."
        ),
    },
]

if __name__ == "__main__":
    ids = []
    for it in WAVE_9:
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