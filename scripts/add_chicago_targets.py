#!/usr/bin/env python3
"""Add Chicago (Rank 7) targets to data/targets.csv and probe Batch 1 candidate URLs."""
import csv
import sys
from pathlib import Path
from bs4 import BeautifulSoup

ROOT = Path("/workspace/research-jobs")
sys.path.insert(0, str(ROOT / "scripts"))
from fetch import fetch

TARGETS_CSV = ROOT / "data" / "targets.csv"

CHICAGO_TARGETS = [
    # University of Chicago
    ("uchicago-cs", "University of Chicago", "Department of Computer Science", "https://cs.uchicago.edu/people/faculty/", 1),
    ("uchicago-pme", "University of Chicago", "Pritzker School of Molecular Engineering", "https://pme.uchicago.edu/faculty", 1),
    ("uchicago-chemistry", "University of Chicago", "Department of Chemistry", "https://chemistry.uchicago.edu/people/faculty", 1),
    ("uchicago-physics", "University of Chicago", "Department of Physics", "https://physics.uchicago.edu/people/faculty/", 1),
    ("uchicago-statistics", "University of Chicago", "Department of Statistics", "https://stat.uchicago.edu/people/faculty/", 1),
    ("uchicago-biochemistry", "University of Chicago", "Department of Biochemistry and Molecular Biology", "https://bmb.uchicago.edu/people/faculty", 1),
    ("uchicago-human-genetics", "University of Chicago", "Department of Human Genetics", "https://genes.uchicago.edu/people/faculty", 1),
    ("uchicago-neurobiology", "University of Chicago", "Department of Neurobiology", "https://neurobiology.uchicago.edu/people/faculty", 1),
    ("uchicago-mgcb", "University of Chicago", "Department of Molecular Genetics and Cell Biology", "https://mgcb.uchicago.edu/people/faculty", 1),
    ("uchicago-ecology-evolution", "University of Chicago", "Department of Ecology and Evolution", "https://ecologyandevolution.uchicago.edu/people/faculty", 2),
    # Northwestern University
    ("northwestern-cs", "Northwestern University", "Department of Computer Science (McCormick)", "https://www.mccormick.northwestern.edu/computer-science/people/faculty/", 1),
    ("northwestern-bme", "Northwestern University", "Department of Biomedical Engineering (McCormick)", "https://www.mccormick.northwestern.edu/biomedical/people/faculty/", 1),
    ("northwestern-ece", "Northwestern University", "Department of Electrical and Computer Engineering (McCormick)", "https://www.mccormick.northwestern.edu/electrical-computer/people/faculty/", 1),
    ("northwestern-me", "Northwestern University", "Department of Mechanical Engineering (McCormick)", "https://www.mccormick.northwestern.edu/mechanical/people/faculty/", 1),
    ("northwestern-mse", "Northwestern University", "Department of Materials Science and Engineering (McCormick)", "https://www.mccormick.northwestern.edu/materials-science/people/faculty/", 1),
    ("northwestern-chbe", "Northwestern University", "Department of Chemical and Biological Engineering (McCormick)", "https://www.mccormick.northwestern.edu/chemical-biological/people/faculty/", 1),
    ("northwestern-chemistry", "Northwestern University", "Department of Chemistry", "https://chemistry.northwestern.edu/people/core-faculty/index.html", 1),
    ("northwestern-physics", "Northwestern University", "Department of Physics and Astronomy", "https://physics.northwestern.edu/people/faculty/core-faculty/index.html", 1),
    ("northwestern-molecular-biosciences", "Northwestern University", "Department of Molecular Biosciences", "https://molbiosci.northwestern.edu/people/faculty/index.html", 1),
    ("northwestern-neurobiology", "Northwestern University", "Department of Neurobiology", "https://neurobiology.northwestern.edu/people/faculty/index.html", 1),
    ("northwestern-feinberg-biochem", "Northwestern University", "Department of Biochemistry and Molecular Genetics (Feinberg)", "https://www.feinberg.northwestern.edu/sites/bmg/faculty/index.html", 1),
    ("northwestern-feinberg-micro-imm", "Northwestern University", "Department of Microbiology-Immunology (Feinberg)", "https://www.feinberg.northwestern.edu/sites/microbiology-immunology/faculty/index.html", 1),
    # UIC
    ("uic-cs", "University of Illinois Chicago", "Department of Computer Science", "https://cs.uic.edu/faculty-staff/faculty/", 1),
    ("uic-bme", "University of Illinois Chicago", "Richard and Loan Hill Department of Biomedical Engineering", "https://bme.uic.edu/faculty-and-staff/faculty/", 1),
    ("uic-ece", "University of Illinois Chicago", "Department of Electrical and Computer Engineering", "https://ece.uic.edu/faculty-and-staff/faculty/", 1),
    ("uic-biology", "University of Illinois Chicago", "Department of Biological Sciences", "https://bios.uic.edu/people/faculty/", 2),
    ("uic-chemistry", "University of Illinois Chicago", "Department of Chemistry", "https://chem.uic.edu/people/faculty/", 2),
    ("uic-physics", "University of Illinois Chicago", "Department of Physics", "https://phys.uic.edu/people/faculty/", 2),
    # IIT, Rush, Loyola, DePaul
    ("iit-cs", "Illinois Institute of Technology", "Department of Computer Science", "https://www.iit.edu/computer-science/people/faculty", 2),
    ("iit-bme", "Illinois Institute of Technology", "Department of Biomedical Engineering", "https://www.iit.edu/bme/people/faculty", 2),
    ("rush-research", "Rush University", "Rush University Research Faculty", "https://www.rushu.rush.edu/research", 2),
    ("loyola-biology", "Loyola University Chicago", "Department of Biology", "https://www.luc.edu/biology/people/", 2),
    ("depaul-cdm", "DePaul University", "Jarvis College of Computing and Digital Media", "https://www.cdm.depaul.edu/Faculty-and-Staff/Pages/Faculty.aspx", 2),
    # Institutes & National Labs
    ("ttic", "Toyota Technological Institute at Chicago", "TTIC Research Faculty", "https://www.ttic.edu/faculty/", 1),
    ("argonne-national-lab", "Argonne National Laboratory", "Research Divisions & Groups", "https://www.anl.gov/research", 1),
    ("fermilab", "Fermi National Accelerator Laboratory", "Research Divisions & Experiments", "https://www.fnal.gov/pub/science/index.html", 1),
    ("shirley-ryan-abilitylab", "Shirley Ryan AbilityLab", "Research Labs", "https://www.sralab.org/research/labs", 1),
]

