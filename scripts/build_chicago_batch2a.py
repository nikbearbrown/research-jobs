#!/usr/bin/env python3
"""Chicago Batch 2a: UChicago CS, Northwestern McCormick (ECE/ME/MSE/ChBE), UIC (ECE/Bio/Chem/Phys)."""
import csv, json, re, sys, threading, urllib.parse
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from urllib.parse import urljoin
from bs4 import BeautifulSoup

ROOT = Path("/workspace/research-jobs")
sys.path.insert(0, str(ROOT / "scripts"))
from build_chicago_batch1 import (
    SOURCES_DIR, TARGETS_CSV, safe_fetch, clean_name, norm_pi, clean_email,
    extract_profile_info, make_lab_record, save_source, build_uchicago_cs,
    build_mccormick, build_uic,
)

def build_mccormick_full(source_id, unit, url):
    res = safe_fetch(url)
    soup = BeautifulSoup(res.get("html") or "", "html.parser")
    for tag in soup.select("nav, header, footer"):
        tag.decompose()
    cands = []
    seen = set()
    for a in soup.select("a[href*='/directory/profiles/']"):
        href = urljoin(url, a["href"])
        pi = clean_name(a.get_text(" ", strip=True))
        if not pi or len(pi.split()) < 2 or len(pi) > 55:
            continue
        np = norm_pi(pi)
        if np in seen:
            continue
        cont = a.find_parent(["div", "article", "li"])
        em_a = cont.find("a", href=re.compile(r"^mailto:")) if cont else None
        em = clean_email(em_a["href"]) if em_a else None
        seen.add(np)
        cands.append((pi, href, em))
    labs = []
    for pi, prof_url, dir_em in cands[:100]:
        pres = safe_fetch(prof_url)
        if pres.get("status") == 200 and pres.get("html"):
            em, title, lurl, lname = extract_profile_info(pres["html"], prof_url, pi)
            labs.append(make_lab_record(source_id, pi, title, em or dir_em, None, lurl, lname, prof_url))
        else:
            labs.append(make_lab_record(source_id, pi, None, dir_em, None, None, None, prof_url))
    return save_source(source_id, "Northwestern University", unit, "Evanston, IL", url, labs,
                       f"Parsed McCormick faculty directory and individual profiles from {url}; only named lab/group websites counted as research-lab.")

def build_uic_full(source_id, unit, url):
    res = safe_fetch(url)
    soup = BeautifulSoup(res.get("html") or "", "html.parser")
    for tag in soup.select("nav, header, footer"):
        tag.decompose()
    cands = []
    seen = set()
    for a in soup.select("a[href*='/profiles/']"):
        href = urljoin(url, a["href"])
        pi = clean_name(a.get_text(" ", strip=True))
        if not pi or len(pi.split()) < 2 or len(pi) > 55:
            continue
        np = norm_pi(pi)
        if np in seen:
            continue
        cont = a.find_parent(["article", "div", "li"])
        em_a = cont.find("a", href=re.compile(r"^mailto:")) if cont else None
        em = clean_email(em_a["href"]) if em_a else None
        seen.add(np)
        cands.append((pi, href, em))
    labs = []
    for pi, prof_url, dir_em in cands[:100]:
        pres = safe_fetch(prof_url)
        if pres.get("status") == 200 and pres.get("html"):
            em, title, lurl, lname = extract_profile_info(pres["html"], prof_url, pi)
            labs.append(make_lab_record(source_id, pi, title, em or dir_em, None, lurl, lname, prof_url))
        else:
            labs.append(make_lab_record(source_id, pi, None, dir_em, None, None, None, prof_url))
    return save_source(source_id, "University of Illinois Chicago", unit, "Chicago, IL", url, labs,
                       f"Parsed faculty directory and individual profiles from {url}; only named lab/group websites counted as research-lab.")

