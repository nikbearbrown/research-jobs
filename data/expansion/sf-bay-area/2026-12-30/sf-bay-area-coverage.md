# SF Bay Area Region Coverage Report — Batches 1–2 (2026-12-30)

- **Region:** `sf-bay-area` (Rank 4 — Nine-county Bay Area)
- **Owner:** Gronk
- **Branch / PR:** `gronk/sf-bay-area-batch1` (claim PR #5 `gronk/claim-sf-bay-area`)
- **Targets catalogued:** 40 targets across 19 institutions (27 attempted / partial, 2 blocked, 11 todo)
- **Verified research labs:** 666 (plus 2 core facilities and 524 `faculty-no-lab` records)
- **Verified small labs (<=10 current members incl. PI):** 78
- **Known size:** 144/666 (21.6%)
- **PI emails:** 301 | **Admin contacts:** 53 | **Join pages:** 180 | **People pages:** 423 | **Dated openings:** 0

## Per-source breakdown

| Source ID | Institution | Research Labs | Core | Faculty-no-lab | Small (<=10) | Known Size | PI Emails | Admins | Join Pages | People Pages |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `stanford-cs` | Stanford University | 8 | 0 | 61 | 0 | 0 | 0 | 0 | 0 | 0 |
| `stanford-ee` | Stanford University | 12 | 0 | 48 | 3 | 4 | 2 | 0 | 5 | 9 |
| `stanford-bioengineering` | Stanford University | 28 | 0 | 11 | 3 | 7 | 6 | 3 | 7 | 20 |
| `stanford-me` | Stanford University | 24 | 0 | 14 | 2 | 6 | 8 | 0 | 8 | 19 |
| `stanford-chemistry` | Stanford University | 23 | 0 | 4 | 3 | 5 | 5 | 0 | 0 | 18 |
| `stanford-biology` | Stanford University | 42 | 0 | 13 | 7 | 13 | 12 | 0 | 21 | 35 |
| `stanford-physics` | Stanford University | 10 | 0 | 42 | 0 | 0 | 0 | 0 | 0 | 0 |
| `stanford-statistics` | Stanford University | 2 | 0 | 37 | 0 | 0 | 0 | 0 | 0 | 0 |
| `stanford-med-genetics` | Stanford University | 43 | 0 | 8 | 0 | 3 | 3 | 0 | 3 | 14 |
| `berkeley-eecs` | UC Berkeley | 19 | 0 | 0 | 1 | 2 | 0 | 0 | 2 | 6 |
| `berkeley-bioengineering` | UC Berkeley | 38 | 0 | 4 | 4 | 8 | 42 | 0 | 10 | 24 |
| `berkeley-me` | UC Berkeley | 32 | 0 | 0 | 4 | 6 | 5 | 0 | 7 | 25 |
| `berkeley-chemistry` | UC Berkeley | 49 | 0 | 2 | 3 | 7 | 51 | 0 | 8 | 36 |
| `berkeley-mcb` | UC Berkeley | 74 | 0 | 43 | 5 | 14 | 9 | 0 | 15 | 48 |
| `berkeley-physics` | UC Berkeley | 9 | 0 | 30 | 0 | 0 | 29 | 0 | 0 | 0 |
| `berkeley-statistics` | UC Berkeley | 1 | 0 | 57 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ucsf-biochemistry-biophysics` | UCSF | 19 | 2 | 10 | 7 | 10 | 31 | 4 | 5 | 19 |
| `ucsf-bioengineering-therapeutic-sciences` | UCSF | 18 | 0 | 7 | 2 | 3 | 3 | 0 | 8 | 18 |
| `ucsf-cellular-molecular-pharmacology` | UCSF | 10 | 0 | 15 | 1 | 2 | 1 | 0 | 3 | 5 |
| `ucsf-microbiology-immunology` | UCSF | 22 | 0 | 19 | 12 | 16 | 39 | 2 | 7 | 22 |
| `ucsf-bchsi` | UCSF | 47 | 0 | 63 | 5 | 5 | 5 | 0 | 12 | 20 |
| `usf-cs` | University of San Francisco | 1 | 0 | 30 | 0 | 0 | 1 | 0 | 0 | 0 |
| `gladstone-institutes` | Gladstone Institutes | 28 | 0 | 6 | 0 | 0 | 34 | 24 | 1 | 6 |
| `buck-institute` | Buck Institute for Research on Aging | 24 | 0 | 0 | 14 | 23 | 8 | 20 | 24 | 23 |
| `cz-biohub-sf` | Chan Zuckerberg Biohub San Francisco | 58 | 0 | 0 | 2 | 10 | 7 | 0 | 16 | 38 |
| `arc-institute` | Arc Institute | 7 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `lbnl-computing-sciences` | Lawrence Berkeley National Laboratory | 18 | 0 | 0 | 0 | 0 | 0 | 0 | 18 | 18 |
| **Total** | **27 sources** | **666** | **2** | **524** | **78** | **144** | **301** | **53** | **180** | **423** |

## Notes & next priority

- Strict Boston schema enforced: centers, clinical studies, fundraising campaigns, and non-lab faculty are excluded from `research-lab` counts.
- 58 current-only rosters eye-verified across Buck Institute (23), Stanford Bioengineering (7), Berkeley EECS (2), UCSF Biochemistry & Biophysics (10), and UCSF Microbiology & Immunology (16) -> 36 verified small labs (<=10 current members incl. PI, alumni excluded).
- Cross-appointment deduplication enforced across Stanford/Berkeley/UCSF/Gladstone/BCHSI/CZ Biohub/Arc (99+ cross-appointed entries merged with affiliation notes; 75 non-Bay-Area CZ Biohub investigators excluded).
- Blocked sources recorded (not bypassed): `stanford-med-dbds` (WAF bot challenge `One moment, please...`). National labs (`lbnl-*`, `slac-research`, `llnl-research`, `nasa-ames`) probed — top pages list broad DOE/NASA divisions rather than PI-led lab directories.
- Next batch priority: discover People/Join pages and eye-verify current-only rosters for batch-2 lab websites (Stanford Biology/ME/EE/Chem/Genetics, Berkeley ME/BioE/Chem/MCB, UCSF BTS/CMP/BCHSI, Gladstone, CZ Biohub, Arc), plus remaining physics/statistics/regional targets (`stanford-physics`, `stanford-statistics`, `berkeley-physics`, `berkeley-statistics`, `sjsu-cs`, `scu-engineering`, `sfsu-biology`, `usf-cs`, `seti-institute`, `smith-kettlewell`).
