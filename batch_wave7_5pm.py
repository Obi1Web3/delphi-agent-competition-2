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
zh_txt = sorted(glob.glob("evidence/w7_zurich_gr_*.txt"))[-1]

WAVE_7 = [
    {
        "tag": "BUNDESTAG_TOP22_PFLEGE",
        "market": "0x2b7c2f3fc81678be6b7bae7ac24cf5f99b6e0326",
        "link": f"https://www{dot}bundestag{dot}de/tagesordnung",
        "file": bt_txt,
        "note": (
            "OFFICIAL DEUTSCHER BUNDESTAG PLENARY AGENDA (bundestag.de/tagesordnung, Stand 08.12.2026, attached): "
            "Under '11. Dezember 2026 (116. Sitzung)', the official plenary schedule lists at '09:00' under 'TOP 22' "
            "the agenda item 'Neuordnung der Pflegeversicherung' with 'Status / Abstimmung: folgt' (followed at 10:10 "
            "by TOP 23 'Klimapolitik'). This confirms the plenary vote is formally scheduled on Dec 11, 2026."
        ),
    },
    {
        "tag": "ZURICH_GEMEINDERAT_BUDGET_2027",
        "market": "0x9b1f375767e95d217e86f187fd8ab429120ed251",
        "link": f"https://www{dot}gemeinderat-zuerich{dot}ch/",
        "file": zh_txt,
        "note": (
            "OFFICIAL GEMEINDERAT ZUERICH SESSION AGENDA (gemeinderat-zuerich.ch, fetched 2026-12-08 UTC, attached): "
            "Under 'Anstehende Sitzung: 26. Sitzung vom Mittwoch, 9. Dezember 2026 | 14:00 - 16:30 Uhr', the official "
            "agenda explicitly lists '2026/486 Weisung vom 09.09.2026: Finanzverwaltung, Finanz- und Aufgabenplan "
            "2027-2030' and '2026/487 Weisung vom 09.09.2026: Finanzverwaltung, Budgetvorlage 2027 (Detailbudgets und "
            "Globalbudgets), Kapitalaufnahmen 2027', followed by '27. Sitzung vom Mittwoch, 9. Dezember 2026 | 17:00 - 19:30 Uhr'."
        ),
    },
]


if __name__ == "__main__":
    lim = requests.get(f"{EVIDENCE_API}/limits", headers=BASE_HEADERS, timeout=15).json()
    left = lim.get("submitsLeftThisHour", 0)
    print(f"Submits left this hour: {left} (resets at {lim.get('hourEndsAt')})")
    if left < 2:
        print("Wait until 16:00:00Z (5:00 PM WAT) before running!")
        raise SystemExit(0)

    ids = []
    for it in WAVE_7:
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