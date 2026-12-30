#!/usr/bin/env python3
"""Atlanta Batch 2A: All 11 Georgia Tech STEM schools (full pagination, strict faculty-only filtering)."""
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
CHECKED_ON = "2026-12-30"

_locks = {}
_lm = threading.Lock()
def safe_fetch(url):
    h = urllib.parse.urlsplit(url).netloc.lower()
    if h.endswith(".gatech.edu") or h == "gatech.edu":
        h = "gatech.edu"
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
    "bsky.app", "wikipedia.org", "forms.gle", "docs.google.com", "drive.google.com",
    "directory.gatech.edu", "careers.gatech.edu", "faculty.gatech.edu",
    "gatech.edu/news", "gatech.edu/events", "gatech.edu/about", "gatech.edu/academics",
    "cos.gatech.edu", "coe.gatech.edu", "cc.gatech.edu/news", "research.gatech.edu/people",
    "dropbox.com", "box.com", "zoom.us", "calendly.com", "nsf.gov", "nih.gov",
    "amazon.com", "springer.com", "elsevier.com", "wiley.com", "nature.com", "science.org",
    "jstor.org", "ssrn.com", "webofscience.com", "publons.com", "mathscinet", "genealogy.math",
    "ratemyprofessors", "tiktok.com", "vimeo.com", "flickr.com", "medium.com",
)
BAD_TEXT = (
    "pubmed", "google scholar", "orcid", "cv", "curriculum vitae", "linkedin", "twitter",
    "publications", "apply", "visit", "directory", "email", "phone", "read more",
    "learn more", "download", "pdf", "news", "calendar", "faculty", "staff", "students",
    "dblp", "github", "biography", "bio", "office", "map", "directions", "giving",
    "donate", "contact", "home", "about", "academics", "admissions", "undergraduate",
    "graduate", "courses", "syllabus", "honors", "awards", "press", "media", "video",
    "podcast", "blog", "bluesky",
)
NON_LAB_RE = re.compile(
    r"\b(center|centre|institute|consortium|department|school|college|division|program|"
    r"initiative|core facility|core lab|shared facility|shared resource|clinic|hospital|"
    r"office of|fellowship|association|society|foundation|network|alliance|coalition|"
    r"council|committee|board|academy|forum|summit|conference|symposium|workshop)\b",
    re.I,
)
LAB_WORD_RE = re.compile(r"\b(lab|labs|laboratory|laboratories|group|research group)\b", re.I)

# Strict exclusion of non-PI roles: staff, students, postdocs, emeriti, adjunct, lecturers, practice, academic profs, visiting, courtesy, affiliated
EXCLUDE_ROLE_RE = re.compile(
    r"\b(emeritus|emerita|retired|adjunct|courtesy|affiliated\s+faculty|affiliate\s+faculty|"
    r"lecturer|senior\s+lecturer|principal\s+lecturer|professor\s+of\s+the\s+practice|"
    r"academic\s+professional|visiting\s+professor|visiting\s+scholar|visiting\s+faculty|"
    r"postdoc|postdoctoral|graduate\s+student|ph\.?d\.?\s+student|doctoral\s+student|"
    r"undergraduate|master'?s\s+student|research\s+assistant|teaching\s+assistant|"
    r"administrative|coordinator|specialist|advisor|adviser|accountant|hr\s+|human\s+resources|"
    r"communications\s+manager|program\s+manager|office\s+manager|lab\s+manager|"
    r"laboratory\s+manager|machinist|technician|system\s+administrator|it\s+support|"
    r"instructor|clinical\s+professor|part-time)\b",
    re.I,
)
ELIGIBLE_ROLE_RE = re.compile(
    r"\b(assistant\s+professor|associate\s+professor|full\s+professor|regents'?\s+professor|"
    r"distinguished\s+professor|endowed\s+professor|professor\s+and\s+chair|school\s+chair|"
    r"department\s+chair|research\s+professor|principal\s+research\s+(?:scientist|engineer)|"
    r"senior\s+research\s+(?:scientist|engineer)|research\s+scientist\s+ii|research\s+engineer\s+ii|"
    r"professor\b(?!\s+of\s+the\s+practice|\s+emerit))",
    re.I,
)

