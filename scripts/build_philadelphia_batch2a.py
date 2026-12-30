#!/usr/bin/env python3
"""Build Philadelphia Batch 2A:
- upenn-biochemistry-biophysics (Primary Faculty + profiles)
- upenn-microbiology (Primary Faculty + profiles)
- upenn-genetics (Faculty + profiles)
- upenn-neuroscience (Primary Faculty + profiles)
- upenn-grasp (GRASP Research Groups, deduped against SEAS Batch 1)
- temple-bioengineering (Bioengineering Labs + faculty emails/titles)
"""
import csv
import json
import re
import sys
from pathlib import Path
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup

ROOT = Path("/workspace/research-jobs")
sys.path.insert(0, str(ROOT / "scripts"))
from fetch import fetch

SOURCES_DIR = ROOT / "data" / "sources"
TARGETS_CSV = ROOT / "data" / "targets.csv"
CHECKED_ON = "2026-12-30"


def slugify(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return re.sub(r"-+", "-", s)


def norm_pi(name: str) -> str:
    # Strip credentials like PhD, MD, DPhil, etc.
    n = re.sub(r",.*$", "", name).strip()
    n = re.sub(r"\b(Ph\.?D\.?|M\.?D\.?|D\.?Phil\.?|V\.?M\.?D\.?|M\.?P\.?H\.?|M\.?S\.?|Dr\.?|Jr\.?|III|II)\b", "", n, flags=re.I)
    n = re.sub(r"\s+", " ", n).strip().lower()
    # Keep first + last token for cross-appointment matching
    toks = [t for t in re.split(r"[^a-z]+", n) if len(t) > 1]
    if len(toks) >= 2:
        return f"{toks[0]} {toks[-1]}"
    return " ".join(toks)


def clean_name(name: str) -> str:
    n = re.sub(r"\s+", " ", name).strip()
    n = re.sub(r",\s*(Ph\.?D\.?|M\.?D\.?|D\.?Phil\.?|V\.?M\.?D\.?|M\.?P\.?H\.?|M\.?S\.?|BPharm).*$", "", n, flags=re.I).strip()
    n = re.sub(r"\s+(Ph\.?D\.?|M\.?D\.?)$", "", n, flags=re.I).strip()
    return n


def load_existing_pis(exclude_ids=()):
    seen = {}
    for p in sorted(SOURCES_DIR.glob("*.json")):
        if p.stem in exclude_ids:
            continue
        if not any(p.stem.startswith(pref) for pref in ("upenn-", "drexel-", "temple-", "jefferson-", "udel-", "chop", "wistar", "fox-chase", "monell", "lankenau", "villanova", "swarthmore", "usda-errc", "fpri")):
            continue
        data = json.loads(p.read_text())
        for lab in data.get("labs", []):
            pi = lab.get("pi_name")
            if pi:
                seen[norm_pi(pi)] = (p.stem, lab.get("id"), lab.get("kind"))
    return seen


def is_lab_link(text: str, href: str) -> bool:
    if not href or href.startswith("mailto:") or href.startswith("tel:") or href.startswith("#") or href.startswith("javascript:"):
        return False
    low_t = text.lower().strip()
    low_h = href.lower()
    # Reject Penn graduate group / institutional / social / pubmed / orcid / scholar links
    bad_domains = (
        "pubmed.ncbi", "ncbi.nlm.nih.gov", "orcid.org", "scholar.google", "twitter.com",
        "x.com", "linkedin.com", "facebook.com", "youtube.com", "instagram.com",
        "pennmedicine.org/providers", "med.upenn.edu/camb", "med.upenn.edu/ngg",
        "med.upenn.edu/bgs", "med.upenn.edu/gcb", "med.upenn.edu/igg", "med.upenn.edu/pgg",
        "med.upenn.edu/apps/faculty", "med.upenn.edu/biocbiop", "med.upenn.edu/micro",
        "med.upenn.edu/neuroscience", "genetics.med.upenn.edu", "pik.upenn.edu",
        "upenn.edu/about", "pennmedicine.org/for-researchers", "abramson", "epigenetics",
    )
    if any(b in low_h for b in bad_domains):
        return False
    if any(bad in low_t for bad in ("graduate group", "perelman school", "penn integrates", "primary work website", "pubmed", "google scholar", "orcid", "cv", "curriculum vitae", "biosket", "clinical profile", "penn medicine profile")):
        return False
    if re.search(r"\blab\b|\blaboratory\b|\bgroup\b|research\s+website", low_t):
        return True
    if re.search(r"lab\b|laboratory", low_h):
        return True
    return False


def extract_perelman_profile(url: str, fallback_name: str = "", fallback_email: str = None):
    res = fetch(url)
    if res["status"] != 200 or not res.get("html"):
        return None
    soup = BeautifulSoup(res["html"], "html.parser")
    main = soup.find("main") or soup.find(id=re.compile("main|content", re.I)) or soup.body
    if not main:
        return None

    # Name
    h1 = main.find("h1")
    name = clean_name(h1.get_text(" ", strip=True)) if h1 else clean_name(fallback_name)
    if not name or name.lower() in ("faculty", "primary faculty", "faculty profile"):
        h2 = main.find("h2")
        name = clean_name(h2.get_text(" ", strip=True)) if h2 else clean_name(fallback_name)

    # Title
    title = None
    text_lines = [l.strip() for l in main.get_text("\n").splitlines() if l.strip()]
    for l in text_lines[:25]:
        if re.search(r"\b(Professor|Instructor|Lecturer|Scientist|Investigator|Chair)\b", l) and len(l) < 140:
            title = l
            break

    # Email
    email = fallback_email
    for a in main.find_all("a", href=True):
        if a["href"].startswith("mailto:"):
            em = a["href"].replace("mailto:", "").split("?")[0].strip()
            if "@" in em:
                email = em
                break
    if not email:
        m = re.search(r"[A-Za-z0-9._%+-]+@(?:pennmedicine\.)?upenn\.edu", main.get_text(" "))
        if m:
            email = m.group(0)

    # Phone
    phone = None
    m_ph = re.search(r"(?:Lab|Phone|Office):\s*(\(?\d{3}\)?[\s.-]?\d{3}[\s.-]?\d{4})", main.get_text(" "))
    if m_ph:
        phone = m_ph.group(1)

    # Lab link
    lab_url = None
    lab_label = None
    for a in main.find_all("a", href=True):
        t = a.get_text(" ", strip=True)
        h = urljoin(url, a["href"].strip())
        if is_lab_link(t, h):
            lab_url = h
            lab_label = t
            break

    # Research summary: first substantial paragraph
    summary = None
    for p in main.find_all("p"):
        pt = re.sub(r"\s+", " ", p.get_text(" ", strip=True))
        if len(pt) >= 80 and not re.search(r"cookie|copyright|perelman school of medicine|skip to", pt, re.I):
            summary = pt[:400]
            break

    return {
        "name": name,
        "title": title,
        "email": email,
        "phone": phone,
        "lab_url": lab_url,
        "lab_label": lab_label,
        "summary": summary,
    }


def make_lab_name(pi_name: str, lab_label: str) -> str:
    if lab_label:
        lbl = re.sub(r"\s*(website|site|homepage|home\s+page|page)\s*$", "", lab_label, flags=re.I).strip()
        if lbl and lbl.lower() not in ("lab", "laboratory", "research", "group", "visit"):
            return lbl
    last = pi_name.split()[-1] if pi_name else "Unknown"
    return f"{last} Lab"


def make_record(source_id, pi_name, title, email, phone, lab_url, lab_name, summary, profile_url, notes=None):
    kind = "research-lab" if (lab_url or lab_name) else "faculty-no-lab"
    lid = f"{source_id}-{slugify(pi_name)}"
    return {
        "id": lid,
        "kind": kind,
        "lab_name": lab_name if kind == "research-lab" else None,
        "pi_name": pi_name,
        "pi_title": title,
        "pi_email": email,
        "accepting_grad_students": None,
        "admin_name": None,
        "admin_email": None,
        "phone": phone,
        "location": None,
        "lab_website": lab_url,
        "members_page_url": None,
        "member_count": None,
        "member_breakdown": None,
        "join_page_url": None,
        "join_notes": None,
        "research_summary": summary,
        "profile_url": profile_url,
        "notes": notes,
    }


def build_biocbiop(seen_pis):
    url = "https://www.med.upenn.edu/biocbiop/primary-faculty.html"
    res = fetch(url)
    soup = BeautifulSoup(res["html"], "html.parser")
    main = soup.find("main") or soup.body
    # Only Primary Faculty (stop at Emeritus / Secondary / Adjunct)
    records = []
    local_seen = set()
    in_primary = False
    for el in main.descendants:
        if getattr(el, "name", None) in ("h2", "h3"):
            ht = el.get_text(" ", strip=True)
            if "Primary Faculty" in ht:
                in_primary = True
                continue
            if any(k in ht for k in ("Emeritus", "Secondary", "Adjunct")):
                if in_primary:
                    break
        if not in_primary:
            continue
        if getattr(el, "name", None) == "a" and el.get("href", "").startswith("https://www.med.upenn.edu/apps/faculty/"):
            prof_url = el["href"].strip()
            raw_name = el.get_text(" ", strip=True)
            pi_name = clean_name(raw_name)
            np = norm_pi(pi_name)
            if not pi_name or np in local_seen:
                continue
            local_seen.add(np)
            if np in seen_pis:
                continue
            # Check parent container for direct lab link and email
            parent = el.find_parent(["li", "tr", "div", "p"])
            direct_lab_url = None
            direct_lab_lbl = None
            direct_email = None
            if parent:
                for a in parent.find_all("a", href=True):
                    if a["href"].startswith("mailto:"):
                        direct_email = a["href"].replace("mailto:", "").split("?")[0].strip()
                    elif is_lab_link(a.get_text(" ", strip=True), a["href"]):
                        direct_lab_url = a["href"].strip()
                        direct_lab_lbl = a.get_text(" ", strip=True)
            # Fetch profile if missing lab_url or email
            prof = extract_perelman_profile(prof_url, pi_name, direct_email)
            lab_url = direct_lab_url or (prof["lab_url"] if prof else None)
            lab_lbl = direct_lab_lbl or (prof["lab_label"] if prof else None)
            lab_name = make_lab_name(pi_name, lab_lbl) if lab_url else None
            email = direct_email or (prof["email"] if prof else None)
            title = prof["title"] if prof else "Primary Faculty, Biochemistry and Biophysics"
            phone = prof["phone"] if prof else None
            summary = prof["summary"] if prof else None
            note = None if lab_url else "Perelman Biochemistry & Biophysics profile does not name a lab or link a lab website"
            rec = make_record("upenn-biochemistry-biophysics", pi_name, title, email, phone, lab_url, lab_name, summary, prof_url, note)
            records.append(rec)
            seen_pis[np] = ("upenn-biochemistry-biophysics", rec["id"], rec["kind"])

    out = {
        "id": "upenn-biochemistry-biophysics",
        "institution": "University of Pennsylvania",
        "unit": "Department of Biochemistry and Biophysics (Perelman School of Medicine)",
        "city": "Philadelphia, PA",
        "checked_on": CHECKED_ON,
        "listing_urls": [url],
        "labs": records,
    }
    (SOURCES_DIR / "upenn-biochemistry-biophysics.json").write_text(json.dumps(out, indent=2) + "\n")
    print(f"upenn-biochemistry-biophysics: {sum(1 for r in records if r['kind']=='research-lab')} labs, {sum(1 for r in records if r['kind']=='faculty-no-lab')} fnolab")


def build_micro(seen_pis):
    url = "https://www.med.upenn.edu/micro/faculty.html"
    res = fetch(url)
    soup = BeautifulSoup(res["html"], "html.parser")
    main = soup.find("main") or soup.body
    records = []
    local_seen = set()
    # Collect primary faculty before Secondary Faculty heading
    cards = []
    for el in main.find_all(["h2", "h3", "a"]):
        if el.name == "h2" and "Secondary Faculty" in el.get_text(" ", strip=True):
            break
        if el.name == "a" and "med.upenn.edu/apps/faculty/" in el.get("href", ""):
            prof_url = el["href"].strip()
            if prof_url not in [c[0] for c in cards]:
                parent = el.find_parent(["div", "li", "article", "section"])
                h = parent.find(["h2", "h3", "h4"]) if parent else None
                nm = clean_name(h.get_text(" ", strip=True)) if h else ""
                em_a = parent.find("a", href=re.compile(r"^mailto:")) if parent else None
                em = em_a["href"].replace("mailto:", "").split("?")[0].strip() if em_a else None
                cards.append((prof_url, nm, em))

    for prof_url, nm, em in cards:
        prof = extract_perelman_profile(prof_url, nm, em)
        if not prof or not prof["name"]:
            continue
        pi_name = prof["name"]
        np = norm_pi(pi_name)
        if np in local_seen or np in seen_pis:
            continue
        local_seen.add(np)
        lab_url = prof["lab_url"]
        lab_name = make_lab_name(pi_name, prof["lab_label"]) if lab_url else None
        note = None if lab_url else "Perelman Microbiology profile does not name a lab or link a lab website"
        rec = make_record("upenn-microbiology", pi_name, prof["title"], prof["email"], prof["phone"], lab_url, lab_name, prof["summary"], prof_url, note)
        records.append(rec)
        seen_pis[np] = ("upenn-microbiology", rec["id"], rec["kind"])

    out = {
        "id": "upenn-microbiology",
        "institution": "University of Pennsylvania",
        "unit": "Department of Microbiology (Perelman School of Medicine)",
        "city": "Philadelphia, PA",
        "checked_on": CHECKED_ON,
        "listing_urls": [url],
        "labs": records,
    }
    (SOURCES_DIR / "upenn-microbiology.json").write_text(json.dumps(out, indent=2) + "\n")
    print(f"upenn-microbiology: {sum(1 for r in records if r['kind']=='research-lab')} labs, {sum(1 for r in records if r['kind']=='faculty-no-lab')} fnolab")


def build_neuro(seen_pis):
    url = "https://www.med.upenn.edu/neuroscience/primary-faculty/"
    res = fetch(url)
    soup = BeautifulSoup(res["html"], "html.parser")
    main = soup.find("main") or soup.body
    records = []
    local_seen = set()
    prof_urls = []
    for a in main.find_all("a", href=True):
        if "primary-faculty-profile/" in a["href"]:
            pu = urljoin(url, a["href"].strip())
            if pu not in [x[0] for x in prof_urls]:
                parent = a.find_parent(["div", "li", "article"])
                em_a = parent.find("a", href=re.compile(r"^mailto:")) if parent else None
                em = em_a["href"].replace("mailto:", "").split("?")[0].strip() if em_a else None
                prof_urls.append((pu, em))

    for pu, em in prof_urls:
        prof = extract_perelman_profile(pu, "", em)
        if not prof or not prof["name"]:
            continue
        pi_name = prof["name"]
        np = norm_pi(pi_name)
        if np in local_seen or np in seen_pis:
            continue
        local_seen.add(np)
        lab_url = prof["lab_url"]
        lab_name = make_lab_name(pi_name, prof["lab_label"]) if lab_url else None
        note = None if lab_url else "Perelman Neuroscience profile does not name a lab or link a lab website"
        rec = make_record("upenn-neuroscience", pi_name, prof["title"], prof["email"], prof["phone"], lab_url, lab_name, prof["summary"], pu, note)
        records.append(rec)
        seen_pis[np] = ("upenn-neuroscience", rec["id"], rec["kind"])

    out = {
        "id": "upenn-neuroscience",
        "institution": "University of Pennsylvania",
        "unit": "Department of Neuroscience (Perelman School of Medicine)",
        "city": "Philadelphia, PA",
        "checked_on": CHECKED_ON,
        "listing_urls": [url],
        "labs": records,
    }
    (SOURCES_DIR / "upenn-neuroscience.json").write_text(json.dumps(out, indent=2) + "\n")
    print(f"upenn-neuroscience: {sum(1 for r in records if r['kind']=='research-lab')} labs, {sum(1 for r in records if r['kind']=='faculty-no-lab')} fnolab")


def build_genetics(seen_pis):
    url = "https://genetics.med.upenn.edu/faculty/"
    res = fetch(url)
    soup = BeautifulSoup(res["html"], "html.parser")
    main = soup.find("main") or soup.body
    records = []
    local_seen = set()
    prof_links = []
    for a in main.find_all("a", href=True):
        if "faculty-profile/" in a["href"]:
            pu = urljoin("https://genetics.med.upenn.edu/", a["href"].strip().lstrip("/"))
            nm = clean_name(a.get_text(" ", strip=True))
            if pu not in [x[0] for x in prof_links] and nm:
                prof_links.append((pu, nm))

    for pu, nm in prof_links:
        np_pre = norm_pi(nm)
        if np_pre in local_seen or np_pre in seen_pis:
            continue
        prof = extract_perelman_profile(pu, nm, None)
        if not prof or not prof["name"]:
            continue
        pi_name = prof["name"]
        np = norm_pi(pi_name)
        if np in local_seen or np in seen_pis:
            continue
        local_seen.add(np)
        lab_url = prof["lab_url"]
        lab_name = make_lab_name(pi_name, prof["lab_label"]) if lab_url else None
        note = None if lab_url else "Perelman Genetics profile does not name a lab or link a lab website"
        rec = make_record("upenn-genetics", pi_name, prof["title"], prof["email"], prof["phone"], lab_url, lab_name, prof["summary"], pu, note)
        records.append(rec)
        seen_pis[np] = ("upenn-genetics", rec["id"], rec["kind"])

    out = {
        "id": "upenn-genetics",
        "institution": "University of Pennsylvania",
        "unit": "Department of Genetics (Perelman School of Medicine)",
        "city": "Philadelphia, PA",
        "checked_on": CHECKED_ON,
        "listing_urls": [url],
        "labs": records,
    }
    (SOURCES_DIR / "upenn-genetics.json").write_text(json.dumps(out, indent=2) + "\n")
    print(f"upenn-genetics: {sum(1 for r in records if r['kind']=='research-lab')} labs, {sum(1 for r in records if r['kind']=='faculty-no-lab')} fnolab")


def build_grasp(seen_pis):
    urls = [
        "https://www.grasp.upenn.edu/research-groups/",
        "https://www.grasp.upenn.edu/research-groups/?pg=2",
    ]
    group_links = []
    for u in urls:
        res = fetch(u)
        if res["status"] != 200:
            continue
        soup = BeautifulSoup(res["html"], "html.parser")
        main = soup.find("main") or soup.body
        for a in main.find_all("a", href=True):
            h = urljoin(u, a["href"].strip())
            if "/research-groups/" in h and h.rstrip("/") != "https://www.grasp.upenn.edu/research-groups" and "?pg=" not in h:
                if h not in [x[0] for x in group_links]:
                    group_links.append((h, a.get_text(" ", strip=True)))

    records = []
    local_seen = set()
    for gurl, raw_lbl in group_links:
        res = fetch(gurl)
        if res["status"] != 200 or not res.get("html"):
            continue
        soup = BeautifulSoup(res["html"], "html.parser")
        main = soup.find("main") or soup.body
        h1 = main.find("h1")
        lab_name = h1.get_text(" ", strip=True) if h1 else raw_lbl
        # Find PI name: look for /people/ link or Director/Faculty heading
        pi_name = None
        for a in main.find_all("a", href=True):
            if "/people/" in a["href"] and a.get_text(strip=True):
                cand = clean_name(a.get_text(" ", strip=True))
                if len(cand.split()) >= 2 and cand.lower() not in ("people", "all people"):
                    pi_name = cand
                    break
        # External lab website
        lab_web = gurl
        for a in main.find_all("a", href=True):
            h = a["href"].strip()
            t = a.get_text(" ", strip=True).lower()
            if h.startswith("http") and "grasp.upenn.edu" not in h and not any(b in h.lower() for b in ("twitter", "x.com", "youtube", "facebook", "instagram", "linkedin", "github.com/grasp")):
                if any(k in t for k in ("website", "lab", "group", "visit", "home")) or "seas.upenn.edu" in h or "lab" in h.lower():
                    lab_web = h
                    break
        email = None
        for a in main.find_all("a", href=True):
            if a["href"].startswith("mailto:"):
                em = a["href"].replace("mailto:", "").split("?")[0].strip()
                if "grasp" not in em.lower():
                    email = em
                    break
        summary = None
        for p in main.find_all("p"):
            pt = re.sub(r"\s+", " ", p.get_text(" ", strip=True))
            if len(pt) >= 60:
                summary = pt[:400]
                break

        if pi_name:
            np = norm_pi(pi_name)
            if np in local_seen:
                continue
            local_seen.add(np)
            # If PI is already a research-lab in SEAS, skip to avoid duplicate!
            if np in seen_pis and seen_pis[np][2] == "research-lab":
                continue
        lid = f"upenn-grasp-{slugify(pi_name or lab_name)}"
        rec = {
            "id": lid,
            "kind": "research-lab",
            "lab_name": lab_name,
            "pi_name": pi_name,
            "pi_title": "GRASP Laboratory Faculty" if pi_name else None,
            "pi_email": email,
            "accepting_grad_students": None,
            "admin_name": None,
            "admin_email": None,
            "phone": None,
            "location": None,
            "lab_website": lab_web,
            "members_page_url": None,
            "member_count": None,
            "member_breakdown": None,
            "join_page_url": None,
            "join_notes": None,
            "research_summary": summary,
            "profile_url": gurl,
            "notes": "Listed on official GRASP Lab Research Groups directory" + (f"; cross-listed with {seen_pis[norm_pi(pi_name)][0]} (listed as faculty-no-lab there)" if (pi_name and norm_pi(pi_name) in seen_pis) else ""),
        }
        records.append(rec)
        if pi_name:
            seen_pis[norm_pi(pi_name)] = ("upenn-grasp", lid, "research-lab")

    out = {
        "id": "upenn-grasp",
        "institution": "University of Pennsylvania",
        "unit": "GRASP Laboratory (General Robotics, Automation, Sensing & Perception)",
        "city": "Philadelphia, PA",
        "checked_on": CHECKED_ON,
        "listing_urls": urls,
        "labs": records,
    }
    (SOURCES_DIR / "upenn-grasp.json").write_text(json.dumps(out, indent=2) + "\n")
    print(f"upenn-grasp: {len(records)} labs (deduped against SEAS)")


def build_temple_bioe(seen_pis):
    labs_url = "https://engineering.temple.edu/research-departments/departments/bioengineering-department/bioengineering-labs"
    fac_url = "https://engineering.temple.edu/academics/departments/bioengineering-department/bioengineering-faculty-staff"
    res = fetch(labs_url)
    soup = BeautifulSoup(res["html"], "html.parser")
    main = soup.find("main") or soup.body

    # Also build email map from faculty page
    fres = fetch(fac_url)
    fsoup = BeautifulSoup(fres["html"], "html.parser")
    email_map = {}
    for a in fsoup.find_all("a", href=re.compile(r"^mailto:")):
        em = a["href"].replace("mailto:", "").split("?")[0].strip()
        parent = a.find_parent(["div", "li", "tr", "article"])
        if parent:
            pt = parent.get_text(" ", strip=True)
            email_map[pt.lower()] = em

    records = []
    local_seen = set()
    # Parse each h2/h3/h4 or strong heading followed by Director:
    text_blocks = main.find_all(["h2", "h3", "h4"])
    for h in text_blocks:
        lab_name = h.get_text(" ", strip=True)
        if not lab_name or lab_name.lower() in ("bioengineering labs", "academic departments", "search keywords", "contact"):
            continue
        if not re.search(r"lab|laboratory|group|center|research", lab_name, re.I):
            continue
        # Gather sibling paragraphs until next heading
        pi_name = None
        lab_web = None
        desc_parts = []
        sib = h.find_next_sibling()
        while sib and sib.name not in ("h2", "h3", "h4"):
            st = re.sub(r"\s+", " ", sib.get_text(" ", strip=True))
            if st:
                m = re.search(r"Director(?:s)?:\s*(.+?)(?:$|\.|\s{2,})", st)
                if m and not pi_name:
                    pi_name = clean_name(re.sub(r"^Dr\.?\s+", "", m.group(1).strip()))
                elif len(st) > 40:
                    desc_parts.append(st)
            for a in sib.find_all("a", href=True):
                href = urljoin(labs_url, a["href"].strip())
                if href.startswith("http") and "admissions.temple.edu" not in href and not href.startswith("mailto:"):
                    if not lab_web:
                        lab_web = href
            sib = sib.find_next_sibling()

        if not pi_name:
            continue
        np = norm_pi(pi_name)
        if np in local_seen or np in seen_pis:
            continue
        local_seen.add(np)
        email = None
        last = pi_name.split()[-1].lower()
        for k, v in email_map.items():
            if last in k:
                email = v
                break
        rec = make_record(
            "temple-bioengineering",
            pi_name,
            "Faculty, Department of Bioengineering",
            email,
            None,
            lab_web,
            lab_name,
            " ".join(desc_parts)[:400] if desc_parts else None,
            labs_url,
            "Listed on Temple Bioengineering Labs directory",
        )
        records.append(rec)
        seen_pis[np] = ("temple-bioengineering", rec["id"], "research-lab")

    out = {
        "id": "temple-bioengineering",
        "institution": "Temple University",
        "unit": "Department of Bioengineering",
        "city": "Philadelphia, PA",
        "checked_on": CHECKED_ON,
        "listing_urls": [labs_url, fac_url],
        "labs": records,
    }
    (SOURCES_DIR / "temple-bioengineering.json").write_text(json.dumps(out, indent=2) + "\n")
    print(f"temple-bioengineering: {len(records)} labs")


def update_targets(statuses):
    rows = []
    with open(TARGETS_CSV, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        fieldnames = reader.fieldnames
        for r in reader:
            if r["id"] in statuses:
                st, url, note = statuses[r["id"]]
                r["status"] = st
                if url:
                    r["people_url"] = url
                if note:
                    r["notes"] = note
            rows.append(r)
    with open(TARGETS_CSV, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)


def main():
    my_ids = ("upenn-biochemistry-biophysics", "upenn-microbiology", "upenn-genetics", "upenn-neuroscience", "upenn-grasp", "temple-bioengineering")
    seen_pis = load_existing_pis(exclude_ids=my_ids)
    print(f"Loaded {len(seen_pis)} existing Philadelphia PIs for deduplication")
    build_biocbiop(seen_pis)
    build_micro(seen_pis)
    build_neuro(seen_pis)
    build_genetics(seen_pis)
    build_grasp(seen_pis)
    build_temple_bioe(seen_pis)

    update_targets({
        "upenn-biochemistry-biophysics": ("partial", "https://www.med.upenn.edu/biocbiop/primary-faculty.html", "Collected primary faculty + lab websites from Perelman Biochemistry & Biophysics"),
        "upenn-microbiology": ("partial", "https://www.med.upenn.edu/micro/faculty.html", "Collected primary faculty + lab websites from Perelman Microbiology"),
        "upenn-neuroscience": ("partial", "https://www.med.upenn.edu/neuroscience/primary-faculty/", "Collected primary faculty + lab websites from Perelman Neuroscience"),
        "upenn-genetics": ("partial", "https://genetics.med.upenn.edu/faculty/", "Collected faculty + lab websites from Perelman Genetics"),
        "upenn-grasp": ("partial", "https://www.grasp.upenn.edu/research-groups/", "Collected GRASP research groups, deduped against SEAS"),
        "temple-bioengineering": ("partial", "https://engineering.temple.edu/research-departments/departments/bioengineering-department/bioengineering-labs", "Collected named labs from Temple Bioengineering Labs directory"),
    })


if __name__ == "__main__":
    main()
