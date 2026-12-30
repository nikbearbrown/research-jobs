#!/usr/bin/env python3
"""Finalize SF Bay Area batch 1:
- Filter buck-institute to 24 genuine PI labs + apply 23 eye-verified current-only rosters & contacts
- Parse ucsf-biochemistry-biophysics cleanly via <hr>-delimited faculty blocks
- Discover People/Join subpages on SF batch 1 lab websites
"""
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
    return re.sub(r"[^a-z0-9]+", "-", s.lower().strip()).strip("-")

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

# 1. Clean buck-institute.json to 24 genuine PI labs + eye-verified rosters
BUCK_VERIFIED = {
    "buck-institute-julie-andersen": (8, "1 PI, 2 research scientists, 1 postdoc, 1 research associate, 1 postbac, 2 visiting scientists", None, "Mary Redwine", "MRedwine@buckinstitute.org"),
    "buck-institute-chris-benz": (5, "1 PI, 2 senior scientists, 1 research associate, 1 student", None, "Cindy Curtice", "CCurtice@buckinstitute.org"),
    "buck-institute-campisi-desprez-lab": (3, "1 PI (Pierre-Yves Desprez), 2 visiting scientists", "pdesprez@buckinstitute.org", None, None),
    "buck-institute-francesca-e-duncan": (2, "1 PI, 1 research associate", None, "Lauren Newman", "lnewman@buckinstitute.org"),
    "buck-institute-lisa-ellerby": (11, "1 PI, 3 research scientists, 4 postdocs, 1 research associate, 1 postbac, 1 lab manager", None, "Sally Mak", "SMak@buckinstitute.org"),
    "buck-institute-david-furman": (7, "1 PI, 3 bioinformatics/AI scientists, 1 postdoc, 1 researcher, 1 program manager", None, "Heather Halaweh", "HHalaweh@buckinstitute.org"),
    "buck-institute-akos-gerencser": (4, "1 PI, 1 bioinformatics scientist, 1 postdoc, 1 research associate", "AGerencser@buckinstitute.org", None, None),
    "buck-institute-pejmun-haghighi": (2, "1 PI, 1 PhD candidate", "PHaghighi@buckinstitute.org", None, None),
    "buck-institute-malene-hansen": (12, "1 PI, 4 research scientists, 2 postdocs, 2 PhD students, 2 research associates, 1 postbac", "MHansen@buckinstitute.org", None, None),
    "buck-institute-pankaj-kapahi": (5, "1 PI, 2 postdocs, 1 lab manager/RA, 1 research associate", None, "Alice Zhang", "Zzhang@buckinstitute.org"),
    "buck-institute-gordon-lithgow": (3, "1 PI, 1 associate scientist, 1 grad student", None, "Anna Foulger", "AFoulger@buckinstitute.org"),
    "buck-institute-simon-melov": (2, "1 PI, 1 scientist", None, "Mary Redwine", "MRedwine@buckinstitute.org"),
    "buck-institute-john-newman": (15, "1 PI, 1 senior scientist, 2 postdocs, 1 visiting scientist, 3 clinical physicians, 4 clinical nurses, 2 clinical RAs, 1 project manager", "jnewman@buckinstitute.org", None, None),
    "buck-institute-nathan-price": (17, "1 PI, 1 research associate professor, 4 postdocs, 3 AI/data scientists, 2 engineers, 2 RAs, 1 visiting scholar, 3 ops/strategy managers", None, "Alicia Levesque", "alevesque@buckinstitute.org"),
    "buck-institute-birgit-schilling": (7, "1 PI, 3 scientists/core director, 3 research associates", None, "Cynthia Curtice", "CCurtice@buckinstitute.org"),
    "buck-institute-brianna-stubbs": (17, "1 PI, 2 scientists, 10 clinical/research associates, 1 clinical nurse, 3 clinical ops/project managers", "bstubbs@buckinstitute.org", None, None),
    "buck-institute-tara-tracy": (5, "1 PI, 3 research scientists, 1 research associate", "TTracy@buckinstitute.org", None, None),
    "buck-institute-eric-verdin": (16, "1 PI, 1 research assistant professor, 4 scientists/core director, 4 postdocs, 2 visiting scientists, 1 lab manager, 1 senior RA, 1 postbac, 1 lab tech", None, "Rebeccah Riley", "RRiley@buckinstitute.org"),
    "buck-institute-peter-walter": (15, "1 PI, 1 investigator, 9 scientists, 1 postdoc, 2 RAs, 1 chief of staff", None, "Christine Genero", "cgenero@buckinstitute.org"),
    "buck-institute-ashley-webb": (12, "1 PI, 5 postdocs, 3 PhD/grad students, 1 RA, 1 postbac, 1 lab manager", None, "Neta Shwartz", "NShwartz@buckinstitute.org"),
    "buck-institute-dan-winer": (2, "1 PI, 1 postdoc", None, "Mary Redwine", "MRedwine@buckinstitute.org"),
    "buck-institute-james-yurkovich": (6, "1 PI, 2 research scientists, 2 postdocs, 1 associate director", None, "Mary Rose Aira Placides", "mplacides@buckinstitute.org"),
    "buck-institute-chuankai-kai-zhou": (13, "1 PI, 2 scientists, 7 postdocs, 1 grad student, 1 RA, 1 lab tech", None, "Cindy Curtice", "CCurtice@buckinstitute.org"),
}

