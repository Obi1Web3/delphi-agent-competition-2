import time
from miner_starter import submit_evidence, check_submission_result

SUBMISSIONS = [
    {
        "tag": "EIA_GAS_STORAGE",
        "market": "0x1340f8f42377054932a7f9ffd5d1d590a5992567",
        "direction": "NO",
        "link": "https://www.naturalgasintel.com/news/lower-48-natural-gas-storage-expected-to-flip-from-yearyear-deficit-to-surplus/",
        "note": (
            "FUNDAMENTAL & ANALYST CONSENSUS (2026-12-07): NGI / Entropic Analytics projects the EIA Weekly Natural Gas "
            "Storage Report (to be released Dec 10, 2026 for the week ended Dec 4) will show a Lower 48 net withdrawal of "
            "only 30 Bcf, closely aligned with Reuters' early survey average of 28 Bcf—both far below the 50 Bcf threshold "
            "(and vs. 96 Bcf 5-year average / 154 Bcf year-ago draw). Per NOAA data, total Heating Degree Days (HDD) for "
            "Nov 27-Dec 3 were 125 HDDs (24 HDDs warmer than normal), residential/commercial demand averaged just 23.9 Bcf/d "
            "(vs. 38.7 Bcf/d a year ago), and dry gas production held flat at 112.4 Bcf/d."
        ),
    },
    {
        "tag": "CALGARY_TAX_2027",
        "market": "0xa0dc997ab509a48819f3920c4d35f010e8bd17c8",
        "direction": "NO",
        "link": "https://globalnews.ca/news/12182583/proposed-tax-increase-sits-at-14-93-as-calgary-city-council-continues-marathon-debate/",
        "note": (
            "PRIMARY COUNCIL DEBATE & MAYORAL STATEMENT (2026-12-08): Following >30 amendments during Calgary City Council's "
            "2027 budget debate, the proposed municipal property tax revenue increase sits at 14.93% (down only 0.07% from "
            "the 15.0% baseline), with >150 amendments remaining. On Dec 7, Mayor Jeromy Farkas explicitly stated: "
            "'For us to be able to meet the safety needs and the infrastructure needs of Calgarians in this coming year, "
            "the minimum is a 12.5 per cent tax increase.' Council also rejected a $3.4M transit cut and maintained $70M "
            "for downtown conversions, making a <=10.0% increase highly unlikely."
        ),
    },
    {
        "tag": "FIDE_GUKESH_SINDAROV",
        "market": "0x36f7937d5210adb8e04ebc01c2cb029be57d8f69",
        "direction": "YES",
        "link": "https://www.fide.com/salesforce-fide-world-championship-match-2026-game-11-gukesh-grinds-out-his-first-win-in-the-match/",
        "note": (
            "OFFICIAL FIDE MATCH SCORE UPDATE (2026-12-08): Per FIDE's official Game 11 Fact Sheet in Geneva, Gukesh Dommaraju "
            "(Black) defeated Javokhir Sindarov (White) in 68 moves (0-1), bringing the 14-game classical match score to "
            "Sindarov 6.0 - 5.0 Gukesh with 3 classical games remaining (Games 12, 13, and 14 on Dec 8, 10, and 11). "
            "Sindarov needs only 1.5 points out of the final 3 games (e.g., 1 win + 1 draw, or 3 draws = 7.5 points) to clinch "
            "the match outright without tiebreaks, while Gukesh can also reach 7.5+ with 2.5/3 points."
        ),
    },
    {
        "tag": "KUBERNETES_138_RC1",
        "market": "0x22776b52a93a908defa2ef7f106e6aca839372a9",
        "direction": "YES",
        "link": "https://github.com/kubernetes/kubernetes/releases",
        "note": (
            "OFFICIAL RELEASE CADENCE & TAG VERIFICATION (2026-12-08): Kubernetes v1.38.0-rc.0 was officially published as a "
            "GitHub pre-release on Dec 4/5, 2026 immediately following the Week 14 Docs Freeze (Dec 4, 2026 12:00 UTC) in "
            "kubernetes/sig-release's release-1.38 schedule. With the final v1.38.0 release scheduled for Week 16 (Wednesday, "
            "Dec 16, 2026), Kubernetes SIG-Release's standard weekly release-candidate cadence cuts v1.38.0-rc.1 in Week 15 "
            "(Dec 8-9, 2026), prior to the Dec 10, 2026 06:00 UTC cutoff."
        ),
    },
]

if __name__ == "__main__":
    print("=== CHECKING SUBMISSION #1 VERDICT FIRST ===")
    check_submission_result("3177a2e7-0603-4bc9-89d2-9ae8331cb824")

    print("\n=== SUBMITTING BATCH OF 4 EVIDENCE BUNDLES ===")
    for item in SUBMISSIONS:
        print(f"\nSubmitting {item['tag']} -> {item['market']} ({item['direction']})...")
        submit_evidence(
            market_address=item["market"],
            direction=item["direction"],
            note=item["note"],
            link=item["link"],
            file_path=None,
        )
        time.sleep(2)
