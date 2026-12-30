#!/usr/bin/env python3
"""Validate all SF Bay Area source files and generate data/expansion/sf-bay-area/2026-12-30/sf-bay-area-coverage.md."""
import csv
import json
import re
from pathlib import Path

ROOT = Path("/workspace/research-jobs")
TARGETS_CSV = ROOT / "data" / "targets.csv"
OUT_DIR = ROOT / "data" / "expansion" / "sf-bay-area" / "2026-12-30"
OUT_DIR.mkdir(parents=True, exist_ok=True)

KEBAB_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
VALID_KINDS = {"research-lab", "core-facility", "faculty-no-lab"}
EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")


def main():
    with open(TARGETS_CSV, newline="", encoding="utf-8") as fh:
        t_rows = [r for r in csv.DictReader(fh) if r.get("listed_in") == "sf-bay-area-2026-12-30"]
    institutions = sorted({r["parent"] for r in t_rows})
    attempted = [r for r in t_rows if r["status"] in ("partial", "done")]
    remaining = [r for r in t_rows if r["status"] == "todo"]
    blocked = [r for r in t_rows if r["status"] == "blocked"]

    errors = []
    all_labs = []
    per_source = []
    seen_ids = set()

    source_ids = [r["id"] for r in t_rows if (ROOT / "data" / "sources" / f"{r['id']}.json").exists()]
    for sid in source_ids:
        p = ROOT / "data" / "sources" / f"{sid}.json"
        src = json.loads(p.read_text())
        if not KEBAB_RE.match(src.get("id", "")):
            errors.append(f"{sid}: non-kebab source id {src.get('id')!r}")
        if not src.get("listing_urls"):
            errors.append(f"{sid}: missing listing_urls")
        labs = src.get("labs", [])
        non_lab = src.get("non_lab_people", [])
        for lab in labs:
            lid = lab.get("id", "")
            if not KEBAB_RE.match(lid):
                errors.append(f"{sid}: non-kebab lab id {lid!r}")
            if lid in seen_ids:
                errors.append(f"{sid}: duplicate lab id {lid!r}")
            seen_ids.add(lid)
            if lab.get("kind") not in VALID_KINDS:
                errors.append(f"{lid}: invalid kind {lab.get('kind')!r}")
            mc = lab.get("member_count")
            if mc is not None and (not isinstance(mc, int) or mc <= 0):
                errors.append(f"{lid}: invalid member_count {mc!r}")
            em = lab.get("pi_email")
            if em is not None and not EMAIL_RE.match(em):
                errors.append(f"{lid}: invalid pi_email {em!r}")
            all_labs.append((sid, lab))
        rlabs = [l for l in labs if l.get("kind") == "research-lab"]
        fnolab = [l for l in labs if l.get("kind") == "faculty-no-lab"]
        cores = [l for l in labs if l.get("kind") == "core-facility"]
        per_source.append({
            "id": sid,
            "institution": src["institution"],
            "unit": src["unit"],
            "labs": len(rlabs),
            "core": len(cores),
            "faculty_no_lab": len(fnolab),
            "non_lab": len(non_lab),
            "small": sum(1 for l in rlabs if l.get("member_count") is not None and l["member_count"] <= 10),
            "known_size": sum(1 for l in rlabs if l.get("member_count") is not None),
            "emails": sum(1 for l in labs if l.get("pi_email")),
            "admins": sum(1 for l in labs if l.get("admin_name") or l.get("admin_email")),
            "join_pages": sum(1 for l in labs if l.get("join_page_url")),
            "people_pages": sum(1 for l in labs if l.get("members_page_url")),
        })

    if errors:
        print("VALIDATION ERRORS:")
        for e in errors[:50]:
            print("  -", e)
        raise SystemExit(1)

    tot_labs = sum(s["labs"] for s in per_source)
    tot_fnolab = sum(s["faculty_no_lab"] for s in per_source)
    tot_core = sum(s["core"] for s in per_source)
    tot_small = sum(s["small"] for s in per_source)
    tot_known = sum(s["known_size"] for s in per_source)
    tot_emails = sum(s["emails"] for s in per_source)
    tot_admins = sum(s["admins"] for s in per_source)
    tot_join = sum(s["join_pages"] for s in per_source)
    tot_people = sum(s["people_pages"] for s in per_source)
    pct_known = (100.0 * tot_known / tot_labs) if tot_labs else 0.0

    md = [
        "# SF Bay Area Region Coverage Report — Batches 1–2 (2026-12-30)",
        "",
        "- **Region:** `sf-bay-area` (Rank 4 — Nine-county Bay Area)",
        "- **Owner:** Gronk",
        "- **Branch / PR:** `gronk/sf-bay-area-batch1` (claim PR #5 `gronk/claim-sf-bay-area`)",
        f"- **Targets catalogued:** {len(t_rows)} targets across {len(institutions)} institutions ({len(attempted)} attempted / partial, {len(blocked)} blocked, {len(remaining)} todo)",
        f"- **Verified research labs:** {tot_labs} (plus {tot_core} core facilities and {tot_fnolab} `faculty-no-lab` records)",
        f"- **Verified small labs (<=10 current members incl. PI):** {tot_small}",
        f"- **Known size:** {tot_known}/{tot_labs} ({pct_known:.1f}%)",
        f"- **PI emails:** {tot_emails} | **Admin contacts:** {tot_admins} | **Join pages:** {tot_join} | **People pages:** {tot_people} | **Dated openings:** 0",
        "",
        "## Per-source breakdown",
        "",
        "| Source ID | Institution | Research Labs | Core | Faculty-no-lab | Small (<=10) | Known Size | PI Emails | Admins | Join Pages | People Pages |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for s in per_source:
        md.append(f"| `{s['id']}` | {s['institution']} | {s['labs']} | {s['core']} | {s['faculty_no_lab']} | {s['small']} | {s['known_size']} | {s['emails']} | {s['admins']} | {s['join_pages']} | {s['people_pages']} |")
    md.append(f"| **Total** | **{len(per_source)} sources** | **{tot_labs}** | **{tot_core}** | **{tot_fnolab}** | **{tot_small}** | **{tot_known}** | **{tot_emails}** | **{tot_admins}** | **{tot_join}** | **{tot_people}** |")
    md += [
        "",
        "## Notes & next priority",
        "",
        "- Strict Boston schema enforced: centers, clinical studies, fundraising campaigns, and non-lab faculty are excluded from `research-lab` counts.",
        "- 58 current-only rosters eye-verified across Buck Institute (23), Stanford Bioengineering (7), Berkeley EECS (2), UCSF Biochemistry & Biophysics (10), and UCSF Microbiology & Immunology (16) -> 36 verified small labs (<=10 current members incl. PI, alumni excluded).",
        "- Cross-appointment deduplication enforced across Stanford/Berkeley/UCSF/Gladstone/BCHSI/CZ Biohub/Arc (99+ cross-appointed entries merged with affiliation notes; 75 non-Bay-Area CZ Biohub investigators excluded).",
        "- Blocked sources recorded (not bypassed): `stanford-med-dbds` (WAF bot challenge `One moment, please...`). National labs (`lbnl-*`, `slac-research`, `llnl-research`, `nasa-ames`) probed — top pages list broad DOE/NASA divisions rather than PI-led lab directories.",
        "- Next batch priority: discover People/Join pages and eye-verify current-only rosters for batch-2 lab websites (Stanford Biology/ME/EE/Chem/Genetics, Berkeley ME/BioE/Chem/MCB, UCSF BTS/CMP/BCHSI, Gladstone, CZ Biohub, Arc), plus remaining physics/statistics/regional targets (`stanford-physics`, `stanford-statistics`, `berkeley-physics`, `berkeley-statistics`, `sjsu-cs`, `scu-engineering`, `sfsu-biology`, `usf-cs`, `seti-institute`, `smith-kettlewell`).",
    ]

    out_file = OUT_DIR / "sf-bay-area-coverage.md"
    out_file.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"VALIDATED {tot_labs} SF Bay Area labs with 0 errors! Wrote {out_file}")
    print(f"Totals: labs={tot_labs}, core={tot_core}, fnolab={tot_fnolab}, small={tot_small}, known={tot_known} ({pct_known:.1f}%), emails={tot_emails}, admins={tot_admins}, join={tot_join}, people={tot_people}")


if __name__ == "__main__":
    main()
