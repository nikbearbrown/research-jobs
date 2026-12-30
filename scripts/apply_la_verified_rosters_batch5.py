#!/usr/bin/env python3
"""Apply 19 eye-verified current-only lab rosters (excluding alumni) to Los Angeles source JSONs (Batch 5).
Every count below was manually verified by inspecting the cached official lab team/people page on 2026-12-30.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = ROOT / "data" / "sources"
CHECKED = "2026-12-30"

UPDATES = {
    "hmri-pasadena": {
        "hmri-cardiovascular-research-laboratory": {
            "member_count": 3,
            "member_breakdown": "1 PI (Robert A. Kloner), 1 Research Assistant Professor (Juan Carreno), 1 Postdoctoral Fellow (Rashid Alavi)",
            "notes_add": f"Current-only roster eye-verified on {CHECKED} from official HMRI Team page (3 members; small lab).",
        },
        "hmri-cardiovascular-signaling-laboratory": {
            "member_count": 4,
            "member_breakdown": "1 PI (Nicole H. Purcell), 1 Instructor (Khaja Shameem Mohammed Abdul), 1 Research Technician (George Retana), 1 Education Assistant (Richard Tirado)",
            "notes_add": f"Current-only roster eye-verified on {CHECKED} from official HMRI Team page (4 members; small lab).",
        },
    },
    "usc-cs": {
        "usc-cs-ramesh-govindan": {
            "member_count": 16,
            "member_breakdown": "4 Faculty (Ramesh Govindan, Barath Raghavan, Seo Jin Park, Harsha V. Madhyastha), 12 PhD students; alumni excluded",
            "notes_add": f"Current-only roster eye-verified on {CHECKED} from NSL People page (16 members; alumni excluded).",
        },
        "usc-cs-oded-stein": {
            "member_count": 6,
            "member_breakdown": "1 PI (Oded Stein), 4 PhD students (Letao Chen, David Cha, Pranav Jain, Dylan Rowe), 1 Undergraduate researcher (Alice Wei)",
            "notes_add": f"Current-only roster eye-verified on {CHECKED} from lab People page (6 current members marked 'Now'; small lab).",
        },
        "usc-cs-daniel-seita": {
            "member_count": 26,
            "member_breakdown": "1 PI (Daniel Seita), 8 PhD students, 12 MS students, 4 Undergraduates, 1 Visitor; alumni excluded",
            "notes_add": f"Current-only roster eye-verified on {CHECKED} from SLURM Lab People page (26 current members; alumni excluded).",
        },
        "usc-cs-david-traum": {
            "member_count": 8,
            "member_breakdown": "4 Leaders/Faculty (David Traum, Kallirroi Georgila, Ron Artstein, Anton Leuski), 2 Staff (Alesia Gainer, Carla Gordon), 2 Graduate students (Sheryl Mathew, Tianyi Zhang)",
            "notes_add": f"Current-only roster eye-verified on {CHECKED} from Dialogue Group People page (8 members; small lab).",
        },
        "usc-cs-swabha-swayamdipta": {
            "member_count": 16,
            "member_breakdown": "1 PI (Swabha Swayamdipta), 6 PhD students, 4 MS students, 5 Undergraduates; former postdoc and alumni excluded",
            "notes_add": f"Current-only roster eye-verified on {CHECKED} from Dill Lab People page (16 current members; alumni excluded).",
        },
    },
    "caltech-bbe": {
        "caltech-bbe-zhen-chen": {
            "member_count": 9,
            "member_breakdown": "1 PI (Zhen Chen), 2 Postdocs (Julian Braxton, Qing Tang), 1 Staff Scientist (Xiang Feng), 3 Graduate students (Jeff Qu, Cory Acreman, Dong Kyu Chung), 1 Research Technician (Sunny Bhagat), 1 Admin (Ryan Hurley)",
            "notes_add": f"Current-only roster eye-verified on {CHECKED} from zhenchenlab.caltech.edu/team (9 members; small lab).",
        },
        "caltech-bbe-mitchell-guttman": {
            "member_count": 13,
            "member_breakdown": "1 PI (Mitchell Guttman), 2 Postdocs (Guoming Gao, Mingkun Wu), 8 Graduate students, 2 Senior Research Scientists (Amy Chow, Mario R. Blanco); alumni excluded",
            "notes_add": f"Current-only roster eye-verified on {CHECKED} from guttmanlab.caltech.edu/ourteam/ (13 current members; alumni excluded).",
        },
    },
    "caltech-cms": {
        "caltech-cms-babak-hassibi": {
            "member_count": 10,
            "member_breakdown": "1 PI (Babak Hassibi), 1 Admin (Shirley Slattery), 8 Graduate students; alumni excluded",
            "notes_add": f"Current-only roster eye-verified on {CHECKED} from Hassibi Group People page (10 current members; small lab).",
        },
        "caltech-cms-joel-a-tropp": {
            "member_count": 2,
            "member_breakdown": "1 PI (Joel A. Tropp), 1 PhD student (Chris Camaño); alumni excluded",
            "accepting_grad_students": False,
            "notes_add": f"Current-only roster eye-verified on {CHECKED} from Tropp Group page (2 current members; small lab; explicitly states no funding for AY 2026/2027).",
        },
    },
    "ucla-cs": {
        "ucla-cs-leonard-kleinrock": {
            "member_count": 10,
            "member_breakdown": "6 Leadership/Faculty (Leonard Kleinrock, Yehuda Afek, Steve Crocker, Songwu Lu, Rafail Ostrovsky, Vassilis Zikas), 4 Students (Rustem Can Aygun, Aditya Nagachandra, Chloe Tsai, Jason Huan)",
            "notes_add": f"Current-only roster eye-verified on {CHECKED} from Connection Lab People page (10 members; small lab).",
        },
    },
    "usc-bme": {
        "usc-bme-david-z-d-argenio": {
            "member_count": 6,
            "member_breakdown": "2 Co-Directors (David Z. D'Argenio, Vasilis Z. Marmarelis), 2 Co-Investigators (Michael C.K. Khoo, Theodore W. Berger), 1 Admin Coordinator (Marcos Briano), 1 Technical Assistant (Fardad Youmtobian)",
            "notes_add": f"Current-only roster eye-verified on {CHECKED} from BMSR People page (6 members; small lab).",
        },
        "usc-bme-michael-c-k-khoo": {
            "member_count": 5,
            "member_breakdown": "1 PI (Michael C.K. Khoo), 3 PhD candidates (Mingjing Chen, Nai-yun Tung, Winston H. Tran), 1 Project Specialist (Shane Toma); alumni excluded",
            "notes_add": f"Current-only roster eye-verified on {CHECKED} from CRSL K-Lab People page (5 current members; small lab).",
        },
        "usc-bme-yaoheng-yang": {
            "member_count": 9,
            "member_breakdown": "1 PI (Yaoheng Yang), 2 Postdocs/Research Scientists (Yun Ling, Jack Fredrickson), 2 Graduate students (Zikai Wang, Xiaoyang Yu), 4 Undergrad/MS students (Florence Lin, Harry Niu, Yamato Irie, Senhao Li); alumni excluded",
            "notes_add": f"Current-only roster eye-verified on {CHECKED} from Yang Bioacoustic Lab People page (9 current members; small lab).",
        },
        "usc-bme-francisco-valero-cuevas": {
            "member_count": 11,
            "member_breakdown": "1 PI (Francisco Valero-Cuevas), 5 PhD students, 5 current Lab Members; doctoral/postdoc/internship alumni excluded",
            "notes_add": f"Current-only roster eye-verified on {CHECKED} from Valero Lab People page (11 current members; alumni excluded).",
        },
        "usc-bme-keyue-shen": {
            "member_count": 15,
            "member_breakdown": "1 PI (Keyue Shen), 2 Postdocs, 5 PhD students, 1 MS student, 6 Undergraduates; alumni excluded",
            "notes_add": f"Current-only roster eye-verified on {CHECKED} from Shen Lab People page (15 current members; alumni excluded).",
        },
        "usc-bme-megan-mccain": {
            "member_count": 28,
            "member_breakdown": "1 PI (Megan McCain), 3 Postdocs, 9 Graduate students, 1 Lab Technician, 14 Undergraduates; alumni excluded",
            "notes_add": f"Current-only roster eye-verified on {CHECKED} from McCain Lab People page (28 current members; alumni excluded).",
        },
    },
    "usc-isi": {
        "usc-isi-science-automation-technologies-scitech": {
            "pi_name": "Ewa Deelman",
            "pi_title": "Research Professor, Research Director",
            "member_count": 7,
            "member_breakdown": "1 Director/PI (Ewa Deelman), 2 Senior Computer Scientists (Karan Vahi, Mats Rynge), 1 Lead Research Engineer (Rajiv Mayani), 1 Program Admin (Nicole Virdone), 1 Postdoc (Hamza Safri), 1 Project Specialist (Peter Zamar)",
            "notes_add": f"Current-only roster eye-verified on {CHECKED} from scitech.group/people (7 current members; small lab).",
        },
        "usc-isi-secure-and-robust-electronics-center-sure": {
            "pi_name": "Matthew French",
            "pi_title": "Director, SURE",
            "notes_add": f"Director verified on {CHECKED} from SURE Principals page; member_count remains null (principals-only page).",
        },
    },
    "caltech-pma": {
        "caltech-pma-rob-b-phillips": {
            "member_count": 9,
            "member_breakdown": "1 PI (Rob Phillips), 1 Admin (Melanie Tiangco), 1 Staff Scientist (Heun Jin Lee), 1 Postdoc (Mohammadamin Tajik), 5 Graduate students (Doran Sekaran, Kian Faizi, Minakshi Ashok, Rosalind Pan, Sara Mahdavi); alumni excluded",
            "notes_add": f"Current-only roster eye-verified on {CHECKED} from rpgroup.caltech.edu/people (9 current members; small lab).",
        },
    },
}

applied = 0
for sid, labs_map in UPDATES.items():
    p = SRC_DIR / f"{sid}.json"
    d = json.loads(p.read_text())
    for lab in d["labs"]:
        lid = lab["id"]
        if lid not in labs_map:
            continue
        upd = labs_map[lid]
        for k in ("member_count", "member_breakdown", "accepting_grad_students", "pi_name", "pi_title"):
            if k in upd:
                lab[k] = upd[k]
        if "notes_add" in upd and upd["notes_add"] not in (lab.get("notes") or ""):
            lab["notes"] = ((lab.get("notes") or "").rstrip() + " " + upd["notes_add"]).strip()
        applied += 1
    p.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n")

print(f"Applied {applied} eye-verified updates across {len(UPDATES)} source files.")
