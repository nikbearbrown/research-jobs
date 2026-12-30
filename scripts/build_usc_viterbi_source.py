#!/usr/bin/env python3
"""Build USC Viterbi department source JSON (e.g., usc-bme) from cached directory + profile + lab pages.

Usage:
    python3 scripts/build_usc_viterbi_source.py bme
"""
import json
import re
import sys
import urllib.parse
from pathlib import Path
from bs4 import BeautifulSoup
from la_common import (
    ROOT, slugify, load_cached_soup, extract_emails, find_subpages,
    extract_join_notes, extract_summary, update_target_status, PHONE_RE
)

CHECKED_ON = "2026-12-30"

DEPTS = {
    "bme": {
        "id": "usc-bme",
        "unit": "Alfred E. Mann Department of Biomedical Engineering",
        "listing_url": "https://bme.usc.edu/directory/faculty/",
    },
    "cs": {
        "id": "usc-cs",
        "unit": "Thomas Lord Department of Computer Science",
        "listing_url": "https://www.cs.usc.edu/directory/faculty/",
        "dedup_against": ["usc-bme", "usc-ece"],
    },
    "ece": {
        "id": "usc-ece",
        "unit": "Ming Hsieh Department of Electrical and Computer Engineering",
        "listing_url": "https://minghsiehece.usc.edu/directory/faculty/",
    },
}

NON_LAB_TITLE_RE = re.compile(r"\b(emeritus|emerita|lecturer|adjunct|practice|teaching|part-time|instructional|visiting)\b", re.I)
LAB_NAME_PATTERNS = [
    re.compile(r"\b(?:the\s+)?(Laboratory for [A-Z][A-Za-z0-9&\-/ ]{2,55})\b"),
    re.compile(r"\b(?:the\s+)?([A-Z][A-Za-z0-9&\-/ ]{2,50}?(?:Lab|Laboratory|Research Group))\b"),
]


def detect_lab_name(pi_name: str, bio: str | None, has_site: bool) -> str | None:
    if bio:
        for pat in LAB_NAME_PATTERNS:
            m = pat.search(bio)
            if m:
                cand = m.group(1).strip()
                if 5 <= len(cand) <= 65 and not re.match(r"^(USC|University|Harvard|MIT|Stanford|Wyss|His|Her|Their|The)\b", cand):
                    return cand
    last = pi_name.split()[-1]
    if has_site or (bio and re.search(r"\b(research group|his lab|her lab|their lab|laboratory)\b", bio, re.I)):
        return f"{last} Lab"
    return None


