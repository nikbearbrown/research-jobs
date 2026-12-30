#!/usr/bin/env python3
"""Build Caltech division source JSON files from cached /people/faculty and /people/<slug> pages.

Usage:
    python3 scripts/build_caltech_division.py cms bbe
"""
import json
import re
import sys
import urllib.parse
from pathlib import Path
from bs4 import BeautifulSoup
from la_common import (
    ROOT, slugify, load_cached_soup, decode_cfemail, extract_emails,
    find_subpages, extract_join_notes, extract_summary, update_target_status, PHONE_RE
)

CHECKED_ON = "2026-12-30"

DIVISIONS = {
    "cms": {
        "id": "caltech-cms",
        "unit": "Department of Computing + Mathematical Sciences",
        "listing_url": "https://www.cms.caltech.edu/people/faculty",
        "careers_url": "https://www.cms.caltech.edu/about/positions-available",
    },
    "bbe": {
        "id": "caltech-bbe",
        "unit": "Division of Biology and Biological Engineering",
        "listing_url": "https://www.bbe.caltech.edu/people/faculty",
        "careers_url": "https://www.bbe.caltech.edu/about/jobs",
    },
    "pma": {
        "id": "caltech-pma",
        "unit": "Division of Physics, Mathematics and Astronomy",
        "listing_url": "https://pma.caltech.edu/people/faculty",
        "careers_url": "https://pma.caltech.edu/about/positions-available",
        "dedup_against": ["caltech-cms", "caltech-bbe"],
    },
    "eas": {
        "id": "caltech-eas",
        "unit": "Division of Engineering and Applied Science",
        "listing_url": "https://www.eas.caltech.edu/people/faculty",
        "careers_url": "https://www.eas.caltech.edu/about/positions-available",
        "dedup_against": ["caltech-cms", "caltech-bbe", "caltech-pma"],
    },
    "gps": {
        "id": "caltech-gps",
        "unit": "Division of Geological and Planetary Sciences",
        "listing_url": "https://www.gps.caltech.edu/people/professorial-faculty",
        "careers_url": "https://www.gps.caltech.edu/about/positions-available",
        "dedup_against": ["caltech-cms", "caltech-bbe", "caltech-pma", "caltech-eas"],
    },
    "hss": {
        "id": "caltech-hss",
        "unit": "Division of the Humanities and Social Sciences",
        "listing_url": "https://www.hss.caltech.edu/people/professorial-faculty",
        "careers_url": "https://www.hss.caltech.edu/about/positions-available",
        "dedup_against": ["caltech-cms", "caltech-bbe", "caltech-pma", "caltech-eas", "caltech-gps"],
    },
}

NON_LAB_TITLE_RE = re.compile(r"\b(emeritus|emerita|lecturer|teaching professor|instructor|visiting|adjunct|in memoriam)\b", re.I)
LAB_NAME_PATTERNS = [
    re.compile(r"\bThe\s+([A-Z][A-Za-z0-9&\-/ ]{2,55}?(?:Lab|Laboratory|Group|Center|Institute))\b"),
    re.compile(r"\b([A-Z][A-Za-z0-9&\-]{2,30}\s+(?:Lab|Laboratory|Research Group))\b"),
]


def parse_caltech_sidebar(soup: BeautifulSoup):
    """Extract PI email, phone, location, admin name, admin email, and website links from Caltech profile."""
    info = {
        "pi_email": None,
        "phone": None,
        "location": None,
        "admin_name": None,
        "admin_email": None,
        "research_website": None,
        "personal_website": None,
    }
    if soup is None:
        return info
    main = soup.find("main") or soup
    # Find sidebar / contact block text
    for a in main.find_all("a", href=True):
        lbl = a.get_text(" ", strip=True).lower()
        href = a["href"].strip()
        if lbl == "research website" and href.startswith("http"):
            info["research_website"] = href
        elif lbl == "personal website" and href.startswith("http"):
            info["personal_website"] = href

    # Decode all data-cfemail in order along with their surrounding text
    cf_els = main.select("[data-cfemail]")
    decoded_emails = []
    for el in cf_els:
        dec = decode_cfemail(el.get("data-cfemail", ""))
        if dec and "@" in dec:
            decoded_emails.append((dec.lower(), el))

    # Inspect text blocks for Administrative Assistant section
    full_txt = main.get_text("\n", strip=True)
    lines = [ln.strip() for ln in full_txt.splitlines() if ln.strip()]

    in_admin = False
    for i, ln in enumerate(lines[:60]):
        low = ln.lower()
        if "administrative assistant" in low or "assistant:" in low:
            in_admin = True
            continue
        if low.startswith("home") or low.startswith("hss home") or low.startswith("profile"):
            break
        if not in_admin:
            if low == "phone:" and i + 1 < len(lines):
                m = PHONE_RE.search(lines[i + 1])
                if m:
                    info["phone"] = m.group(0)
            elif low in ("office:", "location:", "mail code:") and i + 1 < len(lines):
                info["location"] = lines[i + 1][:80]
        else:
            if low == "name:" and i + 1 < len(lines) and not info["admin_name"]:
                cand = lines[i + 1]
                if not cand.lower().startswith(("email", "phone", "research")):
                    info["admin_name"] = cand[:80]

    # Assign each decoded email strictly by whether it belongs to the Administrative Assistant block
    for dec_email, el in decoded_emails:
        # Walk up a few parents to see if this email is inside an admin/assistant block
        is_admin_el = False
        cur = el
        for _ in range(4):
            if cur is None:
                break
            cls = " ".join(cur.get("class", [])).lower()
            txt_p = cur.get_text(" ", strip=True).lower()
            if "admin" in cls or "assistant" in cls or "administrative assistant" in txt_p[:80]:
                is_admin_el = True
                break
            cur = cur.parent
        if is_admin_el:
            if not info["admin_email"]:
                info["admin_email"] = dec_email
        else:
            if not info["pi_email"]:
                info["pi_email"] = dec_email

    return info


