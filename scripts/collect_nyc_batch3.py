#!/usr/bin/env python3
"""Fetch official pages used for New York batch 3 and write concise evidence.

Uses scripts/fetch.py (cache, robots.txt, 1s/host, Playwright fallback).
Does not invent lab fields.

Run from the repo root:
    python3 scripts/collect_nyc_batch3.py
"""
from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from fetch import fetch, html_to_text  # noqa: E402

OUT = ROOT / "data" / "expansion" / "new-york" / "2026-12-29" / "batch3"
CHECKED_ON = "2026-12-29"

URLS = [
    "https://www.rockefeller.edu/our-scientists/heads-of-laboratories/",
    "https://www.rockefeller.edu/our-scientists/heads-of-laboratories/8704-junyue-cao",
    "https://www.rockefeller.edu/our-scientists/heads-of-laboratories/902-brian-t-chait",
    "https://www.rockefeller.edu/our-scientists/heads-of-laboratories/1103-jue-chen",
    "https://www.rockefeller.edu/our-scientists/heads-of-laboratories/940-joel-e-cohen",
    "https://www.rockefeller.edu/our-scientists/heads-of-laboratories/1112-paul-cohen",
    "https://www.rockefeller.edu/our-scientists/heads-of-laboratories/934-barry-s-coller",
    "https://www.rockefeller.edu/our-scientists/heads-of-laboratories/947-frederick-r-cross",
    "https://www.rockefeller.edu/our-scientists/heads-of-laboratories/952-robert-b-darnell",
    "https://www.rockefeller.edu/our-scientists/heads-of-laboratories/959-seth-a-darst",
    "https://www.rockefeller.edu/our-scientists/heads-of-laboratories/871-titia-de-lange",
    "https://www.rockefeller.edu/our-scientists/heads-of-laboratories/1160-vincent-a-fischetti",
    "https://www.rockefeller.edu/our-scientists/heads-of-laboratories/12573-avi-i-flamholz",
    "https://www.rockefeller.edu/our-scientists/heads-of-laboratories/974-winrich-freiwald",
    "https://www.rockefeller.edu/our-scientists/heads-of-laboratories/1163-jeffrey-m-friedman",
    "https://www.rockefeller.edu/our-scientists/heads-of-laboratories/1166-elaine-fuchs",
    "https://www.rockefeller.edu/our-scientists/heads-of-laboratories/1169-hironori-funabiki",
    "https://www.rockefeller.edu/our-scientists/heads-of-laboratories/1172-charles-d-gilbert",
    "https://www.rockefeller.edu/our-scientists/heads-of-laboratories/1180-mary-e-hatten",
    "https://www.rockefeller.edu/our-scientists/heads-of-laboratories/1181-nathaniel-heintz",
    "https://www.rockefeller.edu/our-scientists/heads-of-laboratories/1186-a-james-hudspeth",
    "https://www.rockefeller.edu/our-scientists/heads-of-laboratories/1159-erich-d-jarvis",
    "https://www.rockefeller.edu/our-scientists/heads-of-laboratories/1187-tarun-kapoor",
    "https://www.mskcc.org/research-areas/labs",
    "https://www.mskcc.org/research-areas/labs?page=1",
    "https://icahn.mssm.edu/about/departments/pharmacological-sciences/laboratories",
    "http://labs.icahn.mssm.edu/bechhoferlab",
    "https://labs.icahn.mssm.edu/bechhoferlab/team/",
    "https://labs.icahn.mssm.edu/jinyedailab/",
    "http://labs.icahn.mssm.edu/devilab/",
    "https://labs.icahn.mssm.edu/devilab/team/",
    "http://labs.icahn.mssm.edu/devita-lab/",
    "https://labs.icahn.mssm.edu/devita-lab/members/",
    "https://labs.icahn.mssm.edu/hadrilab/lahouaria-hadri/",
    "https://labs.icahn.mssm.edu/hadrilab/meet-the-team/",
    "http://labs.icahn.mssm.edu/jinlab",
    "https://labs.icahn.mssm.edu/jinlab/contact/",
    "https://labs.icahn.mssm.edu/jinlab/home/members-2/",
    "http://lazaruslab.org/",
    "https://lazaruslab.org/people/",
    "http://labs.icahn.mssm.edu/reddylab/",
    "https://labs.icahn.mssm.edu/reddylab/team/",
    "http://www.schlessingerlab.org/",
    "https://schlessingerlab.org/team/",
    "https://schlessingerlab.org/contact-us/",
    "https://www.shi-lab.org/",
    "https://www.shi-lab.org/people",
    "http://wackerlab.com/",
    "https://wackerlab.com/team/",
    "https://labs.icahn.mssm.edu/walshlab/",
    "https://labs.icahn.mssm.edu/walshlab/team/",
    "https://labs.icahn.mssm.edu/pengyuanlab/",
    "https://labs.icahn.mssm.edu/pengyuanlab/members/",
    "https://icahn.mssm.edu/profiles/mone-zaidi",
    "https://pathology.weill.cornell.edu/research/research-laboratories",
    "https://www.biochem.cuimc.columbia.edu/research-labs",
    "https://www.biochem.cuimc.columbia.edu/research/research-labs/califano-lab",
    "https://www.biochem.cuimc.columbia.edu/research/research-labs/goff-lab",
    "https://www.biochem.cuimc.columbia.edu/research/research-labs/greene-lab",
    "https://www.biochem.cuimc.columbia.edu/research/research-labs/greenwald-lab",
    "https://www.biochem.cuimc.columbia.edu/research/research-labs/hendrickson-lab",
    "https://www.biochem.cuimc.columbia.edu/research/research-labs/honig-lab",
    "https://www.biochem.cuimc.columbia.edu/research/research-labs/kandel-lab",
    "https://asrc.gc.cuny.edu/our-people/faculty-facility-directors/",
    "https://asrc.gc.cuny.edu/our-people/directory/",
    "https://biology.columbia.edu/content/molecular-cellular-developmental-and-circuit-neuroscience",
    "https://as.nyu.edu/departments/biology/research/nb.html",
    "https://neuralscience.nyu.edu/faculty.html",
    "https://brainandmind.weill.cornell.edu/research",
    "http://www.protdnarna.org/",
    "http://www.filizolalab.org/",
    "https://sobielab.com",
    "https://www.iyengarlab.org",
    "https://www.xuelab.org/",
    "http://mmzhougroup.org",
    "https://www.biochem.cuimc.columbia.edu/research/research-labs/fitzpatrick-lab",
    "https://www.biochem.cuimc.columbia.edu/research/research-labs/frank-lab",
]


