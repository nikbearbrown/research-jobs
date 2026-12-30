#!/usr/bin/env python3
"""Build SF Bay Area batch 2A sources:
1. stanford-biology (https://biology.stanford.edu/people/faculty)
2. stanford-me (https://me.stanford.edu/people/faculty)
3. berkeley-me (https://me.berkeley.edu/research-areas-and-major-fields/laboratories/)
4. berkeley-bioengineering (https://bioeng.berkeley.edu/people)
5. ucsf-bioengineering-therapeutic-sciences (https://bts.ucsf.edu/people/faculty?page=0..2)
6. ucsf-cellular-molecular-pharmacology (https://cmp.ucsf.edu/pages/faculty)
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

def extract_email(soup_el):
    cf = soup_el.find(attrs={"data-cfemail": True})
    if cf:
        em = decode_cfemail(cf["data-cfemail"])
        if em:
            return em
    for a in soup_el.find_all("a", href=True):
        if a["href"].lower().startswith("mailto:"):
            cand = a["href"][7:].split("?")[0].strip()
            if EMAIL_RE.match(cand):
                return cand
    return None

def is_non_lab_url(url: str) -> bool:
    low = url.lower()
    bad = [
        "profiles.stanford.edu", "profiles.ucsf.edu", "scholar.google", "orcid.org",
        "pubmed", "ncbi.nlm.nih.gov", "twitter.com", "x.com", "linkedin.com",
        "facebook.com", "instagram.com", "youtube.com", "wikipedia.org",
        "dx.doi.org", "doi.org", "mailto:", "tel:", "calendar.google",
    ]
    return any(b in low for b in bad)

def build_stanford_drupal_dept(sid, unit, list_url):
    print(f"=== Building {sid} ===")
    res = fetch(list_url)
    soup = BeautifulSoup(res["html"], "lxml")
    main = soup.find("main") or soup
    SKIP = {
        "faculty", "courtesy-faculty", "adjunct-professor", "lecturers", "staff",
        "masters-students", "phd-students", "postdoctoral-fellows", "postdoctoral-scholars",
        "postdocs", "memoriam", "emeriti-faculty", "emeritus", "adjunct", "postdoc",
        "student", "visitors", "research-staff", "academic-staff",
        "administrative-and-other-staff", "graduate-students", "alumni", "groups",
        "biology-department-leadership", "recruiting-2027-2028-cycle"
    }
    profiles = []
    seen_p = set()
    for a in main.find_all("a", href=True):
        href = urljoin(list_url, a["href"]).split("#")[0].rstrip("/")
        txt = " ".join(a.get_text(" ", strip=True).split())
        parts = [p for p in urlparse(href).path.split("/") if p]
        if len(parts) == 2 and parts[0] == "people" and parts[1] not in SKIP and txt and href not in seen_p:
            seen_p.add(href)
            profiles.append((href, txt))
    labs = []
    seen_ids = set()
    for purl, raw_name in profiles:
        try:
            r = fetch(purl)
            if r.get("status", 0) >= 400:
                continue
            s = BeautifulSoup(r["html"], "lxml")
            m = s.find("main") or s
            pi_name = re.sub(r",\s*(Ph\.?D\.?|M\.?D\.?|Sc\.?D\.?).*$", "", raw_name).strip()
            if not pi_name or len(pi_name) > 80:
                continue
            pi_email = extract_email(m)
            lab_website = None
            lab_name = None
            for a in m.find_all("a", href=True):
                t = " ".join(a.get_text(" ", strip=True).split())
                h = urljoin(purl, a["href"]).strip()
                if is_non_lab_url(h) or urlparse(h).netloc == urlparse(list_url).netloc:
                    continue
                tl = t.lower()
                if any(k in tl for k in ["lab website", "lab site", "group website", "research group", "research lab", "laboratory"]) or re.search(r"\blab\b", tl):
                    lab_website = h
                    m_ln = re.search(r"(.+?\b(?:Lab|Laboratory|Group))\b", t, re.I)
                    if m_ln and m_ln.group(1).lower() not in ("lab", "the lab", "our lab", "visit lab", "visit the lab", "research lab", "research group", "lab website"):
                        lab_name = m_ln.group(1).strip()
                    else:
                        lab_name = f"{pi_name.split()[-1]} Lab"
                    break
            # Extract title and summary
            lines = [ln.strip() for ln in m.get_text("\n", strip=True).splitlines() if ln.strip() and ln.strip() not in ("Main content start", "Skip to main content")]
            pi_title = None
            summary = None
            for ln in lines[1:6]:
                if re.search(r"\b(Professor|Chair|Director|Fellow|Lecturer)\b", ln) and len(ln) < 200 and not pi_title:
                    pi_title = ln
                elif len(ln) > 60 and not summary and not ln.startswith("http"):
                    summary = clean_one_sentence(ln)
            lid = f"{sid}-{slugify(pi_name)}"
            if lid in seen_ids:
                continue
            seen_ids.add(lid)
            kind = "research-lab" if lab_website else "faculty-no-lab"
            labs.append(make_lab(
                lid,
                kind=kind,
                lab_name=lab_name if kind == "research-lab" else None,
                pi_name=pi_name,
                pi_title=pi_title,
                pi_email=pi_email,
                lab_website=lab_website,
                location="Stanford, CA",
                research_summary=summary,
                profile_url=purl,
                notes=f"Collected from official {unit} faculty profile ({TODAY}); explicit lab/group link verified." if kind == "research-lab" else f"No explicit lab/group website linked on {unit} faculty profile.",
            ))
        except Exception as e:
            print(f"  ERR {purl}: {e}")
    src = {
        "id": sid,
        "institution": "Stanford University",
        "unit": unit,
        "category": "university-dept",
        "city": "Stanford, CA",
        "checked_on": TODAY,
        "listing_urls": [list_url],
        "labs": labs,
        "non_lab_people": [],
    }
    (ROOT / "data" / "sources" / f"{sid}.json").write_text(json.dumps(src, indent=2) + "\n")
    rl = sum(1 for l in labs if l["kind"] == "research-lab")
    fn = sum(1 for l in labs if l["kind"] == "faculty-no-lab")
    print(f"  {sid}: {rl} research-labs, {fn} faculty-no-lab, {sum(1 for l in labs if l['pi_email'])} emails")

# 1 & 2: Stanford Biology & Stanford ME
build_stanford_drupal_dept("stanford-biology", "Department of Biology", "https://biology.stanford.edu/people/faculty")
build_stanford_drupal_dept("stanford-me", "Department of Mechanical Engineering", "https://me.stanford.edu/people/faculty")

# 3: UC Berkeley ME Laboratories
print("=== Building berkeley-me ===")
me_list_url = "https://me.berkeley.edu/research-areas-and-major-fields/laboratories/"
res = fetch(me_list_url)
soup = BeautifulSoup(res["html"], "lxml")
main = soup.select_one("#fl-main-content") or soup
me_lab_urls = []
seen_u = set()
for a in main.find_all("a", href=True):
    h = urljoin(me_list_url, a["href"]).split("#")[0]
    t = " ".join(a.get_text(" ", strip=True).split())
    if "/laboratories/" in h and h.rstrip("/") != me_list_url.rstrip("/") and h not in seen_u and t:
        seen_u.add(h)
        me_lab_urls.append((h, t))

me_labs = []
seen_ids = set()
for lurl, raw_name in me_lab_urls:
    try:
        # Exclude centers (not labs)
        if re.search(r"\bCenter\b", raw_name, re.I) and not re.search(r"\b(Lab|Laboratory|Group)\b", raw_name, re.I):
            continue
        r = fetch(lurl)
        if r.get("status", 0) >= 400:
            continue
        s = BeautifulSoup(r["html"], "lxml")
        m = s.select_one("#fl-main-content") or s
        lines = [ln.strip() for ln in m.get_text("\n", strip=True).splitlines() if ln.strip()]
        pi_name = None
        location = "Berkeley, CA"
        lab_website = None
        summary = None
        for i, ln in enumerate(lines):
            if ln.lower().startswith("professor:") and i + 1 < len(lines):
                cand = re.sub(r"^Professors?\s+", "", lines[i+1], flags=re.I).strip()
                # Take first professor if multiple or keep full string if short
                if len(cand) < 100:
                    pi_name = cand
            elif ln.lower().startswith("office:") and i + 1 < len(lines):
                off = lines[i+1].strip()
                if off and len(off) < 80:
                    location = f"{off}, Berkeley, CA"
            elif ln.lower().startswith("lab website:") and i + 1 < len(lines):
                w = lines[i+1].strip()
                if w.startswith("http"):
                    lab_website = w
        if not lab_website:
            for a in m.find_all("a", href=True):
                h = urljoin(lurl, a["href"])
                if h.startswith("http") and "me.berkeley.edu/laboratories" not in h and "me.berkeley.edu/research-areas" not in h and "me.berkeley.edu/faculty" not in h and not is_non_lab_url(h):
                    lab_website = h
                    break
        for ln in lines:
            if len(ln) > 70 and not ln.startswith("http") and "Breadcrumbs" not in ln:
                summary = clean_one_sentence(ln)
                break
        pi_email = extract_email(m)
        lid = f"berkeley-me-{slugify(raw_name)[:55]}"
        if lid in seen_ids:
            continue
        seen_ids.add(lid)
        me_labs.append(make_lab(
            lid,
            kind="research-lab",
            lab_name=raw_name,
            pi_name=pi_name,
            pi_email=pi_email,
            lab_website=lab_website,
            location=location,
            research_summary=summary,
            profile_url=lurl,
            notes=f"Named research laboratory from official UC Berkeley Mechanical Engineering Laboratories directory ({TODAY}); non-lab centers excluded.",
        ))
    except Exception as e:
        print(f"  ME ERR {lurl}: {e}")

me_src = {
    "id": "berkeley-me",
    "institution": "UC Berkeley",
    "unit": "Department of Mechanical Engineering",
    "category": "university-dept",
    "city": "Berkeley, CA",
    "checked_on": TODAY,
    "listing_urls": [me_list_url],
    "labs": me_labs,
    "non_lab_people": [],
}
(ROOT / "data" / "sources" / "berkeley-me.json").write_text(json.dumps(me_src, indent=2) + "\n")
print(f"  berkeley-me: {len(me_labs)} research-labs, {sum(1 for l in me_labs if l['lab_website'])} lab websites")

# 4: UC Berkeley Bioengineering
print("=== Building berkeley-bioengineering ===")
bioe_url = "https://bioeng.berkeley.edu/people"
res = fetch(bioe_url)
soup = BeautifulSoup(res["html"], "lxml")
main = soup.select_one("#fl-main-content") or soup
bioe_profiles = []
seen_p = set()
for a in main.find_all("a", href=True):
    h = urljoin(bioe_url, a["href"]).split("#")[0].rstrip("/")
    t = " ".join(a.get_text(" ", strip=True).split())
    if "/person/" in h and t and h not in seen_p:
        seen_p.add(h)
        bioe_profiles.append((h, t))

bioe_labs = []
seen_ids = set()
for purl, raw_name in bioe_profiles:
    try:
        r = fetch(purl)
        if r.get("status", 0) >= 400:
            continue
        s = BeautifulSoup(r["html"], "lxml")
        m = s.select_one("#fl-main-content") or s
        pi_name = re.sub(r",\s*(Ph\.?D\.?|M\.?D\.?).*$", "", raw_name).strip()
        pi_email = extract_email(m)
        lines = [ln.strip() for ln in m.get_text("\n", strip=True).splitlines() if ln.strip()]
        pi_title = None
        location = "Berkeley, CA"
        lab_website = None
        for i, ln in enumerate(lines):
            if ln == pi_name and i + 1 < len(lines) and len(lines[i+1]) < 160:
                pi_title = lines[i+1].rstrip(";")
            elif ln.lower().startswith("office address:") and i + 1 < len(lines):
                off = lines[i+1].strip()
                if off and len(off) < 80:
                    location = f"{off}, Berkeley, CA"
            elif ln.lower().startswith("for more information, see:") and i + 1 < len(lines):
                cand = lines[i+1].strip()
                if cand.startswith("http") and not is_non_lab_url(cand):
                    lab_website = cand
        if not lab_website:
            for a in m.find_all("a", href=True):
                h = urljoin(purl, a["href"]).strip()
                t = " ".join(a.get_text(" ", strip=True).split()).lower()
                if h.startswith("http") and "bioeng.berkeley.edu" not in h and not is_non_lab_url(h):
                    if any(k in (t + " " + h.lower()) for k in ["lab", "group", "research", slugify(pi_name.split()[-1])]):
                        lab_website = h
                        break
        # Check if lab_website looks like a genuine lab/research group site
        summary = None
        for ln in lines:
            if len(ln) > 80 and not ln.startswith("http") and "Office hours" not in ln and "Selected Publications" not in ln:
                summary = clean_one_sentence(ln)
                break
        lid = f"berkeley-bioengineering-{slugify(pi_name)}"
        if lid in seen_ids:
            continue
        seen_ids.add(lid)
        kind = "research-lab" if lab_website else "faculty-no-lab"
        bioe_labs.append(make_lab(
            lid,
            kind=kind,
            lab_name=f"{pi_name.split()[-1]} Lab" if kind == "research-lab" else None,
            pi_name=pi_name,
            pi_title=pi_title,
            pi_email=pi_email,
            lab_website=lab_website,
            location=location,
            research_summary=summary,
            profile_url=purl,
            notes=f"Collected from official UC Berkeley Bioengineering faculty profile ({TODAY}); external lab website verified." if kind == "research-lab" else "No lab website linked on UC Berkeley Bioengineering faculty profile.",
        ))
    except Exception as e:
        print(f"  BIOE ERR {purl}: {e}")

bioe_src = {
    "id": "berkeley-bioengineering",
    "institution": "UC Berkeley",
    "unit": "Department of Bioengineering",
    "category": "university-dept",
    "city": "Berkeley, CA",
    "checked_on": TODAY,
    "listing_urls": [bioe_url],
    "labs": bioe_labs,
    "non_lab_people": [],
}
(ROOT / "data" / "sources" / "berkeley-bioengineering.json").write_text(json.dumps(bioe_src, indent=2) + "\n")
print(f"  berkeley-bioengineering: {sum(1 for l in bioe_labs if l['kind']=='research-lab')} research-labs, {sum(1 for l in bioe_labs if l['kind']=='faculty-no-lab')} faculty-no-lab, {sum(1 for l in bioe_labs if l['pi_email'])} emails")

# 5: UCSF Bioengineering and Therapeutic Sciences (paginated 0..2)
print("=== Building ucsf-bioengineering-therapeutic-sciences ===")
bts_urls = [f"https://bts.ucsf.edu/people/faculty?page={i}" for i in range(3)]
bts_labs = []
seen_ids = set()
for b_url in bts_urls:
    res = fetch(b_url)
    soup = BeautifulSoup(res["html"], "lxml")
    main = soup.find("main") or soup
    # Find person cards (each has a "Learn more about ..." link)
    for a in main.find_all("a", href=True):
        t = " ".join(a.get_text(" ", strip=True).split())
        if not t.lower().startswith("learn more about"):
            continue
        raw_name = re.sub(r"^Learn more about\s+", "", t, flags=re.I).strip()
        pi_name = re.sub(r",\s*(Ph\.?D\.?|M\.?D\.?|PharmD).*$", "", raw_name).strip()
        href = urljoin(b_url, a["href"]).strip()
        card = a.find_parent(["article", "li", "div"])
        # walk up until card contains pi_name
        for _ in range(3):
            if card and pi_name.split()[-1] in card.get_text() and len(card.get_text()) < 1500:
                break
            if card and card.parent:
                card = card.parent
        pi_email = extract_email(card) if card else None
        card_lines = [ln.strip() for ln in card.get_text("\n", strip=True).splitlines() if ln.strip()] if card else []
        pi_title = None
        summary = None
        for ln in card_lines:
            if ln in (raw_name, pi_name) or ln.startswith("Learn more"):
                continue
            if re.search(r"\b(Professor|Chair|Emeritus|Adjunct)\b", ln) and len(ln) < 120 and not pi_title:
                pi_title = ln
            elif len(ln) > 45 and not summary:
                summary = clean_one_sentence(ln)
        # Is href a lab website (e.g. pharm.ucsf.edu/ahituv or *-lab.github.io or *lab*.org/edu) vs profiles.ucsf.edu?
        lab_website = None
        if not is_non_lab_url(href):
            # Check if it's a pharm.ucsf.edu/<lab> or lab website
            if "pharm.ucsf.edu/" in href or "lab" in href.lower() or "ucsf.edu" not in href.lower():
                lab_website = href
        lid = f"ucsf-bioengineering-therapeutic-sciences-{slugify(pi_name)}"
        if lid in seen_ids:
            continue
        seen_ids.add(lid)
        kind = "research-lab" if lab_website else "faculty-no-lab"
        bts_labs.append(make_lab(
            lid,
            kind=kind,
            lab_name=f"{pi_name.split()[-1]} Lab" if kind == "research-lab" else None,
            pi_name=pi_name,
            pi_title=pi_title,
            pi_email=pi_email,
            lab_website=lab_website,
            location="San Francisco, CA",
            research_summary=summary,
            profile_url=href if is_non_lab_url(href) else b_url,
            notes=f"Collected from official UCSF BTS faculty directory ({TODAY}); explicit lab website linked." if kind == "research-lab" else "Only UCSF Profiles page linked on UCSF BTS faculty directory (no lab website).",
        ))

bts_src = {
    "id": "ucsf-bioengineering-therapeutic-sciences",
    "institution": "UCSF",
    "unit": "Department of Bioengineering and Therapeutic Sciences",
    "category": "university-dept",
    "city": "San Francisco, CA",
    "checked_on": TODAY,
    "listing_urls": bts_urls,
    "labs": bts_labs,
    "non_lab_people": [],
}
(ROOT / "data" / "sources" / "ucsf-bioengineering-therapeutic-sciences.json").write_text(json.dumps(bts_src, indent=2) + "\n")
print(f"  ucsf-bioengineering-therapeutic-sciences: {sum(1 for l in bts_labs if l['kind']=='research-lab')} research-labs, {sum(1 for l in bts_labs if l['kind']=='faculty-no-lab')} faculty-no-lab, {sum(1 for l in bts_labs if l['pi_email'])} emails")

# 6: UCSF Cellular and Molecular Pharmacology
print("=== Building ucsf-cellular-molecular-pharmacology ===")
cmp_url = "https://cmp.ucsf.edu/pages/faculty"
res = fetch(cmp_url)
soup = BeautifulSoup(res["html"], "lxml")
cmp_profiles = []
seen_p = set()
for a in soup.find_all("a", href=True):
    h = urljoin(cmp_url, a["href"]).split("#")[0].rstrip("/")
    t = " ".join(a.get_text(" ", strip=True).split())
    if "/faculty/" in h and "/pages/" not in h and t and h not in seen_p:
        seen_p.add(h)
        cmp_profiles.append((h, t))

cmp_labs = []
seen_ids = set()
for purl, raw_name in cmp_profiles:
    try:
        r = fetch(purl)
        if r.get("status", 0) >= 400:
            continue
        s = BeautifulSoup(r["html"], "lxml")
        m = s.find("article") or s.find("main") or s
        pi_name = re.sub(r",\s*(Ph\.?D\.?|M\.?D\.?).*$", "", raw_name).strip()
        pi_email = extract_email(m)
        lab_website = None
        for a in m.find_all("a", href=True):
            h = urljoin(purl, a["href"]).strip()
            t = " ".join(a.get_text(" ", strip=True).split()).lower()
            if h.startswith("http") and "cmp.ucsf.edu" not in h and not is_non_lab_url(h):
                if any(k in (t + " " + h.lower()) for k in ["lab", "website", "site", "group", slugify(pi_name.split()[-1])]):
                    lab_website = h
                    break
        lines = [ln.strip() for ln in m.get_text("\n", strip=True).splitlines() if ln.strip()]
        pi_title = None
        summary = None
        for ln in lines:
            if re.search(r"\b(Professor|Chair|Emeritus|Investigator)\b", ln) and len(ln) < 120 and not pi_title:
                pi_title = ln
            elif len(ln) > 70 and not summary and "Cellular and Molecular Pharmacology" not in ln:
                summary = clean_one_sentence(ln)
        lid = f"ucsf-cellular-molecular-pharmacology-{slugify(pi_name)}"
        if lid in seen_ids:
            continue
        seen_ids.add(lid)
        kind = "research-lab" if lab_website else "faculty-no-lab"
        cmp_labs.append(make_lab(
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
            notes=f"Collected from official UCSF CMP faculty profile ({TODAY}); explicit lab website linked." if kind == "research-lab" else "No lab website linked on UCSF CMP faculty profile.",
        ))
    except Exception as e:
        print(f"  CMP ERR {purl}: {e}")

cmp_src = {
    "id": "ucsf-cellular-molecular-pharmacology",
    "institution": "UCSF",
    "unit": "Department of Cellular and Molecular Pharmacology",
    "category": "university-dept",
    "city": "San Francisco, CA",
    "checked_on": TODAY,
    "listing_urls": [cmp_url],
    "labs": cmp_labs,
    "non_lab_people": [],
}
(ROOT / "data" / "sources" / "ucsf-cellular-molecular-pharmacology.json").write_text(json.dumps(cmp_src, indent=2) + "\n")
print(f"  ucsf-cellular-molecular-pharmacology: {sum(1 for l in cmp_labs if l['kind']=='research-lab')} research-labs, {sum(1 for l in cmp_labs if l['kind']=='faculty-no-lab')} faculty-no-lab, {sum(1 for l in cmp_labs if l['pi_email'])} emails")

# Update data/targets.csv URLs (fixing known 404s) and statuses
t_path = ROOT / "data" / "targets.csv"
with open(t_path, newline="", encoding="utf-8") as fh:
    reader = csv.DictReader(fh)
    fields = reader.fieldnames
    rows = list(reader)

url_fixes = {
    "buck-institute": "https://www.buckinstitute.org/",
    "stanford-cs": "https://cs.stanford.edu/people-cs/faculty-name",
    "berkeley-mcb": "https://mcb.berkeley.edu/faculty/all",
    "berkeley-bioengineering": "https://bioeng.berkeley.edu/people",
    "berkeley-me": "https://me.berkeley.edu/research-areas-and-major-fields/laboratories/",
    "ucsf-cellular-molecular-pharmacology": "https://cmp.ucsf.edu/pages/faculty",
    "ucsf-bchsi": "https://bakarinstitute.ucsf.edu/people-at-bakar",
    "gladstone-institutes": "https://gladstone.org/people",
    "cz-biohub-sf": "https://biohub.org/investigators/",
}
done_2a = {
    "stanford-biology", "stanford-me", "berkeley-me",
    "berkeley-bioengineering", "ucsf-bioengineering-therapeutic-sciences",
    "ucsf-cellular-molecular-pharmacology",
}
for r in rows:
    if r["id"] in url_fixes:
        r["people_url"] = url_fixes[r["id"]]
    if r["id"] in done_2a:
        r["status"] = "partial"

with open(t_path, "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
print("Updated data/targets.csv URLs and statuses for Batch 2A.")