def main():
    tasks = [
        ("uchicago-cs", build_uchicago_cs),
        ("northwestern-ece", lambda: build_mccormick_full("northwestern-ece", "Department of Electrical and Computer Engineering (McCormick)", "https://www.mccormick.northwestern.edu/electrical-computer/people/faculty.html")),
        ("northwestern-me", lambda: build_mccormick_full("northwestern-me", "Department of Mechanical Engineering (McCormick)", "https://www.mccormick.northwestern.edu/mechanical/people/faculty/")),
        ("northwestern-mse", lambda: build_mccormick_full("northwestern-mse", "Department of Materials Science and Engineering (McCormick)", "https://www.mccormick.northwestern.edu/materials-science/people/faculty/")),
        ("northwestern-chbe", lambda: build_mccormick_full("northwestern-chbe", "Department of Chemical and Biological Engineering (McCormick)", "https://www.mccormick.northwestern.edu/chemical-biological/people/faculty/")),
        ("uic-ece", lambda: build_uic_full("uic-ece", "Department of Electrical and Computer Engineering", "https://ece.uic.edu/faculty-and-staff/faculty/")),
        ("uic-biology", lambda: build_uic_full("uic-biology", "Department of Biological Sciences", "https://bios.uic.edu/people/faculty/")),
        ("uic-chemistry", lambda: build_uic_full("uic-chemistry", "Department of Chemistry", "https://chem.uic.edu/people/research-faculty/")),
        ("uic-physics", lambda: build_uic_full("uic-physics", "Department of Physics", "https://phys.uic.edu/people/facultydirectory/")),
    ]
    with ThreadPoolExecutor(max_workers=6) as ex:
        futs = {ex.submit(fn): name for name, fn in tasks}
        for f in as_completed(futs):
            try:
                f.result()
            except Exception as e:
                print(f"ERR {futs[f]}: {e}", flush=True)

    # Dedupe across Northwestern sources (keeping Batch 1 first)
    seen_nu = set()
    for sid in ("northwestern-cs", "northwestern-bme", "northwestern-ece", "northwestern-me", "northwestern-mse", "northwestern-chbe"):
        p = SOURCES_DIR / f"{sid}.json"
        if not p.exists(): continue
        d = json.loads(p.read_text(encoding="utf-8"))
        before = len(d["labs"])
        kept = []
        for l in d["labs"]:
            np = norm_pi(l.get("pi_name") or "")
            if np and np in seen_nu:
                continue
            if np: seen_nu.add(np)
            kept.append(l)
        if len(kept) != before:
            d["labs"] = kept
            p.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            print(f"DEDUPE {sid}: {before} -> {len(kept)}")

    # Dedupe across UIC sources
    seen_uic = set()
    for sid in ("uic-cs", "uic-bme", "uic-ece", "uic-biology", "uic-chemistry", "uic-physics"):
        p = SOURCES_DIR / f"{sid}.json"
        if not p.exists(): continue
        d = json.loads(p.read_text(encoding="utf-8"))
        before = len(d["labs"])
        kept = []
        for l in d["labs"]:
            np = norm_pi(l.get("pi_name") or "")
            if np and np in seen_uic:
                continue
            if np: seen_uic.add(np)
            kept.append(l)
        if len(kept) != before:
            d["labs"] = kept
            p.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            print(f"DEDUPE {sid}: {before} -> {len(kept)}")

    # Update targets.csv URLs and statuses
    url_updates = {
        "uchicago-cs": "https://cs.uchicago.edu/people/uchicago-faculty/full-time-faculty/",
        "northwestern-ece": "https://www.mccormick.northwestern.edu/electrical-computer/people/faculty.html",
        "uic-chemistry": "https://chem.uic.edu/people/research-faculty/",
        "uic-physics": "https://phys.uic.edu/people/facultydirectory/",
    }
    done_ids = set(t[0] for t in tasks)
    with TARGETS_CSV.open(newline="", encoding="utf-8") as f:
        r = csv.DictReader(f)
        fns = r.fieldnames
        rows = list(r)
    for row in rows:
        if row["id"] in done_ids:
            row["status"] = "partial"
            if row["id"] in url_updates:
                row["people_url"] = url_updates[row["id"]]
    with TARGETS_CSV.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fns)
        w.writeheader()
        w.writerows(rows)

if __name__ == "__main__":
    main()
