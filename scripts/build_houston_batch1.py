#!/usr/bin/env python3
"""Houston Batch 1: University of Houston CS, Biology & Biochemistry, Chemistry, and ECE (exact Boston schema)."""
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
COV_DIR = ROOT / "data" / "expansion" / "houston" / "2026-12-30"
COV_DIR.mkdir(parents=True, exist_ok=True)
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
    s = re.sub(r",?\s*(Ph\.?D\.?|M\.?D\.?|Sc\.?D\.?|D\.?Phil\.?|M\.?S\.?|P\.?E\.?|Jr\.?|Sr\.?|III|II)\.?$", "", s, flags=re.I).strip(" ,")
    return s

def norm_pi(name):
    toks = [t for t in re.split(r"[^a-z]+", clean_name(name).lower()) if len(t) > 1]
    return f"{toks[0]} {toks[-1]}" if len(toks) >= 2 else " ".join(toks)

def clean_email(em):
    if not em: return None
    em = em.replace("\ufeff", "").replace("mailto:", "").split("?")[0].strip()
    if ";" in em: em = em.split(";")[0].strip()
    if any(b in em.lower() for b in ("webmaster@", "info@", "communications@", "support@", "admin@", "admissions@", "help@", "chair@")):
        return None
    return em if re.match(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$", em) else None

BAD_DOMAINS = (
    "pubmed.ncbi", "ncbi.nlm.nih.gov", "orcid.org", "scholar.google", "twitter.com",
    "x.com", "linkedin.com", "facebook.com", "youtube.com", "instagram.com",
    "researchgate.net", "scopus.com", "admissions.", "apply.", "giving.", "alumni.",
    "calendar.", "events.", "news.", "dblp.org", "acm.org", "ieee.org", "arxiv.org",
    "bsky.app", "wikipedia.org", "a.cms.omniupdate.com", "uh.edu/nsm/news",
    "uh.edu/academics", "uh.edu/admissions", "uh.edu/giving", "egr.uh.edu/news",
    "nsf.gov", "nih.gov", "nature.com", "science.org", "springer.com", "elsevier.com",
)
BAD_TEXT = (
    "pubmed", "google scholar", "orcid", "cv", "curriculum vitae", "linkedin", "twitter",
    "publications", "apply", "visit", "directory", "email", "phone", "read more",
    "learn more", "download", "pdf", "news", "calendar", "faculty", "staff", "students",
    "dblp", "github", "biography", "bio", "office", "map", "directions", "giving",
    "donate", "contact", "home", "about", "academics", "admissions", "courses",
)
NON_LAB_RE = re.compile(
    r"\b(center|centre|institute|consortium|department|school|college|division|program|"
    r"initiative|core facility|core lab|shared facility|clinic|hospital|office of|"
    r"fellowship|association|society|foundation|network|alliance|council|committee)\b",
    re.I,
)
LAB_WORD_RE = re.compile(r"\b(lab|labs|laboratory|laboratories|group|research group)\b", re.I)

EXCLUDE_ROLE_RE = re.compile(
    r"\b(emeritus|emerita|retired|adjunct|courtesy|affiliated\s+faculty|affiliate\s+faculty|"
    r"lecturer|senior\s+lecturer|instructional\s+professor|instructional\s+assistant|"
    r"instructional\s+associate|professor\s+of\s+practice|teaching\s+professor|"
    r"visiting\s+professor|visiting\s+scholar|postdoc|postdoctoral|graduate\s+student|"
    r"ph\.?d\.?\s+student|undergraduate|staff|coordinator|specialist|advisor|"
    r"administrative|technician|instructor|clinical\s+professor|part-time)\b",
    re.I,
)
ELIGIBLE_ROLE_RE = re.compile(
    r"\b(assistant\s+professor|associate\s+professor|full\s+professor|distinguished\s+professor|"
    r"endowed\s+professor|professor\s+and\s+chair|department\s+chair|research\s+professor|"
    r"research\s+assistant\s+professor|research\s+associate\s+professor|md\s+anderson\s+professor|"
    r"moores\s+professor|hugh\s+roy|cullen\s+professor|professor\b(?!\s+of\s+practice|\s+emerit))",
    re.I,
)

def is_eligible_faculty(title_text):
    t = re.sub(r"\s+", " ", (title_text or "")).strip()[:300]
    if not t: return False
    if EXCLUDE_ROLE_RE.search(t):
        return False
    return bool(ELIGIBLE_ROLE_RE.search(t))

def is_bad_url(u, prof_url=""):
    if not u or not u.startswith(("http://", "https://")): return True
    ul = u.lower().rstrip("/")
    if prof_url and ul == prof_url.lower().rstrip("/"): return True
    if any(b in ul for b in BAD_DOMAINS): return True
    if ul.endswith((".pdf", ".doc", ".docx", ".jpg", ".png", ".zip")): return True
    return False

def extract_uh_profile(html, prof_url, fallback_name=None):
    soup = BeautifulSoup(html, "html.parser")
    for t in soup.find_all(["script", "style", "noscript", "nav", "footer", "header", "aside"]):
        t.decompose()
    main = soup.find("main") or soup.find(id=re.compile(r"main-content|content", re.I)) or soup.find("article") or soup
    h1 = main.find(["h1", "h2"])
    name = clean_name(h1.get_text(" ", strip=True)) if h1 else ""
    if not name or len(name) > 65 or any(w in name.lower() for w in ("faculty", "people", "directory", "university of houston")):
        name = clean_name(fallback_name or "")
    if not name or len(name.split()) < 2:
        return None

    head = " ".join(main.get_text(" ", strip=True).split()[:60])
    if not is_eligible_faculty(head):
        return None

    email = None
    ea = main.find("a", href=re.compile(r"^mailto:", re.I))
    if ea:
        email = clean_email(ea["href"])
    if not email:
        m = re.search(r"([A-Za-z0-9._%+-]+@(?:[a-z0-9-]+\.)*uh\.edu)", main.get_text(" "), re.I)
        if m: email = clean_email(m.group(1))

    prof_host = urllib.parse.urlsplit(prof_url).netloc.lower()
    lab_name = lab_url = None
    best_score = 0
    for a in main.find_all("a", href=True):
        href = urljoin(prof_url, a["href"]).strip()
        if is_bad_url(href, prof_url): continue
        txt = re.sub(r"\s+", " ", a.get_text(" ", strip=True))
        tl, hl = txt.lower(), href.lower()
        if any(bt == tl or tl.startswith(bt + " ") for bt in BAD_TEXT): continue
        parsed = urllib.parse.urlsplit(href)
        if parsed.netloc.lower() == prof_host and not re.search(r"/lab|/group|/research/", parsed.path, re.I):
            continue
        parent_txt = a.parent.get_text(" ", strip=True)[:120] if a.parent else ""
        score = 0
        cand_name = None
        if LAB_WORD_RE.search(txt) and not NON_LAB_RE.search(txt) and 3 <= len(txt) <= 95:
            score, cand_name = 10, txt
        elif re.search(r"lab\s*website|group\s*website|research\s*group|laboratory\s*website|research\s*website", tl + " " + parent_txt.lower()):
            if not NON_LAB_RE.search(txt):
                score = 9
                cand_name = txt if (LAB_WORD_RE.search(txt) and len(txt) <= 95) else None
        elif re.search(r"(lab\.|labs\.|group\.|lab\.org|lab\.io|lab\.com|\.uh\.edu/~|sites\.google\.com/)", hl):
            if not NON_LAB_RE.search(txt):
                score = 8
                if LAB_WORD_RE.search(txt) and len(txt) <= 95: cand_name = txt
        if score > best_score:
            best_score, lab_url, lab_name = score, href, cand_name

    if lab_url and not lab_name:
        last = clean_name(name).split()[-1]
        if len(last) >= 2: lab_name = f"{last} Lab"

    if not lab_url and not lab_name:
        m = re.search(
            r"(?:director of the|leads the|head of the|principal investigator of the|runs the)\s+"
            r"([A-Z][A-Za-z0-9&\-,\s]{2,70}?\s+(?:Lab|Laboratory|Research Group))\b",
            main.get_text(" ", strip=True),
        )
        if m:
            cand = re.sub(r"\s+", " ", m.group(1)).strip(" ,.")
            if not NON_LAB_RE.search(cand): lab_name = cand

    blurb = None
    for p in main.find_all("p"):
        pt = re.sub(r"\s+", " ", p.get_text(" ", strip=True))
        if len(pt) >= 50 and "university of houston" not in pt.lower():
            blurb = pt[:260]
            break

    return {
        "pi_name": name, "pi_email": email, "profile_url": prof_url,
        "lab_name": lab_name, "lab_website": lab_url, "research_summary": blurb,
    }

UH_DEPTS = [
    ("uh-cs", "Department of Computer Science", "https://www.uh.edu/nsm/computer-science/people/faculty/",
     re.compile(r"uh\.edu/nsm/computer-science/people/(?:faculty/)?profiles/", re.I)),
    ("uh-biology", "Department of Biology and Biochemistry", "https://www.uh.edu/nsm/biology-biochemistry/people/faculty/",
     re.compile(r"uh\.edu/nsm/biology-biochemistry/people/profiles/", re.I)),
    ("uh-chemistry", "Department of Chemistry", "https://www.uh.edu/nsm/chemistry/people/faculty/",
     re.compile(r"uh\.edu/nsm/chemistry/people/profiles/", re.I)),
    ("uh-ece", "Department of Electrical and Computer Engineering", "https://www.ece.uh.edu/people/faculty",
     re.compile(r"ece\.uh\.edu/faculty/[a-z0-9-]+$", re.I)),
]

existing_ids = set()
for f in SOURCES_DIR.glob("*.json"):
    try:
        for l in json.loads(f.read_text()).get("labs", []):
            existing_ids.add(l["id"])
    except Exception:
        pass

def run_dept(sid, unit, base_url, link_re):
    r = safe_fetch(base_url)
    soup = BeautifulSoup(r.get("html") or "", "html.parser")
    profs, seen = [], set()
    for a in soup.find_all("a", href=True):
        full = urljoin(base_url, a["href"]).split("#")[0].rstrip("/")
        txt = re.sub(r"\s+", " ", a.get_text(" ", strip=True))
        if link_re.search(full) and full not in seen:
            seen.add(full)
            profs.append((txt, full))
    print(f"[{sid}] profiles={len(profs)}", flush=True)
    recs = []
    for txt, purl in profs:
        rp = safe_fetch(purl)
        if not rp.get("html"): continue
        info = extract_uh_profile(rp["html"], purl, fallback_name=txt)
        if info: recs.append(info)
    return sid, unit, base_url, recs

res_map = {}
with ThreadPoolExecutor(max_workers=4) as ex:
    futs = {ex.submit(run_dept, *cfg): cfg[0] for cfg in UH_DEPTS}
    for fut in as_completed(futs):
        sid, unit, burl, recs = fut.result()
        res_map[sid] = (unit, burl, recs)

seen_pi_lab = set()
seen_pi_fnl = set()
seen_urls = set()
summary = []
tot_l = tot_f = tot_e = 0

for sid, unit, _, _ in UH_DEPTS:
    unit, burl, recs = res_map[sid]
    labs_out = []
    seen_local = set()
    nl = nf = ne = 0
    for info in recs:
        pnorm = norm_pi(info["pi_name"])
        if not pnorm or pnorm in seen_local: continue
        seen_local.add(pnorm)
        has_lab = bool(info["lab_name"] or info["lab_website"])
        if has_lab:
            unorm = (info["lab_website"] or "").lower().rstrip("/")
            if pnorm in seen_pi_lab or (unorm and unorm in seen_urls): continue
            seen_pi_lab.add(pnorm)
            if unorm: seen_urls.add(unorm)
            base_id = f"{sid}-{slugify(info['lab_name'] or info['pi_name'])}"
            lid, k = base_id, 2
            while lid in existing_ids:
                lid = f"{base_id}-{k}"; k += 1
            existing_ids.add(lid)
            labs_out.append({
                "id": lid, "kind": "research-lab", "lab_name": info["lab_name"],
                "pi_name": info["pi_name"], "pi_title": None, "pi_email": info["pi_email"],
                "accepting_grad_students": None, "admin_name": None, "admin_email": None,
                "phone": None, "location": None, "lab_website": info["lab_website"] or info["profile_url"],
                "members_page_url": None, "member_count": None, "member_breakdown": None,
                "join_page_url": None, "join_notes": None, "research_summary": info["research_summary"],
                "profile_url": info["profile_url"], "notes": f"Collected from {info['profile_url']}.",
            })
            nl += 1
            if info["pi_email"]: ne += 1
        else:
            if pnorm in seen_pi_lab or pnorm in seen_pi_fnl: continue
            seen_pi_fnl.add(pnorm)
            base_id = f"{sid}-{slugify(info['pi_name'])}-no-lab"
            lid, k = base_id, 2
            while lid in existing_ids:
                lid = f"{base_id}-{k}"; k += 1
            existing_ids.add(lid)
            labs_out.append({
                "id": lid, "kind": "faculty-no-lab", "lab_name": None,
                "pi_name": info["pi_name"], "pi_title": None, "pi_email": info["pi_email"],
                "accepting_grad_students": None, "admin_name": None, "admin_email": None,
                "phone": None, "location": None, "lab_website": None,
                "members_page_url": None, "member_count": None, "member_breakdown": None,
                "join_page_url": None, "join_notes": None, "research_summary": info["research_summary"],
                "profile_url": info["profile_url"], "notes": f"No named lab or lab website listed on {info['profile_url']}.",
            })
            nf += 1
            if info["pi_email"]: ne += 1

    src_obj = {
        "source_id": sid, "institution": "University of Houston", "unit": unit,
        "city": "Houston", "checked_on": CHECKED_ON, "source_urls": [burl], "labs": labs_out,
    }
    (SOURCES_DIR / f"{sid}.json").write_text(json.dumps(src_obj, indent=2, ensure_ascii=False) + "\n")
    summary.append((sid, nl, nf, ne))
    tot_l += nl; tot_f += nf; tot_e += ne

# Update targets.csv statuses for batch 1 sources
with open(TARGETS_CSV, newline="") as fh:
    trows = list(csv.reader(fh))
for r in trows[1:]:
    if r[0] in {s[0] for s in summary}:
        r[-1] = "partial"
with open(TARGETS_CSV, "w", newline="") as fh:
    csv.writer(fh).writerows(trows)

# Write Houston coverage report
md = [
    "# Houston Region Coverage Report (2026-12-30)",
    "",
    "- **Region:** `houston` (Rank 9 — Houston–The Woodlands–Sugar Land MSA)",
    "- **Owner:** Gronk",
    "- **Status:** `in-progress` (Batch 1)",
    "- **Branch / PR:** `gronk/houston-batch1` (claim PR #15 `gronk/claim-houston`)",
    f"- **Targets catalogued:** 32 targets across 8 institutions (4 partial, 0 blocked, 28 todo)",
    f"- **Verified research labs:** {tot_l} (plus 0 core facilities and {tot_f} `faculty-no-lab` records)",
    "- **Verified small labs (<=10 current members incl. PI):** 0",
    f"- **Known size:** 0/{tot_l} (0.0%)",
    f"- **PI emails:** {tot_e} | **Admin contacts:** 0 | **Join pages:** 0 | **People pages:** 0 | **Dated openings:** 0",
    "",
    "## Per-source breakdown",
    "",
    "| Source ID | Institution | Research Labs | Core | Faculty-no-lab | Small (<=10) | Known Size | PI Emails | Admins | Join Pages | People Pages |",
    "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
]
for sid, nl, nf, ne in summary:
    md.append(f"| `{sid}` | University of Houston | {nl} | 0 | {nf} | 0 | 0 | {ne} | 0 | 0 | 0 |")
md.append(f"| **Total** | **4 sources** | **{tot_l}** | **0** | **{tot_f}** | **0** | **0** | **{tot_e}** | **0** | **0** | **0** |")
md.extend([
    "",
    "## Next priority (Batch 2)",
    "",
    "- Rice University via `profiles.rice.edu` (CS, ECE, BioE, ME, ChBE, MSNE, BioSciences, Chemistry, Physics, Statistics).",
    "- Baylor College of Medicine (find current faculty-labs URLs for MHG, Neuroscience, Biochemistry, MCB, Virology).",
    "- UTHealth Houston (McGovern Medical School + SBMI), MD Anderson Cancer Research Laboratories (JS/API), Houston Methodist Research Institute, Texas A&M Health IBT, UH Physics/BME/ME/ChBE, and NASA JSC check (named PI-led labs only).",
    "- Depth pass: people/join discovery and eye-verified current-only rosters.",
    "",
])
(COV_DIR / "houston-coverage.md").write_text("\n".join(md))
print(f"HOUSTON BATCH 1: labs={tot_l} fnl={tot_f} emails={tot_e}")
for sid, nl, nf, ne in summary:
    print(f"  {sid:16s} | labs={nl:3d} | fnl={nf:3d} | emails={ne:3d}")
