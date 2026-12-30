# Pittsburgh (`pittsburgh`) Coverage Report — 2026-12-30

- **Status:** `partial` (Claim PR #25, Data PR #26)
- **Verified research labs:** **188** across **11** official CMU & Pitt sources (CMU Silicon Valley, Qatar, and Rwanda campuses excluded)
- **Faculty without a verified named lab (`faculty-no-lab`):** **201**
- **Known-size labs (100% eye-verified current-only rosters):** **14** (**7.4%**) — **11** small (`<=10` current members incl. PI)
- **PI emails:** **352** | **Verified lab admins:** **1** | **People pages:** **51** | **Join pages:** **31** | **Dated openings:** **0** (kept separate from join pages)
- **Cross-appointments deduplicated:** 79 duplicate faculty entries removed across CMU Engineering, MCS, SCS, and Pitt.

## Collected Sources

| Source ID | Institution | Unit | Research Labs | Faculty-No-Lab | Small (`<=10`) | Known-Size | PI Emails | People Pages | Join Pages | Admins |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `cmu-biology` | Carnegie Mellon University | Department of Biological Sciences | 22 | 6 | 0 | 0 | 28 | 2 | 2 | 0 |
| `cmu-bme` | Carnegie Mellon University | Department of Biomedical Engineering | 26 | 30 | 2 | 2 | 56 | 14 | 8 | 0 |
| `cmu-cheme` | Carnegie Mellon University | Department of Chemical Engineering | 10 | 17 | 2 | 2 | 27 | 5 | 2 | 0 |
| `cmu-chemistry` | Carnegie Mellon University | Department of Chemistry | 21 | 6 | 1 | 2 | 27 | 5 | 2 | 1 |
| `cmu-csd` | Carnegie Mellon University | Computer Science Department | 9 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| `cmu-ece` | Carnegie Mellon University | Department of Electrical and Computer Engineering | 32 | 22 | 1 | 1 | 28 | 1 | 2 | 0 |
| `cmu-me` | Carnegie Mellon University | Department of Mechanical Engineering | 19 | 16 | 1 | 3 | 35 | 13 | 10 | 0 |
| `cmu-mse` | Carnegie Mellon University | Department of Materials Science and Engineering | 8 | 20 | 0 | 0 | 28 | 1 | 0 | 0 |
| `pitt-bio` | University of Pittsburgh | Department of Biological Sciences | 6 | 54 | 2 | 2 | 60 | 6 | 3 | 0 |
| `pitt-phys` | University of Pittsburgh | Department of Physics and Astronomy | 0 | 1 | 0 | 0 | 1 | 0 | 0 | 0 |
| `pitt-sci` | University of Pittsburgh | School of Computing and Information | 35 | 28 | 2 | 2 | 62 | 4 | 2 | 0 |

## Genuine Blocks vs. No-Static-Data / 404 Sources

### Genuine Blocks / Empty WAF Responses
- **CMU Robotics Institute** (`ri.cmu.edu/ri-people/?_sft_ri-people-category=faculty`): returned 101-byte empty response (likely WAF/bot filter; not bypassed).

### No Static Faculty Links / 404 / Parsing Gaps (Queued for Follow-Up)
- **CMU MLD & LTI** (`ml.cmu.edu/people/core-faculty.html`, `lti.cs.cmu.edu/people/faculty/index.html`): JS-rendered directory with no static profile links in `<main>`.
- **Pitt Swanson Engineering & Cell Biology** (`engineering.pitt.edu/people/`, `cellbiology.pitt.edu/people/faculty`): 0 static faculty links in `<main>`.
- **Pitt PCB & Neurobiology** (`pcb.pitt.edu/directory/faculty/`, `neurobio.pitt.edu/people/primary-faculty`): profile URL pattern did not match generic Drupal regex (queued for follow-up).
- **Duquesne University Biological Sciences** (`duq.edu/.../biological-sciences/faculty-and-staff.php`): 404 Page Not Found.

