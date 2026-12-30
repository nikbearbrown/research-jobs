#!/usr/bin/env python3
"""Build data/sources/usc-isi.json from cached USC ISI /research/centers/ and center pages."""
import json
import re
import urllib.parse
from pathlib import Path
from bs4 import BeautifulSoup
from la_common import (
    ROOT, slugify, load_cached_soup, extract_emails, find_subpages,
    extract_join_notes, extract_summary, update_target_status
)

LISTING_URL = "https://www.isi.edu/research/centers/"
CAREERS_URL = "https://www.isi.edu/careers/research-and-technical-positions/"
CHECKED_ON = "2026-12-30"


def main():
    soup = load_cached_soup(LISTING_URL)
    if soup is None:
        raise SystemExit("Missing cached USC ISI research/centers page")
    main_el = soup.find("main") or soup
    labs = []
    for h in main_el.find_all("h2"):
        title = re.sub(r"\s+", " ", h.get_text(" ", strip=True))
        if title == "At the Cutting Edge of Science" or len(title) < 4:
            continue
        parent = h.parent
        # Find the center website link (skip D-Wave vendor link)
        center_url = None
        for a in parent.find_all("a", href=True):
            lbl = a.get_text(" ", strip=True).lower()
            href = a["href"].strip()
            if "visit" in lbl or href.startswith("/centers") or "isi.edu" in href or "sites.usc.edu" in href or "scitech.group" in href or "ca-dreams" in href or "sphere-project" in href or "ci-compass" in href:
                center_url = urllib.parse.urljoin(LISTING_URL, href)
                break
        # Extract description from listing card
        desc_parts = [re.sub(r"\s+", " ", p.get_text(" ", strip=True)) for p in parent.find_all("p") if len(p.get_text(strip=True)) > 25]
        card_desc = desc_parts[0] if desc_parts else None
        if card_desc and len(card_desc) > 280:
            card_desc = card_desc[:277].rsplit(".", 1)[0] + "."

        home_soup = load_cached_soup(center_url) if center_url else None
        people_u, join_u = find_subpages(home_soup, center_url) if center_url else (None, None)
        people_soup = load_cached_soup(people_u) if people_u else None
        join_soup = load_cached_soup(join_u) if join_u else None

        emails = extract_emails(home_soup, "isi.edu")
        if not emails and people_soup:
            emails = extract_emails(people_soup, "isi.edu")
        pi_email = emails[0] if emails else None

        join_notes, accepting = extract_join_notes(join_soup or home_soup)
        if not join_u:
            join_u = CAREERS_URL
            if not join_notes:
                join_notes = "General USC ISI research and technical positions portal: https://www.isi.edu/careers/research-and-technical-positions/ (general careers page, not a center-specific dated opening)."

        notes = []
        if not center_url:
            notes.append("No external center website linked on ISI /research/centers/ card.")
        elif home_soup is None:
            notes.append(f"Center website ({center_url}) unavailable via static HTTP fetch on {CHECKED_ON}.")
        if people_u:
            notes.append("People page cached; member_count null pending verified current-only roster count.")
        else:
            notes.append("No dedicated people/team page linked on center homepage; member_count null.")

        labs.append({
            "id": f"usc-isi-{slugify(title)[:48].rstrip('-')}",
            "kind": "research-lab",
            "lab_name": title,
            "pi_name": None,
            "pi_title": None,
            "pi_email": pi_email,
            "accepting_grad_students": accepting,
            "lab_website": center_url,
            "location": "Marina del Rey, CA",
            "phone": None,
            "admin_name": None,
            "admin_email": None,
            "research_summary": card_desc or extract_summary(home_soup),
            "member_count": None,
            "member_breakdown": None,
            "members_page_url": people_u,
            "join_page_url": join_u,
            "join_notes": join_notes,
            "profile_url": LISTING_URL,
            "notes": " ".join(notes)
        })

    out = {
        "id": "usc-isi",
        "institution": "USC",
        "unit": "Information Sciences Institute (ISI)",
        "city": "Marina del Rey, CA",
        "checked_on": CHECKED_ON,
        "listing_urls": [LISTING_URL, CAREERS_URL],
        "labs": labs,
        "non_lab_people": []
    }
    out_path = ROOT / "data" / "sources" / "usc-isi.json"
    out_path.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    update_target_status("usc-isi", "partial", f"{len(labs)} named centers/labs on {CHECKED_ON}")
    print(f"Wrote {out_path} with {len(labs)} centers/labs; emails={sum(1 for l in labs if l['pi_email'])}, join_pages={sum(1 for l in labs if l['join_page_url'])}, people_pages={sum(1 for l in labs if l['members_page_url'])}")


if __name__ == "__main__":
    main()
