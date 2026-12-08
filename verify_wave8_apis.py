import os
import re
import requests

os.makedirs("evidence", exist_ok=True)
dot = chr(46)
HEADERS = {"User-Agent": "obi1web3-evidence-miner/1.0"}

# 1. USDA FAS Weekly Export Sales Corn HTML table (Market #08 - $18.65 pot)
corn_url = f"https://apps{dot}fas{dot}usda{dot}gov/export-sales/h401{dot}htm"
r1 = requests.get(corn_url, headers=HEADERS, timeout=20)
print("1. USDA Corn Export Sales status:", r1.status_code, "| len:", len(r1.text))
if r1.status_code == 200:
    open("evidence/w8_usda_corn_verified.htm", "w", encoding="utf-8", errors="ignore").write(r1.text)
    txt = re.sub("<[^<]+?>", " ", r1.text)
    for l in [" ".join(x.split()) for x in txt.splitlines() if any(k in x for k in ("CORN", "WEEK ENDING", "2026", "NET SALES", "TOTAL"))][:10]:
        print("  ", l[:140])

# 2. FRED South Korea Merchandise Exports CSV (Market #19 - $16.14 pot)
fred_url = f"https://fred{dot}stlouisfed{dot}org/graph/fredgraph{dot}csv?id=XTEXVA01KRM667S"
r2 = requests.get(fred_url, headers=HEADERS, timeout=20)
print("\n2. FRED Korea Exports CSV status:", r2.status_code, "| len:", len(r2.text))
if r2.status_code == 200:
    lines = r2.text.strip().splitlines()
    tail = [lines[0]] + lines[-14:]
    open("evidence/w8_fred_korea_exports.csv", "w", encoding="utf-8").write("\n".join(tail))
    for l in tail:
        print("  ", l)