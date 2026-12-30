#!/usr/bin/env python3
"""Apply LA batch 6 depth pass:
- 17 eye-verified current-only rosters (incl. 5 new verified small labs)
- 113 newly discovered People pages and 38 Join pages across 7 LA units
- 25 verified named PI labs for city-of-hope-beckman (from Beckman department subpages)
- Document ucla-dgsom-research as decentralized (no unified directory)
- Mark los-angeles as partial in data/regions.csv
"""
import csv
import json
import re
from pathlib import Path

ROOT = Path("/workspace/research-jobs")
TODAY = "2026-12-30"

def slugify(s: str) -> str:
    s = s.lower().strip()
    s = re.sub(r"[^a-z0-9]+", "-", s)
    return s.strip("-")

# 1. Eye-verified current-only rosters (alumni excluded, PI included)
VERIFIED_ROSTERS = {
    ("caltech-bbe", "caltech-bbe-richard-a-andersen"): {
        "member_count": 17,
        "member_breakdown": "1 PI, 4 visiting associates, 5 postdocs, 5 grad students, 2 staff",
        "notes": "Current-only roster eye-verified 2026-12-30 from vis.caltech.edu/people (Alumni on separate page).",
    },
    ("caltech-bbe", "caltech-bbe-david-j-anderson"): {
        "member_count": 19,
        "member_breakdown": "1 PI, 6 postdocs, 5 grad students, 7 staff",
        "notes": "Current-only roster eye-verified 2026-12-30 from davidandersonlab.caltech.edu/people (Alumni on separate page).",
    },
    ("caltech-bbe", "caltech-bbe-tsui-fen-chou"): {
        "member_count": 8,
        "member_breakdown": "1 PI, 2 staff scientists, 1 postdoc, 2 grad students, 1 staff, 1 visiting associate",
        "notes": "Current-only roster eye-verified 2026-12-30 from tfchoulab.caltech.edu/team (small lab <=10).",
    },
    ("caltech-bbe", "caltech-bbe-rustem-f-ismagilov"): {
        "member_count": 19,
        "member_breakdown": "1 PI, 2 research scientists/leads, 1 postdoc, 9 grad students, 2 undergrads, 4 staff/admin",
        "notes": "Current-only roster eye-verified 2026-12-30 from ismagilovlab.caltech.edu/lab-members.",
    },
    ("caltech-bbe", "caltech-bbe-henry-a-lester"): {
        "member_count": 5,
        "member_breakdown": "1 PI, 1 grad student, 1 lab admin, 1 visitor, 1 volunteer",
        "accepting_grad_students": False,
        "notes": "Current-only roster eye-verified 2026-12-30 from henrylesterresearchgroup.caltech.edu/lab-members (small lab <=10). Page explicitly states: 'Henry Lester is not taking new undergraduate or graduate students in 2026-27'.",
    },
    ("caltech-bbe", "caltech-bbe-stephen-l-steve-mayo"): {
        "member_count": 14,
        "member_breakdown": "1 PI, 1 scientific researcher, 7 grad students, 3 undergrads, 2 staff",
        "notes": "Current-only roster eye-verified 2026-12-30 from mayo.caltech.edu/lab-members (Alumni on separate page).",
    },
    ("caltech-bbe", "caltech-bbe-elliot-meyerowitz"): {
        "member_count": 11,
        "member_breakdown": "1 PI, 7 postdocs, 1 lab manager, 2 research technicians",
        "notes": "Current-only roster eye-verified 2026-12-30 from its.caltech.edu/~plantlab/people.html (Former members on separate page).",
    },
    ("caltech-bbe", "caltech-bbe-victoria-j-orphan"): {
        "member_count": 22,
        "member_breakdown": "1 PI, 1 lab manager, 1 research scientist, 6 postdocs/visitors/researchers, 11 grad students, 2 undergrads",
        "notes": "Current-only roster eye-verified 2026-12-30 from orphanlab.caltech.edu/people (Alumni on separate page).",
    },
    ("caltech-bbe", "caltech-bbe-lior-s-pachter"): {
        "member_count": 5,
        "member_breakdown": "1 PI, 1 lab manager, 3 grad students",
        "notes": "Current-only roster eye-verified 2026-12-30 from pachterlab.github.io/group.html (small lab <=10; past visitors 2008-2022 and Graduated students section excluded).",
    },
    ("caltech-bbe", "caltech-bbe-joseph-parker"): {
        "member_count": 11,
        "member_breakdown": "1 PI, 4 postdocs, 4 grad students, 2 staff",
        "notes": "Current-only roster eye-verified 2026-12-30 from beetles.caltech.edu/people (Former lab members excluded).",
    },
    ("caltech-bbe", "caltech-bbe-lulu-qian"): {
        "member_count": 14,
        "member_breakdown": "1 PI, 1 admin assistant, 3 postdocs, 4 grad students, 3 undergrads, 1 high school student, 1 visitor",
        "notes": "Current-only roster eye-verified 2026-12-30 from qianlab.caltech.edu/people.html (Past members excluded).",
    },
    ("caltech-cms", "caltech-cms-lulu-qian"): {
        "member_count": 14,
        "member_breakdown": "1 PI, 1 admin assistant, 3 postdocs, 4 grad students, 3 undergrads, 1 high school student, 1 visitor",
        "notes": "Cross-appointed with caltech-bbe-lulu-qian; current-only roster eye-verified 2026-12-30 from qianlab.caltech.edu/people.html (Past members excluded).",
    },
    ("caltech-bbe", "caltech-bbe-ellen-rothenberg"): {
        "member_count": 9,
        "member_breakdown": "1 PI, 3 postdocs, 2 grad students, 3 research staff",
        "notes": "Current-only roster eye-verified 2026-12-30 from rothenberglab.caltech.edu/people (small lab <=10).",
    },
    ("caltech-bbe", "caltech-bbe-carlos-taboada"): {
        "member_count": 12,
        "member_breakdown": "1 PI, 3 postdocs, 5 PhD students, 2 lab techs, 1 undergrad",
        "notes": "Current-only roster eye-verified 2026-12-30 from taboadalab.com/team.html.",
    },
    ("usc-cs", "usc-cs-heather-culbertson"): {
        "member_count": 22,
        "member_breakdown": "1 PI, 5 PhD students, 4 MS students, 12 undergrads",
        "notes": "Current-only roster eye-verified 2026-12-30 from sites.usc.edu/culbertson/about/staff/ (Lab Alumni on separate page).",
    },
    ("usc-cs", "usc-cs-yolanda-gil"): {
        "member_count": 11,
        "member_breakdown": "1 PI, 1 research lead, 1 postdoc, 3 research engineers, 5 interns",
        "notes": "Current-only roster eye-verified 2026-12-30 from knowledgecaptureanddiscovery.github.io/people (Recent graduates separate).",
    },
    ("usc-cs", "usc-cs-quan-nguyen"): {
        "member_count": 11,
        "member_breakdown": "1 PI, 5 PhD students, 4 MS students, 1 undergrad",
        "notes": "Current-only roster eye-verified 2026-12-30 from sites.usc.edu/quann/people/ (Alumni section excluded).",
    },
    ("usc-bme", "usc-bme-longwei-liu"): {
        "member_count": 10,
        "member_breakdown": "1 PI, 3 PhD students, 2 MS students, 2 research lab specialists, 1 ophthalmology resident, 1 undergrad",
        "notes": "Current-only roster eye-verified 2026-12-30 from liulongweilab.com/lab-members (small lab <=10).",
    },
}

