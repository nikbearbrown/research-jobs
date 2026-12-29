#!/usr/bin/env python3
"""Write a supplemental batch-6 fetch receipt from the page cache.

The first collector receipt covers the initial directory and follow-up URLs.
Later directory, Columbia lab-page, people-page, and audit fetches are
recorded here from cache metadata. Pages are not refetched.

Run from the repo root:
    python3 scripts/receipt_nyc_batch6.py
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "expansion" / "new-york" / "2026-12-29" / "batch6" / "fetch-receipt-supplement.json"
LISTS = [
    ROOT / "data" / "raw" / "new-york" / "batch6-directory-urls.txt",
    ROOT / "data" / "raw" / "new-york" / "batch6-columbia-labpages.txt",
    ROOT / "data" / "raw" / "new-york" / "batch6-people-urls.txt",
    ROOT / "data" / "raw" / "new-york" / "batch6-audit-urls.txt",
]


def excerpt(text: str, n: int = 400) -> str:
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    return " | ".join(lines[:12])[:n]


def find_cache(url: str):
    for meta_path in (ROOT / "cache").rglob("*.meta.json"):
        try:
            data = json.loads(meta_path.read_text())
        except (OSError, json.JSONDecodeError):
            continue
        cached = data.get("url") or ""
        final = data.get("final_url") or ""
        if cached.rstrip("/") == url.rstrip("/") or final.rstrip("/") == url.rstrip("/"):
            html_path = Path(str(meta_path).replace(".meta.json", ".html"))
            raw = html_path.read_bytes() if html_path.exists() else b""
            return data, raw
    return None, b""


def main() -> int:
    urls = []
    seen = set()
    for path in LISTS:
        for line in path.read_text().splitlines():
            url = line.strip()
            if url and url not in seen:
                seen.add(url)
                urls.append(url)
    records = []
    for url in urls:
        data, raw = find_cache(url)
        if not data:
            records.append({
                "url": url,
                "status": None,
                "sha256": None,
                "excerpt": None,
                "note": "No cache entry found.",
            })
            continue
        text = ""
        if raw:
            text = BeautifulSoup(raw.decode("utf-8", errors="replace"), "lxml").get_text("\n", strip=True)
        status = data.get("status")
        records.append({
            "url": url,
            "final_url": data.get("final_url"),
            "status": status,
            "method": data.get("method"),
            "sha256": hashlib.sha256(raw).hexdigest() if raw else None,
            "excerpt": excerpt(text) if text else None,
            "error": data.get("error"),
        })
    receipt = {
        "checked_on": "2026-12-29",
        "note": "Supplemental cache receipt for batch-6 directory, Columbia lab-page, people-page, and audit fetches.",
        "urls": records,
    }
    OUT.write_text(json.dumps(receipt, indent=2, ensure_ascii=False) + "\n")
    non200 = [row for row in records if row.get("status") != 200]
    print(f"supplement urls {len(records)}; non-200 or missing {len(non200)}")
    for row in non200:
        print(row["url"], row.get("status"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
