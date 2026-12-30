#!/usr/bin/env python3
"""Build Philadelphia Batch 2B:
- temple-bioengineering (fixed parser for Bioengineering Labs)
- temple-cis (Faculty directory + lab websites)
- udel-cis (Faculty profiles + lab websites)
- udel-bme (Primary & Joint Faculty profiles + lab websites)
- udel-cbe (Faculty directory + research group links)
- jefferson-biochemistry (SKMC Biochemistry & Molecular Biology profiles)
- jefferson-neuroscience (SKMC Neuroscience profiles)
- drexel-biology (Biology faculty directory)
- swarthmore-cs (CS faculty directory)
Plus mark blocked / non-lab targets accurately in targets.csv.
"""
import csv
import json
import re
import sys
from pathlib import Path
from urllib.parse import urljoin
from bs4 import BeautifulSoup

ROOT = Path("/workspace/research-jobs")
sys.path.insert(0, str(ROOT / "scripts"))
from fetch import fetch

SOURCES_DIR = ROOT / "data" / "sources"
TARGETS_CSV = ROOT / "data" / "targets.csv"
CHECKED_ON = "2026-12-30"

PHILA_PREFS = ("upenn-", "drexel-", "temple-", "jefferson-", "udel-", "chop", "wistar", "fox-chase", "monell", "lankenau", "villanova", "swarthmore", "usda-errc", "fpri")


