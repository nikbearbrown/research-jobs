#!/usr/bin/env python3
"""Polite depth pass for Research Triangle:
- Strict per-host threading lock (1 request at a time per host).
- NIEHS: find Group Members / Staff subpage + PI email + extract current member list for eye-verification.
- Duke/UNC/NCSU: visit lab_website to find members_page_url, join_page_url, admin/PI emails, and enrich duke-mgm PI names.
"""
import json
import re
import sys
import threading
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from urllib.parse import urljoin, urlparse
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


def clean_email(em):
    if not em:
        return None
    em = em.replace("\ufeff", "").replace("mailto:", "").split("?")[0].strip()
    if ";" in em:
        em = em.split(";")[0].strip()
    return em if re.match(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$", em) else None


PEOPLE_RE = re.compile(r"\b(people|team|members|group\s+members|lab\s+members|personnel|staff|who\s+we\s+are|current\s+members|our\s+team|our\s+group)\b", re.I)
JOIN_RE = re.compile(r"\b(join|join\s+us|opportunities|openings|positions|careers|work\s+with\s+us|prospective|hiring|apply|fellowships?)\b", re.I)
BAD_NAV = re.compile(r"alumni|former|past|news|events|publications|donate|give|accessibility|privacy|login|search|twitter|linkedin|github|youtube", re.I)


def discover_subpages(lab_url: str):
    """Fetch lab homepage and find official people_url, join_url, and any PI/admin email."""
    try:
        res = safe_fetch(lab_url)
    except Exception:
        return None, None, None, None
    if res.get("status") != 200 or not res.get("html"):
        return None, None, None, None
    soup = BeautifulSoup(res["html"], "html.parser")
    host = urlparse(lab_url).netloc.lower()
    people_url = None
    join_url = None
    emails = []
    for a in soup.find_all("a", href=True):
        href = urljoin(lab_url, a["href"]).strip()
        txt = a.get_text(" ", strip=True)
        if href.startswith("mailto:"):
            em = clean_email(href)
            if em:
                emails.append(em)
            continue
        if not href.startswith("http") or "#" in href and href.split("#")[0].rstrip("/") == lab_url.rstrip("/"):
            continue
        if BAD_NAV.search(txt) or BAD_NAV.search(urlparse(href).path):
            continue
        # Prefer same host for subpages
        same_host = urlparse(href).netloc.lower() == host
        if not people_url and same_host and PEOPLE_RE.search(txt) and len(txt) < 40:
            if href.rstrip("/") != lab_url.rstrip("/"):
                people_url = href
        if not join_url and same_host and JOIN_RE.search(txt) and len(txt) < 45:
            if href.rstrip("/") != lab_url.rstrip("/"):
                join_url = href
    title_txt = soup.title.get_text(" ", strip=True) if soup.title else ""
    return people_url, join_url, emails[:2], title_txt


def process_niehs():
    p = SOURCES_DIR / "niehs-dir.json"
    d = json.loads(p.read_text(encoding="utf-8"))
    rosters = []
    found_staff = 0
    found_emails = 0
    for lab in d["labs"]:
        url = lab.get("lab_website") or lab.get("members_page_url")
        if not url:
            continue
        res = safe_fetch(url)
        if res.get("status") != 200 or not res.get("html"):
            continue
        soup = BeautifulSoup(res["html"], "html.parser")
        # Find Group Members / Staff link
        staff_url = None
        for a in soup.find_all("a", href=True):
            t = a.get_text(" ", strip=True).lower()
            h = urljoin(url, a["href"])
            if "niehs.nih.gov" in h and any(k in t for k in ("group members", "members", "staff")) and h.rstrip("/") != url.rstrip("/"):
                if url.rstrip("/") in h or "/staff" in h or "/members" in h:
                    staff_url = h
                    break
        # Find PI email on group page
        if not lab.get("pi_email"):
            for a in soup.select("a[href^='mailto:']"):
                em = clean_email(a["href"])
                if em and "niehs.nih.gov" in em and not em.startswith(("webcenter", "info", "niehs")):
                    lab["pi_email"] = em
                    found_emails += 1
                    break
        if staff_url:
            lab["members_page_url"] = staff_url
            found_staff += 1
            sres = safe_fetch(staff_url)
            if sres.get("status") == 200 and sres.get("html"):
                ssoup = BeautifulSoup(sres["html"], "html.parser")
                # NIEHS staff pages list people in main content area with headings/cards
                main = ssoup.select_one("#main-content, main, .main-content, #content") or ssoup
                # Stop before Alumni / Former section if present
                names = []
                for el in main.find_all(["h2", "h3", "h4", "strong", "p"]):
                    txt = el.get_text(" ", strip=True)
                    if re.search(r"\b(alumni|former|past\s+members|former\s+members)\b", txt, re.I):
                        break
                    if el.name in ("h3", "h4") and 4 < len(txt) < 75 and not re.search(r"menu|navigation|contact|research|publications|overview|highlights|group\s+members|staff", txt, re.I):
                        if len(txt.split()) >= 2:
                            names.append(txt)
                if names:
                    rosters.append((lab["id"], lab["lab_name"], staff_url, names))
    p.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"NIEHS: found {found_staff} staff subpages, {found_emails} PI emails, {len(rosters)} candidate rosters", flush=True)
    # Save candidate rosters for eye-verification
    (ROOT / "data/expansion/research-triangle/2026-12-30/niehs-rosters-review.json").write_text(
        json.dumps(rosters, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    for lid, lname, surl, names in rosters[:15]:
        print(f"  NIEHS {lid}: {len(names)} -> {names[:6]}")


def process_uni_labs():
    sids = [
        "duke-bme", "duke-ece", "duke-mems", "duke-cs", "duke-biology", "duke-chemistry",
        "duke-physics", "duke-neurobiology", "duke-mgm",
        "unc-cs", "unc-bme", "unc-biology", "unc-chemistry", "unc-physics-astronomy",
        "unc-biochemistry-biophysics", "unc-pharmacology",
        "ncsu-csc", "ncsu-ece", "ncsu-mae", "ncsu-cbe", "ncsu-biology", "ncsu-chemistry", "ncsu-physics",
    ]
    jobs = []
    loaded = {}
    for sid in sids:
        p = SOURCES_DIR / f"{sid}.json"
        if not p.exists():
            continue
        d = json.loads(p.read_text(encoding="utf-8"))
        loaded[sid] = (p, d)
        for idx, lab in enumerate(d["labs"]):
            if lab["kind"] == "research-lab" and lab.get("lab_website"):
                jobs.append((sid, idx, lab["lab_website"]))

    print(f"Discovering people/join pages across {len(jobs)} university research labs (strict 1 req/host lock)...", flush=True)
    new_people = 0
    new_join = 0
    new_email = 0
    with ThreadPoolExecutor(max_workers=8) as ex:
        futs = {ex.submit(discover_subpages, url): (sid, idx) for sid, idx, url in jobs}
        for f in as_completed(futs):
            sid, idx = futs[f]
            try:
                purl, jurl, emails, _ = f.result()
                lab = loaded[sid][1]["labs"][idx]
                if purl and not lab.get("members_page_url"):
                    lab["members_page_url"] = purl
                    new_people += 1
                if jurl and not lab.get("join_page_url"):
                    lab["join_page_url"] = jurl
                    new_join += 1
                if emails and not lab.get("pi_email"):
                    lab["pi_email"] = emails[0]
                    new_email += 1
            except Exception:
                pass

    for sid, (p, d) in loaded.items():
        p.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"University labs updated: +{new_people} people pages, +{new_join} join pages, +{new_email} PI emails", flush=True)


if __name__ == "__main__":
    process_niehs()
    process_uni_labs()
