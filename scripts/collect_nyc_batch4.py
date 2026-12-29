#!/usr/bin/env python3
"""Fetch official pages used for New York batch 4 and write concise evidence.

Uses scripts/fetch.py (cache, robots.txt, 1s/host, Playwright fallback).
Does not invent lab fields.

Run from the repo root:
    python3 scripts/collect_nyc_batch4.py
"""
from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urljoin

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from fetch import fetch, html_to_text  # noqa: E402

OUT = ROOT / "data" / "expansion" / "new-york" / "2026-12-29" / "batch4"
RAW = ROOT / "data" / "raw" / "new-york"
CHECKED_ON = "2026-12-29"
ROCK_LISTING = "https://www.rockefeller.edu/our-scientists/heads-of-laboratories/"
MSK_LISTING = "https://www.mskcc.org/research-areas/labs"
WEILL_LISTING = "https://pathology.weill.cornell.edu/research/research-laboratories"
SINAI_LISTING = "https://icahn.mssm.edu/about/departments/pharmacological-sciences/laboratories"
COLUMBIA_LISTING = "https://www.biochem.cuimc.columbia.edu/research-labs"

# Already recorded Rockefeller heads, plus Hudspeth who is not recorded.
RECORDED_ROCK_SLUGS = {
    "1154-gregory-m-alushin",
    "958-cori-bargmann",
    "956-paul-bieniasz",
    "1120-kivanc-birsoy",
    "12052-steve-l-bonilla",
    "965-sean-f-brady",
    "868-ali-h-brivanlou",
    "12379-elizabeth-campbell",
    "8704-junyue-cao",
    "902-brian-t-chait",
    "1103-jue-chen",
    "940-joel-e-cohen",
    "1112-paul-cohen",
    "934-barry-s-coller",
    "947-frederick-r-cross",
    "952-robert-b-darnell",
    "959-seth-a-darst",
    "871-titia-de-lange",
    "1160-vincent-a-fischetti",
    "12573-avi-i-flamholz",
    "974-winrich-freiwald",
    "1163-jeffrey-m-friedman",
    "1166-elaine-fuchs",
    "1169-hironori-funabiki",
    "1172-charles-d-gilbert",
    "1180-mary-e-hatten",
    "1181-nathaniel-heintz",
    "1186-a-james-hudspeth",
    "1159-erich-d-jarvis",
    "1187-tarun-kapoor",
}


def excerpt(text: str, n: int = 400) -> str:
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    blob = " | ".join(lines[:12])
    return blob[:n]


def record_fetch(receipt: dict, url: str) -> dict:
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
    return {"item": item, "html": html, "text": text, "status": status}


def remaining_rockefeller_urls(html: str) -> list[str]:
    soup = BeautifulSoup(html, "lxml")
    urls = []
    seen = set()
    for a in soup.select("a.ru-expandable-grid__link-overlay"):
        href = urljoin(ROCK_LISTING, a.get("href") or "")
        slug = href.rstrip("/").split("/")[-1]
        if slug in RECORDED_ROCK_SLUGS or href in seen:
            continue
        seen.add(href)
        urls.append(href)
    return urls


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    RAW.mkdir(parents=True, exist_ok=True)
    receipt = {
        "checked_on": CHECKED_ON,
        "retrieved_at": datetime.now(timezone.utc).isoformat(),
        "note": "Concise excerpts, URLs, retrieval dates and SHA-256 of cached HTML. Full pages are not dumped.",
        "urls": [],
    }

    rock = record_fetch(receipt, ROCK_LISTING)
    rock_urls = remaining_rockefeller_urls(rock["html"]) if rock["html"] else []
    (RAW / "batch4-rockefeller-profiles.txt").write_text("\n".join(rock_urls) + "\n")
    for url in rock_urls:
        record_fetch(receipt, url)

    msk_urls = [MSK_LISTING] + [f"{MSK_LISTING}?page={n}" for n in range(1, 8)]
    (RAW / "batch4-msk-listing-urls.txt").write_text("\n".join(msk_urls) + "\n")
    for url in msk_urls:
        record_fetch(receipt, url)

    directory_urls = [WEILL_LISTING, SINAI_LISTING, COLUMBIA_LISTING]
    (RAW / "batch4-directory-urls.txt").write_text("\n".join(directory_urls) + "\n")
    for url in directory_urls:
        record_fetch(receipt, url)

    (OUT / "fetch-receipt.json").write_text(json.dumps(receipt, indent=2, ensure_ascii=False) + "\n")
    failures = [item for item in receipt["urls"] if item.get("status") != 200]
    print(f"wrote {OUT / 'fetch-receipt.json'} ({len(receipt['urls'])} URLs, {len(failures)} non-200)")
    print(f"remaining Rockefeller profile URLs: {len(rock_urls)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
