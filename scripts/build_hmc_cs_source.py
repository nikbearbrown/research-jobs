#!/usr/bin/env python3
"""Build data/sources/hmc-cs.json from cached Harvey Mudd College CS /faculty/ page."""
import json
import re
from pathlib import Path
from la_common import (
    ROOT, slugify, load_cached_soup, extract_emails, find_subpages,
    extract_join_notes, extract_summary, update_target_status, PHONE_RE
)

LISTING_URL = "https://www.hmc.edu/cs/faculty/"
CHECKED_ON = "2026-12-30"
NON_LAB_RE = re.compile(r"\b(emeritus|emerita|visiting|lecturer|adjunct|in memoriam)\b", re.I)


def main():
    soup = load_cached_soup(LISTING_URL)
    if soup is None:
        raise SystemExit("Missing cached HMC CS faculty page")
    main_el = soup.find("main") or soup
    labs = []
    non_lab = []
    seen = set()

    in_faculty = False
    for el in main_el.find_all(["h2", "h3", "h4"]):
        t = re.sub(r"\s+", " ", el.get_text(" ", strip=True))
        if t == "Faculty":
            in_faculty = True
            continue
        if t.startswith("Emeritus") or t == "Staff":
            in_faculty = False
            continue
        if not in_faculty or el.name not in ("h3", "h4"):
            continue

        pi_name = re.sub(r"\s+(?:POM\s+)?[’']\d{2}$", "", t).strip()
        blk = el.parent
        lines = [ln.strip() for ln in blk.get_text("\n", strip=True).splitlines() if ln.strip()]
        pi_title = lines[1] if len(lines) > 1 else None
        emails = extract_emails(blk, "hmc.edu")
        pi_email = emails[0] if emails else None
        phone_m = PHONE_RE.search(blk.get_text(" ", strip=True))
        phone = phone_m.group(0) if phone_m else None
        loc = next((ln for ln in lines if "McGregor" in ln or "Olin" in ln or "Sprague" in ln), None)

        site_url = None
        for a in blk.find_all("a", href=True):
            href = a["href"].strip()
            if href.startswith("http") and "hmc.edu/cs/faculty" not in href:
                site_url = href
                break

        if pi_title and NON_LAB_RE.search(pi_title):
            non_lab.append({"name": pi_name, "title": pi_title, "email": pi_email, "why": f"Non-PI / emeritus / visiting title ({pi_title})"})
            continue

        if not site_url:
            non_lab.append({"name": pi_name, "title": pi_title or "", "email": pi_email, "why": "No research/lab website linked on HMC CS faculty page; not inferred from faculty title alone"})
            continue

        lab_id = f"hmc-cs-{slugify(pi_name)}"
        if lab_id in seen:
            continue
        seen.add(lab_id)

        site_soup = load_cached_soup(site_url)
        people_u, join_u = find_subpages(site_soup, site_url) if site_soup else (None, None)
        join_notes, accepting = extract_join_notes(load_cached_soup(join_u) if join_u else site_soup)

        labs.append({
            "id": lab_id,
            "kind": "research-lab",
            "lab_name": f"{pi_name.split()[-1]} Lab",
            "pi_name": pi_name,
            "pi_title": pi_title,
            "pi_email": pi_email,
            "accepting_grad_students": accepting,
            "lab_website": site_url,
            "location": loc,
            "phone": phone,
            "admin_name": None,
            "admin_email": None,
            "research_summary": extract_summary(site_soup),
            "member_count": None,
            "member_breakdown": None,
            "members_page_url": people_u,
            "join_page_url": join_u,
            "join_notes": join_notes,
            "profile_url": LISTING_URL,
            "notes": "Listed on official HMC CS faculty directory with personal/research website; member_count null pending verified current-only roster count."
        })

    out = {
        "id": "hmc-cs",
        "institution": "Harvey Mudd College",
        "unit": "Department of Computer Science",
        "city": "Claremont, CA",
        "checked_on": CHECKED_ON,
        "listing_urls": [LISTING_URL],
        "labs": labs,
        "non_lab_people": non_lab
    }
    out_path = ROOT / "data" / "sources" / "hmc-cs.json"
    out_path.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    update_target_status("hmc-cs", "partial", f"{len(labs)} labs + {len(non_lab)} non-lab faculty on {CHECKED_ON}")
    print(f"hmc-cs: {len(labs)} labs, {len(non_lab)} non_lab_people | emails={sum(1 for l in labs if l['pi_email'])} | sites={sum(1 for l in labs if l['lab_website'])}")


if __name__ == "__main__":
    main()
