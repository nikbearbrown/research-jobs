#!/usr/bin/env python3
"""Build Research Triangle Batch 2B — UNC-Chapel Hill, NC State, NCCU, EPA RTP, RTI + fix Duke Biostatistics."""
import csv
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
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
    s = re.sub(r"[^a-z0-9]+", "-", (text or "").lower()).strip("-")
    return re.sub(r"-+", "-", s)


def clean_name(name: str) -> str:
    n = re.sub(r"\s+", " ", name or "").strip()
    n = re.sub(r",\s*(Ph\.?D\.?|M\.?D\.?|D\.?Phil\.?|V\.?M\.?D\.?|M\.?P\.?H\.?|M\.?S\.?|Sc\.?D\.?|D\.?V\.?M\.?|M\.?B\.?A\.?|J\.?D\.?|F\.?A\.?A\.?S\.?|P\.?E\.?).*$", "", n, flags=re.I).strip()
    n = re.sub(r"^(Dr\.?|Prof\.?)\s+", "", n, flags=re.I).strip()
    n = re.sub(r"\s+(Ph\.?D\.?|M\.?D\.?)$", "", n, flags=re.I).strip()
    # Handle "Last, First"
    if "," in n and len(n.split(",")) == 2:
        parts = [p.strip() for p in n.split(",")]
        if parts[0] and parts[1] and len(parts[0].split()) <= 2:
            n = f"{parts[1]} {parts[0]}"
    return n


def norm_pi(name: str) -> str:
    n = clean_name(name).lower()
    toks = [t for t in re.split(r"[^a-z]+", n) if len(t) > 1]
    return f"{toks[0]} {toks[-1]}" if len(toks) >= 2 else " ".join(toks)


def decode_cf_email(href: str):
    if not href or "/cdn-cgi/l/email-protection#" not in href:
        return None
    hexstr = href.split("#", 1)[1].strip()
    try:
        key = int(hexstr[:2], 16)
        chars = [chr(int(hexstr[i:i+2], 16) ^ key) for i in range(2, len(hexstr), 2)]
        return "".join(chars)
    except Exception:
        return None


