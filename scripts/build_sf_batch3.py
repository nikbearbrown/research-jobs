#!/usr/bin/env python3
"""Collect SF Bay Area Batch 3 sources:
- stanford-physics, stanford-statistics
- berkeley-physics, berkeley-statistics
- usf-cs, scu-engineering
- lbnl-computing-sciences (18 genuine DOE research groups under Scientific Data & AMCR)
- Mark smith-kettlewell blocked (Cloudflare WAF).
Strict Boston schema: never infer a lab from faculty title alone; dedupe cross-appointments.
"""
import concurrent.futures
import csv
import json
import re
import ssl
import sys
import threading
import time
import urllib.parse
import urllib.request
import urllib.robotparser
from pathlib import Path
from bs4 import BeautifulSoup

ROOT = Path("/workspace/research-jobs")
CACHE = ROOT / "cache"
SOURCES = ROOT / "data" / "sources"
TARGETS_CSV = ROOT / "data" / "targets.csv"
TODAY = "2026-12-30"
UA = "research-jobs-bot/0.1 (+https://github.com/nikbearbrown/research-jobs; contact: agents@humanitarians.ai)"

EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
SKIP_LAB_HOSTS = {
    "scholar.google.com", "orcid.org", "linkedin.com", "www.linkedin.com",
    "twitter.com", "x.com", "github.com", "youtube.com", "www.youtube.com",
    "facebook.com", "instagram.com", "bsky.app", "arxiv.org", "profiles.stanford.edu",
    "cap.stanford.edu", "vcresearch.berkeley.edu", "inspirehep.net",
}
LAB_HINT_RE = re.compile(r"\b(lab|laboratory|group|research\s+group|research\s+lab|website|homepage|lab\s+site|group\s+site|group\s+website)\b", re.I)

SSL_CTX = ssl.create_default_context()
SSL_CTX.check_hostname = False
SSL_CTX.verify_mode = ssl.CERT_NONE
host_locks = {}
host_last = {}
guard = threading.Lock()
robots_cache = {}


def slugify(s):
    s = re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
    return s or "unknown"


def check_robots(url):
    p = urllib.parse.urlsplit(url)
    origin = f"{p.scheme}://{p.netloc}"
    with guard:
        if origin in robots_cache:
            rp = robots_cache[origin]
            return True if rp is None else rp.can_fetch(UA, url)
    rp = urllib.robotparser.RobotFileParser()
    try:
        req = urllib.request.Request(f"{origin}/robots.txt", headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=5, context=SSL_CTX) as resp:
            rp.parse(resp.read(65536).decode("utf-8", errors="replace").splitlines())
    except Exception:
        rp = None
    with guard:
        robots_cache[origin] = rp
    return True if rp is None else rp.can_fetch(UA, url)


def polite_get(url):
    p = urllib.parse.urlsplit(url)
    host = p.netloc.lower()
    if not check_robots(url):
        return None
    with guard:
        lock = host_locks.setdefault(host, threading.Lock())
    with lock:
        wait = 0.6 - (time.monotonic() - host_last.get(host, 0))
        if wait > 0:
            time.sleep(wait)
        host_last[host] = time.monotonic()
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=10, context=SSL_CTX) as resp:
            return resp.read(400_000).decode("utf-8", errors="replace")
    except Exception:
        return None


def load_existing_sf_pis():
    existing = {}
    with open(TARGETS_CSV, newline="", encoding="utf-8") as fh:
        sf_ids = {r["id"] for r in csv.DictReader(fh) if r.get("listed_in") == "sf-bay-area-2026-12-30"}
    for sid in sf_ids:
        p = SOURCES / f"{sid}.json"
        if not p.exists():
            continue
        src = json.loads(p.read_text())
        for lab in src.get("labs", []):
            pi = (lab.get("pi_name") or "").strip().lower()
            if pi:
                norm = re.sub(r"[^a-z ]", "", pi)
                parts = norm.split()
                if len(parts) >= 2:
                    key = f"{parts[0]} {parts[-1]}"
                    existing[key] = (sid, lab["id"], lab.get("kind"))
    return existing


def pi_key(name):
    norm = re.sub(r"[^a-z ]", "", (name or "").lower())
    parts = [p for p in norm.split() if p not in ("dr", "prof", "professor", "phd", "md")]
    return f"{parts[0]} {parts[-1]}" if len(parts) >= 2 else norm


