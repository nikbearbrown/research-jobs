#!/usr/bin/env python3
"""Validate New York batch 2: preservation, IDs, null unknowns, and partial status.

Run from the repo root:
    python3 scripts/validate_nyc_batch2.py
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
PILOT = {
    "cornell-tech-mor-naaman": {"member_count": 8, "pi_email": "mor.naaman@cornell.edu"},
    "nyu-computer-science-kenneth-perlin": {"member_count": 5, "pi_email": "perlin@cs.nyu.edu"},
    "nyu-computer-science-daniele-panozzo": {"member_count": 13, "pi_email": "panozzo@nyu.edu"},
    "columbia-computer-science-elias-bareinboim": {"member_count": 16, "pi_email": "eb@cs.columbia.edu"},
    "columbia-computer-science-brian-smith": {"member_count": 31, "pi_email": "brian@cs.columbia.edu"},
}
BATCH2_IDS = [
    "cornell-tech-thijs-roumen",
    "cornell-tech-angelique-taylor",
    "columbia-computer-science-zishen-wan",
    "nyu-tandon-julian-togelius",
    "nyu-tandon-chen-feng",
    "nyu-tandon-aziza-almanakly",
    "nyu-tandon-justin-bui",
    "nyu-tandon-yuki-miura",
    "nyu-tandon-chinmay-hegde",
    "nyu-tandon-justin-cappos",
    "nyu-tandon-liam-holt",
    "nyu-tandon-todd-hudson",
    "nyu-tandon-hao-su",
    "nyu-tandon-teresa-davoli",
    "nyu-tandon-constantine-kontokosta",
    "nyu-tandon-elza-erkip",
    "nyu-tandon-ryan-hartman",
    "nyu-tandon-rumi-chunara",
    "nyu-tandon-eugene-vinitsky",
    "rockefeller-university-gregory-alushin",
    "rockefeller-university-cori-bargmann",
    "rockefeller-university-paul-bieniasz",
    "rockefeller-university-kivanc-birsoy",
    "rockefeller-university-steve-bonilla",
    "rockefeller-university-sean-brady",
    "rockefeller-university-ali-brivanlou",
    "rockefeller-university-elizabeth-campbell",
]
REQUIRED = [
    "id", "kind", "lab_name", "pi_name", "pi_title", "pi_email",
    "accepting_grad_students", "lab_website", "location", "phone",
    "admin_name", "admin_email", "research_summary", "member_count",
    "member_breakdown", "members_page_url", "join_page_url", "join_notes",
    "profile_url", "notes",
]
BASELINE_LABS = 7071
BASELINE_BOSTON = 7003
BASELINE_WB = 68
EXPECTED_NYC = 32
EXPECTED_SOURCES = 673
EXPECTED_TARGETS = 783
EXPECTED_GENERATED = 7103


def fail(errors, msg):
    errors.append(msg)


def is_http_url(value: str) -> bool:
    parsed = urlparse(value)
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def source_counts():
    boston = wb = nyc = 0
    for path in (ROOT / "data" / "sources").glob("*.json"):
        n = len(json.loads(path.read_text())["labs"])
        if path.stem in NYC_SOURCES:
            nyc += n
        elif path.stem in WB_SOURCES:
            wb += n
        else:
            boston += n
    return boston, wb, nyc


def main() -> int:
    errors = []
    nyc_labs = []
    for stem in NYC_SOURCES:
        path = ROOT / "data" / "sources" / f"{stem}.json"
        if not path.exists():
            fail(errors, f"missing source {stem}")
            continue
        src = json.loads(path.read_text())
        if src.get("city") != "New York, NY":
            fail(errors, f"{stem}: city {src.get('city')!r}")
        if src.get("checked_on") not in {"2026-12-29", "2026-12-30"}:
            fail(errors, f"{stem}: checked_on {src.get('checked_on')!r}")
        for lab in src["labs"]:
            nyc_labs.append(lab)
            missing = [f for f in REQUIRED if f not in lab]
            if missing:
                fail(errors, f"{lab.get('id')}: missing {missing}")
            if lab.get("kind") != "research-lab":
                fail(errors, f"{lab.get('id')}: kind {lab.get('kind')!r}")
            if lab["id"] in PILOT or lab["id"] in BATCH2_IDS:
                if lab.get("accepting_grad_students") is not None:
                    fail(errors, f"{lab['id']}: accepting_grad_students should stay null")
            if not lab.get("notes"):
                fail(errors, f"{lab['id']}: notes empty")
            if lab.get("member_count") is None and lab.get("member_breakdown"):
                fail(errors, f"{lab['id']}: breakdown present without count")
            for field in ("lab_website", "members_page_url", "join_page_url", "profile_url"):
                value = lab.get(field)
                if value is not None and not is_http_url(value):
                    fail(errors, f"{lab['id']}: bad {field} {value!r}")
            if lab["id"] in PILOT:
                for key, value in PILOT[lab["id"]].items():
                    if lab.get(key) != value:
                        fail(errors, f"pilot lab {lab['id']} {key} changed")

    ids = [lab["id"] for lab in nyc_labs]
    if len(ids) < EXPECTED_NYC:
        fail(errors, f"NYC labs {len(ids)}, expected at least {EXPECTED_NYC}")
    if len(set(ids)) != len(ids):
        fail(errors, "duplicate NYC lab ids")
    missing_pilot = sorted(set(PILOT) - set(ids))
    if missing_pilot:
        fail(errors, f"pilot labs missing: {missing_pilot}")
    missing_batch = [i for i in BATCH2_IDS if i not in ids]
    if missing_batch:
        fail(errors, f"batch-2 labs missing: {missing_batch}")
    # Later New York batches add labs; this validator locks the first 32 records.

    all_ids = []
    for path in sorted((ROOT / "data" / "sources").glob("*.json")):
        src = json.loads(path.read_text())
        all_ids.extend(lab["id"] for lab in src["labs"])
    dupes = sorted({i for i in all_ids if all_ids.count(i) > 1})
    if dupes:
        fail(errors, f"duplicate ids: {dupes}")

    boston, wb, nyc = source_counts()
    if boston != BASELINE_BOSTON:
        fail(errors, f"Boston/Cambridge labs {boston}, expected {BASELINE_BOSTON}")
    if wb != BASELINE_WB:
        fail(errors, f"Washington-Baltimore labs {wb}, expected {BASELINE_WB}")
    if nyc < EXPECTED_NYC:
        fail(errors, f"NYC source labs {nyc}, expected at least {EXPECTED_NYC}")
    source_files = list((ROOT / "data" / "sources").glob("*.json"))
    if len(source_files) < EXPECTED_SOURCES:
        fail(errors, f"source files {len(source_files)}, expected at least {EXPECTED_SOURCES}")

    labs = json.loads((ROOT / "data" / "labs.json").read_text())
    if len(labs) < EXPECTED_GENERATED:
        fail(errors, f"labs.json {len(labs)}, expected at least {EXPECTED_GENERATED}")
    prior = [l for l in labs if not (
        l["id"].startswith("cornell-tech-")
        or l["id"].startswith("nyu-computer-science-")
        or l["id"].startswith("columbia-computer-science-")
        or l["id"].startswith("nyu-tandon-")
        or l["id"].startswith("rockefeller-university-")
        or l["id"].startswith("msk-research-labs-")
        or l["id"].startswith("mount-sinai-pharmacology-")
        or l["id"].startswith("weill-cornell-pathology-")
        or l["id"].startswith("columbia-biochemistry-")
        or l["id"].startswith("weill-cornell-neurosurgery-")
        or l["id"].startswith("columbia-neurology-")
        or l["id"].startswith("columbia-genetics-development-")
        or l["id"].startswith("icahn-oncological-sciences-")
        or l["id"].startswith("icahn-psychiatry-")
        or l["id"].startswith("icahn-medicine-")
        or l["id"].startswith("columbia-pathology-")
        or l["id"].startswith("weill-cornell-pediatrics-")
        or l["id"].startswith("hunter-physics-")
        or l["id"].startswith("hunter-computer-science-")
        or l["id"].startswith("csi-psychology-")
        or l["id"].startswith("fordham-psychology-")
        or l["id"].startswith("fordham-cis-")
        or l["id"].startswith("brooklyn-college-biology-")
        or l["id"].startswith("brooklyn-college-psychology-")
        or l["id"].startswith("brooklyn-college-health-nutrition-")
        or l["id"].startswith("brooklyn-college-physics-")
        or l["id"].startswith("lehman-speech-")
        or l["id"].startswith("queens-college-psychology-")
        or l["id"].startswith("st-johns-pharmacy-")
        or l["id"].startswith("st-johns-health-data-science-")
        or l["id"].startswith("einstein-developmental-molecular-biology-")
        or l["id"].startswith("hunter-psychology-")
        or l["id"].startswith("hunter-undergraduate-research-")
        or l["id"].startswith("john-jay-psychology-")
        or l["id"].startswith("nyu-psychology-")
        or l["id"].startswith("einstein-biochemistry-")
        or l["id"].startswith("hunter-chemistry-")
        or l["id"].startswith("weill-cornell-radiation-oncology-")
        or l["id"].startswith("icahn-regenerative-biology-")
        or l["id"].startswith("icahn-neuroscience-")
        or l["id"].startswith("einstein-molecular-pharmacology-")
        or l["id"].startswith("columbia-psychology-")
        or l["id"].startswith("columbia-biostatistics-")
        or l["id"].startswith("hunter-named-research-labs-")
        or l["id"].startswith("weill-cornell-physiology-")
        or l["id"].startswith("weill-cornell-surgery-")
        or l["id"].startswith("nyu-linguistics-")
        or l["id"].startswith("icahn-brain-body-")
        or l["id"].startswith("weill-cornell-dermatology-")
        or l["id"].startswith("einstein-systems-computational-biology-")
        or l["id"].startswith("columbia-hiccc-")
        or l["id"].startswith("baruch-psychology-")
        or l["id"].startswith("lehman-psychology-")
        or l["id"].startswith("weill-cornell-biochemistry-")
        or l["id"].startswith("hunter-biological-sciences-")
        or l["id"].startswith("queens-college-psychology-labs-")
        or l["id"].startswith("city-tech-research-labs-")
        or l["id"].startswith("weill-cornell-pharmacology-")
        or l["id"].startswith("weill-cornell-mriri-")
    )]
    if len(prior) != BASELINE_LABS:
        fail(errors, f"prior generated labs {len(prior)}, expected {BASELINE_LABS}")

    with open(ROOT / "data" / "targets.csv", newline="", encoding="utf-8") as fh:
        targets = list(csv.DictReader(fh))
    if len(targets) < EXPECTED_TARGETS:
        fail(errors, f"targets {len(targets)}, expected at least {EXPECTED_TARGETS}")
    nyc_targets = [t for t in targets if t["listed_in"] == "new-york-2026-12-29"]
    if len(nyc_targets) < 5:
        fail(errors, f"NYC targets {len(nyc_targets)}, expected at least 5")
    for row in nyc_targets:
        if row["status"] != "partial":
            fail(errors, f"target {row['id']} status {row['status']!r}")
    raw = (ROOT / "data" / "targets.csv").read_bytes()
    if b"\r\n" not in raw:
        fail(errors, "targets.csv lost CRLF line endings")

    with open(ROOT / "data" / "regions.csv", newline="", encoding="utf-8") as fh:
        regions = {r["region_id"]: r for r in csv.DictReader(fh)}
    ny = regions.get("new-york")
    if not ny or ny["status"] in {"complete", "done", "established"}:
        fail(errors, "New York region missing or marked complete")
    elif ny["owner"] != "gronk":
        fail(errors, f"New York owner {ny['owner']!r}")
    wb_region = regions.get("washington-baltimore")
    if not wb_region or wb_region["owner"] != "muse" or wb_region["status"] != "in-progress":
        fail(errors, "Washington-Baltimore region row was changed")
    la = regions.get("los-angeles")
    if not la or la["status"] != "unclaimed" or la.get("owner"):
        fail(errors, "Los Angeles region was claimed or changed")

    receipt = ROOT / "data" / "expansion" / "new-york" / "2026-12-29" / "batch2" / "fetch-receipt.json"
    if not receipt.exists():
        fail(errors, "batch2 fetch receipt missing")
    else:
        data = json.loads(receipt.read_text())
        if not data.get("urls"):
            fail(errors, "batch2 fetch receipt has no URLs")
        for item in data["urls"]:
            if item.get("sha256") is None and item.get("status") == 200:
                fail(errors, f"missing checksum for {item['url']}")

    if errors:
        print("FAILED")
        for err in errors:
            print(f"- {err}")
        return 1
    print("PASSED")
    print(f"NYC labs: {nyc}")
    print(f"batch-2 labs: {len(BATCH2_IDS)}")
    print(f"Boston/Cambridge labs preserved: {boston}")
    print(f"Washington-Baltimore labs preserved: {wb}")
    print(f"source files: {len(source_files)}")
    print(f"targets: {len(targets)}")
    print("duplicate IDs: 0")
    print("New York region is not marked complete")
    print("Los Angeles remains unclaimed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
