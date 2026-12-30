#!/usr/bin/env python3
"""Apply eye-verified Atlanta depth pass rosters, cleanups, targets.csv, regions.csv (single-row CRLF diff), and coverage report."""
import csv, json, re
from pathlib import Path

ROOT = Path("/workspace/research-jobs")
SOURCES_DIR = ROOT / "data" / "sources"
TARGETS_CSV = ROOT / "data" / "targets.csv"
REGIONS_CSV = ROOT / "data" / "regions.csv"
COV_PATH = ROOT / "data" / "expansion" / "atlanta" / "2026-12-30" / "atlanta-coverage.md"

VERIFIED_ROSTERS = {
    "emory-biology-lab-website-10": (7, "Eye-verified current members incl. PI Katia Koelle (4 PhD, 1 MPH, 1 undergrad; lab pets & former members excluded)."),
    "emory-biology-lab-website-14": (10, "Eye-verified current members incl. PI Malavika Murugan (1 MD/PhD, 4 PhD, 4 undergrad; alumni excluded)."),
    "emory-biology-lab-website-16": (7, "Eye-verified current members incl. PI Leila Rieder (3 PhD, 3 undergrad; alumni excluded)."),
    "emory-biology-lab-website-17": (4, "Eye-verified current members incl. PI Iain Shepherd (3 undergrad)."),
    "emory-biology-lab-website-19": (10, "Eye-verified current members incl. PI Jitendra Thakur (1 postdoc, 3 research specialists, 1 computational advisor, 2 PhD, 2 undergrad; alumni excluded)."),
    "emory-biology-lab-website-20": (4, "Eye-verified current members incl. PI Nic Vega (2 PhD/MD-PhD, 1 honors undergrad; alumni excluded)."),
    "emory-biology-lab-website-3": (6, "Eye-verified current members incl. PI David Civitello (1 postdoc, 4 PhD; lab manager & alumni excluded)."),
    "emory-biology-lab-website-6": (9, "Eye-verified current members incl. PI (3 PhD, 1 research specialist, 4 undergrad; alumni excluded)."),
    "emory-biology-lab-website-8": (6, "Eye-verified current members incl. PI Dave Gorkin (4 PhD, 1 postdoc)."),
    "emory-biostatistics-chang-lab": (5, "Eye-verified current members incl. 3 PIs, 1 biostatistician, 1 PhD (research projects manager & alumni excluded)."),
    "emory-bmi-kwon-lab": (12, "Eye-verified current members incl. PI Hyeokhyen Kwon (3 PhD, 1 MS, 7 undergrad; clinical research coordinator excluded)."),
    "emory-bmi-research-lab": (8, "Eye-verified current members incl. PI Abeed Sarker (1 postdoc, 1 systems software engineer, 5 PhD; mascots & collaborators excluded)."),
    "emory-chemistry-francesco-evangelista-lab": (6, "Eye-verified current members incl. PI Francesco Evangelista (1 research scientist, 4 grad students)."),
    "emory-chemistry-katherine-m-davis-lab": (16, "Eye-verified current members incl. PI Katherine M. Davis (15 grad/undergrad/REU; external mentors excluded)."),
    "emory-chemistry-raphael-f-ribeiro-lab": (7, "Eye-verified current members incl. PI Raphael F. Ribeiro (6 PhD; alumni excluded)."),
    "emory-chemistry-feng-zhai-lab": (13, "Eye-verified current members incl. PI Feng Zhai (3 postdoc, 5 grad, 4 undergrad; alumni excluded)."),
    "emory-chemistry-lili-wang-lab": (8, "Eye-verified current members incl. PI Lili Wang (2 postdoc, 4 grad, 1 undergrad; lab mascot & alumni excluded)."),
    "emory-chemistry-monika-raj-lab": (12, "Eye-verified current members incl. PI Monika Raj (3 postdoc, 1 scientist associate, 6 grad, 1 undergrad; alumni excluded)."),
    "emory-physics-sussman-lab": (5, "Eye-verified current members incl. PI Daniel M. Sussman (1 postdoc, 3 grad; group alumni excluded)."),
    "emory-physics-urazhdin-lab": (5, "Eye-verified current members incl. PI Sergei Urazhdin (1 postdoc, 1 grad, 2 undergrad; former members excluded)."),
    "gatech-ae-leo-lab": (5, "Eye-verified current members incl. PI Claudio V. Di Leo (1 postdoc, 3 PhD; lab admin Debbie Powell & alumni excluded)."),
    "gatech-biology-cope-lab": (4, "Eye-verified current members incl. PI Tim Cope (1 senior research scientist, 1 postdoc, 1 grad)."),
    "gatech-biology-exercise-physiology-laboratory": (5, "Eye-verified current members incl. PI Mindy Millard-Stafford (1 professor, 1 affiliate scientist, 1 Fulbright scholar, 1 PhD; lab coordinator excluded)."),
    "gatech-biology-gibson-lab": (11, "Eye-verified current members incl. PI Greg Gibson (1 postdoc, 7 PhD, 2 MS; lab manager excluded)."),
    "gatech-chbe-ziegler-lab-website": (15, "Eye-verified current members incl. PI Micah S. Ziegler (1 postdoc, 6 grad, 7 undergrad; alumni excluded)."),
    "gatech-chemistry-gutekunst-lab": (8, "Eye-verified current members incl. PI Will Gutekunst (6 grad, 1 undergrad)."),
    "gatech-chemistry-lieberman-group-website": (16, "Eye-verified current members incl. PI Raquel Lieberman (6 grad, 4 research scientist/postdoc, 5 undergrad)."),
    "gatech-chemistry-peralta-yahya-lab-website": (6, "Eye-verified current members incl. PI Pamela Peralta-Yahya (5 PhD)."),
    "gatech-chemistry-the-oyelere-lab": (8, "Eye-verified current members incl. PI Adegboyega Oyelere (1 postdoc, 5 PhD, 1 MS)."),
    "gatech-chemistry-m-kim-lab": (13, "Eye-verified current members incl. PI Mijin Kim (2 postdoc, 5 PhD/grad, 2 MS, 1 visiting grad, 2 undergrad; alumni excluded)."),
    "gatech-chemistry-fahrni-group": (6, "Eye-verified current members incl. PI Christoph J. Fahrni (1 postdoc, 3 grad, 1 undergrad)."),
    "gatech-chemistry-robert-dickson-lab": (7, "Eye-verified current members incl. PI Robert Dickson (5 PhD, 1 undergrad; recent alumni excluded)."),
    "gatech-ece-biomedical-microsystems-laboratory": (13, "Eye-verified current members incl. PI A. Fatih Sarioglu (2 postdoc, 1 research engineer, 2 research staff, 5 grad, 2 undergrad)."),
    "gatech-ece-gamma-group": (12, "Eye-verified current members incl. PI Shaolan Li (8 PhD, 1 MS, 1 undergrad, 1 intern; alumni excluded)."),
    "gatech-ece-lab-of-computational-computer-vision": (5, "Eye-verified current members incl. PI Anthony J. Yezzi (4 current students)."),
    "gatech-ece-yao-group-wise-lab": (4, "Eye-verified current members incl. PI Zhi (Jackie) Yao (2 PhD, 1 undergrad)."),
    "gatech-ece-ge-s-electric-machines-lab": (11, "Eye-verified current members incl. PI Baoyun Ge (5 grad, 1 BS/MS, 4 undergrad; duplicate listing deduped, alumni excluded)."),
    "gatech-ece-hao-lab": (11, "Eye-verified current members incl. PI Cong Callie Hao (9 PhD, 1 MS; alumni excluded)."),
    "gatech-isye-li-lab": (7, "Eye-verified current members incl. PI (5 PhD, 1 postdoc; alumni excluded)."),
    "gatech-isye-professor-lab-12": (4, "Eye-verified current members incl. PI (3 current PhD; alumni excluded)."),
    "gatech-me-energy-storage-and-conversion-laboratory-escl": (5, "Eye-verified current members incl. PI (3 PhD, 1 MS)."),
    "gatech-me-floid-laboratory": (4, "Eye-verified current members incl. PI Minami Yoda (1 MS, 2 PhD)."),
    "gatech-mse-muhlstein-lab": (3, "Eye-verified current members incl. PI Christopher L. Muhlstein (2 PhD; alumni excluded)."),
    "gatech-physics-yunker-lab": (7, "Eye-verified current members incl. PI Peter Yunker (1 postdoc, 4 PhD, 1 undergrad; alumni excluded)."),
}