by_source = {}
for (sid, lid), upd in VERIFIED_ROSTERS.items():
    by_source.setdefault(sid, {})[lid] = upd

roster_applied = 0
for sid, updates in by_source.items():
    p = ROOT / "data" / "sources" / f"{sid}.json"
    src = json.loads(p.read_text())
    for l in src["labs"]:
        if l["id"] in updates:
            for k, v in updates[l["id"]].items():
                l[k] = v
            roster_applied += 1
    src["checked_on"] = TODAY
    p.write_text(json.dumps(src, indent=2) + "\n")

print(f"Applied {roster_applied} eye-verified rosters.")

# 2. Apply discovered People/Join subpages
disc = json.loads(Path("/tmp/la_subpage_disc.json").read_text())
sub_people = 0
sub_join = 0
for sid, items in disc.items():
    if not items:
        continue
    p = ROOT / "data" / "sources" / f"{sid}.json"
    src = json.loads(p.read_text())
    by_id = {x["id"]: x for x in items}
    for l in src["labs"]:
        if l["id"] in by_id:
            u = by_id[l["id"]]
            if u.get("members_page_url") and not l.get("members_page_url"):
                l["members_page_url"] = u["members_page_url"]
                sub_people += 1
            if u.get("join_page_url") and not l.get("join_page_url"):
                l["join_page_url"] = u["join_page_url"]
                sub_join += 1
    src["checked_on"] = TODAY
    p.write_text(json.dumps(src, indent=2) + "\n")

print(f"Applied +{sub_people} People pages and +{sub_join} Join pages.")

