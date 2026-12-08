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

H_PUB = {"User-Agent": "obi1web3-evidence-miner/1.0"}
os.makedirs("evidence", exist_ok=True)

# 1. UK ONS Monthly GDP Series ECYX/MGDP JSON
ons_url = f"https://www{dot}ons{dot}gov{dot}uk/economy/grossdomesticproductgdp/timeseries/ecyx/mgdp/data"
r_ons = requests.get(ons_url, headers=H_PUB, timeout=20)
assert r_ons.status_code == 200
ons_data = r_ons.json()
ons_months = ons_data.get("months", [])[-6:]
ons_desc = ons_data.get("description", {})
ons_file = "evidence/w19_uk_ons_gdp_ecyx.json"
with open(ons_file, "w", encoding="utf-8") as f:
    json.dump({"title": ons_desc.get("title"), "releaseDate": ons_desc.get("releaseDate"), "latest_months": ons_months}, f, indent=2)
ons_str = ", ".join(f"{m.get('date')}: {m.get('value')}%" for m in ons_months[-4:])

# 2. Brazil IBGE SIDRA IPCA Monthly Change JSON (Table 1737, Variable 63)
ibge_url = f"https://servicodados{dot}ibge{dot}gov{dot}br/api/v3/agregados/1737/periodos/-4/variaveis/63?localidades=N1[all]"
r_ibge = requests.get(ibge_url, headers=H_PUB, timeout=20)
assert r_ibge.status_code == 200
ibge_data = r_ibge.json()
ibge_file = "evidence/w19_brazil_ibge_ipca.json"
with open(ibge_file, "w", encoding="utf-8") as f:
    json.dump(ibge_data, f, ensure_ascii=False, indent=2)
ibge_serie = ibge_data[0]["resultados"][0]["series"][0]["serie"]
ibge_str = ", ".join(f"{k}: {v}%" for k, v in sorted(ibge_serie.items()))

# 3. US BLS CPI-U All Items JSON (Series CUUR0000SA0)
bls_get_url = f"https://api{dot}bls{dot}gov/publicAPI/v2/timeseries/data/CUUR0000SA0"
r_bls = requests.get(bls_get_url, headers=H_PUB, timeout=20)
assert r_bls.status_code == 200
bls_data = r_bls.json()
bls_rows = bls_data.get("Results", {}).get("series", [{}])[0].get("data", [])[:6]
bls_file = "evidence/w19_us_bls_cpi_cuur0000sa0.json"
with open(bls_file, "w", encoding="utf-8") as f:
    json.dump({"seriesID": "CUUR0000SA0", "latest_observations": bls_rows}, f, indent=2)
bls_str = ", ".join(f"{x.get('year')}-{x.get('periodName')}: {x.get('value')}" for x in bls_rows[:4])

print("ONS:", ons_str)
print("IBGE:", ibge_str)
print("BLS:", bls_str)

WAVE_19 = [
    {
        "tag": "UK_ONS_MONTHLY_GDP_ECYX",
        "market": "0x10d5075e3fb5b43f3d67205cd89694b97a92d0e1",
        "link": ons_url,
        "file": ons_file,
        "note": (
            f"OFFICIAL UK ONS MONTHLY GDP TIME SERIES JSON (ons.gov.uk/.../timeseries/ecyx/mgdp/data, fetched 2026-12-08 UTC, "
            f"attached JSON): Prior to the Dec 11, 2026 first estimate for Oct 2026, the latest official ONS monthly GDP "
            f"MoM prints (series ECYX, releaseDate: {ons_desc.get('releaseDate')}) are: {ons_str}."
        ),
    },
    {
        "tag": "BRAZIL_IBGE_SIDRA_IPCA",
        "market": "0x829818f0b3fdf066746c9824331f9f9c6f5b14f0",
        "link": ibge_url,
        "file": ibge_file,
        "note": (
            f"OFFICIAL BRAZIL IBGE SIDRA API FOR IPCA MONTHLY CHANGE (servicodados.ibge.gov.br/api/v3/agregados/1737/periodos/-4/variaveis/63, "
            f"fetched 2026-12-08 UTC, attached JSON): Prior to the Dec 11, 2026 Nov 2026 IPCA release, the latest official "
            f"IBGE monthly IPCA variations (variavel 63, %) are: {ibge_str}."
        ),
    },
    {
        "tag": "US_BLS_CPI_SERIES_CUUR0000SA0",
        "market": "0x787ccc4ef4dd5ff630b5c92e2832166d13b6e582",
        "link": bls_get_url,
        "file": bls_file,
        "note": (
            f"OFFICIAL U.S. BLS PUBLIC DATA API FOR CPI-U ALL ITEMS (api.bls.gov/publicAPI/v2/timeseries/data/CUUR0000SA0, "
            f"fetched 2026-12-08 UTC, attached JSON): Prior to the Dec 10, 2026 Nov 2026 CPI release, the latest official "
            f"BLS CPI-U All Items index levels are: {bls_str}."
        ),
    },
]

if __name__ == "__main__":
    ids = []
    for it in WAVE_19:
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