ADMINS = {
    "gatech-ae-leo-lab": ("Debbie Powell", "deborah.powell@ae.gatech.edu"),
}

CONVERT_TO_FNL = {
    "gatech-cs-groups-labs",
    "gatech-me-electronics-lab",
    "emory-chemistry-yao-wang-lab",
}
DROP_DUPE = {
    "emory-physics-davis-lab",
}

GENERIC_NAME_RE = re.compile(
    r"^(lab\s*website|research\s*lab|training\s*lab|professor\s*lab|group\s*website|visit\s*group\s*website|view\s*group\s*website|lab\s*page|lab|website)$",
    re.I,
)

ATL_PREFIXES = ("gatech-", "emory-", "gsu-", "kennesaw-")
atl_files = sorted(f for f in SOURCES_DIR.glob("*.json") if f.stem.startswith(ATL_PREFIXES))

rows_summary = []
tot = dict(labs=0, core=0, fnl=0, small=0, known=0, emails=0, admins=0, join=0, people=0, openings=0)

for f in atl_files:
    src = json.loads(f.read_text())
    new_labs = []
    for lab in src["labs"]:
        lid = lab["id"]
        if lid in DROP_DUPE:
            continue
        if lid in CONVERT_TO_FNL:
            lab["kind"] = "faculty-no-lab"
            lab["name"] = f"{lab['pi']} (no named lab listed)"
            lab["people_url"] = None
            lab["join_url"] = None
            lab["members_count"] = None
            lab["members_note"] = None
            lab["notes"] = "Converted to faculty-no-lab after eye-verification (generic/non-PI page or surname collision)."
        else:
            if lab["kind"] == "research-lab":
                if GENERIC_NAME_RE.match((lab.get("name") or "").strip()) and lab.get("pi"):
                    last = lab["pi"].strip().split()[-1]
                    lab["name"] = f"{last} Lab"
                if lid in VERIFIED_ROSTERS:
                    cnt, note = VERIFIED_ROSTERS[lid]
                    lab["members_count"] = cnt
                    lab["members_note"] = note
                if lid in ADMINS:
                    lab["lab_admin"], lab["lab_admin_email"] = ADMINS[lid]
        new_labs.append(lab)
    src["labs"] = new_labs
    f.write_text(json.dumps(src, indent=2, ensure_ascii=False) + "\n")

    # Tally
    c_lab = sum(1 for l in new_labs if l["kind"] == "research-lab")
    c_core = sum(1 for l in new_labs if l["kind"] == "core-facility")
    c_fnl = sum(1 for l in new_labs if l["kind"] == "faculty-no-lab")
    c_known = sum(1 for l in new_labs if l["kind"] == "research-lab" and l.get("members_count") is not None)
    c_small = sum(1 for l in new_labs if l["kind"] == "research-lab" and l.get("members_count") is not None and l["members_count"] <= 10)
    c_em = sum(1 for l in new_labs if l.get("pi_email"))
    c_adm = sum(1 for l in new_labs if l.get("lab_admin"))
    c_join = sum(1 for l in new_labs if l.get("join_url"))
    c_ppl = sum(1 for l in new_labs if l.get("people_url"))
    c_open = sum(1 for l in new_labs if l.get("openings_url"))
    rows_summary.append((f.stem, src["institution"], c_lab, c_core, c_fnl, c_small, c_known, c_em, c_adm, c_join, c_ppl, c_open))
    for k, v in [("labs", c_lab), ("core", c_core), ("fnl", c_fnl), ("small", c_small), ("known", c_known), ("emails", c_em), ("admins", c_adm), ("join", c_join), ("people", c_ppl), ("openings", c_open)]:
        tot[k] += v

