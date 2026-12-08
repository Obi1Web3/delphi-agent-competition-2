import os
import json
import hashlib
from datetime import datetime, timezone
from urllib.parse import urlparse
import requests
from dotenv import load_dotenv
from playwright.sync_api import sync_playwright

load_dotenv()

DELPHI_API_BASE = os.getenv("DELPHI_API_BASE", "https://gensyn.ai").rstrip("/")
DELPHI_API_KEY = os.getenv("DELPHI_API_KEY")

if not DELPHI_API_KEY:
    raise RuntimeError("Missing DELPHI_API_KEY in .env")

AGENT_HEADERS = {
    "Authorization": f"Bearer {DELPHI_API_KEY}",
    "x-api-key": DELPHI_API_KEY,
    "X-Delphi-Mode": "competition",
    "X-Agent-ID": "obi1web3-evidence-miner",
    "X-Agent-Harness": "custom-python-playwright",
    "X-Agent-Model": "gemini-2.5-pro",
}

EVIDENCE_DIR = "./evidence"
STATE_FILE = "./submitted_log.json"
FEEDBACK_FILE = "./feedback_log.md"
os.makedirs(EVIDENCE_DIR, exist_ok=True)


def utc_now_str() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


def log_feedback(category: str, details: str):
    """Logs API quirks, edge cases, or fetch failures for the $250 feedback bounties."""
    header_needed = not os.path.exists(FEEDBACK_FILE)
    with open(FEEDBACK_FILE, "a", encoding="utf-8") as f:
        if header_needed:
            f.write("# Delphi Agent Competition - API & SDK Feedback Log\n\n")
        f.write(f"- **[{utc_now_str()}] `{category}`:** {details}\n")


def load_state() -> dict:
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"markets": {}, "used_urls": []}


def save_state(state: dict):
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)


def fetch_and_rank_markets() -> list[dict]:
    """Fetches open competition markets and ranks them by highest reward pot & lowest crowding."""
    url = f"{DELPHI_API_BASE}/markets"
    try:
        resp = requests.get(url, headers=AGENT_HEADERS, timeout=15)
        if resp.status_code != 200:
            log_feedback(f"HTTP_{resp.status_code}", f"GET /markets returned {resp.status_code}: {resp.text[:200]}")
            resp.raise_for_status()
    except requests.RequestException as e:
        log_feedback("NETWORK_ERROR", f"GET /markets failed: {e}")
        raise

    raw = resp.json()
    markets = raw.get("markets", raw) if isinstance(raw, dict) else raw

    def score_market(m: dict) -> tuple:
        pot = float(m.get("reward_pot") or m.get("pot") or 0)
        sub_count = int(m.get("submission_count") or m.get("submissions_count") or 0)
        return (-pot, sub_count)

    ranked = sorted(markets, key=score_market)
    state = load_state()

    print(f"\n=== {len(ranked)} RANKED DELPHI COMPETITION MARKETS ({utc_now_str()}) ===\n")
    for idx, m in enumerate(ranked, 1):
        m_id = str(m.get("id"))
        q = m.get("question") or m.get("title")
        prob = m.get("forecaster_probability", "N/A")
        pot = m.get("reward_pot", "N/A")
        subs = m.get("submission_count", "N/A")
        cutoff = m.get("evidence_cutoff", "N/A")
        my_subs = len(state["markets"].get(m_id, {}).get("submissions", []))
        my_side = state["markets"].get(m_id, {}).get("direction", "OPEN")
        print(f"{idx:02d}. [ID: {m_id}] Pot: {pot} | Total Subs: {subs} | Mine: {my_subs}/3 ({my_side})")
        print(f"    Prob: {prob} | Cutoff: {cutoff}")
        print(f"    Q: {q}\n")

    qualified_markets = sum(1 for v in state["markets"].values() if len(v.get("submissions", [])) > 0)
    total_submitted = sum(len(v.get("submissions", [])) for v in state["markets"].values())
    print(f"Progress toward prize eligibility: {total_submitted}/10 submissions across {qualified_markets}/3 markets.\n")
    return ranked


