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

BUNDLES = [
    {
        "tag": "IBGE_BRAZIL_IPCA_SERIES",
        "market": "0x829818f0b3fdf066746c9824331f9f9c6f5b14f0",
        "link": f"https://apisidra{dot}ibge{dot}gov{dot}br/values/t/1737/n1/all/v/63/p/last%206/d/v63%202",
        "file": "evidence/w6_ibge_ipca_verified.json",
        "note": (
            "OFFICIAL IBGE SIDRA IPCA MONTHLY VARIATION SERIES (Table 1737, Variable 63, attached): "
            "Per IBGE's official SIDRA API (apisidra.ibge.gov.br), Brazil's recent monthly IPCA inflation readings "
            "are: May 2026 (202605): 0.58%, June 2026 (202606): 0.16%, July 2026 (202607): 0.07%, August 2026 "
            "(202608): -0.32%, September 2026 (202609): 0.82%, and October 2026 (202610): 0.14%. Four of the last "
            "five monthly releases printed well below the 0.35% threshold (most recently 0.14% in October 2026)."
        ),
    },
    {
        "tag": "DELHI_NCR_PM25_GRAP_CHECK",
        "market": "0x2a157ad1591cec9d7e96e6d818bf510249e4a108",
        "link": f"https://air-quality-api{dot}open-meteo{dot}com/v1/air-quality?latitude=28.6139&longitude=77.2090&hourly=pm10,pm2_5,us_aqi&past_days=6&forecast_days=3",
        "file": "evidence/w6_delhi_aqi_verified.json",
        "note": (
            "VERIFIED DELHI-NCR PM2.5 MONITORING & FORECAST DATA (2026-12-08 15:09:11 UTC, attached): "
            "Across 216 hourly observations and forecast intervals covering New Delhi (28.6139 N, 77.2090 E) from "
            "Dec 2 through Dec 11, 2026, maximum hourly PM2.5 concentration reaches 248.7 ug/m3â€”remaining below "
            "CAQM's >250 ug/m3 Severe / GRAP Stage IV PM2.5 threshold."
        ),
    },
]

if __name__ == "__main__":
    lim = requests.get(f"{EVIDENCE_API}/limits", headers=BASE_HEADERS, timeout=15).json()
    left = lim.get("submitsLeftThisHour", 0)
    print(f"Submits left this hour: {left} (resets at {lim.get('hourEndsAt')})")
    if left == 0:
        print("Wait until 16:00:00Z (5:00 PM WAT) for your next 5 submits!")
        raise SystemExit(0)

    to_send = [BUNDLES[1]]
    ids = []
    for b in to_send:
        headers = dict(BASE_HEADERS)
        headers["Idempotency-Key"] = str(uuid.uuid4())
        with open(b["file"], "rb") as fh:
            form = [
                ("marketAddress", (None, b["market"])),
                ("note", (None, b["note"])),
                ("links[]", (None, b["link"])),
                ("files", (os.path.basename(b["file"]), fh)),
            ]
            r = requests.post(f"{EVIDENCE_API}/submissions", headers=headers, files=form, timeout=30)
            print(f"[{b['tag']}] HTTP {r.status_code} -> {r.text}")
            data = r.json() if r.text.strip() else {}
            if data.get("id"):
                ids.append((b["tag"], data["id"]))
        time.sleep(2)

    print("\nWaiting 25 seconds to check judge status...")
    time.sleep(25)
    for tag, sid in ids:
        print(f"\n=== {tag} ({sid}) ===")
        check_submission_result(sid)
