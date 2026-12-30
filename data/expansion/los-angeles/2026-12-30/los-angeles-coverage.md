# Los Angeles Region Coverage Report — Batch 1 (2026-12-30)

Region: **Los Angeles (`los-angeles`)**, rank 3 in `data/regions.csv` (Los Angeles–Long Beach–Anaheim MSA: Los Angeles + Orange counties; FY2024 HERD $4.44B across 11 named institutions, $916,289/sq mi; supplemented by NASA JPL and Aerospace Corp. FFRDCs). Owner: `gronk`. Status: `in-progress` (partial first batch; not complete).

## Summary metrics

- **Discovered institutions in `data/targets.csv`:** 19 (California State University, Long Beach, Caltech, Carnegie Science, Cedars-Sinai Medical Center, Chapman University, Children's Hospital Los Angeles, City of Hope, Harvey Mudd College, Huntington Medical Research Institutes, J. Paul Getty Trust, Keck Graduate Institute, Milken Institute, NASA / Caltech, RAND Corporation, The Aerospace Corporation, The Lundquist Institute, UC Irvine, UCLA, USC)
- **Targets catalogued:** 46 total (11 attempted/partial, 35 remaining `todo`)
- **Distinct research labs collected:** 356 (across 10 source JSON files)
- **Verified small labs (<=10 current members incl. PI):** 16
- **Known-size labs:** 29 / 356 (8.1%) — all unknown sizes explicitly kept `null`
- **Verified professional PI emails:** 207 (58.1%)
- **Lab administrators recorded:** 153
- **Join / positions pages recorded:** 80 (22.5%)
- **Verified dated current openings:** 0 (all 80 recorded join pages are general prospective-student/postdoc/careers pages without explicit posting dates or deadlines; distinguished from dated vacancies)
- **People / team pages discovered:** 97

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
| `hmc-cs` | Harvey Mudd College | Department of Computer Science | 15 | 3 | 0 | 0 | 15 | 0 | 0 | 0 |

## Blocked / unresolved sources (honestly recorded, never bypassed)

- **robots.txt blocked (2 targets + 9 individual Caltech lab websites):** `caltech-cce` (https://www.cce.caltech.edu/people), `uci-cs` (https://cs.ics.uci.edu/people/faculty/), and 9 individual Caltech lab sites returned `blocked-by-robots` to `research-jobs-bot/0.1`. Left untouched per robots.txt policy.
- **JS-rendered / thin static HTML (playwright not installed in box Python env):** `ucla-bioengineering` (/research-labs/), `ucla-chemistry`, `usc-ece`, `uci-chemistry`, `uci-physics`, `cedars-sinai-research-labs` (listing page returned 344 named lab URLs, but individual lab pages require JS rendering), `city-of-hope-beckman`, `lundquist-institute`, `nasa-jpl`, `carnegie-observatories`, `rand-corporation`.

## Next priority

1. Complete eye-verified current-only roster counts for the remaining cached people pages in `ucla-cs`, `caltech-cms`, `caltech-bbe`, `usc-bme`, and `usc-isi`.
2. Collect `usc-cs` (149 faculty on already-cached /directory/faculty/), `hmc-cs` (already cached), `ucla-ece` (already cached), `ucla-mcdb` (already cached), and `caltech-eas` / `caltech-pma` / `caltech-gps` (already cached).
3. Install Playwright (or check alternate official static pages/feeds) for `cedars-sinai-research-labs` (344 named labs), `city-of-hope-beckman`, `nasa-jpl`, `uci-*`, and `rand-corporation`.
4. Next unclaimed region queued for Muse: rank 4 `sf-bay-area`.
