#!/usr/bin/env python3
"""Fix UNC SOM + Biology + BME + Physics + Lineberger + check NCCU BRITE / EPA RTP / RTI."""
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from urllib.parse import urljoin
from bs4 import BeautifulSoup

ROOT = Path("/workspace/research-jobs")
sys.path.insert(0, str(ROOT / "scripts"))
from fetch import fetch
from build_rt_unc_ncsu_batch2 import (
    clean_name, norm_pi, clean_email, extract_lab_from_profile,
    make_record, save_source, is_faculty_title,
)

def parse_med_unc(source_id, unit, url, subdir):
    """med.unc.edu/<subdir>/directory/ — filter to Faculty section or faculty titles on profile."""
    # Check if there's a /faculty/ or /people/faculty/ page first
    base = f"https://www.med.unc.edu/{subdir}/"
    res = fetch(url)
    soup = BeautifulSoup(res.get("html") or "", "html.parser")
    # Look for faculty-only filter link on page
    fac_url = None
    for a in soup.find_all("a", href=True):
        t = a.get_text(" ", strip=True).lower()
        h = urljoin(url, a["href"])
        if ("faculty" in t or "primary" in t) and f"/{subdir}/" in h and "emerit" not in t and "adjunct" not in t:
            if "directory" in h or "people" in h or "faculty" in h:
                fac_url = h
                break
    if fac_url and fac_url != url:
        r2 = fetch(fac_url)
        if r2.get("status") == 200 and len(r2.get("html") or "") > 10000:
            url = fac_url
            soup = BeautifulSoup(r2["html"], "html.parser")
    main = soup.select_one("main, #main, #content, .entry-content, article") or soup
    cands = []
    seen = set()
    for a in main.find_all("a", href=True):
        href = urljoin(url, a["href"])
        if f"/{subdir}/directory/" not in href or href.rstrip("/").endswith("/directory"):
            continue
        pi = clean_name(a.get_text(" ", strip=True))
        if not pi or len(pi.split()) < 2 or len(pi) > 65:
            continue
        np = norm_pi(pi)
        if np in seen:
            continue
        seen.add(np)
        cands.append((pi, np, href))
    print(f"  {source_id}: {len(cands)} directory links from {url}", flush=True)
    labs = []
    for pi, np, prof_url in cands[:85]:
        try:
            pres = fetch(prof_url)
            if pres.get("status") != 200 or not pres.get("html"):
                continue
            html = pres["html"]
            # Check if this person is actually faculty (Professor / Investigator / Lab PI)
            txt_l = (pres.get("text") or "").lower()
            if not re.search(r"\b(professor|principal\s+investigator|lab\s+director|faculty)\b", txt_l[:1500]):
                continue
            if re.search(r"\b(graduate\s+student|postdoctoral\s+fellow|research\s+specialist|lab\s+manager|administrative)\b", txt_l[:600]):
                continue
            em, title, lurl, lname = extract_lab_from_profile(html, prof_url, pi)
            labs.append(make_record(source_id, pi, title, em, None, lurl, lname, None, prof_url))
        except Exception:
            pass
    save_source(source_id, "University of North Carolina at Chapel Hill", unit, url, labs,
                f"Parsed faculty profiles from {url}; non-faculty directory entries excluded; only named lab/group websites counted as research-lab.")


def parse_unc_biology():
    url = "https://bio.unc.edu/people/faculty/"
    res = fetch(url)
    soup = BeautifulSoup(res.get("html") or "", "html.parser")
    cands = []
    seen = set()
    for a in soup.select("a[href*='/faculty-profile/']"):
        href = urljoin(url, a["href"])
        if href in seen:
            continue
        seen.add(href)
        # Walk up to card container
        card = a.find_parent("div", class_=re.compile(r"row|card|faculty|item|col"))
        if card and card.parent:
            card = card.parent
        h = card.find(["h2", "h3", "h4", "strong"]) if card else None
        pi = clean_name(h.get_text(" ", strip=True)) if h else ""
        if not pi or len(pi.split()) < 2:
            # fallback from slug
            slug = href.rstrip("/").split("/")[-1]
            pi = slug.replace("-", " ").title()
        em_a = card.find("a", href=re.compile(r"^mailto:")) if card else None
        em = clean_email(em_a["href"]) if em_a else None
        cands.append((pi, href, em))
    print(f"  unc-biology: {len(cands)} profile links", flush=True)
    labs = []
    seen_np = set()
    for pi, prof_url, dir_em in cands[:85]:
        try:
            pres = fetch(prof_url)
            if pres.get("status") == 200 and pres.get("html"):
                psoup = BeautifulSoup(pres["html"], "html.parser")
                h1 = psoup.find("h1")
                if h1:
                    h1_name = clean_name(h1.get_text(" ", strip=True))
                    if len(h1_name.split()) >= 2 and len(h1_name) < 60:
                        pi = h1_name
                np = norm_pi(pi)
                if np in seen_np:
                    continue
                seen_np.add(np)
                em, title, lurl, lname = extract_lab_from_profile(pres["html"], prof_url, pi)
                labs.append(make_record("unc-biology", pi, title, em or dir_em, None, lurl, lname, None, prof_url))
        except Exception:
            pass
    save_source("unc-biology", "University of North Carolina at Chapel Hill", "Department of Biology", url, labs,
                "Parsed faculty profiles from bio.unc.edu/people/faculty/; only named lab/group websites counted as research-lab.")