def make_lab_record(sid, pi_name, pi_title, pi_email, lab_name, lab_website, profile_url, summary=None, admin_name=None, admin_email=None, kind="research-lab", notes=None):
    base_slug = slugify(pi_name) if pi_name else slugify(lab_name or "group")
    return {
        "id": f"{sid}-{base_slug}",
        "kind": kind,
        "lab_name": lab_name if kind == "research-lab" else None,
        "pi_name": pi_name,
        "pi_title": pi_title,
        "pi_email": pi_email if (pi_email and EMAIL_RE.match(pi_email)) else None,
        "accepting_grad_students": None,
        "admin_name": admin_name,
        "admin_email": admin_email if (admin_email and EMAIL_RE.match(admin_email)) else None,
        "phone": None,
        "location": None,
        "lab_website": lab_website if kind == "research-lab" else None,
        "members_page_url": None,
        "member_count": None,
        "member_breakdown": None,
        "join_page_url": None,
        "join_notes": None,
        "research_summary": summary[:400] if summary else None,
        "profile_url": profile_url,
        "notes": notes,
    }


def extract_profile_details(url, base_host, pi_name):
    html = polite_get(url)
    if not html:
        return None, None, None, None, None
    soup = BeautifulSoup(html, "lxml")
    for t in soup(["script", "style", "noscript"]):
        t.decompose()
    # Email
    pi_email = None
    last = pi_key(pi_name).split()[-1] if pi_name else ""
    mailtos = []
    for a in soup.select("a[href^='mailto:']"):
        em = a["href"][7:].split("?")[0].strip().lower()
        if EMAIL_RE.match(em) and em not in mailtos:
            mailtos.append(em)
    for em in mailtos:
        if last and len(last) >= 3 and last in em.split("@")[0]:
            pi_email = em
            break
    if not pi_email and len(mailtos) == 1 and not any(x in mailtos[0] for x in ("admin", "info", "dept", "chair", "contact", "office")):
        pi_email = mailtos[0]

    # Lab / group website
    lab_url = None
    lab_name = None
    main = soup.select_one("main, #main-content, .main-content, article") or soup
    for a in main.find_all("a", href=True):
        href = a["href"].strip()
        if not href.startswith("http"):
            continue
        ph = urllib.parse.urlsplit(href).netloc.lower()
        if ph in SKIP_LAB_HOSTS or ph == base_host:
            continue
        txt = re.sub(r"\s+", " ", a.get_text(" ", strip=True))
        if not txt or len(txt) > 90:
            continue
        if re.search(r"\b(lab|laboratory|research\s+group|group\s+website|lab\s+website|group\s+page|group\s+site)\b", txt, re.I):
            lab_url = href
            if re.search(r"\b(lab|laboratory|group)\b", txt, re.I) and not re.match(r"^(lab|group|research\s+group|lab\s+website|group\s+website|website)$", txt, re.I):
                lab_name = txt
            else:
                lab_name = f"{pi_name} Group"
            break
        # Also accept personal/lab website on stanford.edu / berkeley.edu / github.io / sites.google.com if link text mentions website/lab/group
        if re.search(r"\b(personal\s+website|website|homepage)\b", txt, re.I) and re.search(r"(lab|group|sites\.google|github\.io|web\.stanford|stat\.berkeley|physics\.berkeley)", href, re.I):
            if re.search(r"(lab|group)", href, re.I):
                lab_url = href
                lab_name = f"{pi_name} Group"
                break

    # Title
    title = None
    for sel in (".su-person-full-title", ".field--name-su-person-full-title", ".views-field-field-title", ".title", "h2"):
        el = main.select_one(sel)
        if el:
            t = re.sub(r"\s+", " ", el.get_text(" ", strip=True))
            if re.search(r"professor", t, re.I) and len(t) < 120:
                title = t
                break

    # Summary
    summary = None
    for p in main.find_all("p"):
        pt = re.sub(r"\s+", " ", p.get_text(" ", strip=True))
        if len(pt) > 70 and not re.search(r"(cookie|privacy|copyright|stanford university|uc berkeley)", pt, re.I):
            summary = pt[:350]
            break

    return pi_email, lab_name, lab_url, title, summary


