#!/usr/bin/env python3
"""Atlanta Batch 1: Georgia Tech (CS, IC, CSE, ME) and Emory Microbiology-Immunology."""
import csv, json, re, sys, threading, urllib.parse
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from urllib.parse import urljoin
from bs4 import BeautifulSoup

ROOT = Path("/workspace/research-jobs")
sys.path.insert(0, str(ROOT / "scripts"))
from fetch import fetch

SOURCES_DIR = ROOT / "data" / "sources"
TARGETS_CSV = ROOT / "data" / "targets.csv"
COV_DIR = ROOT / "data" / "expansion" / "atlanta" / "2026-12-30"
CHECKED_ON = "2026-12-30"

_locks = {}
_lm = threading.Lock()
def safe_fetch(url):
    h = urllib.parse.urlsplit(url).netloc.lower()
    with _lm:
        lk = _locks.setdefault(h, threading.Lock())
    with lk:
        try:
            return fetch(url)
        except Exception as e:
            return {"status": f"err:{e}", "html": "", "text": ""}

def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", (s or "").lower()).strip("-")[:60]

def clean_name(s):
    s = re.sub(r"\s+", " ", (s or "")).strip()
    s = re.sub(r"\s*\([^)]*\)\s*", " ", s).strip()
    s = re.sub(r",?\s*(Ph\.?D\.?|M\.?D\.?|Sc\.?D\.?|D\.?Phil\.?|M\.?S\.?|Jr\.?|Sr\.?)\.?$", "", s, flags=re.I).strip(" ,")
    return s

def norm_pi(name):
    toks = [t for t in re.split(r"[^a-z]+", clean_name(name).lower()) if len(t) > 1]
    return f"{toks[0]} {toks[-1]}" if len(toks) >= 2 else " ".join(toks)

def clean_email(em):
    if not em: return None
    em = em.replace("\ufeff", "").replace("mailto:", "").split("?")[0].strip()
    if ";" in em: em = em.split(";")[0].strip()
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

def extract_profile_info(html, page_url, pi_name):
    soup = BeautifulSoup(html or "", "html.parser")
    for tag in soup.select("footer, nav, header, script, style"):
        tag.decompose()
    main = soup.select_one("main, #main, #content, article, .entry-content, .content") or soup
    email = None
    for a in main.select('a[href^="mailto:"]'):
        em = clean_email(a["href"])
        if em and not em.startswith(("info@", "admin@", "chair@", "webmaster@", "contact@", "help@", "cs@", "me@", "scs@", "ic@", "cse@")):
            email = em
            break
    title = None
    for sel in (".title", ".faculty-title", ".person-title", ".profile-title", "h2.subtitle", ".position", ".field--name-field-title"):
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
            if href.rstrip("/") == page_url.rstrip("/") or "#" in href:
                continue
            lab_url = href
            s = re.sub(r"\s*(website|web\s*site|site|homepage|home\s+page|page|link)\s*$", "", txt, flags=re.I).strip()
            s = re.sub(r"^(visit|view|go\s+to)\s+(the\s+)?", "", s, flags=re.I).strip()
            if s and s.lower() not in ("lab", "laboratory", "research", "group", "research lab", "research group", "my lab", "our lab"):
                lab_name = s
            else:
                lab_name = f"{pi_name.split()[-1]} Lab"
            break
        if re.search(r"(sites\.google\.com|github\.io|weebly\.com|wixsite\.com|wordpress\.com|sites\.gatech\.edu|lab\.)", lh):
            if re.search(r"website|homepage|home\s*page|research|lab|group", lt) or (pi_name and pi_name.split()[-1].lower() in lt):
                lab_url = href
                s = re.sub(r"\s*(website|web\s*site|site|homepage|home\s+page|page)\s*$", "", txt, flags=re.I).strip()
                lab_name = s if (s and re.search(r"\b(lab|laboratory|group)\b", s, re.I)) else f"{pi_name.split()[-1]} Lab"
                break
    return email, title, lab_url, lab_name

