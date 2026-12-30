#!/usr/bin/env python3
"""Normalize all Atlanta source JSONs to the exact Boston schema expected by scripts/build.py."""
import json
from pathlib import Path

ROOT = Path("/workspace/research-jobs")
SOURCES_DIR = ROOT / "data" / "sources"
ATL_PREFIXES = ("gatech-", "emory-", "gsu-", "kennesaw-")

BOSTON_LAB_KEYS = [
    "id", "kind", "lab_name", "pi_name", "pi_title", "pi_email",
    "accepting_grad_students", "admin_name", "admin_email", "phone",
    "location", "lab_website", "members_page_url", "member_count",
    "member_breakdown", "join_page_url", "join_notes", "research_summary",
    "profile_url", "notes",
]

fixed_files = 0
fixed_labs = 0
for f in sorted(SOURCES_DIR.glob("*.json")):
    if not f.stem.startswith(ATL_PREFIXES):
        continue
    src = json.loads(f.read_text())
    new_labs = []
    for l in src["labs"]:
        # Support both already-normalized Boston keys (batch 1) and batch 2 keys
        kind = l.get("kind")
        lab_name = l.get("lab_name") if "lab_name" in l else l.get("name")
        pi_name = l.get("pi_name") if "pi_name" in l else l.get("pi")
        pi_title = l.get("pi_title")
        pi_email = l.get("pi_email")
        admin_name = l.get("admin_name") if "admin_name" in l else l.get("lab_admin")
        admin_email = l.get("admin_email") if "admin_email" in l else l.get("lab_admin_email")
        lab_website = l.get("lab_website") if "lab_website" in l else (l.get("url") if kind == "research-lab" else None)
        profile_url = l.get("profile_url") or (l.get("url") if kind == "faculty-no-lab" else None)
        members_page_url = l.get("members_page_url") if "members_page_url" in l else l.get("people_url")
        member_count = l.get("member_count") if "member_count" in l else l.get("members_count")
        member_breakdown = l.get("member_breakdown") if "member_breakdown" in l else l.get("members_note")
        join_page_url = l.get("join_page_url") if "join_page_url" in l else l.get("join_url")
        join_notes = l.get("join_notes")
        research_summary = l.get("research_summary") if "research_summary" in l else l.get("research")
        notes = l.get("notes")

        if kind == "faculty-no-lab":
            lab_name = None
            lab_website = None

        rec = {
            "id": l["id"],
            "kind": kind,
            "lab_name": lab_name,
            "pi_name": pi_name,
            "pi_title": pi_title,
            "pi_email": pi_email,
            "accepting_grad_students": l.get("accepting_grad_students"),
            "admin_name": admin_name,
            "admin_email": admin_email,
            "phone": l.get("phone"),
            "location": l.get("location"),
            "lab_website": lab_website,
            "members_page_url": members_page_url,
            "member_count": member_count,
            "member_breakdown": member_breakdown,
            "join_page_url": join_page_url,
            "join_notes": join_notes,
            "research_summary": research_summary,
            "profile_url": profile_url,
            "notes": notes,
        }
        new_labs.append(rec)
        fixed_labs += 1
    src["labs"] = new_labs
    f.write_text(json.dumps(src, indent=2, ensure_ascii=False) + "\n")
    fixed_files += 1

print(f"Normalized {fixed_files} Atlanta source files ({fixed_labs} records) to exact Boston schema.")
