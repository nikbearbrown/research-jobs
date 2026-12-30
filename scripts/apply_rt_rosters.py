#!/usr/bin/env python3
"""Apply eye-verified current-only rosters to Research Triangle sources, dedupe shared lab_websites, and mark research-triangle partial in regions.csv."""
import json
import re
from pathlib import Path

ROOT = Path("/workspace/research-jobs")
SOURCES_DIR = ROOT / "data" / "sources"
REV_A = ROOT / "data/expansion/research-triangle/2026-12-30/rosters-for-review.json"
REV_B = ROOT / "data/expansion/research-triangle/2026-12-30/rosters-for-review-b.json"

REJECT_IDS = {
    "duke-ece-shaundra-daily",
    "duke-chemistry-michael-c-fitzgerald",
    "unc-biology-eric-hastie",
    "unc-biology-kerry-s-bloom",
    "unc-biology-elaine-yeh",
    "unc-chemistry-josh-chen",
    "unc-chemistry-michel-gagn",
    "unc-cs-jim-shaw",
    "ncsu-cbe-gregory-mckenna",
    "ncsu-mae-jie-yin",
    # Duplicate / emeritus records to remove below
    "duke-biology-steve-nowicki-emeritus",
    "duke-biology-justin-wright-emeritus",
    "duke-biology-kathleen-pryer-emeritus",
    "duke-biology-steven-b-haase",
    "duke-biology-gregory-allan-wray",
    "duke-biology-jolanta-maria-miadlikowska",
    "ncsu-ece-james-reynolds",
}

NOISE_ITEM_RE = re.compile(
    r"^(postdoctoral|post\s*doctoral|post-doctoral|post\s*docs?|principle\s+investigator|primary\s+investigator|"
    r"principal\s+investigator|assistant\s+professor|associate\s+professor|visiting\s+scholar|past\s+visitors?|"
    r"favorite\s+polymer|johns\s+hopkins|playing\s+jungle\s+speed|haven\s+trained|fred\s+eshelman|"
    r"graduate\s+students?|undergraduate\s+students?|research\s+staff|lab\s+staff|staff\s+scientists?|"
    r"phd\s+students?|ph\.d\.\s+students?|masters\s+students?|rotations?|collaborators?|visitors?)$",
    re.I
)

# 1. Remove confirmed duplicate/emeritus records from duke-biology and ncsu-ece
DROP_DUPES = {
    "duke-biology": {
        "duke-biology-steve-nowicki-emeritus",
        "duke-biology-justin-wright-emeritus",
        "duke-biology-kathleen-pryer-emeritus",
        "duke-biology-steven-b-haase",
        "duke-biology-gregory-allan-wray",
        "duke-biology-jolanta-maria-miadlikowska",
    },
    "ncsu-ece": {
        "ncsu-ece-james-reynolds",
    },
}
for sid, drops in DROP_DUPES.items():
    p = SOURCES_DIR / f"{sid}.json"
    d = json.loads(p.read_text(encoding="utf-8"))
    before = len(d["labs"])
    d["labs"] = [l for l in d["labs"] if l["id"] not in drops]
    p.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Cleaned {sid}: {before} -> {len(d['labs'])} records (removed {before - len(d['labs'])} dupes/emeriti)")

# 2. Load candidate rosters and apply eye-verified counts
cands = json.loads(REV_A.read_text(encoding="utf-8")) + json.loads(REV_B.read_text(encoding="utf-8"))
by_source = {}
for c in cands:
    lid = c["id"]
    if lid in REJECT_IDS:
        continue
    raw_names = c.get("names") or []
    clean_names = []
    for nm in raw_names:
        s = re.sub(r"\s*(Postdoctoral\s+Researcher|Principle\s+Investigator|Professor)\s*$", "", nm, flags=re.I).strip()
        s = re.sub(r"^Professor\s+", "", s, flags=re.I).strip()
        if not s or NOISE_ITEM_RE.match(s):
            continue
        if s not in clean_names:
            clean_names.append(s)
    if len(clean_names) < 2:
        continue
    pi_present = c.get("pi_present", False)
    count = len(clean_names) if pi_present else len(clean_names) + 1
    note = (
        f"Eye-verified current members on lab people page: {count} total incl. PI (alumni/former excluded)"
        if pi_present else
        f"Eye-verified current members on lab people page: {count} total (PI + {len(clean_names)} listed current members; alumni/former excluded)"
    )
    by_source.setdefault(c["source"], {})[lid] = (count, note)

applied = 0
small_cnt = 0
for sid, mapping in by_source.items():
    p = SOURCES_DIR / f"{sid}.json"
    if not p.exists():
        continue
    d = json.loads(p.read_text(encoding="utf-8"))
    for lab in d["labs"]:
        if lab["id"] in mapping:
            cnt, note = mapping[lab["id"]]
            lab["member_count"] = cnt
            lab["member_breakdown"] = note
            applied += 1
            if cnt <= 10:
                small_cnt += 1
    p.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

print(f"Applied {applied} eye-verified current-only lab rosters ({small_cnt} verified small labs <=10).")

# 3. Mark research-triangle as partial in data/regions.csv (preserve exact CRLF and quoting — single-row diff!)
reg_path = ROOT / "data" / "regions.csv"
raw_bytes = reg_path.read_bytes()
has_crlf = b"\r\n" in raw_bytes
lines = raw_bytes.decode("utf-8").splitlines()
new_lines = []
changed = 0
for line in lines:
    if line.startswith("6,research-triangle,"):
        # Replace ,in-progress,gronk,2026-12-30, with ,partial,gronk,2026-12-30,
        updated = line.replace(",in-progress,gronk,", ",partial,gronk,", 1)
        if updated != line:
            changed += 1
        new_lines.append(updated)
    else:
        new_lines.append(line)
sep = "\r\n" if has_crlf else "\n"
reg_path.write_bytes((sep.join(new_lines) + sep).encode("utf-8"))
print(f"Updated data/regions.csv (CRLF={has_crlf}, rows_changed={changed})")
