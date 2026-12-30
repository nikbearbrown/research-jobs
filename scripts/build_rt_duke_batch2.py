#!/usr/bin/env python3
"""Build Research Triangle Batch 2A — Duke A&S, CS, and SOM."""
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
    s = re.sub(r"[^a-z0-9]+", "-", (text or "").lower()).strip("-")
    return re.sub(r"-+", "-", s)


def clean_name(name: str) -> str:
    n = re.sub(r"\s+", " ", name or "").strip()
    n = re.sub(r",\s*(Ph\.?D\.?|M\.?D\.?|D\.?Phil\.?|V\.?M\.?D\.?|M\.?P\.?H\.?|M\.?S\.?|Sc\.?D\.?|D\.?V\.?M\.?|M\.?B\.?A\.?|J\.?D\.?).*$", "", n, flags=re.I).strip()
    n = re.sub(r"^(Dr\.?|Prof\.?)\s+", "", n, flags=re.I).strip()
    n = re.sub(r"\s+(Ph\.?D\.?|M\.?D\.?)$", "", n, flags=re.I).strip()
    return n


def norm_pi(name: str) -> str:
    n = clean_name(name).lower()
    toks = [t for t in re.split(r"[^a-z]+", n) if len(t) > 1]
    return f"{toks[0]} {toks[-1]}" if len(toks) >= 2 else " ".join(toks)


