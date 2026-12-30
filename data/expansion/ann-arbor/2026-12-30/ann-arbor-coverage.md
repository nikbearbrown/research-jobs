# Ann Arbor (`ann-arbor`) Coverage Report — 2026-12-30

- **Status:** `partial` (Claim PR #19, Data PR #20)
- **Verified research labs:** **207** across **12** official University of Michigan sources
- **Faculty without a verified named lab (`faculty-no-lab`):** **174** (including U-M Robotics kept as `faculty-no-lab` unless a named lab is verified)
- **Known-size labs (100% eye-verified current-only rosters):** **42** (**20.3%**), of which **15** are small (`<= 10` current members incl. PI)
- **PI emails:** **379** | **Verified lab admins:** **15** | **People pages:** **111** | **Join pages:** **56** | **Dated hiring notes:** **3** (2 Fall 2027 openings + 1 explicit Fall 2027 not-recruiting note)
- **Cross-appointments deduplicated:** 25 duplicate faculty entries removed across U-M Engineering / LSA / LSI / Robotics.

## Collected Sources

| Source ID | Unit | Research Labs | Faculty-No-Lab | Small (`<=10`) | Known-Size | PI Emails | People Pages | Join Pages | Admins |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `umich-aero` | Department of Aerospace Engineering | 4 | 1 | 0 | 1 | 5 | 3 | 1 | 0 |
| `umich-bme` | Department of Biomedical Engineering | 7 | 5 | 1 | 4 | 12 | 5 | 1 | 0 |
| `umich-che` | Department of Chemical Engineering | 1 | 0 | 0 | 0 | 1 | 1 | 0 | 0 |
| `umich-chemistry` | Department of Chemistry | 10 | 1 | 0 | 1 | 11 | 6 | 1 | 0 |
| `umich-cse` | Computer Science and Engineering (CSE) | 49 | 17 | 0 | 0 | 66 | 3 | 2 | 0 |
| `umich-ece` | Electrical and Computer Engineering (ECE) | 31 | 62 | 2 | 5 | 93 | 18 | 10 | 0 |
| `umich-lsi` | Life Sciences Institute | 25 | 0 | 6 | 22 | 25 | 25 | 25 | 15 |
| `umich-mcdb` | Department of Molecular, Cellular, and Developmental Biology | 5 | 6 | 2 | 2 | 11 | 3 | 0 | 0 |
| `umich-me` | Department of Mechanical Engineering | 54 | 45 | 4 | 7 | 99 | 34 | 14 | 0 |
| `umich-mse` | Department of Materials Science and Engineering | 15 | 7 | 0 | 0 | 22 | 13 | 2 | 0 |
| `umich-robotics` | Department of Robotics | 0 | 24 | 0 | 0 | 23 | 0 | 0 | 0 |
| `umich-stats` | Department of Statistics | 6 | 6 | 0 | 0 | 11 | 0 | 0 | 0 |

## Blocked / Timed-Out / Unreachable Targets (Recorded Without Bypassing)

- **U-M Medical School basic sciences** (`medicine.umich.edu/dept/{human-genetics,biological-chemistry,microbiology-immunology,pharmacology,cell-developmental-biology,computational-medicine-bioinformatics}`): Playwright `networkidle` timeouts (30s) or empty Drupal shells with 0 faculty links in `<main>`.
- **U-M LSA Physics & EEB** (`lsa.umich.edu/physics/people/faculty.html` returned 404; `/physics/people.html` and `lsa.umich.edu/eeb/people/faculty.html` timed out on `networkidle`).
- **Eastern Michigan University (EMU) STEM** (`emich.edu/cas/{computer-science,chemistry,physics-astronomy}/faculty-staff/index.php` and `/biology/faculty-staff/index.php` returned 404; `emich.edu/computer-science/faculty-staff/index.php` and `emich.edu/cas/biology/faculty-staff/index.php` timed out on `networkidle`).
- **Individual lab sites:** `web.eecs.umich.edu` returned HTTP 403 Forbidden for `umich-cse-mozafari-lab` roster page; `umich-bme-daniel-beard-lab` Google Sites roster returned 404.

