#!/usr/bin/env python3
"""Fetch batch-7 follow-up lab pages and write a concise receipt.

Run from the repo root:
    python3 scripts/collect_nyc_batch7_follow.py
"""
from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import collect_nyc_batch7 as collector  # noqa: E402

OUT = ROOT / "data" / "expansion" / "new-york" / "2026-12-29" / "batch7"
RAW = ROOT / "data" / "raw" / "new-york"


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    receipt = {
        "checked_on": "2026-12-29",
        "retrieved_at": datetime.now(timezone.utc).isoformat(),
        "note": "Follow-up fetch of official lab pages and additional directory URLs. Concise excerpts only.",
        "urls": [],
    }
    urls = collector.read_urls(RAW / "batch7-follow-urls.txt")
    for url in urls:
        collector.record_fetch(receipt, url)
    (OUT / "fetch-receipt-follow.json").write_text(json.dumps(receipt, indent=2, ensure_ascii=False) + "\n")
    fails = [item for item in receipt["urls"] if item.get("status") != 200]
    print(f"wrote follow receipt {len(receipt['urls'])} urls, {len(fails)} non-200", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
