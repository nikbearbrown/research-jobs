#!/usr/bin/env python3
"""Install reviewed New York batch-8 lab records from cached official pages.

Facts come from pages cached on 2026-12-29. Unknown fields stay null.
Existing lab records are not rewritten. New labs are appended to existing
NYU Tandon, Columbia CS, and NYU CS sources, or written to new Hunter and
CSI source files.

Run from the repo root:
    python3 scripts/write_nyc_batch8_reviewed.py
    python3 scripts/install_nyc_batch8.py
"""
from __future__ import annotations

import json
import re
import unicodedata
from pathlib import Path

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent.parent
CHECKED_ON = "2026-12-29"
REVIEWED = ROOT / "data" / "raw" / "new-york" / "batch8-reviewed-labs.json"
NEW_SOURCES = {
    "hunter-physics": {
        "id": "hunter-physics",
        "institution": "Hunter College, City University of New York",
        "unit": "Department of Physics and Astronomy",
        "city": "New York, NY",
        "checked_on": CHECKED_ON,
        "listing_urls": ["https://www.hunter.cuny.edu/artsci/physics/research/"],
        "labs": [],
        "non_lab_people": [],
    },
    "hunter-computer-science": {
        "id": "hunter-computer-science",
        "institution": "Hunter College, City University of New York",
        "unit": "Department of Computer Science",
        "city": "New York, NY",
        "checked_on": CHECKED_ON,
        "listing_urls": ["https://www.hunter.cuny.edu/artsci/computer-science/research/"],
        "labs": [],
        "non_lab_people": [],
    },
    "csi-psychology": {
        "id": "csi-psychology",
        "institution": "College of Staten Island, City University of New York",
        "unit": "Department of Psychology",
        "city": "New York, NY",
        "checked_on": CHECKED_ON,
        "listing_urls": ["https://www.csi.cuny.edu/academics-and-research/departments-programs/psychology/research-labs"],
        "labs": [],
        "non_lab_people": [],
    },
}
APPEND_SOURCES = {
    "nyu-tandon": 90,
    "columbia-computer-science": 3,
    "nyu-computer-science": 2,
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
                pages[key.rstrip("/").replace("https://", "http://")] = blob
                pages[key.rstrip("/").replace("http://", "https://")] = blob
    return pages


def page_blob(pages: dict[str, str], url: str | None) -> str:
    if not url:
        return ""
    return (
        pages.get(url)
        or pages.get(url.rstrip("/"))
        or pages.get(url.rstrip("/").replace("https://", "http://"))
        or pages.get(url.rstrip("/").replace("http://", "https://"))
        or ""
    )


def email_shown(email: str, blob: str) -> bool:
    if email in blob or email.lower() in blob.lower():
        return True
    local, _, domain = email.partition("@")
    folded = fold(blob)
    return fold(local) in folded and fold(domain) in folded and (
        f"{local} at {domain}" in blob.lower()
        or f"{local} [at] {domain.replace('.', ' [dot] ')}" in blob.lower()
        or f"{local} at {domain.replace('.', ' dot ')}" in blob.lower()
    )


def make_lab(row: dict) -> dict:
    source = row["source"]
    lab_id = f"{source}-{slug(row['pi_name'])}"
    notes = [
        f"Official listing {row['listing_url']} checked {CHECKED_ON}.",
        f"Recorded PI {row['pi_name']} from the official listing or the linked official page.",
        f"Evidence read: {row['evidence']}.",
    ]
    if row.get("lab_website"):
        notes.append(f"Lab site recorded: {row['lab_website']}.")
    else:
        notes.append("No separate lab website was recorded.")
    if row.get("members_page_url"):
        notes.append(
            f"People page {row['members_page_url']} was read. "
            "Current member_count stays null because a current-only census was not completed."
        )
    else:
        notes.append("Roster was not counted, so member_count stays null.")
    if row.get("pi_email"):
        notes.append(f"PI email {row['pi_email']} is shown on an official page read.")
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
    pages = cache_pages()
    labs_by_source: dict[str, list] = {key: [] for key in list(NEW_SOURCES) + list(APPEND_SOURCES)}
    seen = set()
    existing_ids = set()
    existing_pis = set()
    for path in (ROOT / "data" / "sources").glob("*.json"):
        src = json.loads(path.read_text())
        for lab in src.get("labs", []):
            existing_ids.add(lab["id"])
            if src.get("city") in {"New York, NY", "Staten Island, NY"} or path.stem.startswith(
                ("hunter-", "csi-", "nyu-", "columbia-", "cornell-tech", "rockefeller-", "msk-", "mount-sinai-", "weill-", "icahn-")
            ):
                existing_pis.add(fold(lab.get("pi_name") or ""))

    for row in rows:
        blobs = [
            page_blob(pages, row["listing_url"]),
            page_blob(pages, row.get("profile_url")),
            page_blob(pages, row.get("lab_website")),
            page_blob(pages, row.get("members_page_url")),
            page_blob(pages, row.get("join_page_url")),
        ]
        blob = "\n".join(blobs)
        if fold(row["evidence"]) not in fold(blob) and row["evidence"] not in blob:
            raise SystemExit(f"evidence {row['evidence']!r} not found for {row['pi_name']}")
        for token in fold(row["pi_name"]).split():
            if len(token) > 1 and token not in fold(blob):
                raise SystemExit(f"PI token {token!r} not found for {row['pi_name']}")
        email = row.get("pi_email")
        if email and not email_shown(email, blob):
            raise SystemExit(f"email {email} not found for {row['pi_name']}")
        if fold(row["pi_name"]) in existing_pis:
            raise SystemExit(f"PI already recorded: {row['pi_name']}")
        lab = make_lab(row)
        if lab["id"] in seen or lab["id"] in existing_ids:
            raise SystemExit(f"duplicate or existing id {lab['id']}")
        seen.add(lab["id"])
        existing_pis.add(fold(row["pi_name"]))
        labs_by_source[row["source"]].append(lab)

    for source, meta in NEW_SOURCES.items():
        path = ROOT / "data" / "sources" / f"{source}.json"
        if path.exists():
            raise SystemExit(f"{path} already exists")
        meta = dict(meta)
        meta["labs"] = labs_by_source[source]
        path.write_text(json.dumps(meta, indent=1, ensure_ascii=False) + "\n")

    for source, expected in APPEND_SOURCES.items():
        path = ROOT / "data" / "sources" / f"{source}.json"
        src = json.loads(path.read_text())
        before = json.dumps(src["labs"], sort_keys=True)
        if len(src["labs"]) != expected:
            raise SystemExit(f"{source} already has {len(src['labs'])} labs, expected {expected} before append")
        existing = {lab["id"] for lab in src["labs"]}
        for lab in labs_by_source[source]:
            if lab["id"] in existing:
                raise SystemExit(f"refusing to overwrite existing lab {lab['id']}")
            src["labs"].append(lab)
        if json.dumps(src["labs"][:expected], sort_keys=True) != before:
            raise SystemExit(f"existing {source} labs changed")
        path.write_text(json.dumps(src, indent=1, ensure_ascii=False) + "\n")

    print(f"installed {len(rows)} labs")
    for source, labs in labs_by_source.items():
        print(f"  {source}: {len(labs)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
