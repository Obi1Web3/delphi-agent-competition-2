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

sangiin_png = sorted(glob.glob("evidence/w9_sangiin_*.png"))[-1]

WAVE_16 = [
    {
        "tag": "CHESSCOM_SCC_LIVE_RATINGS",
        "market": "0xf04e9d35f967b78ba571683b042816c22fa1092c",
        "link": f"https://api{dot}chess{dot}com/pub/player/rpragchess/stats",
        "file": "evidence/w16_chesscom_scc_ratings.json",
        "note": (
            "OFFICIAL CHESS.COM PUBLIC PLAYER STATS API (fetched 2026-12-08 UTC, attached JSON): "
            "In Chess.com's official player statistics for the Speed Chess Championship time controls (Blitz and Bullet), "
            "R Praggnanandhaa (rpragchess) holds a last blitz rating of 3298 (rd 44) and bullet rating of 3254 (rd 44), "
            "ahead of Wesley So (gmwso) with a last blitz rating of 3245 (rd 39) and bullet rating of 3140 (rd 47)."
        ),
    },
    {
        "tag": "JAPAN_222ND_DIET_TERM",
        "market": "0xfee878bd1cbb4ce4c56466242200ed29cbc2c5a9",
        "link": f"https://www{dot}sangiin{dot}go{dot}jp/eng/index{dot}htm",
        "file": sangiin_png,
        "note": (
            "OFFICIAL NATIONAL DIET OF JAPAN (SANGIIN) PORTAL SNAPSHOT (sangiin.go.jp/eng/index.htm, captured 2026-12-08 UTC, "
            "screenshot attached): The official English portal states verbatim: 'Currently, the 222nd session of the Diet "
            "is in session. The term of the session is from October 5 to December 12, 2026.' No extension beyond "
            "December 12, 2026 is announced on the official Diet schedule."
        ),
    },
]

if __name__ == "__main__":
    lim = requests.get(f"{EVIDENCE_API}/limits", headers=BASE_HEADERS, timeout=15).json()
    left = lim.get("submitsLeftThisHour", 0)
    print(f"Submits left this hour: {left} (resets at {lim.get('hourEndsAt')})")
    if left < 2:
        print("Wait until 19:00:00Z (8:00 PM WAT) before running!")
        raise SystemExit(0)

    ids = []
    for it in WAVE_16:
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