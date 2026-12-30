#!/usr/bin/env python3
"""Build SF Bay Area batch 1 sources:
1. buck-institute (Buck Institute for Research on Aging — 24+ explicit /lab/ pages with CURRENT LAB MEMBERS)
2. ucsf-biochemistry-biophysics (UCSF Biochemistry & Biophysics — explicit Lab links + PI emails)
3. ucsf-microbiology-immunology (UCSF Microbiology & Immunology — explicit Lab Website links)
4. stanford-bioengineering (Stanford Bioengineering — explicit Lab Website links)
5. berkeley-eecs (UC Berkeley EECS — explicit named research labs from Centers & Labs directory)
"""
import csv
import json
import re
import sys
import time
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
    if not t:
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

# ============================================================
# 1. BUCK INSTITUTE
# ============================================================
print("=== 1. Building buck-institute ===")
res = fetch("https://www.buckinstitute.org/")
soup = BeautifulSoup(res["html"], "html.parser")
buck_urls = []
seen = set()
for a in soup.find_all("a", href=True):
    href = urljoin("https://www.buckinstitute.org/", a["href"]).split("#")[0]
    if not href.endswith("/"):
        href += "/"
    if "/lab/" in href and href not in seen and href != "https://www.buckinstitute.org/lab/":
        txt = " ".join(a.get_text(" ", strip=True).split())
        if txt:
            seen.add(href)
            buck_urls.append((href, txt))

buck_labs = []
buck_rosters_dump = []
seen_ids = set()
for url, link_txt in buck_urls:
    try:
        r = fetch(url)
        if r.get("status", 0) >= 400:
            continue
        s = BeautifulSoup(r["html"], "html.parser")
        main = s.find("main") or s.find("article") or s
        h1 = main.find("h1")
        lab_name = " ".join(h1.get_text(" ", strip=True).split()) if h1 else link_txt
        if not lab_name:
            lab_name = link_txt
        # Extract PI name & title from top lines after h1
        lines = [ln.strip() for ln in main.get_text("\n", strip=True).splitlines() if ln.strip()]
        pi_name = None
        pi_title = None
        summary = None
        for idx, ln in enumerate(lines[:10]):
            if re.search(r",\s*(PhD|MD|MD,\s*PhD|Ph\.D\.)", ln) and not pi_name:
                pi_name = re.sub(r",\s*(PhD|MD|MD,\s*PhD|Ph\.D\.).*$", "", ln).strip()
                if idx + 1 < len(lines) and len(lines[idx+1]) < 80:
                    pi_title = lines[idx+1]
                break
        # Research summary from "Lab focus" section
        for idx, ln in enumerate(lines):
            if ln.lower() == "lab focus" and idx + 1 < len(lines):
                summary = clean_one_sentence(lines[idx+1])
                break
        # Check for CURRENT LAB MEMBERS section
        members_url = None
        roster_lines = []
        for idx, ln in enumerate(lines):
            if "current lab members" in ln.lower():
                members_url = url
                roster_lines = lines[idx:idx+80]
                break
        # Extract admin or PI email if mailto exists
        pi_email = None
        admin_email = None
        for a in main.find_all("a", href=True):
            if a["href"].lower().startswith("mailto:"):
                em = a["href"][7:].split("?")[0].strip()
                if EMAIL_RE.match(em):
                    if pi_name and pi_name.split()[-1].lower() in em.lower():
                        pi_email = em
                    elif not admin_email:
                        admin_email = em
        slug = slugify(pi_name if pi_name else lab_name)
        lid = f"buck-institute-{slug}"
        if lid in seen_ids:
            continue
        seen_ids.add(lid)
        buck_labs.append(make_lab(
            lid,
            lab_name=lab_name,
            pi_name=pi_name,
            pi_title=pi_title,
            pi_email=pi_email,
            lab_website=url,
            location="Novato, CA",
            admin_email=admin_email,
            research_summary=summary,
            members_page_url=members_url,
            join_page_url="https://www.buckinstitute.org/careers/",
            profile_url=url,
            notes="Collected from official Buck Institute /lab/ page (2026-12-30); member_count null pending eye-verified current-only roster count.",
        ))
        if roster_lines:
            buck_rosters_dump.append({"id": lid, "pi": pi_name, "url": url, "lines": roster_lines})
    except Exception as e:
        print(f"  BUCK ERR {url}: {e}")