def is_eligible_faculty(title_text):
    t = re.sub(r"\s+", " ", (title_text or "")).strip()
    if not t:
        return False
    # Check primary role lines (first 250 chars)
    head = t[:250]
    if EXCLUDE_ROLE_RE.search(head):
        # Only allow if it explicitly says tenure-line professor AND NOT emeritus/adjunct/practice/visiting/courtesy
        if re.search(r"\b(emeritus|emerita|retired|adjunct|courtesy|affiliated|visiting|lecturer|professor\s+of\s+the\s+practice|academic\s+professional|postdoc|student)\b", head, re.I):
            return False
    return bool(ELIGIBLE_ROLE_RE.search(head))

def is_bad_url(u, prof_url=""):
    if not u or not u.startswith(("http://", "https://")):
        return True
    ul = u.lower().rstrip("/")
    if prof_url and ul == prof_url.lower().rstrip("/"):
        return True
    if any(b in ul for b in BAD_DOMAINS):
        return True
    if ul.endswith((".pdf", ".doc", ".docx", ".ppt", ".pptx", ".jpg", ".png", ".zip")):
        return True
    return False

def get_content_root(soup):
    for tag in soup.find_all(["script", "style", "noscript", "footer"]):
        tag.decompose()
    cands = [
        soup.find(class_=re.compile(r"node--type-person|node--type-faculty|profile-content|person-profile", re.I)),
        soup.find(id="block-gt-content"),
        soup.find(class_=re.compile(r"region-content|layout-content", re.I)),
        soup.find("article"),
        soup.find("main"),
        soup,
    ]
    root = soup
    for c in cands:
        if c is not None and len(c.get_text(" ", strip=True)) > 120:
            root = c
            break
    for nav in root.find_all(["nav", "aside"]):
        nav.decompose()
    for hdr in root.find_all("header"):
        cls = " ".join(hdr.get("class") or []).lower() + " " + (hdr.get("id") or "").lower()
        if any(k in cls for k in ("site", "gt-header", "navbar", "masthead", "global", "banner")) or hdr.find("nav"):
            hdr.decompose()
    return root

def extract_lab_from_profile(html, prof_url, fallback_name=None):
    soup = BeautifulSoup(html, "html.parser")
    main = get_content_root(soup)

    h1 = main.find(["h1", "h2"]) or soup.find("h1")
    name = clean_name(h1.get_text(" ", strip=True)) if h1 else ""
    if not name or len(name) > 65 or any(w in name.lower() for w in ("directory", "faculty", "people", "page not found", "school of", "breadcrumb")):
        name = clean_name(fallback_name or "")
    if not name:
        return None

    # Extract title / header block near top of content
    top_chunks = []
    for el in main.find_all(["h2", "h3", "h4", "div", "p", "span"], limit=40):
        cls = " ".join(el.get("class") or []).lower()
        if any(k in cls for k in ("title", "position", "rank", "role", "job", "subtitle", "designation", "appointment")):
            t = el.get_text(" ", strip=True)
            if t and len(t) < 200:
                top_chunks.append(t)
    head_text = " | ".join(top_chunks) if top_chunks else " ".join(main.get_text(" ", strip=True).split()[:100])

    if not is_eligible_faculty(head_text):
        fallback_head = " ".join(main.get_text(" ", strip=True).split()[:220])
        if not is_eligible_faculty(fallback_head):
            return None

    email = None
    for a in main.find_all("a", href=re.compile(r"^mailto:", re.I)):
        email = clean_email(a["href"])
        if email:
            break
    if not email:
        m = re.search(r"([A-Za-z0-9._%+-]+@(?:[a-z0-9-]+\.)*gatech\.edu)", main.get_text(" "), re.I)
        if m:
            email = clean_email(m.group(1))

    prof_host = urllib.parse.urlsplit(prof_url).netloc.lower()
    lab_name = None
    lab_url = None
    best_score = 0

    for a in main.find_all("a", href=True):
        href = urljoin(prof_url, a["href"]).strip()
        if is_bad_url(href, prof_url):
            continue
        txt = re.sub(r"\s+", " ", a.get_text(" ", strip=True))
        tl = txt.lower()
        hl = href.lower()
        if any(bt == tl or tl.startswith(bt + " ") for bt in BAD_TEXT):
            continue
        parsed = urllib.parse.urlsplit(href)
        if parsed.netloc.lower() == prof_host and not re.search(r"/lab|/group|/research/", parsed.path, re.I):
            continue

        parent_txt = a.parent.get_text(" ", strip=True)[:120] if a.parent else ""
        score = 0
        cand_name = None

        if LAB_WORD_RE.search(txt) and not NON_LAB_RE.search(txt) and 3 <= len(txt) <= 95:
            score = 10
            cand_name = txt
        elif re.search(r"lab\s*website|group\s*website|research\s*group|laboratory\s*website|lab\s*page|lab\s*homepage", tl + " " + parent_txt.lower()):
            if not NON_LAB_RE.search(txt):
                score = 9
                cand_name = txt if (LAB_WORD_RE.search(txt) and len(txt) <= 95) else None
        elif re.search(r"(sites\.gatech\.edu/|lab\.|labs\.|group\.|\.gatech\.edu/~|lab\.org|lab\.io|lab\.com)", hl):
            if not NON_LAB_RE.search(txt):
                score = 8
                if LAB_WORD_RE.search(txt) and len(txt) <= 95:
                    cand_name = txt
        elif re.search(r"\b(lab|laboratory|group)\b", parsed.path, re.I) and not NON_LAB_RE.search(txt):
            score = 7
            if LAB_WORD_RE.search(txt) and len(txt) <= 95:
                cand_name = txt

        if score > best_score:
            best_score = score
            lab_url = href
            lab_name = cand_name

    if lab_url and not lab_name:
        last = clean_name(name).split()[-1] if clean_name(name) else ""
        if last and len(last) >= 2:
            lab_name = f"{last} Lab"

    if not lab_url and not lab_name:
        m = re.search(
            r"(?:director of the|leads the|head of the|principal investigator of the|runs the|founder of the)\s+"
            r"([A-Z][A-Za-z0-9&\-,\s]{2,70}?\s+(?:Lab|Laboratory|Research Group))\b",
            main.get_text(" ", strip=True),
        )
        if m:
            cand = re.sub(r"\s+", " ", m.group(1)).strip(" ,.")
            if not NON_LAB_RE.search(cand):
                lab_name = cand

    blurb = None
    for p in main.find_all("p"):
        pt = re.sub(r"\s+", " ", p.get_text(" ", strip=True))
        if len(pt) >= 50 and not re.search(r"cookie|privacy|copyright|georgia institute of technology|skip to", pt, re.I):
            blurb = pt[:260]
            break

    return {
        "pi": name,
        "pi_email": email,
        "profile_url": prof_url,
        "lab_name": lab_name,
        "lab_url": lab_url,
        "research": blurb,
    }

