#!/usr/bin/env python3
"""Clean up LA Batch 4 per strict Boston schema quality check:
- Drop non-lab files (getty-research-institute, milken-institute, city-of-hope-beckman, kgi-research, carnegie-observatories)
- Filter ucla-statistics to PI-led named research labs only (drop teaching/consulting/non-PI centers)
- Filter csulb-research to named research labs with faculty contacts (drop instructional-only labs)
- Filter chapman-fowler-engineering to PI-led entries only (clean 'Dr.' prefix)
- Mark uci-physics, ucla-ece, usc-bisc faculty-directory-only entries as kind='faculty-no-lab' so they do not inflate research-lab counts
"""
import json
import re
from pathlib import Path
from bs4 import BeautifulSoup
from la_common import ROOT, slugify, load_cached_soup, update_target_status

CHECKED_ON = "2026-12-30"
SRC_DIR = ROOT / "data" / "sources"

# 1. Remove non-lab source JSONs and update targets.csv honestly
DROP_NON_LAB = {
    "getty-research-institute": ("todo", "Checked 2026-12-30: official Scholars & Projects page lists fellowships/grants rather than PI-led research labs; not counted as labs."),
    "milken-institute": ("todo", "Checked 2026-12-30: policy think tank centers without PI-led research lab listings; not counted as labs."),
    "city-of-hope-beckman": ("todo", "Checked 2026-12-30: official Beckman page lists 16 research departments; individual PI lab subpages not yet collected (departments not counted as labs)."),
    "kgi-research": ("todo", "Checked 2026-12-30: official page lists 4 institute centers without named PI lab rosters; not counted as labs."),
    "carnegie-observatories": ("todo", "Checked 2026-12-30: official research-areas page lists astronomy topics rather than PI-led labs; staff directory returned server error."),
}
for sid, (st, note) in DROP_NON_LAB.items():
    p = SRC_DIR / f"{sid}.json"
    if p.exists():
        p.unlink()
    update_target_status(sid, st, note)
    print(f"Dropped non-lab source {sid}.json -> targets.csv status={st}")

# 2. ucla-statistics: keep only the 4 PI-led named research labs
p = SRC_DIR / "ucla-statistics.json"
d = json.loads(p.read_text())
d["labs"] = [l for l in d["labs"] if l.get("pi_name") and l.get("kind") == "research-lab"]
p.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n")
update_target_status("ucla-statistics", "partial", f"{len(d['labs'])} PI-led named research labs (excluded teaching/consulting/non-PI centers) on {CHECKED_ON}")
print(f"ucla-statistics: kept {len(d['labs'])} PI-led labs")

# 3. csulb-research: keep only genuine research labs (exclude instructional/teaching labs) and extract faculty contacts
listing_url = "https://www.csulb.edu/hung-family-college-of-engineering/mechanical-aerospace-engineering/mae-labs"
soup = load_cached_soup(listing_url)
main = soup.find("main") or soup.body
csulb_labs = []
EXCLUDE_CSULB = ("instructional", "materials lab and thermodynamics", "denso design", "product development lab", "helpful links", "contact")
for h2 in main.find_all("h2"):
    title = re.sub(r"\s+", " ", h2.get_text(" ", strip=True))
    if not title or any(ex in title.lower() for ex in EXCLUDE_CSULB):
        continue
    loc_m = re.search(r"\(([A-Z0-9\-]+)\)", title)
    location = f"CSULB {loc_m.group(1)}, Long Beach, CA" if loc_m else "Long Beach, CA"
    clean_title = re.sub(r"\s*\([^)]+\)\s*$", "", title).strip()
    pi_name = None
    summary = None
    cur = h2.find_next_sibling()
    while cur and cur.name != "h2":
        txt = re.sub(r"\s+", " ", cur.get_text(" ", strip=True))
        if not pi_name and "contact:" in txt.lower():
            m = re.search(r"Contact:\s*([A-Z][a-zA-Z\.\- ]+?)(?:\s+or\s+|,|$)", txt)
            if m:
                pi_name = m.group(1).strip()
        if not summary and len(txt) >= 60 and not txt.lower().startswith("contact:"):
            summary = (txt[:280].rsplit(".", 1)[0] + ".") if len(txt) > 280 else txt
        cur = cur.find_next_sibling()
    if not pi_name:
        continue
    csulb_labs.append({
        "id": f"csulb-mae-{slugify(clean_title)}",
        "kind": "research-lab",
        "lab_name": clean_title,
        "pi_name": pi_name,
        "pi_title": "Faculty, Mechanical and Aerospace Engineering",
        "pi_email": None,
        "accepting_grad_students": None,
        "lab_website": listing_url,
        "location": location,
        "phone": None,
        "admin_name": None,
        "admin_email": None,
        "research_summary": summary,
        "member_count": None,
        "member_breakdown": None,
        "members_page_url": None,
        "join_page_url": None,
        "join_notes": None,
        "profile_url": listing_url,
        "notes": f"Collected from official CSULB MAE Labs page ({listing_url}) on {CHECKED_ON}; instructional-only labs excluded; member_count null."
    })
