#!/usr/bin/env python3
"""Install reviewed New York batch-9 lab records from cached official pages.

Facts come from pages cached on 2026-12-30. Unknown fields stay null.
Existing lab records are not rewritten.

Run from the repo root:
    python3 scripts/install_nyc_batch9.py
"""
from __future__ import annotations

import json
import re
import unicodedata
from pathlib import Path

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent.parent
CHECKED_ON = "2026-12-30"
REVIEWED = ROOT / "data" / "raw" / "new-york" / "batch9-reviewed-labs.json"
NEW_SOURCES = {
    "fordham-psychology": {
        "id": "fordham-psychology",
        "institution": "Fordham University",
        "unit": "Department of Psychology",
        "city": "New York, NY",
        "checked_on": CHECKED_ON,
        "listing_urls": ["https://www.fordham.edu/academics/departments/psychology/about-us/research-lab-groups/"],
        "labs": [],
        "non_lab_people": [],
    },
    "fordham-cis": {
        "id": "fordham-cis",
        "institution": "Fordham University",
        "unit": "Department of Computer and Information Science",
        "city": "New York, NY",
        "checked_on": CHECKED_ON,
        "listing_urls": ["https://www.fordham.edu/academics/departments/computer-and-information-science/research/research-labs/"],
        "labs": [],
        "non_lab_people": [],
    },
    "brooklyn-college-biology": {
        "id": "brooklyn-college-biology",
        "institution": "Brooklyn College, City University of New York",
        "unit": "Department of Biology",
        "city": "New York, NY",
        "checked_on": CHECKED_ON,
        "listing_urls": ["https://www.brooklyn.edu/biology/research/"],
        "labs": [],
        "non_lab_people": [],
    },
    "brooklyn-college-psychology": {
        "id": "brooklyn-college-psychology",
        "institution": "Brooklyn College, City University of New York",
        "unit": "Department of Psychology",
        "city": "New York, NY",
        "checked_on": CHECKED_ON,
        "listing_urls": ["https://www.brooklyn.edu/psychology/research/"],
        "labs": [],
        "non_lab_people": [],
    },
    "brooklyn-college-health-nutrition": {
        "id": "brooklyn-college-health-nutrition",
        "institution": "Brooklyn College, City University of New York",
        "unit": "Department of Health and Nutrition Sciences",
        "city": "New York, NY",
        "checked_on": CHECKED_ON,
        "listing_urls": ["https://www.brooklyn.edu/health-and-nutrition-sciences/research/"],
        "labs": [],
        "non_lab_people": [],
    },
    "brooklyn-college-physics": {
        "id": "brooklyn-college-physics",
        "institution": "Brooklyn College, City University of New York",
        "unit": "Department of Physics",
        "city": "New York, NY",
        "checked_on": CHECKED_ON,
        "listing_urls": ["https://www.brooklyn.edu/physics/research/"],
        "labs": [],
        "non_lab_people": [],
    },
    "lehman-speech": {
        "id": "lehman-speech",
        "institution": "Lehman College, City University of New York",
        "unit": "Department of Speech-Language-Hearing Sciences",
        "city": "New York, NY",
        "checked_on": CHECKED_ON,
        "listing_urls": ["https://www.lehman.edu/academics/health-human-services-nursing/speech-language-hearing-sciences/Research-Labs/"],
        "labs": [],
        "non_lab_people": [],
    },
    "queens-college-psychology": {
        "id": "queens-college-psychology",
        "institution": "Queens College, City University of New York",
        "unit": "Department of Psychology",
        "city": "New York, NY",
        "checked_on": CHECKED_ON,
        "listing_urls": ["https://www.qc.cuny.edu/academics/psychology/growing-minds/"],
        "labs": [],
        "non_lab_people": [],
    },
    "st-johns-pharmacy": {
        "id": "st-johns-pharmacy",
        "institution": "St. John's University",
        "unit": "College of Pharmacy and Health Sciences",
        "city": "New York, NY",
        "checked_on": CHECKED_ON,
        "listing_urls": [
            "https://www.stjohns.edu/academics/schools/college-pharmacy-and-health-sciences/research",
            "https://www.stjohns.edu/academics/schools/college-pharmacy-and-health-sciences/research/research-interests",
        ],
        "labs": [],
        "non_lab_people": [],
    },
    "st-johns-health-data-science": {
        "id": "st-johns-health-data-science",
        "institution": "St. John's University",
        "unit": "Health Data Science Research Lab",
        "city": "New York, NY",
        "checked_on": CHECKED_ON,
        "listing_urls": ["https://www.stjohns.edu/health-data-science-research-lab"],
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
NYC_PREFIXES = (
    "hunter-", "csi-", "nyu-", "columbia-", "cornell-tech", "rockefeller-",
    "msk-", "mount-sinai-", "weill-", "icahn-", "fordham-", "brooklyn-college-",
    "lehman-", "queens-college-", "st-johns-",
)


def fold(value: str) -> str:
    value = unicodedata.normalize("NFKD", value or "")
    value = "".join(ch for ch in value if not unicodedata.combining(ch))
    return re.sub(r"[^a-z0-9]+", " ", value.lower()).strip()


def slug(value: str) -> str:
    return fold(value).replace(" ", "-")


def decode_cfemail(hexstr: str) -> str:
    data = bytes.fromhex(hexstr)
    key = data[0]
    return "".join(chr(b ^ key) for b in data[1:]).strip()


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
        soup = BeautifulSoup(html, "lxml")
        decoded = []
        for el in soup.select("[data-cfemail]"):
            try:
                decoded.append(decode_cfemail(el["data-cfemail"]))
            except (ValueError, KeyError):
                continue
        for hexstr in re.findall(r"email-protection#([0-9a-fA-F]+)", html):
            try:
                decoded.append(decode_cfemail(hexstr))
            except ValueError:
                continue
        text = soup.get_text(" ", strip=True)
        blob = text + "\n" + html + "\n" + "\n".join(decoded)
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
    return email in blob or email.lower() in blob.lower()


def make_lab(row: dict) -> dict:
    notes = [
        f"Official listing {row['listing_url']} checked {CHECKED_ON}.",
        f"Recorded PI {row['pi_name']} from the official listing or the linked official page.",
        f"Evidence read: {row['evidence']}.",
    ]
    if row.get("lab_website"):
        notes.append(f"Lab site recorded: {row['lab_website']}.")
    else:
        notes.append("No separate lab website was recorded.")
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
        "id": f"{row['source']}-{slug(row['pi_name'])}",
        "kind": "research-lab",
        "lab_name": row["lab_name"],
        "pi_name": row["pi_name"],
        "pi_title": row.get("pi_title"),
        "pi_email": row.get("pi_email"),
        "lab_website": row.get("lab_website"),
        "location": row.get("location"),
        "phone": row.get("phone"),
        "research_summary": row["summary"],
        "join_page_url": row.get("join_page_url"),
        "join_notes": row.get("join_notes"),
        "profile_url": row["profile_url"],
        "notes": " ".join(notes),
    })
    return lab


