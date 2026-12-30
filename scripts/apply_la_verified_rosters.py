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
        "ucla-cs-quanquan-gu": {
            "member_count": 12,
            "member_breakdown": "1 PI, 9 graduate students, 1 undergraduate, 1 high-school student",
            "members_page_url": "https://www.uclaml.org/people.html",
            "notes": "Verified current roster on https://www.uclaml.org/people.html on 2026-12-30 (alumni excluded)."
        },
        "ucla-cs-ramin-ramezani": {
            "member_count": 13,
            "member_breakdown": "7 center directors/leadership (incl. Technology Director Ramin Ramezani), 1 senior data scientist, 5 graduate students",
            "members_page_url": "https://smarthealth.ucla.edu/people/",
            "notes": "Verified current Center for SMART Health roster on https://smarthealth.ucla.edu/people/ on 2026-12-30."
        },
        "ucla-cs-yuzhe-yang": {
            "member_count": 16,
            "member_breakdown": "1 PI, 5 PhD students, 5 MS/undergraduate students, 5 affiliated scholars/research interns",
            "members_page_url": "https://yang-ai-lab.github.io/team.html",
            "notes": "Verified current roster on https://yang-ai-lab.github.io/team.html on 2026-12-30 (alumni excluded)."
        },
        "ucla-cs-tony-nowatzki": {
            "member_count": 5,
            "member_breakdown": "1 PI, 4 current PhD students marked '-present' (2 graduated PhDs listed above alumni excluded)",
            "members_page_url": "https://polyarch.cs.ucla.edu/04-people/",
            "notes": "Verified current roster on https://polyarch.cs.ucla.edu/04-people/ on 2026-12-30 (excluded 2017-2022 and 2017-2023 graduated PhDs; small lab)."
        },
        "ucla-cs-yuchen-cui": {
            "member_count": 18,
            "member_breakdown": "1 PI, 5 PhD students, 12 undergraduate students",
            "members_page_url": "https://ucla-robot-intelligence-lab.github.io/people.html",
            "notes": "Verified current roster on https://ucla-robot-intelligence-lab.github.io/people.html on 2026-12-30 (alumni excluded)."
        },
        "ucla-cs-yuan-tian": {
            "pi_title": "Associate Professor",
            "member_count": 9,
            "member_breakdown": "1 PI, 1 postdoc, 7 PhD students (past 2024-2025 research interns excluded)",
            "members_page_url": "https://ucla-sec-lab.netlify.app/people",
            "notes": "Verified current core roster on https://ucla-sec-lab.netlify.app/people on 2026-12-30 (small lab; past 2024-2025 interns excluded)."
        },
        "ucla-cs-stefano-soatto": {
            "member_count": 4,
            "member_breakdown": "1 PI/Director, 3 PhD students/candidates",
            "members_page_url": "http://vision.ucla.edu/people.html",
            "notes": "Verified current roster on http://vision.ucla.edu/people.html on 2026-12-30 (alumni excluded; small lab)."
        },
        "ucla-cs-songwu-lu": {
            "member_count": 3,
            "member_breakdown": "1 PI, 2 current PhD students",
            "members_page_url": "http://metro.cs.ucla.edu/people.html",
            "notes": "Verified current roster on http://metro.cs.ucla.edu/people.html on 2026-12-30 (alumni excluded; small lab)."
        },
        "ucla-cs-mani-srivastava": {
            "members_page_url": None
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
        },
        "caltech-cms-aaron-ames": {
            "member_count": 21,
            "member_breakdown": "1 PI, 8 postdocs, 12 PhD students",
            "members_page_url": "http://www.bipedalrobotics.com/people.html",
            "notes": "Verified current AMBER Lab roster on http://www.bipedalrobotics.com/people.html on 2026-12-30 (alumni excluded)."
        },
        "caltech-cms-steven-low": {
            "member_count": 7,
            "member_breakdown": "1 PI, 4 graduate students, 1 visiting student, 1 administrative assistant (faculty collaborators and alumni excluded)",
            "admin_name": "Christine Ortega",
            "members_page_url": "http://netlab.caltech.edu/people/",
            "notes": "Verified current Netlab roster on http://netlab.caltech.edu/people/ on 2026-12-30 (small lab)."
        },
        "caltech-cms-lior-pachter": {
            "member_count": 5,
            "member_breakdown": "1 PI, 1 lab manager, 3 graduate students (past visitors and graduated students excluded)",
            "admin_name": "Charlene Kim",
            "members_page_url": "http://pachterlab.github.io/group.html",
            "notes": "Verified current roster on http://pachterlab.github.io/group.html on 2026-12-30 (small lab; cross-appointed with Caltech BBE)."
        },
        "caltech-cms-adam-wierman": {
            "member_count": 11,
            "member_breakdown": "1 PI, 3 postdocs, 7 graduate students",
            "members_page_url": "https://adamwierman.com/group/",
            "notes": "Verified current roster on https://adamwierman.com/group/ on 2026-12-30 (alumni excluded)."
        },
        "caltech-cms-joel-a-tropp": {
            "accepting_grad_students": False,
            "notes": "Group page (https://tropp.caltech.edu/group.html) explicitly states no funding available for grad/postdoc positions starting AY 2026 or AY 2027 and no undergraduate/SURF positions at present."
        },
        "caltech-cms-alan-h-barr": {
            "members_page_url": None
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
        "caltech-bbe-carlos-lois": {
            "member_count": 9,
            "member_breakdown": "1 PI, 4 graduate students, 4 staff",
            "members_page_url": "https://www.loislab.org/people",
            "notes": "Verified current roster on Lois Lab people page on 2026-12-30 (former lab members excluded; small lab)."
        },
        "caltech-bbe-lea-a-goentoro": {
            "member_count": 6,
            "member_breakdown": "1 PI, 1 postdoc, 4 graduate students",
            "notes": "Verified current roster on Goentoro Lab people page on 2026-12-30 (alumni excluded; small lab)."
        },
        "caltech-bbe-rob-phillips": {
            "member_count": 9,
            "member_breakdown": "1 PI, 1 administrative assistant, 1 staff scientist, 1 postdoc, 5 graduate students",
            "admin_name": "Melanie Tiangco",
            "notes": "Verified current roster on RP Group people page on 2026-12-30 (former members excluded; small lab)."
        },
        "caltech-bbe-morteza-gharib": {
            "pi_email": "mgharib@caltech.edu",
            "phone": "626-395-4453",
            "admin_name": "Sarah Pontes",
            "member_count": 19,
            "member_breakdown": "1 PI, 1 administrative assistant, 3 research staff, 6 research engineers, 4 postdocs, 2 graduate students, 2 undergraduates (visitors excluded)",
            "notes": "Verified current team roster on Gharib Research Group page on 2026-12-30."
        },
        "caltech-bbe-kaihang-wang": {
            "admin_name": "Natalia Huezo",
            "admin_email": "nhuezo@caltech.edu",
            "member_count": 20,
            "member_breakdown": "1 PI, 4 staff (incl. lab manager & admin), 4 postdocs, 10 graduate students, 1 undergraduate",
            "notes": "Verified current roster on Wang Lab people page on 2026-12-30."
        },
        "caltech-bbe-margaret-j-mcfall-ngai": {
            "member_count": 10,
            "member_breakdown": "2 co-PIs (Margaret McFall-Ngai & Ned Ruby), 2 lab managers, 1 lab assistant, 1 research technician, 3 postdocs, 1 graduate student",
            "notes": "Verified joint McFall-Ngai & Ruby Lab (Glowing Squid) current roster on 2026-12-30 (small lab; shared with co-PI Ned Ruby)."
        },
        "caltech-bbe-ned-edward-ruby": {
            "notes": "Co-PI of joint McFall-Ngai & Ruby Lab (Glowing Squid; 10 current members counted on caltech-bbe-margaret-j-mcfall-ngai to avoid double-counting)."
        },
        "caltech-bbe-lior-s-pachter": {
            "notes": "Cross-appointed with Caltech CMS; current roster (5 members, small lab) counted on caltech-cms-lior-pachter to avoid double-counting."
        },
        "caltech-bbe-pamela-j-bjorkman": {
            "members_page_url": None
        },
        "caltech-bbe-judith-l-campbell": {
            "members_page_url": None
        },
        "caltech-bbe-alexander-j-varshavsky": {
            "members_page_url": None
        },
        "caltech-bbe-joseph-parker": {
            "pi_email": "joep@caltech.edu"
        },
        "caltech-bbe-shinsuke-shin-shimojo": {
            "pi_email": "sshimojo@caltech.edu"
        }
    },
    "usc-isi": {
        "usc-isi-application-specific-intelligent-computing-asic": {
            "pi_name": "Ajey Jacob",
            "pi_title": "Director",
            "member_count": 4,
            "member_breakdown": "1 Director (Ajey Jacob), 1 VLSI research engineer, 1 postdoc, 1 graduate student",
            "notes": "Verified current ASIC Lab directory on https://www.isi.edu/research-groups-asic/people/directory/ on 2026-12-30 (small lab)."
        },
        "usc-isi-steel-lab": {
            "pi_name": "Jelena Mirkovic",
            "pi_title": "Group Supervisor",
            "member_count": 7,
            "member_breakdown": "1 Group Supervisor (Jelena Mirkovic), 4 PhD students, 2 MS students",
            "notes": "Verified current STEEL Lab roster on https://steel.isi.edu/test_members.php on 2026-12-30 (past members excluded; small lab)."
        },
        "usc-isi-laboratory-for-quantum-limited-information-qlila": {
            "pi_name": "Jonathan Habif",
            "pi_title": "Research Assistant Professor; QLIlab Lead",
            "member_count": 8,
            "member_breakdown": "1 Lead (Jonathan Habif) + 7 core lab members (3 associated staff listed separately; alumni excluded)",
            "notes": "Verified current QLIlab roster on https://sites.usc.edu/qis/staff/ on 2026-12-30 (small lab)."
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
