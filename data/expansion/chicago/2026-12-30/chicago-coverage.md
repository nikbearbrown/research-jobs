# Chicago Region Coverage Report — Batches 1–2 + Depth Pass (2026-12-30)

- **Region:** `chicago` (Rank 7 — Chicago–Naperville–Elgin MSA) — **status: `partial`**
- **Owner:** Gronk
- **Branch / PR:** `gronk/chicago-batch1` (PR #12; claim PR #11 `gronk/claim-chicago`)
- **Targets catalogued:** 37 targets across 11 institutions (22 collected, 3 blocked/unreachable, 2 national labs division-only, 10 remaining JS-empty/todo)
- **Verified research labs:** 325 (plus 0 core facilities and 501 `faculty-no-lab` records)
- **Verified small labs (<=10 current members incl. PI):** 45
- **Known size:** 86/325 (26.5%)
- **PI emails:** 745 | **Admin contacts:** 0 | **Join pages:** 152 | **People pages:** 241 | **Dated openings:** 0

## Per-source breakdown

| Source ID | Institution | Research Labs | Core | Faculty-no-lab | Small (<=10) | Known Size | PI Emails | Admins | Join Pages | People Pages |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `uchicago-cs` | University of Chicago | 16 | 0 | 55 | 0 | 2 | 70 | 0 | 3 | 8 |
| `uchicago-pme` | University of Chicago | 44 | 0 | 2 | 9 | 22 | 45 | 0 | 25 | 39 |
| `uchicago-physics` | University of Chicago | 11 | 0 | 32 | 4 | 6 | 42 | 0 | 5 | 9 |
| `uchicago-statistics` | University of Chicago | 8 | 0 | 29 | 0 | 0 | 31 | 0 | 0 | 0 |
| `northwestern-cs` | Northwestern University | 20 | 0 | 55 | 4 | 4 | 72 | 0 | 5 | 11 |
| `northwestern-bme` | Northwestern University | 16 | 0 | 18 | 1 | 4 | 34 | 0 | 7 | 12 |
| `northwestern-ece` | Northwestern University | 14 | 0 | 17 | 3 | 3 | 30 | 0 | 6 | 8 |
| `northwestern-me` | Northwestern University | 22 | 0 | 10 | 8 | 15 | 32 | 0 | 7 | 20 |
| `northwestern-mse` | Northwestern University | 15 | 0 | 12 | 3 | 5 | 27 | 0 | 3 | 10 |
| `northwestern-chbe` | Northwestern University | 16 | 0 | 6 | 4 | 10 | 20 | 0 | 10 | 14 |
| `northwestern-physics` | Northwestern University | 9 | 0 | 32 | 2 | 4 | 40 | 0 | 4 | 9 |
| `northwestern-molecular-biosciences` | Northwestern University | 13 | 0 | 15 | 6 | 6 | 28 | 0 | 8 | 11 |
| `northwestern-neurobiology` | Northwestern University | 6 | 0 | 9 | 1 | 4 | 15 | 0 | 1 | 6 |
| `northwestern-feinberg-micro-imm` | Northwestern University | 1 | 0 | 9 | 0 | 0 | 0 | 0 | 0 | 1 |
| `uic-cs` | University of Illinois Chicago | 16 | 0 | 59 | 0 | 1 | 75 | 0 | 3 | 7 |
| `uic-bme` | University of Illinois Chicago | 24 | 0 | 17 | 0 | 0 | 40 | 0 | 20 | 20 |
| `uic-ece` | University of Illinois Chicago | 19 | 0 | 25 | 0 | 0 | 43 | 0 | 16 | 14 |
| `uic-biology` | University of Illinois Chicago | 19 | 0 | 20 | 0 | 0 | 39 | 0 | 9 | 16 |
| `uic-chemistry` | University of Illinois Chicago | 21 | 0 | 11 | 0 | 0 | 32 | 0 | 12 | 18 |
| `uic-physics` | University of Illinois Chicago | 8 | 0 | 22 | 0 | 0 | 30 | 0 | 2 | 2 |
| `ttic` | Toyota Technological Institute at Chicago | 1 | 0 | 46 | 0 | 0 | 0 | 0 | 0 | 0 |
| `shirley-ryan-abilitylab` | Shirley Ryan AbilityLab | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 6 | 6 |
| **Total** | **22 sources** | **325** | **0** | **501** | **45** | **86** | **745** | **0** | **152** | **241** |

## Blocked, unreachable, and non-lab sources (recorded, not bypassed)

- `uchicago-biochemistry` (`https://bmb.uchicago.edu/`): `ERR_CONNECTION_CLOSED` on plain HTTP and Playwright.
- `northwestern-chemistry` (`/people/core-faculty/index.html`, `/people/faculty/index.html`): 404 Page Not Found.
- `northwestern-feinberg-biochem` (`/sites/bmg/faculty/index.html`): 404 Page Not Found.
- `argonne-national-lab` & `fermilab`: national lab pages list broad divisions/experiments rather than PI-led lab directories; no labs inferred.
- `uchicago-chemistry`, `uchicago-human-genetics`, `uchicago-neurobiology`, `uchicago-mgcb`, `uchicago-ecology-evolution`: directory shells return no static or rendered faculty links; left `todo` for API/URL discovery.
- `iit-cs`, `iit-bme`, `rush-research`, `loyola-biology`, `depaul-cdm`: no structured PI-led lab directories at catalogued URLs; left `todo`.

## Schema & quality notes

- Strict Boston schema enforced: never infer a lab from a faculty title alone (`faculty-no-lab` kept separate); centers, clinical AbilityLabs, and national-lab divisions excluded.
- Cross-appointed faculty deduplicated across Northwestern, UChicago, and UIC departments.
- All 86 known-size rosters were eye-verified for current members only (excluding alumni/former members, section headers, and shared consortium pages).

