# Los Angeles Region Coverage Report — Batch 1+2 (2026-12-30)

Region: **Los Angeles (`los-angeles`)**, rank 3 in `data/regions.csv` (Los Angeles–Long Beach–Anaheim MSA: Los Angeles + Orange counties; FY2024 HERD $4.44B across 11 named institutions, $916,289/sq mi; supplemented by NASA JPL and Aerospace Corp. FFRDCs). Owner: `gronk`. Status: `in-progress` (partial first batch; not complete).

## Summary metrics

- **Discovered institutions in `data/targets.csv`:** 19 (California State University, Long Beach, Caltech, Carnegie Science, Cedars-Sinai Medical Center, Chapman University, Children's Hospital Los Angeles, City of Hope, Harvey Mudd College, Huntington Medical Research Institutes, J. Paul Getty Trust, Keck Graduate Institute, Milken Institute, NASA / Caltech, RAND Corporation, The Aerospace Corporation, The Lundquist Institute, UC Irvine, UCLA, USC)
- **Targets catalogued:** 46 total (12 attempted/partial, 34 remaining `todo`)
- **Distinct research labs collected:** 584 (across 12 source JSON files)
- **Verified small labs (<=10 current members incl. PI):** 16
- **Known-size labs:** 29 / 584 (5.0%) — all unknown sizes explicitly kept `null`
- **Verified professional PI emails:** 249 (42.6%)
- **Lab administrators recorded:** 153
- **Join / positions pages recorded:** 104 (17.8%)
- **Verified dated current openings:** 0 (all 104 recorded join pages are general prospective-student/postdoc/careers pages without explicit posting dates or deadlines; distinguished from dated vacancies)
- **People / team pages discovered:** 126

## Breakdown by source file

| Source ID | Institution | Unit | Labs | Non-lab excluded | Known size | Small (<=10) | PI emails | Admins | Join pages | People pages |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `caltech-cms` | Caltech | Department of Computing + Mathematical Sciences | 32 | 21 | 6 | 2 | 9 | 28 | 11 | 14 |
| `caltech-bbe` | Caltech | Division of Biology and Biological Engineering | 59 | 10 | 8 | 5 | 43 | 30 | 22 | 36 |
| `caltech-pma` | Caltech | Division of Physics, Mathematics and Astronomy | 49 | 28 | 0 | 0 | 30 | 49 | 0 | 1 |
| `caltech-eas` | Caltech | Division of Engineering and Applied Science | 55 | 55 | 0 | 0 | 0 | 46 | 0 | 1 |
| `ucla-cs` | UCLA | Department of Computer Science | 40 | 0 | 12 | 6 | 13 | 0 | 22 | 18 |
| `ucla-mcdb` | UCLA | Department of Molecular, Cell and Developmental Biology | 26 | 0 | 0 | 0 | 26 | 0 | 0 | 0 |
| `usc-isi` | USC | Information Sciences Institute (ISI) | 14 | 0 | 3 | 3 | 5 | 0 | 14 | 11 |
| `usc-bme` | USC | Alfred E. Mann Department of Biomedical Engineering | 21 | 5 | 0 | 0 | 21 | 0 | 11 | 16 |
| `usc-ece` | USC | Ming Hsieh Department of Electrical and Computer Engineering | 45 | 17 | 0 | 0 | 45 | 0 | 0 | 0 |
| `usc-cs` | USC | Thomas Lord Department of Computer Science | 43 | 102 | 0 | 0 | 42 | 0 | 24 | 29 |
| `hmc-cs` | Harvey Mudd College | Department of Computer Science | 15 | 3 | 0 | 0 | 15 | 0 | 0 | 0 |
| `cedars-sinai-research-labs` | Cedars-Sinai Medical Center | Research Laboratories | 185 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

## Blocked / unresolved sources (honestly recorded, never bypassed)

- **robots.txt blocked (2 targets + 9 individual Caltech lab websites):** `caltech-cce` (https://www.cce.caltech.edu/people), `uci-cs` (https://cs.ics.uci.edu/people/faculty/), and 9 individual Caltech lab sites returned `blocked-by-robots` to `research-jobs-bot/0.1`. Left untouched per robots.txt policy.
- **Playwright installed (`/workspace/pw-venv`) & resolved:** `caltech-pma`, `caltech-eas`, `usc-ece`, `usc-cs`, `ucla-mcdb`, and `cedars-sinai-research-labs` (185 unique named labs from official directory) are now collected; `science.jpl.nasa.gov/people/`, `obs.carnegiescience.edu/people`, and `uci-bme/eecs/chemistry/physics` rendered via Playwright and are cached for next-batch parsing.
- **Blocked / timed-out / unavailable (honestly recorded, never bypassed):** `rand-corporation` (CloudFront block page), `lundquist-institute` (empty 60-byte body), `uci-bio-sciences` (ERR_CONNECTION_CLOSED), `city-of-hope-beckman`, `chla-saban`, and individual `cedars-sinai-research-labs` lab pages (Playwright 30s networkidle timeout); `ucla-ece` (/people/, /research-labs/), `ucla-bioengineering` (/research-labs/), and `ucla-chemistry` (/faculty/) returned 404 at catalogued URLs and need updated official directory URLs.

## Next priority

1. Fetch lab websites and eye-verify current-only rosters for `caltech-pma`, `caltech-eas`, `usc-ece`, `usc-cs`, and remaining `caltech-bbe` JS-rendered lab sites (now possible with Playwright in `/workspace/pw-venv`).
2. Parse already-cached Playwright renders for `nasa-jpl` (research groups/sections), `carnegie-observatories`, and `uci-bme`/`uci-eecs`/`uci-chemistry`/`uci-physics`; resolve updated official URLs for `ucla-ece`, `ucla-bioengineering`, `ucla-chemistry`, and `caltech-gps`.
3. Collect remaining LA targets (`ucla-mae`, `ucla-physics-astronomy`, `ucla-statistics`, `usc-ict`, `usc-chemistry`, `usc-bisc`, `chapman-fowler-engineering`, `kgi-research`, `hmri-pasadena`, `aerospace-corp`) before closing Los Angeles and claiming the next unclaimed region.
4. Next unclaimed region queued for Muse: rank 4 `sf-bay-area`.
