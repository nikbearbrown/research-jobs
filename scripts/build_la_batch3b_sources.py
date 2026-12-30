#!/usr/bin/env python3
"""Build LA Batch 3b source JSON files from cached official pages:
- usc-ict (USC Institute for Creative Technologies)
- ucla-mae (UCLA Mechanical and Aerospace Engineering)
- usc-keck-stem-cell (USC Stem Cell / Broad Center)
- hmri-pasadena (Huntington Medical Research Institutes)
- usc-chemistry (USC Dornsife Department of Chemistry)
- ucla-chemistry (UCLA Department of Chemistry & Biochemistry)
- nasa-jpl (NASA Jet Propulsion Laboratory Science Division groups/sections)
- ucla-luskin (UCLA Luskin School of Public Affairs research centers/labs)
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
    s = re.sub(r",\s*(Ph\.?D\.?|M\.?D\.?|Sc\.?D\.?|Jr\.?|III|II|PE|FIEEE|FAIMBE|MPH|MS|MA).*$", "", raw, flags=re.I)
    s = re.sub(r"\s+", " ", s).strip(" ,")
    return s


def build_usc_ict():
    listing_url = "https://ict.usc.edu/research/labs-groups/"
    soup = load_cached_soup(listing_url)
    if soup is None:
        raise SystemExit(f"Missing cached listing: {listing_url}")
    for tag in soup(["header", "nav", "footer", "script", "style"]):
        tag.decompose()
    labs = []
    seen = set()
    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        if "/research/labs-groups/" not in href or href.rstrip("/") == listing_url.rstrip("/"):
            continue
        absu = urllib.parse.urljoin(listing_url, href)
        if absu in seen:
            continue
        name = re.sub(r"\s+", " ", a.get_text(" ", strip=True))
        if not name or len(name) < 3:
            continue
        seen.add(absu)
        labs.append({
            "id": f"usc-ict-{slugify(name)}",
            "kind": "research-lab",
            "lab_name": name,
            "pi_name": None,
            "pi_title": None,
            "pi_email": None,
            "accepting_grad_students": None,
            "lab_website": absu,
            "location": "Playa Vista, Los Angeles, CA",
            "phone": None,
            "admin_name": None,
            "admin_email": None,
            "research_summary": None,
            "member_count": None,
            "member_breakdown": None,
            "members_page_url": None,
            "join_page_url": "https://ict.usc.edu/about-us/careers/",
            "join_notes": "General ICT careers page (not a dated lab opening).",
            "profile_url": absu,
            "notes": f"Collected from official USC ICT Labs & Groups directory ({listing_url}) on {CHECKED_ON}; member_count null pending individual lab roster verification."
        })
    out = {
        "id": "usc-ict",
        "institution": "USC",
        "unit": "Institute for Creative Technologies (ICT)",
        "city": "Los Angeles, CA",
        "checked_on": CHECKED_ON,
        "listing_urls": [listing_url],
        "labs": labs,
        "non_lab_people": [],
    }
    (ROOT / "data" / "sources" / "usc-ict.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    update_target_status("usc-ict", "partial", f"{len(labs)} named labs from {listing_url} on {CHECKED_ON}")
    print(f"usc-ict: {len(labs)} labs")


def build_ucla_mae():
    listing_url = "https://www.mae.ucla.edu/laboratories/"
    soup = load_cached_soup(listing_url)
    if soup is None:
        raise SystemExit(f"Missing cached listing: {listing_url}")
    labs = []
    seen = set()
    # Top index list links to /laboratories/#ANCHOR followed by (PI Last Name)
    # Detailed blocks start at <a name="ANCHOR">
    for anchor in soup.find_all("a", attrs={"name": True}):
        aname = anchor["name"].strip()
        if not aname or aname in ("top",):
            continue
        p = anchor.parent
        # Collect following siblings until next anchor or hr
        sibs = []
        cur = p.find_next_sibling()
        while cur is not None:
            if cur.find("a", attrs={"name": True}) or cur.name == "hr":
                break
            sibs.append(cur)
            if len(sibs) >= 8:
                break
            cur = cur.find_next_sibling()
        if not sibs:
            continue
        # First heading or bold text is lab name
        block_text = "\n".join(s.get_text("\n", strip=True) for s in sibs)
        lines = [re.sub(r"\s+", " ", ln).strip() for ln in block_text.splitlines() if ln.strip()]
        if not lines:
            continue
        lab_name = lines[0]
        if len(lab_name) > 120 or lab_name.lower().startswith("back to top"):
            continue
        pi_name = None
        location = None
        summary_parts = []
        lab_website = None
        for s in sibs:
            for a in s.find_all("a", href=True):
                href = a["href"].strip()
                if href.startswith("http") and "mae.ucla.edu/laboratories" not in href and not lab_website:
                    lab_website = href
        for ln in lines[1:]:
            if re.match(r"^(Director|Principal Investigator|Faculty|PI|Lead|Professor)s?:", ln, re.I):
                pi_name = clean_name(re.sub(r"^(Director|Principal Investigator|Faculty|PI|Lead|Professor)s?:\s*", "", ln, flags=re.I))
            elif re.match(r"^(Location|Room|Lab Room):", ln, re.I):
                location = re.sub(r"^(Location|Room|Lab Room):\s*", "", ln, flags=re.I)
            elif len(ln) >= 40 and not ln.lower().startswith(("back to top", "website:", "http")):
                summary_parts.append(ln)
        summary = None
        if summary_parts:
            raw_s = " ".join(summary_parts)
            summary = (raw_s[:280].rsplit(".", 1)[0] + ".") if len(raw_s) > 280 else raw_s
        lid = f"ucla-mae-{slugify(lab_name)}"
        if lid in seen:
            continue
        seen.add(lid)
        labs.append({
            "id": lid,
            "kind": "research-lab",
            "lab_name": lab_name,
            "pi_name": pi_name,
            "pi_title": "Faculty, Mechanical and Aerospace Engineering" if pi_name else None,
            "pi_email": None,
            "accepting_grad_students": None,
            "lab_website": lab_website,
            "location": location,
            "phone": None,
            "admin_name": None,
            "admin_email": None,
            "research_summary": summary,
            "member_count": None,
            "member_breakdown": None,
            "members_page_url": None,
            "join_page_url": None,
            "join_notes": None,
            "profile_url": f"{listing_url}#{aname}",
            "notes": f"Collected from official UCLA MAE Research Labs directory ({listing_url}) on {CHECKED_ON}; member_count null pending verified current-only roster."
        })
    out = {
        "id": "ucla-mae",
        "institution": "UCLA",
        "unit": "Department of Mechanical and Aerospace Engineering",
        "city": "Los Angeles, CA",
        "checked_on": CHECKED_ON,
        "listing_urls": [listing_url],
        "labs": labs,
        "non_lab_people": [],
    }
    (ROOT / "data" / "sources" / "ucla-mae.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    update_target_status("ucla-mae", "partial", f"{len(labs)} named labs from {listing_url} on {CHECKED_ON}")
    print(f"ucla-mae: {len(labs)} labs | pis={sum(1 for l in labs if l['pi_name'])} | sites={sum(1 for l in labs if l['lab_website'])}")


def build_usc_keck_stem_cell():
    urls = [
        "https://stemcell.keck.usc.edu/research/department-faculty/",
        "https://stemcell.keck.usc.edu/research/center-faculty/",
    ]
    labs = []
    non_lab = []
    seen = set()
    for u in urls:
        soup = load_cached_soup(u)
        if soup is None:
            continue
        for card in soup.select("div.item-content"):
            title_div = card.select_one("div.item-title")
            if not title_div:
                continue
            a = title_div.find("a", href=True)
            if not a:
                continue
            pi_name = clean_name(a.get_text(" ", strip=True))
            if not pi_name or pi_name in seen:
                continue
            seen.add(pi_name)
            lab_website = a["href"].strip() if a["href"].strip().startswith("http") else None
            postdoc_a = title_div.select_one("a.person-postdocs")
            join_url = postdoc_a["href"].strip() if postdoc_a and postdoc_a.get("href") else None
            join_notes = "Official USC Stem Cell directory lists 'Recruiting Postdocs' (no posting date/deadline)." if join_url else None
            pos_div = card.select_one("div.position")
            pi_title = re.sub(r"\s+", " ", pos_div.get_text(" ", strip=True)) if pos_div else None
            sum_div = card.select_one("div.person-summary")
            summary = re.sub(r"\s+", " ", sum_div.get_text(" ", strip=True)) if sum_div else None
            if summary and len(summary) > 280:
                summary = summary[:280].rsplit(".", 1)[0] + "."
            if pi_title and NON_LAB_RE.search(pi_title):
                non_lab.append({"name": pi_name, "title": pi_title, "email": None, "why": "emeritus/teaching/adjunct title"})
                continue
            last = pi_name.split()[-1]
            labs.append({
                "id": f"usc-stemcell-{slugify(pi_name)}",
                "kind": "research-lab",
                "lab_name": f"{last} Lab",
                "pi_name": pi_name,
                "pi_title": pi_title,
                "pi_email": None,
                "accepting_grad_students": None,
                "lab_website": lab_website,
                "location": "Los Angeles, CA",
                "phone": None,
                "admin_name": None,
                "admin_email": None,
                "research_summary": summary,
                "member_count": None,
                "member_breakdown": None,
                "members_page_url": None,
                "join_page_url": join_url,
                "join_notes": join_notes,
                "profile_url": u,
                "notes": f"Collected from official USC Stem Cell faculty directory ({u}) on {CHECKED_ON}; member_count null pending verified current-only roster."
            })
    out = {
        "id": "usc-keck-stem-cell",
        "institution": "USC",
        "unit": "Department of Stem Cell Biology and Regenerative Medicine (Broad Center)",
        "city": "Los Angeles, CA",
        "checked_on": CHECKED_ON,
        "listing_urls": urls,
        "labs": labs,
        "non_lab_people": non_lab,
    }
    (ROOT / "data" / "sources" / "usc-keck-stem-cell.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    update_target_status("usc-keck-stem-cell", "partial", f"{len(labs)} labs ({sum(1 for l in labs if l['join_page_url'])} recruiting postdocs) on {CHECKED_ON}")
    print(f"usc-keck-stem-cell: {len(labs)} labs, {len(non_lab)} non_lab | sites={sum(1 for l in labs if l['lab_website'])} | join={sum(1 for l in labs if l['join_page_url'])}")


def build_hmri():
    lab_pages = [
        ("Cardiovascular Research Laboratory", "https://hmri.org/Cardiovascular-Research-Laboratory"),
        ("Cardiovascular Signaling Laboratory", "https://hmri.org/Cardiovascular-Signaling-Laboratory"),
        ("Neuro-Cardio-Immunology Laboratory", "https://hmri.org/Neuro-Cardio-Immunology-Laboratory"),
        ("Brain Development Laboratory", "https://hmri.org/Brain-Development-Laboratory"),
        ("Cognition and Brain Integration Laboratory", "https://hmri.org/Cognition-and-Brain-Integration-Laboratory"),
        ("Biomarkers and Neuro-disease Mechanism Laboratory", "https://hmri.org/Biomarkers-and-Neuro-disease-Mechanism-Laboratory"),
    ]
    labs = []
    for default_name, url in lab_pages:
        soup = load_cached_soup(url)
        if soup is None:
            continue
        for tag in soup(["header", "nav", "footer", "script", "style"]):
            tag.decompose()
        main = soup.find("main") or soup.body or soup
        lines = [re.sub(r"\s+", " ", ln).strip() for ln in main.get_text("\n").splitlines() if ln.strip()]
        pi_name = None
        pi_title = None
        for i, ln in enumerate(lines[:25]):
            if re.search(r",\s*(Ph\.?D|M\.?D)", ln, re.I) and len(ln) < 80:
                pi_name = clean_name(ln)
                if i + 1 < len(lines) and len(lines[i+1]) < 120:
                    pi_title = lines[i+1]
                break
        team_url = None
        join_url = None
        for a in main.find_all("a", href=True):
            lbl = a.get_text(" ", strip=True).lower()
            absu = urllib.parse.urljoin(url, a["href"].strip())
            if lbl == "team" or "/team-" in absu.lower():
                team_url = absu
            elif "internship" in lbl or "education-programs" in absu.lower() or "careers" in absu.lower():
                join_url = absu
        summary = None
        for p in main.find_all("p"):
            t = re.sub(r"\s+", " ", p.get_text(" ", strip=True))
            if len(t) >= 80 and not t.lower().startswith(("donate", "copyright")):
                summary = (t[:280].rsplit(".", 1)[0] + ".") if len(t) > 280 else t
                break
        labs.append({
            "id": f"hmri-{slugify(default_name)}",
            "kind": "research-lab",
            "lab_name": default_name,
            "pi_name": pi_name,
            "pi_title": pi_title,
            "pi_email": None,
            "accepting_grad_students": None,
            "lab_website": url,
            "location": "Pasadena, CA",
            "phone": None,
            "admin_name": None,
            "admin_email": None,
            "research_summary": summary,
            "member_count": None,
            "member_breakdown": None,
            "members_page_url": team_url,
            "join_page_url": join_url or "https://hmri.org/Our-Education-Programs",
            "join_notes": "HMRI research internship/education programs page (general program, not a dated vacancy).",
            "profile_url": url,
            "notes": f"Collected from official HMRI laboratory page ({url}) on {CHECKED_ON}; member_count null pending verified current-only roster."
        })
    out = {
        "id": "hmri-pasadena",
        "institution": "Huntington Medical Research Institutes",
        "unit": "Research Laboratories",
        "city": "Pasadena, CA",
        "checked_on": CHECKED_ON,
        "listing_urls": ["https://hmri.org/Our-Research-Programs"] + [u for _, u in lab_pages],
        "labs": labs,
        "non_lab_people": [],
    }
    (ROOT / "data" / "sources" / "hmri-pasadena.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    update_target_status("hmri-pasadena", "partial", f"{len(labs)} named labs on {CHECKED_ON}")
    print(f"hmri-pasadena: {len(labs)} labs | pis={sum(1 for l in labs if l['pi_name'])} | team_pages={sum(1 for l in labs if l['members_page_url'])}")


def build_usc_chemistry():
    listing_url = "https://dornsife.usc.edu/chemistry/faculty/"
    soup = load_cached_soup(listing_url)
    if soup is None:
        raise SystemExit(f"Missing cached listing: {listing_url}")
    labs = []
    non_lab = []
    seen = set()
    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        if "/chemistry/faculty-new/" not in href:
            continue
        pi_name = clean_name(a.get_text(" ", strip=True))
        if not pi_name or pi_name in seen:
            continue
        seen.add(pi_name)
        prof_url = urllib.parse.urljoin(listing_url, href)
        card = a.parent
        while card and card.parent and not card.select_one("div.f--description"):
            card = card.parent
            if card.name in ("body", "main"):
                break
        pi_title = None
        summary = None
        if card:
            desc = card.select_one("div.f--description")
            if desc:
                ps = [re.sub(r"\s+", " ", p.get_text(" ", strip=True)) for p in desc.find_all("p") if p.get_text(" ", strip=True)]
                if ps:
                    pi_title = ps[0]
                for ptxt in ps[1:]:
                    if len(ptxt) >= 35:
                        summary = (ptxt[:280].rsplit(".", 1)[0] + ".") if len(ptxt) > 280 else ptxt
                        break
        if pi_title and NON_LAB_RE.search(pi_title):
            non_lab.append({"name": pi_name, "title": pi_title, "email": None, "why": "emeritus/teaching/adjunct title"})
            continue
        last = pi_name.split()[-1]
        labs.append({
            "id": f"usc-chem-{slugify(pi_name)}",
            "kind": "research-lab",
            "lab_name": f"{last} Research Group",
            "pi_name": pi_name,
            "pi_title": pi_title,
            "pi_email": None,
            "accepting_grad_students": None,
            "lab_website": None,
            "location": "Los Angeles, CA",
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
            "notes": f"Collected from official USC Chemistry faculty directory ({listing_url}) on {CHECKED_ON}; member_count null pending verified current-only roster."
        })
    out = {
        "id": "usc-chemistry",
        "institution": "USC",
        "unit": "Department of Chemistry",
        "city": "Los Angeles, CA",
        "checked_on": CHECKED_ON,
        "listing_urls": [listing_url],
        "labs": labs,
        "non_lab_people": non_lab,
    }
    (ROOT / "data" / "sources" / "usc-chemistry.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    update_target_status("usc-chemistry", "partial", f"{len(labs)} labs + {len(non_lab)} non-lab on {CHECKED_ON}")
    print(f"usc-chemistry: {len(labs)} labs, {len(non_lab)} non_lab")


def build_ucla_chemistry():
    urls = [
        "https://www.chemistry.ucla.edu/directory/department/faculty",
        "https://www.chemistry.ucla.edu/directory/department/faculty/page/2/",
        "https://www.chemistry.ucla.edu/directory/department/faculty/page/3/",
        "https://www.chemistry.ucla.edu/directory/department/faculty/page/4/",
        "https://www.chemistry.ucla.edu/directory/department/faculty/page/5/",
    ]
    labs = []
    non_lab = []
    seen = set()
    for u in urls:
        soup = load_cached_soup(u)
        if soup is None:
            continue
        for card in soup.select("div.item-img-title"):
            h2 = card.select_one("h2")
            if not h2:
                continue
            raw_name = h2.get_text(" ", strip=True)
            # Convert "Last, First M." -> "First M. Last"
            if "," in raw_name:
                parts = [x.strip() for x in raw_name.split(",", 1)]
                pi_name = clean_name(f"{parts[1]} {parts[0]}")
            else:
                pi_name = clean_name(raw_name)
            if not pi_name or pi_name in seen:
                continue
            seen.add(pi_name)
            a = card.find("a", href=True)
            prof_url = a["href"].strip() if a else u
            txt_div = card.select_one("div.content-cta__text")
            blurb = re.sub(r"\s+", " ", txt_div.get_text(" ", strip=True)) if txt_div else None
            if blurb and NON_LAB_RE.search(blurb[:120]):
                non_lab.append({"name": pi_name, "title": None, "email": None, "why": "emeritus/teaching/adjunct in bio"})
                continue
            last = pi_name.split()[-1]
            labs.append({
                "id": f"ucla-chem-{slugify(pi_name)}",
                "kind": "research-lab",
                "lab_name": f"{last} Research Group",
                "pi_name": pi_name,
                "pi_title": "Faculty, Department of Chemistry & Biochemistry",
                "pi_email": None,
                "accepting_grad_students": None,
                "lab_website": None,
                "location": "Los Angeles, CA",
                "phone": None,
                "admin_name": None,
                "admin_email": None,
                "research_summary": (blurb[:280].rsplit(".", 1)[0] + ".") if blurb and len(blurb) > 280 else blurb,
                "member_count": None,
                "member_breakdown": None,
                "members_page_url": None,
                "join_page_url": None,
                "join_notes": None,
                "profile_url": prof_url,
                "notes": f"Collected from official UCLA Chemistry & Biochemistry faculty directory ({u}) on {CHECKED_ON}; member_count null pending verified current-only roster."
            })
    out = {
        "id": "ucla-chemistry",
        "institution": "UCLA",
        "unit": "Department of Chemistry and Biochemistry",
        "city": "Los Angeles, CA",
        "checked_on": CHECKED_ON,
        "listing_urls": urls,
        "labs": labs,
        "non_lab_people": non_lab,
    }
    (ROOT / "data" / "sources" / "ucla-chemistry.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    update_target_status("ucla-chemistry", "partial", f"{len(labs)} labs + {len(non_lab)} non-lab across 5 pages on {CHECKED_ON}")
    print(f"ucla-chemistry: {len(labs)} labs, {len(non_lab)} non_lab")


def build_nasa_jpl():
    div_urls = [
        ("Planetary Science", "https://science.jpl.nasa.gov/division/planetary-science/"),
        ("Astrophysics & Space Sciences", "https://science.jpl.nasa.gov/division/astrophysics-space-sciences/"),
        ("Earth Science", "https://science.jpl.nasa.gov/division/earth-science/"),
    ]
    postdoc_url = "https://science.jpl.nasa.gov/opportunities/postdoc/"
    labs = []
    seen = set()
    for div_name, url in div_urls:
        soup = load_cached_soup(url)
        if soup is None:
            continue
        for a in soup.find_all("a", href=True):
            href = a["href"].strip()
            if "/division/" not in href or href.count("/") < 4:
                continue
            if any(skip in href for skip in ("/people/", "/projects/")):
                continue
            absu = urllib.parse.urljoin(url, href)
            if absu in seen:
                continue
            name = re.sub(r"\s+", " ", a.get_text(" ", strip=True))
            if not name or len(name) < 3:
                continue
            seen.add(absu)
            labs.append({
                "id": f"nasa-jpl-{slugify(name)}",
                "kind": "research-lab",
                "lab_name": f"JPL {div_name}: {name}",
                "pi_name": None,
                "pi_title": None,
                "pi_email": None,
                "accepting_grad_students": None,
                "lab_website": absu,
                "location": "Pasadena, CA",
                "phone": None,
                "admin_name": None,
                "admin_email": None,
                "research_summary": f"Official NASA JPL Science Division ({div_name}) research group/section: {name}.",
                "member_count": None,
                "member_breakdown": None,
                "members_page_url": urllib.parse.urljoin(url, "people/"),
                "join_page_url": postdoc_url,
                "join_notes": "Official NASA JPL Science Open Postdoc Positions directory (general division opportunities page).",
                "profile_url": absu,
                "notes": f"Collected from official NASA JPL Science Division directory ({url}) on {CHECKED_ON}; FFRDC research section; member_count null pending section roster verification."
            })
    out = {
        "id": "nasa-jpl",
        "institution": "NASA / Caltech",
        "unit": "Jet Propulsion Laboratory (JPL) — Science Division",
        "city": "Pasadena, CA",
        "checked_on": CHECKED_ON,
        "listing_urls": [u for _, u in div_urls] + [postdoc_url],
        "labs": labs,
        "non_lab_people": [],
    }
    (ROOT / "data" / "sources" / "nasa-jpl.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    update_target_status("nasa-jpl", "partial", f"{len(labs)} official JPL Science research groups/sections on {CHECKED_ON}")
    print(f"nasa-jpl: {len(labs)} research groups/sections")


def build_ucla_luskin():
    listing_url = "https://luskin.ucla.edu/research-centers"
    soup = load_cached_soup(listing_url)
    if soup is None:
        return
    centers = []
    seen = set()
    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        txt = re.sub(r"\s+", " ", a.get_text(" ", strip=True))
        if not href.startswith("http") or href in seen:
            continue
        if any(dom in href for dom in ("aval.ucla.edu", "knowledge.luskin.ucla.edu", "cpra.luskin.ucla.edu", "its.ucla.edu", "challengeinequality.luskin.ucla.edu", "lewis.ucla.edu", "innovation.luskin.ucla.edu", "latino.ucla.edu", "luskin.ucla.edu/center", "luskin.ucla.edu/institute")):
            # Extract clean center name before description sentence
            m = re.match(r"^([A-Z][^()]+(?:\([A-Z]{2,8}\))?)", txt)
            cname = m.group(1).strip() if m else txt[:80]
            if len(cname) < 4:
                continue
            seen.add(href)
            centers.append({
                "id": f"ucla-luskin-{slugify(cname)}",
                "kind": "research-lab",
                "lab_name": cname,
                "pi_name": None,
                "pi_title": None,
                "pi_email": None,
                "accepting_grad_students": None,
                "lab_website": href,
                "location": "Los Angeles, CA",
                "phone": None,
                "admin_name": None,
                "admin_email": None,
                "research_summary": txt[len(cname):].strip() or None,
                "member_count": None,
                "member_breakdown": None,
                "members_page_url": None,
                "join_page_url": None,
                "join_notes": None,
                "profile_url": href,
                "notes": f"Collected from official UCLA Luskin School of Public Affairs navigation directory on {CHECKED_ON}; member_count null."
            })
    out = {
        "id": "ucla-luskin",
        "institution": "UCLA",
        "unit": "Luskin School of Public Affairs — Research Centers",
        "city": "Los Angeles, CA",
        "checked_on": CHECKED_ON,
        "listing_urls": ["https://luskin.ucla.edu/"],
        "labs": centers,
        "non_lab_people": [],
    }
    (ROOT / "data" / "sources" / "ucla-luskin.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    update_target_status("ucla-luskin", "partial", f"{len(centers)} research centers/labs on {CHECKED_ON}")
    print(f"ucla-luskin: {len(centers)} centers/labs")


def main():
    build_usc_ict()
    build_ucla_mae()
    build_usc_keck_stem_cell()
    build_hmri()
    build_usc_chemistry()
    build_ucla_chemistry()
    build_nasa_jpl()
    build_ucla_luskin()


if __name__ == "__main__":
    main()
