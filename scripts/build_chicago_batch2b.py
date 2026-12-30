#!/usr/bin/env python3
"""Chicago Batch 2b: UChicago CS/PME/Physics/Stat, Northwestern Phys/MolBio/Neuro/Feinberg-MI, TTIC, Shirley Ryan AbilityLab."""
import csv, json, re, sys, urllib.parse
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from urllib.parse import urljoin
from bs4 import BeautifulSoup

ROOT = Path("/workspace/research-jobs")
sys.path.insert(0, str(ROOT / "scripts"))
from build_chicago_batch1 import (
    SOURCES_DIR, TARGETS_CSV, safe_fetch, clean_name, norm_pi, clean_email,
    extract_profile_info, make_lab_record, save_source, CENTER_RE,
)

def build_uchicago_cs_fixed():
    url = "https://cs.uchicago.edu/people/uchicago-faculty/full-time-faculty/"
    res = safe_fetch(url)
    soup = BeautifulSoup(res.get("html") or "", "html.parser")
    for t in soup.select("nav, header, footer"): t.decompose()
    main = soup.select_one("main, #main, article, .entry-content") or soup
    cands = []
    seen = set()
    skip = ("/uchicago-faculty/", "/affiliated-faculty/", "/phds-post-docs/", "/staff/", "/in-memoriam/", "/on-the-job-market/", "/mpcs-faculty/", "/emeritus-faculty/", "/all-faculty/")
    for a in main.select("a[href*='/people/']"):
        href = urljoin(url, a["href"]).rstrip("/") + "/"
        if any(k in href for k in skip) or href.rstrip("/").endswith("/people"):
            continue
        if href in seen:
            continue
        seen.add(href)
        # Try text or card heading or slug
        txt = clean_name(a.get_text(" ", strip=True))
        if not txt or len(txt.split()) < 2:
            parent = a.find_parent(["div", "article", "li"])
            h = parent.find(["h2", "h3", "h4"]) if parent else None
            txt = clean_name(h.get_text(" ", strip=True)) if h else ""
        if not txt or len(txt.split()) < 2:
            slug = href.rstrip("/").split("/")[-1]
            txt = " ".join(w.capitalize() for w in slug.split("-"))
        cands.append((txt, href))
    labs = []
    for pi, prof_url in cands[:100]:
        pres = safe_fetch(prof_url)
        if pres.get("status") == 200 and pres.get("html"):
            psoup = BeautifulSoup(pres["html"], "html.parser")
            h1 = psoup.find("h1")
            real_pi = clean_name(h1.get_text(" ", strip=True)) if h1 else pi
            if real_pi and len(real_pi.split()) >= 2 and len(real_pi) < 55:
                pi = real_pi
            em, title, lurl, lname = extract_profile_info(pres["html"], prof_url, pi)
            labs.append(make_lab_record("uchicago-cs", pi, title, em, None, lurl, lname, prof_url))
    return save_source("uchicago-cs", "University of Chicago", "Department of Computer Science", "Chicago, IL", url, labs,
                       "Parsed full-time faculty directory and individual profiles from cs.uchicago.edu; only named lab/group websites counted as research-lab.")

