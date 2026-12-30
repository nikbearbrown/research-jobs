#!/usr/bin/env python3
"""Apply eye-verified current-only roster counts and contact fixes to Los Angeles source JSONs.

Every count here was verified directly against the cached official lab people page
on 2026-12-30, counting current members including the PI and excluding alumni.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

VERIFIED = {
    "ucla-cs": {
        "ucla-cs-jd-zamfirescu-pereira": {
            "member_count": 6,
            "member_breakdown": "1 PI listed on homepage (Eunice Jun; JD Zamfirescu-Pereira also co-PI on UCLA CS page), 3 PhD students, 1 MS student, 1 undergraduate",
            "members_page_url": "https://ucla-cdl.org/",
            "notes": "Verified current roster on https://ucla-cdl.org/ homepage on 2026-12-30 (6 current members; small lab)."
        },
        "ucla-cs-aditya-grover": {
            "member_count": 9,
            "member_breakdown": "1 PI, 6 PhD students, 2 MS/undergraduate students",
            "members_page_url": "https://aditya-grover.github.io/group/members",
            "notes": "Verified current roster on https://aditya-grover.github.io/group/members on 2026-12-30 (alumni excluded; small lab)."
        },
        "ucla-cs-guy-van-den-broeck": {
            "member_count": 11,
            "member_breakdown": "1 PI, 7 PhD students, 3 undergraduates",
            "members_page_url": "https://starai.cs.ucla.edu/members/",
            "notes": "Verified current roster on https://starai.cs.ucla.edu/members/ on 2026-12-30 (alumni excluded)."
        },
        "ucla-cs-bolei-zhou": {
            "member_count": 19,
            "member_breakdown": "1 PI, 1 postdoc, 9 PhD students, 8 MS/undergraduate students",
            "members_page_url": "https://vail-ucla.github.io/team/",
            "notes": "Verified current human roster on https://vail-ucla.github.io/team/ on 2026-12-30 (alumni and robot members excluded)."
        },
        "ucla-cs-omid-abari": {
            "pi_title": "Associate Professor",
            "location": "ENG VI - Room 497B",
            "pi_email": "omid@cs.ucla.edu"
        },
        "ucla-cs-sam-kumar": {
            "pi_title": "Assistant Professor",
            "location": "496B Engineering VI",
            "pi_email": "samkumar@cs.ucla.edu"
        },
        "ucla-cs-nanyun-peng": {
            "pi_email": "npeng@isi.edu",
            "accepting_grad_students": True
        },
        "ucla-cs-yuan-tian": {
            "pi_title": "Associate Professor"
        }
    },
    "caltech-cms": {
        "caltech-cms-yisong-yue": {
            "member_count": 16,
            "member_breakdown": "1 PI, 2 postdocs, 12 PhD students, 1 research associate",
            "members_page_url": "http://www.yisongyue.com/group",
            "notes": "Verified current roster on http://www.yisongyue.com/group on 2026-12-30 (alumni excluded)."
        },
        "caltech-cms-pietro-perona": {
            "member_count": 11,
            "member_breakdown": "1 PI, 1 postdoc, 7 PhD students, 1 ML engineer, 1 group administrator",
            "admin_name": "Caroline Murphy",
            "members_page_url": "http://www.vision.caltech.edu/team",
            "notes": "Verified current roster on http://www.vision.caltech.edu/team on 2026-12-30 (alumni excluded)."
        }
    },
    "caltech-bbe": {
        "caltech-bbe-bruce-a-hay": {
            "member_count": 8,
            "member_breakdown": "1 PI, 1 postdoc, 1 visiting postdoc, 1 grad student/lab manager, 1 research technician, 2 research staff, 1 undergraduate",
            "members_page_url": "http://www.haylab.caltech.edu/people/",
            "notes": "Verified current roster on http://www.haylab.caltech.edu/people/ on 2026-12-30 (small lab)."
        },
        "caltech-bbe-trevor-m-nolan": {
            "member_count": 12,
            "member_breakdown": "1 PI, 5 postdocs, 1 research scientist, 1 visiting scientist, 2 graduate students, 1 administrative assistant, 1 undergraduate",
            "admin_name": "Ryan Hurley",
            "members_page_url": "http://www.trevornolan.science/team",
            "notes": "Verified current roster on http://www.trevornolan.science/team on 2026-12-30."
        },
        "caltech-bbe-morteza-gharib": {
            "pi_email": "mgharib@caltech.edu",
            "phone": "626-395-4453"
        },
        "caltech-bbe-joseph-parker": {
            "pi_email": "joep@caltech.edu"
        },
        "caltech-bbe-shinsuke-shin-shimojo": {
            "pi_email": "sshimojo@caltech.edu"
        },
        "caltech-bbe-kaihang-wang": {
            "admin_name": "Natalia Huezo",
            "admin_email": "nhuezo@caltech.edu"
        }
    }
}


def main():
    for src_id, updates in VERIFIED.items():
        p = ROOT / "data" / "sources" / f"{src_id}.json"
        data = json.loads(p.read_text())
        applied = 0
        for lab in data["labs"]:
            if lab["id"] in updates:
                lab.update(updates[lab["id"]])
                applied += 1
        p.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
        print(f"{src_id}: applied {applied} verified updates")


if __name__ == "__main__":
    main()
