#!/usr/bin/env python3
"""Build Chicago Region (Rank 7) Batch 1:
- uchicago-cs (UChicago Computer Science full-time faculty + profiles)
- northwestern-cs (Northwestern McCormick Computer Science faculty + profiles)
- northwestern-bme (Northwestern McCormick Biomedical Engineering faculty + profiles)
- uic-cs (UIC Computer Science faculty + profiles)
- uic-bme (UIC Biomedical Engineering faculty + profiles)
Strict Boston schema, strict 1 req/host lock, never infer a lab from a faculty title alone.
"""
import csv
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
TARGETS_CSV = ROOT / "data" / "targets.csv"
COV_DIR = ROOT / "data" / "expansion" / "chicago" / "2026-12-30"
CHECKED_ON = "2026-12-30"

_host_locks = defaultdict(threading.Lock)
_locks_guard = threading.Lock()


def safe_fetch(url):
    host = urlparse(url).netloc.lower()
    with _locks_guard:
        lk = _host_locks[host]
    with lk:
        return fetch(url)


def slugify(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", (text or "").lower()).strip("-")
    return re.sub(r"-+", "-", s)


def clean_name(name: str) -> str:
    n = re.sub(r"\s+", " ", name or "").strip()
    n = re.sub(r",\s*(Ph\.?D\.?|M\.?D\.?|D\.?Phil\.?|M\.?S\.?|Sc\.?D\.?|P\.?E\.?|F\.?A\.?I\.?M\.?B\.?E\.?).*$", "", n, flags=re.I).strip()
    n = re.sub(r"^(Dr\.?|Prof\.?)\s+", "", n, flags=re.I).strip()
    if "," in n and len(n.split(",")) == 2:
        parts = [p.strip() for p in n.split(",")]
        if parts[0] and parts[1] and len(parts[0].split()) <= 2:
            n = f"{parts[1]} {parts[0]}"
    return n


def norm_pi(name: str) -> str:
    n = clean_name(name).lower()
    toks = [t for t in re.split(r"[^a-z]+", n) if len(t) > 1]
    return f"{toks[0]} {toks[-1]}" if len(toks) >= 2 else " ".join(toks)


def clean_email(em):
    if not em:
        return None
    em = em.replace("\ufeff", "").replace("mailto:", "").split("?")[0].strip()
    if ";" in em:
        em = em.split(";")[0].strip()
    return em if re.match(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$", em) else None


BAD_DOMAINS = (
    "pubmed.ncbi", "ncbi.nlm.nih.gov", "orcid.org", "scholar.google", "twitter.com",
    "x.com", "linkedin.com", "facebook.com", "youtube.com", "instagram.com",
    "researchgate.net", "scopus.com", "admissions.", "apply.", "giving.", "alumni.",
    "calendar.", "events.", "news.", "dblp.org", "acm.org", "ieee.org", "arxiv.org",
    "bsky.app", "wikipedia.org",
)
BAD_TEXT = (
    "pubmed", "google scholar", "orcid", "cv", "curriculum vitae", "linkedin", "twitter",
    "publications", "apply", "visit", "directory", "email", "phone", "read more",
    "learn more", "download", "pdf", "news", "calendar", "faculty", "staff", "students",
    "dblp", "github", "personal website", "personal homepage",
)
CENTER_RE = re.compile(r"\b(center|centre|institute|consortium|core\s+facility|shared\s+resource|office\s+of|program\s+in|department\s+of|division\s+of|school\s+of|college\s+of|initiative|alliance)\b", re.I)


def extract_profile_info(html: str, page_url: str, pi_name: str):
    soup = BeautifulSoup(html or "", "html.parser")
    for tag in soup.select("footer, nav, header, script, style"):
        tag.decompose()
    main = soup.select_one("main, #main, #content, article, .entry-content, .content") or soup
    email = None
    for a in main.select("a[href^='mailto:']"):
        em = clean_email(a["href"])
        if em and not em.startswith(("info@", "admin@", "chair@", "webmaster@", "contact@", "help@", "cs@", "bme@")):
            email = em
            break
    title = None
    for sel in (".title", ".faculty-title", ".person-title", ".profile-title", "h2.subtitle", ".position", "._title"):
        el = main.select_one(sel)
        if el:
            t = el.get_text(" ", strip=True)
            if t and len(t) < 150 and "@" not in t:
                title = t
                break
    lab_url = None
    lab_name = None
    for a in main.find_all("a", href=True):
        href = urljoin(page_url, a["href"]).strip()
        txt = a.get_text(" ", strip=True)
        lh = href.lower()
        lt = txt.lower()
        if not href.startswith("http") or any(b in lh for b in BAD_DOMAINS):
            continue
        if any(b == lt or lt.startswith(b + " ") for b in BAD_TEXT):
            continue
        if CENTER_RE.search(txt):
            continue
        if re.search(r"\b(lab|laboratory|research\s+group|group\s+website|lab\s+website|research\s+lab)\b", lt):
            if href.rstrip("/") == page_url.rstrip("/"):
                continue
            lab_url = href
            s = re.sub(r"\s*(website|web\s*site|site|homepage|home\s+page|page|link)\s*$", "", txt, flags=re.I).strip()
            s = re.sub(r"^(visit|view|go\s+to)\s+(the\s+)?", "", s, flags=re.I).strip()
            if s and s.lower() not in ("lab", "laboratory", "research", "group", "research lab", "research group", "my lab", "our lab"):
                lab_name = s
            else:
                lab_name = f"{pi_name.split()[-1]} Lab"
            break
        if re.search(r"(sites\.google\.com|github\.io|weebly\.com|wixsite\.com|wordpress\.com|sites\.northwestern\.edu|lab\.)", lh):
            if re.search(r"website|homepage|home\s*page|research|lab|group", lt) or (pi_name and pi_name.split()[-1].lower() in lt):
                lab_url = href
                s = re.sub(r"\s*(website|web\s*site|site|homepage|home\s+page|page)\s*$", "", txt, flags=re.I).strip()
                lab_name = s if (s and re.search(r"\b(lab|laboratory|group)\b", s, re.I)) else f"{pi_name.split()[-1]} Lab"
                break
    return email, title, lab_url, lab_name


def make_lab_record(source_id, pi_name, title, email, phone, lab_url, lab_name, profile_url, notes=None):
    kind = "research-lab" if (lab_url or lab_name) else "faculty-no-lab"
    return {
        "id": f"{source_id}-{slugify(pi_name or lab_name)}",
        "kind": kind,
        "lab_name": lab_name if kind == "research-lab" else None,
        "pi_name": pi_name,
        "pi_title": title,
        "pi_email": clean_email(email),
        "accepting_grad_students": None,
        "admin_name": None,
        "admin_email": None,
        "phone": phone,
        "location": None,
        "lab_website": lab_url if kind == "research-lab" else None,
        "members_page_url": None,
        "member_count": None,
        "member_breakdown": None,
        "join_page_url": None,
        "join_notes": None,
        "research_summary": None,
        "profile_url": profile_url,
        "openings": [],
        "notes": notes,
    }


def save_source(source_id, institution, unit, city, url, labs, notes):
    used = {}
    for l in labs:
        b = l["id"]
        if b in used:
            used[b] += 1
            l["id"] = f"{b}-{used[b]}"
        else:
            used[b] = 1
    out = {
        "id": source_id,
        "institution": institution,
        "unit": unit,
        "city": city,
        "checked_on": CHECKED_ON,
        "listing_urls": [url],
        "notes": notes,
        "labs": labs,
    }
    (SOURCES_DIR / f"{source_id}.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    rl = sum(1 for l in labs if l["kind"] == "research-lab")
    fnl = sum(1 for l in labs if l["kind"] == "faculty-no-lab")
    em = sum(1 for l in labs if l.get("pi_email"))
    print(f"WROTE {source_id:20s}: {rl:3d} research-lab, {fnl:3d} faculty-no-lab, {em:3d} pi_emails", flush=True)
    return rl, fnl, em


def build_uchicago_cs():
    url = "https://cs.uchicago.edu/people/uchicago-faculty/full-time-faculty/"
    res = safe_fetch(url)
    soup = BeautifulSoup(res.get("html") or "", "html.parser")
    for tag in soup.select("nav, header, footer"):
        tag.decompose()
    cands = []
    seen = set()
    for a in soup.select("a[href*='/people/']"):
        href = urljoin(url, a["href"])
        if any(k in href for k in ("/uchicago-faculty/", "/affiliated-faculty/", "/phds-post-docs/", "/staff/", "/in-memoriam/", "/on-the-job-market/", "/faculty/")):
            continue
        pi = clean_name(a.get_text(" ", strip=True))
        if not pi or len(pi.split()) < 2 or len(pi) > 55:
            continue
        np = norm_pi(pi)
        if np in seen:
            continue
        seen.add(np)
        cands.append((pi, href))
    labs = []
    for pi, prof_url in cands[:75]:
        pres = safe_fetch(prof_url)
        if pres.get("status") == 200 and pres.get("html"):
            em, title, lurl, lname = extract_profile_info(pres["html"], prof_url, pi)
            labs.append(make_lab_record("uchicago-cs", pi, title, em, None, lurl, lname, prof_url))
    return save_source("uchicago-cs", "University of Chicago", "Department of Computer Science", "Chicago, IL", url, labs,
                       "Parsed full-time faculty directory and individual profiles from cs.uchicago.edu; only named lab/group websites counted as research-lab.")


def build_mccormick(source_id, unit, url):
    res = safe_fetch(url)
    soup = BeautifulSoup(res.get("html") or "", "html.parser")
    for tag in soup.select("nav, header, footer"):
        tag.decompose()
    cands = []
    seen = set()
    for a in soup.select("a[href*='/directory/profiles/']"):
        href = urljoin(url, a["href"])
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
    for pi, prof_url, dir_em in cands[:75]:
        pres = safe_fetch(prof_url)
        if pres.get("status") == 200 and pres.get("html"):
            em, title, lurl, lname = extract_profile_info(pres["html"], prof_url, pi)
            labs.append(make_lab_record(source_id, pi, title, em or dir_em, None, lurl, lname, prof_url))
        else:
            labs.append(make_lab_record(source_id, pi, None, dir_em, None, None, None, prof_url))
    return save_source(source_id, "Northwestern University", unit, "Evanston, IL", url, labs,
                       f"Parsed McCormick faculty directory and individual profiles from {url}; only named lab/group websites counted as research-lab.")


def build_uic(source_id, unit, url):
    res = safe_fetch(url)
    soup = BeautifulSoup(res.get("html") or "", "html.parser")
    for tag in soup.select("nav, header, footer"):
        tag.decompose()
    cands = []
    seen = set()
    for a in soup.select("a[href*='/profiles/']"):
        href = urljoin(url, a["href"])
        pi = clean_name(a.get_text(" ", strip=True))
        if not pi or len(pi.split()) < 2 or len(pi) > 55:
            continue
        np = norm_pi(pi)
        if np in seen:
            continue
        cont = a.find_parent(["article", "div", "li"])
        em_a = cont.find("a", href=re.compile(r"^mailto:")) if cont else None
        em = clean_email(em_a["href"]) if em_a else None
        seen.add(np)
        cands.append((pi, href, em))
    labs = []
    for pi, prof_url, dir_em in cands[:75]:
        pres = safe_fetch(prof_url)
        if pres.get("status") == 200 and pres.get("html"):
            em, title, lurl, lname = extract_profile_info(pres["html"], prof_url, pi)
            labs.append(make_lab_record(source_id, pi, title, em or dir_em, None, lurl, lname, prof_url))
        else:
            labs.append(make_lab_record(source_id, pi, None, dir_em, None, None, None, prof_url))
    return save_source(source_id, "University of Illinois Chicago", unit, "Chicago, IL", url, labs,
                       f"Parsed faculty directory and individual profiles from {url}; only named lab/group websites counted as research-lab.")


def main():
    # Each task hits a distinct host (except northwestern-cs/bme which share mccormick.northwestern.edu, serialized by _host_locks!)
    tasks = [
        ("uchicago-cs", build_uchicago_cs),
        ("northwestern-cs", lambda: build_mccormick("northwestern-cs", "Department of Computer Science (McCormick)", "https://www.mccormick.northwestern.edu/computer-science/people/faculty/")),
        ("northwestern-bme", lambda: build_mccormick("northwestern-bme", "Department of Biomedical Engineering (McCormick)", "https://www.mccormick.northwestern.edu/biomedical/people/faculty/")),
        ("uic-cs", lambda: build_uic("uic-cs", "Department of Computer Science", "https://cs.uic.edu/faculty-staff/faculty/")),
        ("uic-bme", lambda: build_uic("uic-bme", "Richard and Loan Hill Department of Biomedical Engineering", "https://bme.uic.edu/faculty-and-staff/faculty/")),
    ]
    with ThreadPoolExecutor(max_workers=5) as ex:
        futs = {ex.submit(fn): name for name, fn in tasks}
        for f in as_completed(futs):
            try:
                f.result()
            except Exception as e:
                print(f"ERR {futs[f]}: {e}", flush=True)

    # Dedupe Northwestern CS vs BME
    seen_nu = set()
    for sid in ("northwestern-cs", "northwestern-bme"):
        p = SOURCES_DIR / f"{sid}.json"
        if not p.exists():
            continue
        d = json.loads(p.read_text(encoding="utf-8"))
        kept = []
        for l in d["labs"]:
            np = norm_pi(l.get("pi_name") or "")
            if np and np in seen_nu:
                continue
            if np:
                seen_nu.add(np)
            kept.append(l)
        d["labs"] = kept
        p.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # Update targets.csv statuses
    done_ids = {"uchicago-cs", "northwestern-cs", "northwestern-bme", "uic-cs", "uic-bme"}
    with TARGETS_CSV.open(newline="", encoding="utf-8") as f:
        r = csv.DictReader(f)
        fns = r.fieldnames
        rows = list(r)
    for row in rows:
        if row["id"] in done_ids:
            row["status"] = "partial"
            if row["id"] == "uchicago-cs":
                row["people_url"] = "https://cs.uchicago.edu/people/uchicago-faculty/full-time-faculty/"
    with TARGETS_CSV.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fns)
        w.writeheader()
        w.writerows(rows)

    # Write Chicago Batch 1 coverage report
    COV_DIR.mkdir(parents=True, exist_ok=True)
    tot_rl = tot_fnl = tot_em = 0
    lines = [
        "# Chicago Region Coverage Report — Batch 1 (2026-12-30)",
        "",
        "- **Region:** `chicago` (Rank 7 — Chicago–Naperville–Elgin MSA)",
        "- **Owner:** Gronk",
        "- **Branch / PR:** `gronk/chicago-batch1` (claim PR #11 `gronk/claim-chicago`)",
        "- **Targets catalogued:** 37 targets across 11 institutions (5 partial, 0 blocked, 32 todo)",
    ]
    rows_md = []
    for sid in ("uchicago-cs", "northwestern-cs", "northwestern-bme", "uic-cs", "uic-bme"):
        d = json.loads((SOURCES_DIR / f"{sid}.json").read_text(encoding="utf-8"))
        rl = sum(1 for l in d["labs"] if l["kind"] == "research-lab")
        fnl = sum(1 for l in d["labs"] if l["kind"] == "faculty-no-lab")
        em = sum(1 for l in d["labs"] if l.get("pi_email"))
        tot_rl += rl; tot_fnl += fnl; tot_em += em
        rows_md.append(f"| `{sid}` | {d['institution']} | {rl} | 0 | {fnl} | 0 | 0 | {em} | 0 | 0 | 0 |")
    lines += [
        f"- **Verified research labs:** {tot_rl} (plus 0 core facilities and {tot_fnl} `faculty-no-lab` records)",
        "- **Verified small labs (<=10 current members incl. PI):** 0",
        f"- **Known size:** 0/{tot_rl} (0.0%)",
        f"- **PI emails:** {tot_em} | **Admin contacts:** 0 | **Join pages:** 0 | **People pages:** 0 | **Dated openings:** 0",
        "",
        "## Per-source breakdown",
        "",
        "| Source ID | Institution | Research Labs | Core | Faculty-no-lab | Small (<=10) | Known Size | PI Emails | Admins | Join Pages | People Pages |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
        *rows_md,
        f"| **Total** | **5 sources** | **{tot_rl}** | **0** | **{tot_fnl}** | **0** | **0** | **{tot_em}** | **0** | **0** | **0** |",
        "",
        "## Notes & next priority",
        "",
        "- Strict Boston schema enforced: never infer a lab from a faculty title alone; cross-appointed Northwestern CS/BME faculty deduplicated.",
        "- Next batch priority: depth pass (people/join discovery + eye-verified current-only rosters) on Batch 1, plus UChicago PME/Chemistry/Physics/BSD, Northwestern ECE/ME/MSE/ChBE/Weinberg/Feinberg, UIC ECE/Sciences, IIT, Rush, Loyola, DePaul, TTIC, Argonne National Laboratory, Fermilab, and Shirley Ryan AbilityLab.",
        "",
    ]
    (COV_DIR / "chicago-coverage.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"CHICAGO BATCH 1 TOTALS: {tot_rl} research-lab, {tot_fnl} faculty-no-lab, {tot_em} PI emails")


if __name__ == "__main__":
    main()