def parse_unc_bme():
    url = "https://bme.unc.edu/people/primary-faculty/"
    res = fetch(url)
    soup = BeautifulSoup(res.get("html") or "", "html.parser")
    cands = []
    seen = set()
    for a in soup.select("a[href*='/bme-person/']"):
        href = urljoin(url, a["href"])
        txt = a.get_text(" ", strip=True)
        if "read more" in txt.lower() or not txt:
            continue
        pi = clean_name(txt)
        if not pi or len(pi.split()) < 2 or href in seen:
            continue
        seen.add(href)
        cands.append((pi, href))
    print(f"  unc-bme: {len(cands)} profile links", flush=True)
    labs = []
    for pi, prof_url in cands[:60]:
        try:
            pres = fetch(prof_url)
            if pres.get("status") == 200 and pres.get("html"):
                em, title, lurl, lname = extract_lab_from_profile(pres["html"], prof_url, pi)
                labs.append(make_record("unc-bme", pi, title, em, None, lurl, lname, None, prof_url))
        except Exception:
            pass
    save_source("unc-bme", "University of North Carolina at Chapel Hill", "Lampe Joint Department of Biomedical Engineering (UNC / NC State)", url, labs,
                "Parsed primary faculty profiles from bme.unc.edu/people/primary-faculty/; only named lab/group websites counted as research-lab.")


def parse_unc_physics():
    url = "https://physics.unc.edu/people-pages/faculty/"
    res = fetch(url)
    soup = BeautifulSoup(res.get("html") or "", "html.parser")
    cands = []
    seen = set()
    for a in soup.select("a[href*='/people/']"):
        href = urljoin(url, a["href"])
        if "/people-pages/" in href or href in seen:
            continue
        pi = clean_name(a.get_text(" ", strip=True))
        if not pi or len(pi.split()) < 2 or len(pi) > 60:
            continue
        seen.add(href)
        cands.append((pi, href))
    print(f"  unc-physics-astronomy: {len(cands)} profile links", flush=True)
    labs = []
    for pi, prof_url in cands[:60]:
        try:
            pres = fetch(prof_url)
            if pres.get("status") == 200 and pres.get("html"):
                em, title, lurl, lname = extract_lab_from_profile(pres["html"], prof_url, pi)
                labs.append(make_record("unc-physics-astronomy", pi, title, em, None, lurl, lname, None, prof_url))
        except Exception:
            pass
    save_source("unc-physics-astronomy", "University of North Carolina at Chapel Hill", "Department of Physics and Astronomy", url, labs,
                "Parsed faculty profiles from physics.unc.edu/people-pages/faculty/; only named lab/group websites counted as research-lab.")


def check_nccu_epa_rti():
    # NCCU BRITE
    url = "https://www.nccu.edu/directory/dept/Biomanufacturing%20Research%20Institute%20and%20Technology%20Enterprise"
    res = fetch(url)
    soup = BeautifulSoup(res.get("html") or "", "html.parser")
    labs = []
    seen = set()
    for a in soup.select("a[href*='/employee/'], a[href*='/directory/']"):
        txt = a.get_text(" ", strip=True)
        pi = clean_name(txt)
        if not pi or len(pi.split()) < 2 or len(pi) > 55:
            continue
        if any(b in pi.lower() for b in ("directory", "biomanufacturing", "search", "faculty", "staff", "department")):
            continue
        np = norm_pi(pi)
        if np in seen:
            continue
        seen.add(np)
        cont = a.find_parent(["tr", "div", "li", "article"])
        em_a = cont.find("a", href=re.compile(r"^mailto:")) if cont else None
        em = clean_email(em_a["href"]) if em_a else None
        title = None
        if cont:
            m = re.search(r"((?:Assistant|Associate|Research)?\s*Professor[^|\n]*)", cont.get_text(" | ", strip=True), re.I)
            if m:
                title = m.group(1).strip()[:120]
        if title:
            labs.append(make_record("nccu-brite", pi, title, em, None, None, None, None, urljoin(url, a["href"])))
    save_source("nccu-brite", "North Carolina Central University", "Biomanufacturing Research Institute and Technology Enterprise (BRITE)", url, labs,
                "Parsed BRITE faculty from NCCU directory; directory lists faculty without separate lab websites (recorded as faculty-no-lab).")


def main():
    tasks = [
        ("unc-biochem", lambda: parse_med_unc("unc-biochemistry-biophysics", "Department of Biochemistry and Biophysics (School of Medicine)", "https://www.med.unc.edu/biochem/directory/", "biochem")),
        ("unc-pharm", lambda: parse_med_unc("unc-pharmacology", "Department of Pharmacology (School of Medicine)", "https://www.med.unc.edu/pharm/directory/", "pharm")),
        ("unc-genetics", lambda: parse_med_unc("unc-genetics", "Department of Genetics (School of Medicine)", "https://www.med.unc.edu/genetics/directory/", "genetics")),
        ("unc-biology", parse_unc_biology),
        ("unc-bme", parse_unc_bme),
        ("unc-physics", parse_unc_physics),
        ("nccu-brite", check_nccu_epa_rti),
    ]
    with ThreadPoolExecutor(max_workers=7) as ex:
        futs = {ex.submit(fn): name for name, fn in tasks}
        for f in as_completed(futs):
            try:
                f.result()
            except Exception as e:
                print(f"ERR {futs[f]}: {e}", flush=True)

if __name__ == "__main__":
    main()