def collect_paginated_links(base_url, link_re, max_pages=18, card_filter=False):
    seen_pages = set()
    queue = [base_url]
    profile_links = []
    seen_prof = set()
    direct_labs = {}

    base_parsed = urllib.parse.urlsplit(base_url)

    while queue and len(seen_pages) < max_pages:
        u = queue.pop(0)
        if u in seen_pages:
            continue
        seen_pages.add(u)
        r = safe_fetch(u)
        html = r.get("html") or ""
        if not html:
            continue
        soup = BeautifulSoup(html, "html.parser")
        for a in soup.find_all("a", href=True):
            h = a["href"]
            if "page=" in h:
                full = urljoin(u, h)
                fp = urllib.parse.urlsplit(full)
                if fp.path == base_parsed.path:
                    if base_parsed.query and base_parsed.query.split("&")[0] not in fp.query:
                        continue
                    if full not in seen_pages and full not in queue:
                        queue.append(full)
        main = soup

        for a in soup.find_all("a", href=True):
            h = a["href"]
            if "page=" in h:
                full = urljoin(u, h)
                fp = urllib.parse.urlsplit(full)
                if fp.path == base_parsed.path:
                    # Preserve faculty filter query params if base_url had them
                    if base_parsed.query and base_parsed.query.split("&")[0] not in fp.query:
                        continue
                    if full not in seen_pages and full not in queue:
                        queue.append(full)

        for a in main.find_all("a", href=True):
            full = urljoin(u, a["href"]).split("#")[0].rstrip("/")
            txt = re.sub(r"\s+", " ", a.get_text(" ", strip=True))
            if link_re.search(full) and "page=" not in full:
                if full not in seen_prof and txt and len(txt) < 70:
                    if not re.search(r"^(all|[a-z]|next|previous|first|last|faculty|staff|students|people|directory|adjunct|emeritus|resources)$", txt, re.I):
                        if card_filter:
                            # Check surrounding card text to skip students/staff/emeriti BEFORE fetching!
                            card = a.find_parent(class_=re.compile(r"views-row|person|card|item|teaser", re.I)) or a.find_parent(["article", "li", "tr"])
                            ctext = card.get_text(" ", strip=True) if card else ""
                            if ctext and not is_eligible_faculty(ctext):
                                continue
                        seen_prof.add(full)
                        profile_links.append((txt, full))
            elif LAB_WORD_RE.search(txt) and not is_bad_url(full, u) and not NON_LAB_RE.search(txt):
                if profile_links:
                    last_pi = norm_pi(profile_links[-1][0])
                    if last_pi and last_pi not in direct_labs:
                        direct_labs[last_pi] = (txt, full)

    return profile_links, direct_labs, len(seen_pages)

