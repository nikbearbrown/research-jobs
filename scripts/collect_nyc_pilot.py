#!/usr/bin/env python3
"""Fetch official pages for the bounded New York five-lab pilot and write evidence.

Uses scripts/fetch.py (cache, robots.txt, 1s/host, Playwright fallback).
Does not invent lab fields. Source JSON is written separately after reading
the fetched pages; this script keeps the URLs and evidence excerpts in-repo.

Run from the repo root:
    python3 scripts/collect_nyc_pilot.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from fetch import fetch  # noqa: E402

EVIDENCE = ROOT / "data" / "expansion" / "new-york" / "2026-12-29" / "evidence"
RAW = ROOT / "data" / "raw" / "new-york"
CHECKED_ON = "2026-12-29"

# Official pages actually used for the five recorded labs.
URLS = [
    ("https://tech.cornell.edu/research/labs/", False),
    ("https://tech.cornell.edu/people/faculty/", False),
    ("https://tech.cornell.edu/people/mor-naaman/", False),
    ("http://stech.nyc/", False),
    ("https://cs.nyu.edu/dynamic/research/areas/", False),
    ("https://cs.nyu.edu/dynamic/people/faculty/", False),
    ("https://frl.nyu.edu/about/", False),
    ("https://frl.nyu.edu/contact-us/", False),
    ("https://cims.nyu.edu/gcl/", False),
    ("https://cims.nyu.edu/gcl/people.html", False),
    ("https://cims.nyu.edu/gcl/daniele.html", False),
    ("https://cims.nyu.edu/gcl/denis.html", False),
    ("https://www.cs.columbia.edu/research/labs/", True),
    ("https://www.cs.columbia.edu/people/faculty/", True),
    ("https://causalai.net/", False),
    ("https://ceal.cs.columbia.edu/people", True),
    ("https://ceal.cs.columbia.edu/joinCEAL", True),
    ("https://ceal.cs.columbia.edu/contact", True),
]

# Pages fetched during discovery that were not used as lab records.
SKIPPED = [
    {
        "url": "https://cs.nyu.edu/home/people/faculty.html",
        "reason": "HTTP 403 to the project User-Agent; not bypassed.",
    },
    {
        "url": "https://shiriazenkot.com/",
        "reason": "robots.txt Disallow: / ; not fetched.",
    },
    {
        "url": "https://wp.nyu.edu/cilvr/",
        "reason": "CILVR is a multi-PI lab; wp.nyu.edu Crawl-delay 30. Not recorded in this five-lab pilot.",
    },
    {
        "url": "https://www.cs.columbia.edu/labs/causal-artificial-intelligence-lab/",
        "reason": "Department lab page named the lab but rendered empty; lab site used instead.",
    },
    {
        "url": "https://wan-research-group.github.io/people.html",
        "reason": "Wan Lab people page has no named roster; left out of the five-lab set.",
    },
]


def slug(url: str) -> str:
    return (
        url.replace("https://", "")
        .replace("http://", "")
        .replace("/", "-")
        .replace(".", "-")
        .strip("-")
        .lower()
    )


def main() -> None:
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    RAW.mkdir(parents=True, exist_ok=True)
    manifest = []
    for url, render in URLS:
        result = fetch(url, render=render)
        status = result.get("status")
        method = result.get("method")
        text = result.get("text") or ""
        dest = EVIDENCE / f"{slug(url)}.txt"
        dest.write_text(text)
        manifest.append(
            {
                "url": url,
                "status": status,
                "method": method,
                "chars": len(text),
                "evidence": str(dest.relative_to(ROOT)),
                "render": render,
            }
        )
        print(f"{status}\t{method}\t{len(text)}\t{url}")
        if status and int(status) >= 400:
            raise SystemExit(f"fetch failed: {url} status {status}")
    receipt = {
        "checked_on": CHECKED_ON,
        "scope": "five named NYC labs from Cornell Tech, NYU computer science, and Columbia computer science",
        "urls": manifest,
        "skipped": SKIPPED,
    }
    (EVIDENCE.parent / "fetch-receipt.json").write_text(
        json.dumps(receipt, indent=2) + "\n"
    )
    (RAW / "pilot-urls.txt").write_text("\n".join(u for u, _ in URLS) + "\n")
    print(f"wrote {len(manifest)} evidence files")


if __name__ == "__main__":
    main()
