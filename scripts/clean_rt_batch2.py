#!/usr/bin/env python3
"""Clean ncsu-csc, fix UNC SOM primary faculty (genetics, pharm, biochem), dedupe RT sources, update targets.csv."""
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
from build_rt_unc_ncsu_batch2 import (
    slugify, clean_name, norm_pi, clean_email, extract_lab_from_profile,
    make_record, save_source, is_faculty_title,
)

SOURCES_DIR = ROOT / "data" / "sources"
TARGETS_CSV = ROOT / "data" / "targets.csv"
CHECKED_ON = "2026-12-30"


def rebuild_ncsu_csc():
    # 1. Parse professors directory for emails/titles/profiles
    prof_url = "https://csc.ncsu.edu/group/faculty/professors/"
    res_p = fetch(prof_url)
    soup_p = BeautifulSoup(res_p.get("html") or "", "html.parser")
    profs = {}
    for a in soup_p.select("a[href*='/people/']"):
        pi = clean_name(a.get_text(" ", strip=True))
        if not pi or len(pi.split()) < 2 or len(pi) > 65:
            continue
        np = norm_pi(pi)
        if np in profs:
            continue
        cont = a.find_parent(["article", "div", "li"])
        em = None
        if cont:
            ea = cont.find("a", href=re.compile(r"^(mailto:|/cdn-cgi/l/email-protection#)"))
            if ea:
                em = clean_email(ea["href"])
        profs[np] = {"pi_name": pi, "email": em, "profile_url": urljoin(prof_url, a["href"])}

    # 2. Parse AI Labs page cleanly (only cards with "Led by <PI>")
    labs = []
    seen_slugs = set()
    seen_pis = set()
    ai_url = "https://csc.ncsu.edu/ai/labs/"
    res_ai = fetch(ai_url)
    soup_ai = BeautifulSoup(res_ai.get("html") or "", "html.parser")
    for li in soup_ai.select("ul.aip-cards > li, .aip-card, li"):
        txt = li.get_text(" ", strip=True)
        m_led = re.search(r"Led by\s+([A-Z][^\n]+?)(?=\s+(?:Develops|Advances|Investigates|Builds|Studies|Designs|Conducts|Combines|Integrates|Protects|Explores|Focuses|Creates|Works|Researches|Examines|Lab website)|$)", txt)
        if not m_led:
            continue
        a = li.find("a", href=True)
        if not a:
            continue
        lname = a.get_text(" ", strip=True)
        lurl = urljoin(ai_url, a["href"])
        if "#aipl-" in lurl:
            continue
        # Fix malformed relative www.ieclab.org
        if "csc.ncsu.edu/ai/labs/www." in lurl:
            lurl = "https://" + lurl.split("csc.ncsu.edu/ai/labs/", 1)[1]
        if lurl.startswith(ai_url + "#"):
            lurl = None  # anchor only, no external lab website; still a named PI-led lab on official page
        raw_pi = m_led.group(1).strip().rstrip(",.")
        # If multiple PIs ("Anupam Das, Dominik Wermke"), keep first as primary PI and note co-PI
        pi_list = [clean_name(x) for x in raw_pi.split(",") if clean_name(x)]
        pi_name = pi_list[0] if pi_list else clean_name(raw_pi)
        co_note = f"Co-led by {', '.join(pi_list[1:])}." if len(pi_list) > 1 else None
        np = norm_pi(pi_name)
        pinfo = profs.get(np, {})
        summary = txt.replace(lname, "").replace("Lab website →", "").strip()[:300]
        skey = slugify(lname)
        if skey in seen_slugs:
            continue
        seen_slugs.add(skey)
        seen_pis.add(np)
        labs.append(make_record(
            "ncsu-csc", pi_name, None, pinfo.get("email"), None,
            lurl, lname, summary, pinfo.get("profile_url", ai_url), notes=co_note
        ))

    # 3. Add remaining CSC professors without a named AI lab as faculty-no-lab (check a few centers-and-labs entries only if PI-named)
    for np, pinfo in profs.items():
        if np in seen_pis:
            continue
        seen_pis.add(np)
        labs.append(make_record(
            "ncsu-csc", pinfo["pi_name"], None, pinfo.get("email"), None,
            None, None, None, pinfo["profile_url"]
        ))

    save_source(
        "ncsu-csc", "North Carolina State University", "Department of Computer Science", ai_url, labs,
        "Audited AI Labs page (only named labs with explicit 'Led by <PI>' attribution; filter tabs, IT services, and centers excluded) matched against csc.ncsu.edu/group/faculty/professors/."
    )


