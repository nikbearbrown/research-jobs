#!/usr/bin/env python3
"""Extract candidate rosters from remaining university people pages (120..260), strict 1 req/host."""
import json
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path("/workspace/research-jobs")
sys.path.insert(0, str(ROOT / "scripts"))
from extract_rt_rosters import extract_current_members

SOURCES_DIR = ROOT / "data" / "sources"
sids = [
    "duke-bme", "duke-ece", "duke-mems", "duke-biology", "duke-chemistry",
    "duke-neurobiology", "duke-mgm",
    "unc-biology", "unc-cs", "unc-chemistry", "unc-pharmacology", "unc-biochemistry-biophysics",
    "ncsu-csc", "ncsu-chemistry", "ncsu-ece", "ncsu-cbe", "ncsu-physics", "ncsu-mae", "ncsu-biology",
]
jobs = []
for sid in sids:
    p = SOURCES_DIR / f"{sid}.json"
    if not p.exists():
        continue
    d = json.loads(p.read_text(encoding="utf-8"))
    for lab in d["labs"]:
        if lab["kind"] == "research-lab" and lab.get("members_page_url") and lab.get("member_count") is None:
            jobs.append((sid, lab["id"], lab["lab_name"], lab.get("pi_name"), lab["members_page_url"]))

sub = jobs[120:260]
print(f"Checking {len(sub)} more university people pages (UNC + NC State)...", flush=True)
cands = []
with ThreadPoolExecutor(max_workers=8) as ex:
    futs = {ex.submit(extract_current_members, url, pi): (sid, lid, lname, pi, url) for sid, lid, lname, pi, url in sub}
    for f in as_completed(futs):
        sid, lid, lname, pi, url = futs[f]
        try:
            r = f.result()
            if r:
                cands.append({"source": sid, "id": lid, "lab_name": lname, "pi": pi, "url": url, **r})
        except Exception:
            pass

out_path = ROOT / "data/expansion/research-triangle/2026-12-30/rosters-for-review-b.json"
out_path.write_text(json.dumps(cands, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print(f"Found {len(cands)} more candidate rosters:")
for c in cands:
    names = c["names"]
    print(f"  {c['id']:40s} | n={len(names):2d} | pi={str(c['pi_present']):5s} | {names[:6]}")
