#!/usr/bin/env python3
"""Build SF Bay Area batch 2D sources:
1. stanford-chemistry (https://chemistry.stanford.edu/people/faculty)
2. stanford-med-genetics (A-E, F-L, M-Z)
3. arc-institute (Core Investigators at Arc Palo Alto HQ)
4. stanford-cs (faculty listing + Stanford Profiles explicit Lab/Group links)
Plus mark stanford-med-dbds as blocked (WAF challenge).
"""
import csv
import json
import re
import sys
from pathlib import Path
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup

ROOT = Path("/workspace/research-jobs")
sys.path.insert(0, str(ROOT / "scripts"))
from fetch import fetch

TODAY = "2026-12-30"
EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")

def slugify(s: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", s.lower().strip())
    return s.strip("-")

def norm_name(name: str | None) -> str:
    if not name:
        return ""
    n = re.sub(r",\s*(Ph\.?D\.?|M\.?D\.?|D\.?Phil\.?|M\.?P\.?H\.?|Sc\.?D\.?|MS|MBA|RN|PharmD).*$", "", name, flags=re.I)
    n = re.sub(r"\b[A-Z]\.\s*", "", n)
    parts = [p for p in re.sub(r"[^a-z\s]", "", n.lower()).split() if p]
    return f"{parts[0]} {parts[-1]}" if len(parts) >= 2 else " ".join(parts)

def norm_url(url: str | None) -> str:
    if not url:
        return ""
    p = urlparse(url.lower().strip())
    return f"{p.netloc.removeprefix('www.')}{p.path.rstrip('/')}"

def clean_one_sentence(text: str, max_len: int = 240) -> str | None:
    if not text:
        return None
    t = " ".join(text.split())
    if not t or len(t) < 20:
        return None
    m = re.match(r"^(.+?[.!?])(?:\s|$)", t)
    s = m.group(1) if m else t
    if len(s) > max_len:
        s = s[:max_len - 1].rsplit(" ", 1)[0] + "."
    return s

def make_lab(lid, kind="research-lab", **kw):
    base = {
        "id": lid, "kind": kind, "lab_name": None, "pi_name": None, "pi_title": None,
        "pi_email": None, "accepting_grad_students": None, "lab_website": None,
        "location": None, "phone": None, "admin_name": None, "admin_email": None,
        "research_summary": None, "member_count": None, "member_breakdown": None,
        "members_page_url": None, "join_page_url": None, "join_notes": None,
        "profile_url": None, "notes": None,
    }
    base.update(kw)
    return base

def is_non_lab_url(url: str) -> bool:
    low = url.lower()
    bad = [
        "profiles.stanford.edu", "profiles.ucsf.edu", "scholar.google", "orcid.org",
        "pubmed", "ncbi.nlm.nih.gov", "biorxiv.org", "medrxiv.org", "arxiv.org",
        "twitter.com", "x.com", "linkedin.com", "facebook.com", "instagram.com",
        "youtube.com", "wikipedia.org", "bsky.app", "dx.doi.org", "doi.org",
        "mailto:", "tel:", "calendar.google", "give.", "giving.", "accessibility",
        "terms.html", "copyright", "intranet/",
    ]
    return any(b in low for b in bad)

# Load all existing SF sources for cross-appointment dedupe
loaded_sources = {}
by_pi = {}
by_url = {}
dirty_sources = set()

with open(ROOT / "data" / "targets.csv", newline="", encoding="utf-8") as fh:
    sf_sids = [r["id"] for r in csv.DictReader(fh) if r.get("listed_in") == "sf-bay-area-2026-12-30"]

def index_source(sid, data):
    loaded_sources[sid] = data
    for lab in data.get("labs", []):
        nn = norm_name(lab.get("pi_name"))
        if nn and nn not in by_pi:
            by_pi[nn] = (sid, lab)
        nu = norm_url(lab.get("lab_website"))
        if nu and nu not in by_url:
            by_url[nu] = (sid, lab)

for sid in sf_sids:
    p = ROOT / "data" / "sources" / f"{sid}.json"
    if p.exists():
        index_source(sid, json.loads(p.read_text()))

def find_existing(pi_name, lab_website):
    nu = norm_url(lab_website)
    if nu and nu in by_url:
        return by_url[nu]
    nn = norm_name(pi_name)
    if nn and nn in by_pi:
        return by_pi[nn]
    return None

def note_affiliation(sid, lab, tag: str, extra_website: str | None = None):
    notes = lab.get("notes") or ""
    if tag not in notes:
        lab["notes"] = (notes + f" Also affiliated with {tag}.").strip()
        dirty_sources.add(sid)
    if extra_website and not lab.get("lab_website") and lab.get("kind") == "faculty-no-lab":
        lab["lab_website"] = extra_website
        lab["kind"] = "research-lab"
        if not lab.get("lab_name") and lab.get("pi_name"):
            lab["lab_name"] = f"{lab['pi_name'].split()[-1]} Lab"
        dirty_sources.add(sid)

# ============================================================
# 1. STANFORD CHEMISTRY
# ============================================================
print("=== 1. Building stanford-chemistry ===")
chem_url = "https://chemistry.stanford.edu/people/faculty"
res = fetch(chem_url)
soup = BeautifulSoup(res["html"], "lxml")
main = soup.find("main") or soup
SKIP = {"faculty", "emeriti-faculty", "courtesy-faculty", "lecturers", "staff", "graduate-students", "postdocs", "alumni"}
profiles = []
seen_p = set()
for a in main.find_all("a", href=True):
    h = urljoin(chem_url, a["href"]).split("#")[0].rstrip("/")
    t = " ".join(a.get_text(" ", strip=True).split())
    parts = [p for p in urlparse(h).path.split("/") if p]
    if len(parts) == 2 and parts[0] == "people" and parts[1] not in SKIP and t and h not in seen_p:
        seen_p.add(h)
        profiles.append((h, t))

chem_labs = []
chem_deduped = 0
seen_ids = set()
for purl, raw_name in profiles:
    try:
        r = fetch(purl)
        if r.get("status", 0) >= 400:
            continue
        s = BeautifulSoup(r["html"], "lxml")
        m = s.find("main") or s
        pi_name = re.sub(r",\s*(Ph\.?D\.?|M\.?D\.?).*$", "", raw_name).strip()
        if not pi_name or len(pi_name) > 80:
            continue
        pi_email = None
        for a in m.find_all("a", href=True):
            if a["href"].lower().startswith("mailto:"):
                cand = a["href"][7:].split("?")[0].strip()
                if EMAIL_RE.match(cand):
                    pi_email = cand
                    break
        lab_website = None
        lab_name = None
        for a in m.find_all("a", href=True):
            t = " ".join(a.get_text(" ", strip=True).split())
            h = urljoin(purl, a["href"]).strip()
            if h.startswith("http") and "chemistry.stanford.edu" not in h and not is_non_lab_url(h):
                tl = t.lower()
                if any(k in (tl + " " + h.lower()) for k in ["lab", "group", "research", "website", slugify(pi_name.split()[-1])]):
                    lab_website = h
                    if any(k in tl for k in ["lab", "group", "laboratory"]) and tl not in ("lab website", "research group", "group website") and len(t) < 80:
                        lab_name = t
                    else:
                        lab_name = f"{pi_name.split()[-1]} Lab"
                    break
        hit = find_existing(pi_name, lab_website)
        if hit:
            note_affiliation(hit[0], hit[1], "Stanford Department of Chemistry", lab_website)
            chem_deduped += 1
            continue
        lines = [ln.strip() for ln in m.get_text("\n", strip=True).splitlines() if ln.strip() and ln.strip() != "Main content start"]
        pi_title = None
        summary = None
        for ln in lines[1:8]:
            if re.search(r"\b(Professor|Chair|Director|Fellow)\b", ln) and len(ln) < 180 and not pi_title:
                pi_title = ln
            elif len(ln) > 70 and not summary and not ln.startswith("http"):
                summary = clean_one_sentence(ln)
        lid = f"stanford-chemistry-{slugify(pi_name)}"
        if lid in seen_ids:
            continue
        seen_ids.add(lid)
        kind = "research-lab" if lab_website else "faculty-no-lab"
        chem_labs.append(make_lab(
            lid, kind=kind,
            lab_name=lab_name if kind == "research-lab" else None,
            pi_name=pi_name, pi_title=pi_title, pi_email=pi_email,
            lab_website=lab_website, location="Stanford, CA",
            research_summary=summary, profile_url=purl,
            notes=f"Collected from official Stanford Chemistry faculty profile ({TODAY}); explicit lab/group link verified." if kind == "research-lab" else "No explicit lab/group website linked on Stanford Chemistry faculty profile.",
        ))
    except Exception as e:
        print(f"  CHEM ERR {purl}: {e}")

chem_src = {
    "id": "stanford-chemistry", "institution": "Stanford University",
    "unit": "Department of Chemistry", "category": "university-dept",
    "city": "Stanford, CA", "checked_on": TODAY,
    "listing_urls": [chem_url], "labs": chem_labs, "non_lab_people": [],
}
(ROOT / "data" / "sources" / "stanford-chemistry.json").write_text(json.dumps(chem_src, indent=2) + "\n")
index_source("stanford-chemistry", chem_src)
print(f"  stanford-chemistry: {sum(1 for l in chem_labs if l['kind']=='research-lab')} research-labs, {sum(1 for l in chem_labs if l['kind']=='faculty-no-lab')} faculty-no-lab, deduped={chem_deduped}")

# ============================================================
# 2. STANFORD MED GENETICS (A-E, F-L, M-Z)
# ============================================================
print("=== 2. Building stanford-med-genetics ===")
gen_urls = [
    "https://med.stanford.edu/genetics/people/Faculty1/Faculty1.html",
    "https://med.stanford.edu/genetics/people/Faculty1/genetics-faculty-f---l.html",
    "https://med.stanford.edu/genetics/people/Faculty1/genetics-faculty-m-z.html",
]
gen_labs = []
gen_deduped = 0
seen_ids = set()
for gu in gen_urls:
    r = fetch(gu)
    if r.get("status", 0) >= 400:
        continue
    s = BeautifulSoup(r["html"], "lxml")
    m = s.find("main") or s
    # Each faculty block has a med.stanford.edu/profiles/... link and often a "More about ... Lab" link right after it
    anchors = m.find_all("a", href=True)
    for idx, a in enumerate(anchors):
        h = urljoin(gu, a["href"]).strip()
        t = " ".join(a.get_text(" ", strip=True).split())
        if "med.stanford.edu/profiles/" not in h or not t or len(t) > 70:
            continue
        pi_name = re.sub(r",\s*(Ph\.?D\.?|M\.?D\.?|MS|MPH|DPhil).*$", "", t, flags=re.I).strip()
        if not pi_name:
            continue
        # Look ahead 1-3 anchors for "More about ... Lab"
        lab_website = None
        lab_name = None
        for nxt in anchors[idx+1:idx+4]:
            nt = " ".join(nxt.get_text(" ", strip=True).split())
            nh = urljoin(gu, nxt["href"]).strip().rstrip("%20").strip()
            if "med.stanford.edu/profiles/" in nh:
                break
            if re.search(r"\b(Lab|Group|Laboratory)\b", nt, re.I) and "MS Program" not in nt:
                lab_website = nh
                m_ln = re.search(r"(?:More about\s+)?(.+?\b(?:Lab|Group|Laboratory))", nt, re.I)
                lab_name = m_ln.group(1).strip() if m_ln else f"{pi_name.split()[-1]} Lab"
                break
        hit = find_existing(pi_name, lab_website)
        if hit:
            note_affiliation(hit[0], hit[1], "Stanford Department of Genetics", lab_website)
            gen_deduped += 1
            continue
        lid = f"stanford-med-genetics-{slugify(pi_name)}"
        if lid in seen_ids:
            continue
        seen_ids.add(lid)
        kind = "research-lab" if lab_website else "faculty-no-lab"
        gen_labs.append(make_lab(
            lid, kind=kind,
            lab_name=lab_name if kind == "research-lab" else None,
            pi_name=pi_name, lab_website=lab_website,
            location="Stanford, CA", profile_url=h,
            notes=f"Collected from official Stanford Medicine Department of Genetics faculty directory ({TODAY}); explicit Lab link verified." if kind == "research-lab" else "No Lab link listed on Stanford Genetics faculty directory.",
        ))

gen_src = {
    "id": "stanford-med-genetics", "institution": "Stanford University",
    "unit": "Department of Genetics (School of Medicine)", "category": "university-dept",
    "city": "Stanford, CA", "checked_on": TODAY,
    "listing_urls": gen_urls, "labs": gen_labs, "non_lab_people": [],
}
(ROOT / "data" / "sources" / "stanford-med-genetics.json").write_text(json.dumps(gen_src, indent=2) + "\n")
index_source("stanford-med-genetics", gen_src)
print(f"  stanford-med-genetics: {sum(1 for l in gen_labs if l['kind']=='research-lab')} research-labs, {sum(1 for l in gen_labs if l['kind']=='faculty-no-lab')} faculty-no-lab, deduped={gen_deduped}")

# ============================================================
# 3. ARC INSTITUTE (Core Investigators at Arc Palo Alto HQ)
# ============================================================
print("=== 3. Building arc-institute ===")
arc_url = "https://arcinstitute.org/programs/core-investigators"
res = fetch(arc_url)
soup = BeautifulSoup(res["html"], "lxml")
lines = [ln.strip() for ln in soup.get_text("\n", strip=True).splitlines() if ln.strip()]
arc_labs = []
arc_deduped = 0
seen_ids = set()
# Find "Meet our Core Investigators" section: pairs of (Name, Title containing Core Investigator)
start_i = 0
for i, ln in enumerate(lines):
    if ln == "Meet our Core Investigators":
        start_i = i + 1
        break
i = start_i
while i < len(lines) - 1:
    name = lines[i]
    title = lines[i + 1]
    if "Core Investigator" in title and len(name) < 50:
        pi_name = name
        hit = find_existing(pi_name, None)
        if hit:
            note_affiliation(hit[0], hit[1], "Arc Institute (Core Investigator)")
            arc_deduped += 1
        else:
            lid = f"arc-institute-{slugify(pi_name)}"
            if lid not in seen_ids:
                seen_ids.add(lid)
                arc_labs.append(make_lab(
                    lid, kind="research-lab",
                    lab_name=f"{pi_name.split()[-1]} Lab",
                    pi_name=pi_name, pi_title=title,
                    location="Palo Alto, CA",
                    profile_url=arc_url,
                    notes=f"Arc Institute Core Investigator running an independent research lab at Arc headquarters in Palo Alto ({TODAY}); Innovation Investigators excluded to avoid double-counting university labs.",
                ))
        i += 2
    else:
        if name in ("Technology Centers", "Programs", "Careers", "About", "Join Us"):
            break
        i += 1

arc_src = {
    "id": "arc-institute", "institution": "Arc Institute",
    "unit": "Core Investigators", "category": "research-institute",
    "city": "Palo Alto, CA", "checked_on": TODAY,
    "listing_urls": [arc_url], "labs": arc_labs, "non_lab_people": [],
}
(ROOT / "data" / "sources" / "arc-institute.json").write_text(json.dumps(arc_src, indent=2) + "\n")
index_source("arc-institute", arc_src)
print(f"  arc-institute: {len(arc_labs)} research-labs, deduped={arc_deduped}")

# ============================================================
# 4. STANFORD CS (faculty listing + Stanford Profiles explicit Lab/Group links)
# ============================================================
print("=== 4. Building stanford-cs ===")
cs_url = "https://cs.stanford.edu/people-cs/faculty-name"
res = fetch(cs_url)
soup = BeautifulSoup(res["html"], "lxml")
main = soup.find("main") or soup
cs_people = []
seen_p = set()
for a in main.find_all("a", href=True):
    href = a["href"]
    txt = " ".join(a.get_text(" ", strip=True).split())
    if "/people/" in href and txt and len(txt) < 60 and href not in seen_p:
        slug = href.rstrip("/").split("/")[-1]
        if slug in ("faculty", "staff", "lecturers", "emeriti"):
            continue
        seen_p.add(href)
        # Get title right after link if present
        parent = a.find_parent(["div", "li", "article"])
        p_lines = [ln.strip() for ln in parent.get_text("\n", strip=True).splitlines() if ln.strip()] if parent else []
        title = p_lines[1] if len(p_lines) > 1 and p_lines[0] == txt and len(p_lines[1]) < 240 else None
        cs_people.append((txt, slug, title))

cs_labs = []
cs_deduped = 0
seen_ids = set()
for raw_name, slug, pi_title in cs_people:
    pi_name = re.sub(r",\s*(Ph\.?D\.?|M\.?D\.?).*$", "", raw_name).strip()
    if not pi_name:
        continue
    # Check if already in stanford-ee / stanford-bioengineering / etc.
    hit = find_existing(pi_name, None)
    if hit:
        note_affiliation(hit[0], hit[1], "Stanford Department of Computer Science")
        cs_deduped += 1
        continue
    # Check title for explicit named lab (e.g. "Director, Stanford Translational AI (STAI) Lab")
    lab_name = None
    lab_website = None
    prof_url = f"https://profiles.stanford.edu/{slug}"
    if pi_title:
        m_ln = re.search(r"(?:Director|Lead|Head),?\s+(?:of\s+)?(?:the\s+)?([A-Z][A-Za-z0-9 &()'-]+?\b(?:Lab|Laboratory|Group))\b", pi_title)
        if m_ln:
            lab_name = m_ln.group(1).strip()
    # Fetch profiles.stanford.edu/<slug> to look for explicit Lab/Group link (only when named Lab/Group in link text or URL)
    try:
        rp = fetch(prof_url)
        if rp.get("status", 0) < 400 and rp.get("html"):
            sp = BeautifulSoup(rp["html"], "lxml")
            for a in sp.find_all("a", href=True):
                t = " ".join(a.get_text(" ", strip=True).split())
                h = a["href"].strip()
                if not h.startswith("http") or is_non_lab_url(h):
                    continue
                tl = t.lower()
                hl = h.lower()
                if any(k in tl for k in ["lab", "group", "laboratory"]) and not any(k in tl for k in ["slac", "accessibility", "terms"]):
                    lab_website = h
                    if not lab_name:
                        lab_name = t if len(t) < 80 and tl not in ("lab", "lab website", "research group", "group website") else f"{pi_name.split()[-1]} Lab"
                    break
                if any(k in hl for k in ["lab.stanford.edu", "/group/", "lab.org", "lab.io", "lab.ai", "lab.github.io"]):
                    lab_website = h
                    if not lab_name:
                        lab_name = f"{pi_name.split()[-1]} Lab"
                    break
    except Exception:
        pass
    lid = f"stanford-cs-{slugify(pi_name)}"
    if lid in seen_ids:
        continue
    seen_ids.add(lid)
    kind = "research-lab" if (lab_website or lab_name) else "faculty-no-lab"
    cs_labs.append(make_lab(
        lid, kind=kind,
        lab_name=lab_name if kind == "research-lab" else None,
        pi_name=pi_name, pi_title=pi_title,
        lab_website=lab_website, location="Stanford, CA",
        profile_url=prof_url,
        notes=f"Collected from official Stanford CS faculty directory + Stanford Profiles ({TODAY}); explicit Lab/Group verified." if kind == "research-lab" else "No explicit Lab/Group website or named lab on Stanford CS directory or Stanford Profiles.",
    ))

cs_src = {
    "id": "stanford-cs", "institution": "Stanford University",
    "unit": "Department of Computer Science", "category": "university-dept",
    "city": "Stanford, CA", "checked_on": TODAY,
    "listing_urls": [cs_url], "labs": cs_labs, "non_lab_people": [],
}
(ROOT / "data" / "sources" / "stanford-cs.json").write_text(json.dumps(cs_src, indent=2) + "\n")
print(f"  stanford-cs: {sum(1 for l in cs_labs if l['kind']=='research-lab')} research-labs, {sum(1 for l in cs_labs if l['kind']=='faculty-no-lab')} faculty-no-lab, deduped={cs_deduped}")

# Save dirty existing sources
for sid in sorted(dirty_sources):
    (ROOT / "data" / "sources" / f"{sid}.json").write_text(json.dumps(loaded_sources[sid], indent=2) + "\n")
print(f"Updated {len(dirty_sources)} existing sources with affiliation notes.")

# Update data/targets.csv
t_path = ROOT / "data" / "targets.csv"
with open(t_path, newline="", encoding="utf-8") as fh:
    reader = csv.DictReader(fh)
    fields = reader.fieldnames
    rows = list(reader)

for r in rows:
    if r["id"] == "stanford-med-genetics":
        r["people_url"] = "https://med.stanford.edu/genetics/people/Faculty1/Faculty1.html"
        r["status"] = "partial"
    elif r["id"] == "arc-institute":
        r["people_url"] = "https://arcinstitute.org/programs/core-investigators"
        r["status"] = "partial"
    elif r["id"] in ("stanford-chemistry", "stanford-cs"):
        r["status"] = "partial"
    elif r["id"] == "stanford-med-dbds":
        r["status"] = "blocked"
        r["notes"] = "Blocked by WAF/bot challenge ('One moment, please...') on 2026-12-30; recorded, not bypassed."

with open(t_path, "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
print("Updated data/targets.csv for Batch 2D.")
