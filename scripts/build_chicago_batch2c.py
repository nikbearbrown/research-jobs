#!/usr/bin/env python3
"""Clean UChicago Physics/Stat, build Shirley Ryan AbilityLab, and audit remaining Chicago targets."""
import csv, json, re, sys, urllib.parse
from pathlib import Path
from urllib.parse import urljoin
from bs4 import BeautifulSoup

ROOT = Path("/workspace/research-jobs")
sys.path.insert(0, str(ROOT / "scripts"))
from build_chicago_batch1 import (
    SOURCES_DIR, TARGETS_CSV, safe_fetch, clean_name, norm_pi, clean_email,
    extract_profile_info, make_lab_record, save_source, CENTER_RE,
)

# 1. Clean uchicago-physics and uchicago-statistics
def rebuild_uc_psd(source_id, unit, url):
    p = SOURCES_DIR / f"{source_id}.json"
    old = json.loads(p.read_text(encoding="utf-8"))
    labs = []
    seen = set()
    for rec in old["labs"]:
        prof_url = rec.get("profile_url")
        if not prof_url:
            continue
        pres = safe_fetch(prof_url)
        if pres.get("status") != 200 or not pres.get("html"):
            continue
        psoup = BeautifulSoup(pres["html"], "html.parser")
        for t in psoup.select("nav, header, footer, aside, .sidebar, script, style"):
            t.decompose()
        h1 = psoup.find("h1")
        pi = clean_name(h1.get_text(" ", strip=True)) if h1 else clean_name(rec["pi_name"])
        # strip trailing titles if any
        pi = re.split(r"\b(?:Chair|Professor|Assistant|Associate|Distinguished|Neubauer)\b", pi)[0].strip(" ,-|")
        if not pi or len(pi.split()) < 2:
            continue
        np = norm_pi(pi)
        if np in seen:
            continue
        seen.add(np)
        em, title, lurl, lname = extract_profile_info(str(psoup), prof_url, pi)
        # Reject anchor links or generic national lab links like physics.uchicago.edu/people/#argonne
        if lurl and ("#" in lurl or "physics.uchicago.edu/people" in lurl or "stat.uchicago.edu/people" in lurl or "argonne" in (lname or "").lower() or "fermilab" in (lname or "").lower()):
            lurl = None
            lname = None
        # Fix relative URL bug like .../david-awschalom/awschalomlab.uchicago.edu
        if lurl and "/people/profile/" in lurl and lurl.count(".edu") >= 2:
            tail = lurl.split("/")[-1]
            if "." in tail:
                lurl = "https://" + tail
                lname = f"{pi.split()[-1]} Lab"
        labs.append(make_lab_record(source_id, pi, title, em, None, lurl, lname, prof_url))
    return save_source(source_id, "University of Chicago", unit, "Chicago, IL", url, labs,
                       f"Parsed faculty profiles from {url} (excluding students, postdocs, staff, emeritus, and generic national-lab nav links); only named PI-led lab/group websites counted as research-lab.")

rebuild_uc_psd("uchicago-physics", "Department of Physics", "https://physics.uchicago.edu/people/")
rebuild_uc_psd("uchicago-statistics", "Department of Statistics", "https://stat.uchicago.edu/people/")

# Re-dedupe UChicago (pme -> cs -> physics -> statistics)
seen_uc = set()
for sid in ("uchicago-pme", "uchicago-cs", "uchicago-physics", "uchicago-statistics"):
    p = SOURCES_DIR / f"{sid}.json"
    if not p.exists(): continue
    d = json.loads(p.read_text(encoding="utf-8"))
    before = len(d["labs"])
    kept = []
    for l in d["labs"]:
        np = norm_pi(l.get("pi_name") or "")
        if np and np in seen_uc: continue
        if np: seen_uc.add(np)
        kept.append(l)
    if len(kept) != before:
        d["labs"] = kept
        p.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"DEDUPE {sid}: {before} -> {len(kept)}")

# 2. Build Shirley Ryan AbilityLab via each lab's /people page
res = safe_fetch("https://www.sralab.org/research")
soup = BeautifulSoup(res.get("html") or "", "html.parser")
lab_urls = []
seen_l = set()
for a in soup.find_all("a", href=True):
    lh = urljoin("https://www.sralab.org/research", a["href"])
    if "/research/labs/" not in lh or "/projects/" in lh:
        continue
    slug = lh.rstrip("/").split("/")[-1].lower()
    if any(k in slug for k in ("center", "cror", "max-nader", "bionic-medicine")):
        continue
    if lh not in seen_l:
        seen_l.add(lh)
        lab_urls.append(lh)

sra_labs = []
for lurl in lab_urls[:30]:
    lres = safe_fetch(lurl)
    if lres.get("status") != 200 or not lres.get("html"):
        continue
    lsoup = BeautifulSoup(lres["html"], "html.parser")
    h1 = lsoup.find("h1")
    lname = h1.get_text(" ", strip=True) if h1 else None
    if not lname or CENTER_RE.search(lname):
        continue
    # find people link
    ppl_url = None
    for a in lsoup.find_all("a", href=True):
        if a.get_text(" ", strip=True).lower() in ("people", "team", "members", "lab members"):
            ppl_url = urljoin(lurl, a["href"])
            break
    pi = None
    em = None
    if ppl_url:
        pres = safe_fetch(ppl_url)
        if pres.get("status") == 200 and pres.get("html"):
            ps = BeautifulSoup(pres["html"], "html.parser")
            for t in ps.select("nav, header, footer"): t.decompose()
            # First person heading or link is typically Lab Director / PI
            for el in ps.select("h2, h3, h4, a[href*='/researchers/']"):
                txt = clean_name(el.get_text(" ", strip=True))
                if not txt or len(txt.split()) < 2 or len(txt) > 50:
                    continue
                if re.search(r"\b(people|team|lab|research|director|faculty|staff|students|postdoc|alumni|former|contact|mission|news|projects|publications|principal\s+investigator)\b", txt, re.I):
                    continue
                pi = txt
                break
            for a in ps.select('a[href^="mailto:"]'):
                e = clean_email(a["href"])
                if e and not e.startswith(("info@", "research@", "contact@", "media@")):
                    em = e
                    break
    if pi:
        rec = make_lab_record("shirley-ryan-abilitylab", pi, "Lab Director / Principal Investigator", em, None, lurl, lname, ppl_url or lurl)
        rec["members_page_url"] = ppl_url
        sra_labs.append(rec)
save_source("shirley-ryan-abilitylab", "Shirley Ryan AbilityLab", "Research Labs", "Chicago, IL", "https://www.sralab.org/research", sra_labs,
            "Parsed individual PI-led research labs from sralab.org/research and their /people pages (excluding centers and clinical AbilityLabs).")

# 3. Check chemistry.northwestern.edu sitemap or menu for faculty directory URL
r = safe_fetch("https://chemistry.northwestern.edu/people/faculty/profiles/samuel-stupp")
s = BeautifulSoup(r.get("html") or "", "html.parser")
print("=== nu-chem profile breadcrumbs/nav ===")
for a in s.select("a[href*='people'], a[href*='faculty']")[:12]:
    print(" ", a.get_text(" ", strip=True)[:40], "->", urljoin("https://chemistry.northwestern.edu/people/faculty/profiles/samuel-stupp", a["href"]))
