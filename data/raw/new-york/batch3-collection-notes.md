# New York batch 3 collection notes — 2026-12-29

Official pages only. robots.txt and 1 request/second/host honored via `scripts/fetch.py`. No User-Agent override and no bypass.

## Recorded

- Rockefeller: 21 additional heads of laboratories from the official listing and scientist profiles. Rosters were not read, so sizes stay null. A. James Hudspeth was not recorded because the profile shows 1945-2025.
- MSK: 10 labs from page 1 of https://www.mskcc.org/research-areas/labs. Listing reports 183 faculty members. Emails decoded from the page `data-cfemail` values.
- Mount Sinai pharmacology: 14 named laboratories from the official listing and lab sites. Counts only from named current rosters.
- Weill Cornell Pathology: 8 named laboratories from the official Research Laboratories listing. Individual lab pages were not read, so emails and sizes stay null.
- Columbia BMB: 7 named labs whose pages name the PI. Fitzpatrick lab page closed the connection. Frank lab page returned 404. Axel, Glasgow and Hobert pages did not name a PI in the text read, so they were not recorded.

## Not recorded

- CUNY ASRC faculty-facility-directors and directory pages timed out in Playwright after thin HTTP responses. Not bypassed.
- Columbia Biology neuroscience listing, NYU Biology neurobiology listing, and Weill Brain & Mind research directory timed out the same way.
- NYU Neural Science faculty listing loaded, but it names faculty rather than named labs, so no records were written from it.
- Mount Sinai lab sites that failed: Aggarwal (`protdnarna.org` empty response), Filizola (Playwright timeout), Iyengar (robot challenge screen), Sobie (connection closed), Xue (Cloudflare 522), Zhou (DNS resolution error).
- Ma'ayan Laboratory was listed but its site was not fetched in this batch.
- Other ranked US regions were not started. Los Angeles remains unclaimed.
