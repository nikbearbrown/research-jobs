#!/usr/bin/env python3
"""Apply SF Bay Area batch-2 depth crawl findings and 86 eye-verified current-only rosters."""
import json
import re
from pathlib import Path

ROOT = Path("/workspace/research-jobs")
DEPTH_FILE = Path("/tmp/sf_batch2_depth_results.json")

BAD_URL_SUBSTRS = (
    "cancer.ucsf.edu/people",
    "cancer.ucsf.edu/insiders/jobs",
    "group-meetings",
    "nurixtx.com",
)

EYE_VERIFIED_ROSTERS = {
    "stanford-biology-christopher-o-barnes": (17, "1 PI, 3 staff, 2 postdocs, 6 grad students, 1 tech, 4 undergrads (alumni excluded)"),
    "stanford-biology-jonas-cremer": (9, "1 PI, 2 postdocs, 3 grad students, 3 undergrads (alumni excluded)"),
    "stanford-biology-jessica-feldman": (13, "1 PI, 4 postdocs, 3 grad students, 3 undergrads, 2 staff (alumni excluded)"),
    "stanford-biology-chris-field": (13, "1 PI, 4 postdocs, 3 scientists/scholars, 4 PhD students, 1 MS student"),
    "stanford-biology-hunter-fraser": (5, "1 PI, 1 postdoc, 1 research scientist, 2 grad students (lab dogs & alumni excluded)"),
    "stanford-biology-deborah-m-gordon": (4, "1 PI, 3 lab members"),
    "stanford-biology-luis-hernandez-nunez": (15, "1 PI, 1 postdoc, 4 PhD students, 2 MSc students, 1 postbac, 1 undergrad, 5 staff/engineers"),
    "stanford-biology-christine-jacobs-wagner": (17, "1 PI, 4 staff, 8 postdocs, 4 grad students"),
    "stanford-biology-ashby-morrison": (10, "1 PI, 1 admin, 1 senior scientist, 2 postdocs, 4 grad students, 1 undergrad (alumni excluded)"),
    "stanford-biology-stephen-palumbi": (10, "1 PI, 2 research scientists, 1 postdoc, 3 PhD students, 3 staff (alumni excluded)"),
    "stanford-biology-carla-shatz": (7, "1 PI, 1 admin, 1 research scientist, 1 postdoc, 1 grad student, 1 LSRP, 1 undergrad"),
    "stanford-biology-alice-ting": (19, "1 PI, 2 staff, 4 grad students, 11 postdocs, 1 undergrad (alumni excluded)"),
    "stanford-biology-shannon-yan": (6, "1 PI, 1 PhD candidate, 3 rotation grad students, 1 admin (collaborators excluded)"),
    "stanford-me-scott-l-delp": (39, "1 PI, 19 staff, 6 fellows, 13 students (alumni excluded)"),
    "stanford-me-matthew-r-edwards": (10, "1 PI, 8 PhD candidates, 1 undergrad (alumni excluded)"),
    "stanford-me-natalie-larson": (13, "1 PI, 1 postdoc, 2 PhD students, 2 PhD rotators, 4 MS students, 2 visiting MS, 1 undergrad (alumni excluded)"),
    "stanford-me-beverley-j-mckeon": (11, "1 PI, 1 admin, 2 postdocs, 6 grad students, 1 other research student"),
    "stanford-me-sindy-tang": (8, "1 PI, 3 postdocs, 3 grad students, 1 LSRP (alumni excluded)"),
    "stanford-me-renee-zhao": (20, "1 PI, 5 PhD students, 1 PhD rotator, 6 postdocs, 4 MS students, 3 undergrads (alumni excluded)"),
    "stanford-ee-amin-arbabian": (21, "1 PI, 2 postdocs, 1 visiting scientist, 10 PhD/grad students, 3 MS students, 3 undergrads, 1 admin"),
    "stanford-ee-kwabena-boahen": (5, "1 PI, 4 lab members (alumni excluded)"),
    "stanford-ee-juan-rivas": (8, "1 PI, 7 current PhD candidates (graduated alumni excluded)"),
    "stanford-ee-yanjie-shao": (7, "1 PI, 2 MS students, 1 PhD rotation, 2 undergrads, 1 admin"),
    "stanford-chemistry-laura-m-k-dassama": (13, "1 PI, 2 staff scientists, 3 postdocs, 6 PhD students, 1 MS student (alumni excluded)"),
    "stanford-chemistry-fang-liu": (8, "1 PI, 1 postdoc, 4 PhD students, 1 visiting scholar, 1 admin"),
    "stanford-chemistry-grant-m-rotskoff": (12, "1 PI, 2 postdocs, 9 PhD students (page states 12 current members; alumni excluded)"),
    "stanford-chemistry-paul-wender": (9, "1 PI, 4 postdocs, 2 research scientists, 1 PhD student, 1 undergrad"),
    "stanford-chemistry-mike-ziebel": (1, "1 PI (new lab currently recruiting grad students and postdocs)"),
    "stanford-med-genetics-mike-cherry": (24, "1 PI, 3 group leaders/directors, 10 data wranglers, 3 biocuration scientists, 7 programmers/designers"),
    "stanford-med-genetics-andrew-fire": (12, "1 PI, 3 postdocs, 4 grad students, 1 visiting scientist, 1 undergrad, 2 staff"),
    "stanford-med-genetics-casey-gifford": (15, "1 PI, 3 postdocs, 5 grad students, 2 residents, 1 research scientist, 2 program managers, 1 admin (alumnae excluded)"),
    "berkeley-me-computational-fluid-dynamics-laboratory": (4, "1 PI, 3 current grad students (alumni excluded)"),
    "berkeley-me-embodied-dexterity-group": (8, "1 PI, 1 postdoc, 6 doctoral students (alumni excluded)"),
    "berkeley-me-flow-lab": (8, "1 PI, 2 postdocs, 5 PhD students (alumni excluded)"),
    "berkeley-me-high-performance-robotics-lab": (10, "1 PI, 1 postdoc, 8 grad students (alumni excluded)"),
    "berkeley-me-lin-lab": (13, "1 PI, 2 postdocs, 10 PhD students (alumni excluded)"),
    "berkeley-me-shadden-lab": (15, "1 PI, 3 postdocs, 9 PhD students, 2 undergrads (alumni excluded)"),
    "berkeley-bioengineering-iain-clark": (10, "1 PI, 1 project scientist, 4 postdocs (incl. 1 visiting), 4 PhD students"),
    "berkeley-bioengineering-john-dueber": (11, "1 PI, 3 postdocs, 4 GSRs, 3 undergrads (alumni on separate page)"),
    "berkeley-bioengineering-liana-lareau": (9, "1 PI, 8 grad students (alumni excluded)"),
    "berkeley-bioengineering-aaron-streets": (15, "1 PI, 2 postdocs, 10 grad students, 1 research specialist, 1 admin (alumni excluded)"),
    "berkeley-bioengineering-michael-yartsev": (8, "1 PI, 1 lab manager, 3 postdocs, 3 grad students (alumni excluded)"),
    "berkeley-bioengineering-christopher-hernandez": (10, "1 PI, 5 postdocs, 3 PhD/DDS-PhD students, 1 junior specialist (alumni excluded)"),
    "berkeley-bioengineering-jay-keasling": (38, "1 PI, 3 scientific staff, 16 postdocs, 14 grad students, 4 visiting scholars (alumni excluded)"),
    "berkeley-bioengineering-paul-adams": (12, "1 PI, 10 research/staff/senior scientists, 1 postdoc (alumni excluded)"),
    "berkeley-chemistry-jennifer-bergner": (11, "1 PI, 2 postdocs, 6 grad students, 2 undergrads"),
    "berkeley-chemistry-alexandra-brown": (6, "1 PI, 1 postdoc, 4 grad students"),
    "berkeley-chemistry-bingqing-cheng": (9, "1 PI, 3 PhD students, 2 BiDMAP fellows, 3 undergrads (alumni excluded)"),
    "berkeley-chemistry-thomas-maimone": (14, "1 PI, 1 postdoc, 9 grad students, 3 undergrads (alumni excluded)"),
    "berkeley-chemistry-jonathan-rittle": (7, "1 PI, 4 grad students, 1 undergrad, 1 visiting student (cats & alumni excluded)"),
    "berkeley-chemistry-hendrik-utzat": (16, "1 PI, 1 postdoc, 8 grad students, 1 visiting grad, 5 undergrads (alumni excluded)"),
    "berkeley-chemistry-michael-w-zuerch": (15, "1 PI, 2 postdocs, 7 grad students, 1 visiting prof, 4 undergrads (alumni excluded)"),
    "berkeley-mcb-hillel-adesnik": (14, "1 PI, 5 postdocs, 4 PhD students, 1 medical scientist, 3 undergrads (alumni excluded)"),
    "berkeley-mcb-stephen-brohawn": (10, "1 PI, 3 postdocs, 6 grad students (alumni excluded)"),
    "berkeley-mcb-yvette-fisher": (11, "1 PI, 2 postdocs, 4 PhD students, 1 lab tech, 3 undergrads (alumni excluded)"),
    "berkeley-mcb-nicholas-ingolia": (6, "1 PI, 2 postdocs, 2 grad students, 1 undergrad (former members on separate page)"),
    "berkeley-mcb-richard-h-kramer": (10, "1 PI, 1 lab manager, 1 scientist, 3 postdocs, 1 research associate, 3 undergrads (alumni excluded)"),
    "berkeley-mcb-bronwyn-lucas": (9, "1 PI, 2 postdocs/fellows, 1 project scientist, 4 grad students, 1 lab manager (alumni excluded)"),
    "berkeley-mcb-james-nu-ez": (20, "1 PI, 3 postdocs, 8 PhD students, 1 junior specialist, 6 undergrads, 1 admin (alumni excluded)"),
    "berkeley-mcb-margaux-pinney": (13, "1 PI, 10 current lab members, 2 undergrads (alumni excluded)"),
    "berkeley-mcb-donald-rio": (4, "1 PI, 1 postdoc, 1 project scientist, 1 research associate (alumni excluded)"),
    "berkeley-mcb-randy-schekman": (17, "1 PI, 8 postdocs, 3 grad students, 2 undergrads, 3 staff"),
    "berkeley-mcb-ian-swinburne": (25, "1 PI, 1 scientist, 1 postdoc, 5 PhD students, 6 staff/techs, 11 undergrads (alumni excluded)"),
    "berkeley-mcb-denis-titov": (11, "1 PI, 5 PhD students, 5 undergrads (alumni excluded)"),
    "berkeley-mcb-ross-wilson": (16, "1 PI, 3 postdocs, 3 staff researchers, 4 grad students, 2 visiting scholars, 3 undergrads (alumni excluded)"),
    "berkeley-mcb-ahmet-yildiz": (11, "1 PI, 2 postdocs, 6 grad students, 1 undergrad, 1 visiting scholar (alumni excluded)"),
    "ucsf-bioengineering-therapeutic-sciences-leslie-benet": (4, "1 PI, 2 specialists, 1 admin"),
    "ucsf-bioengineering-therapeutic-sciences-catera-wilder": (6, "1 PI, 1 postdoc, 1 grad intern, 3 junior specialists (alumni excluded)"),
    "ucsf-bioengineering-therapeutic-sciences-liang-zhao": (13, "1 PI, 2 postdocs, 2 grad students, 5 staff, 3 visiting scholars (alumni excluded)"),
    "ucsf-cellular-molecular-pharmacology-holly-ingraham": (9, "1 PI, 8 current lab members (alumni excluded)"),
    "ucsf-cellular-molecular-pharmacology-dyche-mullins": (11, "1 PI, 3 postdocs, 4 grad students, 3 staff (alumni excluded)"),
    "ucsf-bchsi-sourav-bandyopadhyay": (9, "1 PI, 2 postdocs, 2 grad students, 2 rotating grad students, 1 scientist, 1 lab manager (alumni excluded)"),
    "ucsf-bchsi-jean-feng": (6, "1 PI, 2 postdocs, 1 PhD student, 2 data scientists (collaborators & alumni excluded)"),
    "ucsf-bchsi-andreas-rauschecker": (10, "2 co-PIs, 1 postdoc, 1 grad student, 1 data scientist, 1 research assistant, 4 residents/interns (alumni excluded)"),
    "ucsf-bchsi-aaron-scheffler": (6, "1 PI, 5 current members (alumni excluded)"),
    "ucsf-bchsi-param-priya-singh": (7, "1 PI, 2 postdocs, 2 grad students, 2 specialists"),
    "cz-biohub-sf-mark-anderson": (18, "1 PI, 17 current members"),
    "cz-biohub-sf-jade-benjamin-chung": (14, "1 PI, 2 postdocs, 4 PhD students, 1 predoc, 2 MS/coterm, 1 research engineer, 3 undergrads (alumni excluded)"),
    "cz-biohub-sf-charles-chiu": (15, "1 PI, 14 current lab members (alumni excluded)"),
    "cz-biohub-sf-david-cox": (4, "1 PI, 2 fellows/postdocs, 1 admin"),
    "cz-biohub-sf-stefano-ermon": (20, "1 PI, 19 postdocs and PhD students (alumni excluded)"),
    "cz-biohub-sf-aaron-gitler": (12, "1 PI, 8 postdocs (incl. 1 visiting), 2 grad students, 1 visiting scientist (alumni excluded)"),
    "cz-biohub-sf-carlos-guestrin": (13, "1 PI, 1 postdoc, 11 PhD students (alumni excluded)"),
    "cz-biohub-sf-joseph-puglisi": (12, "2 PIs, 4 postdocs, 6 PhD students"),
    "cz-biohub-sf-roberto-ricardo-gonz-lez": (3, "1 PI, 2 junior specialists"),
    "cz-biohub-sf-serena-yeung-levy": (14, "1 PI, 2 postdocs, 1 visiting scholar, 9 PhD students, 1 project manager (alumni excluded)"),
}