def excerpt(text: str, n: int = 400) -> str:
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    blob = " | ".join(lines[:12])
    return blob[:n]


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    receipt = {
        "checked_on": CHECKED_ON,
        "retrieved_at": datetime.now(timezone.utc).isoformat(),
        "note": "Concise excerpts, URLs, retrieval dates and SHA-256 of cached HTML. Full pages are not dumped.",
        "urls": [],
    }
    failures = []
    for url in URLS:
        result = fetch(url)
        status = result.get("status")
        html_path = result.get("cache_path")
        html = ""
        text = result.get("text") or ""
        checksum = None
        if html_path and Path(html_path).exists():
            raw = Path(html_path).read_bytes()
            checksum = hashlib.sha256(raw).hexdigest()
            html = raw.decode("utf-8", errors="replace")
        if not text and html:
            text = html_to_text(html, url)
        item = {
            "url": url,
            "status": status,
            "method": result.get("method"),
            "error": None if status == 200 else status,
            "sha256": checksum,
            "excerpt": excerpt(text) if text else None,
        }
        receipt["urls"].append(item)
        print(f"{status}\t{url}")
        if status != 200:
            failures.append(item)
    (OUT / "fetch-receipt.json").write_text(json.dumps(receipt, indent=2, ensure_ascii=False) + "\n")
    print(f"wrote {OUT / 'fetch-receipt.json'} ({len(receipt['urls'])} URLs, {len(failures)} non-200)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
