#!/usr/bin/env python3
"""Fetch official pages used for New York batch 5 and write concise evidence.

Uses scripts/fetch.py (cache, robots.txt, 1s/host, Playwright fallback).
Does not invent lab fields.

Run from the repo root:
    python3 scripts/collect_nyc_batch5.py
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

OUT = ROOT / "data" / "expansion" / "new-york" / "2026-12-29" / "batch5"
RAW = ROOT / "data" / "raw" / "new-york"
CHECKED_ON = "2026-12-29"
MSK_LISTING = "https://www.mskcc.org/research-areas/labs"
WEILL_LISTING = "https://pathology.weill.cornell.edu/research/research-laboratories"
SINAI_LISTING = "https://icahn.mssm.edu/about/departments/pharmacological-sciences/laboratories"
COLUMBIA_LISTING = "https://www.biochem.cuimc.columbia.edu/research-labs"

COLUMBIA_REMAINING = [
    "https://www.biochem.cuimc.columbia.edu/research/research-labs/axel-lab",
    "https://www.biochem.cuimc.columbia.edu/research/research-labs/fitzpatrick-lab",
    "https://www.biochem.cuimc.columbia.edu/research/research-labs/frank-lab",
    "https://www.biochem.cuimc.columbia.edu/research/research-labs/glasgow-lab",
    "https://www.biochem.cuimc.columbia.edu/research/research-labs/hobert-lab",
    "https://www.biochem.cuimc.columbia.edu/research/research-labs/landweber-lab",
    "https://www.biochem.cuimc.columbia.edu/research/research-labs/lomvardas-lab",
    "https://www.biochem.cuimc.columbia.edu/research/research-labs/maniatis-lab",
    "https://www.biochem.cuimc.columbia.edu/research/research-labs/mann-lab",
    "https://www.biochem.cuimc.columbia.edu/research/research-labs/palmer-lab",
    "https://www.biochem.cuimc.columbia.edu/research/research-labs/shapiro-lab",
    "https://www.biochem.cuimc.columbia.edu/research/research-labs/sims-lab",
    "https://www.biochem.cuimc.columbia.edu/research/research-labs/sobolevsky-lab",
    "https://www.biochem.cuimc.columbia.edu/research/research-labs/sternberg-lab",
    "https://www.biochem.cuimc.columbia.edu/research/research-labs/tavazoie-lab",
    "https://www.biochem.cuimc.columbia.edu/research/research-labs/zhang-lab",
    "https://www.biochem.cuimc.columbia.edu/research/research-labs/zuker-lab",
    "https://www.biochem.cuimc.columbia.edu/research/research-labs/al-hashimi-lab",
    "https://www.biochem.cuimc.columbia.edu/research/research-labs/steckelberg-lab",
]
SINAI_REMAINING = [
    "http://www.protdnarna.org/",
    "http://www.filizolalab.org/",
    "https://www.iyengarlab.org",
    "http://labs.icahn.mssm.edu/maayanlab/",
    "https://sobielab.com",
    "https://www.xuelab.org/",
    "http://mmzhougroup.org",
]
WEILL_REMAINING = [
    "https://pathology.weill.cornell.edu/research/research-labs/laboratory-lymphomagenesis-and-humanized-mouse-models",
    "https://pathology.weill.cornell.edu/research/research-labs/laboratory-epigenetics-and-immunity",
    "https://pathology.weill.cornell.edu/research/research-labs/regulatory-noncoding-rna",
    "https://pathology.weill.cornell.edu/research/research-labs/metabolic-alterations-prostate-tumorigenesis",
    "https://pathology.weill.cornell.edu/research/research-labs/computational-and-systems-pathology",
    "https://pathology.weill.cornell.edu/research/research-labs/proteolytic-degradation-immuno-oncology",
    "https://pathology.weill.cornell.edu/research/research-labs/inflammatory-and-metabolic-pathways-cancer",
    "https://pathology.weill.cornell.edu/research/research-labs/laboratory-neoplastic-hematopoiesis",
    "https://pathology.weill.cornell.edu/research/research-labs/laboratory-stem-cell-aging-and-cancer",
    "https://pathology.weill.cornell.edu/research/research-labs/oncogenic-transcription-factors-prostate-cancer",
    "https://pathology.weill.cornell.edu/research/research-labs/laboratory-molecular-and-translational-vascular-research",
    "https://pathology.weill.cornell.edu/research/research-labs/laboratory-epigenetics-and-genomic-integrity",
    "https://pathology.weill.cornell.edu/research/research-labs/proteolytic-oncogenesis",
]


def excerpt(text: str, n: int = 400) -> str:
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    blob = " | ".join(lines[:12])
    return blob[:n]


def record_fetch(receipt: dict, url: str) -> None:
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


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    RAW.mkdir(parents=True, exist_ok=True)
    receipt = {
        "checked_on": CHECKED_ON,
        "retrieved_at": datetime.now(timezone.utc).isoformat(),
        "note": "Concise excerpts, URLs, retrieval dates and SHA-256 of cached HTML. Full pages are not dumped.",
        "urls": [],
    }

    msk_urls = [MSK_LISTING] + [f"{MSK_LISTING}?page={n}" for n in range(8, 19)]
    (RAW / "batch5-msk-listing-urls.txt").write_text("\n".join(msk_urls) + "\n")
    for url in msk_urls:
        record_fetch(receipt, url)

    directory_urls = [WEILL_LISTING, SINAI_LISTING, COLUMBIA_LISTING]
    (RAW / "batch5-directory-urls.txt").write_text("\n".join(directory_urls) + "\n")
    for url in directory_urls:
        record_fetch(receipt, url)

    follow_urls = WEILL_REMAINING + COLUMBIA_REMAINING + SINAI_REMAINING
    (RAW / "batch5-followup-urls.txt").write_text("\n".join(follow_urls) + "\n")
    for url in follow_urls:
        record_fetch(receipt, url)

    (OUT / "fetch-receipt.json").write_text(json.dumps(receipt, indent=2, ensure_ascii=False) + "\n")
    failures = [item for item in receipt["urls"] if item.get("status") != 200]
    print(f"wrote {OUT / 'fetch-receipt.json'} ({len(receipt['urls'])} URLs, {len(failures)} non-200)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
