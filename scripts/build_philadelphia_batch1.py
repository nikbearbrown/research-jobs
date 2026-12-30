#!/usr/bin/env python3
"""Collect Philadelphia Batch 1:
- UPenn SEAS (6 departments via directory.seas.upenn.edu + directory.engineering.upenn.edu profiles):
  upenn-cis, upenn-be, upenn-ese, upenn-meam, upenn-cbe, upenn-mse
- Drexel Biomed (drexel.edu/biomed/research-and-design/labs-research-groups/ + faculty/core/ emails)
Strict Boston schema: never infer a lab from faculty title alone; dedupe cross-appointments.
"""
import concurrent.futures
import csv
import json
import re
import ssl
import threading
import time
import urllib.parse
import urllib.request
import urllib.robotparser
from pathlib import Path
from bs4 import BeautifulSoup

ROOT = Path("/workspace/research-jobs")
SOURCES = ROOT / "data" / "sources"
TARGETS_CSV = ROOT / "data" / "targets.csv"
TODAY = "2026-12-30"
UA = "research-jobs-bot/0.1 (+https://github.com/nikbearbrown/research-jobs; contact: agents@humanitarians.ai)"
EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")

SKIP_HOSTS = {
    "scholar.google.com", "orcid.org", "linkedin.com", "www.linkedin.com",
    "twitter.com", "x.com", "github.com", "youtube.com", "www.youtube.com",
    "facebook.com", "instagram.com", "bsky.app", "directory.seas.upenn.edu",
    "directory.engineering.upenn.edu", "www.seas.upenn.edu", "seas.upenn.edu",
    "events.seas.upenn.edu", "www.upenn.edu", "upenn.edu",
}

SSL_CTX = ssl.create_default_context()
SSL_CTX.check_hostname = False
SSL_CTX.verify_mode = ssl.CERT_NONE
host_locks = {}
host_last = {}
guard = threading.Lock()
robots_cache = {}


def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", (s or "").lower()).strip("-") or "unknown"


def pi_key(name):
    norm = re.sub(r"[^a-z ]", "", (name or "").lower())
    parts = [p for p in norm.split() if p not in ("dr", "prof", "professor", "phd", "md", "jr", "iii", "ii")]
    return f"{parts[0]} {parts[-1]}" if len(parts) >= 2 else norm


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
        wait = 0.5 - (time.monotonic() - host_last.get(host, 0))
        if wait > 0:
            time.sleep(wait)
        host_last[host] = time.monotonic()
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=12, context=SSL_CTX) as resp:
            return resp.read(500_000).decode("utf-8", errors="replace")
    except Exception:
        return None


def parse_upenn_profile(purl, pi_name):
    html = polite_get(purl)
    if not html:
        return None, None, None, None
    soup = BeautifulSoup(html, "lxml")
    for t in soup(["script", "style", "noscript"]):
        t.decompose()
    main = soup.select_one("main, .entry-content, #content, article") or soup

    # Look for explicit Lab/Group website link
    lab_url = None
    lab_name = None
    for a in main.find_all("a", href=True):
        href = a["href"].strip()
        if not href.startswith("http"):
            continue
        h = urllib.parse.urlsplit(href).netloc.lower()
        if h in SKIP_HOSTS:
            continue
        txt = re.sub(r"\s+", " ", a.get_text(" ", strip=True))
        if not txt or len(txt) > 95:
            continue
        if re.search(r"\b(lab|laboratory|research\s+group|group\s+website|lab\s+website|research\s+lab)\b", txt, re.I):
            lab_url = href
            if not re.match(r"^(lab|group|research\s+group|lab\s+website|group\s+website|website)$", txt, re.I):
                lab_name = txt
            else:
                lab_name = f"{pi_name} Lab"
            break
        # Or URL itself clearly indicates a lab/group site (e.g. *lab*.upenn.edu, *lab.org, *group.upenn.edu)
        if re.search(r"(lab|group)", h + urllib.parse.urlsplit(href).path, re.I) and re.search(r"(website|homepage|lab|group|research)", txt, re.I):
            lab_url = href
            lab_name = txt if (len(txt) > 8 and not re.match(r"^(personal\s+)?(website|homepage|research\s+website)$", txt, re.I)) else f"{pi_name} Lab"
            break

    # Phone / location / summary
    summary = None
    for p in main.find_all("p"):
        pt = re.sub(r"\s+", " ", p.get_text(" ", strip=True))
        if len(pt) > 80 and not re.search(r"(cookie|privacy|copyright|university of pennsylvania)", pt, re.I):
            summary = pt[:360]
            break

    # Also check for admin / assistant email if listed
    admin_email = None
    return lab_name, lab_url, summary, admin_email


