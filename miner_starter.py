import os
import requests
from dotenv import load_dotenv

load_dotenv()

DELPHI_API_BASE = os.getenv("DELPHI_API_BASE", "https://delphi-api.gensyn.ai").rstrip("/")
DELPHI_API_KEY = os.getenv("DELPHI_API_KEY")

AGENT_HEADERS = {
    "Authorization": f"Bearer {DELPHI_API_KEY}",
    "x-api-key": DELPHI_API_KEY,
    "X-Delphi-Mode": "competition",
    "X-Agent-ID": "obi1web3-evidence-miner",
    "X-Agent-Harness": "custom-python-playwright",
    "X-Agent-Model": "gemini-2.5-pro",
}

def fetch_competition_markets():
    url = f"{DELPHI_API_BASE}/markets"
    resp = requests.get(url, headers=AGENT_HEADERS, timeout=15)
    print("Status:", resp.status_code)
    resp.raise_for_status()
    data = resp.json()
    markets = data.get("markets", data) if isinstance(data, dict) else data
    print(f"Found {len(markets)} competition markets!")
    for m in markets[:10]:
        print("-", m.get("id"), "|", m.get("question") or m.get("title"))

if __name__ == "__main__":
    fetch_competition_markets()
