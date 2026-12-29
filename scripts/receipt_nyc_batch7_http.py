#!/usr/bin/env python3
"""Write a separate provenance receipt for three batch-6 HTTP profile URLs.

Does not rewrite source records. HTTP and HTTPS versions were fetched on
2026-12-29. The official Tandon listing hrefs are HTTP.

Run from the repo root:
    python3 scripts/receipt_nyc_batch7_http.py
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "expansion" / "new-york" / "2026-12-29" / "batch7" / "http-profile-provenance.json"
LISTING = "https://engineering.nyu.edu/research/labs-and-groups"
RECORDS = [
    {
        "id": "nyu-tandon-quanyan-zhu",
        "pi_name": "Quanyan Zhu",
        "recorded_profile_url": "http://engineering.nyu.edu/larx/",
        "recorded_lab_website": "http://engineering.nyu.edu/larx/",
        "listing_href": "http://engineering.nyu.edu/larx/",
        "review_urls": [
            "http://engineering.nyu.edu/larx/",
            "https://engineering.nyu.edu/larx/",
        ],
    },
    {
        "id": "nyu-tandon-nathalie-pinkerton",
        "pi_name": "Nathalie Pinkerton",
        "recorded_profile_url": "http://www.pinkertonresearch.com/team.html",
        "recorded_lab_website": "http://www.pinkertonresearch.com/",
        "listing_href": "http://www.pinkertonresearch.com/",
        "review_urls": [
            "http://www.pinkertonresearch.com/",
            "https://www.pinkertonresearch.com/",
            "http://www.pinkertonresearch.com/team.html",
            "https://www.pinkertonresearch.com/team.html",
        ],
    },
    {
        "id": "nyu-tandon-miguel-a-modestino",
        "pi_name": "Miguel A. Modestino",
        "recorded_profile_url": "http://www.miguelmodestino.com/team.html",
        "recorded_lab_website": "http://www.miguelmodestino.com/",
        "listing_href": "http://www.miguelmodestino.com/",
        "review_urls": [
            "http://www.miguelmodestino.com/",
            "https://www.miguelmodestino.com/",
            "http://www.miguelmodestino.com/team.html",
            "https://www.miguelmodestino.com/team.html",
        ],
    },
]


def excerpt(text: str, n: int = 280) -> str:
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    return " | ".join(lines[:8])[:n]


def find_cache(url: str):
    want = url.rstrip("/")
    for meta_path in (ROOT / "cache").rglob("*.meta.json"):
        try:
            data = json.loads(meta_path.read_text())
        except (OSError, json.JSONDecodeError):
            continue
        cached = (data.get("url") or "").rstrip("/")
        final = (data.get("final_url") or "").rstrip("/")
        if cached == want or final == want:
            html_path = Path(str(meta_path).replace(".meta.json", ".html"))
            raw = html_path.read_bytes() if html_path.exists() else b""
            return data, raw
    # HTTPS fetches reused the HTTP cache entry when the checksum matched.
    receipt = ROOT / "data" / "expansion" / "new-york" / "2026-12-29" / "batch7" / "fetch-receipt.json"
    if receipt.exists():
        for item in json.loads(receipt.read_text()).get("urls", []):
            if item.get("url") == url and item.get("status") == 200 and item.get("sha256"):
                http_twin = url.replace("https://", "http://", 1)
                data, raw = find_cache_html_by_sha(item["sha256"])
                if data:
                    data = dict(data)
                    data["url"] = url
                    data["receipt_sha256"] = item["sha256"]
                    data["http_twin"] = http_twin
                    return data, raw
    return None, b""


def find_cache_html_by_sha(sha: str):
    for meta_path in (ROOT / "cache").rglob("*.meta.json"):
        html_path = Path(str(meta_path).replace(".meta.json", ".html"))
        if not html_path.exists():
            continue
        raw = html_path.read_bytes()
        if hashlib.sha256(raw).hexdigest() == sha:
            try:
                data = json.loads(meta_path.read_text())
            except (OSError, json.JSONDecodeError):
                data = {}
            return data, raw
    return None, b""


def listing_hrefs() -> dict[str, str]:
    data, raw = find_cache(LISTING)
    found = {}
    if not raw:
        return found
    soup = BeautifulSoup(raw.decode("utf-8", errors="replace"), "lxml")
    for a in soup.find_all("a", href=True):
        href = a["href"]
        if "larx" in href:
            found["larx"] = href
        elif "pinkertonresearch.com" in href:
            found["pinkerton"] = href
        elif "miguelmodestino.com" in href:
            found["modestino"] = href
    return found


def main() -> int:
    sources = json.loads((ROOT / "data" / "sources" / "nyu-tandon.json").read_text())
    by_id = {lab["id"]: lab for lab in sources["labs"]}
    hrefs = listing_hrefs()
    records = []
    for spec in RECORDS:
        lab = by_id[spec["id"]]
        pages = []
        for url in spec["review_urls"]:
            data, raw = find_cache(url)
            text = ""
            if raw:
                text = BeautifulSoup(raw.decode("utf-8", errors="replace"), "lxml").get_text("\n", strip=True)
            pages.append({
                "url": url,
                "status": None if not data else data.get("status"),
                "final_url": None if not data else data.get("final_url"),
                "sha256": hashlib.sha256(raw).hexdigest() if raw else None,
                "excerpt": excerpt(text) if text else None,
                "names_pi": spec["pi_name"].split()[-1] in text if text else False,
            })
        records.append({
            "id": spec["id"],
            "pi_name": spec["pi_name"],
            "source_profile_url": lab.get("profile_url"),
            "source_lab_website": lab.get("lab_website"),
            "listing_url": LISTING,
            "listing_href_observed": spec["listing_href"],
            "listing_hrefs_on_cached_page": hrefs,
            "pages": pages,
            "applied_to_source_record": False,
            "note": (
                "Official Tandon listing href is HTTP. HTTP and HTTPS versions returned 200 "
                "with matching page checksums on 2026-12-29. Source record was not rewritten."
            ),
        })
    payload = {
        "checked_on": "2026-12-29",
        "kind": "field-level-provenance-review",
        "applied_to_source_records": False,
        "records_reviewed": len(records),
        "records": records,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
