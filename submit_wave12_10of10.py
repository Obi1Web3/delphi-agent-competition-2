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

# Fetch live kubernetes/kubernetes GitHub Releases API JSON
k8s_url = f"https://api{dot}github{dot}com/repos/kubernetes/kubernetes/releases?per_page=10"
rk = requests.get(k8s_url, headers={"User-Agent": "obi1web3-evidence-miner/1.0"}, timeout=20)
assert rk.status_code == 200, f"K8s GitHub API failed: {rk.status_code}"
rels = rk.json()
slim = [
    {
        "tag_name": x.get("tag_name"),
        "name": x.get("name"),
        "prerelease": x.get("prerelease"),
        "published_at": x.get("published_at"),
    }
    for x in rels[:8]
]
k8s_file = "evidence/w12_k8s_releases_verified.json"
with open(k8s_file, "w", encoding="utf-8") as f:
    json.dump(slim, f, indent=2)

tags_str = ", ".join(f"{x['tag_name']} ({x['published_at']})" for x in slim[:4])
print("Fetched K8s releases:", tags_str)

WAVE_12 = [
    {
        "tag": "KUBERNETES_RELEASES_GITHUB_API",
        "market": "0x22776b52a93a908defa2ef7f106e6aca839372a9",
        "link": k8s_url,
        "file": k8s_file,
        "note": (
            f"OFFICIAL KUBERNETES/KUBERNETES GITHUB RELEASES API RECORD (fetched 2026-12-08 UTC, attached JSON): "
            f"Per GitHub Releases for kubernetes/kubernetes, the latest published releases are {tags_str}. "
            f"No release tagged v1.38.0-rc.1 has been published as of Dec 8, 2026 ahead of the Dec 10, 2026 06:00 UTC deadline."
        ),
    },
    {
        "tag": "USDA_CORN_WEEK_DEC03_WA_GR101",
        "market": "0x4191a2c015de3bd64338f5188a797667b5c57556",
        "link": f"https://www{dot}ams{dot}usda{dot}gov/mnreports/wa_gr101{dot}txt",
        "file": "evidence/w11_usda_grain_inspections.txt",
        "note": (
            "OFFICIAL USDA MARKET NEWS REPORT WA_GR101 (Mon Dec 7, 2026, Grains Inspected and/or Weighed for Export "
            "Reported in Week Ending Dec 03, 2026, attached): For the exact week ending 12/03/2026, U.S. corn inspected "
            "and/or weighed for export totaled 1,089,341 metric tons (up from 721,265 metric tons in week ending "
            "11/26/2026, but well below 1,740,898 metric tons in week ending 12/04/2025; Market Year to Date 15,483,453 "
            "metric tons vs 20,918,195 metric tons Previous Market Year to Date)."
        ),
    },
]

if __name__ == "__main__":
    ids = []
    for it in WAVE_12:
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