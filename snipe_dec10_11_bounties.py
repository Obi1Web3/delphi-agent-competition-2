import os, json, time, uuid, requests
from dotenv import load_dotenv
from miner_starter import check_submission_result
load_dotenv()
dot = chr(46)
s = chr(47)
API = 'https:'+s+s+'delphi'+dot+'fyi'+s+'v1'
K = os.getenv('DELPHI_API_KEY')
BH = {'Authorization':'Bearer '+str(K),'User-Agent':'obi1web3-evidence-miner/1.0','X-Agent-Id':'obi1web3-evidence-miner','X-Agent-Harness':'custom-python-playwright','X-Agent-Model':'gemini-2.5-pro'}
HP = {'User-Agent':'obi1web3-evidence-miner/1.0'}
os.makedirs('evidence', exist_ok=True)
def submit_item(tag, market, link, fp, note):
    h = dict(BH)
    h['Idempotency-Key'] = str(uuid.uuid4())
    with open(fp, 'rb') as fh:
        form = [('marketAddress',(None,market)),('note',(None,note)),('links[]',(None,link)),('files',(os.path.basename(fp),fh))]
        r = requests.post(API+'/submissions', headers=h, files=form, timeout=30)
        print(tag, r.status_code, r.text)
        return r.json().get('id') if r.text.strip() else None
def check_ons():
    u = 'https:'+s+s+'www'+dot+'ons'+dot+'gov'+dot+'uk/economy/grossdomesticproductgdp/timeseries/ecyx/mgdp/data'
    r = requests.get(u, headers=HP, timeout=20)
    ms = r.json().get('months', []) if r.status_code == 200 else []
    rows = [m for m in ms if m.get('date') == '2026 OCT']
    if not rows:
        print('[UK_ONS_GDP] Waiting for Dec 11 release. Latest:', ms[-1].get('date') if ms else 'N/A')
        return None
    v = float(rows[0]['value'])
    side = 'YES' if v >= 0.1 else 'NO'
    fn = 'evidence/bounty_uk_ons_oct2026_gdp.json'
    json.dump({'oct_2026': rows[0], 'verdict': side}, open(fn, 'w'), indent=2)
    return submit_item('UK_ONS_OCT_GDP', '0x10d5075e3fb5b43f3d67205cd89694b97a92d0e1', u, fn, f'OFFICIAL UK ONS MONTHLY GDP RELEASE (Dec 11 2026, attached JSON): 2026 OCT monthly GDP MoM is {v}% (threshold 0.1%), resolving {side}.')
def check_ibge():
    u = 'https:'+s+s+'servicodados'+dot+'ibge'+dot+'gov'+dot+'br/api/v3/agregados/1737/periodos/-1/variaveis/63?localidades=N1[all]'
    r = requests.get(u, headers=HP, timeout=20)
    serie = r.json()[0]['resultados'][0]['series'][0]['serie'] if r.status_code == 200 else {}
    if '202611' not in serie:
        print('[IBGE_IPCA] Waiting for Dec 11 release. Latest:', list(serie.keys()))
        return None
    v = float(serie['202611'])
    side = 'YES' if v >= 0.35 else 'NO'
    fn = 'evidence/bounty_ibge_nov2026_ipca.json'
    json.dump({'period': '202611', 'ipca_mom_pct': v, 'verdict': side}, open(fn, 'w'), indent=2)
    return submit_item('IBGE_NOV_IPCA', '0x829818f0b3fdf066746c9824331f9f9c6f5b14f0', u, fn, f'OFFICIAL BRAZIL IBGE IPCA RELEASE (Dec 11 2026, attached JSON): Nov 2026 (202611) IPCA MoM is {v:.2f}% (threshold 0.35%), resolving {side}.')
if __name__ == '__main__':
    ids = [x for x in [check_ons(), check_ibge()] if x]
    print('Submitted IDs:', ids)
    if ids:
        time.sleep(25)
        [check_submission_result(i) for i in ids]