def is_bad_url(u):
    if not u:
        return True
    ul = u.lower()
    return any(b in ul for b in BAD_URL_SUBSTRS)


def match_pi_email(pi_name, emails):
    if not pi_name or not emails:
        return None
    parts = [re.sub(r"[^a-z]", "", p.lower()) for p in pi_name.split()]
    parts = [p for p in parts if len(p) >= 2 and p not in ("dr", "prof", "professor", "assistant", "associate", "phd", "md")]
    if not parts:
        return None
    last = parts[-1]
    if len(last) < 4:
        return None
    for em in emails:
        local = em.split("@")[0].lower()
        if last in local:
            return em
    return None


def main():
    depth = json.loads(DEPTH_FILE.read_text())
    by_src = {}
    for r in depth:
        by_src.setdefault(r["source_id"], {})[r["lab_id"]] = r

    added_people = 0
    added_join = 0
    added_emails = 0
    added_sizes = 0
    added_small = 0
    robots_blocked = 0

    for sid, lab_map in by_src.items():
        p = ROOT / "data" / "sources" / f"{sid}.json"
        src = json.loads(p.read_text())
        changed = False
        for lab in src["labs"]:
            lid = lab["id"]
            r = lab_map.get(lid)
            if r:
                if r["home_status"] == "robots-blocked":
                    robots_blocked += 1
                    note = lab.get("notes") or ""
                    if "robots.txt" not in note:
                        lab["notes"] = (note + "; " if note else "") + "Lab website blocked by robots.txt (2026-12-30; not bypassed)"
                        changed = True
                if not lab.get("members_page_url") and not is_bad_url(r.get("members_page_url")):
                    lab["members_page_url"] = r["members_page_url"]
                    added_people += 1
                    changed = True
                if not lab.get("join_page_url") and not is_bad_url(r.get("join_page_url")):
                    lab["join_page_url"] = r["join_page_url"]
                    added_join += 1
                    changed = True
                if not lab.get("pi_email"):
                    em = match_pi_email(lab.get("pi_name"), r.get("emails") or [])
                    if em:
                        lab["pi_email"] = em
                        added_emails += 1
                        changed = True
            if lid in EYE_VERIFIED_ROSTERS and lab.get("member_count") is None:
                mc, mb = EYE_VERIFIED_ROSTERS[lid]
                lab["member_count"] = mc
                lab["member_breakdown"] = mb
                added_sizes += 1
                if mc <= 10:
                    added_small += 1
                changed = True
            if lid == "berkeley-me-berkeley-fire-research-lab":
                lab["join_notes"] = "Available positions page notes anticipated start dates of November 2026 and March 2027 (checked 2026-12-30)"
                changed = True
        if changed:
            p.write_text(json.dumps(src, indent=2, ensure_ascii=False) + "\n")

    print(f"Applied: +{added_people} people pages, +{added_join} join pages, +{added_emails} PI emails, +{added_sizes} eye-verified sizes (+{added_small} small), {robots_blocked} robots-blocked noted")


if __name__ == "__main__":
    main()
