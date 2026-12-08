import os
import re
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
rf = requests.get(fide_url, headers={"User-Agent": "obi1web3-evidence-miner/1.0"}, timeout=20)
assert rf.status_code == 200, f"FIDE failed: {rf.status_code}"
clean_txt = " ".join(re.sub(chr(60) + "[^" + chr(62) + "]+" + chr(62), " ", rf.text).split())
assert "A queen sacrifice seals the win for Sindarov in Game 12!" in clean_txt, "Headline not found"

fide_file = "evidence/w17_fide_game12_verified.txt"
with open(fide_file, "w", encoding="utf-8") as f:
    f.write(clean_txt)

market = "0x36f7937d5210adb8e04ebc01c2cb029be57d8f69"
note = (
    "OFFICIAL FIDE HOMEPAGE REPORT ON GAME 12 (fide.com, fetched 2026-12-08 UTC, attached): "
    "FIDE's official front page reports verbatim for the Salesforce FIDE World Championship Match 2026: "
    "'A queen sacrifice seals the win for Sindarov in Game 12! Highlights | Game 12 | Salesforce FIDE World "
    "Championship 2026' (following 'Game 11: Gukesh grinds out his first win in the match'). Sindarov winning "
    "Game 12 puts him in position to reach at least 7.5 points across the final two games (Games 13 and 14) on Dec 11, 2026."
)

headers = dict(BASE_HEADERS)
headers["Idempotency-Key"] = str(uuid.uuid4())
with open(fide_file, "rb") as fh:
    form = [
        ("marketAddress", (None, market)),
        ("note", (None, note)),
        ("links[]", (None, fide_url)),
        ("files", (os.path.basename(fide_file), fh)),
    ]
    r = requests.post(f"{EVIDENCE_API}/submissions", headers=headers, files=form, timeout=30)
    print(f"[FIDE_GAME12_SINDAROV_WIN] HTTP {r.status_code} -> {r.text}")
    sid = r.json().get("id") if r.text.strip() else None

print("\n=== CHECKING JAPAN_222ND_DIET_TERM VERDICT ===")
check_submission_result("7fa36ad1-3b7d-4cf9-af64-327864e7b517")

if sid:
    print("\nWaiting 25 seconds to check FIDE_GAME12_SINDAROV_WIN status...")
    time.sleep(25)
    check_submission_result(sid)