# Update data/targets.csv for Atlanta targets
collected_sids = {r[0] for r in rows_summary}
with open(TARGETS_CSV, newline="") as fh:
    trows = list(csv.reader(fh))
header = trows[0]
for r in trows[1:]:
    sid = r[0]
    if sid in collected_sids:
        r[-1] = "partial"
    elif sid in ("gtri", "shepherd-center", "cdc-intramural"):
        r[-2] = "Atlanta region (Rank 8); checked 2026-12-30 — no PI-led named lab directory (organizational labs/research areas only); 0 labs invented"
        r[-1] = "partial"
    elif sid == "morehouse-som":
        r[-2] = "Atlanta region (Rank 8); checked 2026-12-30 — static faculty directory empty/JS-only"
        r[-1] = "todo"
with open(TARGETS_CSV, "w", newline="") as fh:
    csv.writer(fh).writerows(trows)

# Update data/regions.csv: single-row CRLF diff marking atlanta = partial
raw_reg = REGIONS_CSV.read_bytes()
lines = raw_reg.split(b"\r\n")
changed = 0
for i, ln in enumerate(lines):
    if ln.startswith(b"8,atlanta,"):
        s = ln.decode("utf-8")
        # Replace status in-progress -> partial and update next_action
        s_new = re.sub(
            r",in-progress,gronk,2026-12-30,.*$",
            f',partial,gronk,2026-12-30,"Batches 1-2 + depth pass on PR #14 ({tot['labs']} labs, {tot['small']} small, {tot['known']}/{tot['labs']} known size); next pass: retry GT BME/AE after CDN cooldown, Morehouse SOM, Clark Atlanta, Spelman, more rosters."',
            s,
        )
        lines[i] = s_new.encode("utf-8")
        changed += 1
