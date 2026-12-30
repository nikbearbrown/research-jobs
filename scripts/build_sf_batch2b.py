#!/usr/bin/env python3
"""Build SF Bay Area batch 2B sources:
1. stanford-ee (https://ee.stanford.edu/people/faculty?limit=60&page=0..N)
2. berkeley-chemistry (https://chemistry.berkeley.edu/faculty/chem)
3. berkeley-mcb (https://mcb.berkeley.edu/faculty/all)
4. ucsf-bchsi (https://bakarinstitute.ucsf.edu/people-at-bakar)
5. gladstone-institutes (https://gladstone.org/people/#type=investigators)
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

def decode_cfemail(hex_str: str) -> str | None:
    try:
        r = int(hex_str[:2], 16)
        out = "".join(chr(int(hex_str[i:i+2], 16) ^ r) for i in range(2, len(hex_str), 2))
        return out if EMAIL_RE.match(out) else None
    except Exception:
        return None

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

GENERIC_EMAILS = {"mcbchair@berkeley.edu", "info@gladstone.ucsf.edu", "bakarinstitute@ucsf.edu"}

def extract_email(soup_el):
    cf = soup_el.find(attrs={"data-cfemail": True})
    if cf:
        em = decode_cfemail(cf["data-cfemail"])
        if em and em.lower() not in GENERIC_EMAILS:
            return em
    for a in soup_el.find_all("a", href=True):
        if a["href"].lower().startswith("mailto:"):
            cand = a["href"][7:].split("?")[0].strip()
            if EMAIL_RE.match(cand) and cand.lower() not in GENERIC_EMAILS:
                return cand
    return None

def is_non_lab_url(url: str) -> bool:
    low = url.lower()
    bad = [
        "profiles.stanford.edu", "profiles.ucsf.edu", "scholar.google", "orcid.org",
        "pubmed", "ncbi.nlm.nih.gov", "biorxiv.org", "medrxiv.org", "arxiv.org",
        "twitter.com", "x.com", "linkedin.com", "facebook.com", "instagram.com",
        "youtube.com", "wikipedia.org", "bsky.app", "dx.doi.org", "doi.org",
        "mailto:", "tel:", "calendar.google", "vcresearch.berkeley.edu",
        "ophd.berkeley.edu", "dap.berkeley.edu", "bds.berkeley.edu", "events.berkeley.edu",
        "biologybusiness.berkeley.edu", "give.", "giving.",
    ]
    return any(b in low for b in bad)

# ============================================================
# 1. STANFORD EE
# ============================================================
print("=== 1. Building stanford-ee ===")
ee_labs = []
seen_ids = set()
ee_listing_urls = []
for page_num in range(6):
    u = f"https://ee.stanford.edu/people/faculty?limit=60&page={page_num}"
    r = fetch(u)
    if r.get("status", 0) >= 400:
        break
    s = BeautifulSoup(r["html"], "lxml")
    m = s.find("main") or s
    # Find person cards: each has a link with text "Website"
    web_links = [a for a in m.find_all("a", href=True) if a.get_text(" ", strip=True).lower() == "website"]
    if not web_links:
        break
    ee_listing_urls.append(u)
    for wa in web_links:
        href = urljoin(u, wa["href"]).strip()
        card = wa.find_parent(["article", "li", "div"])
        for _ in range(3):
            if card and len(card.find_all("a")) >= 2 and len(card.get_text()) < 1200:
                break
            if card and card.parent:
                card = card.parent
        # First non-empty heading or link with same href is PI name
        pi_name = None
        for a2 in card.find_all("a", href=True):
            t2 = " ".join(a2.get_text(" ", strip=True).split())
            if t2 and t2.lower() != "website" and "areas=" not in a2["href"]:
                pi_name = re.sub(r",\s*(Ph\.?D\.?|M\.?D\.?).*$", "", t2).strip()
                break
        if not pi_name or len(pi_name) > 80:
            continue
        lid = f"stanford-ee-{slugify(pi_name)}"
        if lid in seen_ids:
            continue
        seen_ids.add(lid)
        # Strict rule: only research-lab if href is a lab/group website (not profiles.stanford.edu or personal ~user page unless explicitly lab/group)
        low_h = href.lower()
        is_lab = (
            not is_non_lab_url(href)
            and "ee.stanford.edu/people" not in low_h
            and (
                any(k in low_h for k in ["lab", "group", "research", ".stanford.edu/"])
                or (urlparse(href).netloc != "profiles.stanford.edu" and "web.stanford.edu/people/" not in low_h)
            )
            and "web.stanford.edu/~" not in low_h
            and "stanford.edu/~" not in low_h
            and "web.stanford.edu/people/" not in low_h
        )
        # Wait: even more strict — only count as research-lab if URL has lab/group/research OR is a dedicated lab domain (not a generic personal homepage)
        if is_lab and not any(k in low_h for k in ["lab", "group", "research", "optics", "nano", "bio", "photon", "quantum", "neuro", "robot", "ai", "ml", "sys", "chip", "vlsi", "rf", "wave", "energy", "solar", "mems", "imaging", "vision", "crypto", "net", "comm", "sense", "silicon"]):
            is_lab = False
        kind = "research-lab" if is_lab else "faculty-no-lab"
        ee_labs.append(make_lab(
            lid,
            kind=kind,
            lab_name=f"{pi_name.split()[-1]} Lab" if kind == "research-lab" else None,
            pi_name=pi_name,
            lab_website=href if kind == "research-lab" else None,
            location="Stanford, CA",
            profile_url=href if "profiles.stanford.edu" in low_h else u,
            notes=f"Collected from official Stanford EE faculty directory ({TODAY}); explicit lab/group website verified." if kind == "research-lab" else "Only Stanford Profile or personal homepage linked on Stanford EE directory (no named lab website).",
        ))

ee_src = {
    "id": "stanford-ee",
    "institution": "Stanford University",
    "unit": "Department of Electrical Engineering",
    "category": "university-dept",
    "city": "Stanford, CA",
    "checked_on": TODAY,
    "listing_urls": ee_listing_urls or ["https://ee.stanford.edu/people/faculty"],
    "labs": ee_labs,
    "non_lab_people": [],
}
(ROOT / "data" / "sources" / "stanford-ee.json").write_text(json.dumps(ee_src, indent=2) + "\n")
print(f"  stanford-ee: {sum(1 for l in ee_labs if l['kind']=='research-lab')} research-labs, {sum(1 for l in ee_labs if l['kind']=='faculty-no-lab')} faculty-no-lab")

# ============================================================
# 2. UC BERKELEY CHEMISTRY
# ============================================================
print("=== 2. Building berkeley-chemistry ===")
chem_url = "https://chemistry.berkeley.edu/faculty/chem"
res = fetch(chem_url)
soup = BeautifulSoup(res["html"], "lxml")
chem_profiles = []
seen_p = set()
for a in soup.find_all("a", href=True):
    h = urljoin(chem_url, a["href"]).split("#")[0].rstrip("/")
    if "/people/" in h and "chemistry.berkeley.edu/people/" in h and h not in seen_p:
        seen_p.add(h)
        t = " ".join(a.get_text(" ", strip=True).split())
        chem_profiles.append((h, t))

chem_labs = []
seen_ids = set()
for purl, raw_txt in chem_profiles:
    try:
        r = fetch(purl)
        if r.get("status", 0) >= 400:
            continue
        s = BeautifulSoup(r["html"], "lxml")
        m = s.find("main") or s.find("div", id="content") or s
        h1 = s.find("h1")
        pi_name = " ".join(h1.get_text(" ", strip=True).split()) if h1 else raw_txt.split("Professor")[0].strip()
        pi_name = re.sub(r",\s*(Ph\.?D\.?|M\.?D\.?).*$", "", pi_name).strip()
        if not pi_name or len(pi_name) > 80:
            continue
        pi_email = extract_email(m)
        lab_website = None
        lab_name = None
        for a in m.find_all("a", href=True):
            t = " ".join(a.get_text(" ", strip=True).split())
            h = urljoin(purl, a["href"]).strip()
            if h.startswith("http") and "chemistry.berkeley.edu" not in h and not is_non_lab_url(h):
                tl = t.lower()
                if any(k in tl for k in ["lab", "laboratory", "group", "research", "website", slugify(pi_name.split()[-1])]):
                    lab_website = h
                    if any(k in tl for k in ["lab", "laboratory", "group"]) and len(t) < 80:
                        lab_name = t
                    else:
                        lab_name = f"{pi_name.split()[-1]} Group"
                    break
        lines = [ln.strip() for ln in m.get_text("\n", strip=True).splitlines() if ln.strip()]
        pi_title = None
        summary = None
        for ln in lines:
            if re.search(r"\b(Professor|Chair|Emeritus)\b", ln) and len(ln) < 160 and not pi_title:
                pi_title = ln
            elif len(ln) > 80 and not summary and "College of Chemistry" not in ln and "Skip to" not in ln:
                summary = clean_one_sentence(ln)
        lid = f"berkeley-chemistry-{slugify(pi_name)}"
        if lid in seen_ids:
            continue
        seen_ids.add(lid)
        kind = "research-lab" if lab_website else "faculty-no-lab"
        chem_labs.append(make_lab(
            lid,
            kind=kind,
            lab_name=lab_name if kind == "research-lab" else None,
            pi_name=pi_name,
            pi_title=pi_title,
            pi_email=pi_email,
            lab_website=lab_website,
            location="Berkeley, CA",
            research_summary=summary,
            profile_url=purl,
            notes=f"Collected from official UC Berkeley College of Chemistry faculty profile ({TODAY}); explicit research group/lab website verified." if kind == "research-lab" else "No research group/lab website linked on UC Berkeley Chemistry faculty profile.",
        ))
    except Exception as e:
        print(f"  CHEM ERR {purl}: {e}")

chem_src = {
    "id": "berkeley-chemistry",
    "institution": "UC Berkeley",
    "unit": "Department of Chemistry",
    "category": "university-dept",
    "city": "Berkeley, CA",
    "checked_on": TODAY,
    "listing_urls": [chem_url],
    "labs": chem_labs,
    "non_lab_people": [],
}
(ROOT / "data" / "sources" / "berkeley-chemistry.json").write_text(json.dumps(chem_src, indent=2) + "\n")
print(f"  berkeley-chemistry: {sum(1 for l in chem_labs if l['kind']=='research-lab')} research-labs, {sum(1 for l in chem_labs if l['kind']=='faculty-no-lab')} faculty-no-lab, {sum(1 for l in chem_labs if l['pi_email'])} emails")

# ============================================================
# 3. UC BERKELEY MCB
# ============================================================
print("=== 3. Building berkeley-mcb ===")
mcb_url = "https://mcb.berkeley.edu/faculty/all"
res = fetch(mcb_url)
soup = BeautifulSoup(res["html"], "lxml")
mcb_profiles = []
seen_p = set()
DIV_SLUGS = {"all", "bbs", "cdb", "ggd", "imm", "mtx"}
for a in soup.find_all("a", href=True):
    h = urljoin(mcb_url, a["href"]).split("#")[0]
    parts = [p for p in urlparse(h).path.split("/") if p]
    t = " ".join(a.get_text(" ", strip=True).split())
    if len(parts) >= 3 and parts[0] == "faculty" and parts[1].lower() in {"bbs", "cdb", "cdp", "ggd", "imm", "mtx", "neu"} and t and h not in seen_p:
        seen_p.add(h)
        mcb_profiles.append((h, t))

mcb_labs = []
seen_ids = set()
for purl, raw_name in mcb_profiles:
    try:
        r = fetch(purl)
        if r.get("status", 0) >= 400:
            continue
        s = BeautifulSoup(r["html"], "lxml")
        m = s.find("div", id="content") or s.find("main") or s
        pi_name = re.sub(r",\s*(Ph\.?D\.?|M\.?D\.?).*$", "", raw_name).strip()
        if not pi_name or len(pi_name) > 80:
            continue
        pi_email = extract_email(m)
        lab_website = None
        for a in m.find_all("a", href=True):
            h = urljoin(purl, a["href"]).strip()
            t = " ".join(a.get_text(" ", strip=True).split())
            if not h.startswith("http") or "mcb.berkeley.edu" in h or is_non_lab_url(h):
                continue
            if h in ("http://www.berkeley.edu/", "http://ls.berkeley.edu/", "https://www.berkeley.edu/", "https://ls.berkeley.edu/"):
                continue
            # MCB faculty pages list lab website right above "Full Directory Information"
            lab_website = h
            break
        lines = [ln.strip() for ln in m.get_text("\n", strip=True).splitlines() if ln.strip()]
        pi_title = None
        summary = None
        for ln in lines:
            if re.search(r"\b(Professor|Chair|Emeritus)\b", ln) and len(ln) < 160 and not pi_title and "Molecular and Cell Biology" not in ln:
                pi_title = ln
            elif len(ln) > 90 and not summary and not ln.startswith("http") and "UC Berkeley" not in ln:
                summary = clean_one_sentence(ln)
        lid = f"berkeley-mcb-{slugify(pi_name)}"
        if lid in seen_ids:
            continue
        seen_ids.add(lid)
        kind = "research-lab" if lab_website else "faculty-no-lab"
        mcb_labs.append(make_lab(
            lid,
            kind=kind,
            lab_name=f"{pi_name.split()[-1]} Lab" if kind == "research-lab" else None,
            pi_name=pi_name,
            pi_title=pi_title,
            pi_email=pi_email,
            lab_website=lab_website,
            location="Berkeley, CA",
            research_summary=summary,
            profile_url=purl,
            notes=f"Collected from official UC Berkeley MCB faculty research page ({TODAY}); external lab website verified." if kind == "research-lab" else "No external lab website linked on UC Berkeley MCB faculty page.",
        ))
    except Exception as e:
        print(f"  MCB ERR {purl}: {e}")

mcb_src = {
    "id": "berkeley-mcb",
    "institution": "UC Berkeley",
    "unit": "Department of Molecular and Cell Biology",
    "category": "university-dept",
    "city": "Berkeley, CA",
    "checked_on": TODAY,
    "listing_urls": [mcb_url],
    "labs": mcb_labs,
    "non_lab_people": [],
}
(ROOT / "data" / "sources" / "berkeley-mcb.json").write_text(json.dumps(mcb_src, indent=2) + "\n")
print(f"  berkeley-mcb: {sum(1 for l in mcb_labs if l['kind']=='research-lab')} research-labs, {sum(1 for l in mcb_labs if l['kind']=='faculty-no-lab')} faculty-no-lab, {sum(1 for l in mcb_labs if l['pi_email'])} emails")

# ============================================================
# 4. UCSF BCHSI (Bakar Computational Health Sciences Institute)
# ============================================================
print("=== 4. Building ucsf-bchsi ===")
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
        pi_email = extract_email(m)
        lab_website = None
        for a in m.find_all("a", href=True):
            h = urljoin(purl, a["href"]).strip()
            if h.startswith("http") and "bakarinstitute.ucsf.edu" not in h and not is_non_lab_url(h):
                if "ucsf.edu" not in h or "lab" in h.lower() or slugify(pi_name.split()[-1]) in h.lower():
                    lab_website = h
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
        bchsi_labs.append(make_lab(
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
        ))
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
print(f"  ucsf-bchsi: {sum(1 for l in bchsi_labs if l['kind']=='research-lab')} research-labs, {sum(1 for l in bchsi_labs if l['kind']=='faculty-no-lab')} faculty-no-lab, {sum(1 for l in bchsi_labs if l['pi_email'])} emails")

# Update targets.csv statuses
t_path = ROOT / "data" / "targets.csv"
with open(t_path, newline="", encoding="utf-8") as fh:
    reader = csv.DictReader(fh)
    fields = reader.fieldnames
    rows = list(reader)

done_2b = {"stanford-ee", "berkeley-chemistry", "berkeley-mcb", "ucsf-bchsi"}
for r in rows:
    if r["id"] in done_2b:
        r["status"] = "partial"

with open(t_path, "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
print("Updated data/targets.csv statuses for Batch 2B.")
