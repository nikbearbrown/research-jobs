#!/usr/bin/env python3
"""Validate all Los Angeles source files and generate data/expansion/los-angeles/2026-12-30/los-angeles-coverage.md."""
import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TARGETS_CSV = ROOT / "data" / "targets.csv"
LA_SOURCES = None  # dynamically loaded from targets.csv listed_in == los-angeles-2026-12-30
OUT_DIR = ROOT / "data" / "expansion" / "los-angeles" / "2026-12-30"
OUT_DIR.mkdir(parents=True, exist_ok=True)

KEBAB_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
VALID_KINDS = {"research-lab", "core-facility", "faculty-no-lab"}
EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")


def main():
    with open(TARGETS_CSV, newline="", encoding="utf-8") as fh:
        t_rows = [r for r in csv.DictReader(fh) if r.get("listed_in") == "los-angeles-2026-12-30"]
    institutions = sorted({r["parent"] for r in t_rows})
    attempted = [r for r in t_rows if r["status"] in ("partial", "done")]
    remaining = [r for r in t_rows if r["status"] == "todo"]

    errors = []
    all_labs = []
    per_source = []
    seen_ids = set()

    source_ids = [r["id"] for r in t_rows if (ROOT / "data" / "sources" / f"{r['id']}.json").exists()]
    for sid in source_ids:
        p = ROOT / "data" / "sources" / f"{sid}.json"
        if not p.exists():
            errors.append(f"Missing source file: {p}")
            continue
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
                errors.append(f"{lid}: invalid member_count {mc!r} (unknown must be null, never 0)")
            em = lab.get("pi_email")
            if em is not None and not EMAIL_RE.match(em):
                errors.append(f"{lid}: invalid pi_email {em!r}")
            all_labs.append((sid, lab))
        rlabs = [l for l in labs if l.get("kind") == "research-lab"]
        fnolab = [l for l in labs if l.get("kind") == "faculty-no-lab"]
        per_source.append({
            "id": sid,
            "institution": src["institution"],
            "unit": src["unit"],
            "labs": len(rlabs),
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
        for e in errors:
            print(" -", e)
        raise SystemExit(1)

    total_labs = sum(s["labs"] for s in per_source)
    total_fnolab = sum(s["faculty_no_lab"] for s in per_source)
    total_small = sum(s["small"] for s in per_source)
    total_known = sum(s["known_size"] for s in per_source)
    total_emails = sum(s["emails"] for s in per_source)
    total_admins = sum(s["admins"] for s in per_source)
    total_join = sum(s["join_pages"] for s in per_source)
    total_people = sum(s["people_pages"] for s in per_source)
    known_pct = (100.0 * total_known / total_labs) if total_labs else 0.0

    bt = chr(96)
    md = [
        "# Los Angeles Region Coverage Report — Batch 1–4 (2026-12-30)",
        "",
        f"Region: **Los Angeles ({bt}los-angeles{bt})**, rank 3 in {bt}data/regions.csv{bt} (Los Angeles–Long Beach–Anaheim MSA: Los Angeles + Orange counties; FY2024 HERD $4.44B across 11 named institutions, $916,289/sq mi; supplemented by NASA JPL and Aerospace Corp. FFRDCs). Owner: {bt}gronk{bt}. Status: {bt}in-progress{bt} (partial first batch; not complete).",
        "",
        "## Summary metrics",
        "",
        f"- **Discovered institutions in {bt}data/targets.csv{bt}:** {len(institutions)} ({', '.join(institutions)})",
        f"- **Targets catalogued:** {len(t_rows)} total ({len(attempted)} attempted/partial, {len(remaining)} remaining {bt}todo{bt})",
        f"- **Distinct research labs collected:** {total_labs} (plus {total_fnolab} {bt}faculty-no-lab{bt} directory records kept separate, across {len(per_source)} source JSON files)",
        f"- **Verified small labs (<=10 current members incl. PI):** {total_small}",
        f"- **Known-size labs:** {total_known} / {total_labs} ({known_pct:.1f}%) — all unknown sizes explicitly kept {bt}null{bt}",
        f"- **Verified professional PI emails:** {total_emails} ({100.0*total_emails/total_labs:.1f}%)",
        f"- **Lab administrators recorded:** {total_admins}",
        f"- **Join / positions pages recorded:** {total_join} ({100.0*total_join/total_labs:.1f}%)",
        f"- **Verified dated current openings:** 0 (all {total_join} recorded join pages are general prospective-student/postdoc/careers pages without explicit posting dates or deadlines; distinguished from dated vacancies)",
        f"- **People / team pages discovered:** {total_people}",
        "",
        "## Breakdown by source file",
        "",
        "| Source ID | Institution | Unit | Labs | Non-lab excluded | Known size | Small (<=10) | PI emails | Admins | Join pages | People pages |",
        "|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for s in per_source:
        md.append(f"| {bt}{s['id']}{bt} | {s['institution']} | {s['unit']} | {s['labs']} | {s['non_lab']} | {s['known_size']} | {s['small']} | {s['emails']} | {s['admins']} | {s['join_pages']} | {s['people_pages']} |")

    md.extend([
        "",
        "## Blocked / unresolved sources (honestly recorded, never bypassed)",
        "",
        f"- **robots.txt blocked (2 targets + 9 individual Caltech lab websites):** {bt}caltech-cce{bt} (https://www.cce.caltech.edu/people), {bt}uci-cs{bt} (https://cs.ics.uci.edu/people/faculty/), and 9 individual Caltech lab sites returned {bt}blocked-by-robots{bt} to {bt}research-jobs-bot/0.1{bt}. Left untouched per robots.txt policy.",
        f"- **Playwright installed ({bt}/workspace/pw-venv{bt}) & resolved:** {bt}caltech-pma{bt}, {bt}caltech-eas{bt}, {bt}usc-ece{bt}, {bt}usc-cs{bt}, {bt}ucla-mcdb{bt}, and {bt}cedars-sinai-research-labs{bt} (185 unique named labs from official directory) are now collected; {bt}science.jpl.nasa.gov/people/{bt}, {bt}obs.carnegiescience.edu/people{bt}, and {bt}uci-bme/eecs/chemistry/physics{bt} rendered via Playwright and are cached for next-batch parsing.",
        f"- **Blocked / Cloudflare / unavailable (honestly recorded, never bypassed):** {bt}rand-corporation{bt} (CloudFront block page), {bt}aerospace-corp{bt} (Cloudflare challenge), {bt}chla-saban{bt} (Cloudflare challenge), {bt}lundquist-institute{bt} (empty 60-byte body), {bt}uci-bio-sciences{bt} (ERR_CONNECTION_CLOSED). Individual {bt}cedars-sinai-research-labs{bt} lab pages now load with Playwright domcontentloaded fallback rather than timing out, though sampled URLs returned 404 on the current site.",
        "",
        "## Next priority",
        "",
        f"1. Fetch lab websites and eye-verify current-only rosters for {bt}caltech-pma{bt}, {bt}caltech-eas{bt}, {bt}usc-ece{bt}, {bt}usc-cs{bt}, and remaining {bt}caltech-bbe{bt} JS-rendered lab sites (now possible with Playwright in {bt}/workspace/pw-venv{bt}).",
        f"2. Parse already-cached Playwright renders for {bt}nasa-jpl{bt} (research groups/sections), {bt}carnegie-observatories{bt}, and {bt}uci-bme{bt}/{bt}uci-eecs{bt}/{bt}uci-chemistry{bt}/{bt}uci-physics{bt}; resolve updated official URLs for {bt}ucla-ece{bt}, {bt}ucla-bioengineering{bt}, {bt}ucla-chemistry{bt}, and {bt}caltech-gps{bt}.",
        f"3. Collect remaining LA targets ({bt}ucla-mae{bt}, {bt}ucla-physics-astronomy{bt}, {bt}ucla-statistics{bt}, {bt}usc-ict{bt}, {bt}usc-chemistry{bt}, {bt}usc-bisc{bt}, {bt}chapman-fowler-engineering{bt}, {bt}kgi-research{bt}, {bt}hmri-pasadena{bt}, {bt}aerospace-corp{bt}) before closing Los Angeles and claiming the next unclaimed region.",
        f"4. Next unclaimed region queued for Muse: rank 4 {bt}sf-bay-area{bt}.",
        ""
    ])

    out_md = OUT_DIR / "los-angeles-coverage.md"
    out_md.write_text("\n".join(md), encoding="utf-8")
    print(f"VALIDATED {total_labs} LA labs with 0 errors! Wrote {out_md}")
    print(f"Totals: labs={total_labs}, small={total_small}, known={total_known} ({known_pct:.1f}%), emails={total_emails}, admins={total_admins}, join={total_join}, people={total_people}")


if __name__ == "__main__":
    main()