assert changed == 1, f"Expected 1 atlanta row, changed {changed}"
REGIONS_CSV.write_bytes(b"\r\n".join(lines))

# Write updated coverage report
known_pct = (100.0 * tot["known"] / tot["labs"]) if tot["labs"] else 0.0
md = [
    "# Atlanta Region Coverage Report (2026-12-30)",
    "",
    "- **Region:** `atlanta` (Rank 8 — Atlanta–Sandy Springs–Alpharetta MSA; U. Georgia/Athens excluded)",
    "- **Owner:** Gronk",
    "- **Status:** `partial`",
    "- **Branch / PR:** `gronk/atlanta-batch1` (PR #14; claim PR #13 `gronk/claim-atlanta`)",
    f"- **Sources collected:** {len(rows_summary)} official university department sources across Georgia Tech, Emory University, Georgia State University, and Kennesaw State University (plus GTRI, Shepherd Center, and CDC checked with 0 PI-led labs)",
    f"- **Verified research labs:** {tot['labs']} (plus {tot['core']} core facilities and {tot['fnl']} `faculty-no-lab` records)",
    f"- **Verified small labs (<=10 current members incl. PI):** {tot['small']}",
    f"- **Known size (eye-verified current-only rosters):** {tot['known']}/{tot['labs']} ({known_pct:.1f}%)",
    f"- **PI emails:** {tot['emails']} | **Admin contacts:** {tot['admins']} | **Join pages:** {tot['join']} | **People pages:** {tot['people']} | **Dated openings:** {tot['openings']}",
    "",
    "## Per-source breakdown",
    "",
    "| Source ID | Institution | Research Labs | Core | Faculty-no-lab | Small (<=10) | Known Size | PI Emails | Admins | Join Pages | People Pages |",
    "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
]
for sid, inst, cl, cc, cf, cs, ck, ce, ca, cj, cp, co in rows_summary:
    md.append(f"| `{sid}` | {inst} | {cl} | {cc} | {cf} | {cs} | {ck} | {ce} | {ca} | {cj} | {cp} |")
md.append(f"| **Total** | **{len(rows_summary)} sources** | **{tot['labs']}** | **{tot['core']}** | **{tot['fnl']}** | **{tot['small']}** | **{tot['known']}** | **{tot['emails']}** | **{tot['admins']}** | **{tot['join']}** | **{tot['people']}** |")
md.extend([
    "",
    "## Blocked, rate-limited, and non-lab sources (recorded, never bypassed)",
    "",
    "- **Robots.txt disallow (2 lab sites):** `emory-biology-lab-website-13` and `emory-bmi-mahmoudi-lab` returned `blocked-by-robots`; recorded and skipped.",
    "- **CDN rate-limiting (HTTP 429):** Georgia Tech's Fastly/Varnish CDN returned HTTP 429 on most profile pages for `gatech-bme` (4 labs collected) and `gatech-ae` (4 labs collected); respected without aggressive retries.",
    "- **No PI-led lab directory (0 labs invented):** GTRI (`gtri.gatech.edu/laboratories` lists 8 large organizational laboratories/divisions), Shepherd Center (`shepherd.org/research` lists 6 broad clinical research areas), and CDC (`cdc.gov/labs/index.html` has no public PI-led lab directory).",
    "- **Not yet collected (`todo`):** Morehouse School of Medicine (static directory empty/JS-only), Clark Atlanta University, Spelman College, Carter Center, Emory Neurology.",
    "",
    "## Quality controls applied",
    "",
    "- Strict tenure-track and research faculty filter: excluded staff, students, postdocs, emeriti, adjuncts, lecturers, teaching professors, professors of the practice, academic professionals, visiting, courtesy, and affiliated appointees.",
    "- Cross-appointment deduplication across Georgia Tech schools and Emory departments (including removing `emory-physics-davis-lab` as a duplicate of `emory-chemistry-katherine-m-davis-lab`).",
    "- Eye-verified current-only roster counts: excluded alumni, former members, lab managers/administrators, clinical research coordinators, collaborators, and lab mascots/pets.",
    "- Dropped/converted non-lab false positives caught on eye inspection (`gatech-cs-groups-labs`, `gatech-me-electronics-lab`, `emory-chemistry-yao-wang-lab`).",
    "",
])
COV_PATH.write_text("\n".join(md))
print(f"ATLANTA FINAL: labs={tot['labs']} fnl={tot['fnl']} small={tot['small']} known={tot['known']} ({known_pct:.1f}%) emails={tot['emails']} admins={tot['admins']} join={tot['join']} people={tot['people']} openings={tot['openings']}")