def clean_email(em):
    if not em:
        return None
    if "/cdn-cgi/l/email-protection#" in em:
        em = decode_cf_email(em) or ""
    em = em.replace("\ufeff", "").replace("mailto:", "").split("?")[0].strip()
    if ";" in em:
        em = em.split(";")[0].strip()
    return em if re.match(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$", em) else None


BAD_DOMAINS = (
    "pubmed.ncbi", "ncbi.nlm.nih.gov", "orcid.org", "scholar.google", "twitter.com",
    "x.com", "linkedin.com", "facebook.com", "youtube.com", "instagram.com",
    "researchgate.net", "scopus.com", "admissions.", "apply.", "giving.", "alumni.",
    "directory.unc.edu", "findadoc.", "unchealthcare.org", "unchealth.org",
    "calendar.", "events.", "news.", "twitter", "bsky.app", "wikipedia.org",
    "my.ncsu.edu", "mypack.ncsu.edu", "lib.ncsu.edu", "accessibility.",
)

BAD_LINK_TEXT = (
    "pubmed", "google scholar", "orcid", "cv", "curriculum vitae", "linkedin",
    "twitter", "publications", "apply", "visit", "directory", "email", "phone",
    "read more", "learn more", "back to", "download", "pdf", "news", "calendar",
    "clinical", "patient", "appointment", "faculty", "staff", "students",
    "google", "github", "my bibliography", "ncbi",
)

CENTER_WORDS = re.compile(r"\b(center|centre|institute|consortium|core\s+facility|shared\s+resource|core\s+lab|office\s+of|program\s+in|department\s+of|division\s+of|school\s+of|college\s+of|initiative|alliance|network)\b", re.I)


def extract_lab_from_profile(html: str, page_url: str, pi_name: str):
    """Inspect a faculty profile page for an explicit named lab / research group link and email."""
    soup = BeautifulSoup(html or "", "html.parser")
    main = soup.select_one("main, #main, #content, .entry-content, article, .region-content") or soup
    # Email
    email = None
    for a in main.find_all("a", href=True):
        if a["href"].startswith("mailto:") or "/cdn-cgi/l/email-protection#" in a["href"]:
            em = clean_email(a["href"])
            if em and not em.startswith(("info@", "admin@", "chair@", "webmaster@", "communications@", "help@", "contact@")):
                email = em
                break
    # Title
    title = None
    for sel in (".person-title", ".field--name-field-title", ".title", "h2.subtitle", ".position", ".job-title", ".acf-field-title"):
        el = main.select_one(sel)
        if el:
            t = el.get_text(" ", strip=True)
            if t and len(t) < 150 and "@" not in t:
                title = t
                break
    # Lab link: require explicit lab/group wording in link text or nearby heading, or dedicated lab URL
    lab_url = None
    lab_name = None
    own_host = urlparse(page_url).netloc.lower()
    for a in main.find_all("a", href=True):
        href = urljoin(page_url, a["href"]).strip()
        txt = a.get_text(" ", strip=True)
        lh = href.lower()
        lt = txt.lower()
        if not href.startswith("http") or any(b in lh for b in BAD_DOMAINS):
            continue
        if any(b == lt or lt.startswith(b + " ") for b in BAD_LINK_TEXT):
            continue
        if CENTER_WORDS.search(txt):
            continue
        # Explicit lab/group mention in link text
        if re.search(r"\b(lab|laboratory|research\s+group|group\s+website|group\s+page|lab\s+website|lab\s+site|research\s+lab)\b", lt):
            if href.rstrip("/") == page_url.rstrip("/"):
                continue
            lab_url = href
            s = re.sub(r"\s*(website|web\s*site|site|homepage|home\s+page|page|link)\s*$", "", txt, flags=re.I).strip()
            s = re.sub(r"^(visit|view|go\s+to)\s+(the\s+)?", "", s, flags=re.I).strip()
            if s and s.lower() not in ("lab", "laboratory", "research", "group", "research lab", "research group", "my lab", "our lab", "personal", "faculty"):
                lab_name = s
            else:
                last = pi_name.split()[-1] if pi_name else "Unknown"
                lab_name = f"{last} Lab"
            break
        # Dedicated lab subdomain/path on university or external site when text says Website / Lab / PI name
        if (re.search(r"(sites\.google\.com|github\.io|weebly\.com|wixsite\.com|wordpress\.com|web\.unc\.edu|labs\.unc\.edu|research\.csc\.ncsu\.edu|wordpress-projects\.wolfware|sites\.duke\.edu)", lh)
            or re.search(r"lab|group", urlparse(href).netloc.lower() + urlparse(href).path.lower())):
            if re.search(r"website|homepage|home\s*page|research|lab|group", lt) or (pi_name and pi_name.split()[-1].lower() in lt):
                if own_host not in lh or "/lab" in lh or "lab." in lh:
                    lab_url = href
                    last = pi_name.split()[-1] if pi_name else "Unknown"
                    s = re.sub(r"\s*(website|web\s*site|site|homepage|home\s+page|page)\s*$", "", txt, flags=re.I).strip()
                    if s and re.search(r"\b(lab|laboratory|group)\b", s, re.I):
                        lab_name = s
                    else:
                        lab_name = f"{last} Lab"
                    break
    return email, title, lab_url, lab_name


def make_record(source_id, pi_name, title, email, phone, lab_url, lab_name, summary, profile_url, members_url=None, join_url=None, notes=None):
    kind = "research-lab" if (lab_url or lab_name) else "faculty-no-lab"
    lid = f"{source_id}-{slugify(pi_name or lab_name)}"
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
        "people_url": members_url,
        "join_url": join_url,
        "research_summary": summary,
        "lab_size": None,
        "lab_size_note": None,
        "openings": [],
        "source_url": profile_url,
        "checked_on": CHECKED_ON,
        "notes": notes,
    }


