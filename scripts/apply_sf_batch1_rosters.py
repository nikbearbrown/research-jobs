#!/usr/bin/env python3
"""Apply 35 eye-verified current-only lab rosters to SF Bay Area batch-1 sources
and update data/regions.csv + data/targets.csv national-lab notes."""
import csv
import json
from pathlib import Path

ROOT = Path("/workspace/research-jobs")

# Eye-verified current-only rosters (PI included, alumni/former members excluded)
UPDATES = {
    "stanford-bioengineering": {
        "stanford-bioengineering-markus-covert": {
            "member_count": 14,
            "member_breakdown": "1 PI, 1 postdoc, 7 PhD students, 1 undergraduate, 3 research/lab staff, 1 admin",
            "admin_name": "Kimberly Chin",
        },
        "stanford-bioengineering-jennifer-r-cochran": {
            "member_count": 13,
            "member_breakdown": "1 PI, 2 scientists, 9 graduate students, 1 undergraduate",
        },
        "stanford-bioengineering-michael-lin": {
            "member_count": 9,
            "member_breakdown": "1 PI, 4 postdocs, 3 graduate students, 1 research assistant",
        },
        "stanford-bioengineering-annelise-e-barron": {
            "member_count": 14,
            "member_breakdown": "1 PI, 4 staff scientists, 1 postdoc, 1 research engineer, 2 research professionals, 4 research assistants, 1 research intern",
        },
        "stanford-bioengineering-jan-liphardt": {
            "member_count": 8,
            "member_breakdown": "1 PI, 1 postdoc, 3 graduate students, 2 research associates, 1 lab administrator",
            "pi_email": "jan.liphardt@stanford.edu",
            "admin_name": "Lauren Miller",
            "admin_email": "lamiller@stanford.edu",
        },
        "stanford-bioengineering-james-swartz": {
            "member_count": 4,
            "member_breakdown": "1 PI, 1 postdoc, 2 life science research professionals",
        },
        "stanford-bioengineering-hawa-racine-thiam": {
            "member_count": 13,
            "member_breakdown": "1 PI, 4 postdocs, 7 PhD students, 1 admin",
            "pi_email": "hrthiam@stanford.edu",
            "admin_name": "Brandon Seale",
            "admin_email": "bseale@stanford.edu",
        },
    },
    "berkeley-eecs": {
        "berkeley-eecs-agile-robotics-and-perception-lab-arpl": {
            "pi_name": "Giuseppe Loianno",
            "member_count": 13,
            "member_breakdown": "1 PI, 1 postdoc, 9 PhD students, 1 research engineer, 1 undergraduate",
        },
        "berkeley-eecs-berkeley-laboratory-for-usable-and-experimental-securit": {
            "pi_name": "Serge Egelman",
            "member_count": 5,
            "member_breakdown": "1 PI/director, 3 current members, 1 visiting researcher",
        },
    },
    "ucsf-biochemistry-biophysics": {
        "ucsf-biochemistry-biophysics-liz-blackburn": {
            "member_count": 4,
            "member_breakdown": "1 PI, 1 research biochemist, 1 specialist, 1 staff research associate",
        },
        "ucsf-biochemistry-biophysics-david-booth": {
            "member_count": 7,
            "member_breakdown": "1 PI, 2 postdocs, 3 graduate students, 1 lab manager",
        },
        "ucsf-biochemistry-biophysics-grae-davis": {
            "member_count": 13,
            "member_breakdown": "1 PI, 4 postdocs, 6 graduate/MSTP students, 2 specialists",
        },
        "ucsf-biochemistry-biophysics-alan-frankel": {
            "member_count": 6,
            "member_breakdown": "1 PI, 1 graduate student, 2 visiting scientists, 1 lab assistant, 1 admin",
            "admin_name": "Michelle Kwong",
        },
        "ucsf-biochemistry-biophysics-alina-guna": {
            "member_count": 5,
            "member_breakdown": "1 PI, 1 PhD student, 2 junior specialists, 1 lab manager",
        },
        "ucsf-biochemistry-biophysics-martin-kampmann": {
            "member_count": 18,
            "member_breakdown": "1 PI, 1 adjunct faculty, 5 postdocs, 3 graduate students, 4 postbacs, 1 lab manager, 1 faculty assistant, 1 lab assistant, 1 intern",
            "admin_name": "Nicole Taylor",
        },
        "ucsf-biochemistry-biophysics-hanna-martens": {
            "member_count": 5,
            "member_breakdown": "1 PI, 1 postdoc, 2 junior specialists, 1 research admin",
            "admin_name": "KaiShan Li",
        },
        "ucsf-biochemistry-biophysics-geeta-narlikar": {
            "member_count": 9,
            "member_breakdown": "1 PI, 2 postdocs, 4 graduate students, 1 lab manager, 1 executive assistant",
            "admin_name": "Stephanie Sia",
        },
        "ucsf-biochemistry-biophysics-mark-pownall": {
            "member_count": 3,
            "member_breakdown": "1 PI, 1 PhD student, 1 assistant specialist",
        },
        "ucsf-biochemistry-biophysics-jeremy-reiter": {
            "member_count": 15,
            "member_breakdown": "1 PI, 14 lab members",
        },
    },
    "ucsf-microbiology-immunology": {
        "ucsf-microbiology-immunology-anita-sil": {
            "member_count": 12,
            "member_breakdown": "1 PI, 11 lab members",
        },
        "ucsf-microbiology-immunology-jason-cyster": {
            "member_count": 17,
            "member_breakdown": "1 PI, 7 postdocs, 5 graduate students, 2 specialists, 2 staff research associates",
        },
        "ucsf-microbiology-immunology-sandy-johnson": {
            "member_count": 7,
            "member_breakdown": "1 PI, 3 postdocs, 1 staff scientist, 1 lab specialist, 1 lab assistant",
        },
        "ucsf-microbiology-immunology-shaeri-mukherjee": {
            "member_count": 7,
            "member_breakdown": "1 PI, 4 postdocs, 1 PhD student, 1 junior specialist",
        },
        "ucsf-microbiology-immunology-oscar-aguilar": {
            "member_count": 10,
            "member_breakdown": "1 PI, 2 postdocs, 2 PhD students, 1 research associate, 1 research technologist, 2 junior specialists, 1 staff research associate",
        },
        "ucsf-microbiology-immunology-bassem-al-sady": {
            "member_count": 6,
            "member_breakdown": "1 PI, 2 postdocs, 2 graduate students, 1 undergraduate",
        },
        "ucsf-microbiology-immunology-raul-andino-pavlovsky": {
            "member_count": 14,
            "member_breakdown": "1 PI, 1 assistant adjunct professor, 6 postdocs, 2 research scientists, 1 junior specialist, 3 research associates",
        },
        "ucsf-microbiology-immunology-mark-ansel": {
            "member_count": 8,
            "member_breakdown": "1 PI, 2 postdocs/fellows, 2 graduate/DDS students, 2 junior specialists/scholars, 1 visiting scientist",
        },
        "ucsf-microbiology-immunology-james-chen": {
            "member_count": 8,
            "member_breakdown": "1 PI, 1 postdoc, 3 graduate/MSTP students, 1 staff research associate, 1 lab assistant, 1 intern",
        },
        "ucsf-microbiology-immunology-michael-mcmanus": {
            "member_count": 9,
            "member_breakdown": "1 PI, 4 postdocs, 2 graduate students, 2 specialist scientists",
        },
        "ucsf-microbiology-immunology-suzanne-noble": {
            "member_count": 5,
            "member_breakdown": "1 PI, 1 postdoc, 1 specialist, 1 staff research associate, 1 visiting scholar",
        },
        "ucsf-microbiology-immunology-karin-pelka": {
            "member_count": 8,
            "member_breakdown": "1 PI, 4 postdocs, 1 graduate student, 1 research associate, 1 admin",
            "admin_name": "Getiara Zaidi",
        },
        "ucsf-microbiology-immunology-angela-phillips": {
            "member_count": 9,
            "member_breakdown": "1 PI, 3 postdocs/fellows, 5 graduate students",
        },
        "ucsf-microbiology-immunology-sukrit-silas": {
            "member_count": 6,
            "member_breakdown": "1 PI, 2 postdocs, 1 staff research scientist, 2 research associates",
        },
        "ucsf-microbiology-immunology-joanne-engel": {
            "member_count": 9,
            "member_breakdown": "1 PI, 5 postdocs/scientists, 3 graduate students",
        },
        "ucsf-microbiology-immunology-richard-locksley": {
            "member_count": 11,
            "member_breakdown": "1 PI, 3 faculty, 2 postdocs, 2 specialists, 1 research technician, 1 lab assistant, 1 admin",
            "admin_name": "Goni Kim",
        },
    },
}

