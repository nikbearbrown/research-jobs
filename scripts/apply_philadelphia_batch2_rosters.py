#!/usr/bin/env python3
"""Apply eye-verified current-only rosters and admin contacts for Philadelphia Batch 2 (Fox Chase + UPenn Perelman)."""
import json
from pathlib import Path

ROOT = Path("/workspace/research-jobs")
SOURCES = ROOT / "data" / "sources"

# (member_count_incl_pi, member_breakdown, admin_name_or_None)
UPDATES = {
    "fox-chase-cancer": {
        "fox-chase-cancer-philip-abbosh": (4, "1 PI, 2 postdocs, 1 scientific technician", None),
        "fox-chase-cancer-sanjeevani-arora": (None, None, "Celeste M. Braxton"),
        "fox-chase-cancer-igor-astsaturov": (4, "1 PI, 1 postdoc, 1 grad student, 1 scientific technician", None),
        "fox-chase-cancer-siddharth-balachandran": (8, "1 PI, 4 postdocs/trainees, 2 grad students, 1 research associate", None),
        "fox-chase-cancer-kerry-s-campbell": (3, "1 PI, 1 postdoc, 1 scientific technician", None),
        "fox-chase-cancer-israel-ca-adas": (4, "1 PI, 2 postdocs, 1 senior scientific associate", None),
        "fox-chase-cancer-qing-chen": (5, "1 PI, 1 research assistant professor, 2 research specialists, 1 PhD candidate", None),
        "fox-chase-cancer-mary-b-daly": (10, "1 PI, 1 clinical chair, 5 genetic counselors, 1 project manager, 1 research assistant", None),
        "fox-chase-cancer-roland-l-dunbrack-jr": (6, "1 PI, 2 research assistant professors, 1 facility manager, 2 grad students", None),
        "fox-chase-cancer-james-s-duncan": (5, "1 PI, 3 postdocs, 1 research associate", None),
        "fox-chase-cancer-mitchell-e-fane": (5, "1 PI, 1 postdoc, 2 grad students, 1 scientific technician", None),
        "fox-chase-cancer-carolyn-y-fang": (7, "1 PI, 1 project manager, 2 health educators, 2 research assistants, 1 admin assistant", "Margaret Brown"),
        "fox-chase-cancer-linda-fleisher": (7, "1 PI, 2 postdocs, 1 health educator, 1 data manager, 1 project manager, 1 intern", None),
        "fox-chase-cancer-joan-font-burgada": (5, "1 PI, 2 postdocs, 1 MD/PhD student, 1 technical staff", None),
        "fox-chase-cancer-lorenzo-galluzzi": (8, "1 PI, 2 postdocs, 1 research associate, 2 grad students, 2 research staff/specialists (excluding lab mascot; 1 admin assistant)", "Darlene Curran"),
        "fox-chase-cancer-neil-johnson": (10, "1 PI, 2 postdocs, 1 research associate, 2 grad students, 3 technical staff, 1 admin assistant", "Darlene Curran"),
        "fox-chase-cancer-dietmar-j-kappes": (6, "1 PI, 1 research assistant professor, 2 postdocs, 1 facility manager, 1 scientific technician", None),
        "fox-chase-cancer-vladimir-kolenko": (2, "1 PI, 1 scientific technician", None),
        "fox-chase-cancer-warren-d-kruger": (5, "1 PI, 1 assistant research professor, 2 senior research associates, 1 senior technical specialist", None),
        "fox-chase-cancer-hayan-lee": (4, "1 PI, 3 research assistants", None),
        "fox-chase-cancer-shannon-lynch": (7, "1 PI, 3 research study assistants, 1 lab manager, 1 data analyst, 1 admin assistant", "Margaret Brown"),
        "fox-chase-cancer-chang-ming-charlie-ma": (26, "1 PI + 25 medical physics faculty and residents", None),
        "fox-chase-cancer-petr-makhov": (2, "1 PI, 1 scientific technician", None),
        "fox-chase-cancer-alana-m-o-reilly": (8, "1 PI, 3 postdocs, 4 undergraduate/volunteer trainees", None),
        "fox-chase-cancer-jennifer-barsky-reese": (5, "1 PI, 1 lab manager, 1 research study assistant, 1 postdoc, 1 admin assistant", "Margaret Brown"),
        "fox-chase-cancer-lori-rink": (5, "1 PI, 3 grad students, 1 scientific technician", None),
        "fox-chase-cancer-eric-a-ross": (7, "1 PI, 1 biostatistician, 1 manager, 4 software/programmer analysts", None),
        "fox-chase-cancer-christoph-seeger": (3, "1 PI, 1 research associate, 1 technical specialist", None),
        "fox-chase-cancer-anna-marie-skalka": (6, "1 PI, 2 research professors, 1 scientific assistant, 1 postdoc, 1 summer trainee", None),
        "fox-chase-cancer-erin-k-tagai": (2, "1 PI, 1 research study assistant", None),
        "fox-chase-cancer-joseph-r-testa": (10, "1 PI, 9 unique current lab staff (duplicate entry deduped)", None),
        "fox-chase-cancer-pedro-torres-ayuso": (5, "1 PI, 1 postdoc, 2 grad students, 1 undergrad", None),
        "fox-chase-cancer-y-lynn-wang": (5, "1 PI, 1 research assistant professor, 1 postdoc (duplicate deduped), 1 science tech, 1 visiting student", None),
        "fox-chase-cancer-zeng-jie-yang": (10, "1 PI, 1 assistant research professor, 1 senior research associate, 3 postdocs, 2 grad students, 1 scitech, 1 volunteer", None),
        "fox-chase-cancer-yibin-yang": (5, "1 PI, 3 postdocs, 1 scientific technician", None),
    },
    "upenn-genetics": {
        "upenn-genetics-douglas-j-epstein": (6, "1 PI, 1 lab manager/research specialist, 2 postdocs, 1 grad student, 1 visiting scholar (alumni excluded)", None),
        "upenn-genetics-molly-a-hall": (3, "1 PI, 2 lab staff (former members excluded)", None),
        "upenn-genetics-eric-f-joyce": (9, "1 PI, 1 staff scientist, 2 postdocs, 4 PhD students, 1 undergrad (alumni excluded)", None),
        "upenn-genetics-yana-g-kamberov": (6, "1 PI, 1 research specialist, 2 postdocs, 2 PhD candidates (alumni excluded)", None),
        "upenn-genetics-erica-korb": (11, "1 PI, 2 research staff, 4 postdocs, 4 grad students (alumni excluded)", None),
        "upenn-genetics-qin-li": (6, "1 PI, 1 research associate, 3 postdocs, 1 PhD student (alumni excluded)", None),
        "upenn-genetics-ophir-shalem": (10, "1 PI, 1 staff scientist/lab manager, 2 postdocs, 6 grad students (alumni excluded)", None),
        "upenn-genetics-hao-wu": (9, "1 PI, 1 research assoc prof, 4 research specialists/staff, 1 postdoc, 1 grad student, 1 visiting undergrad (alumni excluded)", None),
        "upenn-genetics-mitchell-a-lazar": (12, "1 PI, 1 lab manager, 1 executive assistant, 7 postdocs, 2 research specialists", "Vesselina Panteva"),
        "upenn-genetics-benjamin-franklin-voight": (8, "1 PI, 1 bioinformatician, 3 postdocs, 2 PhD students, 1 undergrad (alumni excluded)", None),
    },
    "upenn-biochemistry-biophysics": {
        "upenn-biochemistry-biophysics-kristen-w-lynch": (7, "1 PI, 6 current lab members (alumni excluded)", None),
    },
}

applied_counts = 0
applied_admins = 0
for sid, mapping in UPDATES.items():
    p = SOURCES / f"{sid}.json"
    data = json.loads(p.read_text())
    for lab in data["labs"]:
        if lab["id"] in mapping:
            mc, mb, adm = mapping[lab["id"]]
            if mc is not None:
                lab["member_count"] = mc
                lab["member_breakdown"] = mb
                applied_counts += 1
            if adm is not None:
                lab["admin_name"] = adm
                applied_admins += 1
    p.write_text(json.dumps(data, indent=2) + "\n")

print(f"Applied {applied_counts} eye-verified rosters and {applied_admins} admin contacts")
