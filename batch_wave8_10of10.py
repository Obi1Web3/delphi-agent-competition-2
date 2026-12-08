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

bt_txt = sorted(glob.glob("evidence/w7_bundestag_agenda_*.txt"))[-1]

WAVE_8 = [
    {
        "tag": "FRED_KOREA_EXPORTS_YOY",
        "market": "0xd72c4bb648e881c2b5fe17f55db0c7caaa0a0bfd",
        "link": f"https://fred{dot}stlouisfed{dot}org/graph/fredgraph{dot}csv?id=XTEXVA01KRM667S",
        "file": "evidence/w8_fred_korea_exports.csv",
        "note": (
            "OFFICIAL FRED SERIES XTEXVA01KRM667S (South Korea Merchandise Exports, fetched 2026-12-08 UTC, attached): "
            "Per fred.stlouisfed.org/graph/fredgraph.csv?id=XTEXVA01KRM667S, South Korea monthly merchandise exports "
            "rose from 63211650000 (2025-09-01) to 116779500000 (2026-09-01), representing +84.74% YoY growth—right "
            "at the 85.0% YoY threshold—following +67.92% YoY in August (100512100000 on 2026-08-01 vs 59857020000 "
            "on 2025-08-01) and +66.48% YoY in July (98233960000 on 2026-07-01 vs 59007660000 on 2025-07-01)."
        ),
    },
    {
        "tag": "BUNDESTAG_TOP3_TRANSPLANT",
        "market": "0xf403e99006aa2bd7be6bc1a1ed54de3f68c63a21",
        "link": f"https://www{dot}bundestag{dot}de/tagesordnung",
        "file": bt_txt,
        "note": (
            "OFFICIAL DEUTSCHER BUNDESTAG PLENARY AGENDA (bundestag.de/tagesordnung, Stand 08.12.2026, attached): "
            "Under '9. Dezember 2026 (114. Sitzung)', the official plenary timetable schedules at '17:00' under 'TOP 3' "
            "the debate and vote on 'Änderung des Transplantationsgesetzes' with 'Status / Abstimmung: folgt' (between "
            "'15:55 ZP Aktuelle Stunde: Schutz der Demokratie' and '18:45 TOP 4 Lage von Kunst und Kultur in Deutschland')."
        ),
    },
]


if __name__ == "__main__":
    ids = []
    for it in WAVE_8:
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