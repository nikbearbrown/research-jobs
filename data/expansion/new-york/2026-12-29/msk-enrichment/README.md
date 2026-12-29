# Verified MSK enrichment

Checked 2026-12-29 against official Memorial Sloan Kettering pages.
This supplements the New York work in https://github.com/nikbearbrown/research-jobs/pull/1.

- Six previously unread lab career pages now have joining routes and instructions. None showed a posting date or application deadline, so none is classified as a verified dated opening.
- Four incorrect lab names (`His lab`, `Our lab`, `View Lab`, `Antonsecu lab`) have corrections from the official page headings.
- One MSK lab page lists an application contact address for Mengtong Li, whose record previously had no PI email.

The nine records are prepared in `verified-changes.json`; source and generated data are unchanged by adding these files.
The designated integrator can apply them when integrating with the New York branch:

```sh
python3 scripts/enrich-nyc-msk.py data/expansion/new-york/2026-12-29/msk-enrichment/verified-changes.json
python3 scripts/build.py
```

The script stops before writing if a targeted field has changed to an unexpected value, and repeated application is idempotent.
It was tested on the MSK source file from `38eee02adb4dc162fe85c5d3516771490211777c`. Member counts are unchanged.
