import os
import json
import requests

os.makedirs("evidence", exist_ok=True)
HEADERS = {"User-Agent": "obi1web3-evidence-miner/1.0"}
dot = chr(46)

# A. Check Kubernetes v1.37.x tags for Market 0x58bda109e93d175fb31a70af639fce2336e58503 ($13.19 pot)
k8s_url = f"https://api{dot}github{dot}com/repos/kubernetes/kubernetes/releases?per_page=30"
r_k8s = requests.get(k8s_url, headers=HEADERS, timeout=20)
if r_k8s.status_code == 200:
    k8s_137 = [
        {"tag_name": x.get("tag_name"), "published_at": x.get("published_at"), "prerelease": x.get("prerelease")}
        for x in r_k8s.json() if "1.37" in str(x.get("tag_name"))
    ]
    with open("evidence/4_k8s_137_verified.json", "w", encoding="utf-8") as f:
        json.dump(k8s_137, f, indent=2)
    print("A. K8s 1.37 releases:", k8s_137)

# B. Check USDM Mississippi & Illinois (MM/DD/YYYY) for Markets $17.03 & $15.65
for state_code, fname in [("MS", "5_usdm_ms_verified.json"), ("IL", "6_usdm_il_verified.json")]:
    u = f"https://usdmdataservices{dot}unl{dot}edu/api/StateStatistics/GetDroughtSeverityStatisticsByAreaPercent?aoi={state_code}&startdate=11/01/2026&enddate=12/10/2026&statisticsType=1"
    ru = requests.get(u, headers={"Accept": "application/json", **HEADERS}, timeout=20)
    print(f"B. USDM {state_code} status:", ru.status_code, "| len:", len(ru.text))
    if ru.status_code == 200 and ru.text.strip() not in ("", "[]"):
        with open(f"evidence/{fname}", "w", encoding="utf-8") as f:
            f.write(ru.text)
        print(f"   Saved evidence/{fname} ->", ru.text[:350])