#!/usr/bin/env python3
"""Add Research Triangle (Rank 6) targets to data/targets.csv."""
import csv
from pathlib import Path

ROOT = Path("/workspace/research-jobs")
TARGETS_CSV = ROOT / "data" / "targets.csv"

NEW_TARGETS = [
    # Duke University
    ("duke-cs", "Duke University", "Department of Computer Science", "university-department", "https://cs.duke.edu/people/faculty", "todo", "research-triangle-2026-12-30", ""),
    ("duke-bme", "Duke University", "Department of Biomedical Engineering", "university-department", "https://bme.duke.edu/faculty", "todo", "research-triangle-2026-12-30", ""),
    ("duke-ece", "Duke University", "Department of Electrical and Computer Engineering", "university-department", "https://ece.duke.edu/faculty", "todo", "research-triangle-2026-12-30", ""),
    ("duke-mems", "Duke University", "Department of Mechanical Engineering and Materials Science", "university-department", "https://mems.duke.edu/faculty", "todo", "research-triangle-2026-12-30", ""),
    ("duke-biology", "Duke University", "Department of Biology", "university-department", "https://biology.duke.edu/people/faculty", "todo", "research-triangle-2026-12-30", ""),
    ("duke-chemistry", "Duke University", "Department of Chemistry", "university-department", "https://chem.duke.edu/people/faculty", "todo", "research-triangle-2026-12-30", ""),
    ("duke-physics", "Duke University", "Department of Physics", "university-department", "https://physics.duke.edu/people/faculty", "todo", "research-triangle-2026-12-30", ""),
    ("duke-biochemistry", "Duke University", "Department of Biochemistry (School of Medicine)", "university-department", "https://www.biochem.duke.edu/people/faculty", "todo", "research-triangle-2026-12-30", ""),
    ("duke-neurobiology", "Duke University", "Department of Neurobiology (School of Medicine)", "university-department", "https://www.neuro.duke.edu/people/faculty", "todo", "research-triangle-2026-12-30", ""),
    ("duke-mgm", "Duke University", "Department of Molecular Genetics and Microbiology (School of Medicine)", "university-department", "https://mgm.duke.edu/people/primary-faculty", "todo", "research-triangle-2026-12-30", ""),
    ("duke-cell-biology", "Duke University", "Department of Cell Biology (School of Medicine)", "university-department", "https://www.cellbio.duke.edu/people/primary-faculty", "todo", "research-triangle-2026-12-30", ""),
    ("duke-biostatistics", "Duke University", "Department of Biostatistics and Bioinformatics (School of Medicine)", "university-department", "https://biostat.duke.edu/people/faculty", "todo", "research-triangle-2026-12-30", ""),
    # UNC-Chapel Hill
    ("unc-cs", "University of North Carolina at Chapel Hill", "Department of Computer Science", "university-department", "https://cs.unc.edu/people/faculty/", "todo", "research-triangle-2026-12-30", ""),
    ("unc-bme", "University of North Carolina at Chapel Hill", "Lampe Joint Department of Biomedical Engineering (UNC/NC State)", "university-department", "https://bme.unc.edu/people/faculty/", "todo", "research-triangle-2026-12-30", ""),
    ("unc-biology", "University of North Carolina at Chapel Hill", "Department of Biology", "university-department", "https://bio.unc.edu/people/faculty/", "todo", "research-triangle-2026-12-30", ""),
    ("unc-chemistry", "University of North Carolina at Chapel Hill", "Department of Chemistry", "university-department", "https://chem.unc.edu/faculty/", "todo", "research-triangle-2026-12-30", ""),
    ("unc-physics-astronomy", "University of North Carolina at Chapel Hill", "Department of Physics and Astronomy", "university-department", "https://physics.unc.edu/directory/", "todo", "research-triangle-2026-12-30", ""),
    ("unc-genetics", "University of North Carolina at Chapel Hill", "Department of Genetics (School of Medicine)", "university-department", "https://www.med.unc.edu/genetics/directory/", "todo", "research-triangle-2026-12-30", ""),
    ("unc-biochemistry-biophysics", "University of North Carolina at Chapel Hill", "Department of Biochemistry and Biophysics (School of Medicine)", "university-department", "https://www.med.unc.edu/biochem/directory/", "todo", "research-triangle-2026-12-30", ""),
    ("unc-microbiology-immunology", "University of North Carolina at Chapel Hill", "Department of Microbiology and Immunology (School of Medicine)", "university-department", "https://www.med.unc.edu/microimm/directory/", "todo", "research-triangle-2026-12-30", ""),
    ("unc-pharmacology", "University of North Carolina at Chapel Hill", "Department of Pharmacology (School of Medicine)", "university-department", "https://www.med.unc.edu/pharm/directory/", "todo", "research-triangle-2026-12-30", ""),
    ("unc-lineberger", "University of North Carolina at Chapel Hill", "Lineberger Comprehensive Cancer Center", "research-institute", "https://unclineberger.org/directory/", "todo", "research-triangle-2026-12-30", ""),
    # NC State University
    ("ncsu-csc", "North Carolina State University", "Department of Computer Science", "university-department", "https://www.csc.ncsu.edu/people/faculty/", "todo", "research-triangle-2026-12-30", ""),
    ("ncsu-ece", "North Carolina State University", "Department of Electrical and Computer Engineering", "university-department", "https://ece.ncsu.edu/people/faculty/", "todo", "research-triangle-2026-12-30", ""),
    ("ncsu-mae", "North Carolina State University", "Department of Mechanical and Aerospace Engineering", "university-department", "https://mae.ncsu.edu/people/faculty/", "todo", "research-triangle-2026-12-30", ""),
    ("ncsu-cbe", "North Carolina State University", "Department of Chemical and Biomolecular Engineering", "university-department", "https://cbe.ncsu.edu/people/faculty/", "todo", "research-triangle-2026-12-30", ""),
    ("ncsu-biology", "North Carolina State University", "Department of Biological Sciences", "university-department", "https://bio.sciences.ncsu.edu/people/faculty/", "todo", "research-triangle-2026-12-30", ""),
    ("ncsu-chemistry", "North Carolina State University", "Department of Chemistry", "university-department", "https://chemistry.sciences.ncsu.edu/people/faculty/", "todo", "research-triangle-2026-12-30", ""),
    ("ncsu-physics", "North Carolina State University", "Department of Physics", "university-department", "https://physics.sciences.ncsu.edu/people/faculty/", "todo", "research-triangle-2026-12-30", ""),
    # NC Central University
    ("nccu-brite", "North Carolina Central University", "Biomanufacturing Research Institute and Technology Enterprise (BRITE)", "research-institute", "https://www.nccu.edu/brite/faculty-and-staff", "todo", "research-triangle-2026-12-30", ""),
    ("nccu-biology", "North Carolina Central University", "Department of Biological and Biomedical Sciences", "university-department", "https://www.nccu.edu/cas/biological-and-biomedical-sciences/faculty-and-staff", "todo", "research-triangle-2026-12-30", ""),
    # Federal Labs & Research Institutes in RTP
    ("niehs-dir", "National Institute of Environmental Health Sciences (NIH)", "Division of Intramural Research", "national-lab", "https://www.niehs.nih.gov/research/atniehs/labs", "todo", "research-triangle-2026-12-30", ""),
    ("epa-rtp", "U.S. Environmental Protection Agency", "Office of Research and Development (Research Triangle Park)", "national-lab", "https://www.epa.gov/aboutepa/about-epas-campus-research-triangle-park-rtp-north-carolina", "todo", "research-triangle-2026-12-30", ""),
    ("rti-international", "RTI International", "Research Divisions (Research Triangle Park)", "research-institute", "https://www.rti.org/our-people", "todo", "research-triangle-2026-12-30", ""),
]

with open(TARGETS_CSV, newline="", encoding="utf-8") as fh:
    reader = csv.DictReader(fh)
    fieldnames = reader.fieldnames
    rows = list(reader)

existing_ids = {r["id"] for r in rows}
added = 0
for tid, parent, name, kind, url, status, listed_in, notes in NEW_TARGETS:
    if tid in existing_ids:
        continue
    row = {fn: "" for fn in fieldnames}
    row["id"] = tid
    row["parent"] = parent
    row["name"] = name
    if "type" in fieldnames: row["type"] = kind
    row["people_url"] = url
    row["status"] = status
    row["listed_in"] = listed_in
    row["notes"] = notes
    rows.append(row)
    added += 1

with open(TARGETS_CSV, "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=fieldnames)
    w.writeheader()
    w.writerows(rows)
print(f"Added {added} Research Triangle targets to targets.csv (total rows={len(rows)})")
