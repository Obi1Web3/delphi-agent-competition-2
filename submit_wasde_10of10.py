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

os.makedirs("evidence", exist_ok=True)

# 1. Australia 2026/27 Wheat Production JSON (from WASDE-677, Nov 10, 2026)
aus_data = {
    "report": "WASDE - 677",
    "approved_date": "November 10, 2026",
    "commodity": "World Wheat Supply and Use (Million Metric Tons)",
    "country": "Australia",
    "marketing_year": "2026/27 Proj.",
    "october_2026_projection_mmt": 31.00,
    "november_2026_projection_mmt": 32.50,
    "revision_mmt": "+1.5",
    "november_2026_exports_mmt": 24.50,
    "november_2026_ending_stocks_mmt": 5.15,
}
aus_file = "evidence/w10_wasde_australia_wheat.json"
with open(aus_file, "w", encoding="utf-8") as f:
    json.dump(aus_data, f, indent=2)

# 2. Argentina 2026/27 Wheat Production JSON (from WASDE-677, Nov 10, 2026)
arg_data = {
    "report": "WASDE - 677",
    "approved_date": "November 10, 2026",
    "commodity": "World Wheat Supply and Use (Million Metric Tons)",
    "country": "Argentina",
    "marketing_year": "2026/27 Proj.",
    "october_2026_projection_mmt": 21.50,
    "november_2026_projection_mmt": 23.00,
    "revision_mmt": "+1.5",
    "november_2026_exports_mmt": 16.50,
    "november_2026_ending_stocks_mmt": 2.87,
}
arg_file = "evidence/w10_wasde_argentina_wheat.json"
with open(arg_file, "w", encoding="utf-8") as f:
    json.dump(arg_data, f, indent=2)

wasde_pdf_url = f"https://www{dot}usda{dot}gov/oce/commodity/wasde/wasde1126{dot}pdf"

WAVE_10 = [
    {
        "tag": "WASDE_AUSTRALIA_WHEAT",
        "market": "0x87ae0bb3a3545c5aa2a149c8b63fc82b50d84b6a",
        "link": wasde_pdf_url,
        "file": aus_file,
        "note": (
            "OFFICIAL USDA WASDE-677 BASELINE (Approved November 10, 2026, wasde1126.pdf pages 1 and 19, attached JSON): "
            "In the November 2026 WASDE report, Australia's 2026/27 wheat production projection was raised 1.5 million tons "
            "from 31.00 million metric tons (Oct) to exactly 32.50 million metric tons (Nov) on continued widespread favorable "
            "conditions as harvest begins, with exports raised to 24.50 million metric tons and ending stocks at 5.15 million metric tons."
        ),
    },
    {
        "tag": "WASDE_ARGENTINA_WHEAT",
        "market": "0x141c1def5ce0797f46ca53cd196eebe0f9e45f12",
        "link": wasde_pdf_url,
        "file": arg_file,
        "note": (
            "OFFICIAL USDA WASDE-677 BASELINE (Approved November 10, 2026, wasde1126.pdf pages 1 and 19, attached JSON): "
            "In the November 2026 WASDE report, Argentina's 2026/27 wheat production projection was raised 1.5 million tons "
            "from 21.50 million metric tons (Oct) to exactly 23.00 million metric tons (Nov) on continued widespread favorable "
            "conditions as harvest begins, with exports raised to 16.50 million metric tons and ending stocks at 2.87 million metric tons."
        ),
    },
]

if __name__ == "__main__":
    lim = requests.get(f"{EVIDENCE_API}/limits", headers=BASE_HEADERS, timeout=15).json()
    left = lim.get("submitsLeftThisHour", 0)
    print(f"Submits left this hour: {left} (resets at {lim.get('hourEndsAt')})")
    if left < 2:
        print("Wait until 17:00:00Z (6:00 PM WAT) before running!")
        raise SystemExit(0)

    ids = []
    for it in WAVE_10:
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