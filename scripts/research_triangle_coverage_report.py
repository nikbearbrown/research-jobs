#!/usr/bin/env python3
"""Validate all Research Triangle source files and generate data/expansion/research-triangle/2026-12-30/research-triangle-coverage.md."""
import csv
import json
import re
from pathlib import Path

ROOT = Path("/workspace/research-jobs")
TARGETS_CSV = ROOT / "data" / "targets.csv"
OUT_DIR = ROOT / "data" / "expansion" / "research-triangle" / "2026-12-30"
OUT_DIR.mkdir(parents=True, exist_ok=True)

KEBAB_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
VALID_KINDS = {"research-lab", "core-facility", "faculty-no-lab"}
EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")


def main():
    with open(TARGETS_CSV, newline="", encoding="utf-8") as fh:
        t_rows = [r for r in csv.DictReader(fh) if r.get("listed_in") == "research-triangle-2026-12-30"]
    institutions = sorted({r["parent"] for r in t_rows})
    attempted = [r for r in t_rows if r["status"] in ("partial", "done")]
    remaining = [r for r in t_rows if r["status"] == "todo"]
    blocked = [r for r in t_rows if r["status"] == "blocked"]

    errors = []
    per_source = []
    seen_ids = set()

    source_ids = [r["id"] for r in t_rows if (ROOT / "data" / "sources" / f"{r['id']}.json").exists()]
    for sid in source_ids:
        p = ROOT / "data" / "sources" / f"{sid}.json"
        src = json.loads(p.read_text())
        if not KEBAB_RE.match(src.get("id", "")):
            errors.append(f"{sid}: non-kebab source id")
        labs = src.get("labs", [])
        for lab in labs:
            lid = lab.get("id", "")
            if not KEBAB_RE.match(lid):
                errors.append(f"{sid}: non-kebab lab id {lid!r}")
            if lid in seen_ids:
                errors.append(f"{sid}: duplicate lab id {lid!r}")
            seen_ids.add(lid)
            if lab.get("kind") not in VALID_KINDS:
                errors.append(f"{lid}: invalid kind")
            mc = lab.get("member_count")
            if mc is not None and (not isinstance(mc, int) or mc <= 0):
                errors.append(f"{lid}: invalid member_count {mc!r}")
            em = lab.get("pi_email")
            if em is not None and not EMAIL_RE.match(em):
                errors.append(f"{lid}: invalid pi_email {em!r}")
        rlabs = [l for l in labs if l.get("kind") == "research-lab"]
        fnolab = [l for l in labs if l.get("kind") == "faculty-no-lab"]
        cores = [l for l in labs if l.get("kind") == "core-facility"]
        per_source.append({
            "id": sid,
            "institution": src["institution"],
            "labs": len(rlabs),
            "core": len(cores),
            "fnolab": len(fnolab),
            "small": sum(1 for l in rlabs if l.get("member_count") is not None and l["member_count"] <= 10),
            "known": sum(1 for l in rlabs if l.get("member_count") is not None),
            "emails": sum(1 for l in labs if l.get("pi_email")),
            "admins": sum(1 for l in labs if l.get("admin_name") or l.get("admin_email")),
            "join": sum(1 for l in labs if l.get("join_page_url")),
            "people": sum(1 for l in labs if l.get("members_page_url")),
        })

    if errors:
        print("VALIDATION ERRORS:")
        for e in errors[:20]:
            print(" ", e)
        raise SystemExit(1)

    tot = {k: sum(s[k] for s in per_source) for k in ("labs", "core", "fnolab", "small", "known", "emails", "admins", "join", "people")}
    pct = (100.0 * tot["known"] / tot["labs"]) if tot["labs"] else 0.0

    lines = [
        "# Research Triangle Region Coverage Report — Batch 1 (2026-12-30)",
        "",
        "- **Region:** `research-triangle` (Rank 6 — Raleigh–Durham–Cary CSA, NC)",
        "- **Owner:** Gronk",
        "- **Branch / PR:** `gronk/research-triangle-batch1` (claim PR #9 `gronk/claim-research-triangle`)",
        f"- **Targets catalogued:** {len(t_rows)} targets across {len(institutions)} institutions ({len(attempted)} partial, {len(blocked)} blocked, {len(remaining)} todo)",
        f"- **Verified research labs:** {tot['labs']} (plus {tot['core']} core facilities and {tot['fnolab']} `faculty-no-lab` records)",
        f"- **Verified small labs (<=10 current members incl. PI):** {tot['small']}",
        f"- **Known size:** {tot['known']}/{tot['labs']} ({pct:.1f}%)",
        f"- **PI emails:** {tot['emails']} | **Admin contacts:** {tot['admins']} | **Join pages:** {tot['join']} | **People pages:** {tot['people']} | **Dated openings:** 0",
        "",
        "## Per-source breakdown",
        "",
        "| Source ID | Institution | Research Labs | Core | Faculty-no-lab | Small (<=10) | Known Size | PI Emails | Admins | Join Pages | People Pages |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for s in per_source:
        lines.append(f"| `{s['id']}` | {s['institution']} | {s['labs']} | {s['core']} | {s['fnolab']} | {s['small']} | {s['known']} | {s['emails']} | {s['admins']} | {s['join']} | {s['people']} |")
    lines.append(f"| **Total** | **{len(per_source)} sources** | **{tot['labs']}** | **{tot['core']}** | **{tot['fnolab']}** | **{tot['small']}** | **{tot['known']}** | **{tot['emails']}** | **{tot['admins']}** | **{tot['join']}** | **{tot['people']}** |")
    lines.append("")
    lines.append("## Notes & next priority")
    lines.append("")
    lines.append("- Strict Boston schema enforced: never infer a lab from a faculty title alone; cross-appointed Duke engineering faculty deduplicated across BME/ECE/MEMS/CS; NIEHS parent branches, core facilities, and consortia excluded from research-lab count.")
    lines.append("- Next batch priority: depth pass (People/Join discovery + eye-verified current-only rosters) on Batch 1 labs, plus Duke School of Medicine (Biochemistry, Neurobiology, MGM, Cell Biology), Duke Arts & Sciences (Biology, Chemistry, Physics), UNC-Chapel Hill (Genetics, Biochemistry, Pharmacology, CS, BME, Biology, Chemistry, Lineberger), NC State (CSC, ECE, MAE, CBE, Sciences), NCCU BRITE, EPA RTP, and RTI International.")
    lines.append("")

    out_path = OUT_DIR / "research-triangle-coverage.md"
    out_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"VALIDATED {tot['labs']} Research Triangle labs with 0 errors! Wrote {out_path}")
    print(f"Totals: labs={tot['labs']}, core={tot['core']}, fnolab={tot['fnolab']}, small={tot['small']}, known={tot['known']} ({pct:.1f}%), emails={tot['emails']}, admins={tot['admins']}, join={tot['join']}, people={tot['people']}")


if __name__ == "__main__":
    main()
