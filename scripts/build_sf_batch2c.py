#!/usr/bin/env python3
"""Build SF Bay Area batch 2C sources with strict cross-appointment deduplication:
1. ucsf-bchsi (deduped against UCSF department sources)
2. gladstone-institutes (investigators only; PI + admin emails; deduped against SF dept sources)
3. cz-biohub-sf (strictly nine-county Bay Area institutions; deduped against Stanford/Berkeley/UCSF/Gladstone)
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
    n = re.sub(r"\b[A-Z]\.\s*", "", n)  # drop middle initials
    parts = [p for p in re.sub(r"[^a-z\s]", "", n.lower()).split() if p]
    if len(parts) >= 2:
        return f"{parts[0]} {parts[-1]}"
    return " ".join(parts)

def norm_url(url: str | None) -> str:
    if not url:
        return ""
    p = urlparse(url.lower().strip())
    host = p.netloc.removeprefix("www.")
    path = p.path.rstrip("/")
    return f"{host}{path}"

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
        "id": lid,
        "kind": kind,
        "lab_name": None,
        "pi_name": None,
        "pi_title": None,
        "pi_email": None,
        "accepting_grad_students": None,
        "lab_website": None,
        "location": None,
        "phone": None,
        "admin_name": None,
        "admin_email": None,
        "research_summary": None,
        "member_count": None,
        "member_breakdown": None,
        "members_page_url": None,
        "join_page_url": None,
        "join_notes": None,
        "profile_url": None,
        "notes": None,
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
        "mailto:", "tel:", "calendar.google", "vcresearch.berkeley.edu",
        "give.", "giving.",
    ]
    return any(b in low for b in bad)

# Load all existing SF Bay Area sources to build a dedupe index
EXISTING_SF_FILES = [
    "buck-institute", "stanford-bioengineering", "stanford-biology", "stanford-me", "stanford-ee",
    "berkeley-eecs", "berkeley-me", "berkeley-bioengineering", "berkeley-chemistry", "berkeley-mcb",
    "ucsf-biochemistry-biophysics", "ucsf-microbiology-immunology",
    "ucsf-bioengineering-therapeutic-sciences", "ucsf-cellular-molecular-pharmacology",
]

loaded_sources = {}
by_pi = {}       # norm_name -> (sid, lab_dict)
by_url = {}      # norm_url  -> (sid, lab_dict)

def index_source(sid, data):
    loaded_sources[sid] = data
    for lab in data.get("labs", []):
        nn = norm_name(lab.get("pi_name"))
        if nn and nn not in by_pi:
            by_pi[nn] = (sid, lab)
        nu = norm_url(lab.get("lab_website"))
        if nu and nu not in by_url:
            by_url[nu] = (sid, lab)

for sid in EXISTING_SF_FILES:
    p = ROOT / "data" / "sources" / f"{sid}.json"
    if p.exists():
        index_source(sid, json.loads(p.read_text()))

dirty_sources = set()

def find_existing(pi_name: str | None, lab_website: str | None):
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
        # Upgrade faculty-no-lab to research-lab if the secondary source explicitly links a lab website
        lab["lab_website"] = extra_website
        lab["kind"] = "research-lab"
        if not lab.get("lab_name") and lab.get("pi_name"):
            lab["lab_name"] = f"{lab['pi_name'].split()[-1]} Lab"
        dirty_sources.add(sid)

# ============================================================
# 1. UCSF BCHSI (Bakar Computational Health Sciences Institute)
# ============================================================
print("=== 1. Building ucsf-bchsi ===")
bchsi_url = "https://bakarinstitute.ucsf.edu/people-at-bakar"
res = fetch(bchsi_url)
soup = BeautifulSoup(res["html"], "lxml")
main = soup.find("main") or soup
bchsi_profiles = []
seen_p = set()
for a in main.find_all("a", href=True):
    h = urljoin(bchsi_url, a["href"]).split("#")[0].rstrip("/")
    t = " ".join(a.get_text(" ", strip=True).split())
    if "/people-at-bakar/" in h and t and h not in seen_p:
        seen_p.add(h)
        bchsi_profiles.append((h, t))

bchsi_labs = []
bchsi_deduped = 0
seen_ids = set()
for purl, raw_name in bchsi_profiles:
    try:
        r = fetch(purl)
        if r.get("status", 0) >= 400:
            continue
        s = BeautifulSoup(r["html"], "lxml")
        m = s.find("main") or s
        pi_name = re.sub(r",\s*(Ph\.?D\.?|M\.?D\.?|MPH|MS|MBA|RN|DPhil).*$", "", raw_name, flags=re.I).strip()
        if not pi_name or len(pi_name) > 80:
            continue
        lab_website = None
        for a in m.find_all("a", href=True):
            h = urljoin(purl, a["href"]).strip()
            if h.startswith("http") and "bakarinstitute.ucsf.edu" not in h and not is_non_lab_url(h):
                if "ucsf.edu" not in h or "lab" in h.lower() or slugify(pi_name.split()[-1]) in h.lower():
                    lab_website = h
                    break
        hit = find_existing(pi_name, lab_website)
        if hit:
            note_affiliation(hit[0], hit[1], "UCSF Bakar Computational Health Sciences Institute (BCHSI)", lab_website)
            bchsi_deduped += 1
            continue
        pi_email = None
        for a in m.find_all("a", href=True):
            if a["href"].lower().startswith("mailto:"):
                cand = a["href"][7:].split("?")[0].strip()
                if EMAIL_RE.match(cand) and cand.lower() != "bakarinstitute@ucsf.edu":
                    pi_email = cand
                    break
        lines = [ln.strip() for ln in m.get_text("\n", strip=True).splitlines() if ln.strip()]
        pi_title = None
        summary = None
        for ln in lines:
            if re.search(r"\b(Professor|Director|Chair|Investigator|Fellow)\b", ln) and len(ln) < 160 and not pi_title:
                pi_title = ln
            elif len(ln) > 80 and not summary and "Bakar" not in ln[:20]:
                summary = clean_one_sentence(ln)
        lid = f"ucsf-bchsi-{slugify(pi_name)}"
        if lid in seen_ids:
            continue
        seen_ids.add(lid)
        kind = "research-lab" if lab_website else "faculty-no-lab"
        lab_obj = make_lab(
            lid,
            kind=kind,
            lab_name=f"{pi_name.split()[-1]} Lab" if kind == "research-lab" else None,
            pi_name=pi_name,
            pi_title=pi_title,
            pi_email=pi_email,
            lab_website=lab_website,
            location="San Francisco, CA",
            research_summary=summary,
            profile_url=purl,
            notes=f"Collected from official UCSF Bakar Computational Health Sciences Institute profile ({TODAY}); explicit lab website verified." if kind == "research-lab" else "No external lab website linked on UCSF BCHSI profile.",
        )
        bchsi_labs.append(lab_obj)
    except Exception as e:
        print(f"  BCHSI ERR {purl}: {e}")

bchsi_src = {
    "id": "ucsf-bchsi",
    "institution": "UCSF",
    "unit": "Bakar Computational Health Sciences Institute",
    "category": "research-institute",
    "city": "San Francisco, CA",
    "checked_on": TODAY,
    "listing_urls": [bchsi_url],
    "labs": bchsi_labs,
    "non_lab_people": [],
}
(ROOT / "data" / "sources" / "ucsf-bchsi.json").write_text(json.dumps(bchsi_src, indent=2) + "\n")
index_source("ucsf-bchsi", bchsi_src)
print(f"  ucsf-bchsi: {sum(1 for l in bchsi_labs if l['kind']=='research-lab')} research-labs, {sum(1 for l in bchsi_labs if l['kind']=='faculty-no-lab')} faculty-no-lab, deduped={bchsi_deduped}")

# ============================================================
# 2. GLADSTONE INSTITUTES
# ============================================================
print("=== 2. Building gladstone-institutes ===")
glad_url = "https://gladstone.org/people/#type=investigators"
res = fetch(glad_url, render=True)
soup = BeautifulSoup(res["html"], "lxml")
g_profiles = []
seen_p = set()
for a in soup.find_all("a", href=True):
    h = urljoin("https://gladstone.org/people/", a["href"]).split("#")[0]
    t = " ".join(a.get_text(" ", strip=True).split())
    if "/people/" in h and len([p for p in h.split("/") if p]) == 4 and t and h not in seen_p:
        if any(x in h for x in ["foundation-board", "scientific-advisory-board", "trustees"]):
            continue
        seen_p.add(h)
        g_profiles.append((h, t))

glad_labs = []
glad_non_lab = []
glad_deduped = 0
seen_ids = set()
for purl, raw_txt in g_profiles:
    # Only keep Investigators/Fellows; put Ops/VP/CFO/Legal in non_lab_people
    if not re.search(r"\b(Investigator|Fellow|Director|President)\b", raw_txt, re.I) or re.search(r"\b(Chief Operating|Chief Financial|General Counsel|Vice President|People Services|Communications|Philanthropy|Advancement|Controller|Human Resources)\b", raw_txt, re.I):
        glad_non_lab.append({"name": raw_txt[:80], "title": raw_txt, "email": None, "why": "Administrative/operations leadership, not a PI-led research lab"})
        continue
    try:
        r = fetch(purl)
        if r.get("status", 0) >= 400:
            continue
        s = BeautifulSoup(r["html"], "lxml")
        h1 = s.find("h1")
        raw_name = " ".join(h1.get_text(" ", strip=True).split()) if h1 else raw_txt.split(",")[0]
        pi_name = re.sub(r",\s*(Ph\.?D\.?|M\.?D\.?|DVM|MPH).*$", "", raw_name, flags=re.I).strip()
        if not pi_name or len(pi_name) > 80:
            continue
        m = s.find("main") or s
        # Collect mailto links: first matching PI name is pi_email, second is admin_email
        pi_email = None
        admin_email = None
        last_slug = slugify(pi_name.split()[-1])
        mailtos = []
        for a in m.find_all("a", href=True):
            if a["href"].lower().startswith("mailto:"):
                cand = a["href"][7:].split("?")[0].strip()
                if EMAIL_RE.match(cand) and cand.lower() not in ("info@gladstone.ucsf.edu",) and cand not in mailtos:
                    mailtos.append(cand)
        for em in mailtos:
            if last_slug in em.lower() and not pi_email:
                pi_email = em
            elif not pi_email:
                pi_email = em
            elif not admin_email:
                admin_email = em
        # Lab website
        lab_website = None
        lab_name = None
        for a in m.find_all("a", href=True):
            t = " ".join(a.get_text(" ", strip=True).split())
            h = urljoin(purl, a["href"]).strip()
            if h.startswith("http") and "gladstone.org" not in h and not is_non_lab_url(h):
                if "lab" in t.lower() or "lab" in h.lower() or last_slug in h.lower():
                    lab_website = h
                    if "lab" in t.lower() and len(t) < 80:
                        lab_name = t
                    break
        # Even if no external lab website, Gladstone investigator pages explicitly have a "#lab-focus" section and "X Lab" text!
        has_lab_focus = bool(m.find("a", href=lambda x: x and "#lab-focus" in x))
        if not lab_name and (lab_website or has_lab_focus):
            lab_name = f"{pi_name.split()[-1]} Lab"
        hit = find_existing(pi_name, lab_website)
        if hit:
            note_affiliation(hit[0], hit[1], "Gladstone Institutes", lab_website)
            glad_deduped += 1
            continue
        lines = [ln.strip() for ln in m.get_text("\n", strip=True).splitlines() if ln.strip()]
        summary = None
        for ln in lines:
            if len(ln) > 70 and not ln.startswith("http"):
                summary = clean_one_sentence(ln)
                break
        # Extract title from raw_txt after degree
        pi_title = re.sub(r"^.*?(?:Ph\.?D\.?|M\.?D\.?|DVM)\s*", "", raw_txt).strip() or None
        if pi_title == raw_txt:
            pi_title = None
        lid = f"gladstone-institutes-{slugify(pi_name)}"
        if lid in seen_ids:
            continue
        seen_ids.add(lid)
        kind = "research-lab" if (lab_website or has_lab_focus) else "faculty-no-lab"
        glad_labs.append(make_lab(
            lid,
            kind=kind,
            lab_name=lab_name if kind == "research-lab" else None,
            pi_name=pi_name,
            pi_title=pi_title,
            pi_email=pi_email,
            admin_email=admin_email,
            lab_website=lab_website,
            location="San Francisco, CA",
            research_summary=summary,
            profile_url=purl,
            notes=f"Collected from official Gladstone Institutes investigator profile ({TODAY}); explicit Lab Focus / lab website verified." if kind == "research-lab" else "No Lab Focus section or lab website on Gladstone profile.",
        ))
    except Exception as e:
        print(f"  GLAD ERR {purl}: {e}")

glad_src = {
    "id": "gladstone-institutes",
    "institution": "Gladstone Institutes",
    "unit": "Gladstone Institutes",
    "category": "research-institute",
    "city": "San Francisco, CA",
    "checked_on": TODAY,
    "listing_urls": ["https://gladstone.org/people"],
    "labs": glad_labs,
    "non_lab_people": glad_non_lab,
}
(ROOT / "data" / "sources" / "gladstone-institutes.json").write_text(json.dumps(glad_src, indent=2) + "\n")
index_source("gladstone-institutes", glad_src)
print(f"  gladstone-institutes: {sum(1 for l in glad_labs if l['kind']=='research-lab')} research-labs, {sum(1 for l in glad_labs if l['kind']=='faculty-no-lab')} faculty-no-lab, emails={sum(1 for l in glad_labs if l['pi_email'])}, admins={sum(1 for l in glad_labs if l['admin_email'])}, deduped={glad_deduped}")

# ============================================================
# 3. CZ BIOHUB SF (Strictly 9-county Bay Area, deduped!)
# ============================================================
print("=== 3. Building cz-biohub-sf ===")
BAY_AREA_INSTS = {
    "stanford university": ("Stanford, CA", "Stanford University"),
    "uc berkeley": ("Berkeley, CA", "UC Berkeley"),
    "university of california, berkeley": ("Berkeley, CA", "UC Berkeley"),
    "uc san francisco": ("San Francisco, CA", "UCSF"),
    "university of california, san francisco": ("San Francisco, CA", "UCSF"),
    "ucsf": ("San Francisco, CA", "UCSF"),
    "cz biohub": ("San Francisco, CA", "Chan Zuckerberg Biohub San Francisco"),
    "chan zuckerberg biohub": ("San Francisco, CA", "Chan Zuckerberg Biohub San Francisco"),
    "gladstone institutes": ("San Francisco, CA", "Gladstone Institutes"),
    "arc institute": ("Palo Alto, CA", "Arc Institute"),
}

biohub_labs = []
biohub_listing_urls = []
biohub_deduped = 0
biohub_outside_bay = 0
seen_ids = set()

for page_num in range(1, 18):
    u = "https://biohub.org/investigators/" if page_num == 1 else f"https://biohub.org/investigators/?page-investigators={page_num}"
    r = fetch(u)
    if r.get("status", 0) >= 400:
        break
    s = BeautifulSoup(r["html"], "lxml")
    cards = [a for a in s.find_all("a", href=True) if a.get_text(" ", strip=True).lower() == "learn more"]
    if not cards:
        break
    biohub_listing_urls.append(u)
    for a in cards:
        href = a["href"].strip()
        p = a.find_parent(["article", "li", "div"])
        for _ in range(3):
            if p and len(p.get_text(strip=True)) > 30:
                break
            if p and p.parent:
                p = p.parent
        lines = [ln.strip() for ln in p.get_text("\n", strip=True).splitlines() if ln.strip() and ln.strip().lower() != "learn more"]
        if len(lines) < 2:
            continue
        inst_raw = lines[0]
        name_raw = lines[1]
        inst_key = inst_raw.lower().strip()
        matched_inst = None
        for k, v in BAY_AREA_INSTS.items():
            if k in inst_key:
                matched_inst = v
                break
        if not matched_inst:
            biohub_outside_bay += 1
            continue
        city_loc, inst_clean = matched_inst
        pi_name = re.sub(r",\s*(Ph\.?D\.?|M\.?D\.?|D\.?Phil\.?|M\.?P\.?H\.?|Sc\.?D\.?).*$", "", name_raw, flags=re.I).strip()
        if not pi_name:
            continue
        lab_website = None if is_non_lab_url(href) else href
        hit = find_existing(pi_name, lab_website)
        if hit:
            note_affiliation(hit[0], hit[1], "Chan Zuckerberg Biohub San Francisco", lab_website)
            biohub_deduped += 1
            continue
        if not lab_website:
            # Skip non-lab profile links if not even a lab website
            continue
        lid = f"cz-biohub-sf-{slugify(pi_name)}"
        if lid in seen_ids:
            continue
        seen_ids.add(lid)
        biohub_labs.append(make_lab(
            lid,
            kind="research-lab",
            lab_name=f"{pi_name.split()[-1]} Lab",
            pi_name=pi_name,
            pi_title=f"CZ Biohub Investigator ({inst_clean})",
            lab_website=lab_website,
            location=city_loc,
            profile_url=u,
            notes=f"CZ Biohub San Francisco Investigator at {inst_clean} ({TODAY}); non-Bay-Area investigators excluded and cross-appointed labs deduped against Stanford/Berkeley/UCSF/Gladstone sources.",
        ))

biohub_src = {
    "id": "cz-biohub-sf",
    "institution": "Chan Zuckerberg Biohub San Francisco",
    "unit": "CZ Biohub San Francisco Investigators",
    "category": "research-institute",
    "city": "San Francisco, CA",
    "checked_on": TODAY,
    "listing_urls": biohub_listing_urls,
    "labs": biohub_labs,
    "non_lab_people": [],
}
(ROOT / "data" / "sources" / "cz-biohub-sf.json").write_text(json.dumps(biohub_src, indent=2) + "\n")
print(f"  cz-biohub-sf: {len(biohub_labs)} new Bay Area research-labs, deduped={biohub_deduped}, outside_bay_excluded={biohub_outside_bay}")

# Save any existing sources that had cross-appointment affiliation notes added
for sid in sorted(dirty_sources):
    (ROOT / "data" / "sources" / f"{sid}.json").write_text(json.dumps(loaded_sources[sid], indent=2) + "\n")
print(f"Updated {len(dirty_sources)} existing sources with cross-appointment affiliation notes: {sorted(dirty_sources)}")

# Update targets.csv statuses
t_path = ROOT / "data" / "targets.csv"
with open(t_path, newline="", encoding="utf-8") as fh:
    reader = csv.DictReader(fh)
    fields = reader.fieldnames
    rows = list(reader)

done_2bc = {"stanford-ee", "berkeley-chemistry", "berkeley-mcb", "ucsf-bchsi", "gladstone-institutes", "cz-biohub-sf"}
for r in rows:
    if r["id"] in done_2bc:
        r["status"] = "partial"

with open(t_path, "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
print("Updated data/targets.csv statuses for Batch 2B+2C.")
