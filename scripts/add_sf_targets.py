#!/usr/bin/env python3
"""Add SF Bay Area (nine-county Bay Area) targets to data/targets.csv."""
import csv
from pathlib import Path

ROOT = Path("/workspace/research-jobs")
TARGETS_CSV = ROOT / "data" / "targets.csv"
LISTED_IN = "sf-bay-area-2026-12-30"

SF_TARGETS = [
    # Universities (Stanford, UC Berkeley, UCSF, SJSU, SCU, SFSU, USF)
    ("stanford-cs", "Stanford Computer Science", "university-dept", "Stanford University", "Stanford, CA", "https://cs.stanford.edu/", "https://cs.stanford.edu/people/faculty", "", "official", "1", "yes", "Priority STEM/AI dept"),
    ("stanford-ee", "Stanford Electrical Engineering", "university-dept", "Stanford University", "Stanford, CA", "https://ee.stanford.edu/", "https://ee.stanford.edu/people/faculty", "", "official", "1", "yes", "Priority STEM/AI dept"),
    ("stanford-bioengineering", "Stanford Bioengineering", "university-dept", "Stanford University", "Stanford, CA", "https://bioengineering.stanford.edu/", "https://bioengineering.stanford.edu/people/faculty", "", "official", "1", "yes", "Priority STEM/medical dept"),
    ("stanford-me", "Stanford Mechanical Engineering", "university-dept", "Stanford University", "Stanford, CA", "https://me.stanford.edu/", "https://me.stanford.edu/people/faculty", "", "official", "1", "yes", "Priority STEM/robotics dept"),
    ("stanford-chemistry", "Stanford Chemistry", "university-dept", "Stanford University", "Stanford, CA", "https://chemistry.stanford.edu/", "https://chemistry.stanford.edu/people/faculty", "", "official", "1", "yes", "Priority STEM dept"),
    ("stanford-biology", "Stanford Biology", "university-dept", "Stanford University", "Stanford, CA", "https://biology.stanford.edu/", "https://biology.stanford.edu/people/faculty", "", "official", "1", "yes", "Priority STEM/bio dept"),
    ("stanford-physics", "Stanford Physics", "university-dept", "Stanford University", "Stanford, CA", "https://physics.stanford.edu/", "https://physics.stanford.edu/people/faculty", "", "official", "1", "yes", "Priority STEM dept"),
    ("stanford-statistics", "Stanford Statistics", "university-dept", "Stanford University", "Stanford, CA", "https://statistics.stanford.edu/", "https://statistics.stanford.edu/people/faculty", "", "official", "1", "yes", "Priority STEM/AI dept"),
    ("stanford-med-genetics", "Stanford Department of Genetics", "university-dept", "Stanford University", "Stanford, CA", "https://med.stanford.edu/genetics.html", "https://med.stanford.edu/genetics/faculty.html", "", "official", "1", "yes", "Priority medical/genomics dept"),
    ("stanford-med-dbds", "Stanford Biomedical Data Science", "university-dept", "Stanford University", "Stanford, CA", "https://dbds.stanford.edu/", "https://dbds.stanford.edu/people/faculty/", "", "official", "1", "yes", "Priority AI/medical dept"),
    ("berkeley-eecs", "UC Berkeley Electrical Engineering and Computer Sciences", "university-dept", "UC Berkeley", "Berkeley, CA", "https://eecs.berkeley.edu/", "https://www2.eecs.berkeley.edu/Faculty/Lists/faculty.html", "", "official", "1", "yes", "Priority STEM/AI dept"),
    ("berkeley-bioengineering", "UC Berkeley Bioengineering", "university-dept", "UC Berkeley", "Berkeley, CA", "https://bioeng.berkeley.edu/", "https://bioeng.berkeley.edu/people/faculty", "", "official", "1", "yes", "Priority STEM/medical dept"),
    ("berkeley-me", "UC Berkeley Mechanical Engineering", "university-dept", "UC Berkeley", "Berkeley, CA", "https://me.berkeley.edu/", "https://me.berkeley.edu/people/faculty/", "", "official", "1", "yes", "Priority STEM/robotics dept"),
    ("berkeley-chemistry", "UC Berkeley College of Chemistry", "university-dept", "UC Berkeley", "Berkeley, CA", "https://chemistry.berkeley.edu/", "https://chemistry.berkeley.edu/faculty/chem", "", "official", "1", "yes", "Priority STEM dept"),
    ("berkeley-mcb", "UC Berkeley Molecular and Cell Biology", "university-dept", "UC Berkeley", "Berkeley, CA", "https://mcb.berkeley.edu/", "https://mcb.berkeley.edu/faculty", "", "official", "1", "yes", "Priority bio/medical dept"),
    ("berkeley-physics", "UC Berkeley Physics", "university-dept", "UC Berkeley", "Berkeley, CA", "https://physics.berkeley.edu/", "https://physics.berkeley.edu/people/faculty", "", "official", "1", "yes", "Priority STEM dept"),
    ("berkeley-statistics", "UC Berkeley Statistics", "university-dept", "UC Berkeley", "Berkeley, CA", "https://statistics.berkeley.edu/", "https://statistics.berkeley.edu/people/faculty", "", "official", "1", "yes", "Priority STEM/AI dept"),
    ("ucsf-biochemistry-biophysics", "UCSF Biochemistry and Biophysics", "university-dept", "UCSF", "San Francisco, CA", "https://biochemistry.ucsf.edu/", "https://biochemistry.ucsf.edu/faculty", "", "official", "1", "yes", "Priority medical/bio dept"),
    ("ucsf-bioengineering-therapeutic-sciences", "UCSF Bioengineering and Therapeutic Sciences", "university-dept", "UCSF", "San Francisco, CA", "https://bts.ucsf.edu/", "https://bts.ucsf.edu/people/faculty", "", "official", "1", "yes", "Priority medical/bioeng dept"),
    ("ucsf-cellular-molecular-pharmacology", "UCSF Cellular and Molecular Pharmacology", "university-dept", "UCSF", "San Francisco, CA", "https://cmp.ucsf.edu/", "https://cmp.ucsf.edu/faculty", "", "official", "1", "yes", "Priority medical/bio dept"),
    ("ucsf-microbiology-immunology", "UCSF Microbiology and Immunology", "university-dept", "UCSF", "San Francisco, CA", "https://microbiology.ucsf.edu/", "https://microbiology.ucsf.edu/faculty", "", "official", "1", "yes", "Priority medical/bio dept"),
    ("ucsf-bchsi", "UCSF Bakar Computational Health Sciences Institute", "university-institute", "UCSF", "San Francisco, CA", "https://bakarinstitute.ucsf.edu/", "https://bakarinstitute.ucsf.edu/people", "", "official", "1", "yes", "Priority AI/medical institute"),
    ("sjsu-cs", "San Jose State University Computer Science", "university-dept", "San Jose State University", "San Jose, CA", "https://www.sjsu.edu/cs/", "https://www.sjsu.edu/cs/people/faculty/", "", "official", "2", "yes", "Regional CSU STEM/AI dept"),
    ("scu-engineering", "Santa Clara University School of Engineering", "university-dept", "Santa Clara University", "Santa Clara, CA", "https://www.scu.edu/engineering/", "https://www.scu.edu/engineering/faculty/", "", "official", "2", "yes", "Regional private engineering school"),
    ("sfsu-biology", "San Francisco State University Biology", "university-dept", "San Francisco State University", "San Francisco, CA", "https://biology.sfsu.edu/", "https://biology.sfsu.edu/people", "", "official", "2", "yes", "Regional CSU biology dept"),
    ("usf-cs", "University of San Francisco Computer Science", "university-dept", "University of San Francisco", "San Francisco, CA", "https://www.usfca.edu/arts-sciences/programs/undergraduate/computer-science", "https://www.usfca.edu/arts-sciences/programs/undergraduate/computer-science/faculty", "", "official", "2", "yes", "Regional CS dept"),
    # Research Institutes
    ("gladstone-institutes", "Gladstone Institutes", "research-institute", "Gladstone Institutes", "San Francisco, CA", "https://gladstone.org/", "https://gladstone.org/people?role=investigator", "https://gladstone.org/careers", "official", "1", "yes", "Major independent biomedical research institute"),
    ("buck-institute", "Buck Institute for Research on Aging", "research-institute", "Buck Institute", "Novato, CA", "https://www.buckinstitute.org/", "https://www.buckinstitute.org/labs/", "https://www.buckinstitute.org/careers/", "official", "1", "yes", "Independent aging/biomedical research institute"),
    ("cz-biohub-sf", "Chan Zuckerberg Biohub San Francisco", "research-institute", "Chan Zuckerberg Biohub", "San Francisco, CA", "https://www.czbiohub.org/sf/", "https://www.czbiohub.org/sf/research/", "https://www.czbiohub.org/careers/", "official", "1", "yes", "Biomedical/bioengineering research institute"),
    ("arc-institute", "Arc Institute", "research-institute", "Arc Institute", "Palo Alto, CA", "https://arcinstitute.org/", "https://arcinstitute.org/people", "https://arcinstitute.org/careers", "official", "1", "yes", "Independent biomedical/AI research institute"),
    ("sri-international", "SRI International", "research-institute", "SRI International", "Menlo Park, CA", "https://www.sri.com/", "https://www.sri.com/research/", "https://www.sri.com/careers/", "official", "2", "yes", "Independent nonprofit R&D institute"),
    ("seti-institute", "SETI Institute", "research-institute", "SETI Institute", "Mountain View, CA", "https://www.seti.org/", "https://www.seti.org/our-scientists", "https://www.seti.org/careers", "official", "2", "yes", "Astrobiology and space science research institute"),
    ("smith-kettlewell", "Smith-Kettlewell Eye Research Institute", "research-institute", "Smith-Kettlewell Eye Research Institute", "San Francisco, CA", "https://www.ski.org/", "https://www.ski.org/people", "https://www.ski.org/about/careers", "official", "2", "yes", "Independent vision/biomedical research institute"),
    # National Labs / FFRDCs
    ("lbnl-computing-sciences", "Lawrence Berkeley National Laboratory Computing Sciences", "national-lab", "Lawrence Berkeley National Laboratory", "Berkeley, CA", "https://cs.lbl.gov/", "https://cs.lbl.gov/about/people/", "https://jobs.lbl.gov/", "official", "1", "yes", "DOE national lab computing/AI"),
    ("lbnl-biosciences", "Lawrence Berkeley National Laboratory Biosciences", "national-lab", "Lawrence Berkeley National Laboratory", "Berkeley, CA", "https://biosciences.lbl.gov/", "https://biosciences.lbl.gov/divisions/", "https://jobs.lbl.gov/", "official", "1", "yes", "DOE national lab biosciences"),
    ("slac-research", "SLAC National Accelerator Laboratory", "national-lab", "SLAC / Stanford", "Menlo Park, CA", "https://www6.slac.stanford.edu/", "https://www6.slac.stanford.edu/research", "https://careers.slac.stanford.edu/", "official", "1", "yes", "DOE national lab"),
    ("llnl-research", "Lawrence Livermore National Laboratory", "national-lab", "Lawrence Livermore National Laboratory", "Livermore, CA", "https://www.llnl.gov/", "https://www.llnl.gov/science-technology", "https://www.llnl.gov/join-our-team/careers", "official", "1", "yes", "DOE national lab"),
    ("nasa-ames", "NASA Ames Research Center", "national-lab", "NASA", "Moffett Field, CA", "https://www.nasa.gov/ames/", "https://www.nasa.gov/ames/research/", "https://www.nasa.gov/ames/careers/", "official", "1", "yes", "NASA research center"),
    # Think Tanks
    ("hoover-institution", "Hoover Institution", "think-tank", "Stanford University", "Stanford, CA", "https://www.hoover.org/", "https://www.hoover.org/profiles", "", "official", "3", "yes", "Policy think tank"),
    ("ppic-research", "Public Policy Institute of California", "think-tank", "PPIC", "San Francisco, CA", "https://www.ppic.org/", "https://www.ppic.org/about-us/our-team/", "https://www.ppic.org/about-us/careers/", "official", "3", "yes", "Nonpartisan policy think tank"),
]

with open(TARGETS_CSV, newline="", encoding="utf-8") as fh:
    reader = csv.DictReader(fh)
    fields = reader.fieldnames
    rows = list(reader)

existing = {r["id"] for r in rows}
added = 0
for row in SF_TARGETS:
    tid, name, cat, parent, city, start, people, careers, url_from, prio, collect, notes = row
    if tid in existing:
        continue
    rows.append({
        "id": tid, "name": name, "category": cat, "parent": parent, "city": city,
        "start_url": start, "people_url": people, "careers_url": careers,
        "url_from": url_from, "priority": prio, "collect": collect,
        "listed_in": LISTED_IN, "notes": notes, "status": "todo",
    })
    added += 1

with open(TARGETS_CSV, "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n")
    w.writeheader()
    w.writerows(rows)

print(f"Added {added} SF Bay Area targets (total rows: {len(rows)}).")
