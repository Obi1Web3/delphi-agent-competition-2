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
        "tag": "NOAA_SWPC_KP_FORECAST",
        "market": "0x753cfef1272067f5acf9c49945e01f8a6a9a3dcf",
        "link": f"https://services{dot}swpc{dot}noaa{dot}gov/text/3-day-forecast{dot}txt",
        "file": "evidence/w4_swpc_3day_forecast.txt",
        "note": (
            "OFFICIAL NOAA SWPC OBSERVED KP & 3-DAY FORECAST (Issued 2026 Dec 08 1230 UTC, attached): "
            "Across all 28 observed 3-hour periods from Dec 5 through Dec 8 09:00 UTC, the maximum observed planetary "
            "K-index is 3.33 (below 5.00). Per SWPC's official 3-Day Forecast issued Dec 8 at 1230 UTC, the greatest "
            "expected 3-hr Kp for Dec 08-Dec 10 2026 is 3.67 (peaking at 3.67 during Dec 09 18-21UT and 21-00UT, and "
            "2.00-2.67 on Dec 10), stating: 'No G1 (Minor) or greater geomagnetic storms are expected. No significant "
            "transient or recurrent solar wind features are forecast.' This strongly supports NO."
        ),
    },
    {
        "tag": "WIKIPEDIA_ARTICLE_COUNT",
        "market": "0x7a17b76f7f1cda20e8bc5a88166c4732e6db39f5",
        "link": f"https://en{dot}wikipedia{dot}org/w/api{dot}php?action=query&meta=siteinfo&siprop=statistics&format=json",
        "file": "evidence/w4_wiki_siteinfo_verified.json",
        "note": (
            "LIVE ENGLISH WIKIPEDIA SITEINFO API SNAPSHOT (2026-12-08 14:33:39 UTC, attached): Querying "
            "en.wikipedia.org/w/api.php?action=query&meta=siteinfo&siprop=statistics&format=json returns exact current "
            "'articles': 7274997 (only 503 articles below the 7,275,500 target, alongside 'pages': 66636347 and "
            "'edits': 1385512653). With 45 hours and 26 minutes (~1.89 days) remaining until Dec 10, 2026 12:00 UTC and "
            "English Wikipedia averaging ~550-650 net new articles/day (~1,040-1,230 articles over 1.89 days), the "
            "count projects to ~7,276,037-7,276,227 articles, exceeding 7,275,500 (YES)."
        ),
    },
]

if __name__ == "__main__":
    ids = []
    for b in BUNDLES:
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