def extract_profile_overview(soup: BeautifulSoup) -> str | None:
    if soup is None:
        return None
    main = soup.find("main") or soup
    # Find paragraphs inside main content (skip short degree/bio lines)
    paras = []
    for p in main.find_all("p"):
        t = re.sub(r"\s+", " ", p.get_text(" ", strip=True))
        if len(t) < 60:
            continue
        if re.match(r"^(B\.[AS]|M\.S|Ph\.D|Caltech)", t):
            continue
        paras.append(t)
    if not paras:
        return None
    txt = paras[0]
    if len(txt) > 280:
        cut = txt[:280].rsplit(".", 1)[0]
        txt = (cut + ".") if len(cut) > 60 else (txt[:277] + "...")
    return txt


def detect_lab_name(pi_name: str, overview: str | None, has_site: bool) -> str | None:
    if overview:
        for pat in LAB_NAME_PATTERNS:
            m = pat.search(overview)
            if m:
                cand = m.group(1).strip()
                if 4 <= len(cand) <= 65 and not cand.lower().startswith(("caltech ", "the ")):
                    return cand
    last = pi_name.split()[-1]
    if has_site or (overview and re.search(r"\b(lab|laboratory|research group|our group|his group|her group|their group)\b", overview, re.I)):
        return f"{last} Lab"
    return None


