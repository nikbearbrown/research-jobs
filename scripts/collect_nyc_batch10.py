#!/usr/bin/env python3
"""Fetch official pages used for New York batch 10 and write concise evidence.

Uses scripts/fetch.py (cache, robots.txt, 1s/host, Playwright fallback).
Does not invent lab fields. Known blocked hosts are not fetched here.

Run from the repo root:
    python3 scripts/collect_nyc_batch10.py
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

OUT = ROOT / "data" / "expansion" / "new-york" / "2026-12-29" / "batch10"
RAW = ROOT / "data" / "raw" / "new-york"
CHECKED_ON = "2026-12-30"


def excerpt(text: str, n: int = 400) -> str:
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    blob = " | ".join(lines[:12])
    return blob[:n]


def record_fetch(receipt: dict, url: str, render: bool = False, force: bool = False) -> None:
    result = fetch(url, render=render, force=force)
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
    receipt["urls"].append({
        "url": url,
        "status": status,
        "method": result.get("method"),
        "error": None if status == 200 else status,
        "sha256": checksum,
        "excerpt": excerpt(text) if text else None,
    })
    print(f"{status}\t{url}", flush=True)


def read_urls(path: Path) -> list[str]:
    if not path.exists():
        return []
    return [ln.strip() for ln in path.read_text().splitlines() if ln.strip() and not ln.startswith("#")]


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    receipt = {
        "checked_on": CHECKED_ON,
        "retrieved_at": datetime.now(timezone.utc).isoformat(),
        "note": "Concise excerpts, URLs, retrieval dates and SHA-256 of cached HTML. Full pages are not dumped. Known blocked CCNY, Columbia, and NYU hosts were not re-probed.",
        "urls": [],
    }
    enrich_only = "--enrich-only" in sys.argv
    if not enrich_only:
        urls = read_urls(RAW / "batch10-fetch-urls.txt")
        for url in urls:
            record_fetch(receipt, url)
        (OUT / "fetch-receipt.json").write_text(json.dumps(receipt, indent=2, ensure_ascii=False) + "\n")
        failures = [item for item in receipt["urls"] if item.get("status") != 200]
        print(f"wrote {OUT / 'fetch-receipt.json'} ({len(receipt['urls'])} URLs, {len(failures)} non-200)", flush=True)
    enrich_urls = read_urls(RAW / "batch10-enrich-urls.txt")
    if enrich_urls:
        enrich = {
            "checked_on": CHECKED_ON,
            "retrieved_at": datetime.now(timezone.utc).isoformat(),
            "note": "Official profile or lab pages for existing profile-only records. Suggestions only; source records are not rewritten.",
            "urls": [],
        }
        for url in enrich_urls:
            record_fetch(enrich, url)
        (OUT / "enrich-fetch-receipt.json").write_text(json.dumps(enrich, indent=2, ensure_ascii=False) + "\n")
        enrich_failures = [item for item in enrich["urls"] if item.get("status") != 200]
        print(f"wrote {OUT / 'enrich-fetch-receipt.json'} ({len(enrich['urls'])} URLs, {len(enrich_failures)} non-200)", flush=True)
    if "--render-brooklyn" in sys.argv:
        rendered = {
            "checked_on": CHECKED_ON,
            "retrieved_at": datetime.now(timezone.utc).isoformat(),
            "note": "Brooklyn College faculty profile bodies were empty in static HTML. Each profile was rendered once with Playwright. Suggestions only.",
            "urls": [],
        }
        for url in enrich_urls:
            if "brooklyn.edu/faculty-staff/" in url:
                record_fetch(rendered, url, render=True, force=True)
        (OUT / "enrich-render-receipt.json").write_text(json.dumps(rendered, indent=2, ensure_ascii=False) + "\n")
        render_failures = [item for item in rendered["urls"] if item.get("status") != 200]
        print(f"wrote {OUT / 'enrich-render-receipt.json'} ({len(rendered['urls'])} URLs, {len(render_failures)} non-200)", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
