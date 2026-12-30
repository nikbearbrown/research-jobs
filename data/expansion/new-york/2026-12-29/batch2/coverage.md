# New York batch 2 coverage — 2026-12-29

Region rank 1 nationally. Owner: gronk. Status: in-progress / partial.
This is a second bounded pass after the five-lab pilot. It is **not** a complete New York directory.

## Before / after

| Item | After five-lab pilot | After batch 2 |
|---|---:|---:|
| labs.json entries | 7,076 | 7,103 |
| labs.csv rows | 7,031 | 7,058 |
| Boston/Cambridge source labs | 7,003 | 7,003 |
| Washington–Baltimore source labs | 68 | 68 |
| New York source labs | 5 | 32 |
| source files | 671 | 673 |
| targets.csv rows | 781 | 783 |

## Batch-2 labs

27 additional named labs from official pages:

- Cornell Tech: Matter of Tech Lab (Thijs Roumen, 10); AIRLab (Angelique Taylor, 14)
- Columbia CS: Wan Lab (Zishen Wan, size null — people page has no named roster)
- NYU Tandon listing: Game Innovation Lab, AI4CE, ALMA, Bui Lab, CERA Lab, DICE Lab, Secure Systems Laboratory, Holt Lab, Hudson Lab, Biomechatronics and Intelligent Robotics Lab, Davoli Lab, Urban Intelligence Lab, CommIT Group, Hartman Research Laboratory, Chunara Lab, EMERGE Lab
- Rockefeller Heads of Laboratories: Alushin, Bargmann, Bieniasz, Birsoy, Bonilla, Brady, Brivanlou, Campbell

Unknown fields are null. Counts come from roster pages; alumni are excluded. Join/contact pages and lab recruiting statements are not treated as verified current vacancies. `accepting_grad_students` is null for every new record.

NYU Abu Dhabi labs named on the Tandon listing (Zam / LAB-π, Qasaimeh AMMLab) were not recorded as New York labs.

## Fetch notes

- Collection: `scripts/collect_nyc_batch2.py` using `scripts/fetch.py`.
- Evidence: `data/expansion/new-york/2026-12-29/batch2/fetch-receipt.json` (URL, status, SHA-256, short excerpt).
- `wp.nyu.edu` Crawl-delay 30 honored.
- `http://alushinlab.rockefeller.edu/people/` and `/joinus/` returned ERR_CONNECTION_CLOSED; not bypassed.
- Hartman current-members listing is paginated and stale, so size stays null.
- Birsoy team page lists Gokhan Unlu as current and as alumni, so size stays null.
- Brivanlou lab-members page lists only the PI, so size stays null.
- Los Angeles remains unclaimed. Washington–Baltimore remains muse / in-progress.

## Remaining New York coverage

Not started or only partly covered: remaining Cornell Tech, NYU CS, Columbia CS, NYU Tandon and Rockefeller labs; Columbia and NYU beyond the units already opened; CUNY; Mount Sinai; Weill Cornell; NYU Grossman beyond labs that appeared on the Tandon listing; Memorial Sloan Kettering; Brookhaven; other ranked NYC institutions.
