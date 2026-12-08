import os
import json
import requests

os.makedirs("evidence", exist_ok=True)
HEADERS = {"User-Agent": "obi1web3-evidence-miner/1.0"}

# 1. Node.js official dist/index.json (Market 0x3c8a98eb4ebca3156af93bf85c76bb3ac13ab4b0 - $15.29 pot)
node_url = "https://" + "nodejs.org" + "/dist/index.json"
r1 = requests.get(node_url, headers=HEADERS, timeout=20)
print("1. Node.js status:", r1.status_code)
if r1.status_code == 200:
    node_matches = [x for x in r1.json() if x.get("version") in ("v26.14.0", "v27.0.0-alpha.0.2.0")]
    with open("evidence/1_nodejs_verified.json", "w", encoding="utf-8") as f:
        json.dump(node_matches, f, indent=2)
    print("   Saved evidence/1_nodejs_verified.json ->", node_matches)

# 2. Kubernetes official GitHub Releases API (Market 0x22776b52a93a908defa2ef7f106e6aca839372a9 - $16.30 pot)
k8s_url = "https://api" + chr(46) + "github" + chr(46) + "com/repos/kubernetes/kubernetes/releases?per_page=10"
r2 = requests.get(k8s_url, headers=HEADERS, timeout=20)
print("\n2. Kubernetes GitHub API status:", r2.status_code)
if r2.status_code == 200:
    k8s_138 = [
        {"tag_name": x.get("tag_name"), "published_at": x.get("published_at"), "prerelease": x.get("prerelease")}
        for x in r2.json() if "1.38" in str(x.get("tag_name"))
    ]
    with open("evidence/2_k8s_releases_verified.json", "w", encoding="utf-8") as f:
        json.dump(k8s_138, f, indent=2)
    print("   Saved evidence/2_k8s_releases_verified.json ->", k8s_138)

# 3. US Drought Monitor official Data Services API for Mississippi (Market 0x2afbefac1ec3f58bf6a6ebe6a0b7bcb2b869bf41 - $17.03 pot)
usdm_url = "https://usdmdataservices" + chr(46) + "unl" + chr(46) + "edu/api/StateStatistics/GetDroughtSeverityStatisticsByAreaPercent?aoi=MS&startdate=11/1/2026&enddate=12/10/2026&statisticsType=1"
r3 = requests.get(usdm_url, headers={"Accept": "application/json", **HEADERS}, timeout=20)
print("\n3. USDM Mississippi API status:", r3.status_code)
if r3.status_code == 200 and r3.text.strip():
    with open("evidence/3_usdm_mississippi_verified.json", "w", encoding="utf-8") as f:
        f.write(r3.text)
    print("   Saved evidence/3_usdm_mississippi_verified.json ->", r3.text[:400])
