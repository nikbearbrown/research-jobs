#!/usr/bin/env python3
"""Build LA Batch 3 source JSON files from cached official department directories:
- uci-bme (UC Irvine Biomedical Engineering)
- uci-eecs (UC Irvine Electrical Engineering and Computer Science)
- ucla-physics-astronomy (UCLA Physics & Astronomy)
- ucla-bioengineering (UCLA Bioengineering Research Labs)
- uci-chemistry (UC Irvine Chemistry)
"""
import json
import re
import urllib.parse
from pathlib import Path
from bs4 import BeautifulSoup
from la_common import (
    ROOT, slugify, load_cached_soup, extract_emails, update_target_status, PHONE_RE
)

CHECKED_ON = "2026-12-30"
NON_LAB_RE = re.compile(r"\b(emeritus|emerita|emeriti|lecturer|teaching professor|professor of teaching|adjunct|visiting|in memoriam|clinical professor|continuing lecturer)\b", re.I)


def clean_name(raw: str) -> str:
    s = re.sub(r",\s*(Ph\.?D\.?|M\.?D\.?|Sc\.?D\.?|Jr\.?|III|II|PE|FIEEE|FAIMBE).*$", "", raw, flags=re.I)
    s = re.sub(r"\s+", " ", s).strip(" ,")
    return s


def build_uci_eng_dept(source_id: str, unit: str, listing_url: str):
    soup = load_cached_soup(listing_url)
    if soup is None:
        raise SystemExit(f"Missing cached listing: {listing_url}")

    labs = []
    non_lab = []
    seen = set()

    for h4 in soup.find_all("h4"):
        a = h4.find("a", href=True)
        if not a or "/directory/" not in a["href"]:
            continue
        prof_url = urllib.parse.urljoin(listing_url, a["href"])
        if prof_url in seen:
            continue
        seen.add(prof_url)

        pi_name = clean_name(a.get_text(" ", strip=True))
        if not pi_name:
            continue

        # Walk up to card container that holds mailto or Research Interests
        card = h4.parent
        while card and card.parent and "Research Interests" not in card.get_text(" ") and not card.find("a", href=re.compile(r"^mailto:", re.I)):
            card = card.parent
            if card.name in ("body", "main"):
                break
        if card is None:
            card = h4.parent

        text = re.sub(r"\s+", " ", card.get_text(" ", strip=True))
        # Extract title: text between name and "Research Interests:" or "Email:"
        raw_name = a.get_text(" ", strip=True)
        after_name = text.split(raw_name, 1)[-1].strip()
        pi_title = None
        m_title = re.split(r"Research Interests:|Email:|Research Lab|Website", after_name, maxsplit=1)[0].strip(" ;|,.-")
        if m_title and len(m_title) < 220:
            pi_title = m_title

        summary = None
        m_ri = re.search(r"Research Interests:\s*(.+?)(?:Email:|Research Lab|Website|$)", text)
        if m_ri:
            ri = m_ri.group(1).strip(" ;|,")
            if ri:
                summary = (ri[:280].rsplit(",", 1)[0] + ".") if len(ri) > 280 else ri

        emails = extract_emails(card, "uci.edu")
        pi_email = emails[0] if emails else None

        lab_website = None
        for la in card.find_all("a", href=True):
            lbl = la.get_text(" ", strip=True).lower()
            href = la["href"].strip()
            if href.startswith("http") and ("lab" in lbl or "website" in lbl or "group" in lbl or "sites.uci.edu" in href or "faculty.sites.uci.edu" in href):
                lab_website = href
                break

        if pi_title and NON_LAB_RE.search(pi_title):
            non_lab.append({"name": pi_name, "title": pi_title, "email": pi_email, "why": "emeritus/teaching/adjunct title"})
            continue

        # Require explicit lab website OR research interests on official department faculty listing
        if not lab_website and not summary:
            non_lab.append({"name": pi_name, "title": pi_title, "email": pi_email, "why": "no lab website or research group evidence on directory"})
            continue

        last = pi_name.split()[-1]
        lab_id = f"{source_id}-{slugify(pi_name)}"
        labs.append({
            "id": lab_id,
            "kind": "research-lab",
            "lab_name": f"{last} Lab",
            "pi_name": pi_name,
            "pi_title": pi_title,
            "pi_email": pi_email,
            "accepting_grad_students": None,
            "lab_website": lab_website,
            "location": None,
            "phone": None,
            "admin_name": None,
            "admin_email": None,
            "research_summary": summary,
            "member_count": None,
            "member_breakdown": None,
            "members_page_url": None,
            "join_page_url": None,
            "join_notes": None,
            "profile_url": prof_url,
            "notes": f"Collected from official {unit} faculty directory on {CHECKED_ON}; member_count null pending verified current-only roster."
        })

    out = {
        "id": source_id,
        "institution": "UC Irvine",
        "unit": unit,
        "city": "Irvine, CA",
        "checked_on": CHECKED_ON,
        "listing_urls": [listing_url],
        "labs": labs,
        "non_lab_people": non_lab,
    }
    p = ROOT / "data" / "sources" / f"{source_id}.json"
    p.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    update_target_status(source_id, "partial", f"{len(labs)} labs + {len(non_lab)} non-lab from {listing_url} on {CHECKED_ON}")
    print(f"{source_id}: {len(labs)} labs, {len(non_lab)} non_lab | emails={sum(1 for l in labs if l['pi_email'])} | sites={sum(1 for l in labs if l['lab_website'])}")