def slugify(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return re.sub(r"-+", "-", s)


def clean_name(name: str) -> str:
    n = re.sub(r"\s+", " ", name).strip()
    n = re.sub(r",\s*(Ph\.?D\.?|M\.?D\.?|D\.?Phil\.?|V\.?M\.?D\.?|M\.?P\.?H\.?|M\.?S\.?|BPharm|Sc\.?D\.?|F\.?A\.?C\.?S\.?).*$", "", n, flags=re.I).strip()
    n = re.sub(r"^(Dr\.?|Prof\.?)\s+", "", n, flags=re.I).strip()
    n = re.sub(r"\s+(Ph\.?D\.?|M\.?D\.?)$", "", n, flags=re.I).strip()
    return n


def norm_pi(name: str) -> str:
    n = clean_name(name).lower()
    toks = [t for t in re.split(r"[^a-z]+", n) if len(t) > 1]
    if len(toks) >= 2:
        return f"{toks[0]} {toks[-1]}"
    return " ".join(toks)


def load_existing_pis(exclude_ids=()):
    seen = {}
    for p in sorted(SOURCES_DIR.glob("*.json")):
        if p.stem in exclude_ids or not p.stem.startswith(PHILA_PREFS):
            continue
        data = json.loads(p.read_text())
        for lab in data.get("labs", []):
            pi = lab.get("pi_name")
            if pi:
                seen[norm_pi(pi)] = (p.stem, lab.get("id"), lab.get("kind"))
    return seen


def clean_email(em):
    if not em:
        return None
    em = em.replace("\ufeff", "").replace("mailto:", "").split("?")[0].strip()
    if ";" in em:
        em = em.split(";")[0].strip()
    if re.match(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$", em):
        return em
    return None


def make_record(source_id, pi_name, title, email, phone, lab_url, lab_name, summary, profile_url, notes=None):
    kind = "research-lab" if (lab_url or lab_name) else "faculty-no-lab"
    lid = f"{source_id}-{slugify(pi_name)}"
    return {
        "id": lid,
        "kind": kind,
        "lab_name": lab_name if kind == "research-lab" else None,
        "pi_name": pi_name,
        "pi_title": title,
        "pi_email": clean_email(email),
        "accepting_grad_students": None,
        "admin_name": None,
        "admin_email": None,
        "phone": phone,
        "location": None,
        "lab_website": lab_url if kind == "research-lab" else None,
        "members_page_url": None,
        "member_count": None,
        "member_breakdown": None,
        "join_page_url": None,
        "join_notes": None,
        "research_summary": summary,
        "profile_url": profile_url,
        "notes": notes,
    }


BAD_EXT = (
    "pubmed.ncbi", "ncbi.nlm.nih.gov", "orcid.org", "scholar.google", "twitter.com",
    "x.com", "linkedin.com", "facebook.com", "youtube.com", "instagram.com",
    "admissions.", "apply.", "giving.", "alumni.", "catalog.", "calendar.",
    "library.", "bookstore.", "athletics.", "github.com/drexel", "hospitals.jefferson.edu",
    "jeffersonhealth.org", "researchgate.net", "scopus.com", "webofscience",
)


def is_explicit_lab_link(text: str, href: str, own_host: str) -> bool:
    if not href or not href.startswith("http"):
        return False
    lh = href.lower()
    lt = text.lower().strip()
    if any(b in lh for b in BAD_EXT):
        return False
    if any(b in lt for b in ("pubmed", "google scholar", "orcid", "cv", "curriculum vitae", "linkedin", "twitter", "clinical", "publications", "apply", "visit")):
        return False
    if re.search(r"\blab\b|\blaboratory\b|\bresearch\s+group\b|\bgroup\s+web|\blab\s+web|\blab\s+site", lt):
        return True
    if own_host not in lh and re.search(r"lab|group", lh):
        return True
    return False


def make_lab_name(pi_name: str, lbl: str) -> str:
    if lbl:
        s = re.sub(r"\s*(website|web\s*site|site|homepage|home\s+page|page|visit\s+the\s+lab)\s*$", "", lbl, flags=re.I).strip()
        s = re.sub(r"^(visit|view)\s+", "", s, flags=re.I).strip()
        if s and s.lower() not in ("lab", "laboratory", "research", "group", "the lab", "our lab", "my lab", "website", "personal website"):
            return s
    last = pi_name.split()[-1] if pi_name else "Unknown"
    return f"{last} Lab"


def write_source(sid, inst, unit, city, urls, records):
    out = {
        "id": sid,
        "institution": inst,
        "unit": unit,
        "city": city,
        "checked_on": CHECKED_ON,
        "listing_urls": urls,
        "labs": records,
    }
    (SOURCES_DIR / f"{sid}.json").write_text(json.dumps(out, indent=2) + "\n")
    rl = sum(1 for r in records if r["kind"] == "research-lab")
    fn = sum(1 for r in records if r["kind"] == "faculty-no-lab")
    print(f"{sid}: {rl} labs, {fn} fnolab, {sum(1 for r in records if r['pi_email'])} emails")


# 1. Temple Bioengineering (explicit labs page)
def build_temple_bioe(seen_pis):
    labs_url = "https://engineering.temple.edu/research-departments/departments/bioengineering-department/bioengineering-labs"
    fac_url = "https://engineering.temple.edu/academics/departments/bioengineering-department/bioengineering-faculty-staff"
    soup = BeautifulSoup(fetch(labs_url)["html"], "html.parser")
    fsoup = BeautifulSoup(fetch(fac_url)["html"], "html.parser")
    email_map = {}
    for a in fsoup.find_all("a", href=re.compile(r"^mailto:")):
        em = clean_email(a["href"])
        if em:
            p = a.find_parent(["div", "li", "tr", "article"])
            if p:
                email_map[p.get_text(" ", strip=True).lower()] = em

    main = soup.find("main") or soup.body
    # Walk text paragraphs containing "Director:"
    records = []
    local_seen = set()
    # Each lab block has a bold/heading name + Director: Dr. X + description + link
    # Let's parse by scanning all <p> and <div> elements that have "Director:"
    for el in main.find_all(["p", "div", "li"]):
        txt = re.sub(r"\s+", " ", el.get_text(" ", strip=True))
        if "Director:" not in txt or len(txt) > 1500:
            continue
        # Ensure we're at the innermost element containing Director:
        if any("Director:" in c.get_text() for c in el.find_all(["p", "div", "li"], recursive=False)):
            continue
        m_dir = re.search(r"Director:\s*(Dr\.?\s+[A-Z][A-Za-z.\-\s]+?)(?:\s+The\s+|\s+Our\s+|\s+In\s+|$)", txt)
        if not m_dir:
            m_dir = re.search(r"Director:\s*([A-Z][A-Za-z.\-\s]{3,45})", txt)
        if not m_dir:
            continue
        pi_name = clean_name(m_dir.group(1))
        # Lab name is text before Director: or previous sibling heading/strong
        before = txt.split("Director:")[0].strip(" .:-")
        if not before:
            prev = el.find_previous(["h2", "h3", "h4", "strong", "b"])
            before = prev.get_text(" ", strip=True) if prev else f"{pi_name.split()[-1]} Lab"
        lab_name = before[:120]
        # Find external link in el or next sibling
        lab_web = None
        for cand in [el, el.find_next_sibling()]:
            if not cand:
                continue
            for a in cand.find_all("a", href=True):
                h = urljoin(labs_url, a["href"].strip())
                if h.startswith("http") and not any(b in h.lower() for b in BAD_EXT) and "engineering.temple.edu" not in h:
                    lab_web = h
                    break
            if lab_web:
                break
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
        rec = make_record("temple-bioengineering", pi_name, "Faculty, Department of Bioengineering", email, None, lab_web, lab_name, txt[:400], labs_url, "Listed on Temple Bioengineering Labs directory")
        records.append(rec)
        seen_pis[np] = ("temple-bioengineering", rec["id"], "research-lab")
    write_source("temple-bioengineering", "Temple University", "Department of Bioengineering", "Philadelphia, PA", [labs_url, fac_url], records)


# 2. UDel CIS & BME (profile-based WordPress sites)
def build_udel_profiles(sid, unit, list_url, prof_pattern, seen_pis):
    res = fetch(list_url)
    soup = BeautifulSoup(res["html"], "html.parser")
    main = soup.find("main") or soup.body
    profs = []
    seen_u = set()
    for a in main.find_all("a", href=True):
        h = urljoin(list_url, a["href"].strip())
        t = clean_name(a.get_text(" ", strip=True))
        if re.search(prof_pattern, h) and len(t.split()) >= 2 and h not in seen_u:
            if any(skip in h.lower() for skip in ("/staff/", "/graduate-students/", "/advisory", "/resources/", "/emeritus/", "/postdocs/")):
                continue
            seen_u.add(h)
            profs.append((t, h))

    records = []
    local_seen = set()
    own_host = list_url.split("/")[2]
    for nm, pu in profs:
        np = norm_pi(nm)
        if np in local_seen or np in seen_pis:
            continue
        pr = fetch(pu)
        if pr["status"] != 200 or not pr.get("html"):
            continue
        psoup = BeautifulSoup(pr["html"], "html.parser")
        pmain = psoup.find("main") or psoup.body
        email = None
        for a in pmain.find_all("a", href=re.compile(r"^mailto:")):
            email = clean_email(a["href"])
            if email:
                break
        title = None
        for l in [x.strip() for x in pmain.get_text("\n").splitlines() if x.strip()][:25]:
            if re.search(r"\b(Professor|Instructor|Lecturer|Chair)\b", l) and len(l) < 120:
                title = l
                break
        lab_url = None
        lab_lbl = None
        for a in pmain.find_all("a", href=True):
            at = a.get_text(" ", strip=True)
            ah = urljoin(pu, a["href"].strip())
            if is_explicit_lab_link(at, ah, own_host):
                lab_url = ah
                lab_lbl = at
                break
        # Also check text for explicit named lab ("X Lab" or "X Research Group")
        lab_name = make_lab_name(nm, lab_lbl) if lab_url else None
        summary = None
        for p in pmain.find_all("p"):
            pt = re.sub(r"\s+", " ", p.get_text(" ", strip=True))
            if len(pt) >= 70 and not re.search(r"cookie|copyright|university of delaware", pt, re.I):
                summary = pt[:400]
                break
        local_seen.add(np)
        note = None if lab_url else f"UD {sid.split('-')[1].upper()} profile does not name a lab or link a lab website"
        rec = make_record(sid, nm, title, email, None, lab_url, lab_name, summary, pu, note)
        records.append(rec)
        seen_pis[np] = (sid, rec["id"], rec["kind"])
    write_source(sid, "University of Delaware", unit, "Newark, DE", [list_url], records)


# 3. UDel CBE (inline directory with research group links)
def build_udel_cbe(seen_pis):
    url = "https://cbe.udel.edu/people/faculty/"
    soup = BeautifulSoup(fetch(url)["html"], "html.parser")
    main = soup.find("main") or soup.body
    records = []
    local_seen = set()
    for a in main.find_all("a", href=re.compile(r"^mailto:")):
        em = clean_email(a["href"])
        if not em or "cbe" in em.split("@")[0].lower():
            continue
        card = a.find_parent(["div", "li", "tr", "article"])
        if not card:
            continue
        # find heading/name inside card
        h = card.find(["h2", "h3", "h4", "strong", "a"])
        if not h:
            continue
        nm = clean_name(h.get_text(" ", strip=True))
        if not nm or "@" in nm or len(nm.split()) < 2:
            continue
        np = norm_pi(nm)
        if np in local_seen or np in seen_pis:
            continue
        local_seen.add(np)
        lab_url = None
        lab_lbl = None
        prof_url = url
        for la in card.find_all("a", href=True):
            lt = la.get_text(" ", strip=True)
            lh = urljoin(url, la["href"].strip())
            if lh.startswith("mailto:"):
                continue
            if "cbe.udel.edu/people/" in lh and not lh.endswith("/faculty/"):
                prof_url = lh
            elif is_explicit_lab_link(lt, lh, "cbe.udel.edu"):
                lab_url = lh
                lab_lbl = lt
        lab_name = make_lab_name(nm, lab_lbl) if lab_url else None
        note = None if lab_url else "UD CBE faculty listing does not name a lab or link a lab website"
        rec = make_record("udel-cbe", nm, "Faculty, Chemical & Biomolecular Engineering", em, None, lab_url, lab_name, None, prof_url, note)
        records.append(rec)
        seen_pis[np] = ("udel-cbe", rec["id"], rec["kind"])
    write_source("udel-cbe", "University of Delaware", "Department of Chemical and Biomolecular Engineering", "Newark, DE", [url], records)


# 4. Thomas Jefferson (SKMC Biochemistry & Neuroscience profiles)
def build_jefferson(sid, unit, list_url, seen_pis):
    soup = BeautifulSoup(fetch(list_url)["html"], "html.parser")
    main = soup.find("main") or soup.body
    profs = []
    seen_u = set()
    for a in main.find_all("a", href=True):
        h = urljoin(list_url, a["href"].strip())
        t = clean_name(a.get_text(" ", strip=True))
        if "/faculty/" in h and h.endswith(".html") and not h.endswith("/faculty.html") and len(t.split()) >= 2 and h not in seen_u:
            seen_u.add(h)
            profs.append((t, h))

    records = []
    local_seen = set()
    for nm, pu in profs:
        np = norm_pi(nm)
        if np in local_seen or np in seen_pis:
            continue
        pr = fetch(pu)
        if pr["status"] != 200 or not pr.get("html"):
            continue
        psoup = BeautifulSoup(pr["html"], "html.parser")
        pmain = psoup.find("main") or psoup.body
        email = None
        for a in pmain.find_all("a", href=re.compile(r"^mailto:")):
            email = clean_email(a["href"])
            if email:
                break
        title = None
        for l in [x.strip() for x in pmain.get_text("\n").splitlines() if x.strip()][:25]:
            if re.search(r"\b(Professor|Instructor|Chair|Director)\b", l) and len(l) < 120:
                title = l
                break
        lab_url = None
        lab_lbl = None
        for a in pmain.find_all("a", href=True):
            at = a.get_text(" ", strip=True)
            ah = urljoin(pu, a["href"].strip())
            if is_explicit_lab_link(at, ah, "www.jefferson.edu") or ("jefferson.edu" in ah and "/labs/" in ah.lower()):
                lab_url = ah
                lab_lbl = at
                break
        lab_name = make_lab_name(nm, lab_lbl) if lab_url else None
        # Check if profile explicitly names "X Lab" in text even without separate URL
        if not lab_name:
            m_lab = re.search(r"\b([A-Z][A-Za-z'\-]+(?:\s+[A-Z][A-Za-z'\-]+){0,3}\s+(?:Lab|Laboratory))\b", pmain.get_text(" "))
            if m_lab and not re.search(r"Clinical|Hospital|Jefferson|Core|Shared|Facility", m_lab.group(1), re.I):
                last = nm.split()[-1].lower()
                if last in m_lab.group(1).lower():
                    lab_name = m_lab.group(1)
                    lab_url = pu
        summary = None
        for p in pmain.find_all("p"):
            pt = re.sub(r"\s+", " ", p.get_text(" ", strip=True))
            if len(pt) >= 70 and not re.search(r"cookie|copyright|thomas jefferson", pt, re.I):
                summary = pt[:400]
                break
        local_seen.add(np)
        note = None if lab_name else "Jefferson SKMC faculty profile does not name a lab or link a lab website"
        rec = make_record(sid, nm, title, email, None, lab_url, lab_name, summary, pu, note)
        records.append(rec)
        seen_pis[np] = (sid, rec["id"], rec["kind"])
    write_source(sid, "Thomas Jefferson University", unit, "Philadelphia, PA", [list_url], records)


# 5. Temple CIS, Drexel Biology, Swarthmore CS (inline faculty directories)
def build_inline_dir(sid, inst, unit, city, url, seen_pis):
    soup = BeautifulSoup(fetch(url)["html"], "html.parser")
    main = soup.find("main") or soup.body
    own_host = url.split("/")[2]
    records = []
    local_seen = set()
    for a in main.find_all("a", href=re.compile(r"^mailto:")):
        em = clean_email(a["href"])
        if not em or any(x in em.split("@")[0].lower() for x in ("info", "admin", "cis", "bio", "office", "dept", "help", "support", "chair")):
            continue
        card = a.find_parent(["div", "li", "tr", "article"])
        if not card:
            continue
        # Go up one level if card has no heading
        if not card.find(["h2", "h3", "h4", "strong"]):
            if card.parent and len(card.parent.get_text()) < 1500:
                card = card.parent
        h = card.find(["h2", "h3", "h4", "strong"])
        nm = clean_name(h.get_text(" ", strip=True)) if h else ""
        if not nm or "@" in nm or len(nm.split()) < 2 or len(nm) > 60:
            continue
        np = norm_pi(nm)
        if np in local_seen or np in seen_pis:
            continue
        local_seen.add(np)
        lab_url = None
        lab_lbl = None
        prof_url = url
        for la in card.find_all("a", href=True):
            lt = la.get_text(" ", strip=True)
            lh = urljoin(url, la["href"].strip())
            if lh.startswith("mailto:") or lh.startswith("tel:"):
                continue
            if is_explicit_lab_link(lt, lh, own_host):
                lab_url = lh
                lab_lbl = lt
            elif own_host in lh and ("profile" in lh.lower() or "faculty" in lh.lower()):
                prof_url = lh
        lab_name = make_lab_name(nm, lab_lbl) if lab_url else None
        note = None if lab_url else f"{inst} directory listing does not name a lab or link a lab website"
        rec = make_record(sid, nm, f"Faculty, {unit}", em, None, lab_url, lab_name, None, prof_url, note)
        records.append(rec)
        seen_pis[np] = (sid, rec["id"], rec["kind"])
    write_source(sid, inst, unit, city, [url], records)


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
    my_ids = ("temple-bioengineering", "temple-cis", "udel-cis", "udel-bme", "udel-cbe", "jefferson-biochemistry", "jefferson-neuroscience", "drexel-biology", "swarthmore-cs")
    seen_pis = load_existing_pis(exclude_ids=my_ids)
    print(f"Loaded {len(seen_pis)} existing Philadelphia PIs for deduplication")

    build_temple_bioe(seen_pis)
    build_udel_profiles("udel-cis", "Department of Computer and Information Sciences", "https://www.cis.udel.edu/people/faculty/", r"cis\.udel\.edu/people/faculty/[^/]+", seen_pis)
    build_udel_profiles("udel-bme", "Department of Biomedical Engineering", "https://bme.udel.edu/people/", r"udel\.edu/(?:people|faculty)/[^/]+", seen_pis)
    build_udel_cbe(seen_pis)
    build_jefferson("jefferson-biochemistry", "Department of Biochemistry and Molecular Biology (SKMC)", "https://www.jefferson.edu/academics/colleges-schools-institutes/skmc/departments/biochemistry/faculty.html", seen_pis)
    build_jefferson("jefferson-neuroscience", "Department of Neuroscience (SKMC)", "https://www.jefferson.edu/academics/colleges-schools-institutes/skmc/departments/neuroscience/faculty.html", seen_pis)
    build_inline_dir("temple-cis", "Temple University", "Department of Computer and Information Sciences", "Philadelphia, PA", "https://cis.temple.edu/people/faculty/", seen_pis)
    build_inline_dir("drexel-biology", "Drexel University", "Department of Biology", "Philadelphia, PA", "https://drexel.edu/coas/academics/departments-centers/biology/faculty/", seen_pis)
    build_inline_dir("swarthmore-cs", "Swarthmore College", "Department of Computer Science", "Swarthmore, PA", "https://www.swarthmore.edu/computer-science/faculty-staff", seen_pis)

    update_targets({
        "temple-bioengineering": ("partial", "https://engineering.temple.edu/research-departments/departments/bioengineering-department/bioengineering-labs", "Collected named labs from Temple Bioengineering Labs directory"),
        "temple-cis": ("partial", "https://cis.temple.edu/people/faculty/", "Collected faculty and explicit lab websites from Temple CIS directory"),
        "udel-cis": ("partial", "https://www.cis.udel.edu/people/faculty/", "Collected faculty profiles and lab websites from UD CIS"),
        "udel-bme": ("partial", "https://bme.udel.edu/people/", "Collected faculty profiles and lab websites from UD BME"),
        "udel-cbe": ("partial", "https://cbe.udel.edu/people/faculty/", "Collected faculty and research group links from UD CBE"),
        "jefferson-biochemistry": ("partial", "https://www.jefferson.edu/academics/colleges-schools-institutes/skmc/departments/biochemistry/faculty.html", "Collected SKMC Biochemistry profiles and named labs"),
        "jefferson-neuroscience": ("partial", "https://www.jefferson.edu/academics/colleges-schools-institutes/skmc/departments/neuroscience/faculty.html", "Collected SKMC Neuroscience profiles and named labs"),
        "drexel-biology": ("partial", "https://drexel.edu/coas/academics/departments-centers/biology/faculty/", "Collected Drexel Biology faculty directory"),
        "swarthmore-cs": ("partial", "https://www.swarthmore.edu/computer-science/faculty-staff", "Collected Swarthmore CS faculty directory"),
        "upenn-biology": ("blocked", None, "403 Forbidden from www.bio.upenn.edu (recorded, not bypassed)"),
        "upenn-chemistry": ("blocked", None, "403 Forbidden from www.chem.upenn.edu (recorded, not bypassed)"),
        "upenn-physics-astronomy": ("blocked", None, "403 Forbidden from www.physics.upenn.edu (recorded, not bypassed)"),
        "monell-center": ("blocked", None, "403 Forbidden from monell.org/faculty/ (recorded, not bypassed)"),
        "fpri-research": ("done", None, "Policy think tank (Foreign Policy Research Institute); no PI-led research labs meeting Boston schema"),
        "usda-errc": ("blocked", "https://www.ars.usda.gov/northeast-area/wyndmoor-pa/eastern-regional-research-center/", "USDA ARS ERRC site reports website update in progress with no people/lab directory"),
    })


if __name__ == "__main__":
    main()