def build_uchicago_pme():
    url = "https://pme.uchicago.edu/faculty-research/faculty-directory"
    res = safe_fetch(url)
    soup = BeautifulSoup(res.get("html") or "", "html.parser")
    for t in soup.select("nav, header, footer"): t.decompose()
    labs = []
    seen = set()
    for a in soup.select("a[href*='/directory/']"):
        prof_url = urljoin(url, a["href"])
        pi = clean_name(a.get_text(" ", strip=True))
        if not pi or len(pi.split()) < 2 or len(pi) > 55:
            continue
        np = norm_pi(pi)
        if np in seen:
            continue
        seen.add(np)
        card = a.find_parent(["article", "div", "li"])
        # climb one more level if card only wraps the heading
        if card and not card.find("a", href=re.compile(r"^mailto:")) and card.parent and len(card.parent.get_text(" ", strip=True)) < 1500:
            card = card.parent
        em = None
        lurl = None
        lname = None
        title = None
        if card:
            em_a = card.find("a", href=re.compile(r"^mailto:"))
            if em_a:
                em = clean_email(em_a["href"])
            for lk in card.find_all("a", href=True):
                lh = urljoin(url, lk["href"])
                lt = lk.get_text(" ", strip=True)
                if lh == prof_url or lh.startswith("mailto:") or not lh.startswith("http"):
                    continue
                if re.search(r"\b(lab|laboratory|group|research\s+group)\b", lt, re.I) and not CENTER_RE.search(lt):
                    lurl = lh
                    lname = lt
                    break
            # grab title snippet
            txt = card.get_text(" | ", strip=True)
            m = re.search(r"(Professor[^|]{0,120})", txt)
            if m:
                title = m.group(1).strip()
        labs.append(make_lab_record("uchicago-pme", pi, title, em, None, lurl, lname, prof_url))
    return save_source("uchicago-pme", "University of Chicago", "Pritzker School of Molecular Engineering", "Chicago, IL", url, labs,
                       "Parsed PME faculty directory (pme.uchicago.edu); only faculty with an explicitly named lab/group link counted as research-lab.")

