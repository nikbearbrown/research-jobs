# New York batch 5 coverage — 2026-12-29

Region rank 1 nationally. Owner: gronk. Status: in-progress / partial.
This is a fifth bounded pass after the five-lab pilot and batches 2–4. It is **not** a complete New York directory.

## Before / after

| Item | After batch 4 | After batch 5 |
|---|---:|---:|
| labs.json entries | 7,275 | 7,395 |
| labs.csv rows | 7,230 | 7,350 |
| Boston/Cambridge source labs | 7,003 | 7,003 |
| Washington–Baltimore source labs | 68 | 68 |
| New York source labs | 204 | 324 |
| source files | 677 | 677 |
| targets.csv rows | 788 | 788 |

## Batch-5 labs

120 additional named labs from official pages:

- MSK Research Labs listing pages 9–19: 102 labs. Emails decoded where the listing shows an institutional address. Dana Pe'er's listing card shows a non-institutional address, which was not recorded as `pi_email`. Megan S. Lim is recorded as a distinct investigator; the listing links the same `johnson-lim` page already recorded for Kojo S. Elenitoba-Johnson. Timothy A. Ryan was not recorded because the listing links a Weill Cornell faculty directory page and no Weill lab page was read.
- Weill Cornell Pathology: 13 remaining listing labs. Lab pages name the PI. Unlabeled or member emails were not recorded as `pi_email`. Sizes stay null.
- Columbia BMB: 5 labs whose department lab page names the PI (Landweber, Maniatis, Palmer, Sternberg, Al-Hashimi). Sizes stay null.

Batch-5 additions have no roster counts. Unknown fields are null. Join/contact pages and lab recruiting statements are not treated as verified current vacancies.

## Fetch notes

- Collection: `scripts/collect_nyc_batch5.py` using `scripts/fetch.py`.
- Evidence: `data/expansion/new-york/2026-12-29/batch5/fetch-receipt.json` (URL, status, SHA-256, short excerpt).
- MSK listing still reports 183 faculty members across 19 pages. Recorded MSK labs are 179. Unrecorded listing names include Sean Brady and Hironori Funabiki (already recorded at Rockefeller), the mixed Funabiki/Ryan card, and Timothy A. Ryan.
- Columbia lab pages that loaded without a PI name in the text read were not recorded: Axel, Glasgow, Hobert, Sobolevsky, Steckelberg. Shapiro returned the department news page. Tavazoie shows only `PI: Saeed`; Zhang shows Chaolin without the full name. Fitzpatrick closed the connection; Frank returned a 404 body; Lomvardas, Mann, Sims and Zuker timed out.
- Mount Sinai remaining pharmacology sites: Filizola and Ma'ayan pages loaded but did not name the PI in the homepage text read. Iyengar returned a robot challenge; Aggarwal returned an empty response; Sobie closed the connection; Xue returned Cloudflare 522; Zhou returned a Cloudflare DNS error. Not bypassed.
- Los Angeles remains unclaimed. Washington–Baltimore remains muse / in-progress. Other ranked US regions were not started.