def probe_and_build_med_unc():
    """Sequentially probe primary faculty pages on www.med.unc.edu (1 req/host at a time)."""
    targets = [
        ("unc-genetics", "Department of Genetics (School of Medicine)", "genetics", [
            "https://www.med.unc.edu/genetics/people/primary-faculty/",
            "https://www.med.unc.edu/genetics/people/faculty/",
            "https://www.med.unc.edu/genetics/faculty/",
        ]),
        ("unc-pharmacology", "Department of Pharmacology (School of Medicine)", "pharm", [
            "https://www.med.unc.edu/pharm/people/primaryfaculty/",
        ]),
        ("unc-biochemistry-biophysics", "Department of Biochemistry and Biophysics (School of Medicine)", "biochem", [
            "https://www.med.unc.edu/biochem/people/faculty/",
            "https://www.med.unc.edu/biochem/people/primary-faculty/",
            "https://www.med.unc.edu/biochem/faculty/",
        ]),
    ]
    for source_id, unit, subdir, urls in targets:
        good_url = None
        good_html = ""
        for u in urls:
            r = fetch(u)
            soup = BeautifulSoup(r.get("html") or "", "html.parser")
            t = soup.title.get_text(" ", strip=True).lower() if soup.title else ""
            if r.get("status") == 200 and "not found" not in t and "404" not in t and len(r.get("html") or "") > 15000:
                good_url = u
                good_html = r["html"]
                print(f"FOUND primary page for {source_id}: {u} (title={t[:50]})", flush=True)
                break
        if not good_url:
            print(f"NO primary page found for {source_id}; keeping existing filtered directory.", flush=True)
            continue
        soup = BeautifulSoup(good_html, "html.parser")
        main = soup.select_one("main, #main, #content, .entry-content, article") or soup
        cands = []
        seen = set()
        for a in main.find_all("a", href=True):
            href = urljoin(good_url, a["href"])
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
        print(f"  {source_id}: {len(cands)} primary faculty links", flush=True)
        if not cands:
            continue
        labs = []
        for pi, np, prof_url in cands[:60]:
            try:
                pres = fetch(prof_url)
                if pres.get("status") != 200 or not pres.get("html"):
                    continue
                em, title, lurl, lname = extract_lab_from_profile(pres["html"], prof_url, pi)
                if title and not is_faculty_title(title):
                    continue
                labs.append(make_record(source_id, pi, title, em, None, lurl, lname, None, prof_url))
            except Exception:
                pass
        save_source(
            source_id, "University of North Carolina at Chapel Hill", unit, good_url, labs,
            f"Parsed primary faculty directory {good_url} and individual profiles; secondary/joint appointees excluded."
        )


def dedupe_within_institution():
    """Deduplicate cross-appointed PIs within Duke, UNC, and NC State (keep first primary home)."""
    groups = {
        "Duke": ["duke-bme", "duke-ece", "duke-mems", "duke-cs", "duke-biology", "duke-chemistry", "duke-physics", "duke-neurobiology", "duke-mgm", "duke-biostatistics"],
        "UNC": ["unc-biology", "unc-chemistry", "unc-cs", "unc-bme", "unc-physics-astronomy", "unc-biochemistry-biophysics", "unc-pharmacology", "unc-genetics"],
        "NCSU": ["ncsu-csc", "ncsu-ece", "ncsu-mae", "ncsu-cbe", "ncsu-biology", "ncsu-chemistry", "ncsu-physics"],
    }
    for inst, sids in groups.items():
        seen = set()
        removed = 0
        for sid in sids:
            p = SOURCES_DIR / f"{sid}.json"
            if not p.exists():
                continue
            d = json.loads(p.read_text(encoding="utf-8"))
            kept = []
            for lab in d.get("labs", []):
                pi = lab.get("pi_name")
                if pi:
                    np = norm_pi(pi)
                    if np in seen:
                        removed += 1
                        continue
                    seen.add(np)
                kept.append(lab)
            if len(kept) != len(d.get("labs", [])):
                d["labs"] = kept
                p.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Deduped {inst}: removed {removed} cross-appointed duplicates across {len(sids)} sources.")


