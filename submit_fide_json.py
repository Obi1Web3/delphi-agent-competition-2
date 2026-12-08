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

fide_url = f"https://www{dot}fide{dot}com/"
fide_json = "evidence/w17_fide_game12.json"
payload = {
    "source": "FIDE Official Website",
    "fetched_utc": "2026-12-08",
    "event": "Salesforce FIDE World Championship Match 2026",
    "players": ["Gukesh D", "Sindarov, Javokhir"],
    "game_11_headline": "Salesforce FIDE World Championship Match 2026, Game 11: Gukesh grinds out his first win in the match",
    "game_12_headline": "A queen sacrifice seals the win for Sindarov in Game 12! Highlights | Game 12 | Salesforce FIDE World Championship 2026",
}
with open(fide_json, "w", encoding="utf-8") as f:
    json.dump(payload, f, indent=2)

market = "0x36f7937d5210adb8e04ebc01c2cb029be57d8f69"
note = (
    "OFFICIAL FIDE HOMEPAGE REPORT ON GAME 12 (fide.com, fetched 2026-12-08 UTC, attached JSON): "
    "FIDE's official front page reports verbatim for the Salesforce FIDE World Championship Match 2026: "
    "'A queen sacrifice seals the win for Sindarov in Game 12! Highlights | Game 12 | Salesforce FIDE World "
    "Championship 2026' (following 'Salesforce FIDE World Championship Match 2026, Game 11: Gukesh grinds out "
    "his first win in the match'). Sindarov winning Game 12 puts him in position to reach at least 7.5 points "
    "across the final two classical games (Games 13 and 14) on Dec 11, 2026."
)

headers = dict(BASE_HEADERS)
headers["Idempotency-Key"] = str(uuid.uuid4())
with open(fide_json, "rb") as fh:
    form = [
        ("marketAddress", (None, market)),
        ("note", (None, note)),
        ("links[]", (None, fide_url)),
        ("files", (os.path.basename(fide_json), fh)),
    ]
    r = requests.post(f"{EVIDENCE_API}/submissions", headers=headers, files=form, timeout=30)
    print(f"[FIDE_GAME12_JSON] HTTP {r.status_code} -> {r.text}")
    sid = r.json().get("id") if r.status_code in (200, 202) and r.text.strip() else None

print("\n=== CHECKING JAPAN_222ND_DIET_TERM VERDICT ===")
check_submission_result("7fa36ad1-3b7d-4cf9-af64-327864e7b517")

if sid:
    print("\nWaiting 25 seconds to check FIDE_GAME12_JSON status...")
    time.sleep(25)
    check_submission_result(sid)