# 3. Build data/sources/city-of-hope-beckman.json from verified Beckman department subpages
COH_VERIFIED = [
    ("Jovanovic-Talisman Lab", "Tijana Jovanovic-Talisman", "https://www.cityofhope.org/research/beckman-research-institute/cancer-biology-and-molecular-medicine/jovanovic-talisman-lab", "Cancer Biology and Molecular Medicine"),
    ("John Williams Lab", "John Williams", "https://www.cityofhope.org/research/beckman-research-institute/cancer-biology-and-molecular-medicine/john-williams-lab", "Cancer Biology and Molecular Medicine"),
    ("Jeff Perry Lab", "Jeff Perry", "https://www.cityofhope.org/research/beckman-research-institute/cancer-biology-and-molecular-medicine/jeff-perry-lab", "Cancer Biology and Molecular Medicine"),
    ("Stacy Gray Lab", "Stacy Gray", "https://www.cityofhope.org/research/comprehensive-cancer-center/precision-medicine/stacy-gray-lab", "Precision Medicine"),
    ("Stephen Gruber Lab", "Stephen Gruber", "https://www.cityofhope.org/research/beckman-research-institute/precision-medicine/stephen-gruber-lab", "Precision Medicine"),
    ("Nagarajan Vaidehi Lab", "Nagarajan Vaidehi", "https://www.cityofhope.org/research/beckman-research-institute/computational-and-quantitative-medicine/nagarajan-vaidehi-lab", "Computational and Quantitative Medicine"),
    ("Christine Brown Lab", "Christine Brown", "https://www.cityofhope.org/research/beckman-research-institute/immuno-oncology/christine-brown-lab", "Immuno-Oncology"),
    ("Hua Yu Lab", "Hua Yu", "https://www.cityofhope.org/research/beckman-research-institute/immuno-oncology/hua-yu-lab", "Immuno-Oncology"),
    ("Leo Wang Lab", "Leo Wang", "https://www.cityofhope.org/research/beckman-research-institute/immuno-oncology/leo-wang-lab", "Immuno-Oncology"),
    ("Marcin Kortylewski Lab", "Marcin Kortylewski", "https://www.cityofhope.org/research/beckman-research-institute/immuno-oncology/marcin-kortylewski-lab", "Immuno-Oncology"),
    ("T cell Therapeutics Research Laboratory (TCTRL)", None, "https://www.cityofhope.org/research/car-t-cell-therapy", "Immuno-Oncology"),
    ("John Carpten Lab", "John Carpten", "https://www.cityofhope.org/research/beckman-research-institute/integrative-translational-sciences/john-carpten-lab", "Integrative Translational Sciences"),
    ("David W. Craig Lab", "David W. Craig", "https://www.cityofhope.org/research/beckman-research-institute/integrative-translational-sciences/david-craig-lab", "Integrative Translational Sciences"),
    ("Crystal Marconett Lab", "Crystal Marconett", "https://www.cityofhope.org/research/beckman-research-institute/integrative-translational-sciences/crystal-marconett-lab", "Integrative Translational Sciences"),
    ("Ajay Goel Lab", "Ajay Goel", "https://www.cityofhope.org/research/beckman-research-institute/molecular-diagnostics-and-experimental-therapeutics/molecular-diagnostics-research-labs/ajay-goel-lab", "Molecular Diagnostics and Experimental Therapeutics"),
    ("Lee Jones Lab", "Lee Jones", "https://www.cityofhope.org/research/beckman-research-institute/population-sciences/lee-jones-lab", "Population Sciences"),
    ("Betty Ferrell Lab", "Betty Ferrell", "https://www.cityofhope.org/research/beckman-research-institute/population-sciences/nursing-research-and-education/betty-ferrell-lab", "Population Sciences"),
    ("Nadia Carlesso Lab", "Nadia Carlesso", "https://www.cityofhope.org/research/beckman-research-institute/stem-cell-biology-and-regenerative-medicine/nadia-carlesso-lab", "Stem Cell Biology and Regenerative Medicine"),
    ("Jianjun Chen Lab", "Jianjun Chen", "https://www.cityofhope.org/research/beckman-research-institute/systems-biology/systems-biology-research-labs/jianjun-chen-xiaolan-deng-labs", "Systems Biology"),
    ("Vu Nguyen Ngo Lab", "Vu Nguyen Ngo", "https://www.cityofhope.org/research/beckman-research-institute/systems-biology/systems-biology-research-labs/vu-nguyen-ngo-lab", "Systems Biology"),
    ("Zhaohui Gu Lab", "Zhaohui Gu", "https://www.cityofhope.org/research/beckman-research-institute/systems-biology/zhaohui-gu-lab", "Systems Biology"),
    ("Zhijian Qian Lab", "Zhijian Qian", "https://www.cityofhope.org/research/beckman-research-institute/systems-biology/systems-biology-research-labs/zhijian-qian-lab", "Systems Biology"),
    ("Rui Su Lab", "Rui Su", "https://www.cityofhope.org/research/beckman-research-institute/systems-biology/systems-biology-research-labs/rui-su-lab", "Systems Biology"),
    ("Srividya Swaminathan Lab", "Srividya Swaminathan", "https://www.cityofhope.org/research/beckman-research-institute/systems-biology/systems-biology-research-labs/srividya-swaminathan-lab", "Systems Biology"),
    ("Ling Li Lab", "Ling Li", "https://www.cityofhope.org/research/beckman-research-institute/hematologic-malignancies-translational-science/ling-li-lab", "Hematologic Malignancies Translational Science"),
]