applied = 0
for sid, map_labs in UPDATES.items():
    p = ROOT / "data" / "sources" / f"{sid}.json"
    data = json.loads(p.read_text())
    for lab in data.get("labs", []):
        if lab["id"] in map_labs:
            upd = map_labs[lab["id"]]
            for k, v in upd.items():
                if v is not None and (k in ("member_count", "member_breakdown") or not lab.get(k)):
                    lab[k] = v
            notes = lab.get("notes") or ""
            if "current-only roster eye-verified" not in notes:
                lab["notes"] = (notes + " Current-only roster eye-verified on 2026-12-30 (PI included, alumni excluded).").strip()
            applied += 1
    p.write_text(json.dumps(data, indent=2) + "\n")
print(f"Applied {applied} eye-verified current-only rosters across 4 batch-1 sources.")

# Update national lab target notes in data/targets.csv (probed 2026-12-30: broad divisions/facilities, not PI-led lab directories)
t_path = ROOT / "data" / "targets.csv"
with open(t_path, newline="", encoding="utf-8") as fh:
    reader = csv.DictReader(fh)
    fields = reader.fieldnames
    rows = list(reader)

nl_notes = {
    "lbnl-computing-sciences": "Probed 2026-12-30: /about/people/ is 404; /about/divisions-facilities/ lists broad DOE divisions/facilities rather than PI-led labs; check individual group pages in next pass.",
    "lbnl-biosciences": "Probed 2026-12-30: /divisions/ is 404; homepage lists broad biosciences divisions/program groups rather than PI-led lab pages.",
    "slac-research": "Probed 2026-12-30: /research and /about/our-people/meet-our-teams list broad DOE directorates/facilities rather than PI-led academic labs.",
    "llnl-research": "Probed 2026-12-30: /science-technology lists broad directorates/programs rather than PI-led academic labs.",
    "nasa-ames": "Probed 2026-12-30: /ames/research/ is 404; /ames/ lists mission directorates rather than PI-led academic labs.",
}
for r in rows:
    if r["id"] in nl_notes:
        r["notes"] = nl_notes[r["id"]]

with open(t_path, "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n")
    w.writeheader()
    w.writerows(rows)

# Update data/regions.csv for sf-bay-area
r_path = ROOT / "data" / "regions.csv"
with open(r_path, newline="", encoding="utf-8") as fh:
    reader = csv.DictReader(fh)
    rfields = reader.fieldnames
    rrows = list(reader)

for r in rrows:
    if r["region_id"] == "sf-bay-area":
        r["last_checked"] = "2026-12-30"
        r["next_action"] = "PR #6 (gronk/sf-bay-area-batch1): 625 verified labs across 21 sources (36 small, 58 known size); next pass: discover People/Join pages + eye-verify batch-2 rosters, remaining physics/statistics/regional targets, and LBNL/SLAC group pages."

with open(r_path, "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=rfields, lineterminator="\n")
    w.writeheader()
    w.writerows(rrows)
print("Updated data/targets.csv and data/regions.csv.")
