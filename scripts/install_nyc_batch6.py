#!/usr/bin/env python3
"""Install reviewed New York batch-6 lab records from cached official pages.

Facts come from pages cached on 2026-12-29. Unknown fields stay null.
Existing lab records are not rewritten. The 16 labs already in
nyu-tandon.json are left unchanged and new Tandon labs are appended.

Run from the repo root:
    python3 scripts/install_nyc_batch6.py
"""
from __future__ import annotations

import json
import re
import unicodedata
from pathlib import Path

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent.parent
CHECKED_ON = "2026-12-29"
REVIEWED = ROOT / "data" / "raw" / "new-york" / "batch6-reviewed-labs.json"
LISTING = {
    "nyu-tandon": "https://engineering.nyu.edu/research/labs-and-groups",
    "columbia-neurology": "https://www.neurology.columbia.edu/research/research-labs",
    "columbia-genetics-development": "https://www.genetics.cuimc.columbia.edu/research-labs",
    "weill-cornell-neurosurgery": "https://neurosurgery.weill.cornell.edu/research/our-laboratories",
}
SOURCE_META = {
    "nyu-tandon": None,
    "columbia-neurology": {
        "id": "columbia-neurology",
        "institution": "Columbia University",
        "unit": "Department of Neurology",
        "city": "New York, NY",
        "checked_on": CHECKED_ON,
        "listing_urls": [LISTING["columbia-neurology"]],
        "labs": [],
        "non_lab_people": [],
    },
    "columbia-genetics-development": {
        "id": "columbia-genetics-development",
        "institution": "Columbia University",
        "unit": "Department of Genetics and Development",
        "city": "New York, NY",
        "checked_on": CHECKED_ON,
        "listing_urls": [LISTING["columbia-genetics-development"]],
        "labs": [],
        "non_lab_people": [],
    },
    "weill-cornell-neurosurgery": {
        "id": "weill-cornell-neurosurgery",
        "institution": "Weill Cornell Medicine",
        "unit": "Department of Neurological Surgery",
        "city": "New York, NY",
        "checked_on": CHECKED_ON,
        "listing_urls": [LISTING["weill-cornell-neurosurgery"]],
        "labs": [],
        "non_lab_people": [],
    },
}
LAB_FIELDS = [
    "id", "kind", "lab_name", "pi_name", "pi_title", "pi_email",
    "accepting_grad_students", "lab_website", "location", "phone",
    "admin_name", "admin_email", "research_summary", "member_count",
    "member_breakdown", "members_page_url", "join_page_url", "join_notes",
    "profile_url", "notes",
]


def fold(value: str) -> str:
    value = unicodedata.normalize("NFKD", value or "")
    value = "".join(ch for ch in value if not unicodedata.combining(ch))
    return re.sub(r"[^a-z0-9]+", " ", value.lower()).strip()


def slug(value: str) -> str:
    return fold(value).replace(" ", "-")


def cache_pages() -> dict[str, str]:
    pages = {}
    for meta in (ROOT / "cache").rglob("*.meta.json"):
        try:
            data = json.loads(meta.read_text())
        except (OSError, json.JSONDecodeError):
            continue
        html_path = Path(str(meta).replace(".meta.json", ".html"))
        if not html_path.exists():
            continue
        html = html_path.read_text(encoding="utf-8", errors="replace")
        text = BeautifulSoup(html, "lxml").get_text(" ", strip=True)
        blob = text + "\n" + html
        for key in (data.get("url"), data.get("final_url")):
            if key:
                pages[key] = blob
                pages[key.rstrip("/")] = blob
    return pages


def page_blob(pages: dict[str, str], url: str | None) -> str:
    if not url:
        return ""
    return pages.get(url) or pages.get(url.rstrip("/")) or ""