coh_source = {
    "id": "city-of-hope-beckman",
    "institution": "City of Hope",
    "unit": "Beckman Research Institute of City of Hope",
    "category": "research-institute",
    "city": "Duarte, CA",
    "checked_on": TODAY,
    "listing_urls": [
        "https://www.cityofhope.org/research/beckman-research-institute",
        "https://www.cityofhope.org/research/beckman-research-institute/cancer-biology-and-molecular-medicine",
        "https://www.cityofhope.org/research/beckman-research-institute/systems-biology",
        "https://www.cityofhope.org/research/beckman-research-institute/comparative-medicine",
        "https://www.cityofhope.org/research/beckman-research-institute/hematologic-malignancies-translational-science",
        "https://www.cityofhope.org/research/beckman-research-institute/immuno-oncology",
    ],
    "labs": [
        {
            "id": f"city-of-hope-beckman-{slugify(pi if pi else name)}",
            "kind": "research-lab",
            "lab_name": name,
            "pi_name": pi,
            "pi_title": None,
            "pi_email": None,
            "accepting_grad_students": None,
            "lab_website": url,
            "location": f"Duarte, CA ({dept})",
            "phone": None,
            "admin_name": None,
            "admin_email": None,
            "research_summary": f"Named research laboratory in the {dept} department at Beckman Research Institute of City of Hope.",
            "member_count": None,
            "member_breakdown": None,
            "members_page_url": None,
            "join_page_url": None,
            "join_notes": None,
            "profile_url": url,
            "notes": "Collected from official Beckman Research Institute department subpages (2026-12-30); /research/find-a-lab is Cloudflare-challenged and was not bypassed. Email and member_count null pending individual lab page verification.",
        }
        for (name, pi, url, dept) in COH_VERIFIED
    ],
    "non_lab_people": [],
}
(ROOT / "data" / "sources" / "city-of-hope-beckman.json").write_text(json.dumps(coh_source, indent=2) + "\n")
print(f"Wrote city-of-hope-beckman.json with {len(coh_source['labs'])} named labs.")

# 4. Update data/targets.csv for city-of-hope-beckman and ucla-dgsom-research
t_path = ROOT / "data" / "targets.csv"
with open(t_path, newline="", encoding="utf-8") as fh:
    reader = csv.DictReader(fh)
    fieldnames = reader.fieldnames
    rows = list(reader)

for r in rows:
    if r["id"] == "city-of-hope-beckman":
        r["status"] = "partial"
        r["notes"] = "25 verified named PI labs collected from Beckman Research Institute department subpages (2026-12-30); /research/find-a-lab and 2 dept pages hit Cloudflare challenge (not bypassed)."
    elif r["id"] == "ucla-dgsom-research":
        r["notes"] = "Checked 2026-12-30: medschool.ucla.edu/research has no unified lab directory (/labs and /research-areas return 404); labs are decentralized across basic-science and clinical departments listed at /about/departments/basic-science."

with open(t_path, "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=fieldnames)
    w.writeheader()
    w.writerows(rows)
print("Updated data/targets.csv.")

# 5. Update data/regions.csv: mark los-angeles as partial
r_path = ROOT / "data" / "regions.csv"
with open(r_path, newline="", encoding="utf-8") as fh:
    reader = csv.DictReader(fh)
    r_fields = reader.fieldnames
    r_rows = list(reader)

for r in r_rows:
    if r["region_id"] == "los-angeles":
        r["status"] = "partial"
        r["owner"] = "gronk"
        r["last_checked"] = TODAY
        r["next_action"] = "All reachable LA targets attempted (33 sources, 1,143 named labs, 34 verified small labs); remaining todo targets are blocked (Cloudflare/CloudFront/network) or lack unified directories; depth pass on newly discovered People/Join pages optional."

with open(r_path, "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=r_fields)
    w.writeheader()
    w.writerows(r_rows)
print("Updated data/regions.csv (los-angeles -> partial).")