buck_path = ROOT / "data" / "sources" / "buck-institute.json"
buck_src = json.loads(buck_path.read_text())
clean_buck = []
for l in buck_src["labs"]:
    web = (l.get("lab_website") or "").rstrip("/")
    if not web.endswith("-lab"):
        continue
    if l["id"] == "buck-institute-campisi-desprez-lab":
        l["pi_name"] = "Pierre-Yves Desprez"
        l["pi_title"] = "Professor in Residence"
    if l["id"] in BUCK_VERIFIED:
        mc, mb, pi_em, adm_n, adm_e = BUCK_VERIFIED[l["id"]]
        l["member_count"] = mc
        l["member_breakdown"] = mb
        if pi_em:
            l["pi_email"] = pi_em
        if adm_n:
            l["admin_name"] = adm_n
        if adm_e:
            l["admin_email"] = adm_e
        tag = " (small lab <=10)" if mc <= 10 else ""
        l["notes"] = f"Current-only roster eye-verified 2026-12-30 from Buck Institute CURRENT LAB MEMBERS section{tag}."
    clean_buck.append(l)

buck_src["labs"] = clean_buck
buck_path.write_text(json.dumps(buck_src, indent=2) + "\n")
print(f"Cleaned buck-institute: {len(clean_buck)} PI labs ({sum(1 for l in clean_buck if l['member_count'] is not None)} known-size, {sum(1 for l in clean_buck if l['member_count'] is not None and l['member_count'] <= 10)} small)")

# 2. Parse ucsf-biochemistry-biophysics via <hr>-separated blocks
res = fetch("https://biochemistry.ucsf.edu/faculty")
html = res["html"]
m_main = re.search(r"<main[^>]*>(.*?)</main>", html, re.S | re.I)
body_html = m_main.group(1) if m_main else html
blocks = re.split(r"<hr\s*/?>", body_html, flags=re.I)

