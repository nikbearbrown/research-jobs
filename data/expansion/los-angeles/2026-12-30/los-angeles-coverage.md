# Los Angeles Region Coverage Report — Batch 1 (2026-12-30)

Region: **Los Angeles (`los-angeles`)**, rank 3 in `data/regions.csv` (Los Angeles–Long Beach–Anaheim MSA: Los Angeles + Orange counties; FY2024 HERD $4.44B across 11 named institutions, $916,289/sq mi; supplemented by NASA JPL and Aerospace Corp. FFRDCs). Owner: `gronk`. Status: `in-progress` (partial first batch; not complete).

## Summary metrics

- **Discovered institutions in `data/targets.csv`:** 19 (California State University, Long Beach, Caltech, Carnegie Science, Cedars-Sinai Medical Center, Chapman University, Children's Hospital Los Angeles, City of Hope, Harvey Mudd College, Huntington Medical Research Institutes, J. Paul Getty Trust, Keck Graduate Institute, Milken Institute, NASA / Caltech, RAND Corporation, The Aerospace Corporation, The Lundquist Institute, UC Irvine, UCLA, USC)
- **Targets catalogued:** 46 total (6 attempted/partial, 40 remaining `todo`)
- **Distinct research labs collected:** 181 (across 6 source JSON files)
- **Verified small labs (<=10 current members incl. PI):** 3
- **Known-size labs:** 8 / 181 (4.4%) — all unknown sizes explicitly kept `null`
- **Verified professional PI emails:** 106 (58.6%)
- **Lab administrators recorded:** 56
- **Join / positions pages recorded:** 80 (44.2%)
- **Verified dated current openings:** 0 (all 80 recorded join pages are general prospective-student/postdoc/careers pages without explicit posting dates or deadlines; distinguished from dated vacancies)
- **People / team pages discovered:** 100

## Breakdown by source file

| Source ID | Institution | Unit | Labs | Non-lab excluded | Known size | Small (<=10) | PI emails | Admins | Join pages | People pages |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `caltech-cms` | Caltech | Department of Computing + Mathematical Sciences | 32 | 21 | 2 | 0 | 9 | 27 | 11 | 15 |
| `caltech-bbe` | Caltech | Division of Biology and Biological Engineering | 59 | 10 | 2 | 1 | 43 | 29 | 22 | 39 |
| `ucla-cs` | UCLA | Department of Computer Science | 40 | 0 | 4 | 2 | 13 | 0 | 22 | 19 |
| `usc-isi` | USC | Information Sciences Institute (ISI) | 14 | 0 | 0 | 0 | 5 | 0 | 14 | 11 |
| `usc-bme` | USC | Alfred E. Mann Department of Biomedical Engineering | 21 | 5 | 0 | 0 | 21 | 0 | 11 | 16 |
| `hmc-cs` | Harvey Mudd College | Department of Computer Science | 15 | 3 | 0 | 0 | 15 | 0 | 0 | 0 |

## Blocked / unresolved sources (honestly recorded, never bypassed)

- **robots.txt blocked (2 targets + 9 individual Caltech lab websites):** `caltech-cce` (https://www.cce.caltech.edu/people), `uci-cs` (https://cs.ics.uci.edu/people/faculty/), and 9 individual Caltech lab sites returned `blocked-by-robots` to `research-jobs-bot/0.1`. Left untouched per robots.txt policy.
- **JS-rendered / thin static HTML (playwright not installed in box Python env):** `ucla-bioengineering` (/research-labs/), `ucla-chemistry`, `usc-ece`, `uci-chemistry`, `uci-physics`, `cedars-sinai-research-labs` (listing page returned 344 named lab URLs, but individual lab pages require JS rendering), `city-of-hope-beckman`, `lundquist-institute`, `nasa-jpl`, `carnegie-observatories`, `rand-corporation`.

## Next priority

1. Complete eye-verified current-only roster counts for the remaining cached people pages in `ucla-cs`, `caltech-cms`, `caltech-bbe`, `usc-bme`, and `usc-isi`.
2. Collect `usc-cs` (149 faculty on already-cached /directory/faculty/), `hmc-cs` (already cached), `ucla-ece` (already cached), `ucla-mcdb` (already cached), and `caltech-eas` / `caltech-pma` / `caltech-gps` (already cached).
3. Install Playwright (or check alternate official static pages/feeds) for `cedars-sinai-research-labs` (344 named labs), `city-of-hope-beckman`, `nasa-jpl`, `uci-*`, and `rand-corporation`.
4. Next unclaimed region queued for Muse: rank 4 `sf-bay-area`.
