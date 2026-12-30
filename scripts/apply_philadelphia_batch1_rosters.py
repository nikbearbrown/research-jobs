#!/usr/bin/env python3
"""Apply 21 eye-verified current-only rosters to Philadelphia Batch 1 sources."""
import json
from pathlib import Path

ROOT = Path("/workspace/research-jobs")
SOURCES = ROOT / "data" / "sources"

ROSTERS = {
    "upenn-cis-eva-dyer": ("upenn-cis", 12, "1 PI, 1 postdoc, 7 PhD students, 2 MS students, 1 research staff (alumni excluded)"),
    "upenn-cis-daniel-a-hashimoto": ("upenn-cis", 9, "2 faculty, 1 postdoc, 1 physician-scientist, 1 resident, 1 PhD student, 3 med/MD-MTR students (alumni excluded)"),
    "upenn-cis-konrad-paul-kording": ("upenn-cis", 5, "1 PI, 4 grad students (honorary & alumni excluded)"),
    "upenn-be-michael-beauchamp": ("upenn-be", 9, "1 PI, 1 asst prof, 1 research associate, 1 statistician, 3 PhD students, 1 research specialist, 1 undergrad (alumni excluded)"),
    "upenn-be-joel-d-boerckel": ("upenn-be", 9, "1 PI, 1 associate director, 4 postdocs, 1 PhD student, 2 undergrads (alumni excluded)"),
    "upenn-be-greg-bowman": ("upenn-be", 9, "1 PI, 4 postdocs, 4 grad students (alumni excluded)"),
    "upenn-be-yale-e-cohen": ("upenn-be", 6, "1 PI, 1 lab manager, 4 current students (collaborators & alumni excluded)"),
    "upenn-be-cesar-de-la-fuente": ("upenn-be", 20, "1 PI, 1 research asst prof, 6 postdocs, 4 PhD students, 1 MSc, 6 research staff/assistants, 1 admin"),
    "upenn-be-iahn-cajigas-gonzalez": ("upenn-be", 13, "1 PI, 4 staff/postdocs/engineers, 3 PhD/MD-PhD students, 2 med students, 3 undergrads (alumni excluded)"),
    "upenn-be-riccardo-gottardi": ("upenn-be", 9, "1 PI, 4 postdocs, 4 PhD students"),
    "upenn-be-su-chin-heo": ("upenn-be", 11, "1 PI, 9 cell/tissue engineering members, 1 visiting scholar (collaborating faculty & alumni excluded)"),
    "upenn-be-ning-jenny-jiang": ("upenn-be", 17, "1 PI, 1 lab manager, 1 postdoc, 8 PhD students, 2 MS students, 4 undergrads (alumni excluded)"),
    "upenn-be-x-sherry-liu": ("upenn-be", 5, "1 PI, 1 postdoc, 1 research assistant, 2 undergrads (alumni excluded)"),
    "upenn-be-arjun-raj": ("upenn-be", 12, "1 PI, 3 postdocs, 5 PhD/MD-PhD students, 3 undergrads (collaborators & alumni excluded)"),
    "upenn-be-sydney-shaffer": ("upenn-be", 12, "1 PI, 7 PhD/MD-PhD students, 4 undergrad/BA-MS researchers (alumni excluded)"),
    "upenn-be-yihui-shen": ("upenn-be", 9, "1 PI, 2 postdocs, 1 med student, 2 grad students, 1 MS, 2 undergrads (alumni excluded)"),
    "upenn-be-lou-soslowsky": ("upenn-be", 16, "2 faculty, 4 grad students, 2 postdocs, 5 research staff, 3 undergrads (lab pets & alumni excluded)"),
    "upenn-be-aaron-timperman": ("upenn-be", 3, "1 PI, 2 PhD students"),
    "upenn-be-flavia-vitale": ("upenn-be", 13, "1 PI, 2 postdocs, 7 PhD students, 1 MD/PhD, 2 research staff/MS (CNT faculty & alumni excluded)"),
    "upenn-ese-troy-olsson": ("upenn-ese", 15, "1 PI, 4 postdocs, 9 PhD students, 1 MS student (Group Alumni excluded)"),
    "upenn-meam-nat-trask": ("upenn-meam", 8, "1 PI, 1 research scientist, 6 PhD students (alumni excluded)"),
}

by_src = {}
for lid, (sid, mc, mb) in ROSTERS.items():
    by_src.setdefault(sid, {})[lid] = (mc, mb)

applied = 0
small = 0
for sid, lm in by_src.items():
    p = SOURCES / f"{sid}.json"
    src = json.loads(p.read_text())
    for lab in src["labs"]:
        if lab["id"] in lm:
            mc, mb = lm[lab["id"]]
            lab["member_count"] = mc
            lab["member_breakdown"] = mb
            applied += 1
            if mc <= 10:
                small += 1
    p.write_text(json.dumps(src, indent=2, ensure_ascii=False) + "\n")

print(f"Applied {applied} eye-verified Philadelphia rosters ({small} small)")