def build_dept(key: str):
    cfg = DEPTS[key]
    listing_url = cfg["listing_url"]
    soup = load_cached_soup(listing_url)
    if soup is None:
        raise SystemExit(f"Missing cached listing: {listing_url}")

    existing_pis = {}
    for prev_id in cfg.get("dedup_against", []):
        prev_p = ROOT / "data" / "sources" / f"{prev_id}.json"
        if prev_p.exists():
            prev_d = json.loads(prev_p.read_text())
            for pl in prev_d.get("labs", []):
                if pl.get("pi_name"):
                    existing_pis[re.sub(r"\s+", " ", pl["pi_name"].lower()).strip()] = (prev_id, pl["id"])

    labs = []
    non_lab = []
    seen_ids = set()
    lab_sites = []

    seen_urls = set()
    for a in soup.find_all("a", href=True):
        if "/directory/faculty/profile/" not in a["href"]:
            continue
        prof_url = urllib.parse.urljoin(listing_url, a["href"])
        if prof_url in seen_urls:
            continue
        seen_urls.add(prof_url)

        prof_soup = load_cached_soup(prof_url)
        if prof_soup is None:
            continue
        main = prof_soup.find("main") or prof_soup
        h1 = main.find(["h1", "h2"])
        pi_name = re.sub(r"\s+", " ", h1.get_text(" ", strip=True)) if h1 else None
        if not pi_name:
            continue
        pi_key = re.sub(r"\s+", " ", pi_name.lower()).strip()
        if pi_key in existing_pis:
            prev_src, prev_lid = existing_pis[pi_key]
            non_lab.append({"name": pi_name, "title": "", "email": None, "why": f"cross-appointed; already recorded in {prev_src} ({prev_lid})"})
            continue

        # Title is usually the first short text block after h1
        lines = [ln.strip() for ln in main.get_text("\n", strip=True).splitlines() if ln.strip()]
        pi_title = lines[1] if len(lines) > 1 and len(lines[1]) < 240 else None

        # Emails, phone, office, research website
        emails = extract_emails(main, "usc.edu")
        pi_email = emails[0] if emails else None
        phone_m = PHONE_RE.search(" ".join(lines[:25]))
        phone = phone_m.group(0) if phone_m else None

        lab_website = None
        for la in main.find_all("a", href=True):
            lbl = la.get_text(" ", strip=True).lower()
            href = la["href"].strip()
            if lbl in ("research website", "lab website", "laboratory website") and href.startswith("http") and "directory/faculty/profile" not in href:
                lab_website = href
                break

        # Bio / research summary
        bio = None
        for p in main.find_all("p"):
            t = re.sub(r"\s+", " ", p.get_text(" ", strip=True))
            if len(t) >= 80:
                bio = t
                break
        summary = None
        if bio:
            summary = bio[:280].rsplit(".", 1)[0] + "." if len(bio) > 280 else bio

        if pi_title and NON_LAB_TITLE_RE.search(pi_title):
            non_lab.append({"name": pi_name, "title": pi_title, "email": pi_email, "why": f"Non-PI / emeritus / teaching / adjunct title ({pi_title})"})
            continue

        lab_name = detect_lab_name(pi_name, bio, bool(lab_website))
        if not lab_name:
            non_lab.append({"name": pi_name, "title": pi_title or "", "email": pi_email, "why": "No research website or lab explicitly named on official USC profile; not inferred from title alone"})
            continue

        lab_id = f"{cfg['id']}-{slugify(pi_name)}"
        if lab_id in seen_ids:
            continue
        seen_ids.add(lab_id)

        if lab_website:
            lab_sites.append(lab_website)

        site_soup = load_cached_soup(lab_website) if lab_website else None
        people_u, join_u = find_subpages(site_soup, lab_website) if site_soup and lab_website else (None, None)
        join_soup = load_cached_soup(join_u) if join_u else None
        join_notes, accepting = extract_join_notes(join_soup or site_soup)
        if join_notes and not join_u and lab_website:
            join_u = lab_website
        if not pi_email and site_soup:
            se = extract_emails(site_soup, "usc.edu")
            if se:
                pi_email = se[0]

        notes = []
        if lab_website and site_soup is None:
            notes.append("Lab website unavailable via static HTTP fetch on 2026-12-30; member_count null.")
        elif people_u:
            notes.append("People page cached; member_count null pending verified current-only roster count.")
        else:
            notes.append("No verified current-only roster count in sources checked; member_count null.")

        labs.append({
            "id": lab_id,
            "kind": "research-lab",
            "lab_name": lab_name,
            "pi_name": pi_name,
            "pi_title": pi_title,
            "pi_email": pi_email,
            "accepting_grad_students": accepting,
            "lab_website": lab_website,
            "location": None,
            "phone": phone,
            "admin_name": None,
            "admin_email": None,
            "research_summary": summary,
            "member_count": None,
            "member_breakdown": None,
            "members_page_url": people_u,
            "join_page_url": join_u,
            "join_notes": join_notes,
            "profile_url": prof_url,
            "notes": " ".join(notes)
        })

    out = {
        "id": cfg["id"],
        "institution": "USC",
        "unit": cfg["unit"],
        "city": "Los Angeles, CA",
        "checked_on": CHECKED_ON,
        "listing_urls": [listing_url],
        "labs": labs,
        "non_lab_people": non_lab
    }
    out_path = ROOT / "data" / "sources" / f"{cfg['id']}.json"
    out_path.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    update_target_status(cfg["id"], "partial", f"{len(labs)} labs + {len(non_lab)} non-lab faculty on {CHECKED_ON}")
    print(f"{cfg['id']}: {len(labs)} labs, {len(non_lab)} non_lab_people | emails={sum(1 for l in labs if l['pi_email'])} | sites={sum(1 for l in labs if l['lab_website'])} | join={sum(1 for l in labs if l['join_page_url'])}")
    return lab_sites


if __name__ == "__main__":
    keys = sys.argv[1:] or ["bme"]
    sites = []
    for k in keys:
        sites.extend(build_dept(k))
    Path("/tmp/usc-lab-sites.txt").write_text("\n".join(sorted(set(sites))) + "\n")
    print(f"Wrote {len(set(sites))} unique USC lab site URLs to /tmp/usc-lab-sites.txt")
