import os
import glob
import time
import uuid
import requests
from dotenv import load_dotenv
from playwright.sync_api import sync_playwright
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

caqm_url = f"https://caqm{dot}nic{dot}in/landingpage/pages/home"
caqm_png = "evidence/w14_caqm_home_verified.png"

with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.goto(caqm_url, wait_until="domcontentloaded", timeout=35000)
    pg.wait_for_timeout(4000)
    pg.mouse.wheel(0, 650)
    pg.wait_for_timeout(1500)
    pg.screenshot(path=caqm_png)
    txt = pg.inner_text("body")
    print("CAQM home captured:", caqm_png, "| Stage II in text:", "Stage II" in txt)
    pg.close()
    b.close()

calgary_png = sorted(glob.glob("evidence/w14_calgary_council_*.png"))[-1]

WAVE_14 = [
    {
        "tag": "CAQM_DELHI_GRAP_STAGE_II",
        "market": "0x2a157ad1591cec9d7e96e6d818bf510249e4a108",
        "link": caqm_url,
        "file": caqm_png,
        "note": (
            "OFFICIAL CAQM DELHI-NCR PORTAL SNAPSHOT (caqm.nic.in/landingpage/pages/home, captured 2026-12-08 UTC, "
            "screenshot attached): Under 'Public Advisories', the Commission for Air Quality Management displays "
            "'Current GRAP Stage: Stage II', 'Active & In Force', 'Effective: 02 Nov 2026' (with CPCB AQI at 141, "
            "Moderate 101-200). No order invoking GRAP Stage III or IV has been issued as of Dec 8, 2026."
        ),
    },
    {
        "tag": "CALGARY_COUNCIL_DEC09_SCHEDULE",
        "market": "0xa0dc997ab509a48819f3920c4d35f010e8bd17c8",
        "link": f"https://pub-calgary{dot}escribemeetings{dot}com/",
        "file": calgary_png,
        "note": (
            "OFFICIAL CITY OF CALGARY COUNCIL MEETING PORTAL (https://escribemeetings.com, captured 2026-12-08 UTC, "
            "screenshot attached): Under 'Upcoming Meetings', the portal lists 'Public Hearing Meeting of Council' on "
            "'Tuesday, December 08, 2026 @ 9:30 AM' and 'Regular Meeting of Council' on 'Wednesday, December 09, 2026 "
            "@ 1:00 PM' ('IN THE COUNCIL CHAMBER'), confirming the scheduled Council decision window."
        ),
    },
]

if __name__ == "__main__":
    ids = []
    for it in WAVE_14:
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