def make_lab_record(source_id, pi_name, title, email, lab_url, lab_name, profile_url):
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
        "phone": None,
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
        "notes": None,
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
    print(f"WROTE {source_id:22s}: {rl:3d} research-lab, {fnl:3d} faculty-no-lab, {em:3d} pi_emails", flush=True)
    return rl, fnl, em

def build_gt(source_id, unit, url, href_substr):
    res = safe_fetch(url)
    soup = BeautifulSoup(res.get("html") or "", "html.parser")
    for t in soup.select("nav, header, footer"): t.decompose()
    cands = []
    seen = set()
    for a in soup.find_all("a", href=True):
        href = urljoin(url, a["href"])
        if href_substr not in href or "#" in href or href.rstrip("/") == url.rstrip("/"):
            continue
        raw = a.get_text(" ", strip=True)
        if re.search(r"\(\d{4}\s*-\s*\d{4}\)|emeritus|in memoriam", raw, re.I):
            continue
        pi = clean_name(raw)
        if not pi or len(pi.split()) < 2 or len(pi) > 55:
            continue
        np = norm_pi(pi)
        if np in seen: continue
        seen.add(np)
        cands.append((pi, href))
    labs = []
    for pi, prof_url in cands[:85]:
        pres = safe_fetch(prof_url)
        if pres.get("status") == 200 and pres.get("html"):
            em, title, lurl, lname = extract_profile_info(pres["html"], prof_url, pi)
            labs.append(make_lab_record(source_id, pi, title, em, lurl, lname, prof_url))
    return save_source(source_id, "Georgia Institute of Technology", unit, "Atlanta, GA", url, labs,
                       f"Parsed Georgia Tech faculty directory and profiles from {url}; only named lab/group websites counted as research-lab.")

def build_emory_mi():
    url = "https://med.emory.edu/departments/microbiology-immunology/faculty/index.html"
    res = safe_fetch(url)
    soup = BeautifulSoup(res.get("html") or "", "html.parser")
    for t in soup.select("nav, header, footer"): t.decompose()
    cands = []
    seen = set()
    for a in soup.select("a[href*='/directory/profile/?u=']"):
        href = urljoin(url, a["href"])
        pi = clean_name(a.get_text(" ", strip=True))
        if not pi or len(pi.split()) < 2 or len(pi) > 55:
            continue
        np = norm_pi(pi)
        if np in seen: continue
        seen.add(np)
        cands.append((pi, href))
    labs = []
    for pi, prof_url in cands[:80]:
        pres = safe_fetch(prof_url)
        if pres.get("status") == 200 and pres.get("html"):
            em, title, lurl, lname = extract_profile_info(pres["html"], prof_url, pi)
            labs.append(make_lab_record("emory-microbiology", pi, title, em, lurl, lname, prof_url))
    return save_source("emory-microbiology", "Emory University", "Department of Microbiology and Immunology (School of Medicine)", "Atlanta, GA", url, labs,
                       "Parsed Emory SOM Microbiology-Immunology faculty profiles; only named lab/group websites counted as research-lab.")