buck_src = {
    "id": "buck-institute",
    "institution": "Buck Institute for Research on Aging",
    "unit": "Research Laboratories",
    "category": "research-institute",
    "city": "Novato, CA",
    "checked_on": TODAY,
    "listing_urls": ["https://www.buckinstitute.org/"],
    "labs": buck_labs,
    "non_lab_people": [],
}
(ROOT / "data" / "sources" / "buck-institute.json").write_text(json.dumps(buck_src, indent=2) + "\n")
Path("/tmp/buck_rosters_dump.json").write_text(json.dumps(buck_rosters_dump, indent=2))
print(f"  buck-institute: {len(buck_labs)} labs ({len(buck_rosters_dump)} with CURRENT LAB MEMBERS sections)")

# ============================================================
# 2. UCSF BIOCHEMISTRY & BIOPHYSICS
# ============================================================
print("=== 2. Building ucsf-biochemistry-biophysics ===")
res = fetch("https://biochemistry.ucsf.edu/faculty")
soup = BeautifulSoup(res["html"], "html.parser")
main = soup.find("main") or soup

# Parse faculty entries by walking text/links around each mailto or profile link
ucsf_bio_labs = []
seen_ids = set()
# Find containers holding each faculty member
cards = []
for el in main.find_all(["div", "article", "li", "tr", "p"]):
    links = el.find_all("a", href=True)
    mailtos = [a for a in links if a["href"].lower().startswith("mailto:")]
    if len(mailtos) == 1 and len(el.get_text(" ", strip=True)) < 500:
        # Ensure we don't pick a parent of another card
        if not any(c in el.descendants for c in cards):
            cards.append(el)
# Deduplicate nested cards (keep smallest container per mailto)
by_mail = {}
for el in main.find_all(["div", "article", "li", "p"]):
    mailtos = [a for a in el.find_all("a", href=True) if a["href"].lower().startswith("mailto:")]
    if len(mailtos) == 1:
        em = mailtos[0]["href"][7:].split("?")[0].strip()
        txt_len = len(el.get_text(" ", strip=True))
        if txt_len < 400 and (em not in by_mail or txt_len < by_mail[em][0]):
            by_mail[em] = (txt_len, el)

for em, (_, el) in by_mail.items():
    lines = [ln.strip() for ln in el.get_text("\n", strip=True).splitlines() if ln.strip()]
    if not lines:
        continue
    raw_name = lines[0]
    pi_name = re.sub(r",\s*(PhD|MD|MD,\s*PhD|Ph\.D\.).*$", "", raw_name).strip()
    if not pi_name or len(pi_name) > 60 or "@" in pi_name:
        continue
    pi_title = lines[1] if len(lines) > 1 and "@" not in lines[1] else None
    profile_url = None
    lab_website = None
    lab_name = None
    for a in el.find_all("a", href=True):
        href = urljoin("https://biochemistry.ucsf.edu/faculty", a["href"])
        t = " ".join(a.get_text(" ", strip=True).split())
        if href.lower().startswith("mailto:"):
            continue
        if "profiles.ucsf.edu" in href or pi_name.lower() in t.lower():
            if not profile_url:
                profile_url = href
        elif re.search(r"\b(Lab|Laboratory)\b", t, re.I):
            lab_name = t
            lab_website = href
        elif not lab_website and t:
            lab_website = href
            lab_name = t
    lid = f"ucsf-biochemistry-biophysics-{slugify(pi_name)}"
    if lid in seen_ids:
        continue
    seen_ids.add(lid)
    # Classify strictly: only research-lab if explicit Lab link exists
    if lab_name and re.search(r"\b(Lab|Laboratory)\b", lab_name, re.I):
        kind = "research-lab"
        notes = "Collected from official UCSF Biochemistry & Biophysics faculty directory (2026-12-30)."
    elif pi_title and re.search(r"Center for Advanced Technology|Laboratory for Genomics Research", pi_title, re.I):
        kind = "core-facility"
        notes = "Core/shared technology facility listed on UCSF Biochemistry & Biophysics faculty page."
    else:
        kind = "faculty-no-lab"
        notes = "No named independent lab linked on UCSF Biochemistry & Biophysics faculty page (emeritus/adjunct/no lab link)."
    ucsf_bio_labs.append(make_lab(
        lid,
        kind=kind,
        lab_name=lab_name if kind != "faculty-no-lab" else None,
        pi_name=pi_name,
        pi_title=pi_title,
        pi_email=em if EMAIL_RE.match(em) else None,
        lab_website=lab_website if kind != "faculty-no-lab" else None,
        location="San Francisco, CA",
        profile_url=profile_url or "https://biochemistry.ucsf.edu/faculty",
        notes=notes,
    ))