def build_division(key: str):
    cfg = DIVISIONS[key]
    listing_url = cfg["listing_url"]
    soup = load_cached_soup(listing_url)
    if soup is None:
        raise SystemExit(f"Missing cached listing for {key}: {listing_url}")

    existing_pis = {}
    existing_sites = {}
    for prev_id in cfg.get("dedup_against", []):
        prev_p = ROOT / "data" / "sources" / f"{prev_id}.json"
        if prev_p.exists():
            prev_d = json.loads(prev_p.read_text())
            for pl in prev_d.get("labs", []):
                if pl.get("pi_name"):
                    existing_pis[re.sub(r"\s+", " ", pl["pi_name"].lower()).strip()] = (prev_id, pl["id"])
                if pl.get("lab_website"):
                    existing_sites[pl["lab_website"].rstrip("/").lower()] = (prev_id, pl["id"])

    labs = []
    non_lab = []
    seen_ids = set()
    lab_sites_to_fetch = []

    for card in soup.select(".person-teaser"):
        links = [(a.get_text(" ", strip=True), a.get("href", "").strip()) for a in card.find_all("a", href=True)]
        prof_link = next((href for _, href in links if "/people/" in href), None)
        if not prof_link:
            continue
        profile_url = urllib.parse.urljoin(listing_url, prof_link).split("?")[0]
        name_el = card.find(["h2", "h3", "h4", "a"])
        pi_name = re.sub(r"\s+", " ", (links[0][0] if links else name_el.get_text(" ", strip=True))).strip()
        if not pi_name:
            continue
        pi_key = re.sub(r"\s+", " ", pi_name.lower()).strip()
        if pi_key in existing_pis:
            prev_src, prev_lid = existing_pis[pi_key]
            non_lab.append({"name": pi_name, "title": "", "email": None, "why": f"cross-appointed; already recorded in {prev_src} ({prev_lid})"})
            continue

        # Extract title from card text minus name and link labels
        card_lines = [ln.strip() for ln in card.get_text("\n", strip=True).splitlines() if ln.strip()]
        pi_title = None
        for ln in card_lines[1:]:
            if ln.lower() not in ("research website", "personal website", "website"):
                pi_title = ln
                break

        card_research_site = next((href for lbl, href in links if lbl.lower() == "research website" and href.startswith("http")), None)

        prof_soup = load_cached_soup(profile_url)
        sb = parse_caltech_sidebar(prof_soup)
        overview = extract_profile_overview(prof_soup)
        lab_website = card_research_site or sb["research_website"]

        # Check emeritus / teaching-only / non-lab
        if pi_title and NON_LAB_TITLE_RE.search(pi_title):
            non_lab.append({
                "name": pi_name,
                "title": pi_title,
                "email": sb["pi_email"],
                "why": f"Non-PI / emeritus / teaching title ({pi_title})"
            })
            continue

        lab_name = detect_lab_name(pi_name, overview, bool(lab_website))
        if not lab_name:
            non_lab.append({
                "name": pi_name,
                "title": pi_title or "",
                "email": sb["pi_email"],
                "why": "No research website or lab/group explicitly named on official Caltech profile; not inferred from faculty title alone"
            })
            continue

        lab_id = f"{cfg['id']}-{slugify(pi_name)}"
        if lab_id in seen_ids:
            continue
        seen_ids.add(lab_id)

        if lab_website:
            lab_sites_to_fetch.append(lab_website)

        # If lab website is already cached, enrich with people/join info
        site_soup = load_cached_soup(lab_website) if lab_website else None
        people_u, join_u = find_subpages(site_soup, lab_website) if site_soup and lab_website else (None, None)
        join_soup = load_cached_soup(join_u) if join_u else None
        join_notes, accepting = extract_join_notes(join_soup or site_soup)
        if not sb["pi_email"] and site_soup:
            se = extract_emails(site_soup, "caltech.edu")
            if se:
                sb["pi_email"] = se[0]
        if join_notes and not join_u and lab_website:
            join_u = lab_website

        notes_parts = []
        if prof_soup is None:
            notes_parts.append("Official Caltech profile page unavailable via static HTTP fetch on 2026-12-30.")
        if lab_website and site_soup is None:
            notes_parts.append("Lab website not yet fetched or unavailable via static HTTP; member_count null.")
        elif people_u:
            notes_parts.append("People page discovered on lab website; member_count null pending verified current-only roster count.")
        else:
            notes_parts.append("No verified current-only roster count in sources checked; member_count null.")

        labs.append({
            "id": lab_id,
            "kind": "research-lab",
            "lab_name": lab_name,
            "pi_name": pi_name,
            "pi_title": pi_title,
            "pi_email": sb["pi_email"],
            "accepting_grad_students": accepting,
            "lab_website": lab_website,
            "location": sb["location"],
            "phone": sb["phone"],
            "admin_name": sb["admin_name"],
            "admin_email": sb["admin_email"],
            "research_summary": overview,
            "member_count": None,
            "member_breakdown": None,
            "members_page_url": people_u,
            "join_page_url": join_u,
            "join_notes": join_notes,
            "profile_url": profile_url,
            "notes": " ".join(notes_parts)
        })

    out = {
        "id": cfg["id"],
        "institution": "Caltech",
        "unit": cfg["unit"],
        "city": "Pasadena, CA",
        "checked_on": CHECKED_ON,
        "listing_urls": [listing_url],
        "labs": labs,
        "non_lab_people": non_lab
    }
    out_path = ROOT / "data" / "sources" / f"{cfg['id']}.json"
    out_path.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    update_target_status(cfg["id"], "partial", f"{len(labs)} labs + {len(non_lab)} non-lab faculty on {CHECKED_ON}")
    print(f"{cfg['id']}: {len(labs)} labs, {len(non_lab)} non_lab_people | emails={sum(1 for l in labs if l['pi_email'])} | admins={sum(1 for l in labs if l['admin_name'])} | sites={sum(1 for l in labs if l['lab_website'])} | join={sum(1 for l in labs if l['join_page_url'])}")
    return lab_sites_to_fetch


if __name__ == "__main__":
    keys = sys.argv[1:] or ["cms", "bbe"]
    all_sites = []
    for k in keys:
        all_sites.extend(build_division(k))
    Path("/tmp/caltech-lab-sites.txt").write_text("\n".join(sorted(set(all_sites))) + "\n")
    print(f"Wrote {len(set(all_sites))} unique Caltech lab site URLs to /tmp/caltech-lab-sites.txt")
