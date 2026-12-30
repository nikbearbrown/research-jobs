#!/usr/bin/env python3
"""Build UCLA Molecular, Cell and Developmental Biology (ucla-mcdb) source JSON from cached faculty pages."""
import json
import re
import urllib.parse
from pathlib import Path
from la_common import (
    ROOT, slugify, load_cached_soup, extract_emails, find_subpages,
    extract_join_notes, update_target_status, PHONE_RE
)

CHECKED_ON = "2026-12-30"
LISTING_URL = "https://www.mcdb.ucla.edu/faculty/"
NON_LAB_RE = re.compile(r"\b(emerit|lecturer|teaching|adjunct|visiting|academic coordinator)\b", re.I)


def main():
    soup = load_cached_soup(LISTING_URL)
    if soup is None:
        raise SystemExit(f"Missing cached listing: {LISTING_URL}")

    labs = []
    non_lab = []
    seen = set()
    lab_sites = []

    for a in soup.find_all("a", href=True):
        if "/faculty-member/" not in a["href"]:
            continue
        prof_url = urllib.parse.urljoin(LISTING_URL, a["href"])
        if prof_url in seen:
            continue
        seen.add(prof_url)

        psoup = load_cached_soup(prof_url)
        if psoup is None:
            continue
        main = psoup.find("main") or psoup.find("article") or psoup
        lines = [re.sub(r"\s+", " ", ln).strip() for ln in main.get_text("\n").splitlines() if ln.strip()]
        h1 = main.find(["h1", "h2"])
        pi_name = re.sub(r"\s+", " ", h1.get_text(" ", strip=True)).strip() if h1 else None
        if not pi_name:
            continue

        # Extract title (line containing Professor/Lecturer/etc.)
        pi_title = None
        for ln in lines[:25]:
            if re.search(r"\b(Professor|Lecturer|Chair|Investigator)\b", ln) and len(ln) < 120:
                pi_title = ln
                break

        # Extract email (excluding department footer address)
        emails = [e for e in extract_emails(main, "ucla.edu") if not e.startswith("undergradmcdb@")]
        pi_email = emails[0] if emails else None

        phone_m = PHONE_RE.search(" ".join(lines[:20]))
        phone = phone_m.group(0) if phone_m else None

        # Location (building/room line)
        location = None
        for ln in lines[:15]:
            if re.search(r"\b(Building|Hall|Center|TLSB|Terasaki|Boyer|BSRB|Life Sciences)\b", ln, re.I) and len(ln) < 90:
                location = ln
                break

        # Lab website (external non-journal, non-ucla-nav link)
        lab_website = None
        skip_hosts = ("nature.com", "sciencedirect.com", "wiley.com", "elifesciences.org", "plos.org", "biologists.com", "asm.org", "pubmed", "ncbi.nlm.nih.gov", "doi.org", "springer.com", "cell.com", "science.org", "pnas.org", "twitter.com", "x.com", "bsky.app", "scholar.google", "orcid.org", "mcdb.ucla.edu", "college.ucla.edu", "lifesciences.ucla.edu")
        for la in main.find_all("a", href=True):
            href = la["href"].strip()
            lbl = la.get_text(" ", strip=True).lower()
            if not href.startswith("http"):
                continue
            host = urllib.parse.urlparse(href).netloc.lower()
            if any(sh in host for sh in skip_hosts) or host in ("www.ucla.edu", "ucla.edu"):
                continue
            if "lab" in lbl or "website" in lbl or "group" in lbl or "lab" in host or ".github.io" in host or "wixsite" in host or "squarespace" in host:
                lab_website = href
                break

        # Research summary
        summary = None
        for p in main.find_all("p"):
            t = re.sub(r"\s+", " ", p.get_text(" ", strip=True))
            if len(t) >= 80 and not t.lower().startswith("by "):
                summary = (t[:280].rsplit(".", 1)[0] + ".") if len(t) > 280 else t
                break

        if pi_title and NON_LAB_RE.search(pi_title):
            non_lab.append({"name": pi_name, "title": pi_title, "email": pi_email, "why": "non-lab/emeritus/teaching title"})
            continue

        last = pi_name.split()[-1]
        lab_id = f"ucla-mcdb-{slugify(pi_name)}"
        if lab_website:
            lab_sites.append(lab_website)

        labs.append({
            "id": lab_id,
            "kind": "research-lab",
            "lab_name": f"{last} Lab",
            "pi_name": pi_name,
            "pi_title": pi_title,
            "pi_email": pi_email,
            "accepting_grad_students": None,
            "lab_website": lab_website,
            "location": location,
            "phone": phone,
            "admin_name": None,
            "admin_email": None,
            "research_summary": summary,
            "member_count": None,
            "member_breakdown": None,
            "members_page_url": None,
            "join_page_url": None,
            "join_notes": None,
            "profile_url": prof_url,
            "notes": "Collected from official UCLA MCDB faculty directory and profile on 2026-12-30; member_count null pending verified current-only roster."
        })

    out = {
        "id": "ucla-mcdb",
        "institution": "UCLA",
        "unit": "Department of Molecular, Cell and Developmental Biology",
        "city": "Los Angeles, CA",
        "checked_on": CHECKED_ON,
        "listing_urls": [LISTING_URL],
        "labs": labs,
        "non_lab_people": non_lab
    }
    p = ROOT / "data" / "sources" / "ucla-mcdb.json"
    p.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    update_target_status("ucla-mcdb", "partial", f"{len(labs)} labs + {len(non_lab)} non-lab on {CHECKED_ON}")
    print(f"ucla-mcdb: {len(labs)} labs, {len(non_lab)} non_lab | emails={sum(1 for l in labs if l['pi_email'])} | sites={sum(1 for l in labs if l['lab_website'])}")


if __name__ == "__main__":
    main()
