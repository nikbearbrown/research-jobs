# New Haven (`new-haven`) Coverage Report — 2026-12-30

- **Status:** `partial` (Claim PR #21, Data PR #22)
- **Verified research labs:** **310** across **12** official sources (5 Yale FAS STEM, 6 Yale School of Medicine basic sciences, 1 SCSU CS)
- **Faculty without a verified named lab (`faculty-no-lab`):** **121**
- **Known-size labs (100% eye-verified current-only rosters):** **42** (**13.5%**) — **38** small (`<=10` current members incl. PI)
- **PI emails:** **430** | **Verified lab admins:** **4** | **People pages:** **155** | **Join pages:** **73** | **Dated openings:** **0** (none explicitly dated on inspected rosters; join pages kept separate)
- **Cross-appointments deduplicated:** 39 duplicate faculty entries removed across Yale FAS & School of Medicine.

## Collected Sources

| Source ID | Unit | Research Labs | Faculty-No-Lab | Small (`<=10`) | Known-Size | PI Emails | People Pages | Join Pages | Admins |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `scsu-cs` | Department of Computer Science | 0 | 14 | 0 | 0 | 14 | 0 | 0 | 0 |
| `yale-bids` | Department of Biomedical Informatics and Data Science (Yale School of Medicine) | 31 | 28 | 4 | 4 | 59 | 28 | 9 | 0 |
| `yale-cellbio` | Department of Cell Biology (Yale School of Medicine) | 28 | 8 | 9 | 9 | 36 | 27 | 10 | 1 |
| `yale-chemistry` | Department of Chemistry | 30 | 3 | 4 | 4 | 32 | 26 | 8 | 1 |
| `yale-genetics` | Department of Genetics (Yale School of Medicine) | 42 | 14 | 8 | 8 | 56 | 27 | 13 | 1 |
| `yale-immuno` | Department of Immunobiology (Yale School of Medicine) | 27 | 13 | 4 | 4 | 40 | 11 | 8 | 1 |
| `yale-mbb` | Department of Molecular Biophysics and Biochemistry (MB&B) | 23 | 7 | 3 | 5 | 30 | 18 | 13 | 0 |
| `yale-mcdb` | Department of Molecular, Cellular, and Developmental Biology (MCDB) | 13 | 3 | 1 | 3 | 16 | 10 | 5 | 0 |
| `yale-neuroscience` | Department of Neuroscience (Yale School of Medicine) | 39 | 10 | 5 | 5 | 49 | 8 | 7 | 0 |
| `yale-pharmacology` | Department of Pharmacology (Yale School of Medicine) | 18 | 9 | 0 | 0 | 27 | 0 | 0 | 0 |
| `yale-physics` | Department of Physics | 40 | 10 | 0 | 0 | 50 | 0 | 0 | 0 |
| `yale-statistics` | Department of Statistics and Data Science | 19 | 2 | 0 | 0 | 21 | 0 | 0 | 0 |

## Blocked / Unreachable / Non-Lab Targets (Recorded Without Bypassing)

- **Yale SEAS & CS** (`engineering.yale.edu/academic-study/departments/.../faculty`, `cpsc.yale.edu/people/faculty`): JS-backed `load_faculty/<id>` endpoint returns `{"pages":null}` on GET with 0 faculty links in static DOM.
- **Yale School of Medicine Microbial Pathogenesis & Cellular/Molecular Physiology** (`medicine.yale.edu/microbialpathogenesis/people/`, `medicine.yale.edu/cmp/people/`): returned 404 Not Found.
- **Haskins Laboratories** (`haskinslabs.org/people`): lists 3 Yale-affiliated leadership links without separate named PI lab listings.
- **University of New Haven Engineering** (`newhaven.edu/engineering/faculty/index.php`): returned HTTP 300 Multiple Choices.
- **Connecticut Agricultural Experiment Station (CAES)** (`portal.ct.gov/caes/about-caes/staff-directory/staff-directory`): returned 404.