def main():
    tasks = [
        ("gatech-cs", lambda: build_gt("gatech-cs", "School of Computer Science", "https://www.scs.gatech.edu/people/faculty", "/people/")),
        ("gatech-ic", lambda: build_gt("gatech-ic", "School of Interactive Computing", "https://ic.gatech.edu/people/faculty", "/people/")),
        ("gatech-cse", lambda: build_gt("gatech-cse", "School of Computational Science and Engineering", "https://cse.gatech.edu/people/faculty", "/people/")),
        ("gatech-me", lambda: build_gt("gatech-me", "George W. Woodruff School of Mechanical Engineering", "https://www.me.gatech.edu/faculty", "/faculty/")),
        ("emory-microbiology", build_emory_mi),
    ]
    with ThreadPoolExecutor(max_workers=5) as ex:
        futs = {ex.submit(fn): name for name, fn in tasks}
        for f in as_completed(futs):
            try:
                f.result()
            except Exception as e:
                print(f"ERR {futs[f]}: {e}", flush=True)

    # Dedupe Georgia Tech cross-appointed faculty
    seen_gt = set()
    for sid in ("gatech-cs", "gatech-ic", "gatech-cse", "gatech-me"):
        p = SOURCES_DIR / f"{sid}.json"
        if not p.exists(): continue
        d = json.loads(p.read_text(encoding="utf-8"))
        before = len(d["labs"])
        kept = []
        for l in d["labs"]:
            np = norm_pi(l.get("pi_name") or "")
            if np and np in seen_gt: continue
            if np: seen_gt.add(np)
            kept.append(l)
        if len(kept) != before:
            d["labs"] = kept
            p.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            print(f"DEDUPE {sid}: {before} -> {len(kept)}")

    # Update targets.csv statuses
    done_ids = set(t[0] for t in tasks)
    with TARGETS_CSV.open(newline="", encoding="utf-8") as f:
        r = csv.DictReader(f)
        fns = r.fieldnames
        rows = list(r)
    for row in rows:
        if row["id"] in done_ids:
            row["status"] = "partial"
    with TARGETS_CSV.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fns)
        w.writeheader()
        w.writerows(rows)

    # Write Atlanta Batch 1 coverage report
    COV_DIR.mkdir(parents=True, exist_ok=True)
    tot_rl = tot_fnl = tot_em = 0
    rows_md = []
    for sid in ("gatech-cs", "gatech-ic", "gatech-cse", "gatech-me", "emory-microbiology"):
        d = json.loads((SOURCES_DIR / f"{sid}.json").read_text(encoding="utf-8"))
        rl = sum(1 for l in d["labs"] if l["kind"] == "research-lab")
        fnl = sum(1 for l in d["labs"] if l["kind"] == "faculty-no-lab")
        em = sum(1 for l in d["labs"] if l.get("pi_email"))
        tot_rl += rl; tot_fnl += fnl; tot_em += em
        rows_md.append(f"| `{sid}` | {d['institution']} | {rl} | 0 | {fnl} | 0 | 0 | {em} | 0 | 0 | 0 |")
    md = [
        "# Atlanta Region Coverage Report — Batch 1 (2026-12-30)",
        "",
        "- **Region:** `atlanta` (Rank 8 — Atlanta–Sandy Springs–Alpharetta MSA; U. Georgia/Athens excluded)",
        "- **Owner:** Gronk",
        "- **Branch / PR:** `gronk/atlanta-batch1` (claim PR #13 `gronk/claim-atlanta`)",
        "- **Targets catalogued:** 37 targets across 11 institutions (5 partial, 0 blocked, 32 todo)",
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
        "- Strict Boston schema enforced: never infer a lab from a faculty title alone; cross-appointed Georgia Tech faculty deduplicated.",
        "- Next batch priority: remaining Georgia Tech schools (ECE, BME, AE, ChBE, MSE, Biology, Chemistry, Physics, ISyE), Emory current URLs (CS, Biology, Chemistry, Physics, SOM departments, Rollins Biostatistics), Georgia State (CS, Biology, Chemistry, Neuroscience, Physics), Morehouse SOM, Kennesaw State, GTRI, Shepherd Center, and CDC intramural labs, followed by depth pass (people/join discovery + eye-verified current-only rosters).",
        "",
    ]
    (COV_DIR / "atlanta-coverage.md").write_text("\n".join(md), encoding="utf-8")
    print(f"ATLANTA BATCH 1 TOTALS: {tot_rl} research-lab, {tot_fnl} faculty-no-lab, {tot_em} PI emails")

if __name__ == "__main__":
    main()
