#!/usr/bin/env python3
"""Add Atlanta (Rank 8) targets to data/targets.csv and probe Batch 1 candidate URLs."""
import csv, sys, threading, urllib.parse
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from bs4 import BeautifulSoup

ROOT = Path("/workspace/research-jobs")
sys.path.insert(0, str(ROOT / "scripts"))
from fetch import fetch

TARGETS_CSV = ROOT / "data" / "targets.csv"

ATLANTA_TARGETS = [
    # Georgia Institute of Technology (STEM/AI/Engineering)
    ("gatech-cs", "Georgia Institute of Technology", "School of Computer Science", "https://www.scs.gatech.edu/people/faculty", 1),
    ("gatech-ic", "Georgia Institute of Technology", "School of Interactive Computing", "https://ic.gatech.edu/people/faculty", 1),
    ("gatech-cse", "Georgia Institute of Technology", "School of Computational Science and Engineering", "https://cse.gatech.edu/people/faculty", 1),
    ("gatech-ece", "Georgia Institute of Technology", "School of Electrical and Computer Engineering", "https://ece.gatech.edu/directory", 1),
    ("gatech-bme", "Georgia Institute of Technology", "Wallace H. Coulter Department of Biomedical Engineering (GT/Emory)", "https://bme.gatech.edu/bme/faculty", 1),
    ("gatech-me", "Georgia Institute of Technology", "George W. Woodruff School of Mechanical Engineering", "https://www.me.gatech.edu/faculty", 1),
    ("gatech-ae", "Georgia Institute of Technology", "Daniel Guggenheim School of Aerospace Engineering", "https://ae.gatech.edu/people/faculty", 1),
    ("gatech-chbe", "Georgia Institute of Technology", "School of Chemical and Biomolecular Engineering", "https://chbe.gatech.edu/people/faculty", 1),
    ("gatech-mse", "Georgia Institute of Technology", "School of Materials Science and Engineering", "https://mse.gatech.edu/people/faculty", 1),
    ("gatech-biology", "Georgia Institute of Technology", "School of Biological Sciences", "https://biosciences.gatech.edu/people/faculty", 1),
    ("gatech-chemistry", "Georgia Institute of Technology", "School of Chemistry and Biochemistry", "https://chemistry.gatech.edu/people/faculty", 1),
    ("gatech-physics", "Georgia Institute of Technology", "School of Physics", "https://physics.gatech.edu/people/faculty", 1),
    ("gatech-isye", "Georgia Institute of Technology", "H. Milton Stewart School of Industrial and Systems Engineering", "https://www.isye.gatech.edu/users/faculty", 1),
    # Emory University (Medical/STEM/AI)
    ("emory-cs", "Emory University", "Department of Computer Science", "https://computerscience.emory.edu/people/faculty/index.html", 1),
    ("emory-biology", "Emory University", "Department of Biology", "https://biology.emory.edu/people/faculty/index.html", 1),
    ("emory-chemistry", "Emory University", "Department of Chemistry", "https://chemistry.emory.edu/home/people/faculty/index.html", 1),
    ("emory-physics", "Emory University", "Department of Physics", "https://physics.emory.edu/people/faculty/index.html", 1),
    ("emory-bmi", "Emory University", "Department of Biomedical Informatics (School of Medicine)", "https://med.emory.edu/departments/biomedical-informatics/faculty/index.html", 1),
    ("emory-biochemistry", "Emory University", "Department of Biochemistry (School of Medicine)", "https://med.emory.edu/departments/biochemistry/faculty/index.html", 1),
    ("emory-cell-biology", "Emory University", "Department of Cell Biology (School of Medicine)", "https://med.emory.edu/departments/cell-biology/faculty/index.html", 1),
    ("emory-human-genetics", "Emory University", "Department of Human Genetics (School of Medicine)", "https://med.emory.edu/departments/human-genetics/faculty/index.html", 1),
    ("emory-microbiology", "Emory University", "Department of Microbiology and Immunology (School of Medicine)", "https://med.emory.edu/departments/microbiology-immunology/faculty/index.html", 1),
    ("emory-pharmacology", "Emory University", "Department of Pharmacology and Chemical Biology (School of Medicine)", "https://med.emory.edu/departments/pharmacology-chemical-biology/faculty/index.html", 1),
    ("emory-biostatistics", "Emory University", "Department of Biostatistics and Bioinformatics (Rollins SPH)", "https://sph.emory.edu/departments/bios/faculty/index.html", 2),
    # Georgia State University
    ("gsu-cs", "Georgia State University", "Department of Computer Science", "https://csds.gsu.edu/directory/", 1),
    ("gsu-biology", "Georgia State University", "Department of Biology", "https://biology.gsu.edu/directory/", 2),
    ("gsu-chemistry", "Georgia State University", "Department of Chemistry", "https://chemistry.gsu.edu/directory/", 2),
    ("gsu-neuroscience", "Georgia State University", "Neuroscience Institute", "https://neuroscience.gsu.edu/directory/", 1),
    ("gsu-physics", "Georgia State University", "Department of Physics and Astronomy", "https://physics.gsu.edu/directory/", 2),
    # Morehouse School of Medicine, Kennesaw State, Clark Atlanta, Spelman
    ("morehouse-som", "Morehouse School of Medicine", "Biomedical Research Faculty", "https://www.msm.edu/Research/index.php", 2),
    ("kennesaw-cs", "Kennesaw State University", "College of Computing and Software Engineering", "https://www.kennesaw.edu/ccse/faculty-staff/index.php", 2),
    ("clark-atlanta-stem", "Clark Atlanta University", "Department of Biological Sciences & Chemistry", "https://www.cau.edu/academics/school-of-arts-and-sciences/biology/index.html", 2),
    ("spelman-stem", "Spelman College", "Natural Sciences and Mathematics", "https://www.spelman.edu/academics/majors-and-programs/computer-and-information-sciences/faculty", 2),
    # Institutes, Federal & Think Tanks
    ("gtri", "Georgia Tech Research Institute", "Research Laboratories & Units", "https://gtri.gatech.edu/laboratories", 1),
    ("shepherd-center", "Shepherd Center", "Virginia C. Crawford Research Institute", "https://www.shepherd.org/research", 2),
    ("cdc-intramural", "Centers for Disease Control and Prevention", "CDC Intramural Research Laboratories", "https://www.cdc.gov/labs/index.html", 2),
    ("carter-center", "The Carter Center", "Health & Peace Research Programs", "https://www.cartercenter.org/health/index.html", 3),
]

