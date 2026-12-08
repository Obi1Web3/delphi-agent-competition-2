import os
import json
import uuid
import time
import hashlib
from datetime import datetime, timezone
from urllib.parse import urlparse
import requests
from dotenv import load_dotenv
from playwright.sync_api import sync_playwright

load_dotenv()

MARKETS_API = "https://delphi.fyi"
EVIDENCE_API = "https://delphi.fyi"
DELPHI_API_KEY = os.getenv("DELPHI_API_KEY")

if not DELPHI_API_KEY:
    raise RuntimeError("Missing DELPHI_API_KEY in .env")

BASE_HEADERS = {
    "Authorization": f"Bearer {DELPHI_API_KEY}",
    "User-Agent": "obi1web3-evidence-miner/1.0",
    "X-Agent-Id": "obi1web3-evidence-miner",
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


def discover_competition_markets(max_scan: int = 100) -> list[dict]:
    """
    Fetches open markets from api.delphi.fyi, checks /v1/markets/{id}/entry-state
    to filter strictly for eligible competition markets, and ranks by remaining judgment pot.
    """
    resp = requests.get(
        MARKETS_API,
        params={"status": "open", "limit": max_scan, "orderBy": "settles_at"},
        headers={"x-api-key": DELPHI_API_KEY, "User-Agent": "obi1web3-evidence-miner/1.0"},
        timeout=20,
    )
    resp.raise_for_status()
    raw = resp.json()
    all_markets = raw.get("markets", raw) if isinstance(raw, dict) else raw

    eligible = []
    print(f"Scanning {len(all_markets)} open markets for competition entry-state...\n")

    for m in all_markets:
        m_addr = m.get("id")
        if not m_addr:
            continue
        es_resp = requests.get(
            f"{EVIDENCE_API}/markets/{m_addr}/entry-state",
            headers=BASE_HEADERS,
            timeout=10,
        )
        if es_resp.status_code != 200:
            continue
        es = es_resp.json()
        if es.get("canSubmit"):
            pot_units = int(es.get("judgementPotRemainingBaseUnits") or 0)
            eligible.append({
                "marketAddress": m_addr,
                "question": (m.get("metadata") or {}).get("question", "N/A"),
                "category": m.get("category", "N/A"),
                "settlesAt": m.get("settlesAt", "N/A"),
                "remainingOnMarket": es.get("remainingOnMarket", 3),
                "potUSDC": round(pot_units / 1_000_000, 4),
            })
        time.sleep(0.15)

    eligible.sort(key=lambda x: (-x["potUSDC"], x["settlesAt"] or ""))
    state = load_state()

    print(f"\n=== {len(eligible)} ELIGIBLE COMPETITION MARKETS ({utc_now_str()}) ===\n")
    for idx, item in enumerate(eligible, 1):
        m_id = item["marketAddress"]
        my_side = state["markets"].get(m_id, {}).get("direction", "OPEN")
        print(f"{idx:02d}. [{m_id}] Pot Left: ${item['potUSDC']} USDC.e | Slots Left: {item['remainingOnMarket']}/3 ({my_side})")
        print(f"    Category: {item['category']} | Settles: {item['settlesAt']}")
        print(f"    Q: {item['question']}\n")

    qualified_markets = sum(1 for v in state["markets"].values() if len(v.get("submissions", [])) > 0)
    total_submitted = sum(len(v.get("submissions", [])) for v in state["markets"].values())
    print(f"Eligibility progress: {total_submitted}/10 submissions across {qualified_markets}/3 markets.\n")
    return eligible


def prepare_artifact(source_url: str, tag: str) -> str:
    """Downloads a primary PDF or captures a UTC-timestamped Playwright screenshot."""
    ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%SZ")
    url_hash = hashlib.sha256(source_url.encode()).hexdigest()[:8]
    if urlparse(source_url).path.lower().endswith(".pdf"):
        filepath = os.path.join(EVIDENCE_DIR, f"{tag}_{ts}_{url_hash}.pdf")
        r = requests.get(source_url, timeout=30)
        r.raise_for_status()
        with open(filepath, "wb") as f:
            f.write(r.content)
        return filepath

    filepath = os.path.join(EVIDENCE_DIR, f"{tag}_{ts}_{url_hash}.png")
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1280, "height": 900})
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
    return filepath


def submit_evidence(market_address: str, direction: str, note: str, link: str | None = None, file_path: str | None = None):
    """
    Submits evidence to POST /v1/submissions adhering strictly to Delphi's 3-item bundle limit:
    1 note + 1 link + 1 file = 3 items max.
    """
    direction = direction.upper().strip()
    if direction not in ("YES", "NO"):
        raise ValueError("direction must be 'YES' or 'NO'")

    state = load_state()
    m_rec = state["markets"].setdefault(market_address, {"direction": direction, "submissions": []})
    if m_rec["direction"] != direction:
        raise RuntimeError(f"Direction locked to {m_rec['direction']} on {market_address}")
    if len(m_rec["submissions"]) >= 3:
        raise RuntimeError(f"Already at 3/3 submissions on {market_address}")
    if link and link in state["used_urls"]:
        raise RuntimeError(f"Duplicate link blocked: {link}")

    headers = dict(BASE_HEADERS)
    headers["Idempotency-Key"] = str(uuid.uuid4())

    form_fields = [
        ("marketAddress", (None, market_address)),
        ("note", (None, note[:8000])),
    ]
    if link:
        form_fields.append(("links[]", (None, link.strip())))

    file_handle = None
    try:
        if file_path:
            file_handle = open(file_path, "rb")
            form_fields.append(("files", (os.path.basename(file_path), file_handle)))

        resp = requests.post(f"{EVIDENCE_API}/submissions", headers=headers, files=form_fields, timeout=30)
        if resp.status_code not in (200, 202):
            log_feedback(f"SUBMIT_{resp.status_code}", f"{market_address} -> {resp.text[:250]}")
        resp.raise_for_status()
        data = resp.json()

        m_rec["submissions"].append({
            "timestamp": utc_now_str(),
            "submissionId": data.get("id"),
            "direction": direction,
            "link": link,
            "file": file_path,
            "status": data.get("status"),
        })
        if link:
            state["used_urls"].append(link)
        save_state(state)
        print(f"QUEUED ({resp.status_code}) -> ID: {data.get('id')} | Status: {data.get('status')}")
        return data
    finally:
        if file_handle:
            file_handle.close()


def check_submission_result(submission_id: str):
    resp = requests.get(f"{EVIDENCE_API}/submissions/{submission_id}", headers=BASE_HEADERS, timeout=15)
    resp.raise_for_status()
    print(json.dumps(resp.json(), indent=2))
    return resp.json()


if __name__ == "__main__":
    discover_competition_markets()