def make_lab(row: dict) -> dict:
    source = row["source"]
    lab_id = f"{source}-{slug(row['pi_name'])}"
    notes = [
        f"Official listing {LISTING[source]} checked {CHECKED_ON}.",
        f"Recorded PI {row['pi_name']} from the official lab listing or the linked official page.",
    ]
    if row.get("lab_website"):
        notes.append(f"Listing or department page links lab site {row['lab_website']}.")
    else:
        notes.append("No separate lab website was recorded.")
    if row.get("members_page_url"):
        notes.append(
            f"People page {row['members_page_url']} was read. "
            "Current member_count stays null because a current-only census was not completed."
        )
    else:
        notes.append("Roster was not read, so member_count stays null.")
    if row.get("pi_email"):
        notes.append(f"PI email {row['pi_email']} is shown on the official page read.")
    else:
        notes.append("No PI email was recorded.")
    if row.get("join_notes"):
        notes.append(row["join_notes"])
    else:
        notes.append("No lab-specific join page was recorded. accepting_grad_students is null.")
    if row.get("note_extra"):
        notes.append(row["note_extra"])
    lab = {field: None for field in LAB_FIELDS}
    lab.update({
        "id": lab_id,
        "kind": "research-lab",
        "lab_name": row["lab_name"],
        "pi_name": row["pi_name"],
        "pi_title": row.get("pi_title"),
        "pi_email": row.get("pi_email"),
        "lab_website": row.get("lab_website"),
        "location": row.get("location"),
        "phone": row.get("phone"),
        "admin_email": row.get("admin_email"),
        "research_summary": row["summary"],
        "members_page_url": row.get("members_page_url"),
        "join_page_url": row.get("join_page_url"),
        "join_notes": row.get("join_notes"),
        "profile_url": row["profile_url"],
        "notes": " ".join(notes),
    })
    return lab


def main() -> int:
    rows = json.loads(REVIEWED.read_text())
    if not (100 <= len(rows) <= 150):
        raise SystemExit(f"reviewed lab count {len(rows)} is outside 100-150")
    pages = cache_pages()
    labs_by_source: dict[str, list] = {key: [] for key in LISTING}
    seen = set()
    for row in rows:
        evidence = row["evidence"]
        blobs = [
            page_blob(pages, LISTING[row["source"]]),
            page_blob(pages, row.get("profile_url")),
            page_blob(pages, row.get("lab_website")),
            page_blob(pages, row.get("members_page_url")),
        ]
        blob = "\n".join(blobs)
        if fold(evidence) not in fold(blob) and evidence not in blob:
            raise SystemExit(f"evidence {evidence!r} not found for {row['pi_name']}")
        email = row.get("pi_email")
        if email:
            local = email.split("@")[0]
            if email not in blob and local not in blob:
                raise SystemExit(f"email {email} not found for {row['pi_name']}")
        lab = make_lab(row)
        if lab["id"] in seen:
            raise SystemExit(f"duplicate id {lab['id']}")
        seen.add(lab["id"])
        labs_by_source[row["source"]].append(lab)

    tandon_path = ROOT / "data" / "sources" / "nyu-tandon.json"
    tandon = json.loads(tandon_path.read_text())
    before = json.dumps(tandon["labs"], sort_keys=True)
    existing_ids = {lab["id"] for lab in tandon["labs"]}
    if len(tandon["labs"]) != 16:
        raise SystemExit(f"nyu-tandon already has {len(tandon['labs'])} labs, expected 16 before append")
    for lab in labs_by_source["nyu-tandon"]:
        if lab["id"] in existing_ids:
            raise SystemExit(f"refusing to overwrite existing lab {lab['id']}")
        tandon["labs"].append(lab)
    if json.dumps(tandon["labs"][:16], sort_keys=True) != before:
        raise SystemExit("existing nyu-tandon labs changed")
    tandon_path.write_text(json.dumps(tandon, indent=1, ensure_ascii=False) + "\n")

    for source, meta in SOURCE_META.items():
        if meta is None:
            continue
        path = ROOT / "data" / "sources" / f"{source}.json"
        if path.exists():
            raise SystemExit(f"{path} already exists")
        meta = dict(meta)
        meta["labs"] = labs_by_source[source]
        path.write_text(json.dumps(meta, indent=1, ensure_ascii=False) + "\n")

    print(f"installed {len(rows)} labs")
    for source, labs in labs_by_source.items():
        print(f"  {source}: {len(labs)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