with TARGETS_CSV.open(newline="", encoding="utf-8") as f:
    r = csv.DictReader(f)
    fns = r.fieldnames
    rows = list(r)

existing = {row["id"] for row in rows}
added = 0
for tid, inst, unit, purl, prio in ATLANTA_TARGETS:
    if tid in existing:
        continue
    row = {fn: "" for fn in fns}
    for k, v in [("id", tid), ("institution", inst), ("unit", unit), ("name", unit), ("people_url", purl), ("priority", str(prio)), ("collect", "yes"), ("status", "todo"), ("notes", "Atlanta region (Rank 8 — Atlanta-Sandy Springs-Alpharetta MSA; UGA/Athens excluded)")]:
        if k in fns:
            row[k] = v
    rows.append(row)
    added += 1

with TARGETS_CSV.open("w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=fns)
    w.writeheader()
    w.writerows(rows)
print(f"Added {added} Atlanta targets to data/targets.csv (total Atlanta catalogued: {len(ATLANTA_TARGETS)})")

_locks = {}
_lm = threading.Lock()
def sfetch(url):
    h = urllib.parse.urlsplit(url).netloc.lower()
    with _lm:
        lk = _locks.setdefault(h, threading.Lock())
    with lk:
        try:
            return fetch(url)
        except Exception as e:
            return {"status": f"err:{e}", "html": ""}

probe_ids = [
    "gatech-cs", "gatech-ic", "gatech-cse", "gatech-bme", "gatech-me", "gatech-chbe",
    "gatech-biology", "gatech-chemistry", "gatech-physics",
    "emory-cs", "emory-biology", "emory-chemistry", "emory-physics",
    "emory-biochemistry", "emory-cell-biology", "emory-microbiology",
    "gsu-cs", "gsu-neuroscience",
]
by_id = {t[0]: t[3] for t in ATLANTA_TARGETS}
def probe(tid):
    url = by_id[tid]
    res = sfetch(url)
    html = res.get("html") or ""
    soup = BeautifulSoup(html, "html.parser")
    title = (soup.title.get_text(" ", strip=True) if soup.title else "")[:45]
    mailto = len(soup.select('a[href^="mailto:"]'))
    return f"{tid:22s} | st={str(res.get('status')):7s} | len={len(html):7d} | mail={mailto:3d} | {title}"

out = []
with ThreadPoolExecutor(max_workers=10) as ex:
    for r in ex.map(probe, probe_ids):
        out.append(r)
for line in sorted(out):
    print(line)