out_csulb = {
    "id": "csulb-research",
    "institution": "California State University, Long Beach",
    "unit": "College of Engineering — Mechanical and Aerospace Engineering Research Labs",
    "city": "Long Beach, CA",
    "checked_on": CHECKED_ON,
    "listing_urls": [listing_url],
    "labs": csulb_labs,
    "non_lab_people": [],
}
(SRC_DIR / "csulb-research.json").write_text(json.dumps(out_csulb, indent=2, ensure_ascii=False) + "\n")
update_target_status("csulb-research", "partial", f"{len(csulb_labs)} named research labs with faculty contacts (instructional labs excluded) on {CHECKED_ON}")
print(f"csulb-research: kept {len(csulb_labs)} research labs with PI contacts")

# 4. chapman-fowler-engineering: keep only PI-led entries, strip 'Dr. ' prefix, mark faculty-no-lab if no named lab
p = SRC_DIR / "chapman-fowler-engineering.json"
d = json.loads(p.read_text())
cleaned_chapman = []
seen_c = set()
for l in d["labs"]:
    if not l.get("pi_name"):
        continue
    pi = re.sub(r"^(Dr\.?|Prof\.?)\s+", "", l["pi_name"]).strip()
    lid = f"chapman-fowler-{slugify(pi)}"
    if lid in seen_c:
        continue
    seen_c.add(lid)
    l["id"] = lid
    l["pi_name"] = pi
    l["kind"] = "faculty-no-lab"
    l["lab_name"] = f"{pi} (Fowler Engineering faculty research)"
    l["notes"] = f"Official Chapman Fowler School faculty research topic contact ({d['listing_urls'][0]}) on {CHECKED_ON}; marked faculty-no-lab because page lists faculty contacts by topic rather than named labs; member_count null."
    cleaned_chapman.append(l)
d["labs"] = cleaned_chapman
p.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n")
update_target_status("chapman-fowler-engineering", "partial", f"{len(cleaned_chapman)} faculty research contacts (marked faculty-no-lab; no named labs on listing) on {CHECKED_ON}")
print(f"chapman-fowler-engineering: {len(cleaned_chapman)} faculty-no-lab entries")

# 5. uci-physics, ucla-ece, usc-bisc: mark directory-only faculty entries as kind='faculty-no-lab' so they do not inflate research-lab counts
for sid in ("uci-physics", "ucla-ece", "usc-bisc"):
    p = SRC_DIR / f"{sid}.json"
    d = json.loads(p.read_text())
    for l in d["labs"]:
        l["kind"] = "faculty-no-lab"
        l["lab_name"] = f"{l['pi_name']} ({d['unit']} faculty)"
        l["notes"] = f"Collected from official {d['institution']} {d['unit']} faculty directory on {CHECKED_ON}; marked faculty-no-lab because listing page does not name an individual lab/group; member_count null."
    p.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n")
    update_target_status(sid, "partial", f"{len(d['labs'])} faculty directory entries marked faculty-no-lab (no lab names on listing) on {CHECKED_ON}")
    print(f"{sid}: marked {len(d['labs'])} entries as faculty-no-lab")
