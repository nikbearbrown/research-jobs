#!/usr/bin/env python3
"""Add Philadelphia–Camden–Wilmington MSA targets to data/targets.csv and probe top batch-1 URLs."""
import csv
import json
import sys
from pathlib import Path

ROOT = Path("/workspace/research-jobs")
TARGETS_CSV = ROOT / "data" / "targets.csv"
sys.path.insert(0, str(ROOT / "scripts"))
from fetch import fetch

PHILLY_TARGETS = [
    # UPenn (University of Pennsylvania) — Engineering, Arts & Sciences, Perelman School of Medicine
    ("upenn-cis", "Department of Computer and Information Science", "university-dept", "University of Pennsylvania", "Philadelphia, PA", "https://www.cis.upenn.edu/", "https://www.cis.upenn.edu/people/standing-faculty/", "", "official", "1", "yes", "philadelphia-2026-12-30", "", "todo"),
    ("upenn-be", "Department of Bioengineering", "university-dept", "University of Pennsylvania", "Philadelphia, PA", "https://be.seas.upenn.edu/", "https://be.seas.upenn.edu/people/standing-faculty/", "", "official", "1", "yes", "philadelphia-2026-12-30", "", "todo"),
    ("upenn-ese", "Department of Electrical and Systems Engineering", "university-dept", "University of Pennsylvania", "Philadelphia, PA", "https://www.ese.upenn.edu/", "https://www.ese.upenn.edu/people/standing-faculty/", "", "official", "1", "yes", "philadelphia-2026-12-30", "", "todo"),
    ("upenn-meam", "Department of Mechanical Engineering and Applied Mechanics", "university-dept", "University of Pennsylvania", "Philadelphia, PA", "https://www.me.upenn.edu/", "https://www.me.upenn.edu/people/standing-faculty/", "", "official", "1", "yes", "philadelphia-2026-12-30", "", "todo"),
    ("upenn-cbe", "Department of Chemical and Biomolecular Engineering", "university-dept", "University of Pennsylvania", "Philadelphia, PA", "https://cbe.seas.upenn.edu/", "https://cbe.seas.upenn.edu/people/standing-faculty/", "", "official", "1", "yes", "philadelphia-2026-12-30", "", "todo"),
    ("upenn-mse", "Department of Materials Science and Engineering", "university-dept", "University of Pennsylvania", "Philadelphia, PA", "https://mse.seas.upenn.edu/", "https://mse.seas.upenn.edu/people/standing-faculty/", "", "official", "1", "yes", "philadelphia-2026-12-30", "", "todo"),
    ("upenn-biology", "Department of Biology", "university-dept", "University of Pennsylvania", "Philadelphia, PA", "https://www.bio.upenn.edu/", "https://www.bio.upenn.edu/people/standing-faculty", "", "official", "1", "yes", "philadelphia-2026-12-30", "", "todo"),
    ("upenn-chemistry", "Department of Chemistry", "university-dept", "University of Pennsylvania", "Philadelphia, PA", "https://www.chem.upenn.edu/", "https://www.chem.upenn.edu/people/standing-faculty", "", "official", "1", "yes", "philadelphia-2026-12-30", "", "todo"),
    ("upenn-physics-astronomy", "Department of Physics and Astronomy", "university-dept", "University of Pennsylvania", "Philadelphia, PA", "https://www.physics.upenn.edu/", "https://www.physics.upenn.edu/people/standing-faculty", "", "official", "1", "yes", "philadelphia-2026-12-30", "", "todo"),
    ("upenn-genetics", "Department of Genetics (Perelman School of Medicine)", "university-dept", "University of Pennsylvania", "Philadelphia, PA", "https://genetics.med.upenn.edu/", "https://genetics.med.upenn.edu/faculty/", "", "official", "1", "yes", "philadelphia-2026-12-30", "", "todo"),
    ("upenn-microbiology", "Department of Microbiology (Perelman School of Medicine)", "university-dept", "University of Pennsylvania", "Philadelphia, PA", "https://www.med.upenn.edu/micro/", "https://www.med.upenn.edu/micro/faculty.html", "", "official", "1", "yes", "philadelphia-2026-12-30", "", "todo"),
    ("upenn-biochemistry-biophysics", "Department of Biochemistry and Biophysics (Perelman)", "university-dept", "University of Pennsylvania", "Philadelphia, PA", "https://www.med.upenn.edu/biocbiop/", "https://www.med.upenn.edu/biocbiop/faculty.html", "", "official", "1", "yes", "philadelphia-2026-12-30", "", "todo"),
    ("upenn-neuroscience", "Department of Neuroscience (Perelman School of Medicine)", "university-dept", "University of Pennsylvania", "Philadelphia, PA", "https://www.med.upenn.edu/neuroscience/", "https://www.med.upenn.edu/neuroscience/faculty.html", "", "official", "1", "yes", "philadelphia-2026-12-30", "", "todo"),
    ("upenn-grasp", "GRASP Laboratory (Robotics)", "university-center", "University of Pennsylvania", "Philadelphia, PA", "https://www.grasp.upenn.edu/", "https://www.grasp.upenn.edu/people/", "", "official", "1", "yes", "philadelphia-2026-12-30", "", "todo"),
    # Drexel University
    ("drexel-cs", "Department of Computer Science", "university-dept", "Drexel University", "Philadelphia, PA", "https://drexel.edu/cci/", "https://drexel.edu/cci/about/directory/faculty/", "", "official", "1", "yes", "philadelphia-2026-12-30", "", "todo"),
    ("drexel-biomed", "School of Biomedical Engineering, Science and Health Systems", "university-dept", "Drexel University", "Philadelphia, PA", "https://drexel.edu/biomed/", "https://drexel.edu/biomed/faculty/core/", "", "official", "1", "yes", "philadelphia-2026-12-30", "", "todo"),
    ("drexel-ece", "Department of Electrical and Computer Engineering", "university-dept", "Drexel University", "Philadelphia, PA", "https://drexel.edu/engineering/academics/departments/electrical-computer-engineering/", "https://drexel.edu/engineering/academics/departments/electrical-computer-engineering/faculty-staff/", "", "official", "2", "yes", "philadelphia-2026-12-30", "", "todo"),
    ("drexel-biology", "Department of Biology", "university-dept", "Drexel University", "Philadelphia, PA", "https://drexel.edu/coas/academics/departments-centers/biology/", "https://drexel.edu/coas/academics/departments-centers/biology/faculty/", "", "official", "2", "yes", "philadelphia-2026-12-30", "", "todo"),
    # Temple University
    ("temple-cis", "Department of Computer and Information Sciences", "university-dept", "Temple University", "Philadelphia, PA", "https://cis.temple.edu/", "https://cis.temple.edu/people/faculty/", "", "official", "1", "yes", "philadelphia-2026-12-30", "", "todo"),
    ("temple-bioengineering", "Department of Bioengineering", "university-dept", "Temple University", "Philadelphia, PA", "https://engineering.temple.edu/academics/departments/bioengineering", "https://engineering.temple.edu/academics/departments/bioengineering/faculty", "", "official", "2", "yes", "philadelphia-2026-12-30", "", "todo"),
    ("temple-biology", "Department of Biology", "university-dept", "Temple University", "Philadelphia, PA", "https://cst.temple.edu/academics/departments/biology", "https://cst.temple.edu/academics/departments/biology/faculty", "", "official", "2", "yes", "philadelphia-2026-12-30", "", "todo"),
    ("temple-chemistry", "Department of Chemistry", "university-dept", "Temple University", "Philadelphia, PA", "https://cst.temple.edu/academics/departments/chemistry", "https://cst.temple.edu/academics/departments/chemistry/faculty", "", "official", "2", "yes", "philadelphia-2026-12-30", "", "todo"),
    # Thomas Jefferson University
    ("jefferson-biochemistry", "Department of Biochemistry and Molecular Biology", "university-dept", "Thomas Jefferson University", "Philadelphia, PA", "https://www.jefferson.edu/academics/colleges-schools-institutes/skmc/departments/biochemistry-molecular-biology.html", "https://www.jefferson.edu/academics/colleges-schools-institutes/skmc/departments/biochemistry-molecular-biology/faculty.html", "", "official", "2", "yes", "philadelphia-2026-12-30", "", "todo"),
    ("jefferson-neuroscience", "Department of Neuroscience", "university-dept", "Thomas Jefferson University", "Philadelphia, PA", "https://www.jefferson.edu/academics/colleges-schools-institutes/skmc/departments/neuroscience.html", "https://www.jefferson.edu/academics/colleges-schools-institutes/skmc/departments/neuroscience/faculty.html", "", "official", "2", "yes", "philadelphia-2026-12-30", "", "todo"),
    # University of Delaware (Newark, DE — inside Philadelphia–Camden–Wilmington MSA)
    ("udel-cis", "Department of Computer and Information Sciences", "university-dept", "University of Delaware", "Newark, DE", "https://www.cis.udel.edu/", "https://www.cis.udel.edu/people/faculty/", "", "official", "1", "yes", "philadelphia-2026-12-30", "", "todo"),
    ("udel-bme", "Department of Biomedical Engineering", "university-dept", "University of Delaware", "Newark, DE", "https://bme.udel.edu/", "https://bme.udel.edu/people/faculty/", "", "official", "2", "yes", "philadelphia-2026-12-30", "", "todo"),
    ("udel-cbe", "Department of Chemical and Biomolecular Engineering", "university-dept", "University of Delaware", "Newark, DE", "https://cbe.udel.edu/", "https://cbe.udel.edu/people/faculty/", "", "official", "2", "yes", "philadelphia-2026-12-30", "", "todo"),
    # Villanova, Swarthmore, Haverford
    ("villanova-cs", "Department of Computing Sciences", "university-dept", "Villanova University", "Villanova, PA", "https://www1.villanova.edu/university/liberal-arts-sciences/programs/computing-sciences.html", "https://www1.villanova.edu/university/liberal-arts-sciences/programs/computing-sciences/faculty-staff.html", "", "official", "3", "yes", "philadelphia-2026-12-30", "", "todo"),
    ("swarthmore-cs", "Department of Computer Science", "university-dept", "Swarthmore College", "Swarthmore, PA", "https://www.swarthmore.edu/computer-science", "https://www.swarthmore.edu/computer-science/faculty-staff", "", "official", "3", "yes", "philadelphia-2026-12-30", "", "todo"),
    # Independent Research Institutes (CHOP, Wistar, Fox Chase, Monell, Lankenau)
    ("chop-research", "Children's Hospital of Philadelphia Research Institute", "hospital-institute", "Children's Hospital of Philadelphia", "Philadelphia, PA", "https://www.research.chop.edu/", "https://www.research.chop.edu/people", "", "official", "1", "yes", "philadelphia-2026-12-30", "", "todo"),
    ("wistar-institute", "The Wistar Institute", "independent-institute", "The Wistar Institute", "Philadelphia, PA", "https://www.wistar.org/", "https://www.wistar.org/our-science/faculty/", "", "official", "1", "yes", "philadelphia-2026-12-30", "", "todo"),
    ("fox-chase-cancer", "Fox Chase Cancer Center", "hospital-institute", "Fox Chase Cancer Center", "Philadelphia, PA", "https://www.foxchase.org/research", "https://www.foxchase.org/research/faculty", "", "official", "1", "yes", "philadelphia-2026-12-30", "", "todo"),
    ("monell-center", "Monell Chemical Senses Center", "independent-institute", "Monell Chemical Senses Center", "Philadelphia, PA", "https://monell.org/", "https://monell.org/faculty/", "", "official", "1", "yes", "philadelphia-2026-12-30", "", "todo"),
    ("lankenau-limr", "Lankenau Institute for Medical Research", "independent-institute", "Lankenau Institute for Medical Research", "Wynnewood, PA", "https://www.limr.org/", "https://www.limr.org/faculty", "", "official", "2", "yes", "philadelphia-2026-12-30", "", "todo"),
    # Federal & Think Tanks
    ("usda-errc", "USDA ARS Eastern Regional Research Center", "national-lab", "USDA ARS", "Wyndmoor, PA", "https://www.ars.usda.gov/northeast-area/wyndmoor-pa/eastern-regional-research-center/", "https://www.ars.usda.gov/northeast-area/wyndmoor-pa/eastern-regional-research-center/people/", "", "official", "2", "yes", "philadelphia-2026-12-30", "", "todo"),
    ("fpri-research", "Foreign Policy Research Institute", "think-tank", "Foreign Policy Research Institute", "Philadelphia, PA", "https://www.fpri.org/", "https://www.fpri.org/contributors/", "", "official", "3", "yes", "philadelphia-2026-12-30", "", "todo"),
]

with open(TARGETS_CSV, newline="", encoding="utf-8") as fh:
    reader = csv.DictReader(fh)
    fieldnames = list(reader.fieldnames)
    rows = list(reader)

existing_ids = {r["id"] for r in rows}
added = 0
for t in PHILLY_TARGETS:
    if t[0] not in existing_ids:
        rows.append(dict(zip(fieldnames, t)))
        added += 1

with open(TARGETS_CSV, "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=fieldnames)
    w.writeheader()
    w.writerows(rows)

print(f"Added {added} Philadelphia targets to targets.csv (total {len(rows)} rows)")

# Probe top 10 batch-1 candidate URLs
probe_ids = [
    "upenn-cis", "upenn-be", "upenn-ese", "upenn-meam", "upenn-biology", "upenn-chemistry",
    "upenn-genetics", "upenn-microbiology", "wistar-institute", "monell-center",
]
by_id = {t[0]: t for t in PHILLY_TARGETS}
for pid in probe_ids:
    u = by_id[pid][6]
    r = fetch(u)
    print(f"PROBE {pid:22s} | st={str(r.get('status')):10s} | method={str(r.get('method')):10s} | html={len(r.get('html') or ''):7d} | txt={len(r.get('text') or ''):6d} | {u}", flush=True)
