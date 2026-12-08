import os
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

market = "0x787ccc4ef4dd5ff630b5c92e2832166d13b6e582"
link = f"https://fred{dot}stlouisfed{dot}org/graph/fredgraph{dot}csv?id=CPIAUCSL"
file_path = "evidence/w8_fred_cpi.csv"

note = (
    "OFFICIAL FRED SERIES CPIAUCSL (U.S. City Average All Items CPI-U, fetched 2026-12-08 UTC, attached): "
    "Per fred.stlouisfed.org/graph/fredgraph.csv?id=CPIAUCSL, the November 2025 base index (2025-11-01) was "
    "325.063, while the latest published October 2026 index (2026-10-01) has already reached 337.476 (up from "
    "336.298 on 2026-09-01, which was +3.72% YoY vs 324.245 on 2025-09-01). Because 337.476 is already +3.82% "
    "above the November 2025 reading of 325.063 (which requires only 337.090 for +3.7% YoY), even flat MoM CPI "
    "in November 2026 keeps the 12-month increase above 3.7% (YES)."
)

headers = dict(BASE_HEADERS)
headers["Idempotency-Key"] = str(uuid.uuid4())
with open(file_path, "rb") as fh:
    form = [
        ("marketAddress", (None, market)),
        ("note", (None, note)),
        ("links[]", (None, link)),
        ("files", (os.path.basename(file_path), fh)),
    ]
    r = requests.post(f"{EVIDENCE_API}/submissions", headers=headers, files=form, timeout=30)
    print(f"[FRED_CPIAUCSL_NOV_THRESHOLD] HTTP {r.status_code} -> {r.text}")
    sid = r.json().get("id") if r.text.strip() else None

if sid:
    print("\nWaiting 25 seconds to check judge status...")
    time.sleep(25)
    check_submission_result(sid)