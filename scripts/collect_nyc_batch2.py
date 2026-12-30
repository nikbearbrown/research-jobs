#!/usr/bin/env python3
"""Fetch official pages used for New York batch 2 and write concise evidence.

Uses scripts/fetch.py (cache, robots.txt, 1s/host, Playwright fallback).
wp.nyu.edu Crawl-delay 30 is honored here. Does not invent lab fields.

Run from the repo root:
    python3 scripts/collect_nyc_batch2.py
"""
from __future__ import annotations

import hashlib
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from fetch import fetch, html_to_text  # noqa: E402

OUT = ROOT / "data" / "expansion" / "new-york" / "2026-12-29" / "batch2"
CHECKED_ON = "2026-12-29"
WP_DELAY = 30

URLS = [
    "https://tech.cornell.edu/people/thijs-roumen/",
    "https://tech.cornell.edu/people/angelique-taylor/",
    "https://www.matteroftechlab.org/",
    "https://www.angeliquemtaylor.com/",
    "https://liquetaylor.wixstudio.com/airlab/people",
    "https://www.cs.columbia.edu/research/labs/",
    "https://www.cs.columbia.edu/people/faculty/",
    "https://wan-research-group.github.io/",
    "https://wan-research-group.github.io/people.html",
    "https://wan-research-group.github.io/join.html",
    "https://engineering.nyu.edu/research/labs-and-groups",
    "https://game.engineering.nyu.edu/about/",
    "https://ai4ce.github.io/people",
    "https://ai4ce.github.io/contact",
    "https://ai4ce.github.io/openings",
    "https://alma.engineering.nyu.edu/team",
    "https://alma.engineering.nyu.edu/join",
    "https://www.builabnyu.com/about.html",
    "https://www.builabnyu.com/contact-1.html",
    "https://yukimiura.org/group/",
    "https://yukimiura.org/join-us/",
    "https://chinmayhegde.github.io/lab/",
    "https://ssl.engineering.nyu.edu/overview",
    "https://ssl.engineering.nyu.edu/people",
    "https://ssl.engineering.nyu.edu/personalpages/jcappos/",
    "https://www.liamholtlab.org/people-1",
    "https://www.liamholtlab.org/contact",
    "https://www.hudsonlab.org/",
    "https://haosu-robotics.github.io/people.html",
    "https://haosu-robotics.github.io/joining.html",
    "https://www.davolilab.com/team",
    "https://www.davolilab.com/open-positions",
    "http://www.urbanintelligencelab.org/team-2",
    "https://emerge-lab.github.io/team",
    "https://emerge-lab.github.io/prospective-members",
    "https://wp.nyu.edu/elza_erkip/",
    "https://wp.nyu.edu/elza_erkip/group-members/current-members/",
    "https://wp.nyu.edu/hartmanlab/",
    "https://wp.nyu.edu/hartmanlab/category/people/current-members/",
    "https://wp.nyu.edu/chunaralab/",
    "https://wp.nyu.edu/chunaralab/people/",
    "https://www.rockefeller.edu/our-scientists/heads-of-laboratories/",
    "https://www.rockefeller.edu/our-scientists/heads-of-laboratories/1154-gregory-m-alushin",
    "https://www.rockefeller.edu/our-scientists/heads-of-laboratories/958-cori-bargmann",
    "https://www.rockefeller.edu/our-scientists/heads-of-laboratories/956-paul-bieniasz",
    "https://www.rockefeller.edu/our-scientists/heads-of-laboratories/1120-kivanc-birsoy",
    "https://www.rockefeller.edu/our-scientists/heads-of-laboratories/12052-steve-l-bonilla",
    "https://www.rockefeller.edu/our-scientists/heads-of-laboratories/965-sean-f-brady",
    "https://www.rockefeller.edu/our-scientists/heads-of-laboratories/868-ali-h-brivanlou",
    "https://www.rockefeller.edu/our-scientists/heads-of-laboratories/12379-elizabeth-campbell",
    "http://alushinlab.rockefeller.edu/",
    "https://www.rockefeller.edu/research/2232-bargmann-laboratory/",
    "https://www.rockefeller.edu/research/bargmann-laboratory/189154-lab-members",
    "https://www.bieniasz-hatziioannou.org/lab-members",
    "http://birsoylab.rockefeller.edu/team-3-1",
    "https://www.bonillalab.org/currentmembers",
    "https://bradylab.rockefeller.edu/people/",
    "http://xenopus.rockefeller.edu/about/Lab_Members",
    "https://www.darstcampbell.com/the-campbell-lab.html",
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
    last_wp = 0.0
    failures = []
    for url in URLS:
        host = url.split("/")[2]
        if host == "wp.nyu.edu" and last_wp:
            wait = WP_DELAY - (time.time() - last_wp)
            if wait > 0:
                time.sleep(wait)
        result = fetch(url)
        if host == "wp.nyu.edu":
            last_wp = time.time()
        status = result.get("status")
        html_path = result.get("html_path") or result.get("cache_path")
        text_path = result.get("text_path")
        html = ""
        text = ""
        checksum = None
        if html_path and Path(html_path).exists():
            raw = Path(html_path).read_bytes()
            checksum = hashlib.sha256(raw).hexdigest()
            html = raw.decode("utf-8", errors="replace")
        if text_path and Path(text_path).exists():
            text = Path(text_path).read_text(errors="replace")
        elif html:
            text = html_to_text(html, url)
        item = {
            "url": url,
            "status": status,
            "method": result.get("method"),
            "error": result.get("error"),
            "sha256": checksum,
            "excerpt": excerpt(text) if text else None,
        }
        receipt["urls"].append(item)
        print(f"{status}\t{url}")
        if not status or int(status) >= 400:
            failures.append(item)
    (OUT / "fetch-receipt.json").write_text(json.dumps(receipt, indent=2, ensure_ascii=False) + "\n")
    print(f"wrote {OUT / 'fetch-receipt.json'} ({len(receipt['urls'])} URLs, {len(failures)} failures)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