def clean_email(em):
    if not em:
        return None
    em = em.replace("\ufeff", "").replace("mailto:", "").split("?")[0].strip()
    if ";" in em:
        em = em.split(";")[0].strip()
    return em if re.match(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$", em) else None


def load_existing_duke_pis():
    seen = set()
    for fn in ("duke-bme.json", "duke-ece.json", "duke-mems.json"):
        p = SOURCES_DIR / fn
        if p.exists():
            d = json.loads(p.read_text(encoding="utf-8"))
            for lab in d.get("labs", []):
                if lab.get("pi_name"):
                    seen.add(norm_pi(lab["pi_name"]))
    return seen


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
    # Ensure unique IDs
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
    print(f"WROTE {source_id}: {rl} research-lab, {fnl} faculty-no-lab, {em} pi_emails")


BAD_EXT = (
    "pubmed.ncbi", "ncbi.nlm.nih.gov", "orcid.org", "scholar.google", "twitter.com",
    "x.com", "linkedin.com", "facebook.com", "youtube.com", "instagram.com",
    "scholars.duke.edu", "admissions.", "apply.", "giving.", "alumni.",
    "researchgate.net", "scopus.com", "github.com/duke", "duke.edu/about",
)


def parse_trinity_faculty(url, own_host):
    """Parse Duke Trinity Drupal faculty listing (cs, biology, chem, physics)."""
    res = fetch(url)
    soup = BeautifulSoup(res.get("html") or "", "html.parser")
    people = []
    # Find person cards: in Trinity Drupal, each person is in .views-row inside .view-people or .person-teaser or li/div with scholars.duke.edu link
    seen_names = set()
    for card in soup.select(".views-row, .person-teaser, .node--type-person, article"):
        # Must have a heading or scholars.duke.edu link
        name_el = card.select_one("h2, h3, h4, .views-field-title a, .person-name a, a[href*='scholars.duke.edu']")
        if not name_el:
            continue
        raw_name = name_el.get_text(" ", strip=True)
        pi = clean_name(raw_name)
        if not pi or len(pi.split()) < 2 or len(pi) > 70:
            continue
        if any(bad in pi.lower() for bad in ("chair", "director of", "faculty", "staff", "department", "postdoc", "student", "emerit", "news", "event")):
            continue
        np = norm_pi(pi)
        if np in seen_names:
            continue
        # Title
        title_el = card.select_one(".views-field-field-title, .views-field-field-duke-title, .title, .field--name-field-title, p")
        title = title_el.get_text(" ", strip=True) if title_el else None
        if title and (title == raw_name or len(title) > 160 or "@" in title):
            title = None
        if title and re.search(r"\bemerit", title, re.I):
            continue
        # Email
        em_el = card.select_one("a[href^='mailto:']")
        email = clean_email(em_el["href"]) if em_el else None
        if email and email.startswith(("chair@", "info@", "admin@", "dgs@", "dus@")):
            email = None
        # Profile URL
        prof_el = card.select_one("a[href*='scholars.duke.edu'], a[href*='/people/']")
        prof_url = urljoin(url, prof_el["href"]) if prof_el else url
        # Lab link: ONLY if text explicitly names a lab/group or URL is a lab site
        lab_url = None
        lab_name = None
        for a in card.find_all("a", href=True):
            href = urljoin(url, a["href"])
            txt = a.get_text(" ", strip=True)
            lh = href.lower()
            lt = txt.lower()
            if href.startswith("mailto:") or any(b in lh for b in BAD_EXT):
                continue
            if re.search(r"\b(lab|laboratory|research\s+group|group)\b", lt):
                lab_url = href
                s = re.sub(r"\s*(website|web\s*site|site|homepage|home\s+page|page)\s*$", "", txt, flags=re.I).strip()
                if s and s.lower() not in ("lab", "laboratory", "research", "group", "lab website", "research group"):
                    lab_name = s
                else:
                    lab_name = f"{pi.split()[-1]} Lab"
                break
        seen_names.add(np)
        people.append({
            "pi_name": pi,
            "norm": np,
            "title": title,
            "email": email,
            "profile_url": prof_url,
            "lab_url": lab_url,
            "lab_name": lab_name,
        })
    return people


def main():
    seen_duke = load_existing_duke_pis()
    print(f"Loaded {len(seen_duke)} existing Duke PIs from Batch 1")

    # 1. duke-cs
    cs_people = parse_trinity_faculty("https://cs.duke.edu/people/faculty", "cs.duke.edu")
    cs_labs = []
    for p in cs_people:
        if p["norm"] in seen_duke:
            continue
        seen_duke.add(p["norm"])
        cs_labs.append(make_record("duke-cs", p["pi_name"], p["title"], p["email"], None, p["lab_url"], p["lab_name"], None, p["profile_url"]))
    save_source("duke-cs", "Duke University", "Department of Computer Science", "https://cs.duke.edu/people/faculty", cs_labs,
                "Parsed from cs.duke.edu/people/faculty; cross-appointed Pratt faculty deduplicated against Batch 1.")

    # 2. duke-biology (combine /research/labs table + /people/faculty for emails/titles)
    bio_people = parse_trinity_faculty("https://biology.duke.edu/people/faculty", "biology.duke.edu")
    bio_by_norm = {p["norm"]: p for p in bio_people}
    res_bl = fetch("https://biology.duke.edu/research/labs")
    soup_bl = BeautifulSoup(res_bl.get("html") or "", "html.parser")
    bio_table_labs = {}
    for tr in soup_bl.select("table tr"):
        tds = tr.find_all("td")
        if len(tds) >= 2:
            pi = clean_name(tds[0].get_text(" ", strip=True))
            a = tds[1].find("a", href=True)
            lname = tds[1].get_text(" ", strip=True)
            lurl = urljoin("https://biology.duke.edu/research/labs", a["href"]) if a else None
            focus = tds[2].get_text(" ", strip=True) if len(tds) >= 3 else None
            if pi and lname:
                bio_table_labs[norm_pi(pi)] = (pi, lname, lurl, focus)
    bio_labs = []
    # First add all table labs
    for np, (pi, lname, lurl, focus) in bio_table_labs.items():
        if np in seen_duke:
            continue
        seen_duke.add(np)
        p = bio_by_norm.get(np, {})
        bio_labs.append(make_record("duke-biology", p.get("pi_name", pi), p.get("title"), p.get("email"), None, lurl, lname, focus, p.get("profile_url", "https://biology.duke.edu/research/labs")))
    # Then remaining faculty without named labs
    for p in bio_people:
        if p["norm"] in seen_duke:
            continue
        seen_duke.add(p["norm"])
        bio_labs.append(make_record("duke-biology", p["pi_name"], p["title"], p["email"], None, p["lab_url"], p["lab_name"], None, p["profile_url"]))
    save_source("duke-biology", "Duke University", "Department of Biology", "https://biology.duke.edu/research/labs", bio_labs,
                "Combined biology.duke.edu/research/labs (named labs + focus areas) with biology.duke.edu/people/faculty.")

    # 3. duke-chemistry
    chem_people = parse_trinity_faculty("https://chem.duke.edu/people/faculty", "chem.duke.edu")
    chem_labs = []
    for p in chem_people:
        if p["norm"] in seen_duke:
            continue
        seen_duke.add(p["norm"])
        chem_labs.append(make_record("duke-chemistry", p["pi_name"], p["title"], p["email"], None, p["lab_url"], p["lab_name"], None, p["profile_url"]))
    save_source("duke-chemistry", "Duke University", "Department of Chemistry", "https://chem.duke.edu/people/faculty", chem_labs,
                "Parsed from chem.duke.edu/people/faculty; named research groups recorded as research-lab.")

    # 4. duke-physics (combine /research/labs + /people/faculty; exclude Centers/Institutes)
    phys_people = parse_trinity_faculty("https://physics.duke.edu/people/faculty", "physics.duke.edu")
    phys_by_last = {p["pi_name"].split()[-1].lower(): p for p in phys_people}
    res_pl = fetch("https://physics.duke.edu/research/labs")
    soup_pl = BeautifulSoup(res_pl.get("html") or "", "html.parser")
    phys_named = {}
    main_pl = soup_pl.select_one("main, .region-content, article") or soup_pl
    for a in main_pl.find_all("a", href=True):
        txt = a.get_text(" ", strip=True)
        href = urljoin("https://physics.duke.edu/research/labs", a["href"])
        if not re.search(r"\b(lab|group|laboratory)\b", txt, re.I):
            continue
        if re.search(r"\b(center|institute|consortium|facility|shared|core|program)\b", txt, re.I):
            continue
        # Match PI by last name
        first_word = re.sub(r"[^a-z]", "", txt.split()[0].lower())
        if first_word in phys_by_last:
            p = phys_by_last[first_word]
            phys_named[p["norm"]] = (txt, href)
    phys_labs = []
    for p in phys_people:
        if p["norm"] in seen_duke:
            continue
        seen_duke.add(p["norm"])
        lname, lurl = phys_named.get(p["norm"], (p["lab_name"], p["lab_url"]))
        phys_labs.append(make_record("duke-physics", p["pi_name"], p["title"], p["email"], None, lurl, lname, None, p["profile_url"]))
    save_source("duke-physics", "Duke University", "Department of Physics", "https://physics.duke.edu/research/labs", phys_labs,
                "Combined physics.duke.edu/research/labs (PI-led labs/groups only, centers excluded) with physics.duke.edu/people/faculty.")

    # 5. duke-neurobiology (/research/faculty-labs)
    res_nl = fetch("https://www.neuro.duke.edu/research/faculty-labs")
    soup_nl = BeautifulSoup(res_nl.get("html") or "", "html.parser")
    neuro_labs = []
    seen_nl = set()
    main_nl = soup_nl.select_one("main, .region-content") or soup_nl
    for a in main_nl.find_all("a", href=True):
        href = urljoin("https://www.neuro.duke.edu/research/faculty-labs", a["href"])
        txt = a.get_text(" ", strip=True)
        if not txt or len(txt) < 4:
            continue
        if ("/research/faculty-labs/" in href or re.search(r"-lab/?$", href.lower()) or "sites.duke.edu" in href.lower()) and "#" not in href:
            if href.rstrip("/") == "https://www.neuro.duke.edu/research/faculty-labs":
                continue
            pi = clean_name(txt)
            if not pi or len(pi.split()) < 2:
                continue
            np = norm_pi(pi)
            if np in seen_duke or np in seen_nl:
                continue
            seen_nl.add(np)
            seen_duke.add(np)
            lname = f"{pi.split()[-1]} Lab"
            neuro_labs.append(make_record("duke-neurobiology", pi, None, None, None, href, lname, None, "https://www.neuro.duke.edu/research/faculty-labs"))
    save_source("duke-neurobiology", "Duke University", "Department of Neurobiology (School of Medicine)", "https://www.neuro.duke.edu/research/faculty-labs", neuro_labs,
                "Parsed from neuro.duke.edu/research/faculty-labs; cross-appointed Duke PIs deduplicated.")

    # 6. duke-mgm (/research/faculty-labs; exclude Shared Resource / Core)
    res_mgm = fetch("https://mgm.duke.edu/research/faculty-labs")
    soup_mgm = BeautifulSoup(res_mgm.get("html") or "", "html.parser")
    mgm_labs = []
    main_mgm = soup_mgm.select_one("main, .region-content") or soup_mgm
    for a in main_mgm.find_all("a", href=True):
        txt = a.get_text(" ", strip=True)
        href = urljoin("https://mgm.duke.edu/research/faculty-labs", a["href"])
        if not re.search(r"\blab\b", txt, re.I):
            continue
        if re.search(r"shared resource|core|facility|center|faculty labs", txt, re.I):
            continue
        # Extract PI surname from "Chi Lab" etc.
        pi_hint = re.sub(r"\s+Lab\b.*$", "", txt, flags=re.I).strip()
        # Check if already seen by surname? Only dedupe by full name when known; we'll fetch PI name in depth pass or now if needed
        lid_key = slugify(txt)
        if any(l["id"] == f"duke-mgm-{lid_key}" for l in mgm_labs):
            continue
        mgm_labs.append(make_record("duke-mgm", None, None, None, None, href, txt, None, "https://mgm.duke.edu/research/faculty-labs",
                                    notes="PI full name to be enriched from lab page during depth pass."))
    save_source("duke-mgm", "Duke University", "Department of Molecular Genetics and Microbiology (School of Medicine)", "https://mgm.duke.edu/research/faculty-labs", mgm_labs,
                "Parsed from mgm.duke.edu/research/faculty-labs; shared resource cores excluded.")

    # 7. duke-biostatistics (/people/faculty/primary-faculty)
    res_bs = fetch("https://biostat.duke.edu/people/faculty/primary-faculty")
    soup_bs = BeautifulSoup(res_bs.get("html") or "", "html.parser")
    bs_labs = []
    seen_bs = set()
    for card in soup_bs.select(".views-row, .person-teaser, article"):
        a = card.select_one("a[href*='/profile/']")
        if not a:
            continue
        pi = clean_name(a.get_text(" ", strip=True))
        if not pi or len(pi.split()) < 2:
            continue
        np = norm_pi(pi)
        if np in seen_duke or np in seen_bs:
            continue
        seen_bs.add(np)
        seen_duke.add(np)
        prof_url = urljoin("https://biostat.duke.edu/people/faculty/primary-faculty", a["href"])
        full_txt = card.get_text(" | ", strip=True)
        title = full_txt.replace(a.get_text(" ", strip=True), "").strip(" | ")[:140] or None
        bs_labs.append(make_record("duke-biostatistics", pi, title, None, None, None, None, None, prof_url))
    save_source("duke-biostatistics", "Duke University", "Department of Biostatistics and Bioinformatics (School of Medicine)", "https://biostat.duke.edu/people/faculty/primary-faculty", bs_labs,
                "Parsed from biostat.duke.edu/people/faculty/primary-faculty; primary faculty listed as faculty-no-lab unless an official lab website is named.")


if __name__ == "__main__":
    main()
