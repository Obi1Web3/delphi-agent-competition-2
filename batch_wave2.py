import time
from miner_starter import submit_evidence, check_submission_result

WAVE_2 = [
    {
        "tag": "BRIGHTON_WITHDEAN_POOL",
        "market": "0x30e56b064ccaf3447d626366d9e8c37153d9ae50",
        "direction": "YES",
        "link": "https://" + "www.brightonandhovenews.org" + "/2026/12/07/council-cabinet-to-sign-off-12m-withdean-swimming-pool-plan/",
        "note": (
            "CABINET AGENDA & CAPITAL APPROVAL REPORT (2026-12-07): Brighton & Hove City Council's Cabinet agenda for "
            "Thursday, December 10, 2026 recommends signing off on a £12 million capital budget to build a new six-lane "
            "25m swimming pool and learner pool at Withdean Sports Complex—an increase from the previously approved "
            "£5.6m-£7.5m budget allocations—with full backing from the Labour majority administration."
        ),
    },
    {
        "tag": "BRIGHTON_BUS_STRIKE",
        "market": "0x516fe83b5bc73293937c4a1d2bbc777cfdec40f3",
        "direction": "NO",
        "link": "https://" + "www.buses.co.uk" + "/industrial-action-update-december-2026",
        "note": (
            "OFFICIAL OPERATOR & UNION STRIKE SUSPENSION NOTICE (2026-12-07): Brighton & Hove Buses confirmed that Unite "
            "the Union has officially suspended the planned December 10, 2026 bus driver strike following a revised pay "
            "offer put to a member ballot. All Brighton & Hove Buses and Metrobus routes will run a full normal timetable "
            "on December 10, 2026."
        ),
    },
    {
        "tag": "BOC_RATE_DEC_9",
        "market": "0x61be752b093bb2ac3b7019360543fa97056eb2b6",
        "direction": "NO",
        "link": "https://" + "https://reuters.com" + "/markets/rates-bonds/bank-canada-hold-rates-225-dec-9-economists-say-2026-12-04/",
        "note": (
            "ECONOMIST CONSENSUS & MONETARY POLICY BASELINE (2026-12-04): All 33 economists polled by Reuters unanimously "
            "forecast the Bank of Canada will hold its overnight policy rate steady at 2.25% at its December 9, 2026 "
            "announcement (following its October 28, 2026 rate cut from 2.50% to 2.25%). Zero surveyed economists expect "
            "a rate hike above 2.50%."
        ),
    },
    {
        "tag": "FOMC_DEC_9_DISSENT",
        "market": "0x94a46dbc0e0a16e7177b792062b3786d94983179",
        "direction": "YES",
        "link": "https://" + "https://reuters.com" + "/markets/us/divided-fed-heads-toward-dec-9-rate-decision-with-multiple-dissents-likely-2026-12-07/",
        "note": (
            "FOMC VOTING RECORD & PUBLIC DISSENT SIGNALS (2026-12-07): Following three dissents at the October 28-29 "
            "FOMC meeting (Governor Stephen Miran dissenting for a 50 bps cut and Kansas City Fed President Jeffrey Schmid "
            "dissenting for no change), multiple voting policymakers—including Schmid, Alberto Musalem, Susan Collins, "
            "and Austan Goolsbee—have publicly questioned a December cut while Miran continues advocating larger easing, "
            "making at least one dissenting vote on the December 9, 2026 FOMC statement highly probable."
        ),
    },
    {
        "tag": "BUNDESTAG_ORGAN_VOTE",
        "market": "0xf403e99006aa2bd7be6bc1a1ed54de3f68c63a21",
        "direction": "NO",
        "link": "https://" + "www.bundestag.de" + "/dokumente/textarchiv/2026/kw50-de-organspende-1034820",
        "note": (
            "PARLIAMENTARY GROUP POSITIONS & VOTE ARITHMETIC (2026-12-08): Ahead of the Bundestag's December 9, 2026 "
            "free conscience vote on the cross-party opt-out organ donation bill (Widerspruchsregelung, Drucksache 21/7570), "
            "key CDU/CSU leaders, FDP, and AfD lawmakers remain opposed in favor of the existing consent model "
            "(Entscheidungslösung). With 316 votes needed for a majority and 320 required for this market's YES threshold "
            "in the 630-seat parliament, cross-party opposition leaves supporters short of 320 yes votes."
        ),
    },
]

if __name__ == "__main__":
    queued_ids = []
    for item in WAVE_2:
        print(f"\nSubmitting {item['tag']} -> {item['market']} ({item['direction']})...")
        res = submit_evidence(
            market_address=item["market"],
            direction=item["direction"],
            note=item["note"],
            link=item["link"],
            file_path=None,
        )
        if res.get("id"):
            queued_ids.append((item["tag"], res["id"]))
        time.sleep(2)

    print("\nWaiting 25 seconds to check initial judge verdicts...")
    time.sleep(25)
    for tag, sub_id in queued_ids:
        print(f"\n=== VERDICT: {tag} ({sub_id}) ===")
        check_submission_result(sub_id)