with TARGETS_CSV.open(newline="", encoding="utf-8") as f:
    r = csv.DictReader(f)
    fns = r.fieldnames
    rows = list(r)

existing = {row["id"] for row in rows}
added = 0
for tid, inst, unit, purl, prio in CHICAGO_TARGETS:
    if tid in existing:
        continue
    row = {fn: "" for fn in fns}
    for k, v in [("id", tid), ("institution", inst), ("unit", unit), ("name", unit), ("people_url", purl), ("priority", str(prio)), ("collect", "yes"), ("status", "todo"), ("notes", "Chicago region (Rank 7)")]:
        if k in fns:
            row[k] = v
    rows.append(row)
    added += 1

with TARGETS_CSV.open("w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=fns)
    w.writeheader()
    w.writerows(rows)
print(f"Added {added} Chicago targets to data/targets.csv (total Chicago catalogued: {len(CHICAGO_TARGETS)})")

# Probe Batch 1 candidates (diverse hosts, polite sequential)
probe_ids = [
    "uchicago-cs", "uchicago-pme", "uchicago-chemistry", "uchicago-physics",
    "northwestern-cs", "northwestern-bme", "northwestern-chemistry", "northwestern-molecular-biosciences",
    "uic-cs", "uic-bme", "ttic", "shirley-ryan-abilitylab",
]
by_id = {t[0]: t[3] for t in CHICAGO_TARGETS}
for tid in probe_ids:
    url = by_id[tid]
    try:
        res = fetch(url)
        html = res.get("html") or ""
        soup = BeautifulSoup(html, "html.parser")
        title = soup.title.get_text(" ", strip=True)[:55] if soup.title else ""
        mailto = len(soup.select("a[href^='mailto:']"))
        print(f"{tid:34s} | st={res.get('status')} | len={len(html):7d} | mailto={mailto:3d} | {title}")
    except Exception as e:
        print(f"{tid:34s} | ERR={e}")
