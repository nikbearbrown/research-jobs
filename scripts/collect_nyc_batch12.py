#!/usr/bin/env python3
"""Fetch official pages used for New York batch 12 and write concise evidence.

Uses scripts/fetch.py (cache, robots.txt, 1s/host, Playwright fallback).
Does not invent lab fields. Known blocked hosts are not fetched here.

Run from the repo root:
    python3 scripts/collect_nyc_batch12.py
    python3 scripts/collect_nyc_batch12.py --follow
    python3 scripts/collect_nyc_batch12.py --enrich-only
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

OUT = ROOT / "data" / "expansion" / "new-york" / "2026-12-29" / "batch12"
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


def write_receipt(name: str, note: str, urls: list[str], render: bool = False) -> None:
    receipt = {
        "checked_on": CHECKED_ON,
        "retrieved_at": datetime.now(timezone.utc).isoformat(),
        "note": note,
        "urls": [],
    }
    for url in urls:
        record_fetch(receipt, url, render=render)
    path = OUT / name
    path.write_text(json.dumps(receipt, indent=2, ensure_ascii=False) + "\n")
    failures = [item for item in receipt["urls"] if item.get("status") != 200]
    print(f"wrote {path} ({len(receipt['urls'])} URLs, {len(failures)} non-200)", flush=True)


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    if "--wb-audit" in sys.argv:
        write_receipt(
            "wb-audit-fetch-receipt.json",
            "Existing Washington-Baltimore baseline pages re-read for organization identity, freshness, roster counts, or join routes. Suggestions only; source records are not rewritten. Previously blocked UMD hosts were not re-probed.",
            read_urls(RAW / "batch12-wb-audit-urls.txt"),
        )
        return 0
    if "--follow" in sys.argv:
        write_receipt(
            "follow-fetch-receipt.json",
            "Linked official lab or faculty pages followed from listings already read. Known blocked hosts were not fetched.",
            read_urls(RAW / "batch12-follow-urls.txt"),
        )
        return 0
    write_receipt(
        "fetch-receipt.json",
        "Concise excerpts, URLs, retrieval dates and SHA-256 of cached HTML. Full pages are not dumped. Known blocked CCNY, Barnard, Columbia biology, Columbia engineering, and NYU chemistry and physics hosts were not re-probed. The Icahn neuroscience laboratories listing and Einstein molecular pharmacology listings were read from cache.",
        read_urls(RAW / "batch12-fetch-urls.txt"),
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
