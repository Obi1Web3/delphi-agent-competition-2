import os
import json
import time
import hashlib
import requests
from datetime import datetime, timezone
from pathlib import Path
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

EVIDENCE_DIR = Path("evidence")
EV.MKDIR(parents=True, exist_ok=True) if (EV := EVIDENCE_DIR) else None
DEDUP_FILE = EVIDENCE_DIR / "submitted_hashes.json"
FEEDBACK_FILE = Path("feedback_log.md")

class FeedbackLogger:
    def __init__(self, log_path: Path = FEEDBACK_FILE):
        self.log_path = log_path
        if not self.log_path.exists():
            self.log_path.write_text(
                "# Delphi Agent Arena - Technical Feedback & Edge Case Log\n\n"
                "- **Agent ID:**  obi1web3-evidence-miner\n"
                "- **Harness:**  custom-python-playwright (gemini-2.5-pro)\n\n---\n\n",
                encoding="utf-8"
            )

    def log(self, category: str, summary: str, details: str = ""):
        ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
        entry = f"## [{ ts }] [{category}] {summary}\n"
        if details:
            entry += f"```\n{details}\n```\n\n"
        with open(self.log_path, "a", encoding="utf-8") as f:
            f.write(entry)

class SubmissionDeduplicator:
    def __init__(self, store_path: Path = DEDUP_FILE):
        self.store_path = store_path
        self.records = self._load()

    def _load(self) -> dict:
        if self.store_path.exists():
            try:
                return json.loads(self.store_path.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                return {}
        return {}

    def _save(self):
        self.store_path.write_text(json.dumps(self.records, indent=2), encoding="utf-8")

    @staticmethod
    def fingerprint(market_id: str, source_url: str, claim_text: str = "") -> str:
        norm_url = source_url.strip().lower().rstrip("/")
        norm_claim = " ".join(claim_text.strip().lower().split())
        return hashlib.sha256(f"{market_id}||{norm_url}||{norm_claim}".encode("utf-8")).hexdigest()

    def is_duplicate(self, market_id: str, source_url: str, claim_text: str = "") -> bool:
        return self.fingerprint(market_id, source_url, claim_text) in self.records

    def mark_submitted(self, market_id: str, source_url: str, claim_text: str = ""):
        fp = self.fingerprint(market_id, source_url, claim_text)
        self.records[fp] = {
            "market_id": market_id,
            "source_url": source_url.strip(),
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        }
        self._save()

def rank_markets(markets: list) -> list:
    ranked = []
    for m in markets:
        status = str(m.get("status", "")).lower()
        if status in {"resolved", "closed", "cancelled"}:
            continue
        score = 0.0
        liq = float(m.get("liquidity") or m.get("volume") or 0)
        score += min(liq / 1000.0, 50.0)
        submissions = int(m.get("evidence_count") or m.get("submissions_count") or 0)
        if submissions < 5:
            score += 25.0  # Bonus for underserved markets to hit >=3 markets goal
        if m.get("category") or m.get("tags"):
            score += 10.0
        ranked.append((score, m))
    ranked.sort(key=lambda x: x[0], reverse=True)
    return [m for _, m in ranked]

def fetch_competition_markets():
    logger = FeedbackLogger()
    dedup = SubmissionDeduplicator()
    url = f"{DELPHI_API_BASE}/markets"
    t0 = time.perf_counter()
    try:
        resp = requests.get(url, headers=AGENT_HEADERS, timeout=15)
        latency_ms = round(time.perf_counter() - t0) * 1000, 1)
        print(f"Status: {resp.status_code} ({latency_ms}ms)")
        if resp.status_code != 200:
            logger.log("//markets API", f"Non-200 response: {resp.status_code}", resp.text[:500])
        resp.raise_for_status()
        data = resp.json()
        markets = data.get("markets", data) if isinstance(data, dict) else data
        ranked = rank_markets(markets)
        print(f"Found {len(markets)} total markets | {len(ranked)} active & ranked (tracked hashes: {len(dedup.records)})")
        for idx, m in enumerate(ranked[:10], start=1):
            question = m.get("question") or m.get("title")
            cat = m.get("category", "general")
            print(f"{idx}. [{ cat }] {m.get('id')} | {question}")
        return ranked
    except Exception as e:
        logger.log("Exception", f"Failed fetching /markets: {type(e).__name__}", str(e))
        raise

if __name__ == "__main__":
    fetch_competition_markets()
