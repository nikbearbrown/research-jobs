# New York batch 3 coverage — 2026-12-29

Region rank 1 nationally. Owner: gronk. Status: in-progress / partial.
This is a third bounded pass after the five-lab pilot and batch 2. It is **not** a complete New York directory.

## Before / after

| Item | After batch 2 | After batch 3 |
|---|---:|---:|
| labs.json entries | 7,103 | 7,163 |
| labs.csv rows | 7,058 | 7,118 |
| Boston/Cambridge source labs | 7,003 | 7,003 |
| Washington–Baltimore source labs | 68 | 68 |
| New York source labs | 32 | 92 |
| source files | 673 | 677 |
| targets.csv rows | 783 | 788 |

## Batch-3 labs

60 additional named labs from official pages:

- Rockefeller Heads of Laboratories: 21 additional labs (Cao through Kapoor, skipping A. James Hudspeth). Sizes stay null because roster pages were not read.
- MSK Research Labs listing page 1: 10 labs. Emails decoded from the listing where shown.
- Mount Sinai Pharmacological Sciences: 14 named laboratories. 11 have roster counts.
- Weill Cornell Pathology: 8 named laboratories from the department listing. Emails and sizes stay null.
- Columbia Biochemistry and Molecular Biophysics: 7 named labs whose pages name the PI. Hendrickson 7 and Kandel 10 have roster counts. Greenwald's lab page says the lab is no longer accepting Ph.D. students.

Batch-3 additions: 21 with a PI email, 13 with a size, 12 of those small.

Unknown fields are null. Counts come from roster pages; alumni are excluded. Join/contact pages and lab recruiting statements are not treated as verified current vacancies.

## Fetch notes

- Collection: `scripts/collect_nyc_batch3.py` using `scripts/fetch.py`.
- Evidence: `data/expansion/new-york/2026-12-29/batch3/fetch-receipt.json` (URL, status, SHA-256, short excerpt).
- CUNY ASRC faculty pages, Columbia Biology neuroscience listing, and Weill Brain & Mind research directory timed out in Playwright and were not bypassed.
- Fitzpatrick lab page closed the connection. Frank lab page returned 404.
- Several Mount Sinai lab sites failed or showed a robot challenge and were not recorded.
- A. James Hudspeth was not recorded because the Rockefeller profile shows 1945-2025.
- Los Angeles remains unclaimed. Washington–Baltimore remains muse / in-progress. Other ranked US regions were not started.
