# Atlanta Region Coverage Report (2026-12-30)

- **Region:** `atlanta` (Rank 8 — Atlanta–Sandy Springs–Alpharetta MSA; U. Georgia/Athens excluded)
- **Owner:** Gronk
- **Status:** `partial`
- **Branch / PR:** `gronk/atlanta-batch1` (PR #14; claim PR #13 `gronk/claim-atlanta`)
- **Sources collected:** 30 official university department sources across Georgia Tech, Emory University, Georgia State University, and Kennesaw State University (plus GTRI, Shepherd Center, and CDC checked with 0 PI-led labs)
- **Verified research labs:** 276 (plus 0 core facilities and 597 `faculty-no-lab` records)
- **Verified small labs (<=10 current members incl. PI):** 32
- **Known size (eye-verified current-only rosters):** 44/276 (15.9%)
- **PI emails:** 481 | **Admin contacts:** 1 | **Join pages:** 68 | **People pages:** 167 | **Dated openings:** 0

## Per-source breakdown

| Source ID | Institution | Research Labs | Core | Faculty-no-lab | Small (<=10) | Known Size | PI Emails | Admins | Join Pages | People Pages |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `emory-biochemistry` | Emory University | 0 | 0 | 19 | 0 | 0 | 0 | 0 | 0 | 0 |
| `emory-biology` | Emory University | 20 | 0 | 3 | 9 | 9 | 23 | 0 | 7 | 16 |
| `emory-biostatistics` | Emory University | 1 | 0 | 9 | 1 | 1 | 10 | 0 | 1 | 1 |
| `emory-bmi` | Emory University | 6 | 0 | 20 | 1 | 2 | 0 | 0 | 1 | 3 |
| `emory-cell-biology` | Emory University | 0 | 0 | 20 | 0 | 0 | 0 | 0 | 0 | 0 |
| `emory-chemistry` | Emory University | 19 | 0 | 4 | 3 | 6 | 23 | 0 | 1 | 15 |
| `emory-cs` | Emory University | 0 | 0 | 25 | 0 | 0 | 25 | 0 | 0 | 0 |
| `emory-human-genetics` | Emory University | 0 | 0 | 52 | 0 | 0 | 0 | 0 | 0 | 0 |
| `emory-microbiology` | Emory University | 0 | 0 | 15 | 0 | 0 | 0 | 0 | 0 | 0 |
| `emory-pharmacology` | Emory University | 0 | 0 | 29 | 0 | 0 | 0 | 0 | 0 | 0 |
| `emory-physics` | Emory University | 13 | 0 | 5 | 2 | 2 | 18 | 0 | 6 | 12 |
| `gatech-ae` | Georgia Institute of Technology | 4 | 0 | 4 | 1 | 1 | 8 | 1 | 0 | 2 |
| `gatech-biology` | Georgia Institute of Technology | 29 | 0 | 6 | 2 | 3 | 34 | 0 | 11 | 21 |
| `gatech-bme` | Georgia Institute of Technology | 4 | 0 | 0 | 0 | 0 | 4 | 0 | 2 | 3 |
| `gatech-chbe` | Georgia Institute of Technology | 19 | 0 | 22 | 0 | 1 | 41 | 0 | 10 | 15 |
| `gatech-chemistry` | Georgia Institute of Technology | 30 | 0 | 4 | 5 | 7 | 34 | 0 | 6 | 24 |
| `gatech-cs` | Georgia Institute of Technology | 2 | 0 | 3 | 0 | 0 | 2 | 0 | 0 | 2 |
| `gatech-cse` | Georgia Institute of Technology | 8 | 0 | 20 | 0 | 0 | 24 | 0 | 0 | 0 |
| `gatech-ece` | Georgia Institute of Technology | 40 | 0 | 68 | 2 | 6 | 108 | 0 | 10 | 18 |
| `gatech-ic` | Georgia Institute of Technology | 8 | 0 | 51 | 0 | 0 | 49 | 0 | 0 | 0 |
| `gatech-isye` | Georgia Institute of Technology | 22 | 0 | 27 | 2 | 2 | 0 | 0 | 1 | 10 |
| `gatech-me` | Georgia Institute of Technology | 16 | 0 | 16 | 2 | 2 | 32 | 0 | 3 | 12 |
| `gatech-mse` | Georgia Institute of Technology | 20 | 0 | 17 | 1 | 1 | 37 | 0 | 1 | 4 |
| `gatech-physics` | Georgia Institute of Technology | 3 | 0 | 6 | 1 | 1 | 9 | 0 | 0 | 2 |
| `gsu-biology` | Georgia State University | 0 | 0 | 26 | 0 | 0 | 0 | 0 | 0 | 0 |
| `gsu-chemistry` | Georgia State University | 1 | 0 | 21 | 0 | 0 | 0 | 0 | 1 | 1 |
| `gsu-cs` | Georgia State University | 3 | 0 | 41 | 0 | 0 | 0 | 0 | 2 | 2 |
| `gsu-neuroscience` | Georgia State University | 7 | 0 | 40 | 0 | 0 | 0 | 0 | 5 | 4 |
| `gsu-physics` | Georgia State University | 1 | 0 | 19 | 0 | 0 | 0 | 0 | 0 | 0 |
| `kennesaw-cs` | Kennesaw State University | 0 | 0 | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| **Total** | **30 sources** | **276** | **0** | **597** | **32** | **44** | **481** | **1** | **68** | **167** |

## Blocked, rate-limited, and non-lab sources (recorded, never bypassed)

- **Robots.txt disallow (2 lab sites):** `emory-biology-lab-website-13` and `emory-bmi-mahmoudi-lab` returned `blocked-by-robots`; recorded and skipped.
- **CDN rate-limiting (HTTP 429):** Georgia Tech's Fastly/Varnish CDN returned HTTP 429 on most profile pages for `gatech-bme` (4 labs collected) and `gatech-ae` (4 labs collected); respected without aggressive retries.
- **No PI-led lab directory (0 labs invented):** GTRI (`gtri.gatech.edu/laboratories` lists 8 large organizational laboratories/divisions), Shepherd Center (`shepherd.org/research` lists 6 broad clinical research areas), and CDC (`cdc.gov/labs/index.html` has no public PI-led lab directory).
- **Not yet collected (`todo`):** Morehouse School of Medicine (static directory empty/JS-only), Clark Atlanta University, Spelman College, Carter Center, Emory Neurology.

## Quality controls applied

- Strict tenure-track and research faculty filter: excluded staff, students, postdocs, emeriti, adjuncts, lecturers, teaching professors, professors of the practice, academic professionals, visiting, courtesy, and affiliated appointees.
- Cross-appointment deduplication across Georgia Tech schools and Emory departments (including removing `emory-physics-davis-lab` as a duplicate of `emory-chemistry-katherine-m-davis-lab`).
- Eye-verified current-only roster counts: excluded alumni, former members, lab managers/administrators, clinical research coordinators, collaborators, and lab mascots/pets.
- Dropped/converted non-lab false positives caught on eye inspection (`gatech-cs-groups-labs`, `gatech-me-electronics-lab`, `emory-chemistry-yao-wang-lab`).
