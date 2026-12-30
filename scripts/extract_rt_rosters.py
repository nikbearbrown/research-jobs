#!/usr/bin/env python3
"""Extract candidate current-only rosters for eye-verification:
1. Fix NIEHS members_page_url (never portal.niehs.nih.gov/staff/) and parse in-page Group Members tab/section.
2. Fetch ~90 Duke/UNC/NCSU members_page_url pages (strict 1 req/host lock) and extract candidate current members.
"""
import json
import re
import sys
import threading
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from urllib.parse import urlparse
from bs4 import BeautifulSoup

ROOT = Path("/workspace/research-jobs")
sys.path.insert(0, str(ROOT / "scripts"))
from fetch import fetch

SOURCES_DIR = ROOT / "data" / "sources"
_host_locks = defaultdict(threading.Lock)
_locks_guard = threading.Lock()


def safe_fetch(url):
    host = urlparse(url).netloc.lower()
    with _locks_guard:
        lk = _host_locks[host]
    with lk:
        return fetch(url)


# 1. Fix NIEHS and inspect in-page Group Members
def parse_niehs_members():
    p = SOURCES_DIR / "niehs-dir.json"
    d = json.loads(p.read_text(encoding="utf-8"))
    niehs_cands = []
    for lab in d["labs"]:
        url = lab.get("lab_website")
        if lab.get("members_page_url") and "portal.niehs.nih.gov" in lab["members_page_url"]:
            lab["members_page_url"] = url
        if not url:
            continue
        res = safe_fetch(url)
        html = res.get("html") or ""
        soup = BeautifulSoup(html, "html.parser")
        for tag in soup.select("footer, nav, header, .left-nav, script, style"):
            tag.decompose()
        # NIEHS group pages have a Group Members section/tab (often #members or .group-members or h2/h3 "Group Members")
        members = []
        # Look for member cards or headings containing Ph.D., M.S., B.S., Fellow, Biologist, Technician, Scientist
        body = soup.select_one("#main-content, main, .main-content, article") or soup
        # Check for "Group Members" heading or tab
        gm_heading = None
        for el in body.find_all(["h2", "h3", "h4", "button", "a"]):
            if re.search(r"group\s+members|lab\s+members", el.get_text(" ", strip=True), re.I):
                gm_heading = el
                break
        if gm_heading:
            # Look at sibling/parent container for person names
            cont = gm_heading.find_parent(["section", "div"]) or body
            for p_el in cont.find_all(["h3", "h4", "h5", "strong", "dt", "p"]):
                t = p_el.get_text(" ", strip=True)
                if re.search(r"\b(alumni|former|past)\b", t, re.I):
                    break
                if re.search(r",\s*(Ph\.?D\.?|M\.?D\.?|M\.?S\.?|B\.?S\.?|B\.?A\.?|D\.?Phil\.?|M\.?P\.?H\.?|D\.?V\.?M\.?)", t):
                    name = re.sub(r",.*$", "", t).strip()
                    if 3 < len(name) < 50 and len(name.split()) >= 2 and name not in members:
                        members.append(name)
        if members:
            niehs_cands.append({"source": "niehs-dir", "id": lab["id"], "lab_name": lab["lab_name"], "pi": lab["pi_name"], "url": url, "members": members})
    p.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"NIEHS fixed; in-page Group Members found for {len(niehs_cands)}/50 groups.")
    return niehs_cands


ALUMNI_RE = re.compile(r"\b(alumni|alumnae|alumnus|former\s+members?|former\s+lab|past\s+members?|previous\s+members?|lab\s+alumni|where\s+are\s+they\s+now|graduated)\b", re.I)
EXCLUDE_ROLE_RE = re.compile(r"\b(administrative|admin\s+assistant|lab\s+manager\s+admin|coordinator|clinical\s+fellow|rotation\s+student|visiting\s+high\s+school|collaborator|affiliates?)\b", re.I)
ROLE_HINT_RE = re.compile(r"\b(principal\s+investigator|professor|postdoc|postdoctoral|ph\.?d\.?\s+student|graduate\s+student|grad\s+student|doctoral|research\s+associate|research\s+scientist|research\s+specialist|research\s+technician|lab\s+technician|undergraduate|master|m\.?s\.?\s+student|staff\s+scientist|lab\s+manager|bioinformatician)\b", re.I)
BAD_NAME_RE = re.compile(r"\b(home|about|research|publications?|people|team|members|contact|join|news|events|gallery|photos|links|funding|projects?|teaching|courses?|software|code|data|resources?|search|menu|skip|copyright|university|department|duke|unc|nc\s+state|laboratory|lab\b|group\b|current|principal\s+investigator|postdoc|graduate|undergraduate|students?|staff|faculty|alumni|former|openings|positions)\b", re.I)


