#!/usr/bin/env python3
"""Append Rank 9 Houston targets to data/targets.csv."""
import csv
from pathlib import Path

TARGETS_CSV = Path("/workspace/research-jobs/data/targets.csv")
NOTE = "Houston region (Rank 9 — Houston–The Woodlands–Sugar Land MSA)"

HOUSTON_TARGETS = [
    # Rice University
    ("rice-cs", "Department of Computer Science", "university-department", "Rice University", "Houston", "https://csweb.rice.edu/", "https://csweb.rice.edu/people/faculty", "", "checked", "1", "PI-led labs", "houston-2026-12-30", NOTE, "todo"),
    ("rice-ece", "Department of Electrical and Computer Engineering", "university-department", "Rice University", "Houston", "https://eceweb.rice.edu/", "https://eceweb.rice.edu/people/faculty", "", "checked", "1", "PI-led labs", "houston-2026-12-30", NOTE, "todo"),
    ("rice-bioe", "Department of Bioengineering", "university-department", "Rice University", "Houston", "https://bioengineering.rice.edu/", "https://bioengineering.rice.edu/people/faculty", "", "checked", "1", "PI-led labs", "houston-2026-12-30", NOTE, "todo"),
    ("rice-mech", "Department of Mechanical Engineering", "university-department", "Rice University", "Houston", "https://mech.rice.edu/", "https://mech.rice.edu/people/faculty", "", "checked", "1", "PI-led labs", "houston-2026-12-30", NOTE, "todo"),
    ("rice-chbe", "Department of Chemical and Biomolecular Engineering", "university-department", "Rice University", "Houston", "https://chbe.rice.edu/", "https://chbe.rice.edu/people/faculty", "", "checked", "1", "PI-led labs", "houston-2026-12-30", NOTE, "todo"),
    ("rice-msne", "Department of Materials Science and NanoEngineering", "university-department", "Rice University", "Houston", "https://msne.rice.edu/", "https://msne.rice.edu/people/faculty", "", "checked", "1", "PI-led labs", "houston-2026-12-30", NOTE, "todo"),
    ("rice-biosciences", "Department of BioSciences", "university-department", "Rice University", "Houston", "https://biosciences.rice.edu/", "https://biosciences.rice.edu/people/faculty", "", "checked", "1", "PI-led labs", "houston-2026-12-30", NOTE, "todo"),
    ("rice-chemistry", "Department of Chemistry", "university-department", "Rice University", "Houston", "https://chemistry.rice.edu/", "https://chemistry.rice.edu/people/faculty", "", "checked", "1", "PI-led labs", "houston-2026-12-30", NOTE, "todo"),
    ("rice-physics", "Department of Physics and Astronomy", "university-department", "Rice University", "Houston", "https://physics.rice.edu/", "https://physics.rice.edu/people/faculty", "", "checked", "1", "PI-led labs", "houston-2026-12-30", NOTE, "todo"),
    ("rice-stat", "Department of Statistics", "university-department", "Rice University", "Houston", "https://statistics.rice.edu/", "https://statistics.rice.edu/people/faculty", "", "checked", "2", "PI-led labs", "houston-2026-12-30", NOTE, "todo"),
    # University of Houston
    ("uh-cs", "Department of Computer Science", "university-department", "University of Houston", "Houston", "https://www.uh.edu/nsm/computer-science/", "https://www.uh.edu/nsm/computer-science/people/faculty/", "", "checked", "1", "PI-led labs", "houston-2026-12-30", NOTE, "todo"),
    ("uh-ece", "Department of Electrical and Computer Engineering", "university-department", "University of Houston", "Houston", "https://www.ece.uh.edu/", "https://www.ece.uh.edu/people/faculty", "", "checked", "1", "PI-led labs", "houston-2026-12-30", NOTE, "todo"),
    ("uh-bme", "Department of Biomedical Engineering", "university-department", "University of Houston", "Houston", "https://www.bme.uh.edu/", "https://www.bme.uh.edu/people/faculty", "", "checked", "1", "PI-led labs", "houston-2026-12-30", NOTE, "todo"),
    ("uh-me", "Department of Mechanical and Aerospace Engineering", "university-department", "University of Houston", "Houston", "https://www.me.uh.edu/", "https://www.me.uh.edu/people/faculty", "", "checked", "1", "PI-led labs", "houston-2026-12-30", NOTE, "todo"),
    ("uh-chbe", "Department of Chemical and Biomolecular Engineering", "university-department", "University of Houston", "Houston", "https://www.chee.uh.edu/", "https://www.chee.uh.edu/people/faculty", "", "checked", "1", "PI-led labs", "houston-2026-12-30", NOTE, "todo"),
    ("uh-biology", "Department of Biology and Biochemistry", "university-department", "University of Houston", "Houston", "https://www.uh.edu/nsm/biology-biochemistry/", "https://www.uh.edu/nsm/biology-biochemistry/people/faculty/", "", "checked", "1", "PI-led labs", "houston-2026-12-30", NOTE, "todo"),
    ("uh-chemistry", "Department of Chemistry", "university-department", "University of Houston", "Houston", "https://www.uh.edu/nsm/chemistry/", "https://www.uh.edu/nsm/chemistry/people/faculty/", "", "checked", "1", "PI-led labs", "houston-2026-12-30", NOTE, "todo"),
    ("uh-physics", "Department of Physics", "university-department", "University of Houston", "Houston", "https://www.uh.edu/nsm/physics/", "https://www.uh.edu/nsm/physics/people/faculty/", "", "checked", "2", "PI-led labs", "houston-2026-12-30", NOTE, "todo"),
    # Baylor College of Medicine
    ("bcm-mhg", "Department of Molecular and Human Genetics", "medical-school-department", "Baylor College of Medicine", "Houston", "https://www.bcm.edu/departments/molecular-and-human-genetics", "https://www.bcm.edu/departments/molecular-and-human-genetics/research/faculty-labs", "", "checked", "1", "PI-led labs", "houston-2026-12-30", NOTE, "todo"),
    ("bcm-neuroscience", "Department of Neuroscience", "medical-school-department", "Baylor College of Medicine", "Houston", "https://www.bcm.edu/departments/neuroscience", "https://www.bcm.edu/departments/neuroscience/research/faculty-labs", "", "checked", "1", "PI-led labs", "houston-2026-12-30", NOTE, "todo"),
    ("bcm-biochemistry", "Department of Biochemistry and Molecular Pharmacology", "medical-school-department", "Baylor College of Medicine", "Houston", "https://www.bcm.edu/departments/biochemistry-and-molecular-pharmacology", "https://www.bcm.edu/departments/biochemistry-and-molecular-pharmacology/research/faculty-labs", "", "checked", "1", "PI-led labs", "houston-2026-12-30", NOTE, "todo"),
    ("bcm-mcb", "Department of Molecular and Cellular Biology", "medical-school-department", "Baylor College of Medicine", "Houston", "https://www.bcm.edu/departments/molecular-and-cellular-biology", "https://www.bcm.edu/departments/molecular-and-cellular-biology/research/faculty-labs", "", "checked", "1", "PI-led labs", "houston-2026-12-30", NOTE, "todo"),
    ("bcm-virology", "Department of Molecular Virology and Microbiology", "medical-school-department", "Baylor College of Medicine", "Houston", "https://www.bcm.edu/departments/molecular-virology-and-microbiology", "https://www.bcm.edu/departments/molecular-virology-and-microbiology/research/faculty-labs", "", "checked", "1", "PI-led labs", "houston-2026-12-30", NOTE, "todo"),
    # UTHealth Houston (McGovern Medical School + SBMI)
    ("uthealth-bmb", "Department of Biochemistry and Molecular Biology", "medical-school-department", "UTHealth Houston", "Houston", "https://med.uth.edu/bmb/", "https://med.uth.edu/bmb/faculty/", "", "checked", "1", "PI-led labs", "houston-2026-12-30", NOTE, "todo"),
    ("uthealth-mmg", "Department of Microbiology and Molecular Genetics", "medical-school-department", "UTHealth Houston", "Houston", "https://med.uth.edu/mmg/", "https://med.uth.edu/mmg/faculty/", "", "checked", "1", "PI-led labs", "houston-2026-12-30", NOTE, "todo"),
    ("uthealth-nba", "Department of Neurobiology and Anatomy", "medical-school-department", "UTHealth Houston", "Houston", "https://med.uth.edu/nba/", "https://med.uth.edu/nba/faculty/", "", "checked", "1", "PI-led labs", "houston-2026-12-30", NOTE, "todo"),
    ("uthealth-ibp", "Department of Integrative Biology and Pharmacology", "medical-school-department", "UTHealth Houston", "Houston", "https://med.uth.edu/ibp/", "https://med.uth.edu/ibp/faculty/", "", "checked", "1", "PI-led labs", "houston-2026-12-30", NOTE, "todo"),
    ("uthealth-sbmi", "McWilliams School of Biomedical Informatics", "university-school", "UTHealth Houston", "Houston", "https://sbmi.uth.edu/", "https://sbmi.uth.edu/faculty-and-staff/", "", "checked", "1", "PI-led labs", "houston-2026-12-30", NOTE, "todo"),
    # MD Anderson Cancer Center
    ("mdanderson-labs", "Research Laboratories Directory", "research-hospital", "UT MD Anderson Cancer Center", "Houston", "https://www.mdanderson.org/research/departments-labs-institutes/labs.html", "https://www.mdanderson.org/research/departments-labs-institutes/labs.html", "", "checked", "1", "PI-led labs", "houston-2026-12-30", NOTE, "todo"),
    # Houston Methodist Research Institute
    ("houston-methodist-ri", "Houston Methodist Research Institute", "research-institute", "Houston Methodist", "Houston", "https://www.houstonmethodist.org/research/", "https://www.houstonmethodist.org/research/our-research/research-programs/", "", "checked", "1", "PI-led labs", "houston-2026-12-30", NOTE, "todo"),
    # Texas A&M Health Houston (IBT)
    ("tamu-ibt-houston", "Institute of Biosciences and Technology (Houston)", "research-institute", "Texas A&M Health", "Houston", "https://ibt.tamu.edu/", "https://ibt.tamu.edu/faculty/index.html", "", "checked", "1", "PI-led labs", "houston-2026-12-30", NOTE, "todo"),
    # NASA Johnson Space Center (only if named PI-led labs are listed)
    ("nasa-jsc", "NASA Johnson Space Center Research", "federal-lab", "NASA Johnson Space Center", "Houston", "https://www.nasa.gov/johnson/", "https://www.nasa.gov/johnson/", "", "checked", "2", "Named PI-led labs only", "houston-2026-12-30", NOTE + "; collect only if named PI-led labs exist", "todo"),
]

with open(TARGETS_CSV, newline="") as fh:
    rows = list(csv.reader(fh))
existing = {r[0] for r in rows[1:]}
added = 0
for t in HOUSTON_TARGETS:
    if t[0] not in existing:
        rows.append(list(t))
        added += 1
with open(TARGETS_CSV, "w", newline="") as fh:
    csv.writer(fh).writerows(rows)
print(f"Added {added} Houston targets (total Houston targets: {len(HOUSTON_TARGETS)}).")