def update_targets():
    with open(TARGETS_CSV, newline="", encoding="utf-8") as f:
        fieldnames = None
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames
        rows = list(reader)

    status_map = {
        "duke-cs": ("partial", "https://cs.duke.edu/people/faculty", ""),
        "duke-biology": ("partial", "https://biology.duke.edu/research/labs", ""),
        "duke-chemistry": ("partial", "https://chem.duke.edu/people/faculty", ""),
        "duke-physics": ("partial", "https://physics.duke.edu/research/labs", ""),
        "duke-neurobiology": ("partial", "https://www.neuro.duke.edu/research/faculty-labs", ""),
        "duke-mgm": ("partial", "https://mgm.duke.edu/research/faculty-labs", ""),
        "duke-biostatistics": ("partial", "https://biostat.duke.edu/people/faculty/primary-faculty", ""),
        "duke-biochemistry": ("blocked", "https://www.biochem.duke.edu/research/faculty-labs", "Merged with Cell Biology; subpages redirect to homepage with no faculty directory"),
        "duke-cell-biology": ("blocked", "https://www.cellbio.duke.edu/people/primary-faculty", "Merged with Biochemistry; subpages redirect to homepage with no faculty directory"),
        "unc-cs": ("partial", "https://cs.unc.edu/about/people/?wpv-designation=faculty", ""),
        "unc-bme": ("partial", "https://bme.unc.edu/people/primary-faculty/", ""),
        "unc-biology": ("partial", "https://bio.unc.edu/people/faculty/", ""),
        "unc-chemistry": ("partial", "https://chem.unc.edu/people/?_role=faculty", ""),
        "unc-physics-astronomy": ("partial", "https://physics.unc.edu/people-pages/faculty/", ""),
        "unc-genetics": ("partial", "https://www.med.unc.edu/genetics/people/primary-faculty/", ""),
        "unc-biochemistry-biophysics": ("partial", "https://www.med.unc.edu/biochem/directory/", ""),
        "unc-pharmacology": ("partial", "https://www.med.unc.edu/pharm/people/primaryfaculty/", ""),
        "unc-microbiology-immunology": ("blocked", "https://www.med.unc.edu/microimm/directory/", "Persistent bot-check challenge ('Checking connection'); recorded, not bypassed"),
        "ncsu-csc": ("partial", "https://csc.ncsu.edu/ai/labs/", ""),
        "ncsu-ece": ("partial", "https://ece.ncsu.edu/faculty/", ""),
        "ncsu-mae": ("partial", "https://mae.ncsu.edu/group/faculty/", ""),
        "ncsu-cbe": ("partial", "https://cbe.ncsu.edu/group/faculty/", ""),
        "ncsu-biology": ("partial", "https://bio.sciences.ncsu.edu/group/faculty/", ""),
        "ncsu-chemistry": ("partial", "https://chemistry.sciences.ncsu.edu/group/faculty/current-faculty/", ""),
        "ncsu-physics": ("partial", "https://physics.sciences.ncsu.edu/group/faculty/", ""),
    }

    for r in rows:
        if r["id"] in status_map:
            st, purl, note = status_map[r["id"]]
            r["status"] = st
            r["people_url"] = purl
            if note:
                r["notes"] = note

    with open(TARGETS_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)
    print("Updated data/targets.csv")


if __name__ == "__main__":
    rebuild_ncsu_csc()
    probe_and_build_med_unc()
    dedupe_within_institution()
    update_targets()