existing_labs_by_pi = {}
existing_lab_urls = set()
existing_ids = set()
for f in sorted(SOURCES_DIR.glob("*.json")):
    if f.stem in ("gatech-cs", "gatech-me", "gatech-ece", "gatech-bme", "gatech-ae", "gatech-chbe", "gatech-mse", "gatech-biology", "gatech-chemistry", "gatech-physics", "gatech-isye"):
        continue
    try:
        src = json.loads(f.read_text())
        for l in src.get("labs", []):
            existing_ids.add(l["id"])
            if f.stem.startswith(("gatech-", "emory-", "gsu-", "morehouse-", "kennesaw-", "clark-", "spelman-", "gtri", "shepherd-", "cdc-", "carter-")):
                if l.get("kind") == "research-lab":
                    if l.get("pi"):
                        existing_labs_by_pi[norm_pi(l["pi"])] = f.stem
                    if l.get("url"):
                        existing_lab_urls.add(l["url"].lower().rstrip("/"))
    except Exception:
        pass

GT_SCHOOLS = [
    ("gatech-cs", "School of Computer Science", "https://www.scs.gatech.edu/people/faculty",
     re.compile(r"scs\.gatech\.edu/people/[a-z0-9-]+$", re.I), False),
    ("gatech-me", "George W. Woodruff School of Mechanical Engineering", "https://www.me.gatech.edu/faculty",
     re.compile(r"me\.gatech\.edu/faculty/[a-z0-9-]+$", re.I), False),
    ("gatech-ece", "School of Electrical and Computer Engineering", "https://ece.gatech.edu/directory?field_person_groups_target_id=2323",
     re.compile(r"ece\.gatech\.edu/directory/[a-z0-9-]+$", re.I), False),
    ("gatech-bme", "Wallace H. Coulter Department of Biomedical Engineering (GT/Emory)", "https://bme.gatech.edu/bme/faculty",
     re.compile(r"bme\.gatech\.edu/bio/[a-z0-9-]+$", re.I), False),
    ("gatech-ae", "Daniel Guggenheim School of Aerospace Engineering", "https://ae.gatech.edu/academic-faculty-1",
     re.compile(r"ae\.gatech\.edu/(directory/person|people)/[a-z0-9-]+$", re.I), False),
    ("gatech-chbe", "School of Chemical and Biomolecular Engineering", "https://chbe.gatech.edu/directory1?field_person_category_target_id=1&field_person_category_target_id_1=All&title=",
     re.compile(r"chbe\.gatech\.edu/directory/person/[a-z0-9-]+$", re.I), False),
    ("gatech-mse", "School of Materials Science and Engineering", "https://mse.gatech.edu/people?field_personnel_group_value_1=1FTE",
     re.compile(r"mse\.gatech\.edu/people/[a-z0-9-]+$", re.I), False),
    ("gatech-biology", "School of Biological Sciences", "https://biosciences.gatech.edu/people?field_last_name_value=&field_job_category_tid=19",
     re.compile(r"biosciences\.gatech\.edu/people/[a-z0-9-]+$", re.I), False),
    ("gatech-chemistry", "School of Chemistry and Biochemistry", "https://chemistry.gatech.edu/faculty/academic-faculty-PI",
     re.compile(r"chemistry\.gatech\.edu/people/[a-z0-9-]+$", re.I), False),
    ("gatech-physics", "School of Physics", "https://physics.gatech.edu/people/faculty?rid=4",
     re.compile(r"physics\.gatech\.edu/user/[a-z0-9%-]+$", re.I), False),
    ("gatech-isye", "H. Milton Stewart School of Industrial and Systems Engineering", "https://www.isye.gatech.edu/people/faculty",
     re.compile(r"isye\.gatech\.edu/users/[a-z0-9-]+$", re.I), False),
]

