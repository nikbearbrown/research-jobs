#!/usr/bin/env python3
"""Validate New York batch 11: preservation, IDs, null unknowns, and partial status.

Run from the repo root:
    python3 scripts/validate_nyc_batch11.py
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
BATCH11_COUNT = 67
REQUIRED = [
    "id", "kind", "lab_name", "pi_name", "pi_title", "pi_email",
    "accepting_grad_students", "lab_website", "location", "phone",
    "admin_name", "admin_email", "research_summary", "member_count",
    "member_breakdown", "members_page_url", "join_page_url", "join_notes",
    "profile_url", "notes",
]
BASELINE_BOSTON = 7003
BASELINE_WB = 68
PRIOR_NYC = 751
PRIOR_GENERATED = 7822
NYC_PREFIXES = tuple(stem + "-" for stem in NYC_SOURCES)
BATCH11_SOURCES = {
    "nyu-psychology": 32,
    "einstein-biochemistry": 11,
    "hunter-chemistry": 3,
    "weill-cornell-radiation-oncology": 8,
    "icahn-regenerative-biology": 13,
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
    prior = load_prior(Path("/tmp/nyc-batch11-prior-labs.json"))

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
    if len(ids) < PRIOR_NYC + BATCH11_COUNT:
        fail(errors, f"NYC labs {len(ids)}, expected at least {PRIOR_NYC + BATCH11_COUNT}")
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
    if nyc < PRIOR_NYC + BATCH11_COUNT:
        fail(errors, f"NYC source labs {nyc}, expected at least {PRIOR_NYC + BATCH11_COUNT}")

    labs = json.loads((ROOT / "data" / "labs.json").read_text())
    if len(labs) < PRIOR_GENERATED + BATCH11_COUNT:
        fail(errors, f"labs.json {len(labs)}, expected at least {PRIOR_GENERATED + BATCH11_COUNT}")
    generated_prior = [l for l in labs if not l["id"].startswith(NYC_PREFIXES)]
    if len(generated_prior) != BASELINE_BOSTON + BASELINE_WB:
        fail(errors, f"prior generated labs {len(generated_prior)}, expected {BASELINE_BOSTON + BASELINE_WB}")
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
        if len(new_ids) < BATCH11_COUNT:
            fail(errors, f"new generated IDs {len(new_ids)}, expected at least {BATCH11_COUNT}")
        for lab_id in [i for i in new_ids if any(i.startswith(stem + "-") for stem in BATCH11_SOURCES)]:
            lab = current[lab_id]
            if not lab.get("profile_url"):
                fail(errors, f"{lab_id}: new record missing profile_url")
            if not lab.get("notes") or "2026-12-30" not in lab.get("notes"):
                fail(errors, f"{lab_id}: new record missing dated notes")
            if lab.get("member_count") is not None:
                fail(errors, f"{lab_id}: batch-11 member_count should stay null")
            if lab.get("accepting_grad_students") is not None:
                fail(errors, f"{lab_id}: accepting_grad_students should stay null")
    else:
        fail(errors, "missing /tmp/nyc-batch11-prior-labs.json snapshot")

    for stem, expected in BATCH11_SOURCES.items():
        src = json.loads((ROOT / "data" / "sources" / f"{stem}.json").read_text())
        if len(src["labs"]) != expected:
            fail(errors, f"{stem} labs {len(src['labs'])}, expected {expected}")

    with open(ROOT / "data" / "targets.csv", newline="", encoding="utf-8") as fh:
        targets = list(csv.DictReader(fh))
    nyc_targets = [t for t in targets if t["listed_in"] == "new-york-2026-12-29"]
    if len(nyc_targets) < 41:
        fail(errors, f"NYC targets {len(nyc_targets)}, expected at least 41")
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

    coverage = ROOT / "data" / "expansion" / "new-york" / "2026-12-29" / "batch11" / "coverage.md"
    if not coverage.exists():
        fail(errors, "batch11 coverage missing")
    receipt = ROOT / "data" / "expansion" / "new-york" / "2026-12-29" / "batch11" / "fetch-receipt.json"
    if not receipt.exists():
        fail(errors, "batch11 fetch receipt missing")
    enrich = ROOT / "data" / "expansion" / "new-york" / "2026-12-29" / "batch11" / "enrichment-receipt.json"
    if not enrich.exists():
        fail(errors, "batch11 enrichment receipt missing")
    else:
        payload = json.loads(enrich.read_text())
        if payload.get("audited") != 20 or payload.get("baseline_generated_records_unchanged") is not True:
            fail(errors, "batch11 enrichment receipt is incomplete")
        if any(rec.get("applied") for rec in payload.get("records", [])):
            fail(errors, "batch11 enrichment receipt applied a change")
        if payload.get("suggested_member_counts") is None:
            fail(errors, "batch11 enrichment member-count field missing")

    if errors:
        print("FAILED")
        for err in errors:
            print(f"- {err}")
        return 1
    new_labs = [lab for lab in nyc_labs if lab["id"] not in (prior or {})]
    print("PASSED")
    print(f"NYC labs: {nyc}")
    print(f"batch-11 labs: {BATCH11_COUNT}")
    print(f"batch-11 labs with email: {sum(1 for lab in new_labs if lab.get('pi_email'))}")
    print(f"batch-11 labs with lab website: {sum(1 for lab in new_labs if lab.get('lab_website'))}")
    print(f"batch-11 labs with members page: {sum(1 for lab in new_labs if lab.get('members_page_url'))}")
    print(f"batch-11 labs with join page or notes: {sum(1 for lab in new_labs if lab.get('join_page_url') or lab.get('join_notes'))}")
    print(f"batch-11 labs with size: {sum(1 for lab in new_labs if lab.get('member_count') is not None)}")
    print(f"Boston/Cambridge labs preserved: {boston}")
    print(f"Washington-Baltimore labs preserved: {wb}")
    print(f"source files: {len(list((ROOT / 'data' / 'sources').glob('*.json')))}")
    print(f"targets: {len(targets)}")
    print("duplicate IDs: 0")
    print("prior 7,822 generated records unchanged")
    print("New York region is not marked complete")
    print("Los Angeles remains unclaimed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