def main() -> int:
    rows = json.loads(REVIEWED.read_text())
    pages = cache_pages()
    labs_by_source: dict[str, list] = {key: [] for key in NEW_SOURCES}
    seen = set()
    existing_ids = set()
    existing_pis = set()
    for path in (ROOT / "data" / "sources").glob("*.json"):
        src = json.loads(path.read_text())
        for lab in src.get("labs", []):
            existing_ids.add(lab["id"])
            if src.get("city") in {"New York, NY", "Staten Island, NY"} or path.stem.startswith(NYC_PREFIXES):
                existing_pis.add(fold(lab.get("pi_name") or ""))

    extra_urls = {
        "Marc E. Gillespie": [
            "https://www.stjohns.edu/academics/schools/college-pharmacy-and-health-sciences/research/research-interests",
        ],
        "Sandra E. Reznik": [
            "https://www.stjohns.edu/academics/schools/college-pharmacy-and-health-sciences/research/research-interests",
        ],
        "Syed Ahmad Chan Bukhari": [
            "https://www.stjohns.edu/health-data-science-research-lab",
            "https://www.stjohns.edu/academics/faculty/syed-ahmad-chan-bukhari",
        ],
    }

    for row in rows:
        urls = [
            row["listing_url"],
            row.get("profile_url"),
            row.get("lab_website"),
            row.get("join_page_url"),
            *extra_urls.get(row["pi_name"], []),
        ]
        blob = "\n".join(page_blob(pages, url) for url in urls)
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
        if not meta["labs"]:
            raise SystemExit(f"{source} has no labs")
        path.write_text(json.dumps(meta, indent=1, ensure_ascii=False) + "\n")

    print(f"installed {len(rows)} labs")
    for source, labs in labs_by_source.items():
        print(f"  {source}: {len(labs)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