def process_school(sid, unit, base_url, link_re, card_filter):
    profs, direct_labs, npages = collect_paginated_links(base_url, link_re, card_filter=card_filter)
    print(f"[{sid}] pages={npages} profiles={len(profs)} direct_labs={len(direct_labs)}", flush=True)
    recs = []
    for txt, purl in profs:
        r = safe_fetch(purl)
        html = r.get("html") or ""
        if not html:
            continue
        info = extract_lab_from_profile(html, purl, fallback_name=txt)
        if not info:
            continue
        pnorm = norm_pi(info["pi"])
        if not info["lab_url"] and pnorm in direct_labs:
            info["lab_name"], info["lab_url"] = direct_labs[pnorm]
        recs.append(info)
    return sid, unit, base_url, recs

all_results = {}
with ThreadPoolExecutor(max_workers=2) as ex:
    futs = {ex.submit(process_school, *cfg): cfg[0] for cfg in GT_SCHOOLS}
    for fut in as_completed(futs):
        sid, unit, base_url, recs = fut.result()
        all_results[sid] = (unit, base_url, recs)

summary = []
seen_pi_global_fnl = set()
for sid, unit, _, _, _ in GT_SCHOOLS:
    unit, base_url, recs = all_results[sid]
    labs_out = []
    seen_pi_local = set()
    n_lab = n_fnl = n_dedupe = n_email = 0

    for info in recs:
        pnorm = norm_pi(info["pi"])
        if not pnorm or pnorm in seen_pi_local:
            continue
        seen_pi_local.add(pnorm)

        has_lab = bool(info["lab_name"] or info["lab_url"])
        if has_lab:
            u_norm = (info["lab_url"] or "").lower().rstrip("/")
            if pnorm in existing_labs_by_pi or (u_norm and u_norm in existing_lab_urls):
                n_dedupe += 1
                continue
            existing_labs_by_pi[pnorm] = sid
            if u_norm:
                existing_lab_urls.add(u_norm)

            base_id = f"{sid}-{slugify(info['lab_name'] or info['pi'])}"
            lid = base_id
            k = 2
            while lid in existing_ids:
                lid = f"{base_id}-{k}"
                k += 1
            existing_ids.add(lid)

            labs_out.append({
                "id": lid,
                "name": info["lab_name"],
                "kind": "research-lab",
                "pi": info["pi"],
                "pi_email": info["pi_email"],
                "lab_admin": None,
                "lab_admin_email": None,
                "url": info["lab_url"] or info["profile_url"],
                "people_url": None,
                "join_url": None,
                "openings_url": None,
                "members_count": None,
                "members_note": None,
                "research": info["research"],
                "notes": f"Collected from {info['profile_url']}.",
            })
            n_lab += 1
            if info["pi_email"]:
                n_email += 1
        else:
            if pnorm in existing_labs_by_pi or pnorm in seen_pi_global_fnl:
                n_dedupe += 1
                continue
            seen_pi_global_fnl.add(pnorm)
            base_id = f"{sid}-{slugify(info['pi'])}-no-lab"
            lid = base_id
            k = 2
            while lid in existing_ids:
                lid = f"{base_id}-{k}"
                k += 1
            existing_ids.add(lid)
            labs_out.append({
                "id": lid,
                "name": f"{info['pi']} (no named lab listed)",
                "kind": "faculty-no-lab",
                "pi": info["pi"],
                "pi_email": info["pi_email"],
                "lab_admin": None,
                "lab_admin_email": None,
                "url": info["profile_url"],
                "people_url": None,
                "join_url": None,
                "openings_url": None,
                "members_count": None,
                "members_note": None,
                "research": info["research"],
                "notes": f"No named lab or lab website listed on {info['profile_url']}.",
            })
            n_fnl += 1
            if info["pi_email"]:
                n_email += 1

    src_obj = {
        "source_id": sid,
        "institution": "Georgia Institute of Technology",
        "unit": unit,
        "city": "Atlanta",
        "checked_on": CHECKED_ON,
        "source_urls": [base_url],
        "labs": labs_out,
    }
    (SOURCES_DIR / f"{sid}.json").write_text(json.dumps(src_obj, indent=2, ensure_ascii=False) + "\n")
    summary.append((sid, n_lab, n_fnl, n_dedupe, n_email))

print("\n=== GEORGIA TECH BATCH 2A SUMMARY ===")
tot_l = tot_f = tot_d = tot_e = 0
for sid, nl, nf, nd, ne in summary:
    tot_l += nl; tot_f += nf; tot_d += nd; tot_e += ne
    print(f"  {sid:18s} | labs={nl:3d} | fnl={nf:3d} | deduped={nd:2d} | emails={ne:3d}")
print(f"  {'TOTAL':18s} | labs={tot_l:3d} | fnl={tot_f:3d} | deduped={tot_d:2d} | emails={tot_e:3d}")
