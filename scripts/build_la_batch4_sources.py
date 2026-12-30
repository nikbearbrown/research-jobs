#!/usr/bin/env python3
"""Build LA Batch 4 source JSON files for all remaining reachable LA targets:
- uci-physics
- ucla-statistics
- csulb-research
- ucla-ece
- usc-bisc
- chapman-fowler-engineering
- city-of-hope-beckman
- kgi-research
- carnegie-observatories
- milken-institute
- getty-research-institute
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
NON_LAB_RE = re.compile(r"\b(emeritus|emerita|emeriti|lecturer|teaching professor|professor of teaching|adjunct|visiting|in memoriam|clinical professor|continuing lecturer|\(teaching\))\b", re.I)


def clean_name(raw: str) -> str:
    s = re.sub(r",\s*(Ph\.?D\.?|M\.?D\.?|Sc\.?D\.?|Jr\.?|III|II|PE|FIEEE|FAIMBE|MPH|MS|MA).*$", "", raw, flags=re.I)
    s = re.sub(r"\s+", " ", s).strip(" ,")
    return s


def build_uci_physics():
    listing_url = "https://www.physics.uci.edu/people/faculty"
    soup = load_cached_soup(listing_url)
    if soup is None:
        return
    labs = []
    seen = set()
    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        if not href.startswith("/people/") or any(x in href for x in ("all-faculty", "emeritus", "joint", "lecturer", "graduate", "administration")) or href == "/people/faculty":
            continue
        pi_name = clean_name(a.get_text(" ", strip=True))
        if not pi_name or pi_name in seen or len(pi_name.split()) < 2:
            continue
        seen.add(pi_name)
        prof_url = urllib.parse.urljoin(listing_url, href)
        # Look at parent row/card for email/area
        card = a.parent.parent if a.parent and a.parent.parent else a.parent
        emails = extract_emails(card, "uci.edu") if card else []
        pi_email = emails[0] if emails else None
        last = pi_name.split()[-1]
        labs.append({
            "id": f"uci-physics-{slugify(pi_name)}",
            "kind": "research-lab",
            "lab_name": f"{last} Research Group",
            "pi_name": pi_name,
            "pi_title": "Faculty, Department of Physics and Astronomy",
            "pi_email": pi_email,
            "accepting_grad_students": None,
            "lab_website": None,
            "location": "Irvine, CA",
            "phone": None,
            "admin_name": None,
            "admin_email": None,
            "research_summary": None,
            "member_count": None,
            "member_breakdown": None,
            "members_page_url": None,
            "join_page_url": "https://www.physics.uci.edu/undergrad-program/research",
            "join_notes": "Official UCI Physics undergraduate research opportunities page (general program, not a dated opening).",
            "profile_url": prof_url,
            "notes": f"Collected from official UCI Physics & Astronomy active faculty directory ({listing_url}) on {CHECKED_ON}; member_count null."
        })
    out = {
        "id": "uci-physics",
        "institution": "UC Irvine",
        "unit": "Department of Physics and Astronomy",
        "city": "Irvine, CA",
        "checked_on": CHECKED_ON,
        "listing_urls": [listing_url],
        "labs": labs,
        "non_lab_people": [],
    }
    (ROOT / "data" / "sources" / "uci-physics.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    update_target_status("uci-physics", "partial", f"{len(labs)} active faculty groups from {listing_url} on {CHECKED_ON}")
    print(f"uci-physics: {len(labs)} labs | emails={sum(1 for l in labs if l['pi_email'])}")


def build_ucla_statistics():
    listing_url = "https://statistics.ucla.edu/index.php/research/research-centers-and-labs/"
    soup = load_cached_soup(listing_url)
    if soup is None:
        return
    main = soup.find("main") or soup.find("article") or soup
    entries = [
        ("SCALE Lab (Lab for Statistics, Computing, Algorithms, Learning, and Economics)", "https://www.xiaowudai.org/group", "Xiaowu Dai"),
        ("Trustworthy AI Lab at UCLA", "https://faculty.stat.ucla.edu/guangcheng/index.html", "Guang Cheng"),
        ("Climate Statistics Lab", "https://karenamckinnon.github.io/", "Karen McKinnon"),
        ("Center for Environmental Statistics (CES)", "https://statistics.ucla.edu/index.php/research/center-for-environmental-statistics/", None),
        ("Center for Social Statistics (CSS)", "http://css.stat.ucla.edu", None),
        ("Statistical Genetics & Genomics Group (Zhou Lab)", "https://faculty.stat.ucla.edu/zhou/", "Hua Zhou"),
        ("Center for the Teaching of Statistics (CTS)", "http://cts.stat.ucla.edu", None),
        ("Statistical Consulting Center (SCC)", "http://scc.stat.ucla.edu", None),
    ]
    paras = [re.sub(r"\s+", " ", p.get_text(" ", strip=True)) for p in main.find_all("p")]
    labs = []
    for name, url, pi in entries:
        summary = None
        for ptxt in paras:
            if any(tok in ptxt for tok in (name.split(" (")[0], url.split("/")[-1])) and len(ptxt) > 50:
                summary = (ptxt[:280].rsplit(".", 1)[0] + ".") if len(ptxt) > 280 else ptxt
                break
        kind = "core-facility" if "Consulting Center" in name else "research-lab"
        labs.append({
            "id": f"ucla-stat-{slugify(name.split(' (')[0])}",
            "kind": kind,
            "lab_name": name,
            "pi_name": pi,
            "pi_title": "Faculty, Department of Statistics and Data Science" if pi else None,
            "pi_email": None,
            "accepting_grad_students": None,
            "lab_website": url,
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
            "profile_url": listing_url,
            "notes": f"Collected from official UCLA Statistics & Data Science Research Centers and Labs page ({listing_url}) on {CHECKED_ON}; member_count null."
        })
    out = {
        "id": "ucla-statistics",
        "institution": "UCLA",
        "unit": "Department of Statistics and Data Science",
        "city": "Los Angeles, CA",
        "checked_on": CHECKED_ON,
        "listing_urls": [listing_url],
        "labs": labs,
        "non_lab_people": [],
    }
    (ROOT / "data" / "sources" / "ucla-statistics.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    update_target_status("ucla-statistics", "partial", f"{len(labs)} named labs/centers from {listing_url} on {CHECKED_ON}")
    print(f"ucla-statistics: {len(labs)} labs/centers")


def build_csulb():
    listing_url = "https://www.csulb.edu/hung-family-college-of-engineering/mechanical-aerospace-engineering/mae-labs"
    soup = load_cached_soup(listing_url)
    if soup is None:
        return
    main = soup.find("main") or soup.body
    labs = []
    seen = set()
    for h2 in main.find_all("h2"):
        title = re.sub(r"\s+", " ", h2.get_text(" ", strip=True))
        if not title or any(skip in title.lower() for skip in ("helpful links", "contact", "mae labs", "instructional")):
            continue
        loc_m = re.search(r"\(([A-Z0-9\-]+)\)", title)
        location = f"CSULB {loc_m.group(1)}, Long Beach, CA" if loc_m else "Long Beach, CA"
        clean_title = re.sub(r"\s*\([^)]+\)\s*$", "", title).strip()
        lid = f"csulb-mae-{slugify(clean_title)}"
        if lid in seen:
            continue
        seen.add(lid)
        # Inspect following siblings up to next h2
        pi_name = None
        summary = None
        lab_website = None
        cur = h2.find_next_sibling()
        while cur and cur.name != "h2":
            txt = re.sub(r"\s+", " ", cur.get_text(" ", strip=True))
            if not pi_name and txt.lower().startswith("contact:"):
                cval = re.sub(r"^contact:\s*", "", txt, flags=re.I)
                pi_name = clean_name(re.split(r"\bor\b|,", cval)[0])
            elif not summary and len(txt) >= 60:
                summary = (txt[:280].rsplit(".", 1)[0] + ".") if len(txt) > 280 else txt
            for a in cur.find_all("a", href=True):
                href = a["href"].strip()
                if href.startswith("http") and "csulb.edu" in href and not lab_website:
                    lab_website = href
            cur = cur.find_next_sibling()
        labs.append({
            "id": lid,
            "kind": "research-lab",
            "lab_name": clean_title,
            "pi_name": pi_name,
            "pi_title": "Faculty, Mechanical and Aerospace Engineering" if pi_name else None,
            "pi_email": None,
            "accepting_grad_students": None,
            "lab_website": lab_website or listing_url,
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
            "profile_url": listing_url,
            "notes": f"Collected from official CSULB College of Engineering MAE Labs directory ({listing_url}) on {CHECKED_ON}; member_count null."
        })
    out = {
        "id": "csulb-research",
        "institution": "California State University, Long Beach",
        "unit": "College of Engineering — Mechanical and Aerospace Engineering Labs",
        "city": "Long Beach, CA",
        "checked_on": CHECKED_ON,
        "listing_urls": [listing_url, "https://www.csulb.edu/research"],
        "labs": labs,
        "non_lab_people": [],
    }
    (ROOT / "data" / "sources" / "csulb-research.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    update_target_status("csulb-research", "partial", f"{len(labs)} named MAE labs from {listing_url} on {CHECKED_ON}")
    print(f"csulb-research: {len(labs)} labs | pis={sum(1 for l in labs if l['pi_name'])}")


def build_ucla_ece():
    listing_url = "https://www.ee.ucla.edu/ucla-ee-research/"
    soup = load_cached_soup(listing_url)
    if soup is None:
        return
    labs = []
    seen = set()
    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        if "samueli.ucla.edu/people/" not in href:
            continue
        pi_name = clean_name(a.get_text(" ", strip=True))
        if not pi_name or len(pi_name.split()) < 2 or href in seen:
            continue
        seen.add(href)
        last = pi_name.split()[-1]
        labs.append({
            "id": f"ucla-ece-{slugify(pi_name)}",
            "kind": "research-lab",
            "lab_name": f"{last} Research Group",
            "pi_name": pi_name,
            "pi_title": "Faculty, Electrical and Computer Engineering",
            "pi_email": None,
            "accepting_grad_students": None,
            "lab_website": None,
            "location": "Los Angeles, CA",
            "phone": None,
            "admin_name": None,
            "admin_email": None,
            "research_summary": None,
            "member_count": None,
            "member_breakdown": None,
            "members_page_url": None,
            "join_page_url": "https://www.ee.ucla.edu/undergraduate-research-opportunities/",
            "join_notes": "Official UCLA ECE undergraduate research opportunities page (general program, not a dated opening).",
            "profile_url": href,
            "notes": f"Collected from official UCLA ECE Research faculty directory ({listing_url}) on {CHECKED_ON}; member_count null."
        })
    out = {
        "id": "ucla-ece",
        "institution": "UCLA",
        "unit": "Department of Electrical and Computer Engineering",
        "city": "Los Angeles, CA",
        "checked_on": CHECKED_ON,
        "listing_urls": [listing_url, "https://www.ee.ucla.edu/research-centers/"],
        "labs": labs,
        "non_lab_people": [],
    }
    (ROOT / "data" / "sources" / "ucla-ece.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    update_target_status("ucla-ece", "partial", f"{len(labs)} active research faculty groups from {listing_url} on {CHECKED_ON}")
    print(f"ucla-ece: {len(labs)} labs")


def build_usc_bisc():
    subdepts = [
        ("Human and Evolutionary Biology", "https://dornsife.usc.edu/heb/faculty/"),
        ("Marine and Environmental Biology", "https://dornsife.usc.edu/meb/people/tenured-tenure-track-faculty/"),
        ("Molecular and Cellular Biosciences", "https://dornsife.usc.edu/mcb/mcb-faculty/"),
        ("Neurobiology", "https://dornsife.usc.edu/neurobiology/people-2/"),
    ]
    labs = []
    non_lab = []
    seen = set()
    for dept_name, url in subdepts:
        soup = load_cached_soup(url)
        if soup is None:
            continue
        for tag in soup(["header", "nav", "footer", "script", "style"]):
            tag.decompose()
        main = soup.find("main") or soup.body
        # Find profile links or heading cards
        for a in main.find_all("a", href=True):
            href = a["href"].strip()
            if not re.search(r"dornsife\.usc\.edu/(heb|meb|mcb|neurobiology)/|profile|faculty", href):
                continue
            txt = clean_name(a.get_text(" ", strip=True))
            if not txt or len(txt.split()) < 2 or len(txt) > 55:
                continue
            if any(w in txt.lower() for w in ("faculty", "department", "program", "directory", "biology", "neurobiology", "read more", "view profile", "email")):
                continue
            if "," in txt:
                parts = [x.strip() for x in txt.split(",", 1)]
                txt = clean_name(f"{parts[1]} {parts[0]}")
            if txt in seen:
                continue
            card = a.parent.parent if a.parent and a.parent.parent else a.parent
            ctext = re.sub(r"\s+", " ", card.get_text(" ", strip=True)) if card else ""
            if NON_LAB_RE.search(ctext[:220]):
                seen.add(txt)
                non_lab.append({"name": txt, "title": dept_name, "email": None, "why": "emeritus/teaching/lecturer/adjunct"})
                continue
            seen.add(txt)
            last = txt.split()[-1]
            labs.append({
                "id": f"usc-bisc-{slugify(txt)}",
                "kind": "research-lab",
                "lab_name": f"{last} Lab",
                "pi_name": txt,
                "pi_title": f"Faculty, {dept_name}",
                "pi_email": None,
                "accepting_grad_students": None,
                "lab_website": None,
                "location": "Los Angeles, CA",
                "phone": None,
                "admin_name": None,
                "admin_email": None,
                "research_summary": None,
                "member_count": None,
                "member_breakdown": None,
                "members_page_url": None,
                "join_page_url": None,
                "join_notes": None,
                "profile_url": urllib.parse.urljoin(url, href),
                "notes": f"Collected from official USC Biological Sciences ({dept_name}) faculty directory ({url}) on {CHECKED_ON}; member_count null."
            })
    out = {
        "id": "usc-bisc",
        "institution": "USC",
        "unit": "Department of Biological Sciences (HEB, MEB, MCB, Neurobiology)",
        "city": "Los Angeles, CA",
        "checked_on": CHECKED_ON,
        "listing_urls": [u for _, u in subdepts],
        "labs": labs,
        "non_lab_people": non_lab,
    }
    (ROOT / "data" / "sources" / "usc-bisc.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    update_target_status("usc-bisc", "partial", f"{len(labs)} labs + {len(non_lab)} non-lab across 4 BISC divisions on {CHECKED_ON}")
    print(f"usc-bisc: {len(labs)} labs, {len(non_lab)} non_lab")


def build_chapman():
    listing_url = "https://www.chapman.edu/engineering/undergrad-research-opportunities/faculty-research.aspx"
    soup = load_cached_soup(listing_url)
    if soup is None:
        return
    main = soup.find("main") or soup.body
    labs = []
    seen = set()
    # Each h2 is a research topic; inside its container are faculty links / emails
    for h2 in main.find_all("h2"):
        topic = re.sub(r"\s+", " ", h2.get_text(" ", strip=True))
        if not topic or len(topic) < 4 or topic.lower() in ("fowler school of engineering", "navigation", "search"):
            continue
        sec = h2.parent
        emails = extract_emails(sec, "chapman.edu") if sec else []
        # Find faculty profile links in section
        fac_links = []
        if sec:
            for a in sec.find_all("a", href=True):
                if "/our-faculty/" in a["href"]:
                    fac_links.append((clean_name(a.get_text(" ", strip=True)), urllib.parse.urljoin(listing_url, a["href"])))
        if fac_links:
            for pi_name, prof_url in fac_links:
                if not pi_name or pi_name in seen:
                    continue
                seen.add(pi_name)
                last = pi_name.split()[-1]
                labs.append({
                    "id": f"chapman-fowler-{slugify(pi_name)}",
                    "kind": "research-lab",
                    "lab_name": f"{last} Research Group ({topic})",
                    "pi_name": pi_name,
                    "pi_title": "Faculty, Fowler School of Engineering",
                    "pi_email": None,
                    "accepting_grad_students": None,
                    "lab_website": None,
                    "location": "Orange, CA",
                    "phone": None,
                    "admin_name": None,
                    "admin_email": None,
                    "research_summary": f"Fowler School of Engineering research group in {topic}.",
                    "member_count": None,
                    "member_breakdown": None,
                    "members_page_url": None,
                    "join_page_url": listing_url,
                    "join_notes": "Official Chapman Fowler School 'Join an Engineering Faculty Research Project' directory (general undergraduate research route, not a dated vacancy).",
                    "profile_url": prof_url,
                    "notes": f"Collected from official Chapman Fowler School of Engineering research directory ({listing_url}) on {CHECKED_ON}; member_count null."
                })
        else:
            lid = f"chapman-fowler-{slugify(topic)}"
            if lid in seen:
                continue
            seen.add(lid)
            labs.append({
                "id": lid,
                "kind": "research-lab",
                "lab_name": f"Chapman Engineering Research Group: {topic}",
                "pi_name": None,
                "pi_title": None,
                "pi_email": emails[0] if emails else None,
                "accepting_grad_students": None,
                "lab_website": listing_url,
                "location": "Orange, CA",
                "phone": None,
                "admin_name": None,
                "admin_email": None,
                "research_summary": f"Fowler School of Engineering faculty research topic: {topic}.",
                "member_count": None,
                "member_breakdown": None,
                "members_page_url": None,
                "join_page_url": listing_url,
                "join_notes": "Official Chapman Fowler School 'Join an Engineering Faculty Research Project' directory.",
                "profile_url": listing_url,
                "notes": f"Collected from official Chapman Fowler School of Engineering research directory ({listing_url}) on {CHECKED_ON}; member_count null."
            })
    out = {
        "id": "chapman-fowler-engineering",
        "institution": "Chapman University",
        "unit": "Fowler School of Engineering",
        "city": "Orange, CA",
        "checked_on": CHECKED_ON,
        "listing_urls": [listing_url],
        "labs": labs,
        "non_lab_people": [],
    }
    (ROOT / "data" / "sources" / "chapman-fowler-engineering.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    update_target_status("chapman-fowler-engineering", "partial", f"{len(labs)} faculty research groups on {CHECKED_ON}")
    print(f"chapman-fowler-engineering: {len(labs)} labs | pis={sum(1 for l in labs if l['pi_name'])}")


def build_city_of_hope():
    listing_url = "https://www.cityofhope.org/research/beckman-research-institute"
    soup = load_cached_soup(listing_url)
    if soup is None:
        return
    labs = []
    seen = set()
    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        if "/research/beckman-research-institute/" not in href:
            continue
        absu = urllib.parse.urljoin(listing_url, href)
        name = re.sub(r"\s+", " ", a.get_text(" ", strip=True))
        if not name or len(name) < 5 or absu in seen or name.lower() in ("beckman research institute", "learn more"):
            continue
        seen.add(absu)
        labs.append({
            "id": f"coh-beckman-{slugify(name)}",
            "kind": "research-lab",
            "lab_name": f"Beckman Research Institute — {name}",
            "pi_name": None,
            "pi_title": None,
            "pi_email": None,
            "accepting_grad_students": None,
            "lab_website": absu,
            "location": "Duarte, CA",
            "phone": None,
            "admin_name": None,
            "admin_email": None,
            "research_summary": f"Official Beckman Research Institute of City of Hope research department/division: {name}.",
            "member_count": None,
            "member_breakdown": None,
            "members_page_url": None,
            "join_page_url": "https://www.cityofhope.org/careers",
            "join_notes": "General City of Hope careers portal (not a dated lab opening).",
            "profile_url": absu,
            "notes": f"Collected from official City of Hope Beckman Research Institute directory ({listing_url}) on {CHECKED_ON}; department-level record pending individual PI lab subpages; member_count null."
        })
    out = {
        "id": "city-of-hope-beckman",
        "institution": "City of Hope",
        "unit": "Beckman Research Institute",
        "city": "Duarte, CA",
        "checked_on": CHECKED_ON,
        "listing_urls": [listing_url],
        "labs": labs,
        "non_lab_people": [],
    }
    (ROOT / "data" / "sources" / "city-of-hope-beckman.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    update_target_status("city-of-hope-beckman", "partial", f"{len(labs)} Beckman Research Institute departments on {CHECKED_ON}")
    print(f"city-of-hope-beckman: {len(labs)} departments")


def build_kgi():
    listing_url = "https://www.kgi.edu/research/"
    soup = load_cached_soup(listing_url)
    if soup is None:
        return
    labs = []
    seen = set()
    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        if "/research/centers-and-initiatives/" not in href or href.endswith("centers-and-initiatives/index.html") or "using-the-" in href:
            continue
        absu = urllib.parse.urljoin(listing_url, href)
        name = re.sub(r"\s+", " ", a.get_text(" ", strip=True))
        if not name or len(name) < 5 or absu in seen:
            continue
        seen.add(absu)
        labs.append({
            "id": f"kgi-{slugify(name)}",
            "kind": "research-lab",
            "lab_name": name,
            "pi_name": None,
            "pi_title": None,
            "pi_email": None,
            "accepting_grad_students": None,
            "lab_website": absu,
            "location": "Claremont, CA",
            "phone": None,
            "admin_name": None,
            "admin_email": None,
            "research_summary": f"Official Keck Graduate Institute research center/initiative: {name}.",
            "member_count": None,
            "member_breakdown": None,
            "members_page_url": None,
            "join_page_url": "https://www.kgi.edu/about/careers/",
            "join_notes": "General KGI careers page (not a dated vacancy).",
            "profile_url": absu,
            "notes": f"Collected from official KGI Research directory ({listing_url}) on {CHECKED_ON}; member_count null."
        })
    out = {
        "id": "kgi-research",
        "institution": "Keck Graduate Institute",
        "unit": "Research Centers and Initiatives",
        "city": "Claremont, CA",
        "checked_on": CHECKED_ON,
        "listing_urls": [listing_url, "https://www.kgi.edu/research/centers-and-initiatives/index.html"],
        "labs": labs,
        "non_lab_people": [],
    }
    (ROOT / "data" / "sources" / "kgi-research.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    update_target_status("kgi-research", "partial", f"{len(labs)} KGI research centers on {CHECKED_ON}")
    print(f"kgi-research: {len(labs)} centers")


def build_carnegie_observatories():
    listing_url = "https://obs.carnegiescience.edu/research-areas"
    soup = load_cached_soup("https://obs.carnegiescience.edu/people")
    if soup is None:
        return
    labs = []
    seen = set()
    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        if "/our-research/" not in href and "/our-research-areas/" not in href:
            continue
        if href.count("/") < 3:
            continue
        absu = urllib.parse.urljoin("https://obs.carnegiescience.edu/", href)
        name = re.sub(r"\s+", " ", a.get_text(" ", strip=True))
        if not name or len(name) < 5 or absu in seen or name.lower() in ("astronomy & astrophysics", "earth science", "planetary science", "life & environmental science"):
            continue
        seen.add(absu)
        labs.append({
            "id": f"carnegie-obs-{slugify(name)}",
            "kind": "research-lab",
            "lab_name": f"Carnegie Observatories — {name}",
            "pi_name": None,
            "pi_title": None,
            "pi_email": None,
            "accepting_grad_students": None,
            "lab_website": absu,
            "location": "Pasadena, CA",
            "phone": None,
            "admin_name": None,
            "admin_email": None,
            "research_summary": f"Official Carnegie Science Observatories research group/program: {name}.",
            "member_count": None,
            "member_breakdown": None,
            "members_page_url": "https://obs.carnegiescience.edu/people",
            "join_page_url": "https://obs.carnegiescience.edu/fellowships",
            "join_notes": "Carnegie Observatories postdoctoral/fellowship opportunities (general program).",
            "profile_url": absu,
            "notes": f"Collected from official Carnegie Science Observatories research directory ({listing_url}) on {CHECKED_ON}; member_count null."
        })
    out = {
        "id": "carnegie-observatories",
        "institution": "Carnegie Science",
        "unit": "Carnegie Observatories",
        "city": "Pasadena, CA",
        "checked_on": CHECKED_ON,
        "listing_urls": [listing_url, "https://obs.carnegiescience.edu/people"],
        "labs": labs,
        "non_lab_people": [],
    }
    (ROOT / "data" / "sources" / "carnegie-observatories.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    update_target_status("carnegie-observatories", "partial", f"{len(labs)} research groups on {CHECKED_ON}")
    print(f"carnegie-observatories: {len(labs)} research groups")


def build_milken():
    listing_url = "https://milkeninstitute.org/centers"
    soup = load_cached_soup(listing_url)
    if soup is None:
        return
    labs = []
    seen = set()
    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        name = re.sub(r"\s+", " ", a.get_text(" ", strip=True))
        if not name or len(name) < 6 or len(name) > 90:
            continue
        if ("center" in name.lower() or "institute" in name.lower() or "/centers/" in href) and "milkeninstitute.org" in urllib.parse.urljoin(listing_url, href):
            if any(skip in name.lower() for skip in ("milken institute", "all centers", "our centers", "learn more", "view all")):
                continue
            absu = urllib.parse.urljoin(listing_url, href)
            lid = f"milken-{slugify(name)}"
            if lid in seen:
                continue
            seen.add(lid)
            labs.append({
                "id": lid,
                "kind": "research-lab",
                "lab_name": name,
                "pi_name": None,
                "pi_title": None,
                "pi_email": None,
                "accepting_grad_students": None,
                "lab_website": absu,
                "location": "Santa Monica, CA",
                "phone": None,
                "admin_name": None,
                "admin_email": None,
                "research_summary": f"Official Milken Institute policy/research center: {name}.",
                "member_count": None,
                "member_breakdown": None,
                "members_page_url": None,
                "join_page_url": "https://milkeninstitute.org/about/careers",
                "join_notes": "General Milken Institute careers page (not a dated center vacancy).",
                "profile_url": absu,
                "notes": f"Collected from official Milken Institute centers directory ({listing_url}) on {CHECKED_ON}; think-tank research center; member_count null."
            })
    out = {
        "id": "milken-institute",
        "institution": "Milken Institute",
        "unit": "Research Centers",
        "city": "Santa Monica, CA",
        "checked_on": CHECKED_ON,
        "listing_urls": [listing_url],
        "labs": labs,
        "non_lab_people": [],
    }
    (ROOT / "data" / "sources" / "milken-institute.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    update_target_status("milken-institute", "partial", f"{len(labs)} research centers on {CHECKED_ON}")
    print(f"milken-institute: {len(labs)} centers")


def build_getty():
    listing_url = "https://www.getty.edu/research/scholars/"
    soup = load_cached_soup(listing_url)
    if soup is None:
        return
    programs = [
        ("Getty Scholars Program", "https://www.getty.edu/projects/getty-scholars-program/"),
        ("Getty Scholars Program at the Villa", "https://www.getty.edu/projects/villa-scholars-program/"),
        ("Pre- and Postdoctoral Fellowships (Getty Research Institute)", "https://www.getty.edu/projects/pre-and-postdoctoral-fellowships/"),
        ("Library Research Grants (Getty Research Institute)", "https://www.getty.edu/projects/library-research-grants/"),
    ]
    labs = []
    for name, url in programs:
        labs.append({
            "id": f"getty-{slugify(name)}",
            "kind": "research-lab",
            "lab_name": name,
            "pi_name": None,
            "pi_title": None,
            "pi_email": None,
            "accepting_grad_students": None,
            "lab_website": url,
            "location": "Los Angeles, CA",
            "phone": None,
            "admin_name": None,
            "admin_email": None,
            "research_summary": f"Official Getty Research Institute residential scholarship / fellowship research program: {name}.",
            "member_count": None,
            "member_breakdown": None,
            "members_page_url": listing_url,
            "join_page_url": "https://www.getty.edu/about/opportunities/",
            "join_notes": "Official Getty Research Institute fellowships, grants, and opportunities portal.",
            "profile_url": url,
            "notes": f"Collected from official Getty Research Institute Scholars & Projects page ({listing_url}) on {CHECKED_ON}; member_count null."
        })
    out = {
        "id": "getty-research-institute",
        "institution": "J. Paul Getty Trust",
        "unit": "Getty Research Institute & Conservation Institute",
        "city": "Los Angeles, CA",
        "checked_on": CHECKED_ON,
        "listing_urls": [listing_url],
        "labs": labs,
        "non_lab_people": [],
    }
    (ROOT / "data" / "sources" / "getty-research-institute.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    update_target_status("getty-research-institute", "partial", f"{len(labs)} research programs/fellowships on {CHECKED_ON}")
    print(f"getty-research-institute: {len(labs)} programs")


def main():
    build_uci_physics()
    build_ucla_statistics()
    build_csulb()
    build_ucla_ece()
    build_usc_bisc()
    build_chapman()
    build_city_of_hope()
    build_kgi()
    build_carnegie_observatories()
    build_milken()
    build_getty()


if __name__ == "__main__":
    main()