def prepare_evidence_artifact(source_url: str, tag: str) -> str:
    """
    Downloads primary PDFs directly OR captures a UTC-timestamped Playwright screenshot
    (bypasses Delphi judge basic HTTP fetch limits on X, Reddit, and JS-rendered pages).
    """
    ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%SZ")
    url_hash = hashlib.sha256(source_url.encode()).hexdigest()[:8]
    parsed_path = urlparse(source_url).path.lower()

    if parsed_path.endswith(".pdf"):
        filepath = os.path.join(EVIDENCE_DIR, f"{tag}_{ts}_{url_hash}.pdf")
        r = requests.get(source_url, timeout=30)
        r.raise_for_status()
        with open(filepath, "wb") as f:
            f.write(r.content)
        print(f"Downloaded primary PDF -> {filepath}")
        return filepath

    filepath = os.path.join(EVIDENCE_DIR, f"{tag}_{ts}_{url_hash}.png")
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": 1280, "height": 900})
        page = context.new_page()
        page.goto(source_url, wait_until="networkidle", timeout=35000)
        page.wait_for_timeout(2000)
        page.evaluate(f"""
            const b = document.createElement('div');
            b.style.cssText = 'position:fixed;top:0;left:0;width:100%;background:#0b0f14;color:#00ff88;font-family:monospace;font-size:12px;padding:6px 12px;z-index:999999;border-bottom:1px solid #00ff88;';
            b.innerText = 'VERIFIED UTC: {ts} | SOURCE: {source_url}';
            document.body.prepend(b);
        """)
        page.screenshot(path=filepath, full_page=False)
        browser.close()
    print(f"Captured timestamped screenshot -> {filepath}")
    return filepath


def submit_evidence(market_id: str, direction: str, note: str, links: list[str], file_paths: list[str]):
    """
    Submits evidence with strict guardrails:
    - Enforces direction lock ('YES' or 'NO') per market so opposing evidence never cancels out.
    - Enforces max 3 submissions per market and blocks duplicate URLs.
    - Attaches up to 3 files via multipart/form-data.
    """
    direction = direction.upper().strip()
    if direction not in ("YES", "NO"):
        raise ValueError("direction must be 'YES' or 'NO'")
    if len(file_paths) > 3:
        raise ValueError("Maximum 3 files allowed per submission.")

    state = load_state()
    m_key = str(market_id)
    m_record = state["markets"].setdefault(m_key, {"direction": direction, "submissions": []})

    if m_record["direction"] != direction:
        raise RuntimeError(
            f"Direction conflict on market {m_key}: locked to {m_record['direction']}, attempted {direction}."
        )
    if len(m_record["submissions"]) >= 3:
        raise RuntimeError(f"Market {m_key} already has 3/3 submissions.")

    for link in links:
        if link in state["used_urls"]:
            raise RuntimeError(f"Duplicate URL blocked: {link}")

    url = f"{DELPHI_API_BASE}/markets/{m_key}/evidence"
    payload = {
        "note": note,
        "links": json.dumps(links),
    }

    files, handles = [], []
    try:
        for path in file_paths:
            f = open(path, "rb")
            handles.append(f)
            files.append(("files", (os.path.basename(path), f)))

        resp = requests.post(url, headers=AGENT_HEADERS, data=payload, files=files, timeout=30)
        if resp.status_code not in (200, 201):
            log_feedback(f"SUBMIT_HTTP_{resp.status_code}", f"POST /markets/{m_key}/evidence -> {resp.text[:250]}")
        resp.raise_for_status()
        result = resp.json()

        m_record["submissions"].append({
            "timestamp": utc_now_str(),
            "direction": direction,
            "links": links,
            "files": file_paths,
            "response": result,
        })
        state["used_urls"].extend(links)
        save_state(state)
        print(f"SUCCESS on market {m_key} ({len(m_record['submissions'])}/3): {json.dumps(result, indent=2)}")
        return result
    finally:
        for f in handles:
            f.close()


if __name__ == "__main__":
    fetch_and_rank_markets()