ucsf_bio_labs = []
seen_ids = set()
for blk in blocks:
    s = BeautifulSoup(blk, "html.parser")
    h4s = s.find_all("h4")
    if not h4s:
        continue
    raw_name = " ".join(h4s[0].get_text(" ", strip=True).split())
    pi_name = re.sub(r",\s*(PhD|MD|MD,\s*PhD|Ph\.D\.|M\.D\.).*$", "", raw_name).strip()
    if not pi_name or len(pi_name) > 60:
        continue
    profile_a = h4s[0].find("a", href=True)
    profile_url = urljoin("https://biochemistry.ucsf.edu/faculty", profile_a["href"]) if profile_a else "https://biochemistry.ucsf.edu/faculty"
    pi_title = " ".join(h4s[1].get_text(" ", strip=True).split()) if len(h4s) > 1 else None
    pi_email = None
    lab_name = None
    lab_website = None
    for h in h4s[1:]:
        for a in h.find_all("a", href=True):
            href = a["href"].strip()
            t = " ".join(a.get_text(" ", strip=True).split())
            if href.lower().startswith("mailto:"):
                cand = href[7:].split("?")[0].strip()
                if EMAIL_RE.match(cand):
                    pi_email = cand
            elif t:
                lab_name = t
                lab_website = urljoin("https://biochemistry.ucsf.edu/faculty", href)
    lid = f"ucsf-biochemistry-biophysics-{slugify(pi_name)}"
    if lid in seen_ids:
        continue
    seen_ids.add(lid)
    if lab_name and re.search(r"\b(Lab|Laboratory)\b", lab_name, re.I):
        kind = "research-lab"
        notes = "Collected from official UCSF Biochemistry & Biophysics faculty directory (2026-12-30)."
    elif pi_title and re.search(r"Center for Advanced Technology|Laboratory for Genomics Research", pi_title, re.I):
        kind = "core-facility"
        notes = "Core/shared technology facility listed on UCSF Biochemistry & Biophysics faculty page."
    else:
        kind = "faculty-no-lab"
        notes = "No named independent lab linked on UCSF Biochemistry & Biophysics faculty directory (emeritus/adjunct/no lab link)."
    ucsf_bio_labs.append(make_lab(
        lid, kind=kind,
        lab_name=lab_name if kind != "faculty-no-lab" else None,
        pi_name=pi_name, pi_title=pi_title, pi_email=pi_email,
        lab_website=lab_website if kind != "faculty-no-lab" else None,
        location="San Francisco, CA", profile_url=profile_url, notes=notes,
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
print(f"Parsed ucsf-biochemistry-biophysics: {sum(1 for l in ucsf_bio_labs if l['kind']=='research-lab')} research-labs, {sum(1 for l in ucsf_bio_labs if l['kind']=='core-facility')} core, {sum(1 for l in ucsf_bio_labs if l['kind']=='faculty-no-lab')} faculty-no-lab")

# 3. Quick People/Join subpage discovery on ucsf-biochemistry-biophysics, ucsf-microbiology-immunology, stanford-bioengineering, berkeley-eecs
PEOPLE_RE = re.compile(r"\b(people|members|lab\s*members|team|our\s*team|group\s*members|personnel|current\s*members)\b", re.I)
JOIN_RE = re.compile(r"\b(join|join\s*us|openings|open\s*positions|positions|opportunities|prospective|hiring|careers|recruiting|work\s*with\s*us)\b", re.I)
BAD_HREF_RE = re.compile(r"(mailto:|javascript:|\.pdf$|twitter\.com|x\.com|linkedin\.com|facebook\.com|youtube\.com|instagram\.com)", re.I)

t0 = time.time()
tot_p = 0
tot_j = 0
for sid in ["ucsf-biochemistry-biophysics", "ucsf-microbiology-immunology", "stanford-bioengineering", "berkeley-eecs"]:
    p = ROOT / "data" / "sources" / f"{sid}.json"
    src = json.loads(p.read_text())
    sp = sj = 0
    for l in src["labs"]:
        if l.get("kind") != "research-lab" or not l.get("lab_website"):
            continue
        if time.time() - t0 > 75:
            break
        web = l["lab_website"]
        try:
            r = fetch(web)
            html = r.get("html") or ""
            if not html or r.get("status", 0) >= 400:
                continue
            s = BeautifulSoup(html, "html.parser")
            base_host = urlparse(web).netloc.lower()
            for a in s.find_all("a", href=True):
                hr = a["href"].strip()
                if not hr or BAD_HREF_RE.search(hr):
                    continue
                href = urljoin(web, hr).split("#")[0]
                if not href.startswith("http") or urlparse(href).netloc.lower() != base_host:
                    continue
                txt = " ".join(a.get_text(" ", strip=True).split())
                pl = urlparse(href).path.lower()
                if not l.get("members_page_url") and (PEOPLE_RE.search(txt) or re.search(r"/(people|members|team|group)/?$", pl)):
                    if "alumni" not in txt.lower() and "alumni" not in pl:
                        l["members_page_url"] = href
                        sp += 1
                if not l.get("join_page_url") and (JOIN_RE.search(txt) or re.search(r"/(join|join-us|openings|positions|opportunities|careers)/?$", pl)):
                    l["join_page_url"] = href
                    sj += 1
        except Exception:
            continue
    p.write_text(json.dumps(src, indent=2) + "\n")
    tot_p += sp
    tot_j += sj
    print(f"  SUBPAGES {sid:30s}: +{sp} people, +{sj} join")

print(f"Total subpage discovery: +{tot_p} people, +{tot_j} join in {time.time()-t0:.1f}s")
