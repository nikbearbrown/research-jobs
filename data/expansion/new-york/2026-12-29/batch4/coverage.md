# New York batch 4 coverage — 2026-12-29

Region rank 1 nationally. Owner: gronk. Status: in-progress / partial.
This is a fourth bounded pass after the five-lab pilot, batch 2 and batch 3. It is **not** a complete New York directory.

## Before / after

| Item | After batch 3 | After batch 4 |
|---|---:|---:|
| labs.json entries | 7,163 | 7,275 |
| labs.csv rows | 7,118 | 7,230 |
| Boston/Cambridge source labs | 7,003 | 7,003 |
| Washington–Baltimore source labs | 68 | 68 |
| New York source labs | 92 | 204 |
| source files | 677 | 677 |
| targets.csv rows | 788 | 788 |

## Batch-4 labs

112 additional named labs from official pages:

- Rockefeller Heads of Laboratories: 45 remaining heads from Klinge through Zhao. The listing overlay shows 75 heads. A. James Hudspeth remains unrecorded because the profile shows 1945-2025. Sizes stay null because roster pages were not read.
- MSK Research Labs listing pages 2–8: 67 labs. Emails decoded where the listing shows an institutional or lab-domain address. Sean Brady and Hironori Funabiki cards were not recorded again because they point at Rockefeller laboratories already in the directory. One page-5 card mixes Hironori Funabiki and Timothy Ryan and was not recorded.

Batch-4 additions have no roster counts. Unknown fields are null. Join/contact pages and lab recruiting statements are not treated as verified current vacancies.

## Fetch notes

- Collection: `scripts/collect_nyc_batch4.py` using `scripts/fetch.py`.
- Evidence: `data/expansion/new-york/2026-12-29/batch4/fetch-receipt.json` (URL, status, SHA-256, short excerpt).
- Weill Cornell Pathology remaining listing labs, Mount Sinai pharmacology unread lab sites, and remaining Columbia BMB labs were rechecked at listing level and left for a later pass so this batch stays within 80–120.
- MSK listing still reports 183 faculty members across 19 pages; pages 9–19 were not collected.
- Los Angeles remains unclaimed. Washington–Baltimore remains muse / in-progress. Other ranked US regions were not started.