def build_ucla_pa():
    listing_url = "https://www.pa.ucla.edu/faculty.html"
    soup = load_cached_soup(listing_url)
    if soup is None:
        raise SystemExit(f"Missing cached listing: {listing_url}")

    labs = []
    non_lab = []
    seen = set()

    for tr in soup.select("table tr"):
        h5 = tr.find("h5")
        if not h5:
            continue
        pi_name = clean_name(h5.get_text(" ", strip=True))
        if not pi_name or pi_name in seen:
            continue
        seen.add(pi_name)

        p_tag = tr.find("p")
        lines = [re.sub(r"\s+", " ", ln).strip() for ln in (p_tag.get_text("\n") if p_tag else "").splitlines() if ln.strip()]
        pi_title = lines[0] if lines else None
        area = None
        location = None
        phone = None
        for ln in lines[1:]:
            if ln.startswith("Office:"):
                location = ln.replace("Office:", "").strip()
            elif ln.startswith("Phone:"):
                m = PHONE_RE.search(ln)
                phone = m.group(0) if m else ln.replace("Phone:", "").strip()
            elif ln.startswith("Email:") or ln.startswith("Website") or "@" in ln:
                continue
            elif not area and len(ln) < 120:
                area = ln

        emails = extract_emails(tr, "ucla.edu")
        pi_email = emails[0] if emails else None

        lab_website = None
        for a in tr.find_all("a", href=True):
            lbl = a.get_text(" ", strip=True).lower()
            href = a["href"].strip()
            if "website" in lbl and href.startswith("http"):
                lab_website = href
                break

        if pi_title and NON_LAB_RE.search(pi_title):
            non_lab.append({"name": pi_name, "title": pi_title, "email": pi_email, "why": "emeritus/teaching/adjunct title"})
            continue

        if not lab_website and not area:
            non_lab.append({"name": pi_name, "title": pi_title, "email": pi_email, "why": "no website or research area listed"})
            continue

        last = pi_name.split()[-1]
        lab_id = f"ucla-pa-{slugify(pi_name)}"
        labs.append({
            "id": lab_id,
            "kind": "research-lab",
            "lab_name": f"{last} Research Group",
            "pi_name": pi_name,
            "pi_title": pi_title,
            "pi_email": pi_email,
            "accepting_grad_students": None,
            "lab_website": lab_website,
            "location": location,
            "phone": phone,
            "admin_name": None,
            "admin_email": None,
            "research_summary": area,
            "member_count": None,
            "member_breakdown": None,
            "members_page_url": None,
            "join_page_url": None,
            "join_notes": None,
            "profile_url": listing_url,
            "notes": f"Collected from official UCLA Physics & Astronomy faculty directory on {CHECKED_ON}; member_count null pending verified current-only roster."
        })

    out = {
        "id": "ucla-physics-astronomy",
        "institution": "UCLA",
        "unit": "Department of Physics and Astronomy",
        "city": "Los Angeles, CA",
        "checked_on": CHECKED_ON,
        "listing_urls": [listing_url],
        "labs": labs,
        "non_lab_people": non_lab,
    }
    p = ROOT / "data" / "sources" / "ucla-physics-astronomy.json"
    p.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    update_target_status("ucla-physics-astronomy", "partial", f"{len(labs)} labs + {len(non_lab)} non-lab on {CHECKED_ON}")
    print(f"ucla-physics-astronomy: {len(labs)} labs, {len(non_lab)} non_lab | emails={sum(1 for l in labs if l['pi_email'])} | sites={sum(1 for l in labs if l['lab_website'])}")


