#!/usr/bin/env python3
"""Validate New York batch 7: preservation, IDs, null unknowns, and partial status.

Run from the repo root:
    python3 scripts/validate_nyc_batch7.py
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
BATCH7_COUNT = 150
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
PRIOR_NYC = 440
PRIOR_GENERATED = 7511
EXPECTED_NYC = 590
EXPECTED_SOURCES = 685
EXPECTED_TARGETS = 796
EXPECTED_GENERATED = 7661
NYC_PREFIXES = tuple(stem + "-" for stem in NYC_SOURCES)
HTTP_IDS = {
    "nyu-tandon-quanyan-zhu",
    "nyu-tandon-nathalie-pinkerton",
    "nyu-tandon-miguel-a-modestino",
}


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


def load_prior(path: Path):
    if not path.exists():
        return None
    data = json.loads(path.read_text())
    if isinstance(data, dict):
        return data
    return {row["id"]: row for row in data}


def main() -> int:
    errors = []
    nyc_labs = []
    prior = load_prior(Path("/tmp/nyc-batch7-prior-labs.json"))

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
            if not lab.get("notes"):
                fail(errors, f"{lab['id']}: notes empty")
            if lab.get("member_count") is None and lab.get("member_breakdown"):
                fail(errors, f"{lab['id']}: breakdown present without count")
            if lab.get("member_count") is not None and not lab.get("members_page_url"):
                fail(errors, f"{lab['id']}: count without members_page_url")
            for field in ("lab_website", "members_page_url", "join_page_url", "profile_url"):
                value = lab.get(field)
                if value is not None and not is_http_url(value):
                    fail(errors, f"{lab['id']}: bad {field} {value!r}")
            email = lab.get("pi_email")
            if email and email.lower().endswith("@gmail.com"):
                fail(errors, f"{lab['id']}: non-institutional email recorded")

    ids = [lab["id"] for lab in nyc_labs]
    if len(ids) < EXPECTED_NYC:
        fail(errors, f"NYC labs {len(ids)}, expected at least {EXPECTED_NYC}")
    if len(set(ids)) != len(ids):
        fail(errors, "duplicate NYC lab ids")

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
    generated_prior = [l for l in labs if not l["id"].startswith(NYC_PREFIXES)]
    if len(generated_prior) != BASELINE_LABS:
        fail(errors, f"prior generated labs {len(generated_prior)}, expected {BASELINE_LABS}")
    if prior:
        current = {l["id"]: l for l in labs}
        missing = [i for i in prior if i not in current]
        changed = [i for i in prior if i in current and current[i] != prior[i]]
        if missing:
            fail(errors, f"missing prior generated IDs: {missing[:8]}")
        if changed:
            fail(errors, f"changed prior generated records: {changed[:8]}")
        if len(prior) != PRIOR_GENERATED:
            fail(errors, f"prior snapshot {len(prior)}, expected {PRIOR_GENERATED}")
        new_ids = [i for i in current if i not in prior]
        if len(new_ids) < BATCH7_COUNT:
            fail(errors, f"new generated IDs {len(new_ids)}, expected at least {BATCH7_COUNT}")
        for lab_id in new_ids:
            lab = current[lab_id]
            if not lab.get("profile_url"):
                fail(errors, f"{lab_id}: new record missing profile_url")
            if not lab.get("notes") or "2026-12-29" not in lab.get("notes") and "2026-12-30" not in lab.get("notes"):
                fail(errors, f"{lab_id}: new record missing dated notes")
            if lab.get("member_count") is not None:
                fail(errors, f"{lab_id}: batch-7 member_count should stay null")
        for lab_id in HTTP_IDS:
            if lab_id not in prior or current.get(lab_id) != prior.get(lab_id):
                fail(errors, f"{lab_id}: batch-6 HTTP record was rewritten")
    else:
        fail(errors, "missing /tmp/nyc-batch7-prior-labs.json snapshot")

    counts = {
        "icahn-oncological-sciences": 26,
        "icahn-psychiatry": 41,
        "icahn-medicine": 63,
        "columbia-pathology": 11,
        "weill-cornell-pediatrics": 7,
        "mount-sinai-pharmacology": 16,
        "nyu-tandon": 90,
    }
    for stem, expected in counts.items():
        src = json.loads((ROOT / "data" / "sources" / f"{stem}.json").read_text())
        if len(src["labs"]) < expected:
            fail(errors, f"{stem} labs {len(src['labs'])}, expected at least {expected}")

    with open(ROOT / "data" / "targets.csv", newline="", encoding="utf-8") as fh:
        targets = list(csv.DictReader(fh))
    if len(targets) < EXPECTED_TARGETS:
        fail(errors, f"targets {len(targets)}, expected at least {EXPECTED_TARGETS}")
    nyc_targets = [t for t in targets if t["listed_in"] == "new-york-2026-12-29"]
    if len(nyc_targets) < 18:
        fail(errors, f"NYC targets {len(nyc_targets)}, expected at least 18")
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
    regions_raw = (ROOT / "data" / "regions.csv").read_bytes()
    if b"\r\n" not in regions_raw:
        fail(errors, "regions.csv lost CRLF line endings")

    receipt = ROOT / "data" / "expansion" / "new-york" / "2026-12-29" / "batch7" / "fetch-receipt.json"
    follow = ROOT / "data" / "expansion" / "new-york" / "2026-12-29" / "batch7" / "fetch-receipt-follow.json"
    depth = ROOT / "data" / "expansion" / "new-york" / "2026-12-29" / "batch7" / "fetch-receipt-depth.json"
    http = ROOT / "data" / "expansion" / "new-york" / "2026-12-29" / "batch7" / "http-profile-provenance.json"
    coverage = ROOT / "data" / "expansion" / "new-york" / "2026-12-29" / "batch7" / "coverage.md"
    if not receipt.exists():
        fail(errors, "batch7 fetch receipt missing")
    if not follow.exists():
        fail(errors, "batch7 follow receipt missing")
    if not depth.exists():
        fail(errors, "batch7 depth receipt missing")
    if not http.exists():
        fail(errors, "batch7 HTTP provenance receipt missing")
    else:
        data = json.loads(http.read_text())
        if data.get("records_reviewed") != 3:
            fail(errors, "HTTP provenance receipt does not cover 3 records")
        if data.get("applied_to_source_records"):
            fail(errors, "HTTP provenance review was applied to source records")
        if any(row.get("applied_to_source_record") for row in data.get("records", [])):
            fail(errors, "HTTP provenance review rewrote a source record")
    if not coverage.exists():
        fail(errors, "batch7 coverage missing")

    if errors:
        print("FAILED")
        for err in errors:
            print(f"- {err}")
        return 1
    new_labs = [lab for lab in nyc_labs if lab["id"] not in (prior or {})]
    print("PASSED")
    print(f"NYC labs: {nyc}")
    print(f"batch-7 labs: {BATCH7_COUNT}")
    print(f"batch-7 labs with email: {sum(1 for lab in new_labs if lab.get('pi_email'))}")
    print(f"batch-7 labs with lab website: {sum(1 for lab in new_labs if lab.get('lab_website'))}")
    print(f"batch-7 labs with members page: {sum(1 for lab in new_labs if lab.get('members_page_url'))}")
    print(f"batch-7 labs with join page or notes: {sum(1 for lab in new_labs if lab.get('join_page_url') or lab.get('join_notes'))}")
    print(f"batch-7 labs with size: {sum(1 for lab in new_labs if lab.get('member_count') is not None)}")
    print(f"Boston/Cambridge labs preserved: {boston}")
    print(f"Washington-Baltimore labs preserved: {wb}")
    print(f"source files: {len(source_files)}")
    print(f"targets: {len(targets)}")
    print("duplicate IDs: 0")
    print("prior 7,511 generated records unchanged")
    print("New York region is not marked complete")
    print("Los Angeles remains unclaimed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
