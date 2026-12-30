# Philadelphia Region Coverage Report — Batches 1–2 + Depth Pass (2026-12-30)

- **Region:** `philadelphia` (Rank 5 — Philadelphia–Camden–Wilmington MSA; Princeton excluded)
- **Owner:** Gronk
- **Branch / PR:** `gronk/philadelphia-batch1` (claim PR #7 `gronk/claim-philadelphia`)
- **Targets catalogued:** 36 targets across 14 institutions (24 partial, 5 blocked, 7 todo)
- **Verified research labs:** 277 (plus 0 core facilities and 491 `faculty-no-lab` records)
- **Verified small labs (<=10 current members incl. PI):** 53
- **Known size:** 66/277 (23.8%)
- **PI emails:** 585 | **Admin contacts:** 7 | **Join pages:** 74 | **People pages:** 217 | **Dated openings:** 0

## Per-source breakdown

| Source ID | Institution | Research Labs | Core | Faculty-no-lab | Small (<=10) | Known Size | PI Emails | Admins | Join Pages | People Pages |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `upenn-cis` | University of Pennsylvania | 10 | 0 | 89 | 2 | 3 | 97 | 0 | 4 | 9 |
| `upenn-be` | University of Pennsylvania | 28 | 0 | 27 | 8 | 16 | 54 | 0 | 15 | 22 |
| `upenn-ese` | University of Pennsylvania | 4 | 0 | 19 | 0 | 1 | 23 | 0 | 3 | 2 |
| `upenn-meam` | University of Pennsylvania | 3 | 0 | 25 | 1 | 1 | 28 | 0 | 2 | 3 |
| `upenn-cbe` | University of Pennsylvania | 11 | 0 | 6 | 0 | 0 | 17 | 0 | 3 | 9 |
| `upenn-mse` | University of Pennsylvania | 2 | 0 | 7 | 0 | 0 | 9 | 0 | 0 | 0 |
| `upenn-genetics` | University of Pennsylvania | 42 | 0 | 31 | 8 | 10 | 63 | 1 | 18 | 36 |
| `upenn-microbiology` | University of Pennsylvania | 9 | 0 | 6 | 0 | 0 | 15 | 0 | 2 | 8 |
| `upenn-biochemistry-biophysics` | University of Pennsylvania | 16 | 0 | 8 | 1 | 1 | 24 | 0 | 1 | 14 |
| `upenn-neuroscience` | University of Pennsylvania | 12 | 0 | 4 | 0 | 0 | 16 | 0 | 5 | 12 |
| `upenn-grasp` | University of Pennsylvania | 15 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 7 |
| `drexel-biomed` | Drexel University | 18 | 0 | 0 | 0 | 0 | 0 | 0 | 4 | 4 |
| `drexel-biology` | Drexel University | 0 | 0 | 22 | 0 | 0 | 22 | 0 | 0 | 0 |
| `temple-cis` | Temple University | 0 | 0 | 74 | 0 | 0 | 74 | 0 | 0 | 0 |
| `temple-bioengineering` | Temple University | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 3 |
| `jefferson-biochemistry` | Thomas Jefferson University | 10 | 0 | 19 | 0 | 0 | 28 | 0 | 2 | 9 |
| `jefferson-neuroscience` | Thomas Jefferson University | 7 | 0 | 4 | 0 | 0 | 11 | 0 | 0 | 6 |
| `udel-cis` | University of Delaware | 15 | 0 | 28 | 0 | 0 | 43 | 0 | 4 | 11 |
| `udel-bme` | University of Delaware | 27 | 0 | 14 | 0 | 0 | 41 | 0 | 10 | 26 |
| `udel-cbe` | University of Delaware | 0 | 0 | 20 | 0 | 0 | 20 | 0 | 0 | 0 |
| `wistar-institute` | The Wistar Institute | 0 | 0 | 53 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fox-chase-cancer` | Fox Chase Cancer Center | 42 | 0 | 35 | 33 | 34 | 0 | 6 | 0 | 36 |
| **Total** | **22 sources** | **277** | **0** | **491** | **53** | **66** | **585** | **7** | **74** | **217** |

## Notes & next priority

- Strict Boston schema enforced: never infer a lab from a faculty title alone; cross-appointed UPenn SEAS PIs deduplicated across departments.
- Blocked sources recorded (never bypassed): `upenn-biology`, `upenn-chemistry`, `upenn-physics-astronomy`, and `monell-center` return HTTP 403 Forbidden; `usda-errc` reports website update in progress with no people directory. `fpri-research` is a policy think tank with no PI-led research labs meeting the Boston schema. Remaining todo targets: Drexel CS/ECE, Temple Biology/Chemistry, Villanova CS, Swarthmore CS, CHOP Research Institute (JS directory timeout), Lankenau LIMR.