def build_ucla_bioeng():
    listing_url = "https://www.bioeng.ucla.edu/research-labs-3/"
    soup = load_cached_soup(listing_url)
    if soup is None:
        raise SystemExit(f"Missing cached listing: {listing_url}")

    labs = []
    seen = set()
    for tr in soup.select("table tr")[1:]:
        tds = tr.find_all(["td", "th"])
        if len(tds) < 4:
            continue
        room = re.sub(r"\s+", " ", tds[0].get_text(" ", strip=True)) or None
        lab_name = re.sub(r"\s+", " ", tds[1].get_text(" ", strip=True)) or None
        pi_name = clean_name(re.sub(r"\s+", " ", tds[2].get_text(" ", strip=True)))
        web_a = tds[3].find("a", href=True)
        lab_website = web_a["href"].strip() if web_a and web_a["href"].strip().startswith("http") else None
        web_lbl = re.sub(r"\s+", " ", tds[3].get_text(" ", strip=True))
        if not pi_name:
            continue
        if not lab_name:
            lab_name = web_lbl if web_lbl and len(web_lbl) < 80 else f"{pi_name.split()[-1]} Lab"
        lab_id = f"ucla-bioeng-{slugify(pi_name)}"
        if lab_id in seen:
            continue
        seen.add(lab_id)
        labs.append({
            "id": lab_id,
            "kind": "research-lab",
            "lab_name": lab_name,
            "pi_name": pi_name,
            "pi_title": "Faculty, Department of Bioengineering",
            "pi_email": None,
            "accepting_grad_students": None,
            "lab_website": lab_website,
            "location": room,
            "phone": None,
            "admin_name": None,
            "admin_email": None,
            "research_summary": None,
            "member_count": None,
            "member_breakdown": None,
            "members_page_url": None,
            "join_page_url": None,
            "join_notes": None,
            "profile_url": listing_url,
            "notes": f"Collected from official UCLA Bioengineering Research Labs table ({listing_url}) on {CHECKED_ON}; member_count null pending verified current-only roster."
        })

    out = {
        "id": "ucla-bioengineering",
        "institution": "UCLA",
        "unit": "Department of Bioengineering",
        "city": "Los Angeles, CA",
        "checked_on": CHECKED_ON,
        "listing_urls": [listing_url],
        "labs": labs,
        "non_lab_people": [],
    }
    p = ROOT / "data" / "sources" / "ucla-bioengineering.json"
    p.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    update_target_status("ucla-bioengineering", "partial", f"{len(labs)} named labs from {listing_url} on {CHECKED_ON}")
    print(f"ucla-bioengineering: {len(labs)} labs | sites={sum(1 for l in labs if l['lab_website'])}")