def save_source(source_id, institution, unit, url, labs, notes=None):
    used = {}
    for lab in labs:
        base = lab["id"]
        if base in used:
            used[base] += 1
            lab["id"] = f"{base}-{used[base]}"
        else:
            used[base] = 1
    out = {
        "source_id": source_id,
        "institution": institution,
        "unit": unit,
        "source_url": url,
        "checked_on": CHECKED_ON,
        "notes": notes,
        "labs": labs,
    }
    (SOURCES_DIR / f"{source_id}.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    rl = sum(1 for l in labs if l["kind"] == "research-lab")
    fnl = sum(1 for l in labs if l["kind"] == "faculty-no-lab")
    em = sum(1 for l in labs if l.get("pi_email"))
    print(f"WROTE {source_id:28s}: {rl:3d} research-lab, {fnl:3d} faculty-no-lab, {em:3d} pi_emails", flush=True)


def is_faculty_title(txt: str) -> bool:
    if not txt:
        return True
    lt = txt.lower()
    if re.search(r"\b(emerit|graduate\s+student|phd\s+student|postdoc|postdoctoral|undergraduate|administrative|coordinator|manager|specialist|technician|accountant|receptionist|staff\b|assistant\s+to\b)\b", lt):
        return False
    return True


# 1. Fix duke-biostatistics
def build_duke_biostat():
    url = "https://biostat.duke.edu/people/faculty/primary-faculty"
    res = fetch(url)
    soup = BeautifulSoup(res.get("html") or "", "html.parser")
    seen = set()
    labs = []
    for a in soup.select("a[href*='/profile/']"):
        pi = clean_name(a.get_text(" ", strip=True))
        if not pi or len(pi.split()) < 2:
            continue
        np = norm_pi(pi)
        if np in seen:
            continue
        seen.add(np)
        prof = urljoin(url, a["href"])
        parent_txt = a.parent.parent.get_text(" | ", strip=True) if a.parent and a.parent.parent else ""
        title = None
        m = re.search(r"((?:Assistant|Associate|Research|Clinical)?\s*Professor[^|]*)", parent_txt, re.I)
        if m:
            title = m.group(1).strip()[:140]
        labs.append(make_record("duke-biostatistics", pi, title, None, None, None, None, None, prof))
    save_source("duke-biostatistics", "Duke University", "Department of Biostatistics and Bioinformatics (School of Medicine)", url, labs,
                "Primary faculty from biostat.duke.edu/people/faculty/primary-faculty; listed as faculty-no-lab unless an official lab website is named.")


# 2. Generic UNC faculty directory + profile enricher
def build_unc_dept(source_id, unit, url, prof_pattern, max_profiles=90, filter_prof_title=False):
    res = fetch(url)
    soup = BeautifulSoup(res.get("html") or "", "html.parser")
    main = soup.select_one("main, #main, #content, .entry-content, article") or soup
    cands = []
    seen = set()
    for a in main.find_all("a", href=True):
        href = urljoin(url, a["href"])
        if not re.search(prof_pattern, href):
            continue
        if href.rstrip("/") == url.rstrip("/"):
            continue
        txt = a.get_text(" ", strip=True)
        if txt.lower() in ("read more", "… read more", "view profile", "learn more", ""):
            # Try heading in parent container
            cont = a.find_parent(["article", "div", "li", "tr"])
            h = cont.find(["h2", "h3", "h4", "strong"]) if cont else None
            txt = h.get_text(" ", strip=True) if h else ""
        pi = clean_name(txt)
        if not pi or len(pi.split()) < 2 or len(pi) > 65:
            continue
        np = norm_pi(pi)
        if np in seen:
            continue
        # Check container text for email/title
        cont = a.find_parent(["article", "div", "li", "tr"])
        cont_txt = cont.get_text(" ", strip=True) if cont else ""
        if filter_prof_title:
            if not re.search(r"\b(professor|investigator|chair|distinguished|faculty)\b", cont_txt, re.I):
                continue
        if not is_faculty_title(cont_txt):
            continue
        em = None
        if cont:
            ea = cont.find("a", href=re.compile(r"^mailto:"))
            if ea:
                em = clean_email(ea["href"])
        seen.add(np)
        cands.append((pi, np, href, em))

    labs = []
    for pi, np, prof_url, dir_email in cands[:max_profiles]:
        try:
            pres = fetch(prof_url)
            if pres.get("status") == 200 and pres.get("html"):
                em, title, lurl, lname = extract_lab_from_profile(pres["html"], prof_url, pi)
                if title and not is_faculty_title(title):
                    continue
                labs.append(make_record(source_id, pi, title, em or dir_email, None, lurl, lname, None, prof_url))
            else:
                labs.append(make_record(source_id, pi, None, dir_email, None, None, None, None, prof_url))
        except Exception:
            labs.append(make_record(source_id, pi, None, dir_email, None, None, None, None, prof_url))
    save_source(source_id, "University of North Carolina at Chapel Hill", unit, url, labs,
                f"Parsed faculty directory and individual profiles from {url}; only named lab/group websites counted as research-lab.")
    return source_id, labs


# 3. NC State CSC (AI labs + Centers & Labs + Professors)
def build_ncsu_csc():
    labs = []
    seen_urls = set()
    seen_names = set()
    # A) AI Labs page
    for page_url in ("https://csc.ncsu.edu/ai/labs/", "https://csc.ncsu.edu/research/centers-and-labs/"):
        res = fetch(page_url)
        soup = BeautifulSoup(res.get("html") or "", "html.parser")
        main = soup.select_one("main, #main, .entry-content, article") or soup
        for li in main.select("li, .wp-block-group, .card, article"):
            links = li.find_all("a", href=True)
            if not links:
                continue
            lname = links[0].get_text(" ", strip=True)
            lurl = urljoin(page_url, links[0]["href"])
            if not lname or len(lname) < 3 or len(lname) > 120:
                continue
            if CENTER_WORDS.search(lname):
                continue
            if not re.search(r"\b(lab|laboratory|group|research)\b", lname, re.I) and "ai/labs" not in page_url:
                continue
            if lurl in seen_urls or slugify(lname) in seen_names:
                continue
            seen_urls.add(lurl)
            seen_names.add(slugify(lname))
            # Check text for PI / Director name
            txt = li.get_text(" ", strip=True)
            summary = txt.replace(lname, "").replace("Lab website →", "").strip()[:300] or None
            labs.append(make_record("ncsu-csc", None, None, None, None, lurl, lname, summary, page_url))
    save_source("ncsu-csc", "North Carolina State University", "Department of Computer Science", "https://csc.ncsu.edu/ai/labs/", labs,
                "Parsed named research labs from csc.ncsu.edu/ai/labs/ and csc.ncsu.edu/research/centers-and-labs/ (centers/institutes excluded).")


# 4. Generic NC State department (/group/faculty/ -> /people/<slug>/)
def build_ncsu_dept(source_id, unit, url, max_profiles=70):
    res = fetch(url)
    soup = BeautifulSoup(res.get("html") or "", "html.parser")
    main = soup.select_one("main, #main, #content, .entry-content, article") or soup
    cands = []
    seen = set()
    for a in main.find_all("a", href=True):
        href = urljoin(url, a["href"])
        if "/people/" not in href or href.rstrip("/") == url.rstrip("/"):
            continue
        pi = clean_name(a.get_text(" ", strip=True))
        if not pi or len(pi.split()) < 2 or len(pi) > 65:
            continue
        np = norm_pi(pi)
        if np in seen:
            continue
        cont = a.find_parent(["article", "div", "li"])
        em = None
        if cont:
            ea = cont.find("a", href=re.compile(r"^(mailto:|/cdn-cgi/l/email-protection#)"))
            if ea:
                em = clean_email(ea["href"])
        seen.add(np)
        cands.append((pi, np, href, em))

    labs = []
    for pi, np, prof_url, dir_email in cands[:max_profiles]:
        try:
            pres = fetch(prof_url)
            if pres.get("status") == 200 and pres.get("html"):
                em, title, lurl, lname = extract_lab_from_profile(pres["html"], prof_url, pi)
                if title and not is_faculty_title(title):
                    continue
                labs.append(make_record(source_id, pi, title, em or dir_email, None, lurl, lname, None, prof_url))
            else:
                labs.append(make_record(source_id, pi, None, dir_email, None, None, None, None, prof_url))
        except Exception:
            labs.append(make_record(source_id, pi, None, dir_email, None, None, None, None, prof_url))
    save_source(source_id, "North Carolina State University", unit, url, labs,
                f"Parsed faculty directory and profiles from {url}; only named lab/group websites counted as research-lab.")


def main():
    build_duke_biostat()

    tasks = [
        ("unc-biochemistry-biophysics", lambda: build_unc_dept("unc-biochemistry-biophysics", "Department of Biochemistry and Biophysics (School of Medicine)", "https://www.med.unc.edu/biochem/directory/", r"/biochem/directory/[^/]+/?$", max_profiles=80, filter_prof_title=True)),
        ("unc-pharmacology", lambda: build_unc_dept("unc-pharmacology", "Department of Pharmacology (School of Medicine)", "https://www.med.unc.edu/pharm/directory/", r"/pharm/directory/[^/]+/?$", max_profiles=80, filter_prof_title=True)),
        ("unc-genetics", lambda: build_unc_dept("unc-genetics", "Department of Genetics (School of Medicine)", "https://www.med.unc.edu/genetics/directory/", r"/genetics/directory/[^/]+/?$", max_profiles=80, filter_prof_title=False)),
        ("unc-cs", lambda: build_unc_dept("unc-cs", "Department of Computer Science", "https://cs.unc.edu/about/people/?wpv-designation=faculty", r"/person/[^/]+/?$", max_profiles=65, filter_prof_title=False)),
        ("unc-bme", lambda: build_unc_dept("unc-bme", "Lampe Joint Department of Biomedical Engineering (UNC / NC State)", "https://bme.unc.edu/people/primary-faculty/", r"/bme-person/[^/]+/?$", max_profiles=60, filter_prof_title=False)),
        ("unc-biology", lambda: build_unc_dept("unc-biology", "Department of Biology", "https://bio.unc.edu/people/faculty/", r"/faculty-profile/[^/]+/?$", max_profiles=70, filter_prof_title=False)),
        ("unc-chemistry", lambda: build_unc_dept("unc-chemistry", "Department of Chemistry", "https://chem.unc.edu/people/?_role=faculty", r"/people/[^/?]+/?$", max_profiles=65, filter_prof_title=False)),
        ("unc-physics-astronomy", lambda: build_unc_dept("unc-physics-astronomy", "Department of Physics and Astronomy", "https://physics.unc.edu/people-pages/faculty/", r"/people/[^/]+/?$", max_profiles=55, filter_prof_title=False)),
        ("ncsu-csc", build_ncsu_csc),
        ("ncsu-ece", lambda: build_ncsu_dept("ncsu-ece", "Department of Electrical and Computer Engineering", "https://ece.ncsu.edu/faculty/", max_profiles=70)),
        ("ncsu-mae", lambda: build_ncsu_dept("ncsu-mae", "Department of Mechanical and Aerospace Engineering", "https://mae.ncsu.edu/group/faculty/", max_profiles=65)),
        ("ncsu-cbe", lambda: build_ncsu_dept("ncsu-cbe", "Department of Chemical and Biomolecular Engineering", "https://cbe.ncsu.edu/group/faculty/", max_profiles=45)),
        ("ncsu-biology", lambda: build_ncsu_dept("ncsu-biology", "Department of Biological Sciences", "https://bio.sciences.ncsu.edu/group/faculty/", max_profiles=70)),
        ("ncsu-chemistry", lambda: build_ncsu_dept("ncsu-chemistry", "Department of Chemistry", "https://chemistry.sciences.ncsu.edu/group/faculty/current-faculty/", max_profiles=50)),
        ("ncsu-physics", lambda: build_ncsu_dept("ncsu-physics", "Department of Physics and Astronomy", "https://physics.sciences.ncsu.edu/group/faculty/", max_profiles=60)),
    ]

    with ThreadPoolExecutor(max_workers=8) as ex:
        futs = {ex.submit(fn): name for name, fn in tasks}
        for f in as_completed(futs):
            name = futs[f]
            try:
                f.result()
            except Exception as e:
                print(f"ERROR {name}: {e}", flush=True)


if __name__ == "__main__":
    main()
