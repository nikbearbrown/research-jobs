#!/usr/bin/env python3
"""Normalize all Research Triangle Batch 2 source JSONs to exact Boston schema."""
import json
from pathlib import Path

SOURCES_DIR = Path("/workspace/research-jobs/data/sources")

CITY_MAP = {
    "duke-": "Durham, NC",
    "unc-": "Chapel Hill, NC",
    "ncsu-": "Raleigh, NC",
    "nccu-": "Durham, NC",
    "niehs-": "Research Triangle Park, NC",
    "epa-": "Research Triangle Park, NC",
    "rti-": "Research Triangle Park, NC",
}

def city_for(sid):
    for p, c in CITY_MAP.items():
        if sid.startswith(p):
            return c
    return "Research Triangle, NC"

rt_ids = [
    "duke-cs", "duke-biology", "duke-chemistry", "duke-physics",
    "duke-neurobiology", "duke-mgm", "duke-biostatistics",
    "unc-cs", "unc-bme", "unc-biology", "unc-chemistry",
    "unc-physics-astronomy", "unc-biochemistry-biophysics", "unc-pharmacology",
    "ncsu-csc", "ncsu-ece", "ncsu-mae", "ncsu-cbe",
    "ncsu-biology", "ncsu-chemistry", "ncsu-physics",
]

for sid in rt_ids:
    p = SOURCES_DIR / f"{sid}.json"
    if not p.exists():
        continue
    d = json.loads(p.read_text(encoding="utf-8"))
    if "id" in d and "listing_urls" in d:
        continue
    src_url = d.get("source_url") or ""
    norm_labs = []
    for l in d.get("labs", []):
        norm_labs.append({
            "id": l["id"],
            "kind": l["kind"],
            "lab_name": l.get("lab_name"),
            "pi_name": l.get("pi_name"),
            "pi_title": l.get("pi_title"),
            "pi_email": l.get("pi_email"),
            "accepting_grad_students": l.get("accepting_grad_students"),
            "admin_name": l.get("admin_name"),
            "admin_email": l.get("admin_email"),
            "phone": l.get("phone"),
            "location": l.get("location"),
            "lab_website": l.get("lab_website"),
            "members_page_url": l.get("members_page_url") or l.get("people_url"),
            "member_count": l.get("member_count") if "member_count" in l else l.get("lab_size"),
            "member_breakdown": l.get("member_breakdown"),
            "join_page_url": l.get("join_page_url") or l.get("join_url"),
            "join_notes": l.get("join_notes"),
            "research_summary": l.get("research_summary"),
            "profile_url": l.get("profile_url") or l.get("source_url"),
            "openings": l.get("openings") or [],
            "notes": l.get("notes"),
        })
    out = {
        "id": sid,
        "institution": d["institution"],
        "unit": d["unit"],
        "city": city_for(sid),
        "checked_on": d.get("checked_on", "2026-12-30"),
        "listing_urls": [src_url] if src_url else [],
        "notes": d.get("notes"),
        "labs": norm_labs,
    }
    p.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Normalized {sid}: {len(norm_labs)} records")
