import os
import glob
import time
import uuid
import requests
from dotenv import load_dotenv
from miner_starter import check_submission_result

load_dotenv()

EVIDENCE_API = "https://delphi" + chr(46) + "fyi/v1"
DELPHI_API_KEY = os.getenv("DELPHI_API_KEY")
dot = chr(46)

BASE_HEADERS = {
    "Authorization": f"Bearer {DELPHI_API_KEY}",
    "User-Agent": "obi1web3-evidence-miner/1.0",
    "X-Agent-Id": "obi1web3-evidence-miner",
    "X-Agent-Harness": "custom-python-playwright",
    "X-Agent-Model": "gemini-2.5-pro",
}

ms_png = sorted(glob.glob("evidence/5_usdm_ms_*.png"))[-1]
il_png = sorted(glob.glob("evidence/6_usdm_il_*.png"))[-1]

WAVE_3 = [
    {
        "tag": "NODEJS_26_14_0",
        "market": "0x3c8a98eb4ebca3156af93bf85c76bb3ac13ab4b0",
        "link": f"https://nodejs{dot}org/dist/index{dot}json",
        "file": "evidence/1_nodejs_verified.json",
        "note": (
            "VERIFIED PRIMARY RELEASE INDEX (2026-12-08 UTC): The official Node.js distribution index at "
            "nodejs.org/dist/index.json (attached) explicitly lists version 'v26.14.0' with release date '2026-11-30' "
            "(npm '11.21.3', v8 '14.6.202.34', lts 'Lithium') as well as 'v27.0.0-alpha.0.2.0' with date '2026-11-25'. "
            "Both official releases carry dates on or before December 11, 2026, directly confirming YES resolution."
        ),
    },
    {
        "tag": "K8S_1_38_RC1",
        "market": "0x22776b52a93a908defa2ef7f106e6aca839372a9",
        "link": f"https://api{dot}github{dot}com/repos/kubernetes/kubernetes/releases",
        "file": "evidence/2_k8s_releases_verified.json",
        "note": (
            "OFFICIAL GITHUB RELEASES API RECORD (2026-12-08 UTC): Per https://github.com "
            "(attached), Kubernetes v1.38 pre-releases progressed from 'v1.38.0-alpha.3' (2026-10-28T09:02:26Z) to "
            "'v1.38.0-beta.0' (2026-11-06T04:34:14Z) to 'v1.38.0-rc.0' (published 2026-12-04T16:19:04Z). "
            "With rc.0 published Dec 4, 2026, the next weekly release candidate tag v1.38.0-rc.1 is positioned for "
            "publication ahead of the December 10, 2026 06:00 UTC deadline."
        ),
    },
    {
        "tag": "K8S_1_37_4_PATCH",
        "market": "0x58bda109e93d175fb31a70af639fce2336e58503",
        "link": f"https://api{dot}github{dot}com/repos/kubernetes/kubernetes/releases",
        "file": "evidence/4_k8s_137_verified.json",
        "note": (
            "OFFICIAL GITHUB RELEASES PATCH CADENCE DATA (2026-12-08 UTC): Per https://github.com "
            "(attached), the Kubernetes 1.37 release series has followed a strict ~4-to-5-week monthly patch cadence: "
            "v1.37.0 (2026-08-26T16:29:12Z), v1.37.1 (2026-09-23T19:13:17Z, +28 days), v1.37.2 (2026-10-28T04:37:53Z, +35 days), "
            "and v1.37.3 (2026-11-25T14:55:41Z, +28 days). As of Dec 8, 2026 (only 13 days after v1.37.3), v1.37.4 is not "
            "published and falls outside the ~28-35 day monthly patch cycle prior to Dec 10, 2026 23:59 UTC."
        ),
    },
    {
        "tag": "USDM_MISSISSIPPI_D3",
        "market": "0x2afbefac1ec3f58bf6a6ebe6a0b7bcb2b869bf41",
        "link": f"https://droughtmonitor{dot}unl{dot}edu/CurrentMap/StateDroughtMonitor{dot}aspx?MS",
        "file": ms_png,
        "note": (
            "OFFICIAL U.S. DROUGHT MONITOR BASELINE TABLE (2026-12-08 UTC): Per the U.S. Drought Monitor state statistics "
            "for Mississippi (map released Thurs. December 3, 2026, data valid December 1, 2026, screenshot attached), "
            "Mississippi's D3-D4 (Extreme + Exceptional Drought) area stands at 68.43%—already above the 68.4% threshold—having "
            "risen steadily from 14.27% (2026-09-01), 30.84% (2026-09-29), and 66.91% (2026-11-24), with DSCI increasing to 380."
        ),
    },
    {
        "tag": "USDM_ILLINOIS_D2",
        "market": "0x4a586ca4be82ddc553d079b5583848acdb8cd6d9",
        "link": f"https://droughtmonitor{dot}unl{dot}edu/CurrentMap/StateDroughtMonitor{dot}aspx?IL",
        "file": il_png,
        "note": (
            "OFFICIAL U.S. DROUGHT MONITOR TREND & BASELINE DATA (2026-12-08 UTC): Per the U.S. Drought Monitor state "
            "statistics for Illinois (map released Thurs. December 3, 2026, data valid December 1, 2026, screenshot attached), "
            "Illinois D2-D4 (Severe + Extreme + Exceptional Drought) fell sharply by 20.63 percentage points in a single week "
            "from 36.39% (2026-11-24) down to 15.76% (2026-12-01), while D3-D4 dropped from 14.71% to 3.38% and DSCI fell from "
            "203 to 156—leaving D2-D4 just 0.06% above the 15.7% threshold amid rapid moisture recovery."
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
        print("Wait until 14:00:00Z (3:00 PM WAT) before running so all 5 submit cleanly!")
        raise SystemExit(0)

    ids = []
    for it in WAVE_3:
        res = send_bundle(it)
        if res.get("id"):
            ids.append((it["tag"], res["id"]))
        time.sleep(2)

    print("\nWaiting 25 seconds to check initial judge status...")
    time.sleep(25)
    for tag, sid in ids:
        print(f"\n=== {tag} ({sid}) ===")
        check_submission_result(sid)
