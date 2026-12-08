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

WAVE_5 = [
    {
        "tag": "ELEXON_GB_INDO_DEC9",
        "market": "0xa843db14258eab8ed1bdd069e91e853eec1525ed",
        "link": f"https://data{dot}elexon{dot}co{dot}uk/bmrs/api/v1/forecast/demand/day-ahead?publishDateTimeFrom=2026-12-08T00:00:00Z",
        "file": "evidence/w5_elexon_verified.json",
        "note": (
            "OFFICIAL ELEXON BMRS DAY-AHEAD DEMAND FORECAST (publishTime 2026-12-08T14:18:00Z, attached): "
            "Per Elexon Insights BMRS API for boundary 'N' on settlementDate 2026-12-09, Settlement Period 36 "
            "(startTime 2026-12-09T17:30:00Z) forecasts nationalDemand of 40,480 MW (and transmissionSystemDemand of "
            "41,821 MW), flanked by SP 35 at 40,449 MW and SP 37 at 40,148 MW. At 40,480 MW (+780 MW above the "
            "39,700 MW threshold), this strongly supports YES."
        ),
    },
    {
        "tag": "NWS_CENTRAL_PARK_MIN_TEMP",
        "market": "0x9a6645fbd87058b37eeef4aa7b87bab54f6a3879",
        "link": f"https://api{dot}weather{dot}gov/gridpoints/OKX/34,38/forecast",
        "file": "evidence/w5_nws_nyc_verified.json",
        "note": (
            "OFFICIAL NWS GRIDPOINT FORECAST FOR CENTRAL PARK NYC (OKX/34,38, fetched 2026-12-08 UTC, attached): "
            "Every forecast period covering December 10, 2026 remains strictly at or above 39 F: Wednesday Night "
            "(2026-12-09T18:00:00-05:00) low of 39 F, Thursday daytime (2026-12-10T06:00:00-05:00) high of 50 F, and "
            "Thursday Night (2026-12-10T18:00:00-05:00) low of 42 F. All periods exceed the 38 F minimum threshold (YES)."
        ),
    },
    {
        "tag": "EIA_GAS_STORAGE_BASELINE",
        "market": "0x1340f8f42377054932a7f9ffd5d1d590a5992567",
        "link": f"https://ir{dot}eia{dot}gov/ngs/ngs{dot}html",
        "file": "evidence/w5_eia_ngs_verified.html",
        "note": (
            "OFFICIAL EIA WEEKLY NATURAL GAS STORAGE REPORT BASELINE (Released Dec 3, 2026 at 10:30 a.m., next release "
            "Dec 10, 2026, attached): Per EIA's official summary for the week ending November 27, 2026, Lower 48 working "
            "gas in underground storage stood at 3,834 Bcf—representing a net decrease of only 24 Bcf from the previous "
            "week and sitting 96 Bcf above the five-year average. Given the modest 24 Bcf prior weekly draw and 96 Bcf "
            "surplus over the 5-year average, the Dec 10 report for week ending Dec 4 faces a high hurdle to reach >=50 Bcf (NO)."
        ),
    },
    {
        "tag": "DRUPAL_12_STABLE_CHECK",
        "market": "0x92de723b5305ec3256dab11b1bd0a8dff993c07c",
        "link": f"https://www{dot}drupal{dot}org/api-d7/node{dot}json?type=project_release&field_release_project=3060&sort=created&direction=DESC&limit=5",
        "file": "evidence/w5_drupal_verified.json",
        "note": (
            "OFFICIAL DRUPAL.ORG PROJECT RELEASE API RECORD (fetched 2026-12-08 UTC, attached): Querying drupal.org's "
            "release feed for Drupal core (project 3060) shows the latest 12.x release is 'drupal 12.0.0-rc1' (version "
            "12.0.0-rc1, created timestamp 1795803264) alongside 'drupal 11.5.0-rc1' (version 11.5.0-rc1, created "
            "1796331640) and maintenance releases 11.3.23, 10.6.23, and 11.4.14. No stable 12.0.0 release exists yet as of "
            "Dec 8, 2026 ahead of the Dec 10, 2026 12:00 UTC deadline (NO)."
        ),
    },
    {
        "tag": "BUN_1_4_6_RELEASE_CHECK",
        "market": "0x921e39354e4bfc18251ad1b1c80eec1a3940ab82",
        "link": f"https://api{dot}github{dot}com/repos/oven-sh/bun/releases?per_page=10",
        "file": "evidence/w5_bun_releases_verified.json",
        "note": (
            "OFFICIAL OVEN-SH/BUN GITHUB RELEASES API RECORD (fetched 2026-12-08 UTC, attached): Per GitHub Releases for "
            "oven-sh/bun, the latest published release is 'bun-v1.4.5' (published_at 2026-11-19T08:47:28Z, prerelease: false), "
            "following 'bun-v1.4.4' (2026-10-22T10:11:32Z) and 'bun-v1.4.3' (2026-10-10T05:24:54Z). No release tagged "
            "bun-v1.4.6 or later has been published as of Dec 8, 2026 (19 days since bun-v1.4.5)."
        ),
    },
]


def send_bundle(item: dict):
    assert os.path.exists(item["file"]), f"Missing file: {item['file']}"
    headers = dict(BASE_HEADERS)
    headers["Idempotency-Key"] = str(uuid.uuid4())
    with open(item["file"], "rb") as fh:
        form = [
            ("marketAddress", (None, item["market"])),
            ("note", (None, item["note"])),
            ("links[]", (None, item["link"])),
            ("files", (os.path.basename(item["file"]), fh)),
        ]
        r = requests.post(f"{EVIDENCE_API}/submissions", headers=headers, files=form, timeout=30)
        print(f"[{item['tag']}] HTTP {r.status_code} -> {r.text}")
        return r.json() if r.text.strip() else {}


if __name__ == "__main__":
    lim = requests.get(f"{EVIDENCE_API}/limits", headers=BASE_HEADERS, timeout=15).json()
    left = lim.get("submitsLeftThisHour", 0)
    print(f"Submits left this hour: {left} (resets at {lim.get('hourEndsAt')})")
    if left < 5:
        print("Wait until 15:00:00Z (4:00 PM WAT) so all 5 submit cleanly!")
        raise SystemExit(0)

    ids = []
    for it in WAVE_5:
        res = send_bundle(it)
        if res.get("id"):
            ids.append((it["tag"], res["id"]))
        time.sleep(2)

    print("\nWaiting 25 seconds to check initial judge status...")
    time.sleep(25)
    for tag, sid in ids:
        print(f"\n=== {tag} ({sid}) ===")
        check_submission_result(sid)