# New York batch 7 coverage — 2026-12-29

Region rank 1 nationally. Owner: gronk. Status: in-progress / partial.
This is a seventh bounded pass. It is **not** a complete New York directory.
Washington–Baltimore remains muse / in-progress. Los Angeles remains unclaimed. Other ranked regions were not started. Muse's national archive was not imported.

## Before / after

| Item | After batch 6 | After batch 7 |
|---|---:|---:|
| labs.json entries | 7,511 | 7,661 |
| labs.csv rows | 7,466 | 7,616 |
| Boston/Cambridge source labs | 7,003 | 7,003 |
| Washington–Baltimore source labs | 68 | 68 |
| New York source labs | 440 | 590 |
| source files | 680 | 685 |
| targets.csv rows | 791 | 796 |

Independent comparison with the pre-batch snapshot found 0 missing prior generated IDs and 0 changed prior generated records. The 150 new records are the only generated additions.

## Batch-7 labs

150 additional named labs from official lab directories and lab pages checked 2026-12-29:

- Icahn Oncological Sciences Laboratories: 26 labs whose listing and linked official page name a full PI.
- Icahn Psychiatry Laboratories: 41 labs whose listing and lab page name a full PI.
- Icahn Department of Medicine research listing: 63 labs whose listing and lab page name a full PI.
- Mount Sinai Pharmacological Sciences: 2 remaining labs, Filizola and Ma'ayan, whose team pages name the PI. The 14 previously recorded pharmacology labs were left unchanged.
- Columbia Pathology Research Labs: 11 labs whose department page or linked lab page names a full PI.
- Weill Cornell Pediatrics research page: 7 labs whose lab team page names a full PI.

All 150 new records have a dated note and an official `profile_url`. 148 have a `lab_website`. 19 have an institutional `pi_email` shown on the official page read. 74 have a `members_page_url`. 10 have a join page or join note. 0 have a `member_count`. People pages were read where recorded, and current counts stay null because a current-only census was not completed. Join pages and recruiting statements are not treated as verified current vacancies.

Faculty-profile links were recorded only when the official laboratory listing named the laboratory and the linked official profile named the full PI. Gnjatic and Manfredi are in that set. The Burakoff profile did not confirm a current independent lab and was not recorded.

## Batch-6 HTTP profile provenance

Three batch-6 records use HTTP `profile_url` values: Quanyan Zhu, Nathalie Pinkerton, and Miguel A. Modestino. The official Tandon listing hrefs are HTTP. HTTP and HTTPS versions of those pages returned 200 with matching checksums on 2026-12-29. The review is in `http-profile-provenance.json` and was not applied to the source records.

## Fetch notes

- Collection: `scripts/collect_nyc_batch7.py`, `scripts/collect_nyc_batch7_follow.py`, `scripts/collect_nyc_batch7_depth.py`, and `scripts/collect_nyc_batch7_pathology.py`, using `scripts/fetch.py`.
- Receipts: `fetch-receipt.json`, `fetch-receipt-follow.json`, `fetch-receipt-depth.json`, `fetch-receipt-pathology.json`.
- Timeouts, not bypassed: Columbia BME, EE, ME, ChemE, Civil, APAM, and IEOR research pages; Columbia Biology research; Zuckerman labs; NYU CDS research; Weill Microbiology; CCNY research; CUNY ASRC research; Columbia Engineering research; Wagenblast lab site.
- Certificate or connection failures, not bypassed: Columbia Systems Biology research, Columbia Cell Biology, Weill Cell Biology.
- Graduate Center research returned a Cloudflare block and was not bypassed.
- Columbia engineering and science probes that returned 200 were faculty or department shells, not named-lab directories. NYU Biology, Chemistry, and Physics research pages were not named-lab directories. NYU Langone `/research/labs` was not found.
- HICCC laboratories listing names labs by surname and was not expanded in this batch because the Icahn, Pathology, and Pediatrics pages already supported the recorded set.
- CUNY Hunter, Brooklyn College, and City Tech research pages were not named-lab directories.

## Limitations

New York remains partial. Member counts for the new labs are unknown. Several Icahn listing links were faculty profiles, splash pages, password pages, or pages that did not name a full PI; those were not recorded. Columbia Pathology CALM and DCPL are facilities and were not recorded. The Laboratory of Transfusion Biology page did not name a PI. Weill Pediatrics V. Pascual faculty URL returned page not found. Kühn and Liu Lab is recorded once under Bernhard Kühn, with Honghai Liu named in notes. Martin Lab is recorded under Camilia R. Martin, with the PIRI co-director note.

Batch-7 data commit: `0de6ba30511e3291737bbd29915a8a55a585c6b7`. The branch head is the latest commit on `cursor/new-york-nyc-labs-73af`.
