#!/usr/bin/env python3
"""Build Cedars-Sinai Research Laboratories source JSON from cached official /research/labs.html directory."""
import json
import re
import urllib.parse
from la_common import ROOT, slugify, load_cached_soup, update_target_status

CHECKED_ON = "2026-12-30"
LISTING_URL = "https://www.cedars-sinai.org/research/labs.html"


def main():
    soup = load_cached_soup(LISTING_URL)
    if soup is None:
        raise SystemExit(f"Missing cached listing: {LISTING_URL}")

    by_url = {}
    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        if "/research/labs/" not in href or href.rstrip("/").endswith("/research/labs.html"):
            continue
        u = urllib.parse.urljoin(LISTING_URL, href).split("#")[0].split("?")[0]
        lbl = re.sub(r"\s+", " ", a.get_text(" ", strip=True)).strip()
        if not lbl or len(lbl) < 3:
            continue
        by_url.setdefault(u, lbl)

    labs = []
    seen_ids = set()
    for u, pi_name in sorted(by_url.items(), key=lambda x: x[1].lower()):
        # Clean any trailing "Lab" if present in link label
        clean_pi = re.sub(r"\s+Lab(oratory)?$", "", pi_name, flags=re.I).strip()
        last = clean_pi.split()[-1]
        lab_name = pi_name if re.search(r"\b(Lab|Laboratory|Group|Center|Core)\b", pi_name, re.I) else f"{last} Lab"
        lab_id = f"cedars-sinai-{slugify(clean_pi)}"
        if lab_id in seen_ids:
            slug_u = slugify(u.rsplit("/", 1)[-1].replace(".html", ""))
            lab_id = f"cedars-sinai-{slug_u}"
        seen_ids.add(lab_id)

        labs.append({
            "id": lab_id,
            "kind": "research-lab",
            "lab_name": lab_name,
            "pi_name": clean_pi,
            "pi_title": None,
            "pi_email": None,
            "accepting_grad_students": None,
            "lab_website": u,
            "location": None,
            "phone": None,
            "admin_name": None,
            "admin_email": None,
            "research_summary": None,
            "member_count": None,
            "member_breakdown": None,
            "members_page_url": None,
            "join_page_url": None,
            "join_notes": None,
            "profile_url": u,
            "notes": "Listed in official Cedars-Sinai Research Laboratories directory (https://www.cedars-sinai.org/research/labs.html) on 2026-12-30. Individual lab pages timed out on Playwright networkidle (30s) and returned empty via plain HTTP; contact/summary/size left null."
        })

    out = {
        "id": "cedars-sinai-research-labs",
        "institution": "Cedars-Sinai Medical Center",
        "unit": "Research Laboratories",
        "city": "Los Angeles, CA",
        "checked_on": CHECKED_ON,
        "listing_urls": [LISTING_URL],
        "labs": labs,
        "non_lab_people": []
    }
    p = ROOT / "data" / "sources" / "cedars-sinai-research-labs.json"
    p.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    update_target_status("cedars-sinai-research-labs", "partial", f"{len(labs)} named labs from official directory on {CHECKED_ON}; individual pages timed out")
    print(f"cedars-sinai-research-labs: {len(labs)} labs")


if __name__ == "__main__":
    main()