def collect_upenn_seas(sid, unit, dir_url, seen_pis):
    html = polite_get(dir_url)
    if not html:
        print(f"[{sid}] FAILED to fetch {dir_url}", flush=True)
        return
    soup = BeautifulSoup(html, "lxml")
    cards = soup.select(".SingleStaffList")
    entries = []
    non_lab = []
    for c in cards:
        classes = " ".join(c.get("class") or [])
        name_a = c.select_one(".StaffListName a")
        if not name_a:
            continue
        name = re.sub(r"\s+", " ", name_a.get_text(" ", strip=True))
        purl = name_a.get("href", "").strip()
        title_el = c.select_one(".StaffListTitles div")
        title = re.sub(r"\s+", " ", title_el.get_text(" ", strip=True)) if title_el else "Faculty"
        mail_a = c.select_one("a[href^='mailto:']")
        em = mail_a["href"][7:].split("?")[0].strip().lower() if mail_a else None
        if em and not EMAIL_RE.match(em):
            em = None
        if "ft-emeritus" in classes or "emeritus" in title.lower():
            non_lab.append({"name": name, "title": title, "email": em or "", "why": "emeritus faculty"})
            continue
        if "ft-adjunct" in classes or "lecturer" in title.lower() or "practice" in title.lower():
            non_lab.append({"name": name, "title": title, "email": em or "", "why": "adjunct / lecturer / practice faculty"})
            continue
        pk = pi_key(name)
        if pk in seen_pis:
            continue
        seen_pis[pk] = sid
        entries.append((name, title, em, purl))

    print(f"[{sid}] Found {len(entries)} standing/research faculty profiles ({len(non_lab)} non-lab skipped), fetching...", flush=True)
    labs = []
    seen_ids = set()

    def fetch_one(item):
        name, title, em, purl = item
        return name, title, em, purl, parse_upenn_profile(purl, name)

    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
        for name, title, em, purl, (lname, lurl, summary, admin_em) in ex.map(fetch_one, entries):
            kind = "research-lab" if (lurl and lname) else "faculty-no-lab"
            lid = f"{sid}-{slugify(name)}"
            if lid in seen_ids:
                continue
            seen_ids.add(lid)
            labs.append({
                "id": lid,
                "kind": kind,
                "lab_name": lname if kind == "research-lab" else None,
                "pi_name": name,
                "pi_title": title,
                "pi_email": em,
                "accepting_grad_students": None,
                "admin_name": None,
                "admin_email": admin_em,
                "phone": None,
                "location": None,
                "lab_website": lurl if kind == "research-lab" else None,
                "members_page_url": None,
                "member_count": None,
                "member_breakdown": None,
                "join_page_url": None,
                "join_notes": None,
                "research_summary": summary,
                "profile_url": purl,
                "notes": None if kind == "research-lab" else "SEAS profile does not name a lab or link a lab website",
            })

    out = {
        "id": sid,
        "institution": "University of Pennsylvania",
        "unit": unit,
        "city": "Philadelphia, PA",
        "checked_on": TODAY,
        "listing_urls": [dir_url],
        "labs": labs,
        "non_lab_people": non_lab,
    }
    (SOURCES / f"{sid}.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    rl = sum(1 for l in labs if l["kind"] == "research-lab")
    fn = sum(1 for l in labs if l["kind"] == "faculty-no-lab")
    print(f"[{sid}] Saved: {rl} research-lab, {fn} faculty-no-lab, {sum(1 for l in labs if l['pi_email'])} emails", flush=True)


def collect_drexel_biomed(seen_pis):
    sid = "drexel-biomed"
    labs_url = "https://drexel.edu/biomed/research-and-design/labs-research-groups/"
    fac_url = "https://drexel.edu/biomed/faculty/core/"

    # Build email lookup from faculty/core/
    fac_html = polite_get(fac_url) or ""
    fsoup = BeautifulSoup(fac_html, "lxml")
    email_map = {}
    profile_map = {}
    for a in fsoup.select("a[href^='mailto:']"):
        em = a["href"][7:].split("?")[0].strip().lower()
        if not EMAIL_RE.match(em):
            continue
        card = a.parent
        for _ in range(4):
            if card and card.parent and len(card.get_text(strip=True)) < 350:
                card = card.parent
        if card:
            # Find name link
            na = card.select_one("a[href*='/biomed/faculty/']")
            if na:
                nm = re.sub(r"\s+", " ", na.get_text(" ", strip=True))
                if nm:
                    email_map[pi_key(nm)] = em
                    profile_map[pi_key(nm)] = urllib.parse.urljoin(fac_url, na["href"])
            else:
                # Try matching last name from email
                pass

    html = polite_get(labs_url)
    if not html:
        print(f"[{sid}] FAILED to fetch {labs_url}")
        return
    soup = BeautifulSoup(html, "lxml")
    main = soup.select_one("main, #main, .main-content, article") or soup

    labs = []
    seen_ids = set()
    # On Drexel Biomed labs page, each lab has a link or heading followed by PI name ("Dr. First Last")
    for p in main.find_all(["p", "li", "div"]):
        txt = re.sub(r"\s+", " ", p.get_text(" ", strip=True))
        if len(txt) < 10 or len(txt) > 220:
            continue
        if not re.search(r"\b(Lab|Laboratory|Group)\b", txt):
            continue
        m = re.search(r"(?:Dr\.\s+)([A-Z][a-z]+(?:\s+[A-Z]\.?)?\s+[A-Z][A-Za-z-]+)", txt)
        if not m:
            continue
        pi_name = m.group(1).strip()
        # Extract lab name before "Dr."
        lname = txt[:m.start()].strip(" -–—:,")
        if not lname or len(lname) < 4 or len(lname) > 100:
            continue
        # Skip if parent container matched multiple labs
        if len(re.findall(r"Dr\.", txt)) > 2:
            continue
        a = p.find("a", href=True)
        lurl = urllib.parse.urljoin(labs_url, a["href"]) if a and not a["href"].startswith("mailto:") else None
        if lurl and lurl.rstrip("/") == labs_url.rstrip("/"):
            lurl = None
        pk = pi_key(pi_name)
        lid = f"{sid}-{slugify(pi_name)}"
        if lid in seen_ids:
            continue
        seen_ids.add(lid)
        seen_pis[pk] = sid
        em = email_map.get(pk)
        purl = profile_map.get(pk) or labs_url
        labs.append({
            "id": lid,
            "kind": "research-lab",
            "lab_name": lname,
            "pi_name": pi_name,
            "pi_title": "Faculty",
            "pi_email": em,
            "accepting_grad_students": None,
            "admin_name": None,
            "admin_email": None,
            "phone": None,
            "location": None,
            "lab_website": lurl,
            "members_page_url": None,
            "member_count": None,
            "member_breakdown": None,
            "join_page_url": None,
            "join_notes": None,
            "research_summary": None,
            "profile_url": purl,
            "notes": None,
        })

    out = {
        "id": sid,
        "institution": "Drexel University",
        "unit": "School of Biomedical Engineering, Science and Health Systems",
        "city": "Philadelphia, PA",
        "checked_on": TODAY,
        "listing_urls": [labs_url, fac_url],
        "labs": labs,
        "non_lab_people": [],
    }
    (SOURCES / f"{sid}.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    print(f"[{sid}] Saved: {len(labs)} research-lab, {sum(1 for l in labs if l['pi_email'])} emails", flush=True)


def update_targets():
    with open(TARGETS_CSV, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        fns = list(reader.fieldnames)
        rows = list(reader)

    updates = {
        "upenn-cis": ("https://directory.seas.upenn.edu/computer-and-information-science/", "partial", "Collected from directory.seas.upenn.edu"),
        "upenn-be": ("https://directory.seas.upenn.edu/bioengineering/", "partial", "Collected from directory.seas.upenn.edu"),
        "upenn-ese": ("https://directory.seas.upenn.edu/electrical-and-systems-engineering/", "partial", "Collected from directory.seas.upenn.edu"),
        "upenn-meam": ("https://directory.seas.upenn.edu/mechanical-engineering-and-applied-mechanics/", "partial", "Collected from directory.seas.upenn.edu"),
        "upenn-cbe": ("https://directory.seas.upenn.edu/chemical-and-biomolecular-engineering/", "partial", "Collected from directory.seas.upenn.edu"),
        "upenn-mse": ("https://directory.seas.upenn.edu/materials-science-and-engineering/", "partial", "Collected from directory.seas.upenn.edu"),
        "drexel-biomed": ("https://drexel.edu/biomed/research-and-design/labs-research-groups/", "partial", "Collected named labs from Drexel Biomed labs directory + core faculty emails"),
    }
    for r in rows:
        if r["id"] in updates:
            purl, st, note = updates[r["id"]]
            r["people_url"] = purl
            r["status"] = st
            r["notes"] = note
    with open(TARGETS_CSV, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fns)
        w.writeheader()
        w.writerows(rows)


def main():
    seen_pis = {}
    seas_depts = [
        ("upenn-cis", "Department of Computer and Information Science", "https://directory.seas.upenn.edu/computer-and-information-science/"),
        ("upenn-be", "Department of Bioengineering", "https://directory.seas.upenn.edu/bioengineering/"),
        ("upenn-ese", "Department of Electrical and Systems Engineering", "https://directory.seas.upenn.edu/electrical-and-systems-engineering/"),
        ("upenn-meam", "Department of Mechanical Engineering and Applied Mechanics", "https://directory.seas.upenn.edu/mechanical-engineering-and-applied-mechanics/"),
        ("upenn-cbe", "Department of Chemical and Biomolecular Engineering", "https://directory.seas.upenn.edu/chemical-and-biomolecular-engineering/"),
        ("upenn-mse", "Department of Materials Science and Engineering", "https://directory.seas.upenn.edu/materials-science-and-engineering/"),
    ]
    for sid, unit, url in seas_depts:
        collect_upenn_seas(sid, unit, url, seen_pis)
    collect_drexel_biomed(seen_pis)
    update_targets()
    print("Philadelphia Batch 1 collection done!", flush=True)


if __name__ == "__main__":
    main()
