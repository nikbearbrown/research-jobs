#!/usr/bin/env python3
"""Append Los Angeles region targets to data/targets.csv idempotently."""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TARGETS_CSV = ROOT / "data" / "targets.csv"
LISTED_IN = "los-angeles-2026-12-30"

PI_COLLECT = "PI-led labs: lab name, PI, email, lab admin, lab site, member count, join page"
INST_COLLECT = "Research groups/programs, leads, staff/people page, careers/RA/internship page"

LA_TARGETS = [
    # Caltech (Pasadena, CA)
    ("caltech-cms", "Department of Computing + Mathematical Sciences", "university-department", "Caltech", "Pasadena, CA",
     "https://www.cms.caltech.edu/", "https://www.cms.caltech.edu/people/faculty", "https://www.cms.caltech.edu/about/positions-available",
     "checked", "1", PI_COLLECT, LISTED_IN, "Division of Engineering and Applied Science; 53 faculty teasers on /people/faculty", "todo"),
    ("caltech-bbe", "Division of Biology and Biological Engineering", "university-department", "Caltech", "Pasadena, CA",
     "https://www.bbe.caltech.edu/", "https://www.bbe.caltech.edu/people/faculty", "https://www.bbe.caltech.edu/about/jobs",
     "checked", "1", PI_COLLECT, LISTED_IN, "69 faculty teasers on /people/faculty", "todo"),
    ("caltech-cce", "Division of Chemistry and Chemical Engineering", "university-department", "Caltech", "Pasadena, CA",
     "https://www.cce.caltech.edu/", "https://www.cce.caltech.edu/people", "",
     "checked", "1", PI_COLLECT, LISTED_IN, "robots.txt blocked /people for research-jobs-bot on 2026-12-30", "todo"),
    ("caltech-pma", "Division of Physics, Mathematics and Astronomy", "university-department", "Caltech", "Pasadena, CA",
     "https://pma.caltech.edu/", "https://pma.caltech.edu/people", "",
     "checked", "1", PI_COLLECT, LISTED_IN, "All-people listing; filter to professorial faculty", "todo"),
    ("caltech-eas", "Division of Engineering and Applied Science", "university-department", "Caltech", "Pasadena, CA",
     "https://www.eas.caltech.edu/", "https://www.eas.caltech.edu/people", "",
     "checked", "1", PI_COLLECT, LISTED_IN, "Includes EE, ME, Aerospace, Medical Engineering, ESE; overlaps CMS", "todo"),
    ("caltech-gps", "Division of Geological and Planetary Sciences", "university-department", "Caltech", "Pasadena, CA",
     "https://www.gps.caltech.edu/", "https://www.gps.caltech.edu/people", "",
     "checked", "1", PI_COLLECT, LISTED_IN, "Filter to professorial faculty", "todo"),
    ("caltech-hss", "Division of the Humanities and Social Sciences", "university-department", "Caltech", "Pasadena, CA",
     "https://www.hss.caltech.edu/", "https://www.hss.caltech.edu/people/professorial-faculty", "https://www.hss.caltech.edu/about/job-opportunities",
     "checked", "2", PI_COLLECT, LISTED_IN, "Social sciences, economics, neuroscience overlap", "todo"),

    # UCLA (Los Angeles, CA)
    ("ucla-cs", "Department of Computer Science", "university-department", "UCLA", "Los Angeles, CA",
     "https://www.cs.ucla.edu/", "https://www.cs.ucla.edu/research-labs/", "https://www.cs.ucla.edu/academic-recruitment/",
     "checked", "1", PI_COLLECT, LISTED_IN, "Official /research-labs/ page lists 40 named labs with PIs and lab URLs", "todo"),
    ("ucla-ece", "Department of Electrical and Computer Engineering", "university-department", "UCLA", "Los Angeles, CA",
     "https://www.ee.ucla.edu/", "https://www.ee.ucla.edu/faculty/", "",
     "checked", "1", PI_COLLECT, LISTED_IN, "Samueli School of Engineering", "todo"),
    ("ucla-bioengineering", "Department of Bioengineering", "university-department", "UCLA", "Los Angeles, CA",
     "https://bioeng.ucla.edu/", "https://bioeng.ucla.edu/people/faculty/", "",
     "checked", "1", PI_COLLECT, LISTED_IN, "/research-labs/ required JS rendering on 2026-12-30", "todo"),
    ("ucla-mae", "Department of Mechanical and Aerospace Engineering", "university-department", "UCLA", "Los Angeles, CA",
     "https://www.mae.ucla.edu/", "https://www.mae.ucla.edu/faculty/", "",
     "search", "1", PI_COLLECT, LISTED_IN, "Samueli School of Engineering", "todo"),
    ("ucla-chemistry", "Department of Chemistry & Biochemistry", "university-department", "UCLA", "Los Angeles, CA",
     "https://www.chemistry.ucla.edu/", "https://www.chemistry.ucla.edu/faculty/", "",
     "checked", "1", PI_COLLECT, LISTED_IN, "Returned thin/JS HTML on 2026-12-30", "todo"),
    ("ucla-mcdb", "Department of Molecular, Cell, and Developmental Biology", "university-department", "UCLA", "Los Angeles, CA",
     "https://www.mcdb.ucla.edu/", "https://www.mcdb.ucla.edu/faculty/", "",
     "checked", "1", PI_COLLECT, LISTED_IN, "Life Sciences division", "todo"),
    ("ucla-physics-astronomy", "Department of Physics & Astronomy", "university-department", "UCLA", "Los Angeles, CA",
     "https://www.pa.ucla.edu/", "https://www.pa.ucla.edu/faculty.html", "",
     "search", "1", PI_COLLECT, LISTED_IN, "Physical Sciences division", "todo"),
    ("ucla-dgsom-research", "David Geffen School of Medicine Research", "medical-school", "UCLA", "Los Angeles, CA",
     "https://medschool.ucla.edu/research", "https://medschool.ucla.edu/research/research-labs", "",
     "search", "1", PI_COLLECT, LISTED_IN, "Includes Jonsson Comprehensive Cancer Center and basic science depts", "todo"),
    ("ucla-statistics", "Department of Statistics & Data Science", "university-department", "UCLA", "Los Angeles, CA",
     "https://statistics.ucla.edu/", "https://statistics.ucla.edu/people/faculty/", "",
     "search", "1", PI_COLLECT, LISTED_IN, "Physical Sciences division", "todo"),
    ("ucla-luskin", "Luskin School of Public Affairs", "university-department", "UCLA", "Los Angeles, CA",
     "https://luskin.ucla.edu/", "https://luskin.ucla.edu/research-centers", "",
     "search", "2", INST_COLLECT, LISTED_IN, "Public policy, urban planning, social welfare centers", "todo"),

    # USC (Los Angeles / Marina del Rey, CA)
    ("usc-cs", "Thomas Lord Department of Computer Science", "university-department", "USC", "Los Angeles, CA",
     "https://www.cs.usc.edu/", "https://www.cs.usc.edu/directory/faculty/", "",
     "checked", "1", PI_COLLECT, LISTED_IN, "149 faculty links on /directory/faculty/ (filter out lecturers/adjunct/emeritus)", "todo"),
    ("usc-isi", "Information Sciences Institute (ISI)", "research-institute", "USC", "Marina del Rey, CA",
     "https://www.isi.edu/", "https://www.isi.edu/research/centers/", "https://www.isi.edu/careers/research-and-technical-positions/",
     "checked", "1", INST_COLLECT, LISTED_IN, "14 named research centers and labs on /research/centers/", "todo"),
    ("usc-bme", "Alfred E. Mann Department of Biomedical Engineering", "university-department", "USC", "Los Angeles, CA",
     "https://bme.usc.edu/", "https://bme.usc.edu/directory/faculty/", "",
     "checked", "1", PI_COLLECT, LISTED_IN, "Viterbi School of Engineering faculty directory", "todo"),
    ("usc-ece", "Ming Hsieh Department of Electrical and Computer Engineering", "university-department", "USC", "Los Angeles, CA",
     "https://ece.usc.edu/", "https://ece.usc.edu/directory/faculty/", "",
     "checked", "1", PI_COLLECT, LISTED_IN, "Returned thin/JS HTML on 2026-12-30", "todo"),
    ("usc-ict", "Institute for Creative Technologies (ICT)", "research-institute", "USC", "Los Angeles, CA",
     "https://ict.usc.edu/", "https://ict.usc.edu/research/", "https://ict.usc.edu/about/careers/",
     "search", "1", INST_COLLECT, LISTED_IN, "DoD UARC in Playa Vista; AI, virtual humans, graphics, simulation", "todo"),
    ("usc-chemistry", "Department of Chemistry", "university-department", "USC", "Los Angeles, CA",
     "https://dornsife.usc.edu/chemistry/", "https://dornsife.usc.edu/chemistry/faculty/", "",
     "search", "1", PI_COLLECT, LISTED_IN, "USC Dornsife", "todo"),
    ("usc-bisc", "Department of Biological Sciences", "university-department", "USC", "Los Angeles, CA",
     "https://dornsife.usc.edu/bisc/", "https://dornsife.usc.edu/bisc/faculty/", "",
     "search", "1", PI_COLLECT, LISTED_IN, "USC Dornsife", "todo"),
    ("usc-keck-stem-cell", "Eli and Edythe Broad CIRM Center for Regenerative Medicine", "medical-school", "USC", "Los Angeles, CA",
     "https://stemcell.keck.usc.edu/", "https://stemcell.keck.usc.edu/faculty/", "",
     "search", "1", PI_COLLECT, LISTED_IN, "Keck School of Medicine of USC", "todo"),

    # UC Irvine (Irvine, CA — Orange County, part of LA-Long Beach-Anaheim MSA)
    ("uci-cs", "Department of Computer Science", "university-department", "UC Irvine", "Irvine, CA",
     "https://cs.ics.uci.edu/", "https://cs.ics.uci.edu/people/faculty/", "",
     "checked", "1", PI_COLLECT, LISTED_IN, "robots.txt blocked /people/faculty/ for research-jobs-bot on 2026-12-30", "todo"),
    ("uci-bme", "Department of Biomedical Engineering", "university-department", "UC Irvine", "Irvine, CA",
     "https://engineering.uci.edu/dept/bme", "https://engineering.uci.edu/dept/bme/faculty", "",
     "search", "1", PI_COLLECT, LISTED_IN, "Samueli School of Engineering at UCI", "todo"),
    ("uci-eecs", "Department of Electrical Engineering and Computer Science", "university-department", "UC Irvine", "Irvine, CA",
     "https://engineering.uci.edu/dept/eecs", "https://engineering.uci.edu/dept/eecs/faculty", "",
     "search", "1", PI_COLLECT, LISTED_IN, "Samueli School of Engineering at UCI", "todo"),
    ("uci-chemistry", "Department of Chemistry", "university-department", "UC Irvine", "Irvine, CA",
     "https://www.chem.uci.edu/", "https://www.chem.uci.edu/faculty", "",
     "checked", "1", PI_COLLECT, LISTED_IN, "Returned thin/JS HTML on 2026-12-30", "todo"),
    ("uci-physics", "Department of Physics & Astronomy", "university-department", "UC Irvine", "Irvine, CA",
     "https://www.physics.uci.edu/", "https://www.physics.uci.edu/faculty", "",
     "checked", "1", PI_COLLECT, LISTED_IN, "Returned thin/JS HTML on 2026-12-30", "todo"),
    ("uci-bio-sciences", "School of Biological Sciences", "university-department", "UC Irvine", "Irvine, CA",
     "https://www.bio.uci.edu/", "https://faculty.bio.uci.edu/", "",
     "search", "1", PI_COLLECT, LISTED_IN, "DCB, Ecology, MBB, Neurobiology & Behavior", "todo"),

    # Other LA/OC Universities
    ("hmc-cs", "Department of Computer Science", "university-department", "Harvey Mudd College", "Claremont, CA",
     "https://www.hmc.edu/cs/", "https://www.hmc.edu/cs/faculty/", "",
     "checked", "1", PI_COLLECT, LISTED_IN, "Claremont Colleges; undergrad-focused STEM research labs", "todo"),
    ("chapman-fowler-engineering", "Fowler School of Engineering", "university-department", "Chapman University", "Orange, CA",
     "https://www.chapman.edu/engineering/", "https://www.chapman.edu/engineering/faculty-directory.aspx", "",
     "search", "1", PI_COLLECT, LISTED_IN, "Orange County R2 university", "todo"),
    ("kgi-research", "Keck Graduate Institute Research", "university-department", "Keck Graduate Institute", "Claremont, CA",
     "https://www.kgi.edu/research/", "https://www.kgi.edu/people/", "",
     "search", "1", PI_COLLECT, LISTED_IN, "Applied life sciences & biotech, Claremont", "todo"),
    ("csulb-research", "CSU Long Beach Research", "university-department", "California State University, Long Beach", "Long Beach, CA",
     "https://www.csulb.edu/research", "https://www.csulb.edu/college-of-engineering", "",
     "search", "2", PI_COLLECT, LISTED_IN, "Major CSU research campus in LA County", "todo"),

    # Teaching Hospitals & Biomedical Research Institutes
    ("cedars-sinai-research-labs", "Cedars-Sinai Research Labs", "hospital", "Cedars-Sinai Medical Center", "Los Angeles, CA",
     "https://www.cedars-sinai.org/research.html", "https://www.cedars-sinai.org/research/labs.html", "https://careers.cshs.org/",
     "checked", "1", PI_COLLECT, LISTED_IN, "344 named lab links on /research/labs.html; individual lab pages returned thin/JS HTML on 2026-12-30", "todo"),
    ("city-of-hope-beckman", "Beckman Research Institute of City of Hope", "hospital", "City of Hope", "Duarte, CA",
     "https://www.cityofhope.org/research/beckman-research-institute", "https://www.cityofhope.org/research/beckman-research-institute/research-departments-and-divisions", "https://www.cityofhope.org/careers",
     "checked", "1", PI_COLLECT, LISTED_IN, "Returned thin/JS HTML on 2026-12-30", "todo"),
    ("chla-saban", "The Saban Research Institute", "hospital", "Children's Hospital Los Angeles", "Los Angeles, CA",
     "https://www.chla.org/research", "https://www.chla.org/research/investigators", "https://jobs.chla.org/",
     "search", "1", PI_COLLECT, LISTED_IN, "Pediatric biomedical research institute affiliated with USC", "todo"),
    ("lundquist-institute", "The Lundquist Institute for Biomedical Innovation", "research-institute", "The Lundquist Institute", "Torrance, CA",
     "https://lundquist.org/", "https://lundquist.org/investigators", "https://lundquist.org/careers",
     "checked", "1", PI_COLLECT, LISTED_IN, "Harbor-UCLA campus; returned thin/JS HTML on 2026-12-30", "todo"),
    ("hmri-pasadena", "Huntington Medical Research Institutes", "research-institute", "Huntington Medical Research Institutes", "Pasadena, CA",
     "https://hmri.org/", "https://hmri.org/research/", "https://hmri.org/careers/",
     "search", "1", PI_COLLECT, LISTED_IN, "Independent biomedical research institute in Pasadena", "todo"),

    # Federal Facilities (FFRDCs) & Independent Institutes / Think Tanks
    ("nasa-jpl", "NASA Jet Propulsion Laboratory", "national-lab", "NASA / Caltech", "Pasadena, CA",
     "https://www.jpl.nasa.gov/", "https://science.jpl.nasa.gov/people/", "https://www.jpl.jobs/",
     "checked", "1", INST_COLLECT, LISTED_IN, "Caltech-managed FFRDC; main org page needed JS rendering on 2026-12-30", "todo"),
    ("aerospace-corp", "The Aerospace Corporation", "national-lab", "The Aerospace Corporation", "El Segundo, CA",
     "https://aerospace.org/", "https://aerospace.org/research", "https://aerospace.org/careers",
     "search", "2", INST_COLLECT, LISTED_IN, "Space/defense FFRDC in El Segundo", "todo"),
    ("carnegie-observatories", "Carnegie Science Observatories", "research-institute", "Carnegie Science", "Pasadena, CA",
     "https://obs.carnegiescience.edu/", "https://obs.carnegiescience.edu/people", "",
     "checked", "1", PI_COLLECT, LISTED_IN, "Returned thin/JS HTML on 2026-12-30", "todo"),
    ("rand-corporation", "RAND Corporation", "think-tank", "RAND Corporation", "Santa Monica, CA",
     "https://www.rand.org/", "https://www.rand.org/research.html", "https://www.rand.org/jobs.html",
     "checked", "2", INST_COLLECT, LISTED_IN, "Major policy research org; main research page needed JS rendering on 2026-12-30", "todo"),
    ("milken-institute", "Milken Institute", "think-tank", "Milken Institute", "Santa Monica, CA",
     "https://milkeninstitute.org/", "https://milkeninstitute.org/centers", "https://milkeninstitute.org/careers",
     "search", "2", INST_COLLECT, LISTED_IN, "Economic and health policy think tank", "todo"),
    ("getty-research-institute", "Getty Research Institute & Conservation Institute", "research-institute", "J. Paul Getty Trust", "Los Angeles, CA",
     "https://www.getty.edu/research/", "https://www.getty.edu/research/scholars/", "https://www.getty.edu/about/opportunities/",
     "search", "2", INST_COLLECT, LISTED_IN, "Humanities, art history, and conservation science research", "todo"),
]

def main():
    with open(TARGETS_CSV, newline="", encoding="utf-8") as fh:
        rows = list(csv.reader(fh))
    header = rows[0]
    existing_ids = {r[0] for r in rows[1:] if r}
    added = 0
    for t in LA_TARGETS:
        if t[0] not in existing_ids:
            rows.append(list(t))
            added += 1
    with open(TARGETS_CSV, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerows(rows)
    print(f"Added {added} Los Angeles targets (total rows: {len(rows)-1})")

if __name__ == "__main__":
    main()