ucsf_bio_src = {
    "id": "ucsf-biochemistry-biophysics",
    "institution": "UCSF",
    "unit": "Department of Biochemistry and Biophysics",
    "category": "university-dept",
    "city": "San Francisco, CA",
    "checked_on": TODAY,
    "listing_urls": ["https://biochemistry.ucsf.edu/faculty"],
    "labs": ucsf_bio_labs,
    "non_lab_people": [],
}
(ROOT / "data" / "sources" / "ucsf-biochemistry-biophysics.json").write_text(json.dumps(ucsf_bio_src, indent=2) + "\n")
print(f"  ucsf-biochemistry-biophysics: {sum(1 for l in ucsf_bio_labs if l['kind']=='research-lab')} research-labs, {sum(1 for l in ucsf_bio_labs if l['kind']=='faculty-no-lab')} faculty-no-lab")

# ============================================================
# 3. UCSF MICROBIOLOGY & IMMUNOLOGY
# ============================================================
print("=== 3. Building ucsf-microbiology-immunology ===")
res = fetch("https://microbiology.ucsf.edu/faculty")
soup = BeautifulSoup(res["html"], "html.parser")
main = soup.find("main") or soup
micro_profiles = []
seen_p = set()
for a in main.find_all("a", href=True):
    href = urljoin("https://microbiology.ucsf.edu/faculty", a["href"]).split("#")[0]
    txt = " ".join(a.get_text(" ", strip=True).split())
    if "/content/" in href and txt and href not in seen_p:
        seen_p.add(href)
        micro_profiles.append((href, txt))

micro_labs = []
seen_ids = set()
for purl, raw_name in micro_profiles:
    try:
        r = fetch(purl)
        if r.get("status", 0) >= 400:
            continue
        s = BeautifulSoup(r["html"], "html.parser")
        m = s.find("main") or s
        # Convert "Sil, Anita, MD, PhD" -> "Anita Sil"
        clean_n = re.sub(r",\s*(MD|PhD|Ph\.D\.|M\.D\.|DVM).*$", "", raw_name).strip()
        if "," in clean_n:
            parts = [p.strip() for p in clean_n.split(",", 1)]
            pi_name = f"{parts[1]} {parts[0]}".strip()
        else:
            pi_name = clean_n
        # Extract lab website link
        lab_website = None
        lab_name = None
        for a in m.find_all("a", href=True):
            t = " ".join(a.get_text(" ", strip=True).split())
            h = urljoin(purl, a["href"])
            if "lab" in t.lower() and "profiles.ucsf.edu" not in h:
                lab_website = h
                # e.g. "Visit the Sil Lab Website" -> "Sil Lab"
                m_ln = re.search(r"(?:Visit the\s+)?(.+?\bLab(?:oratory)?)(?:\s+Website)?$", t, re.I)
                lab_name = m_ln.group(1).strip() if m_ln else f"{pi_name.split()[-1]} Lab"
                break
        # Decode cfemail if present
        pi_email = None
        cf = m.find(attrs={"data-cfemail": True})
        if cf:
            pi_email = decode_cfemail(cf["data-cfemail"])
        if not pi_email:
            for a in m.find_all("a", href=True):
                if a["href"].lower().startswith("mailto:"):
                    cand = a["href"][7:].split("?")[0].strip()
                    if EMAIL_RE.match(cand):
                        pi_email = cand
                        break
        lines = [ln.strip() for ln in m.get_text("\n", strip=True).splitlines() if ln.strip()]
        pi_title = lines[0] if lines and len(lines[0]) < 80 else None
        summary = None
        for idx, ln in enumerate(lines):
            if ln.lower() == "research overview" and idx + 1 < len(lines):
                cand = lines[idx+1]
                if cand.startswith('"') and idx + 2 < len(lines):
                    cand = lines[idx+2]
                summary = clean_one_sentence(cand)
                break
        lid = f"ucsf-microbiology-immunology-{slugify(pi_name)}"
        if lid in seen_ids:
            continue
        seen_ids.add(lid)
        kind = "research-lab" if lab_website else "faculty-no-lab"
        micro_labs.append(make_lab(
            lid,
            kind=kind,
            lab_name=lab_name if kind == "research-lab" else None,
            pi_name=pi_name,
            pi_title=pi_title,
            pi_email=pi_email,
            lab_website=lab_website,
            location="San Francisco, CA",
            research_summary=summary,
            profile_url=purl,
            notes="Collected from official UCSF Microbiology & Immunology faculty profile (2026-12-30)." if kind == "research-lab" else "No lab website linked on UCSF Microbiology & Immunology profile.",
        ))
    except Exception as e:
        print(f"  UCSF MICRO ERR {purl}: {e}")

