> Muse supplied preliminary report; independently schema-checked on import. Ranking, coverage and claimed field evidence remain provisional, not a verified current vacancy census. New York claim was not verified.

# Washington–Baltimore coverage report — 2026-12-29 (phase 1, partial)

Region rank 2 nationally (see region-ranking.md); owner: muse; status: in-progress.
This is a first bounded batch, **not** a complete region.

## Institutions discovered / targets

- Targets enumerated: **113** in `targets-additions.csv` (priority 1: 76, priority 2: 30, priority 3: 7).
- Coverage: Johns Hopkins (Whiting, Medicine, Bloomberg, Krieger, Carey, SAIS, APL Laurel, hospital),
  U Maryland College Park, U Maryland Baltimore, GW, Georgetown, George Mason, American, Howard,
  Catholic, Gallaudet, UDC, UMBC, Towson, Morgan State; NIH institutes (10 targets), FDA, NIST
  Gaithersburg, NASA Goddard, NOAA, Naval Research Lab, Army Research Lab, Walter Reed, Uniformed
  Services U; HHMI Janelia, Carnegie Science, Smithsonian units; Kennedy Krieger, Children's
  National, MedStar, Inova, U Maryland Medical System; 14 think tanks/policy centers.
- URL verification: 24 rows `url_from=checked` (official page found/opened 2026-12-29);
  89 rows `url_from=search` marked "Unverified URL" — verify exact path before scraping.
- Targets attempted: 3 (partial). Remaining: 110 todo.

## First batch source records (recomputed from files by scripts/validate_expansion.py)

| Target | Labs | Small (≤10, known) | Known size | PI emails | Join pages |
|---|---:|---:|---:|---:|---:|
| umd-college-park-computer-science | 24 | 4 | 7 | 23 | 11 |
| jhu-biomedical-engineering | 25 | 4 | 10 | 25 | 6 |
| hhmi-janelia | 19 | 1 | 1 | 7 | 6 |
| **Total** | **68** | **9** | **18 (26.5%)** | **55** | **23** |

- `accepting_grad_students=true` stated: 18 labs. Non-lab people recorded: 14.
- Validation: JSON parses, unique lab IDs, required fields present (null allowed),
  no duplicate PI+lab across files — **PASSED, 0 errors, 0 warnings**.
- Small-lab count is a floor: 50 labs have unknown size (null, never guessed).

## Openings vs join pages

- Verified dated opening: **1** — HHMI Janelia Aso Lab, postdoc/senior researcher to start
  Spring–Summer 2026 (HHMI Workday R-3815), recorded in that lab's `join_notes`.
- General join/opportunities pages: 23 labs (separate from dated openings; no hiring inferred).
- Janelia careers page also showed dated postdoc postings for labs not in this batch
  (Reiser, Lincoln, Schulze) — not counted.

## Unresolved / blocked sources

- JHU BME: browser fetch hit HTTP 429 partway; stopped rather than retry. 15 labs size-null;
  fragmented/stale rosters noted per lab (Sarma partial, Elisseeff/Trayanova fragmented,
  Kim stale OpenWetWare).
- UMD CS: 6 fetch-blocked/unreachable (Breakerspace, RAAS, CLIP People wiki, Abadi and
  Deshpande homepages — 429; molloy-lab.org network error) + 2 JS/unreadable rosters (Gao, Iyyer).
- Janelia: 18/19 rosters not readable from official lab pages as extracted; member_count null
  with notes. Aso Workday page blocked text extraction.
- Caveats recorded in-file: Boyd-Graber excluded (now NTU Singapore); shared rosters counted
  once (GAMMA/Manocha, CLIP/Carpuat); Mazurek roster appears stale; CASL count includes interns.

## Next priority

1. Depth pass on the 3 partial targets: fill member counts/emails from lab roster pages
   (respecting rate limits; retry 429s later, not by bypass).
2. Next priority-1 targets: JHU Computer Science, NIH institutes (start NCI/NIMH/NINDS lab
   listings), UMD ECE + UMIACS/AI, Georgetown Lombardi, Children's National.
3. Verify the 89 `url_from=search` target URLs before scraping them.
4. Integration (needs Bear approval): merge targets-additions.csv into repo data/targets.csv,
   copy sources/*.json into data/sources/, run scripts/build.py — not done here because the
   cloned repo failed an execution-risk check and was read as text only.
