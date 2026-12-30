# Los Angeles Region Coverage Report — Batch 1–4 (2026-12-30)

Region: **Los Angeles (`los-angeles`)**, rank 3 in `data/regions.csv` (Los Angeles–Long Beach–Anaheim MSA: Los Angeles + Orange counties; FY2024 HERD $4.44B across 11 named institutions, $916,289/sq mi; supplemented by NASA JPL and Aerospace Corp. FFRDCs). Owner: `gronk`. Status: `in-progress` (partial first batch; not complete).

## Summary metrics

- **Discovered institutions in `data/targets.csv`:** 19 (California State University, Long Beach, Caltech, Carnegie Science, Cedars-Sinai Medical Center, Chapman University, Children's Hospital Los Angeles, City of Hope, Harvey Mudd College, Huntington Medical Research Institutes, J. Paul Getty Trust, Keck Graduate Institute, Milken Institute, NASA / Caltech, RAND Corporation, The Aerospace Corporation, The Lundquist Institute, UC Irvine, UCLA, USC)
- **Targets catalogued:** 46 total (33 attempted/partial, 13 remaining `todo`)
- **Distinct research labs collected:** 1143 (plus 139 `faculty-no-lab` directory records kept separate, across 33 source JSON files)
- **Verified small labs (<=10 current members incl. PI):** 34
- **Known-size labs:** 67 / 1143 (5.9%) — all unknown sizes explicitly kept `null`
- **Verified professional PI emails:** 453 (39.6%)
- **Lab administrators recorded:** 181
- **Join / positions pages recorded:** 301 (26.3%)
- **Verified dated current openings:** 0 (all 301 recorded join pages are general prospective-student/postdoc/careers pages without explicit posting dates or deadlines; distinguished from dated vacancies)
- **People / team pages discovered:** 265

## Breakdown by source file

| Source ID | Institution | Unit | Labs | Non-lab excluded | Known size | Small (<=10) | PI emails | Admins | Join pages | People pages |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `caltech-cms` | Caltech | Department of Computing + Mathematical Sciences | 32 | 21 | 9 | 4 | 9 | 28 | 11 | 14 |
| `caltech-bbe` | Caltech | Division of Biology and Biological Engineering | 59 | 10 | 23 | 10 | 43 | 30 | 22 | 36 |
| `caltech-pma` | Caltech | Division of Physics, Mathematics and Astronomy | 49 | 28 | 1 | 1 | 30 | 49 | 7 | 19 |
| `caltech-eas` | Caltech | Division of Engineering and Applied Science | 55 | 55 | 0 | 0 | 0 | 46 | 7 | 28 |
| `caltech-gps` | Caltech | Division of Geological and Planetary Sciences | 17 | 21 | 0 | 0 | 7 | 17 | 5 | 14 |
| `caltech-hss` | Caltech | Division of the Humanities and Social Sciences | 11 | 13 | 0 | 0 | 8 | 11 | 0 | 0 |
| `ucla-cs` | UCLA | Department of Computer Science | 40 | 0 | 13 | 7 | 13 | 0 | 22 | 18 |
| `ucla-ece` | UCLA | Department of Electrical and Computer Engineering | 0 | 0 | 0 | 0 | 0 | 0 | 41 | 0 |
| `ucla-bioengineering` | UCLA | Department of Bioengineering | 16 | 0 | 0 | 0 | 0 | 0 | 1 | 1 |
| `ucla-mae` | UCLA | Department of Mechanical and Aerospace Engineering | 35 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ucla-chemistry` | UCLA | Department of Chemistry and Biochemistry | 88 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ucla-mcdb` | UCLA | Department of Molecular, Cell and Developmental Biology | 26 | 0 | 0 | 0 | 26 | 0 | 0 | 0 |
| `ucla-physics-astronomy` | UCLA | Department of Physics and Astronomy | 59 | 25 | 0 | 0 | 59 | 0 | 0 | 0 |
| `ucla-statistics` | UCLA | Department of Statistics and Data Science | 4 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ucla-luskin` | UCLA | Luskin School of Public Affairs — Research Centers | 8 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `usc-cs` | USC | Thomas Lord Department of Computer Science | 43 | 102 | 8 | 2 | 42 | 0 | 24 | 29 |
| `usc-isi` | USC | Information Sciences Institute (ISI) | 14 | 0 | 4 | 4 | 5 | 0 | 14 | 11 |
| `usc-bme` | USC | Alfred E. Mann Department of Biomedical Engineering | 21 | 5 | 7 | 4 | 21 | 0 | 11 | 16 |
| `usc-ece` | USC | Ming Hsieh Department of Electrical and Computer Engineering | 45 | 17 | 0 | 0 | 45 | 0 | 5 | 21 |
| `usc-ict` | USC | Institute for Creative Technologies (ICT) | 17 | 0 | 0 | 0 | 0 | 0 | 17 | 0 |
| `usc-chemistry` | USC | Department of Chemistry | 28 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `usc-bisc` | USC | Department of Biological Sciences (HEB, MEB, MCB, Neurobiology) | 0 | 12 | 0 | 0 | 0 | 0 | 0 | 0 |
| `usc-keck-stem-cell` | USC | Department of Stem Cell Biology and Regenerative Medicine (Broad Center) | 94 | 2 | 0 | 0 | 0 | 0 | 10 | 0 |
| `uci-bme` | UC Irvine | Department of Biomedical Engineering | 26 | 5 | 0 | 0 | 26 | 0 | 7 | 18 |
| `uci-eecs` | UC Irvine | Department of Electrical Engineering and Computer Science | 36 | 4 | 0 | 0 | 36 | 0 | 6 | 14 |
| `uci-chemistry` | UC Irvine | Department of Chemistry | 69 | 21 | 0 | 0 | 68 | 0 | 0 | 0 |
| `uci-physics` | UC Irvine | Department of Physics and Astronomy | 0 | 0 | 0 | 0 | 0 | 0 | 48 | 0 |
| `hmc-cs` | Harvey Mudd College | Department of Computer Science | 15 | 3 | 0 | 0 | 15 | 0 | 0 | 0 |
| `chapman-fowler-engineering` | Chapman University | Fowler School of Engineering | 0 | 0 | 0 | 0 | 0 | 0 | 17 | 0 |
| `cedars-sinai-research-labs` | Cedars-Sinai Medical Center | Research Laboratories | 185 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `city-of-hope-beckman` | City of Hope | Beckman Research Institute of City of Hope | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `hmri-pasadena` | Huntington Medical Research Institutes | Research Laboratories | 6 | 0 | 2 | 2 | 0 | 0 | 6 | 6 |
| `nasa-jpl` | NASA / Caltech | Jet Propulsion Laboratory (JPL) — Science Division | 20 | 0 | 0 | 0 | 0 | 0 | 20 | 20 |

## Blocked / unresolved sources (honestly recorded, never bypassed)

- **robots.txt blocked (2 targets + 9 individual Caltech lab websites):** `caltech-cce` (https://www.cce.caltech.edu/people), `uci-cs` (https://cs.ics.uci.edu/people/faculty/), and 9 individual Caltech lab sites returned `blocked-by-robots` to `research-jobs-bot/0.1`. Left untouched per robots.txt policy.
- **Playwright installed (`/workspace/pw-venv`) & resolved:** `caltech-pma`, `caltech-eas`, `usc-ece`, `usc-cs`, `ucla-mcdb`, and `cedars-sinai-research-labs` (185 unique named labs from official directory) are now collected; `science.jpl.nasa.gov/people/`, `obs.carnegiescience.edu/people`, and `uci-bme/eecs/chemistry/physics` rendered via Playwright and are cached for next-batch parsing.
- **Blocked / Cloudflare / unavailable (honestly recorded, never bypassed):** `rand-corporation` (CloudFront block page), `aerospace-corp` (Cloudflare challenge), `chla-saban` (Cloudflare challenge), `lundquist-institute` (empty 60-byte body), `uci-bio-sciences` (ERR_CONNECTION_CLOSED). Individual `cedars-sinai-research-labs` lab pages now load with Playwright domcontentloaded fallback rather than timing out, though sampled URLs returned 404 on the current site.

## Next priority

1. Fetch lab websites and eye-verify current-only rosters for `caltech-pma`, `caltech-eas`, `usc-ece`, `usc-cs`, and remaining `caltech-bbe` JS-rendered lab sites (now possible with Playwright in `/workspace/pw-venv`).
2. Parse already-cached Playwright renders for `nasa-jpl` (research groups/sections), `carnegie-observatories`, and `uci-bme`/`uci-eecs`/`uci-chemistry`/`uci-physics`; resolve updated official URLs for `ucla-ece`, `ucla-bioengineering`, `ucla-chemistry`, and `caltech-gps`.
3. Collect remaining LA targets (`ucla-mae`, `ucla-physics-astronomy`, `ucla-statistics`, `usc-ict`, `usc-chemistry`, `usc-bisc`, `chapman-fowler-engineering`, `kgi-research`, `hmri-pasadena`, `aerospace-corp`) before closing Los Angeles and claiming the next unclaimed region.
4. Next unclaimed region queued for Muse: rank 4 `sf-bay-area`.
