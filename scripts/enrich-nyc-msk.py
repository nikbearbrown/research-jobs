#!/usr/bin/env python3
"""Apply verified MSK name corrections and joining routes.

Usage from the repository root:
  python3 scripts/enrich-nyc-msk.py data/expansion/new-york/2026-12-29/msk-verified-changes.json
Then rebuild generated outputs with: python3 scripts/build.py
"""
import json, pathlib, sys

def main():
    root = pathlib.Path.cwd()
    source = root / "data" / "sources" / "msk-research-labs.json"
    evidence = json.loads(pathlib.Path(sys.argv[1]).read_text())
    raw = source.read_text()
    doc = json.loads(raw)
    labs = {lab["id"]: lab for lab in doc["labs"]}
    applied = 0
    for change in evidence["changes"]:
        lab = labs[change["id"]]
        for field, value in change["set"].items():
            current = lab.get(field)
            if current not in (change["before"][field], value):
                raise SystemExit(f"Conflict: {change['id']}.{field} is {current!r}; nothing written")
    for change in evidence["changes"]:
        lab = labs[change["id"]]
        lab.update(change["set"])
        note = f"Verified enrichment on {change['checked_on']} from {change['evidence_url']}: " + ", ".join(change["set"]) + "."
        if note not in (lab.get("notes") or ""):
            lab["notes"] = ((lab.get("notes") or "").rstrip() + " " + note).strip()
        applied += 1
    source.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n")
    print(f"Updated {applied} records in {source}")

if __name__ == "__main__":
    main()