def extract_current_members(url: str, pi_name: str):
    try:
        res = safe_fetch(url)
    except Exception:
        return None
    if res.get("status") != 200 or not res.get("html"):
        return None
    soup = BeautifulSoup(res["html"], "html.parser")
    for tag in soup.select("footer, nav, header, script, style, aside, .sidebar, .footer, .menu"):
        tag.decompose()
    main = soup.select_one("main, #main, #content, .entry-content, article, .site-content, .page-content") or soup
    # Walk headings/paragraphs/list items in document order, stopping at Alumni/Former
    names = []
    seen = set()
    has_alumni_section = False
    for el in main.find_all(["h1", "h2", "h3", "h4", "h5", "strong", "b"]):
        txt = re.sub(r"\s+", " ", el.get_text(" ", strip=True)).strip()
        if not txt:
            continue
        if ALUMNI_RE.search(txt):
            has_alumni_section = True
            break
        # Clean degree suffix
        cleaned = re.sub(r",\s*(Ph\.?D\.?|M\.?D\.?|M\.?S\.?|B\.?S\.?|B\.?A\.?|D\.?Phil\.?|M\.?P\.?H\.?).*$", "", txt, flags=re.I).strip()
        cleaned = re.sub(r"^(Dr\.?|Prof\.?)\s+", "", cleaned, flags=re.I).strip()
        # Check parent text for excluded roles
        parent_txt = el.parent.get_text(" ", strip=True)[:200] if el.parent else ""
        if EXCLUDE_ROLE_RE.search(parent_txt):
            continue
        # Must look like a 2-4 word person name (Title Case)
        toks = cleaned.split()
        if not (2 <= len(toks) <= 4) or len(cleaned) > 45:
            continue
        if BAD_NAME_RE.search(cleaned):
            continue
        if not all(re.match(r"^[A-Z][a-zA-Z'\-\.]+$", t) for t in toks):
            continue
        key = cleaned.lower()
        if key not in seen:
            seen.add(key)
            names.append(cleaned)
    # Require at least 2 names and <= 35 (sanity bound) and PI last name present (or PI included)
    if 2 <= len(names) <= 35:
        pi_last = pi_name.split()[-1].lower() if pi_name else ""
        pi_present = bool(pi_last and any(pi_last in n.lower() for n in names))
        return {"names": names, "pi_present": pi_present, "has_alumni_cutoff": has_alumni_section}
    return None


def main():
    niehs_cands = parse_niehs_members()
    sids = [
        "duke-bme", "duke-ece", "duke-mems", "duke-biology", "duke-chemistry",
        "duke-neurobiology", "duke-mgm",
        "unc-biology", "unc-cs", "unc-chemistry", "unc-pharmacology", "unc-biochemistry-biophysics",
        "ncsu-csc", "ncsu-chemistry", "ncsu-ece", "ncsu-cbe", "ncsu-physics", "ncsu-mae", "ncsu-biology",
    ]
    jobs = []
    for sid in sids:
        p = SOURCES_DIR / f"{sid}.json"
        if not p.exists():
            continue
        d = json.loads(p.read_text(encoding="utf-8"))
        for lab in d["labs"]:
            if lab["kind"] == "research-lab" and lab.get("members_page_url") and lab.get("member_count") is None:
                jobs.append((sid, lab["id"], lab["lab_name"], lab.get("pi_name"), lab["members_page_url"]))

    print(f"Checking {min(len(jobs), 120)} university people pages for structured current-only rosters...", flush=True)
    uni_cands = []
    with ThreadPoolExecutor(max_workers=8) as ex:
        futs = {ex.submit(extract_current_members, url, pi): (sid, lid, lname, pi, url) for sid, lid, lname, pi, url in jobs[:120]}
        for f in as_completed(futs):
            sid, lid, lname, pi, url = futs[f]
            try:
                r = f.result()
                if r:
                    uni_cands.append({"source": sid, "id": lid, "lab_name": lname, "pi": pi, "url": url, **r})
            except Exception:
                pass

    all_cands = niehs_cands + uni_cands
    out_path = ROOT / "data/expansion/research-triangle/2026-12-30/rosters-for-review.json"
    out_path.write_text(json.dumps(all_cands, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Found {len(uni_cands)} university candidate rosters (+ {len(niehs_cands)} NIEHS) -> saved to rosters-for-review.json")
    for c in all_cands[:40]:
        names = c.get("names") or c.get("members") or []
        pi_flag = c.get("pi_present", True)
        print(f"  {c['id']:38s} | n={len(names):2d} | pi={str(pi_flag):5s} | {names[:6]}")
    if len(all_cands) > 40:
        print(f"  ... ({len(all_cands) - 40} more in rosters-for-review.json)")

if __name__ == "__main__":
    main()
