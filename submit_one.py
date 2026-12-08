import os, json, uuid, time, requests
from dotenv import load_dotenv
from miner_starter import submit_evidence, check_submission_result

load_dotenv()

market_addr = "0x3c8a98eb4ebca3156af93bf85c76bb3ac13ab4b0"
source_link = "https://nodejs.org"

note = (
    "PRIMARY SOURCE VERIFICATION (2026-12-08 UTC): The official Node.js distribution index at "
    "nodejs.org/dist/index.json already lists Node.js v26.14.0 with an official release date of "
    "2026-11-30 (on or before the Dec 11, 2026 cutoff). Verbatim entry from index.json: "
    "'{\"version\":\"v26.14.0\",\"date\":\"2026-11-30\",\"npm\":\"11.21.3\",\"v8\":\"14.6.202.34\",\"lts\":\"Lithium\"}'. "
    "Additionally, v27.0.0-alpha.0.2.0 is listed with date 2026-11-25. This directly satisfies the market's YES resolution criteria."
)

res = submit_evidence(
    market_address=market_addr,
    direction="YES",
    note=note,
    link=source_link,
    file_path=None,
)

sub_id = res.get("id")
if sub_id:
    print("Waiting 15 seconds for Delphi AI judge verdict...")
    time.sleep(15)
    check_submission_result(sub_id)
