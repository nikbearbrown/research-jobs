# Madison (`madison`, Rank 15) Coverage Report — 2026-12-30

**Status:** `partial` (Claimed by Gronk on PR #27; Data PR #28)

## Summary Totals
- **Verified research labs:** 106 across 13 official Madison sources
- **`faculty-no-lab`:** 239
- **Small labs (`<=10` current members incl. PI):** 8
- **Known-size labs:** 13 / 106 (12.3%, 100% eye-verified current-only rosters excluding alumni/collaborators)
- **PI emails:** 343
- **Verified admins:** 0
- **People pages (`members_page_url`):** 24
- **Join pages (`join_page_url`):** 14
- **Dated openings:** 0 (kept strictly separate from evergreen join pages)

## Per-Source Breakdown
| Source ID | Research Labs | Faculty (No Lab) | Small (`<=10`) | Known-Size | PI Emails | People Pages | Join Pages |
|---|---:|---:|---:|---:|---:|---:|---:|
| `morgridge-institute` | 0 | 1 | 0 | 0 | 1 | 0 | 0 |
| `uw-madison-bacteriology` | 10 | 8 | 3 | 5 | 18 | 8 | 8 |
| `uw-madison-biochemistry` | 4 | 0 | 2 | 3 | 4 | 3 | 1 |
| `uw-madison-bmolchem` | 1 | 0 | 0 | 0 | 1 | 1 | 0 |
| `uw-madison-chemistry` | 54 | 4 | 0 | 0 | 58 | 5 | 1 |
| `uw-madison-crb` | 1 | 2 | 0 | 0 | 3 | 0 | 0 |
| `uw-madison-cs` | 0 | 116 | 0 | 0 | 116 | 0 | 0 |
| `uw-madison-ece` | 0 | 60 | 0 | 0 | 60 | 0 | 0 |
| `uw-madison-mcardle` | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| `uw-madison-mmi` | 5 | 0 | 0 | 0 | 5 | 1 | 1 |
| `uw-madison-neuroscience` | 0 | 1 | 0 | 0 | 1 | 0 | 0 |
| `uw-madison-physics` | 16 | 45 | 3 | 5 | 60 | 6 | 3 |
| `wid-uw-madison` | 15 | 1 | 0 | 0 | 16 | 0 | 0 |

## Genuine Blocks (Recorded Without Bypassing)
- **UW-Madison College of Engineering (engineering.wisc.edu — BME, ME, CBE, MSE, ISyE, and ECE individual profiles):** Plain HTTP returns 403 Forbidden; Playwright networkidle times out (30000ms exceeded). ECE index cards collected in Batch 1 remain faculty-no-lab without inferring labs; remaining CoE departments are recorded as blocked.
- **UW-Madison WordPress profile subpages under AWS WAF (mmi.wisc.edu/staff/*, crb.wisc.edu/staff/*, biochem.wisc.edu/people/*, mcardle.wisc.edu/faculty/*, bmolchem.wisc.edu/staff/*):** Individual profile HTTP requests intermittently return HTTP 202 with a 0-byte body (AWS WAF JS challenge). Not bypassed; only cleanly loaded profiles are included.

## No-Static-Data / 404 / Follow-Up (Distinct from Blocks)
- **UW-Madison Genetics (genetics.wisc.edu):** /faculty/ returns 404; /people/ renders 0 faculty links. Queued for follow-up.
- **UW-Madison Neuroscience (neuro.wisc.edu):** /people/faculty/ returns 404; neuroscience.wisc.edu/faculty/ returns TLS EOF; /faculty/ index cards lack individual lab URLs.
- **Morgridge Institute (morgridge.org/research/labs/):** Returned 200 with 0 static links in <main>; research theme pages yielded 1 non-duplicate entry.
- **UW-Madison Physics JS-loaded lab rosters (eriksson, koenig, kuzmin, cmb):** Member sections load asynchronously (Loading...), so member_count remains null.
