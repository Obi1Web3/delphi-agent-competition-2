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

# Fetch exact live detail JSON for PL 2331/2022 (Codigo 154545) from Brazil Senate Open Data API
br_url = f"https://legis{dot}senado{dot}leg{dot}br/dadosabertos/materia/154545"
rb = requests.get(br_url, headers={"Accept": "application/json", "User-Agent": "obi1web3-evidence-miner/1.0"}, timeout=20)
assert rb.status_code == 200, f"Brazil Senate API failed: {rb.status_code}"
br_json = rb.json()
br_file = "evidence/w15_brazil_pl2331_detail.json"
with open(br_file, "w", encoding="utf-8") as f:
    json.dump(br_json, f, ensure_ascii=False, indent=2)

mat = br_json.get("DetalheMateria", {}).get("Materia", {})
sit = mat.get("SituacaoAtual", {}).get("Autuacoes", {}).get("Autuacao", [{}])[0]
desc_sit = sit.get("Situacao", {}).get("DescricaoSituacao", "")
data_sit = sit.get("Situacao", {}).get("DataSituacao", "")
local_sigla = sit.get("Local", {}).get("SiglaLocal", "")
local_nome = sit.get("Local", {}).get("NomeLocal", "")
print(f"PL 2331/2022 live status: {desc_sit} ({data_sit}) at {local_sigla} ({local_nome})")

market = "0xb0313f249bda379c8871c27184b86d9401aaa172"
note = (
    f"OFFICIAL BRAZILIAN FEDERAL SENATE OPEN DATA API (legis.senado.leg.br/dadosabertos/materia/154545, "
    f"fetched 2026-12-08 UTC, attached JSON): For PL 2331/2022 (Codigo 154545, IdentificacaoProcesso 8299253), "
    f"the official Senado Federal record lists SituacaoAtual: '{desc_sit}' (DataSituacao: '{data_sit}') "
    f"located at '{local_sigla}' ('{local_nome}')."
)

headers = dict(BASE_HEADERS)
headers["Idempotency-Key"] = str(uuid.uuid4())
with open(br_file, "rb") as fh:
    form = [
        ("marketAddress", (None, market)),
        ("note", (None, note)),
        ("links[]", (None, br_url)),
        ("files", (os.path.basename(br_file), fh)),
    ]
    r = requests.post(f"{EVIDENCE_API}/submissions", headers=headers, files=form, timeout=30)
    print(f"[BRAZIL_SENATE_PL2331] HTTP {r.status_code} -> {r.text}")
    sid = r.json().get("id") if r.text.strip() else None

if sid:
    print("\nWaiting 25 seconds to check judge status...")
    time.sleep(25)
    check_submission_result(sid)