def build_uchicago_psd(source_id, unit, url):
    res = safe_fetch(url)
    soup = BeautifulSoup(res.get("html") or "", "html.parser")
    for t in soup.select("nav, header, footer"): t.decompose()
    cands = []
    seen = set()
    for a in soup.select("a[href*='/people/profile/']"):
        prof_url = urljoin(url, a["href"])
        full_txt = a.get_text(" ", strip=True)
        # Skip grad students, postdocs, staff, emeritus, admin
        if re.search(r"\b(graduate\s+student|postdoctoral|postdoc|administrator|staff|emeritus|emerita|lecturer|instructional|preceptor|visiting)\b", full_txt, re.I):
            continue
        if not re.search(r"\b(professor|chair)\b", full_txt, re.I):
            continue
        # Extract name (often repeated twice before title, or in a child span/h3)
        h = a.find(["h2", "h3", "h4", "strong", ".name"])
        if h:
            pi = clean_name(h.get_text(" ", strip=True))
        else:
            # take text before Professor/Chair
            m = re.split(r"\b(?:Assistant|Associate|Neubauer|Distinguished|Named|Chair|Professor)\b", full_txt, maxsplit=1)[0].strip()
            # handle duplicated name "David Schmitz David Schmitz"
            toks = m.split()
            if len(toks) >= 4 and len(toks) % 2 == 0 and toks[:len(toks)//2] == toks[len(toks)//2:]:
                m = " ".join(toks[:len(toks)//2])
            pi = clean_name(m)
        if not pi or len(pi.split()) < 2 or len(pi) > 55:
            continue
        np = norm_pi(pi)
        if np in seen:
            continue
        seen.add(np)
        cands.append((pi, prof_url))
    labs = []
    for pi, prof_url in cands[:80]:
        pres = safe_fetch(prof_url)
        if pres.get("status") == 200 and pres.get("html"):
            em, title, lurl, lname = extract_profile_info(pres["html"], prof_url, pi)
            labs.append(make_lab_record(source_id, pi, title, em, None, lurl, lname, prof_url))
    return save_source(source_id, "University of Chicago", unit, "Chicago, IL", url, labs,
                       f"Parsed faculty profiles from {url} (excluding students, postdocs, staff, emeritus); only named lab/group websites counted as research-lab.")

def build_nu_weinberg(source_id, unit, url, href_substr):
    res = safe_fetch(url)
    soup = BeautifulSoup(res.get("html") or "", "html.parser")
    for t in soup.select("nav, header, footer"): t.decompose()
    cands = []
    seen = set()
    for a in soup.select(f"a[href*='{href_substr}']"):
        href = urljoin(url, a["href"])
        if href.endswith("index.html") or "#" in href:
            continue
        pi = clean_name(a.get_text(" ", strip=True))
        if not pi or len(pi.split()) < 2 or len(pi) > 55:
            continue
        np = norm_pi(pi)
        if np in seen:
            continue
        cont = a.find_parent(["div", "article", "li"])
        em_a = cont.find("a", href=re.compile(r"^mailto:")) if cont else None
        em = clean_email(em_a["href"]) if em_a else None
        seen.add(np)
        cands.append((pi, href, em))
    labs = []
    for pi, prof_url, dir_em in cands[:80]:
        pres = safe_fetch(prof_url)
        if pres.get("status") == 200 and pres.get("html"):
            em, title, lurl, lname = extract_profile_info(pres["html"], prof_url, pi)
            labs.append(make_lab_record(source_id, pi, title, em or dir_em, None, lurl, lname, prof_url))
        else:
            labs.append(make_lab_record(source_id, pi, None, dir_em, None, None, None, prof_url))
    return save_source(source_id, "Northwestern University", unit, "Evanston, IL", url, labs,
                       f"Parsed Weinberg core faculty directory and profiles from {url}; only named lab/group websites counted as research-lab.")

def build_nu_molbio():
    url = "https://molbiosci.northwestern.edu/people/core-faculty/index.html"
    res = safe_fetch(url)
    soup = BeautifulSoup(res.get("html") or "", "html.parser")
    for t in soup.select("nav, header, footer"): t.decompose()
    cands = []
    seen = set()
    for a in soup.select('a[href^="mailto:"]'):
        em = clean_email(a["href"])
        if not em or em.startswith(("molbiosci@", "info@", "admin@")):
            continue
        # Walk up to card container with a heading or profile link
        card = a.parent
        for _ in range(4):
            if card and (card.find(["h2", "h3", "h4"]) or card.find("a", href=re.compile(r"\.html$"))):
                break
            card = card.parent if card else None
        if not card:
            continue
        h = card.find(["h2", "h3", "h4"])
        pi = clean_name(h.get_text(" ", strip=True)) if h else ""
        prof_url = url
        for lk in card.find_all("a", href=True):
            lh = urljoin(url, lk["href"])
            if lh.endswith(".html") and "index.html" not in lh and "northwestern.edu" in lh:
                prof_url = lh
                if not pi:
                    pi = clean_name(lk.get_text(" ", strip=True))
                break
        if not pi or len(pi.split()) < 2 or len(pi) > 55:
            continue
        np = norm_pi(pi)
        if np in seen:
            continue
        seen.add(np)
        cands.append((pi, prof_url, em))
    labs = []
    for pi, prof_url, dir_em in cands[:80]:
        if prof_url != url:
            pres = safe_fetch(prof_url)
            if pres.get("status") == 200 and pres.get("html"):
                em, title, lurl, lname = extract_profile_info(pres["html"], prof_url, pi)
                labs.append(make_lab_record("northwestern-molecular-biosciences", pi, title, em or dir_em, None, lurl, lname, prof_url))
                continue
        labs.append(make_lab_record("northwestern-molecular-biosciences", pi, None, dir_em, None, None, None, prof_url))
    return save_source("northwestern-molecular-biosciences", "Northwestern University", "Department of Molecular Biosciences", "Evanston, IL", url, labs,
                       "Parsed Molecular Biosciences core faculty directory and profiles; only named lab/group websites counted as research-lab.")

def build_nu_fb_mi():
    url = "https://www.feinberg.northwestern.edu/sites/microbiology-immunology/faculty/a-z.html"
    res = safe_fetch(url)
    if res.get("status") != 200 or not res.get("html"):
        url = "https://www.feinberg.northwestern.edu/sites/microbiology-immunology/faculty/index.html"
        res = safe_fetch(url)
    soup = BeautifulSoup(res.get("html") or "", "html.parser")
    for t in soup.select("nav, header, footer"): t.decompose()
    cands = []
    seen = set()
    for a in soup.select("a[href*='profile.html?xid=']"):
        href = urljoin(url, a["href"])
        raw = a.get_text(" ", strip=True)
        # "Cianciotto, Nicholas" -> "Nicholas Cianciotto"
        if "," in raw:
            parts = [p.strip() for p in raw.split(",", 1)]
            raw = f"{parts[1]} {parts[0]}"
        pi = clean_name(raw)
        if not pi or len(pi.split()) < 2 or len(pi) > 55:
            continue
        np = norm_pi(pi)
        if np in seen:
            continue
        seen.add(np)
        cands.append((pi, href))
    labs = []
    for pi, prof_url in cands[:80]:
        pres = safe_fetch(prof_url)
        if pres.get("status") == 200 and pres.get("html"):
            em, title, lurl, lname = extract_profile_info(pres["html"], prof_url, pi)
            labs.append(make_lab_record("northwestern-feinberg-micro-imm", pi, title, em, None, lurl, lname, prof_url))
    return save_source("northwestern-feinberg-micro-imm", "Northwestern University", "Department of Microbiology-Immunology (Feinberg)", "Chicago, IL", url, labs,
                       "Parsed Feinberg Microbiology-Immunology faculty profiles; only named lab/group websites counted as research-lab.")

def build_ttic():
    url = "https://www.ttic.edu/faculty/"
    res = safe_fetch(url)
    soup = BeautifulSoup(res.get("html") or "", "html.parser")
    for t in soup.select("nav, header, footer"): t.decompose()
    labs = []
    seen = set()
    for h2 in soup.select("h2"):
        name = clean_name(h2.get_text(" ", strip=True))
        if not name or len(name.split()) < 2 or len(name) > 50:
            continue
        if re.search(r"\b(faculty|tenure|research|visiting|emeritus|adjunct|affiliated|alumni|staff|students)\b", name, re.I):
            continue
        np = norm_pi(name)
        if np in seen:
            continue
        seen.add(np)
        # look at parent container for title and homepage
        card = h2.parent
        title = None
        h3 = card.find("h3") if card else None
        if h3:
            title = h3.get_text(" ", strip=True)[:150]
        prof_url = url
        lurl = None
        lname = None
        if card:
            for a in card.find_all("a", href=True):
                lh = urljoin(url, a["href"])
                lt = a.get_text(" ", strip=True)
                if "home page" in lt.lower() or "website" in lt.lower():
                    prof_url = lh
                elif re.search(r"\b(lab|laboratory|group)\b", lt, re.I) and not CENTER_RE.search(lt):
                    lurl = lh
                    lname = lt
        labs.append(make_lab_record("ttic", name, title, None, None, lurl, lname, prof_url))
    return save_source("ttic", "Toyota Technological Institute at Chicago", "TTIC Research Faculty", "Chicago, IL", url, labs,
                       "Parsed TTIC faculty directory; faculty with only personal homepages kept as faculty-no-lab per strict Boston schema.")

def build_sralab():
    url = "https://www.sralab.org/research"
    res = safe_fetch(url)
    soup = BeautifulSoup(res.get("html") or "", "html.parser")
    lab_urls = []
    seen = set()
    for a in soup.find_all("a", href=True):
        lh = urljoin(url, a["href"])
        if "/research/labs/" not in lh or "/projects/" in lh:
            continue
        slug = lh.rstrip("/").split("/")[-1].lower()
        if any(k in slug for k in ("center", "cror", "max-nader", "bionic-medicine")):
            continue
        if lh not in seen:
            seen.add(lh)
            lab_urls.append(lh)
    labs = []
    for lurl in lab_urls[:40]:
        lres = safe_fetch(lurl)
        if lres.get("status") != 200 or not lres.get("html"):
            continue
        lsoup = BeautifulSoup(lres["html"], "html.parser")
        for t in lsoup.select("nav, header, footer"): t.decompose()
        h1 = lsoup.find("h1")
        lname = h1.get_text(" ", strip=True) if h1 else None
        if not lname or CENTER_RE.search(lname):
            continue
        # Find PI / Lab Director
        pi = None
        em = None
        for a in lsoup.select('a[href^="mailto:"]'):
            e = clean_email(a["href"])
            if e and not e.startswith(("info@", "research@", "contact@", "media@")):
                em = e
                break
        # look for /researchers/ link
        for a in lsoup.select("a[href*='/researchers/']"):
            cand = clean_name(a.get_text(" ", strip=True))
            if cand and len(cand.split()) >= 2 and len(cand) < 50:
                pi = cand
                break
        if pi:
            labs.append(make_lab_record("shirley-ryan-abilitylab", pi, None, em, None, lurl, lname, lurl))
    return save_source("shirley-ryan-abilitylab", "Shirley Ryan AbilityLab", "Research Labs", "Chicago, IL", url, labs,
                       "Parsed individual PI-led research labs from sralab.org/research (excluding centers and clinical AbilityLabs).")

def main():
    tasks = [
        ("uchicago-cs", build_uchicago_cs_fixed),
        ("uchicago-pme", build_uchicago_pme),
        ("uchicago-physics", lambda: build_uchicago_psd("uchicago-physics", "Department of Physics", "https://physics.uchicago.edu/people/")),
        ("uchicago-statistics", lambda: build_uchicago_psd("uchicago-statistics", "Department of Statistics", "https://stat.uchicago.edu/people/")),
        ("northwestern-physics", lambda: build_nu_weinberg("northwestern-physics", "Department of Physics and Astronomy", "https://physics.northwestern.edu/people/faculty/core-faculty/index.html", "/people/faculty/core-faculty/")),
        ("northwestern-molecular-biosciences", build_nu_molbio),
        ("northwestern-neurobiology", lambda: build_nu_weinberg("northwestern-neurobiology", "Department of Neurobiology", "https://neurobiology.northwestern.edu/people/core-faculty/index.html", "/people/core-faculty/")),
        ("northwestern-feinberg-micro-imm", build_nu_fb_mi),
        ("ttic", build_ttic),
        ("shirley-ryan-abilitylab", build_sralab),
    ]
    with ThreadPoolExecutor(max_workers=8) as ex:
        futs = {ex.submit(fn): name for name, fn in tasks}
        for f in as_completed(futs):
            try:
                f.result()
            except Exception as e:
                print(f"ERR {futs[f]}: {e}", flush=True)

    # Dedupe Northwestern across all NU sources
    seen_nu = set()
    nu_ids = ("northwestern-cs", "northwestern-bme", "northwestern-ece", "northwestern-me", "northwestern-mse", "northwestern-chbe",
              "northwestern-physics", "northwestern-molecular-biosciences", "northwestern-neurobiology", "northwestern-feinberg-micro-imm")
    for sid in nu_ids:
        p = SOURCES_DIR / f"{sid}.json"
        if not p.exists(): continue
        d = json.loads(p.read_text(encoding="utf-8"))
        before = len(d["labs"])
        kept = []
        for l in d["labs"]:
            np = norm_pi(l.get("pi_name") or "")
            if np and np in seen_nu: continue
            if np: seen_nu.add(np)
            kept.append(l)
        if len(kept) != before:
            d["labs"] = kept
            p.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            print(f"DEDUPE {sid}: {before} -> {len(kept)}")

    # Dedupe UChicago across all UChicago sources
    seen_uc = set()
    for sid in ("uchicago-cs", "uchicago-pme", "uchicago-physics", "uchicago-statistics"):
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

    # Update targets.csv
    url_updates = {
        "uchicago-pme": "https://pme.uchicago.edu/faculty-research/faculty-directory",
        "uchicago-physics": "https://physics.uchicago.edu/people/",
        "uchicago-statistics": "https://stat.uchicago.edu/people/",
        "northwestern-molecular-biosciences": "https://molbiosci.northwestern.edu/people/core-faculty/index.html",
        "northwestern-neurobiology": "https://neurobiology.northwestern.edu/people/core-faculty/index.html",
        "northwestern-feinberg-micro-imm": "https://www.feinberg.northwestern.edu/sites/microbiology-immunology/faculty/a-z.html",
        "shirley-ryan-abilitylab": "https://www.sralab.org/research",
    }
    done_ids = set(t[0] for t in tasks)
    with TARGETS_CSV.open(newline="", encoding="utf-8") as f:
        r = csv.DictReader(f)
        fns = r.fieldnames
        rows = list(r)
    for row in rows:
        if row["id"] in done_ids:
            row["status"] = "partial"
            if row["id"] in url_updates:
                row["people_url"] = url_updates[row["id"]]
    with TARGETS_CSV.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fns)
        w.writeheader()
        w.writerows(rows)

if __name__ == "__main__":
    main()
