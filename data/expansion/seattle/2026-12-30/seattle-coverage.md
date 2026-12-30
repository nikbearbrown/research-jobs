# Seattle (`seattle`, Rank 16) Coverage Report — 2026-12-30

**Status:** `partial` (Claimed by Gronk on PR #29; Data PR #30)

## Summary Totals
- **Verified research labs:** 382 across 13 official Seattle sources
- **`faculty-no-lab`:** 306
- **Small labs (`<=10` current members incl. PI):** 127
- **Known-size labs:** 192 / 382 (50.3%, eye-verified current-only rosters excluding alumni, former members, visitors and collaborators)
- **PI emails:** 642 records with a published PI email (382 of them on research-lab records)
- **Verified admins:** 51
- **People pages (`members_page_url`):** 287
- **Join pages (`join_page_url`):** 119
- **Dated openings:** 0 (kept strictly separate from evergreen join pages; undated recruiting text is not a dated opening)

## Per-Source Breakdown
| Source ID | Research Labs | Faculty (No Lab) | Small (`<=10`) | Known-Size | PI Emails | Admins | People Pages | Join Pages |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `fred-hutch-seattle` | 128 | 0 | 65 | 67 | 100 | 22 | 117 | 52 |
| `isb-seattle` | 15 | 0 | 0 | 0 | 2 | 0 | 0 | 0 |
| `uw-seattle-biochemistry` | 20 | 9 | 4 | 9 | 29 | 3 | 11 | 3 |
| `uw-seattle-bioengineering` | 39 | 11 | 8 | 23 | 50 | 7 | 25 | 12 |
| `uw-seattle-biology` | 33 | 54 | 13 | 21 | 87 | 6 | 28 | 15 |
| `uw-seattle-cheme` | 13 | 6 | 2 | 7 | 19 | 1 | 11 | 5 |
| `uw-seattle-chemistry` | 13 | 23 | 6 | 9 | 36 | 0 | 12 | 2 |
| `uw-seattle-cse` | 25 | 70 | 5 | 12 | 91 | 1 | 19 | 4 |
| `uw-seattle-ece` | 20 | 16 | 5 | 9 | 36 | 0 | 13 | 3 |
| `uw-seattle-genome-sciences` | 53 | 16 | 14 | 24 | 68 | 10 | 35 | 18 |
| `uw-seattle-me` | 19 | 27 | 5 | 11 | 46 | 1 | 15 | 5 |
| `uw-seattle-mse` | 4 | 11 | 0 | 0 | 15 | 0 | 1 | 0 |
| `uw-seattle-physics` | 0 | 63 | 0 | 0 | 63 | 0 | 0 | 0 |

PI email counts are records in that source with a published `pi_email`, including `faculty-no-lab`.

## Depth-pass corrections
- Kimelman (Biochemistry) downgraded to `faculty-no-lab`: the profile lab website is the Trapnell lab.
- Childers and Sellers (Bioengineering) downgraded to `faculty-no-lab`: profiles point to the HAMM Lab (Regnier) and the Pun Lab.
- Childers email corrected to the address displayed on the profile (`mcc7fb@uw.edu`); the mailto target did not match.
- Relative people/join links on faculty.washington.edu sites without a trailing slash were resolved under the wrong path and corrected (Veesler, Averkiou, Orsborn, Wang). Veesler's `/join` returns Page not found, so `join_page_url` is null.
- Member counts were written only where the fetched people page showed a current roster that could be read. Pages that loaded but did not separate current members, listed no names, or looked stale were left null.

## Genuine Blocks (Recorded Without Bypassing)
- **Fred Hutch careers / iCIMS posting pages:** TLS handshake or connection closed, so posting dates could not be verified. Join pages that mention recruiting (for example Bleakley, Cohn, Zhao, Zhuang) have no recorded date, so they are not counted as dated openings.
- **Lab sites that did not return a page:** Lutz Lab `http://www.lutzlab.org/` empty response; ARC Lab `https://www.arcuw.org/` connection closed; Bruce Lab `http://brucelab.gs.washington.edu/` empty response; Sinnott-Armstrong Lab `https://www.nasalab.org/` connection closed; Waterston Lab `http://waterston.gs.washington.edu/` certificate name mismatch. No roster was inferred from these failures.

## No-Static-Data / Uncounted Rosters (Distinct from Blocks)
- **Allen Institute** (`https://alleninstitute.org/about/team/`): staff directory lists people and teams, not named PI labs. Recorded as no named PI labs, not a block.
- **UW Physics:** faculty directory yielded 63 `faculty-no-lab` records and no official page that labels a named PI lab website.
- **ISB:** lab pages collected for 15 named PI labs; most contacts are forms, and only Venkatesh and Wei publish emails. No people-page roster was recorded.
- **UW lab people pages that loaded (HTTP 200) but were not counted:** shared Hurley/Brockerhoff roster; Verlinde page is mostly alumni; Bryers people page lists no member names; Pun Lab home page is not a roster; Dethier people page has no roster text; Sebens and Wordeman pages appear stale; Lambers lists a postdoc as currently elsewhere; Riley group page lists roles without names; Stoll and Carothers people pages returned no roster text; Oskin/Sampa link resolved to a faculty profile; Sensor Systems Lab people page has no member list; Social Futures Lab members are script-rendered; AIMS people page has no member list; Network Security Lab people page lists headings only; Beliveau team page stayed on "Loading team…"; Eichler page is a group photo caption; Feder team content was not in the static page; Abkowitz and SAIL links are department directories, not lab rosters; Brewer contacts page is shared Fangman-Brewer faculty contacts; Brosi lists undergraduates without names; Ingraham lists student emails without names; Z. Yan Wang portfolio does not separate current members; Ha Lab current list conflicts with a past-member entry; Schweppe, Termini, Berger, MacPherson, Malik and other pages not fully separable into a current-only count were left null; SMARTS, TIFT, Robot Contact Lab, and MSE besides the one recorded people page were left null where the current roster was incomplete or absent.