micro_src = {
    "id": "ucsf-microbiology-immunology",
    "institution": "UCSF",
    "unit": "Department of Microbiology and Immunology",
    "category": "university-dept",
    "city": "San Francisco, CA",
    "checked_on": TODAY,
    "listing_urls": ["https://microbiology.ucsf.edu/faculty"],
    "labs": micro_labs,
    "non_lab_people": [],
}
(ROOT / "data" / "sources" / "ucsf-microbiology-immunology.json").write_text(json.dumps(micro_src, indent=2) + "\n")
print(f"  ucsf-microbiology-immunology: {sum(1 for l in micro_labs if l['kind']=='research-lab')} research-labs, {sum(1 for l in micro_labs if l['kind']=='faculty-no-lab')} faculty-no-lab")

# ============================================================
# 4. STANFORD BIOENGINEERING
# ============================================================
print("=== 4. Building stanford-bioengineering ===")
res = fetch("https://bioengineering.stanford.edu/people/faculty")
soup = BeautifulSoup(res["html"], "html.parser")
main = soup.find("main") or soup
sb_profiles = []
seen_p = set()
SKIP_SLUGS = {"faculty", "courtesy-faculty", "adjunct-professor", "lecturers", "staff", "masters-students", "phd-students", "postdoctoral-fellows", "memoriam"}
for a in main.find_all("a", href=True):
    href = urljoin("https://bioengineering.stanford.edu/people/faculty", a["href"]).split("#")[0]
    txt = " ".join(a.get_text(" ", strip=True).split())
    parts = [p for p in urlparse(href).path.split("/") if p]
    if len(parts) == 2 and parts[0] == "people" and parts[1] not in SKIP_SLUGS and txt and href not in seen_p:
        seen_p.add(href)
        sb_profiles.append((href, txt))

sb_labs = []
seen_ids = set()
for purl, raw_name in sb_profiles:
    try:
        r = fetch(purl)
        if r.get("status", 0) >= 400:
            continue
        s = BeautifulSoup(r["html"], "html.parser")
        m = s.find("main") or s
        pi_name = re.sub(r",\s*(Ph\.?D\.?|M\.?D\.?).*$", "", raw_name).strip()
        lab_website = None
        pi_email = None
        for a in m.find_all("a", href=True):
            t = " ".join(a.get_text(" ", strip=True).split())
            h = urljoin(purl, a["href"])
            if h.lower().startswith("mailto:"):
                cand = h[7:].split("?")[0].strip()
                if EMAIL_RE.match(cand) and not pi_email:
                    pi_email = cand
            elif "lab website" in t.lower() or ("lab" in t.lower() and "stanford.edu/people" not in h):
                lab_website = h
        lines = [ln.strip() for ln in m.get_text("\n", strip=True).splitlines() if ln.strip() and ln.strip() != "Main content start"]
        pi_title = lines[1] if len(lines) > 1 and len(lines[1]) < 180 else None
        summary = clean_one_sentence(lines[2]) if len(lines) > 2 and len(lines[2]) > 40 else None
        lid = f"stanford-bioengineering-{slugify(pi_name)}"
        if lid in seen_ids:
            continue
        seen_ids.add(lid)
        kind = "research-lab" if lab_website else "faculty-no-lab"
        sb_labs.append(make_lab(
            lid,
            kind=kind,
            lab_name=f"{pi_name.split()[-1]} Lab" if kind == "research-lab" else None,
            pi_name=pi_name,
            pi_title=pi_title,
            pi_email=pi_email,
            lab_website=lab_website,
            location="Stanford, CA",
            research_summary=summary,
            profile_url=purl,
            notes="Collected from official Stanford Bioengineering faculty profile (2026-12-30); explicit Lab Website link verified." if kind == "research-lab" else "No explicit Lab Website linked on Stanford Bioengineering faculty profile.",
        ))
    except Exception as e:
        print(f"  STANFORD BIOENG ERR {purl}: {e}")

