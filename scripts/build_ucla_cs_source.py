#!/usr/bin/env python3
"""Build data/sources/ucla-cs.json from cached UCLA CS /research-labs/ and lab websites."""
import json
import re
from pathlib import Path
from bs4 import BeautifulSoup
from la_common import (
    ROOT, slugify, load_cached_soup, extract_emails, find_subpages,
    extract_join_notes, extract_summary, update_target_status
)

LISTING_URL = "https://www.cs.ucla.edu/research-labs/"
CHECKED_ON = "2026-12-30"


def parse_listing():
    soup = load_cached_soup(LISTING_URL)
    if soup is None:
        raise SystemExit("Missing cached UCLA CS research-labs page")
    main = soup.find("article") or soup.find("main") or soup
    entries = []
    for p in main.find_all(["p", "li"]):
        txt = re.sub(r"\s+", " ", p.get_text(" ", strip=True))
        if "(" not in txt or ")" not in txt or len(txt) > 260:
            continue
        links = [(a.get_text(" ", strip=True), a.get("href", "").strip()) for a in p.find_all("a", href=True)]
        if not links:
            continue
        # Extract trailing parenthetical PI(s)
        m = re.match(r"^(.+?)\s*\(([^()]+)\)\s*$", txt)
        if not m:
            continue
        lab_name = m.group(1).strip()
        pi_raw = m.group(2).strip()
        lab_url = links[0][1]
        entries.append((lab_name, pi_raw, lab_url))
    return entries


def main():
    entries = parse_listing()
    labs = []
    seen_ids = set()
    for lab_name, pi_raw, lab_url in entries:
        is_multi = "multiple faculty" in pi_raw.lower()
        pi_name = None if pi_raw.lower() == "multiple faculty" else pi_raw
        slug_part = slugify(pi_name.split(",")[0].split(" and ")[0]) if pi_name else slugify(lab_name)
        lab_id = f"ucla-cs-{slug_part}"
        if lab_id in seen_ids:
            lab_id = f"ucla-cs-{slugify(lab_name)}"
        seen_ids.add(lab_id)

        home_soup = load_cached_soup(lab_url)
        notes_parts = []
        if home_soup is None:
            notes_parts.append("Lab website returned thin/JS-only HTML or failed static fetch on 2026-12-30; roster and contact details unverified.")

        people_u, join_u = find_subpages(home_soup, lab_url)
        # If the lab_url itself is already a members page (e.g. aditya-grover.github.io/group/members)
        if re.search(r"/(members|people|team)", lab_url.lower()):
            people_u = lab_url

        people_soup = load_cached_soup(people_u) if people_u else None
        join_soup = load_cached_soup(join_u) if join_u else None

        emails = extract_emails(home_soup, "ucla.edu")
        if not emails and people_soup:
            emails = extract_emails(people_soup, "ucla.edu")
        if not emails and join_soup:
            emails = extract_emails(join_soup, "ucla.edu")
        pi_email = emails[0] if emails else None

        join_notes, accepting = extract_join_notes(join_soup or home_soup)
        if join_notes and not join_u:
            join_u = lab_url

        summary = extract_summary(home_soup)

        if people_u and people_soup is None:
            notes_parts.append(f"People subpage ({people_u}) unavailable via static HTTP fetch; member_count null.")
        elif not people_u and home_soup is not None:
            notes_parts.append("No dedicated people/team subpage link detected on homepage; member_count null pending manual roster verification.")
        elif people_soup is not None:
            notes_parts.append("People page cached; member_count left null pending verified current-only roster count (alumni excluded).")

        labs.append({
            "id": lab_id,
            "kind": "research-lab",
            "lab_name": lab_name,
            "pi_name": pi_name,
            "pi_title": None,
            "pi_email": pi_email,
            "accepting_grad_students": accepting,
            "lab_website": lab_url,
            "location": None,
            "phone": None,
            "admin_name": None,
            "admin_email": None,
            "research_summary": summary,
            "member_count": None,
            "member_breakdown": None,
            "members_page_url": people_u,
            "join_page_url": join_u,
            "join_notes": join_notes,
            "profile_url": LISTING_URL,
            "notes": " ".join(notes_parts) if notes_parts else None
        })

    out = {
        "id": "ucla-cs",
        "institution": "UCLA",
        "unit": "Department of Computer Science",
        "city": "Los Angeles, CA",
        "checked_on": CHECKED_ON,
        "listing_urls": [LISTING_URL],
        "labs": labs,
        "non_lab_people": []
    }
    out_path = ROOT / "data" / "sources" / "ucla-cs.json"
    out_path.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    update_target_status("ucla-cs", "partial", f"{len(labs)} named labs from /research-labs/ on {CHECKED_ON}")
    print(f"Wrote {out_path} with {len(labs)} labs; emails={sum(1 for l in labs if l['pi_email'])}, join_pages={sum(1 for l in labs if l['join_page_url'])}, people_pages={sum(1 for l in labs if l['members_page_url'])}")


if __name__ == "__main__":
    main()
