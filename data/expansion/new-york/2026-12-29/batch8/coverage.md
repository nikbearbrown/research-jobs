# New York batch 8 coverage

Checked 2026-12-29. New York remains in-progress and partial.

Batch 8 added 53 named labs. NYC total is 643. The 7,661 prior generated records were left unchanged.

## Recorded

- Hunter Physics: 4 named laboratories whose lab pages name a research director.
- Hunter Computer Science: 5 named labs from the department research page and lab pages.
- CSI Psychology: 7 named labs from the department research-labs listing.
- NYU Tandon: 9 additional labs whose listing or lab page names a full PI.
- Columbia Computer Science: 18 additional labs whose faculty or lab page names a PI and a lab.
- NYU Computer Science: 10 additional labs whose faculty or lab page names a PI and a lab.

Member counts stay null. Recruiting statements are recorded with the check date and are not treated as current vacancies. `accepting_grad_students` stays null.

## Coverage leads

- NYU chemistry and physics faculty profile pages returned HTTP 202 with an empty body. Playwright timed out. Not retried.
- NYU physics research pages on `physics.nyu.edu` had a certificate error or an empty cache body.
- NYU Arts and Science chemistry and physics research-group pages rendered as a navigation shell, not a named-lab list.
- Columbia engineering, physics, chemistry, statistics, and data-science hosts timed out under the project fetcher. Columbia chemistry also returned a Cloudflare challenge. Not bypassed.
- Columbia CS department lab pages name labs and do not name PIs. Labs were recorded only when a faculty or lab page named the PI.
- CDS research-group and people pages timed out.
- CCNY pages returned a Cloudflare challenge. Graduate Center pages returned Cloudflare "Attention Required". `cuny.edu/research` is blocked by robots.txt. CUNY ASRC pages timed out.
- NYU Applied Mathematics Laboratory is a named lab. The pages read describe a group project and do not name a single PI. Not recorded.
- Co-directed Columbia and NYU groups were not recorded as single-PI labs: Software Systems Lab, DAP Lab, DNA Lab, CILVR, ML2, Global Frontier AI Lab, Algorithms and Foundations.
- NYU Abu Dhabi labs on the Tandon listing were not recorded as New York labs.
- Centers, facilities, student-run groups, and clinical centers on the Tandon listing were not recorded as PI labs.
- Faculty pages that describe an unnamed research group were not recorded.
- Greg Durrett's TAUR lab website is a University of Texas site. Not recorded as an NYC lab.
- Yann LeCun's group page read is a historical AT&T page. Not recorded.
- Lehman Bloomberg Lab is an open teaching lab. Queens College and City Tech center listings did not name PI-led research labs.
- Brooklyn College computer science URL returned File Not Found. Baruch research URL returned Page Not Found.

## Not done

The Muse national archive was not imported. No other region was claimed or edited. The region is not complete.