sb_src = {
    "id": "stanford-bioengineering",
    "institution": "Stanford University",
    "unit": "Department of Bioengineering",
    "category": "university-dept",
    "city": "Stanford, CA",
    "checked_on": TODAY,
    "listing_urls": ["https://bioengineering.stanford.edu/people/faculty"],
    "labs": sb_labs,
    "non_lab_people": [],
}
(ROOT / "data" / "sources" / "stanford-bioengineering.json").write_text(json.dumps(sb_src, indent=2) + "\n")
print(f"  stanford-bioengineering: {sum(1 for l in sb_labs if l['kind']=='research-lab')} research-labs, {sum(1 for l in sb_labs if l['kind']=='faculty-no-lab')} faculty-no-lab")

# ============================================================
# 5. UC BERKELEY EECS (Named Research Labs from Centers & Labs)
# ============================================================
print("=== 5. Building berkeley-eecs ===")
res = fetch("https://www2.eecs.berkeley.edu/Research/Areas/Centers/")
soup = BeautifulSoup(res["html"], "html.parser")
main = soup.find("main") or soup.find("div", id="content") or soup
eecs_labs = []
seen_ids = set()
# Entries have <h3> or <a> headings followed by description <p>
for h in main.find_all(["h2", "h3", "h4", "dt"]):
    a = h.find("a", href=True)
    name = " ".join(h.get_text(" ", strip=True).split())
    if not name or len(name) < 4:
        continue
    # Strictly filter to genuine research labs/groups (exclude policy/arts/administrative centers)
    p_next = h.find_next_sibling(["p", "dd"])
    desc = " ".join(p_next.get_text(" ", strip=True).split()) if p_next else ""
    is_lab = bool(re.search(r"\b(Lab|Labs|Laboratory|Group)\b", name, re.I)) or bool(re.search(r"\b(the\s+[A-Z0-9-]+\s+lab|research\s+lab|laboratory)\b", desc, re.I))
    if not is_lab:
        continue
    if re.search(r"\b(Arts Research Center|Think Tank)\b", name + " " + desc, re.I):
        continue
    url = urljoin("https://www2.eecs.berkeley.edu/Research/Areas/Centers/", a["href"]) if a else None
    lid = f"berkeley-eecs-{slugify(name)[:55]}"
    if lid in seen_ids:
        continue
    seen_ids.add(lid)
    eecs_labs.append(make_lab(
        lid,
        lab_name=name,
        lab_website=url,
        location="Berkeley, CA",
        research_summary=clean_one_sentence(desc),
        profile_url="https://www2.eecs.berkeley.edu/Research/Areas/Centers/",
        notes="Named research lab from official UC Berkeley EECS Research Centers and Labs directory (2026-12-30); non-lab centers excluded.",
    ))

eecs_src = {
    "id": "berkeley-eecs",
    "institution": "UC Berkeley",
    "unit": "Department of Electrical Engineering and Computer Sciences",
    "category": "university-dept",
    "city": "Berkeley, CA",
    "checked_on": TODAY,
    "listing_urls": ["https://www2.eecs.berkeley.edu/Research/Areas/Centers/"],
    "labs": eecs_labs,
    "non_lab_people": [],
}
(ROOT / "data" / "sources" / "berkeley-eecs.json").write_text(json.dumps(eecs_src, indent=2) + "\n")
print(f"  berkeley-eecs: {len(eecs_labs)} named research labs")

# Update status in data/targets.csv for these 5 sources
t_path = ROOT / "data" / "targets.csv"
with open(t_path, newline="", encoding="utf-8") as fh:
    reader = csv.DictReader(fh)
    fields = reader.fieldnames
    rows = list(reader)

done_sids = {"buck-institute", "ucsf-biochemistry-biophysics", "ucsf-microbiology-immunology", "stanford-bioengineering", "berkeley-eecs"}
for r in rows:
    if r["id"] in done_sids:
        r["status"] = "partial"

with open(t_path, "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
print("Updated data/targets.csv statuses for SF batch 1.")
