#!/usr/bin/env python3
"""Validate the New York five-lab pilot: IDs, source URLs, counts, and baseline preservation.

Run from the repo root:
    python3 scripts/validate_nyc_pilot.py
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
NYC_SOURCES = [
    "cornell-tech",
    "nyu-computer-science",
    "columbia-computer-science",
    "nyu-tandon",
    "rockefeller-university",
    "msk-research-labs",
    "mount-sinai-pharmacology",
    "weill-cornell-pathology",
    "columbia-biochemistry",
    "weill-cornell-neurosurgery",
    "columbia-neurology",
    "columbia-genetics-development",
    "icahn-oncological-sciences",
    "icahn-psychiatry",
    "icahn-medicine",
    "columbia-pathology",
    "weill-cornell-pediatrics",
    "hunter-physics",
    "hunter-computer-science",
    "csi-psychology",
    "fordham-psychology",
    "fordham-cis",
    "brooklyn-college-biology",
    "brooklyn-college-psychology",
    "brooklyn-college-health-nutrition",
    "brooklyn-college-physics",
    "lehman-speech",
    "queens-college-psychology",
    "st-johns-pharmacy",
    "st-johns-health-data-science",
    "einstein-developmental-molecular-biology",
    "hunter-psychology",
    "hunter-undergraduate-research",
    "john-jay-psychology",
    "nyu-psychology",
    "einstein-biochemistry",
    "hunter-chemistry",
    "weill-cornell-radiation-oncology",
    "icahn-regenerative-biology",
    "icahn-neuroscience",
    "einstein-molecular-pharmacology",
    "columbia-psychology",
    "columbia-biostatistics",
    "hunter-named-research-labs",
    "weill-cornell-physiology",
    "weill-cornell-surgery",
    "nyu-linguistics",
    "icahn-brain-body",
    "weill-cornell-dermatology",
    "einstein-systems-computational-biology",
    "columbia-hiccc",
    "baruch-psychology",
    "lehman-psychology",
    "weill-cornell-biochemistry",
    "hunter-biological-sciences",
    "queens-college-psychology-labs",
    "city-tech-research-labs",
    "weill-cornell-pharmacology",
    "weill-cornell-mriri",
]
WB_SOURCES = [
    "hhmi-janelia",
    "jhu-biomedical-engineering",
    "umd-college-park-computer-science",
]
EXPECTED_LABS = {
    "cornell-tech-mor-naaman": {
        "member_count": 8,
        "lab_website": "http://stech.nyc/",
        "members_page_url": "http://stech.nyc/",
        "pi_email": "mor.naaman@cornell.edu",
    },
    "nyu-computer-science-kenneth-perlin": {
        "member_count": 5,
        "lab_website": "https://frl.nyu.edu/",
        "members_page_url": "https://frl.nyu.edu/about/",
        "pi_email": "perlin@cs.nyu.edu",
    },
    "nyu-computer-science-daniele-panozzo": {
        "member_count": 13,
        "lab_website": "https://cims.nyu.edu/gcl/",
        "members_page_url": "https://cims.nyu.edu/gcl/people.html",
        "pi_email": "panozzo@nyu.edu",
    },
    "columbia-computer-science-elias-bareinboim": {
        "member_count": 16,
        "lab_website": "https://causalai.net/",
        "members_page_url": "https://causalai.net/",
        "pi_email": "eb@cs.columbia.edu",
    },
    "columbia-computer-science-brian-smith": {
        "member_count": 31,
        "lab_website": "https://ceal.cs.columbia.edu/",
        "members_page_url": "https://ceal.cs.columbia.edu/people",
        "pi_email": "brian@cs.columbia.edu",
    },
}
REQUIRED_LAB_FIELDS = [
    "id",
    "kind",
    "lab_name",
    "pi_name",
    "pi_title",
    "pi_email",
    "accepting_grad_students",
    "lab_website",
    "location",
    "phone",
    "admin_name",
    "admin_email",
    "research_summary",
    "member_count",
    "member_breakdown",
    "members_page_url",
    "join_page_url",
    "join_notes",
    "profile_url",
    "notes",
]
URL_FIELDS = [
    "lab_website",
    "members_page_url",
    "join_page_url",
    "profile_url",
]
BASELINE_LABS = 7071
BASELINE_BOSTON = 7003
BASELINE_WB = 68
BASELINE_SOURCES = 668
BASELINE_TARGETS = 778


def fail(errors: list[str], msg: str) -> None:
    errors.append(msg)


def load_source(stem: str) -> dict:
    path = ROOT / "data" / "sources" / f"{stem}.json"
    return json.loads(path.read_text())


def source_lab_count(exclude: set[str] | None = None) -> tuple[int, int, int]:
    exclude = exclude or set()
    boston = wb = nyc = 0
    for path in (ROOT / "data" / "sources").glob("*.json"):
        n = len(json.loads(path.read_text())["labs"])
        if path.stem in NYC_SOURCES:
            nyc += n
        elif path.stem in WB_SOURCES:
            wb += n
        elif path.stem not in exclude:
            boston += n
    return boston, wb, nyc


def is_http_url(value: str) -> bool:
    parsed = urlparse(value)
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def main() -> int:
    errors: list[str] = []
    nyc_labs = []
    seen_ids = []
    for stem in NYC_SOURCES:
        src = load_source(stem)
        if src.get("id") != stem:
            fail(errors, f"{stem}: source id mismatch {src.get('id')!r}")
        if src.get("checked_on") not in {"2026-12-29", "2026-12-30"}:
            fail(errors, f"{stem}: checked_on is {src.get('checked_on')!r}")
        if src.get("city") != "New York, NY":
            fail(errors, f"{stem}: city is {src.get('city')!r}")
        for url in src.get("listing_urls") or []:
            if not is_http_url(url):
                fail(errors, f"{stem}: bad listing URL {url!r}")
        for lab in src["labs"]:
            nyc_labs.append(lab)
            seen_ids.append(lab["id"])
            missing = [f for f in REQUIRED_LAB_FIELDS if f not in lab]
            if missing:
                fail(errors, f"{lab.get('id')}: missing fields {missing}")
            if lab.get("kind") != "research-lab":
                fail(errors, f"{lab['id']}: kind {lab.get('kind')!r}")
            if not str(lab["id"]).startswith(stem + "-"):
                fail(errors, f"{lab['id']}: id does not start with {stem}-")
            expected = EXPECTED_LABS.get(lab["id"])
            if not expected:
                # Later New York batches add labs; this pilot validator only
                # locks the original five records.
                continue
            for key, value in expected.items():
                if lab.get(key) != value:
                    fail(errors, f"{lab['id']}: {key} is {lab.get(key)!r}, expected {value!r}")
            if lab.get("accepting_grad_students") is not None:
                fail(errors, f"{lab['id']}: accepting_grad_students should be null")
            for field in URL_FIELDS:
                value = lab.get(field)
                if value is None:
                    continue
                if not is_http_url(value):
                    fail(errors, f"{lab['id']}: {field} is not an http(s) URL: {value!r}")
            if lab["id"] in EXPECTED_LABS and lab.get("member_count") is None:
                fail(errors, f"{lab['id']}: member_count is null")
            if not lab.get("notes"):
                fail(errors, f"{lab['id']}: notes empty")

    if len(nyc_labs) < 5:
        fail(errors, f"expected at least 5 NYC labs, found {len(nyc_labs)}")
    if len(set(seen_ids)) != len(seen_ids):
        fail(errors, f"duplicate NYC lab ids: {seen_ids}")
    missing_pilot = sorted(set(EXPECTED_LABS) - set(seen_ids))
    if missing_pilot:
        fail(errors, f"pilot lab ids missing: {missing_pilot}")

    all_ids = []
    for path in sorted((ROOT / "data" / "sources").glob("*.json")):
        src = json.loads(path.read_text())
        for lab in src["labs"]:
            all_ids.append(lab["id"])
    dupes = sorted({i for i in all_ids if all_ids.count(i) > 1})
    if dupes:
        fail(errors, f"duplicate ids across sources: {dupes}")

    boston, wb, nyc = source_lab_count()
    if boston != BASELINE_BOSTON:
        fail(errors, f"Boston/Cambridge source labs {boston}, expected {BASELINE_BOSTON}")
    if wb != BASELINE_WB:
        fail(errors, f"Washington-Baltimore source labs {wb}, expected {BASELINE_WB}")
    if nyc < 5:
        fail(errors, f"NYC source labs {nyc}, expected at least 5")
    source_files = list((ROOT / "data" / "sources").glob("*.json"))
    if len(source_files) < BASELINE_SOURCES + 3:
        fail(errors, f"source files {len(source_files)}, expected at least {BASELINE_SOURCES + 3}")

    labs_path = ROOT / "data" / "labs.json"
    if labs_path.exists():
        labs = json.loads(labs_path.read_text())
        if len(labs) < BASELINE_LABS + 5:
            fail(errors, f"labs.json {len(labs)}, expected at least {BASELINE_LABS + 5}")
        nyc_in_generated = [l for l in labs if l["id"] in EXPECTED_LABS]
        if len(nyc_in_generated) != 5:
            fail(errors, f"generated NYC labs {len(nyc_in_generated)}, expected 5")
        nyc_prefixes = (
            "cornell-tech-",
            "nyu-computer-science-",
            "columbia-computer-science-",
            "nyu-tandon-",
            "rockefeller-university-",
            "msk-research-labs-",
            "mount-sinai-pharmacology-",
            "weill-cornell-pathology-",
            "columbia-biochemistry-",
            "weill-cornell-neurosurgery-",
            "columbia-neurology-",
            "columbia-genetics-development-",
            "icahn-oncological-sciences-",
            "icahn-psychiatry-",
            "icahn-medicine-",
            "columbia-pathology-",
            "weill-cornell-pediatrics-",
            "hunter-physics-",
            "hunter-computer-science-",
            "csi-psychology-",
            "fordham-psychology-",
            "fordham-cis-",
            "brooklyn-college-biology-",
            "brooklyn-college-psychology-",
            "brooklyn-college-health-nutrition-",
            "brooklyn-college-physics-",
            "lehman-speech-",
            "queens-college-psychology-",
            "st-johns-pharmacy-",
            "st-johns-health-data-science-",
            "einstein-developmental-molecular-biology-",
            "hunter-psychology-",
            "hunter-undergraduate-research-",
            "john-jay-psychology-",
            "nyu-psychology-",
            "einstein-biochemistry-",
            "hunter-chemistry-",
            "weill-cornell-radiation-oncology-",
            "icahn-regenerative-biology-",
            "icahn-neuroscience-",
            "einstein-molecular-pharmacology-",
            "columbia-psychology-",
            "columbia-biostatistics-",
            "hunter-named-research-labs-",
            "weill-cornell-physiology-",
            "weill-cornell-surgery-",
            "nyu-linguistics-",
            "icahn-brain-body-",
            "weill-cornell-dermatology-",
            "einstein-systems-computational-biology-",
            "columbia-hiccc-",
            "baruch-psychology-",
            "lehman-psychology-",
            "weill-cornell-biochemistry-",
            "hunter-biological-sciences-",
            "queens-college-psychology-labs-",
            "city-tech-research-labs-",
            "weill-cornell-pharmacology-",
            "weill-cornell-mriri-",
        )
        prior = [l for l in labs if not l["id"].startswith(nyc_prefixes)]
        if len(prior) != BASELINE_LABS:
            fail(errors, f"prior generated labs {len(prior)}, expected {BASELINE_LABS}")

    with open(ROOT / "data" / "targets.csv", newline="", encoding="utf-8") as fh:
        targets = list(csv.DictReader(fh))
    if len(targets) < BASELINE_TARGETS + 3:
        fail(errors, f"targets {len(targets)}, expected at least {BASELINE_TARGETS + 3}")
    nyc_targets = [t for t in targets if t["listed_in"] == "new-york-2026-12-29"]
    if len(nyc_targets) < 3:
        fail(errors, f"NYC targets {len(nyc_targets)}, expected at least 3")
    for row in nyc_targets:
        if row["status"] != "partial":
            fail(errors, f"target {row['id']} status {row['status']!r}, expected partial")
        if row["id"] not in NYC_SOURCES and row["id"] not in {"cuny-asrc", "ccny-research-labs"}:
            fail(errors, f"unexpected NYC target id {row['id']}")
        if not is_http_url(row["start_url"]):
            fail(errors, f"target {row['id']} bad start_url")
    wb_targets = [t for t in targets if t["listed_in"] == "washington-baltimore-2026-12-29"]
    if len(wb_targets) != 113:
        fail(errors, f"Washington-Baltimore targets {len(wb_targets)}, expected 113")

    with open(ROOT / "data" / "regions.csv", newline="", encoding="utf-8") as fh:
        regions = {r["region_id"]: r for r in csv.DictReader(fh)}
    ny = regions.get("new-york")
    if not ny:
        fail(errors, "new-york region row missing")
    else:
        if ny["status"] in {"complete", "done", "established"}:
            fail(errors, f"New York region marked {ny['status']!r}; must stay partial/in-progress")
        if ny["status"] not in {"claimed", "in-progress", "partial"}:
            fail(errors, f"New York status {ny['status']!r}")
        if ny["owner"] != "gronk":
            fail(errors, f"New York owner {ny['owner']!r}")
    wb_region = regions.get("washington-baltimore")
    if not wb_region or wb_region["status"] != "in-progress" or wb_region["owner"] != "muse":
        fail(errors, "Washington-Baltimore region row was changed")

    fetch_receipt = ROOT / "data" / "expansion" / "new-york" / "2026-12-29" / "fetch-receipt.json"
    if fetch_receipt.exists():
        receipt = json.loads(fetch_receipt.read_text())
        fetched = {item["url"] for item in receipt.get("urls", [])}
        needed = {
            "http://stech.nyc/",
            "https://frl.nyu.edu/about/",
            "https://cims.nyu.edu/gcl/people.html",
            "https://causalai.net/",
            "https://ceal.cs.columbia.edu/people",
        }
        missing_urls = sorted(needed - fetched)
        if missing_urls:
            fail(errors, f"fetch receipt missing URLs: {missing_urls}")
        for item in receipt.get("urls", []):
            if item.get("status") and int(item["status"]) >= 400:
                fail(errors, f"fetched URL failed: {item['url']} {item['status']}")

    evidence_dir = ROOT / "data" / "expansion" / "new-york" / "2026-12-29" / "evidence"
    if not evidence_dir.exists() or not any(evidence_dir.iterdir()):
        fail(errors, "evidence directory missing or empty")

    if errors:
        print("FAILED")
        for err in errors:
            print(f"- {err}")
        return 1
    print("PASSED")
    print(f"NYC labs: {nyc} (pilot five preserved)")
    print(f"Boston/Cambridge labs preserved: {boston}")
    print(f"Washington-Baltimore labs preserved: {wb}")
    print(f"source files: {len(source_files)}")
    print(f"targets: {len(targets)}")
    print("duplicate IDs: 0")
    print("New York region is not marked complete")
    return 0


if __name__ == "__main__":
    sys.exit(main())
