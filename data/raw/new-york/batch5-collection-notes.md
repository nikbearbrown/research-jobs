# New York batch 5 collection notes — 2026-12-29

Official pages only. robots.txt and 1 request/second/host honored via `scripts/fetch.py`. No User-Agent override and no bypass.

## Recorded

- MSK: 102 additional labs from Research Labs listing pages 9-19. Emails decoded from the page `data-cfemail` values when the address is institutional. Dana Pe'er's listing card shows a non-institutional address, which was not recorded as pi_email.
- Weill Cornell Pathology: 13 remaining listing labs. Lab pages name the PI. Unlabeled or member emails were not recorded as pi_email. Sizes stay null.
- Columbia BMB: 5 labs whose department lab page names the PI. Sizes stay null.

## Not recorded

- Timothy A. Ryan on MSK listing page 14 links a Weill Cornell faculty directory page; no Weill lab page was read, so no lab was recorded from the faculty card
- Columbia Axel, Glasgow, Hobert, Sobolevsky and Steckelberg lab pages loaded but did not name the PI in the text read.
- Columbia Shapiro lab URL returned the department news page rather than a lab page.
- Columbia Tavazoie page says PI: Saeed but does not show the full name; Zhang page names Chaolin but not Chaolin Zhang.
- Columbia Fitzpatrick connection closed; Frank page returned a 404 body; Lomvardas, Mann, Sims and Zuker timed out.
- Mount Sinai Filizola and Ma'ayan lab sites loaded but did not name the PI in the homepage text read. Iyengar returned a robot challenge; Aggarwal returned an empty response; Sobie closed the connection; Xue returned Cloudflare 522; Zhou returned a Cloudflare DNS error. Not bypassed.
- Other ranked US regions were not started. Los Angeles remains unclaimed.
