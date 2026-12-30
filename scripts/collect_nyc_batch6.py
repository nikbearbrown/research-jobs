#!/usr/bin/env python3
"""Fetch official pages used for New York batch 6 and write concise evidence.

Uses scripts/fetch.py (cache, robots.txt, 1s/host, Playwright fallback).
Honors the wp.nyu.edu Crawl-delay of 30 seconds. Does not invent lab fields.

Run from the repo root:
    python3 scripts/collect_nyc_batch6.py
"""
from __future__ import annotations

import hashlib
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from fetch import fetch, html_to_text  # noqa: E402

OUT = ROOT / "data" / "expansion" / "new-york" / "2026-12-29" / "batch6"
RAW = ROOT / "data" / "raw" / "new-york"
CHECKED_ON = "2026-12-29"

DIRECTORY_URLS = [
    "https://engineering.nyu.edu/research/labs-and-groups",
    "https://www.cs.columbia.edu/research/labs/",
]


def excerpt(text: str, n: int = 400) -> str:
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    blob = " | ".join(lines[:12])
    return blob[:n]


def record_fetch(receipt: dict, url: str) -> None:
    if "…" in url or "..." in url:
        receipt["urls"].append({
            "url": url,
            "status": "skipped-truncated-listing-url",
            "method": None,
            "error": "listing href is truncated",
            "sha256": None,
            "excerpt": None,
        })
        print(f"skipped-truncated\t{url}")
        return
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
    if urlparse(url).netloc.lower() == "wp.nyu.edu":
        time.sleep(30)


def read_urls(path: Path) -> list[str]:
    if not path.exists():
        return []
    return [ln.strip() for ln in path.read_text().splitlines() if ln.strip()]


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    receipt = {
        "checked_on": CHECKED_ON,
        "retrieved_at": datetime.now(timezone.utc).isoformat(),
        "note": "Concise excerpts, URLs, retrieval dates and SHA-256 of cached HTML. Full pages are not dumped. wp.nyu.edu Crawl-delay 30 honored.",
        "urls": [],
    }
    urls = (
        DIRECTORY_URLS
        + read_urls(RAW / "batch6-columbia-cs-urls.txt")
        + read_urls(RAW / "batch6-tandon-follow-urls.txt")
        + read_urls(RAW / "batch6-audit-urls.txt")
    )
    (RAW / "batch6-fetch-urls.txt").write_text("\n".join(urls) + "\n")
    for url in urls:
        record_fetch(receipt, url)
    (OUT / "fetch-receipt.json").write_text(json.dumps(receipt, indent=2, ensure_ascii=False) + "\n")
    failures = [item for item in receipt["urls"] if item.get("status") != 200]
    print(f"wrote {OUT / 'fetch-receipt.json'} ({len(receipt['urls'])} URLs, {len(failures)} non-200)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