def build_uci_chem():
    listing_url = "https://www.chem.uci.edu/people/faculty"
    soup = load_cached_soup(listing_url)
    if soup is None:
        raise SystemExit(f"Missing cached listing: {listing_url}")

    labs = []
    non_lab = []
    seen = set()

    for tr in soup.select("table tbody tr"):
        first_td = tr.select_one("td.views-field-field-name-first")
        last_td = tr.select_one("td.views-field-field-name-last")
        title_td = tr.select_one("td.views-field-field-job-title")
        if not first_td or not last_td:
            continue
        first = first_td.get_text(" ", strip=True)
        last = last_td.get_text(" ", strip=True)
        pi_name = clean_name(f"{first} {last}")
        if not pi_name or pi_name in seen:
            continue
        seen.add(pi_name)
        a = first_td.find("a", href=True) or last_td.find("a", href=True)
        prof_url = urllib.parse.urljoin(listing_url, a["href"]) if a else listing_url
        pi_title = title_td.get_text(" ", strip=True) if title_td else None

        # Grab remaining text columns (research area / phone / email if present)
        emails = extract_emails(tr, "uci.edu")
        pi_email = emails[0] if emails else None
        area_td = tr.select_one("td.views-field-field-research-areas, td.views-field-field-research-interest, td.views-field-field-specialization")
        area = re.sub(r"\s+", " ", area_td.get_text(" ", strip=True)) if area_td else None

        lab_website = None
        for la in tr.find_all("a", href=True):
            href = la["href"].strip()
            if href.startswith("http") and "chem.uci.edu/people/" not in href:
                lab_website = href
                break

        if pi_title and NON_LAB_RE.search(pi_title):
            non_lab.append({"name": pi_name, "title": pi_title, "email": pi_email, "why": "emeritus/teaching/adjunct title"})
            continue

        lab_id = f"uci-chem-{slugify(pi_name)}"
        labs.append({
            "id": lab_id,
            "kind": "research-lab",
            "lab_name": f"{last} Research Group",
            "pi_name": pi_name,
            "pi_title": pi_title,
            "pi_email": pi_email,
            "accepting_grad_students": None,
            "lab_website": lab_website,
            "location": None,
            "phone": None,
            "admin_name": None,
            "admin_email": None,
            "research_summary": area,
            "member_count": None,
            "member_breakdown": None,
            "members_page_url": None,
            "join_page_url": None,
            "join_notes": None,
            "profile_url": prof_url,
            "notes": f"Collected from official UCI Chemistry faculty directory ({listing_url}) on {CHECKED_ON}; member_count null pending verified current-only roster."
        })

    out = {
        "id": "uci-chemistry",
        "institution": "UC Irvine",
        "unit": "Department of Chemistry",
        "city": "Irvine, CA",
        "checked_on": CHECKED_ON,
        "listing_urls": [listing_url],
        "labs": labs,
        "non_lab_people": non_lab,
    }
    p = ROOT / "data" / "sources" / "uci-chemistry.json"
    p.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    update_target_status("uci-chemistry", "partial", f"{len(labs)} labs + {len(non_lab)} non-lab from {listing_url} on {CHECKED_ON}")
    print(f"uci-chemistry: {len(labs)} labs, {len(non_lab)} non_lab | emails={sum(1 for l in labs if l['pi_email'])} | sites={sum(1 for l in labs if l['lab_website'])}")


def main():
    build_uci_eng_dept("uci-bme", "Department of Biomedical Engineering", "https://engineering.uci.edu/dept/bme/people/faculty.php")
    build_uci_eng_dept("uci-eecs", "Department of Electrical Engineering and Computer Science", "https://engineering.uci.edu/dept/eecs/people/faculty.php")
    build_ucla_pa()
    build_ucla_bioeng()
    build_uci_chem()


if __name__ == "__main__":
    main()
