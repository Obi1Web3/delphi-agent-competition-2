import os
import csv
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

with open("evidence/w8_fred_cpi.csv", encoding="utf-8") as cf:
    rows = list(csv.DictReader(cf))
cpi_json = "evidence/w9_fred_cpi.json"
with open(cpi_json, "w", encoding="utf-8") as jf:
    json.dump({"series_id": "CPIAUCSL", "observations": rows}, jf, indent=2)

market = "0x787ccc4ef4dd5ff630b5c92e2832166d13b6e582"
link = f"https://fred{dot}stlouisfed{dot}org/series/CPIAUCSL"
note = (
    "VERIFIED FRED SERIES CPIAUCSL OBSERVATIONS (attached JSON): In the official CPIAUCSL observation table, "
    "the 2025-11-01 index value is 325.063, while the 2026-10-01 index value is 337.476 (up from 336.298 on "
    "2026-09-01 vs 324.245 on 2025-09-01). Because 337.476 is already +3.82% above the 2025-11-01 base of "
    "325.063 (above the 337.090 level required for +3.7% YoY), even zero monthly change in November 2026 keeps "
    "the 12-month increase above 3.7% (YES)."
)

headers = dict(BASE_HEADERS)
headers["Idempotency-Key"] = str(uuid.uuid4())
with open(cpi_json, "rb") as fh:
    form = [
        ("marketAddress", (None, market)),
        ("note", (None, note)),
        ("links[]", (None, link)),
        ("files", (os.path.basename(cpi_json), fh)),
    ]
    r = requests.post(f"{EVIDENCE_API}/submissions", headers=headers, files=form, timeout=30)
    print(f"[FRED_CPI_JSON] HTTP {r.status_code} -> {r.text}")
    sid = r.json().get("id") if r.text.strip() else None

print("\n=== CHECKING FRED_KOREA_EXPORTS_JSON VERDICT ===")
check_submission_result("6947a28e-9cb7-4b49-bf2f-9a49c0973ec7")

if sid:
    print("\nWaiting 25 seconds for FRED_CPI_JSON verdict...")
    time.sleep(25)
    check_submission_result(sid)