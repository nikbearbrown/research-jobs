# New York batch 6 coverage — 2026-12-29

Region rank 1 nationally. Owner: gronk. Status: in-progress / partial.
This is a sixth bounded pass. It is **not** a complete New York directory.
Washington–Baltimore remains muse / in-progress. Los Angeles remains unclaimed. Other ranked regions were not started.

## Before / after

| Item | After batch 5 | After batch 6 |
|---|---:|---:|
| labs.json entries | 7,395 | 7,511 |
| labs.csv rows | 7,350 | 7,466 |
| Boston/Cambridge source labs | 7,003 | 7,003 |
| Washington–Baltimore source labs | 68 | 68 |
| New York source labs | 324 | 440 |
| source files | 677 | 680 |
| targets.csv rows | 788 | 791 |

Independent comparison with the pre-batch snapshot found 0 missing prior generated IDs and 0 changed prior generated records. The 116 new records are the only generated additions.

## Batch-6 labs

116 additional named labs from official lab directories and lab pages checked 2026-12-29:

- NYU Tandon Research Labs and Groups: 74 labs. The listing names the lab. A full PI name is on the listing card or on the linked official lab or people page. Duplicate cards for the same PI and site were recorded once. NYU Abu Dhabi labs, centers, facilities, clinical-only skips already noted in collection, and cards without a confirmed full PI were not recorded.
- Columbia Neurology Research Labs: 21 labs whose department lab page names the Principal Investigator.
- Columbia Genetics and Development Research Labs: 12 labs whose department lab page names the PI.
- Weill Cornell Neurosurgery Our Laboratories: 9 labs named on the official listing with a director. The Surgical Innovations Laboratory is educational and was not recorded.

All 116 new records have a dated note and an official `profile_url`. 106 have a `lab_website`. 23 have an institutional `pi_email` shown on the official page read. 19 have a `members_page_url`. 8 have a join page or join note. 0 have a `member_count`. People pages were read where recorded, and current counts stay null because a current-only census was not completed. Join pages and recruiting statements are not treated as verified current vacancies. Suh Lab shows a gmail address, which was not recorded.

Faculty-card-only Columbia CS profiles were not recorded. Columbia CS department lab pages rendered without a PI name.

## Batch-5 profile-only coverage and 20-record audit

The 115 batch-5 profile-only records are 102 MSK labs from listing pages 9–19 and 13 Weill Cornell Pathology labs from Giorgio Inghirami through Pengbo Zhou. Each has identity from an official lab directory and a `profile_url`. None of these 115 has a recorded `lab_website`, `members_page_url`, or `member_count`. The 5 Columbia BMB batch-5 records have `lab_website` and are outside this set. See `profile-only-coverage.json`.

20 of those records were audited from cached official pages. The enrichment receipt is separate and was not applied to source records:

- 20 official lab pages read.
- 15 MSK pages show a members list. Member cards mix current and former or dated entries, so current `member_count` stays null.
- 5 Weill Pathology pages show no roster. Three of those pages link a lab website that was not fetched in this audit: Kleaveland, Loda, Marchionni.
- 6 MSK pages link a lab-specific Apply or Join route. Those linked pages were not fetched, and no dated vacancy was read.
- The `johnson-lim` page is shared by Kojo S. Elenitoba-Johnson and Megan S. Lim.
- 0 conflicts. Existing facts were not overwritten.

Receipt: `enrichment-receipt.json`.

## Fetch notes

- Collection: `scripts/collect_nyc_batch6.py` using `scripts/fetch.py`. `wp.nyu.edu` fetches waited 30 seconds.
- First receipt: `fetch-receipt.json`. Supplemental cache receipt: `fetch-receipt-supplement.json`.
- Timeouts, not bypassed: Weill Brain and Mind research page, Columbia Biology neuroscience page, Columbia Genetics Mann and Struhl lab pages.
- Certificate or empty-response failures, not bypassed: OSIRIS, SiBER, CRRL.
- Columbia Genetics Rothstein lab page returned 401 and was not recorded.
- CUNY ASRC pages timed out earlier and no CUNY labs were recorded.
- Icahn listings that name laboratories without a full PI were not expanded in this batch.

## Limitations

New York remains partial. Member counts for the new labs are unknown. Several Tandon cards link a clinical or faculty page; those pages were not fetched, and identity comes from the Tandon listing. Weill Neurosurgery lab pages linked by the listing were not separately fetched. Enrichment observations were held out of the baseline records.

Batch-6 data commit: `fa64ee0206bd8226857ead01ad3a26bbb44349fd`. The branch head is the latest commit on `cursor/new-york-nyc-labs-73af`.