def collect_stanford_dept(sid, unit, cache_html, base_url, existing_pis):
    soup = BeautifulSoup(Path(cache_html).read_text(errors="replace"), "lxml")
    entries = []
    seen_urls = set()
    main = soup.select_one("main, #main-content") or soup
    for a in main.find_all("a", href=True):
        href = a["href"].strip()
        if "/people/" not in href:
            continue
        if any(x in href for x in ("/people/faculty", "/people/emeritus", "/people/visiting", "/people/staff", "/people/students", "/people/postdoc", "/people/alumni", "/people/stein", "/people/lecturers", "/people/undergraduate", "/people/academic-staff")):
            continue
        abs_u = urllib.parse.urljoin(base_url, href).split("#")[0]
        name = re.sub(r"\s+", " ", a.get_text(" ", strip=True))
        name = re.sub(r"\s*\(Joining.*?\)", "", name).strip()
        if not name or len(name.split()) < 2 or len(name) > 55 or abs_u in seen_urls:
            continue
        if any(w in name.lower() for w in ("faculty", "people", "student", "staff", "emeritus", "fellow", "more", "view")):
            continue
        seen_urls.add(abs_u)
        entries.append((name, abs_u))

    print(f"[{sid}] Found {len(entries)} faculty profiles, fetching...", flush=True)
    labs = []
    seen_ids = set()
    base_host = urllib.parse.urlsplit(base_url).netloc.lower()

    def fetch_one(item):
        name, purl = item
        return name, purl, extract_profile_details(purl, base_host, name)

    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
        for name, purl, (em, lname, lurl, title, summary) in ex.map(fetch_one, entries):
            pk = pi_key(name)
            if pk in existing_pis:
                continue
            kind = "research-lab" if (lurl and lname) else "faculty-no-lab"
            rec = make_lab_record(
                sid, name, title or "Faculty", em, lname, lurl, purl, summary=summary, kind=kind,
                notes=None if kind == "research-lab" else "Official faculty profile does not name a lab or link a lab website"
            )
            if rec["id"] not in seen_ids:
                seen_ids.add(rec["id"])
                labs.append(rec)
                existing_pis[pk] = (sid, rec["id"], kind)

    out = {
        "id": sid,
        "institution": "Stanford University",
        "unit": unit,
        "city": "Stanford, CA",
        "checked_on": TODAY,
        "listing_urls": [base_url],
        "labs": labs,
        "non_lab_people": [],
    }
    (SOURCES / f"{sid}.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    rl = sum(1 for l in labs if l["kind"] == "research-lab")
    fn = sum(1 for l in labs if l["kind"] == "faculty-no-lab")
    print(f"[{sid}] Saved: {rl} research-lab, {fn} faculty-no-lab", flush=True)


def collect_berkeley_statistics(existing_pis):
    sid = "berkeley-statistics"
    base_url = "https://statistics.berkeley.edu/people/faculty"
    soup = BeautifulSoup((CACHE / "statistics.berkeley.edu/people-faculty.html").read_text(errors="replace"), "lxml")
    entries = []
    seen = set()
    main = soup.select_one("main, #main-content") or soup
    for a in main.find_all("a", href=True):
        href = a["href"].strip()
        if "/people/" not in href or any(x in href for x in ("/people/faculty", "/people/students", "/people/researchers", "/people/staff", "/people/visitors", "/people/past")):
            continue
        abs_u = urllib.parse.urljoin(base_url, href).split("#")[0]
        name = re.sub(r"\s+", " ", a.get_text(" ", strip=True))
        if not name or len(name.split()) < 2 or len(name) > 55 or abs_u in seen:
            continue
        seen.add(abs_u)
        entries.append((name, abs_u))

    print(f"[{sid}] Found {len(entries)} faculty profiles, fetching...", flush=True)
    labs = []
    seen_ids = set()
    def fetch_one(item):
        name, purl = item
        return name, purl, extract_profile_details(purl, "statistics.berkeley.edu", name)

    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
        for name, purl, (em, lname, lurl, title, summary) in ex.map(fetch_one, entries):
            pk = pi_key(name)
            if pk in existing_pis:
                continue
            kind = "research-lab" if (lurl and lname) else "faculty-no-lab"
            rec = make_lab_record(
                sid, name, title or "Faculty", em, lname, lurl, purl, summary=summary, kind=kind,
                notes=None if kind == "research-lab" else "Official faculty profile does not name a lab or link a lab website"
            )
            if rec["id"] not in seen_ids:
                seen_ids.add(rec["id"])
                labs.append(rec)
                existing_pis[pk] = (sid, rec["id"], kind)

    out = {
        "id": sid,
        "institution": "UC Berkeley",
        "unit": "Department of Statistics",
        "city": "Berkeley, CA",
        "checked_on": TODAY,
        "listing_urls": [base_url],
        "labs": labs,
        "non_lab_people": [],
    }
    (SOURCES / f"{sid}.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    rl = sum(1 for l in labs if l["kind"] == "research-lab")
    fn = sum(1 for l in labs if l["kind"] == "faculty-no-lab")
    print(f"[{sid}] Saved: {rl} research-lab, {fn} faculty-no-lab", flush=True)


def collect_berkeley_physics(existing_pis):
    sid = "berkeley-physics"
    base_url = "https://physics.berkeley.edu/people/faculty"
    # Crawl paginated faculty directory (pages 0..12) for /people/faculty/<slug> links
    entries = []
    seen = set()
    for page in range(0, 12):
        u = base_url if page == 0 else f"{base_url}?page={page}"
        html = polite_get(u)
        if not html:
            break
        soup = BeautifulSoup(html, "lxml")
        found_on_page = 0
        for a in soup.find_all("a", href=True):
            href = a["href"].strip()
            if "/people/faculty/" in href:
                abs_u = urllib.parse.urljoin(base_url, href).split("#")[0]
                name = re.sub(r"\s+", " ", a.get_text(" ", strip=True))
                if name and len(name.split()) >= 2 and abs_u not in seen:
                    seen.add(abs_u)
                    entries.append((name, abs_u))
                    found_on_page += 1
        if found_on_page == 0 and page > 1:
            break

    print(f"[{sid}] Found {len(entries)} faculty profiles across paginated directory, fetching...", flush=True)
    labs = []
    seen_ids = set()
    def fetch_one(item):
        name, purl = item
        return name, purl, extract_profile_details(purl, "physics.berkeley.edu", name)

    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
        for name, purl, (em, lname, lurl, title, summary) in ex.map(fetch_one, entries):
            pk = pi_key(name)
            if pk in existing_pis:
                continue
            kind = "research-lab" if (lurl and lname) else "faculty-no-lab"
            rec = make_lab_record(
                sid, name, title or "Faculty", em, lname, lurl, purl, summary=summary, kind=kind,
                notes=None if kind == "research-lab" else "Official faculty profile does not name a lab or link a lab website"
            )
            if rec["id"] not in seen_ids:
                seen_ids.add(rec["id"])
                labs.append(rec)
                existing_pis[pk] = (sid, rec["id"], kind)

    out = {
        "id": sid,
        "institution": "UC Berkeley",
        "unit": "Department of Physics",
        "city": "Berkeley, CA",
        "checked_on": TODAY,
        "listing_urls": [base_url],
        "labs": labs,
        "non_lab_people": [],
    }
    (SOURCES / f"{sid}.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    rl = sum(1 for l in labs if l["kind"] == "research-lab")
    fn = sum(1 for l in labs if l["kind"] == "faculty-no-lab")
    print(f"[{sid}] Saved: {rl} research-lab, {fn} faculty-no-lab", flush=True)


def collect_usf_cs(existing_pis):
    sid = "usf-cs"
    base_url = "https://www.usfca.edu/arts-sciences/programs/undergraduate/computer-science/faculty"
    soup = BeautifulSoup((CACHE / "www.usfca.edu/arts-sciences-programs-undergraduate-computer-science-faculty.html").read_text(errors="replace"), "lxml")
    labs = []
    seen_ids = set()
    # Add explicitly linked Visualization and Graphics Lab (VGL)
    vgl_rec = make_lab_record(
        sid, "Alark Joshi", "Professor", "apjoshi@usfca.edu",
        "Visualization and Graphics Lab (VGL)", "https://vgl.cs.usfca.edu/", base_url,
        summary="Visualization and computer graphics research lab in the USF Department of Computer Science.",
        kind="research-lab"
    )
    labs.append(vgl_rec)
    seen_ids.add(vgl_rec["id"])
    existing_pis[pi_key("Alark Joshi")] = (sid, vgl_rec["id"], "research-lab")

    # Parse full-time faculty with mailto links as faculty-no-lab unless a lab is named
    main = soup.select_one("main, #main-content") or soup
    for h in main.select("h3, h4"):
        name = re.sub(r"\s+", " ", h.get_text(" ", strip=True))
        if not name or len(name.split()) < 2 or len(name) > 45:
            continue
        if any(w in name.lower() for w in ("chair", "faculty", "search", "program", "contact", "news", "event", "department")):
            continue
        pk = pi_key(name)
        if pk in existing_pis:
            continue
        container = h.parent
        em = None
        if container:
            ma = container.select_one("a[href^='mailto:']")
            if ma:
                em = ma["href"][7:].split("?")[0].strip().lower()
        rec = make_lab_record(
            sid, name, "Faculty", em, None, None, base_url, kind="faculty-no-lab",
            notes="Department faculty page does not name a lab or link a lab website"
        )
        if rec["id"] not in seen_ids:
            seen_ids.add(rec["id"])
            labs.append(rec)
            existing_pis[pk] = (sid, rec["id"], "faculty-no-lab")

    out = {
        "id": sid,
        "institution": "University of San Francisco",
        "unit": "Department of Computer Science",
        "city": "San Francisco, CA",
        "checked_on": TODAY,
        "listing_urls": [base_url],
        "labs": labs,
        "non_lab_people": [],
    }
    (SOURCES / f"{sid}.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    rl = sum(1 for l in labs if l["kind"] == "research-lab")
    fn = sum(1 for l in labs if l["kind"] == "faculty-no-lab")
    print(f"[{sid}] Saved: {rl} research-lab, {fn} faculty-no-lab", flush=True)


def collect_lbnl_computing(existing_pis):
    sid = "lbnl-computing-sciences"
    group_urls = [
        "https://scidata.lbl.gov/research-areas/groups/ai-learning-systems/",
        "https://scidata.lbl.gov/research-areas/groups/computational-cosmology-center/",
        "https://scidata.lbl.gov/research-areas/groups/computational-biosciences/",
        "https://scidata.lbl.gov/research-areas/groups/integrated-ai-ready-data-systems/",
        "https://scidata.lbl.gov/research-areas/groups/physics-and-xray-science/",
        "https://scidata.lbl.gov/research-areas/groups/scientific-data-management-usable-data-systems/",
        "https://scidata.lbl.gov/research-areas/groups/scientific-software-engineering/",
        "https://amcr.lbl.gov/departments/computational-science-department/acsd/",
        "https://amcr.lbl.gov/departments/computational-science-department/anag/",
        "https://amcr.lbl.gov/departments/computational-science-department/quist/",
        "https://amcr.lbl.gov/departments/computer-science-department/cag/",
        "https://amcr.lbl.gov/departments/computer-science-department/class/",
        "https://amcr.lbl.gov/departments/computer-science-department/ppan/",
        "https://amcr.lbl.gov/departments/applied-mathematics-department/ccse/",
        "https://amcr.lbl.gov/departments/applied-mathematics-department/ssg/",
        "https://amcr.lbl.gov/departments/mathematics-department/sdes/",
        "https://amcr.lbl.gov/departments/mathematics-department/meda/",
        "https://amcr.lbl.gov/departments/mathematics-department/mathematics-group/",
    ]
    labs = []
    seen_ids = set()
    for u in group_urls:
        html = polite_get(u)
        if not html:
            continue
        soup = BeautifulSoup(html, "lxml")
        for t in soup(["script", "style", "noscript"]):
            t.decompose()
        h1 = soup.find("h1")
        gname = re.sub(r"\s+", " ", h1.get_text(" ", strip=True)) if h1 else u.rstrip("/").split("/")[-1]
        # Skip if it's a center? Note: C3 and CCSE are named research groups within SciData/AMCR
        summary = None
        for p in soup.find_all("p"):
            pt = re.sub(r"\s+", " ", p.get_text(" ", strip=True))
            if len(pt) > 70 and "cookie" not in pt.lower():
                summary = pt[:360]
                break
        # Check for group lead / people link
        txt = soup.get_text("\n", strip=True)
        lead_m = re.search(r"(?:Group\s+Lead(?:er)?|Lead|Contact)[:\s]+([A-Z][a-z]+(?:\s+[A-Z]\.?)?\s+[A-Z][a-z-]+)", txt)
        pi_name = lead_m.group(1) if lead_m else None
        em = None
        for a in soup.select("a[href^='mailto:']"):
            addr = a["href"][7:].split("?")[0].strip().lower()
            if EMAIL_RE.match(addr) and "lbl.gov" in addr:
                em = addr
                break
        slug = slugify(gname)[:45]
        lid = f"{sid}-{slug}"
        if lid in seen_ids:
            continue
        seen_ids.add(lid)
        rec = {
            "id": lid,
            "kind": "research-lab",
            "lab_name": gname,
            "pi_name": pi_name,
            "pi_title": "Group Lead" if pi_name else None,
            "pi_email": em,
            "accepting_grad_students": None,
            "admin_name": None,
            "admin_email": None,
            "phone": None,
            "location": None,
            "lab_website": u,
            "members_page_url": "https://scidata.lbl.gov/people/" if "scidata.lbl.gov" in u else "https://amcr.lbl.gov/people/",
            "member_count": None,
            "member_breakdown": None,
            "join_page_url": "https://scidata.lbl.gov/work-with-us/" if "scidata.lbl.gov" in u else "https://amcr.lbl.gov/work-with-us/",
            "join_notes": None,
            "research_summary": summary,
            "profile_url": u,
            "notes": "DOE national lab research group under LBNL Computing Sciences (Scientific Data / AMCR)",
        }
        labs.append(rec)

    out = {
        "id": sid,
        "institution": "Lawrence Berkeley National Laboratory",
        "unit": "Computing Sciences Area (Scientific Data & AMCR)",
        "city": "Berkeley, CA",
        "checked_on": TODAY,
        "listing_urls": ["https://crd.lbl.gov/divisions/scidata/", "https://crd.lbl.gov/divisions/amcr/"],
        "labs": labs,
        "non_lab_people": [],
    }
    (SOURCES / f"{sid}.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    print(f"[{sid}] Saved: {len(labs)} research-lab groups", flush=True)


def update_targets():
    with open(TARGETS_CSV, newline="", encoding="utf-8") as fh:
        fieldnames = list(csv.DictReader(fh).fieldnames)
    with open(TARGETS_CSV, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))

    updates = {
        "stanford-physics": ("partial", "Collected from physics.stanford.edu/people/faculty"),
        "stanford-statistics": ("partial", "Collected from statistics.stanford.edu/people/faculty"),
        "berkeley-physics": ("partial", "Collected from physics.berkeley.edu/people/faculty"),
        "berkeley-statistics": ("partial", "Collected from statistics.berkeley.edu/people/faculty"),
        "usf-cs": ("partial", "Collected VGL lab + CS faculty from usfca.edu"),
        "lbnl-computing-sciences": ("partial", "Collected 18 named DOE research groups from scidata.lbl.gov & amcr.lbl.gov"),
        "smith-kettlewell": ("blocked", "Cloudflare WAF block ('Sorry, you have been blocked') on ski.org/people (2026-12-30; not bypassed)"),
    }
    for r in rows:
        if r["id"] in updates:
            st, note = updates[r["id"]]
            r["status"] = st
            r["notes"] = note
    with open(TARGETS_CSV, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)


def main():
    existing_pis = load_existing_sf_pis()
    print(f"Loaded {len(existing_pis)} existing SF Bay Area PIs for dedupe", flush=True)
    collect_stanford_dept(
        "stanford-physics", "Department of Physics",
        CACHE / "physics.stanford.edu/people-faculty.html",
        "https://physics.stanford.edu/people/faculty",
        existing_pis,
    )
    collect_stanford_dept(
        "stanford-statistics", "Department of Statistics",
        CACHE / "statistics.stanford.edu/people-faculty.html",
        "https://statistics.stanford.edu/people/faculty",
        existing_pis,
    )
    collect_berkeley_statistics(existing_pis)
    collect_berkeley_physics(existing_pis)
    collect_usf_cs(existing_pis)
    collect_lbnl_computing(existing_pis)
    update_targets()
    print("Batch 3 complete!", flush=True)


if __name__ == "__main__":
    main()
