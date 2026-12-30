# New York five-lab pilot coverage — 2026-12-29

Region rank 1 nationally. Owner: gronk. Status: in-progress / partial.
This is a bounded functionality pilot of **five** named NYC-area labs, **not** a complete region directory.

## Before / after

| Item | Before | After |
|---|---:|---:|
| labs.json entries | 7,071 | 7,076 |
| Boston/Cambridge source labs | 7,003 | 7,003 |
| Washington–Baltimore source labs | 68 | 68 |
| New York source labs | 0 | 5 |
| source files | 668 | 671 |
| targets.csv rows | 778 | 781 |

## Labs recorded

| Lab | Institution | PI | Members | Small (≤10) | PI email | Join/contact page |
|---|---|---|---:|---|---|---|
| Social Technologies Lab | Cornell Tech | Mor Naaman | 8 | yes | yes | contact section |
| Future Reality Lab | NYU CS | Kenneth Perlin | 5 | yes | yes | contact page |
| Geometric Computing Lab | NYU CS | Daniele Panozzo (co-lead Denis Zorin) | 13 | no | yes | none found |
| Causal Artificial Intelligence Lab | Columbia CS | Elias Bareinboim | 16 | no | yes | none found |
| Computer-Enabled Abilities Laboratory | Columbia CS | Brian A. Smith | 31 | no | yes | join page |

- Known size: 5/5. Small: 2/5. Institutional PI email: 5/5.
- `accepting_grad_students` is null for all five; no current-cycle statement was recorded.
- Join/contact pages are general recruiting or contact pages, not verified current vacancies.
- Unknown fields are null. Counts come from roster pages; alumni, affiliated faculty, and external collaborators are excluded.

## Sources and fetch notes

- Collection script: `scripts/collect_nyc_pilot.py` (uses `scripts/fetch.py`: cache, robots.txt, 1s/host).
- Validator: `scripts/validate_nyc_pilot.py`.
- Evidence excerpts: `data/expansion/new-york/2026-12-29/evidence/`.
- Cornell Tech `https://tech.cornell.edu/research/labs/` lists shared facilities, not PI labs. Social Technologies Lab was confirmed on the Cornell Tech faculty profile and `http://stech.nyc/`.
- NYU CS research-areas listing names Future Reality Lab and Geometric Computing Lab. `https://cs.nyu.edu/home/people/faculty.html` returned 403 to the project User-Agent and was not bypassed; `https://cs.nyu.edu/dynamic/people/faculty/` was used.
- Columbia CS labs listing names the two recorded labs. Department lab pages rendered empty; official lab sites were used. Columbia `/wp-json/` is robots-disallowed and was not used.
- `shiriazenkot.com` robots.txt Disallow `/`; not fetched.
- CILVR (`wp.nyu.edu`, Crawl-delay 30) is multi-PI and was not recorded in this five-lab set.
- Wan Lab people page had no named roster and was left out of the five records.

## Remaining work

- New York is **not** complete. Do not mark the region complete.
- Remaining Cornell Tech, NYU CS, and Columbia CS labs were not collected.
- Other NYC-area institutions on the regional worklist were not started.
- Field-level freshness review of these five records is still pending.
- Washington–Baltimore remains muse / in-progress. Boston/Cambridge baseline is unchanged.
