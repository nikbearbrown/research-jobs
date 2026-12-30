#!/usr/bin/env python3
"""Atlanta Batch 2B: Emory (Arts & Sciences, SOM, Rollins SPH), Georgia State (5 STEM depts), Kennesaw State CS."""
import csv, json, re, sys, threading, urllib.parse
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from urllib.parse import urljoin
from bs4 import BeautifulSoup

ROOT = Path("/workspace/research-jobs")
sys.path.insert(0, str(ROOT / "scripts"))
from fetch import fetch

SOURCES_DIR = ROOT / "data" / "sources"
CHECKED_ON = "2026-12-30"

_locks = {}
_lm = threading.Lock()
def safe_fetch(url, render=False):
    h = urllib.parse.urlsplit(url).netloc.lower()
    with _lm:
        lk = _locks.setdefault(h, threading.Lock())
    with lk:
        try:
            return fetch(url, render=render)
        except Exception as e:
            return {"status": f"err:{e}", "html": "", "text": ""}

def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", (s or "").lower()).strip("-")[:60]

def clean_name(s):
    s = re.sub(r"\s+", " ", (s or "")).strip()
    s = re.sub(r"\s*\([^)]*\)\s*", " ", s).strip()
    s = re.sub(r",?\s*(Ph\.?D\.?|M\.?D\.?|Sc\.?D\.?|D\.?Phil\.?|M\.?S\.?|M\.?P\.?H\.?|P\.?E\.?|Jr\.?|Sr\.?|III|II)\.?$", "", s, flags=re.I).strip(" ,")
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
    "dropbox.com", "box.com", "zoom.us", "calendly.com", "nsf.gov", "nih.gov",
    "amazon.com", "springer.com", "elsevier.com", "wiley.com", "nature.com", "science.org",
    "jstor.org", "ssrn.com", "webofscience.com", "publons.com", "mathscinet", "genealogy.math",
    "ratemyprofessors", "tiktok.com", "vimeo.com", "flickr.com", "medium.com",
    "together.emory.edu", "apply.interfolio.com", "emory.sharepoint.com",
    "campusdirectory.gsu.edu", "cas.gsu.edu/faculty", "choa.org/about-us",
)
BAD_TEXT = (
    "pubmed", "google scholar", "orcid", "cv", "curriculum vitae", "linkedin", "twitter",
    "publications", "apply", "visit", "directory", "email", "phone", "read more",
    "learn more", "download", "pdf", "news", "calendar", "faculty", "staff", "students",
    "dblp", "github", "biography", "bio", "office", "map", "directions", "giving",
    "donate", "contact", "home", "about", "academics", "admissions", "undergraduate",
    "graduate", "courses", "syllabus", "honors", "awards", "press", "media", "video",
    "podcast", "blog", "bluesky", "school of medicine profile", "view faculty profile",
    "return to directory",
)
NON_LAB_RE = re.compile(
    r"\b(center|centre|institute|consortium|department|school|college|division|program|"
    r"initiative|core facility|core lab|shared facility|shared resource|clinic|hospital|"
    r"office of|fellowship|association|society|foundation|network|alliance|coalition|"
    r"council|committee|board|academy|forum|summit|conference|symposium|workshop|"
    r"undergraduate labs|teaching lab|instructional lab)\b",
    re.I,
)
LAB_WORD_RE = re.compile(r"\b(lab|labs|laboratory|laboratories|group|research group)\b", re.I)

EXCLUDE_ROLE_RE = re.compile(
    r"\b(emeritus|emerita|retired|adjunct|courtesy|affiliated\s+faculty|affiliate\s+faculty|"
    r"lecturer|senior\s+lecturer|principal\s+lecturer|professor\s+of\s+the\s+practice|"
    r"teaching\s+professor|academic\s+professional|visiting\s+professor|visiting\s+scholar|"
    r"visiting\s+faculty|postdoc|postdoctoral|graduate\s+student|ph\.?d\.?\s+student|"
    r"doctoral\s+student|undergraduate|master'?s\s+student|research\s+assistant|"
    r"teaching\s+assistant|administrative|coordinator|specialist|advisor|adviser|"
    r"accountant|hr\s+|human\s+resources|communications|program\s+manager|office\s+manager|"
    r"lab\s+manager|laboratory\s+manager|machinist|technician|instructor|clinical\s+professor|"
    r"part-time|limited\s+term)\b",
    re.I,
)
ELIGIBLE_ROLE_RE = re.compile(
    r"\b(assistant\s+professor|associate\s+professor|full\s+professor|regents'?\s+professor|"
    r"distinguished\s+professor|endowed\s+professor|professor\s+and\s+chair|department\s+chair|"
    r"school\s+chair|research\s+professor|research\s+assistant\s+professor|"
    r"research\s+associate\s+professor|principal\s+research|senior\s+research\s+(?:scientist|engineer)|"
    r"professor\b(?!\s+of\s+the\s+practice|\s+emerit))",
    re.I,
)

def is_eligible_faculty(title_text):
    t = re.sub(r"\s+", " ", (title_text or "")).strip()
    if not t:
        return False
    head = t[:300]
    if EXCLUDE_ROLE_RE.search(head):
        if re.search(r"\b(emeritus|emerita|retired|adjunct|courtesy|affiliated|visiting|lecturer|teaching\s+professor|professor\s+of\s+the\s+practice|academic\s+professional|postdoc|student|instructor|clinical\s+professor|limited\s+term|part-time)\b", head, re.I):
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

def find_lab_link_in_soup(container, base_url, pi_name):
    base_host = urllib.parse.urlsplit(base_url).netloc.lower()
    lab_name = None
    lab_url = None
    best_score = 0
    for a in container.find_all("a", href=True):
        href = urljoin(base_url, a["href"]).strip()
        if is_bad_url(href, base_url):
            continue
        txt = re.sub(r"\s+", " ", a.get_text(" ", strip=True))
        tl = txt.lower()
        hl = href.lower()
        if any(bt == tl or tl.startswith(bt + " ") for bt in BAD_TEXT):
            continue
        parsed = urllib.parse.urlsplit(href)
        if parsed.netloc.lower() == base_host and not re.search(r"/lab|/group|/research/", parsed.path, re.I):
            continue
        if "med.emory.edu/directory/profile" in hl:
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
        elif re.search(r"(lab\.|labs\.|group\.|lab\.org|lab\.io|lab\.com|lab\.net|emorychem\.science|sites\.gsu\.edu/|scholarworks|web\.emory\.edu/|mathcs\.emory\.edu/)", hl):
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
        last = clean_name(pi_name).split()[-1] if clean_name(pi_name) else ""
        if last and len(last) >= 2:
            lab_name = f"{last} Lab"

    if not lab_url and not lab_name:
        m = re.search(
            r"(?:director of the|leads the|head of the|principal investigator of the|runs the|founder of the)\s+"
            r"([A-Z][A-Za-z0-9&\-,\s]{2,70}?\s+(?:Lab|Laboratory|Research Group))\b",
            container.get_text(" ", strip=True),
        )
        if m:
            cand = re.sub(r"\s+", " ", m.group(1)).strip(" ,.")
            if not NON_LAB_RE.search(cand):
                lab_name = cand

    return lab_name, lab_url

def parse_emory_cas(sid, unit, base_url):
    """Emory Arts & Sciences: cards on /people/index.html, optional bio pages."""
    r = safe_fetch(base_url)
    soup = BeautifulSoup(r.get("html") or "", "html.parser")
    for t in soup.find_all(["script", "style", "nav", "footer"]):
        t.decompose()
    main = soup.find("main") or soup

    # Find faculty cards (divs/lis containing mailto or bio links)
    recs = []
    seen = set()
    good_cards = []
    seen_cids = set()
    for ma in main.find_all("a", href=re.compile(r"^mailto:", re.I)):
        cur = ma.parent
        best = cur
        while cur and cur != main and cur.name not in ("body", "html"):
            if len(cur.find_all("a", href=re.compile(r"^mailto:", re.I))) == 1:
                best = cur
                cur = cur.parent
            else:
                break
        if best and id(best) not in seen_cids:
            seen_cids.add(id(best))
            good_cards.append(best)

    if not good_cards:
        # Fallback: walk mailto links and take parent container
        for ma in main.find_all("a", href=re.compile(r"^mailto:", re.I)):
            p = ma.find_parent(["article", "li", "tr", "div"])
            if p and len(p.find_all("a", href=re.compile(r"^mailto:", re.I))) == 1:
                good_cards.append(p)

    for c in good_cards:
        email_a = c.find("a", href=re.compile(r"^mailto:", re.I))
        email = clean_email(email_a["href"]) if email_a else None
        # Find name (heading or strong or first link)
        nh = c.find(["h2", "h3", "h4", "h5", "strong"])
        if not nh:
            for a in c.find_all("a", href=True):
                if not a["href"].startswith(("mailto:", "tel:")) and a.get_text(strip=True):
                    nh = a
                    break
        name = clean_name(nh.get_text(" ", strip=True)) if nh else ""
        if not name or len(name) > 65:
            continue
        pnorm = norm_pi(name)
        if not pnorm or pnorm in seen:
            continue
        ctext = c.get_text(" ", strip=True)
        if not is_eligible_faculty(ctext):
            continue
        seen.add(pnorm)

        # Bio URL
        bio_url = base_url
        for a in c.find_all("a", href=True):
            h = urljoin(base_url, a["href"])
            if "/bios/" in h or "/people/" in h:
                if h.rstrip("/") != base_url.rstrip("/"):
                    bio_url = h
                    break

        lab_name, lab_url = find_lab_link_in_soup(c, base_url, name)
        blurb = None

        # If bio_url is a separate profile page and we don't have a lab link yet, fetch bio page!
        if bio_url != base_url and not lab_url:
            rb = safe_fetch(bio_url)
            if rb.get("html"):
                bsoup = BeautifulSoup(rb["html"], "html.parser")
                for t in bsoup.find_all(["script", "style", "nav", "footer"]):
                    t.decompose()
                bmain = bsoup.find("main") or bsoup
                ln2, lu2 = find_lab_link_in_soup(bmain, bio_url, name)
                if lu2 or ln2:
                    lab_name, lab_url = ln2, lu2
                for p in bmain.find_all("p"):
                    pt = re.sub(r"\s+", " ", p.get_text(" ", strip=True))
                    if len(pt) >= 50 and "emory university" not in pt.lower():
                        blurb = pt[:260]
                        break

        recs.append({
            "pi": name, "pi_email": email, "profile_url": bio_url,
            "lab_name": lab_name, "lab_url": lab_url, "research": blurb,
        })
    print(f"[{sid}] cards={len(good_cards)} eligible={len(recs)}", flush=True)
    return sid, "Emory University", unit, base_url, recs

def parse_emory_som(sid, unit, base_url, labs_page=None):
    """Emory SOM dept faculty page + optional labs page."""
    r = safe_fetch(base_url)
    soup = BeautifulSoup(r.get("html") or "", "html.parser")
    for t in soup.find_all(["script", "style", "nav", "footer"]):
        t.decompose()
    main = soup.find("main") or soup

    # Also check if dept has a research/labs page
    extra_labs = {}
    if labs_page:
        rl = safe_fetch(labs_page)
        if rl.get("html"):
            lsoup = BeautifulSoup(rl["html"], "html.parser")
            for t in lsoup.find_all(["script", "style", "nav", "footer"]):
                t.decompose()
            lmain = lsoup.find("main") or lsoup
            for a in lmain.find_all("a", href=True):
                txt = re.sub(r"\s+", " ", a.get_text(" ", strip=True))
                href = urljoin(labs_page, a["href"])
                if LAB_WORD_RE.search(txt) and not NON_LAB_RE.search(txt) and not is_bad_url(href, labs_page):
                    # key by first word (often PI surname)
                    w = re.sub(r"[^a-z]", "", txt.split()[0].lower())
                    if len(w) >= 3:
                        extra_labs[w] = (txt, href)

    recs = []
    seen = set()
    # Find profile cards on Emory SOM pages (links to med.emory.edu/directory/profile or external lab sites)
    cards = main.find_all(["article", "li", "div"], class_=re.compile(r"teaser|card|faculty|person|profile|bio", re.I))
    good_cards = [c for c in cards if c.find("a", href=True) and len(c.find_all("a", href=re.compile(r"directory/profile|lab", re.I))) in (1, 2) and len(c.get_text(" ", strip=True)) < 1200]

    for c in good_cards:
        nh = c.find(["h2", "h3", "h4", "h5", "strong"])
        if not nh:
            pa = c.find("a", href=re.compile(r"directory/profile", re.I))
            nh = pa
        raw_name = nh.get_text(" ", strip=True) if nh else ""
        if any(w in raw_name.lower() for w in ("view faculty", "school of medicine profile", "profile", "directory")):
            # Try heading before or sibling
            h = c.find(["h2", "h3", "h4", "h5", "p"])
            raw_name = h.get_text(" ", strip=True) if h else ""
        name = clean_name(raw_name)
        if not name or len(name) > 65 or len(name.split()) < 2:
            continue
        pnorm = norm_pi(name)
        if not pnorm or pnorm in seen:
            continue
        ctext = c.get_text(" ", strip=True)
        # On Emory SOM faculty.html pages, check for emeritus/adjunct/instructor/staff exclusion
        if re.search(r"\b(emeritus|emerita|retired|adjunct|visiting|postdoc|student|staff|coordinator|administrator|clinical\s+instructor|fellow)\b", ctext, re.I):
            continue
        seen.add(pnorm)

        pa = c.find("a", href=re.compile(r"directory/profile", re.I))
        prof_url = urljoin(base_url, pa["href"]) if pa else base_url
        em_a = c.find("a", href=re.compile(r"^mailto:", re.I))
        email = clean_email(em_a["href"]) if em_a else None

        lab_name, lab_url = find_lab_link_in_soup(c, base_url, name)
        if not lab_url:
            last = re.sub(r"[^a-z]", "", name.split()[-1].lower())
            if last in extra_labs:
                lab_name, lab_url = extra_labs[last]

        recs.append({
            "pi": name, "pi_email": email, "profile_url": prof_url,
            "lab_name": lab_name, "lab_url": lab_url, "research": None,
        })
    print(f"[{sid}] som_cards={len(good_cards)} eligible={len(recs)}", flush=True)
    return sid, "Emory University", unit, base_url, recs

def parse_emory_sph(sid, unit, base_url):
    """Rollins School of Public Health Biostatistics faculty directory."""
    r = safe_fetch(base_url)
    soup = BeautifulSoup(r.get("html") or "", "html.parser")
    profs = []
    seen = set()
    for a in soup.find_all("a", href=re.compile(r"/profile/faculty/[a-z0-9-]+", re.I)):
        full = urljoin(base_url, a["href"]).split("#")[0].rstrip("/")
        txt = re.sub(r"\s+", " ", a.get_text(" ", strip=True))
        if full not in seen and txt and len(txt) < 65:
            seen.add(full)
            profs.append((txt, full))
    recs = []
    for txt, purl in profs:
        rp = safe_fetch(purl)
        if not rp.get("html"):
            continue
        psoup = BeautifulSoup(rp["html"], "html.parser")
        for t in psoup.find_all(["script", "style", "nav", "footer"]):
            t.decompose()
        pmain = psoup.find("main") or psoup
        ptext = " ".join(pmain.get_text(" ", strip=True).split()[:120])
        if not is_eligible_faculty(ptext):
            continue
        email = None
        ea = pmain.find("a", href=re.compile(r"^mailto:", re.I))
        if ea:
            email = clean_email(ea["href"])
        ln, lu = find_lab_link_in_soup(pmain, purl, txt)
        recs.append({"pi": clean_name(txt), "pi_email": email, "profile_url": purl, "lab_name": ln, "lab_url": lu, "research": None})
    print(f"[{sid}] sph_profs={len(profs)} eligible={len(recs)}", flush=True)
    return sid, "Emory University", unit, base_url, recs

def parse_gsu_dept(sid, unit, base_url):
    """Georgia State University WordPress /directory/ -> /profile/<slug>/."""
    r = safe_fetch(base_url)
    soup = BeautifulSoup(r.get("html") or "", "html.parser")
    profs = []
    seen = set()
    for a in soup.find_all("a", href=re.compile(r"/profile/[a-z0-9-]+/?$", re.I)):
        full = urljoin(base_url, a["href"]).split("#")[0]
        txt = re.sub(r"\s+", " ", a.get_text(" ", strip=True))
        if full not in seen and txt and len(txt) < 65:
            # Quick card filter to skip obvious staff/students/lecturers before fetching
            card = a.find_parent(["article", "li", "div"])
            ctext = card.get_text(" ", strip=True)[:220] if card else ""
            if ctext and re.search(r"\b(staff|coordinator|specialist|administrative|emeritus|emerita|retired|adjunct|lecturer|academic\s+professional|postdoc|graduate\s+student|ph\.?d\.?\s+student|visiting|part-time|instructor)\b", ctext, re.I):
                if not re.search(r"\b(assistant|associate|full|regents'?|distinguished)\s+professor\b", ctext, re.I):
                    continue
            seen.add(full)
            profs.append((txt, full))
    print(f"[{sid}] gsu_candidates={len(profs)}", flush=True)
    recs = []
    for txt, purl in profs:
        rp = safe_fetch(purl)
        if not rp.get("html"):
            continue
        psoup = BeautifulSoup(rp["html"], "html.parser")
        for t in psoup.find_all(["script", "style", "nav", "footer"]):
            t.decompose()
        pmain = psoup.find("main") or psoup
        head = " ".join(pmain.get_text(" ", strip=True).split()[:100])
        if not is_eligible_faculty(head):
            continue
        email = None
        ea = pmain.find("a", href=re.compile(r"^mailto:", re.I))
        if ea:
            email = clean_email(ea["href"])
        if not email:
            m = re.search(r"([A-Za-z0-9._%+-]+@gsu\.edu)", pmain.get_text(" "), re.I)
            if m:
                email = clean_email(m.group(1))
        ln, lu = find_lab_link_in_soup(pmain, purl, txt)
        blurb = None
        for p in pmain.find_all("p"):
            pt = re.sub(r"\s+", " ", p.get_text(" ", strip=True))
            if len(pt) >= 50 and "georgia state" not in pt.lower():
                blurb = pt[:260]
                break
        recs.append({"pi": clean_name(txt), "pi_email": email, "profile_url": purl, "lab_name": ln, "lab_url": lu, "research": blurb})
    print(f"[{sid}] gsu_eligible={len(recs)}", flush=True)
    return sid, "Georgia State University", unit, base_url, recs

def parse_ksu_cs(sid, unit, base_url):
    r = safe_fetch(base_url)
    soup = BeautifulSoup(r.get("html") or "", "html.parser")
    for t in soup.find_all(["script", "style", "nav", "footer"]):
        t.decompose()
    main = soup.find("main") or soup
    recs = []
    seen = set()
    for ma in main.find_all("a", href=re.compile(r"^mailto:", re.I)):
        card = ma.find_parent(["tr", "li", "article", "div"])
        if not card:
            continue
        if len(card.find_all("a", href=re.compile(r"^mailto:", re.I))) > 1:
            continue
        ctext = card.get_text(" ", strip=True)
        if not is_eligible_faculty(ctext):
            continue
        nh = card.find(["h2", "h3", "h4", "h5", "strong", "td"])
        name = clean_name(nh.get_text(" ", strip=True)) if nh else ""
        if not name or len(name) > 65 or len(name.split()) < 2:
            continue
        pnorm = norm_pi(name)
        if not pnorm or pnorm in seen:
            continue
        seen.add(pnorm)
        email = clean_email(ma["href"])
        ln, lu = find_lab_link_in_soup(card, base_url, name)
        recs.append({"pi": name, "pi_email": email, "profile_url": base_url, "lab_name": ln, "lab_url": lu, "research": None})
    print(f"[{sid}] ksu_eligible={len(recs)}", flush=True)
    return sid, "Kennesaw State University", unit, base_url, recs

# Load existing Atlanta PIs/URLs for cross-appointment deduplication
existing_labs_by_pi = {}
existing_lab_urls = set()
existing_ids = set()
TARGET_IDS = {
    "emory-cs", "emory-biology", "emory-chemistry", "emory-physics",
    "emory-biochemistry", "emory-cell-biology", "emory-human-genetics",
    "emory-pharmacology", "emory-bmi", "emory-biostatistics",
    "gsu-cs", "gsu-biology", "gsu-chemistry", "gsu-neuroscience", "gsu-physics",
    "kennesaw-cs",
}
for f in sorted(SOURCES_DIR.glob("*.json")):
    if f.stem in TARGET_IDS:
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

TASKS = [
    (parse_emory_cas, ("emory-cs", "Department of Computer Science", "https://computerscience.emory.edu/people/index.html")),
    (parse_emory_cas, ("emory-biology", "Department of Biology", "https://biology.emory.edu/people/index.html")),
    (parse_emory_cas, ("emory-chemistry", "Department of Chemistry", "https://chemistry.emory.edu/people/index.html")),
    (parse_emory_cas, ("emory-physics", "Department of Physics", "https://physics.emory.edu/people/index.html")),
    (parse_emory_som, ("emory-bmi", "Department of Biomedical Informatics (School of Medicine)", "https://med.emory.edu/departments/biomedical-informatics/people/faculty.html", None)),
    (parse_emory_som, ("emory-biochemistry", "Department of Biochemistry (School of Medicine)", "https://med.emory.edu/departments/biochemistry/people/faculty.html", "https://med.emory.edu/departments/biochemistry/research/index.html")),
    (parse_emory_som, ("emory-cell-biology", "Department of Cell Biology (School of Medicine)", "https://med.emory.edu/departments/cell-biology/people/index.html", "https://med.emory.edu/departments/cell-biology/research/index.html")),
    (parse_emory_som, ("emory-human-genetics", "Department of Human Genetics (School of Medicine)", "https://med.emory.edu/departments/human-genetics/faculty-staff/index.html", "https://med.emory.edu/departments/human-genetics/research/index.html")),
    (parse_emory_som, ("emory-pharmacology", "Department of Pharmacology and Chemical Biology (School of Medicine)", "https://med.emory.edu/departments/pharmacology-chemical-biology/people/faculty.html", "https://med.emory.edu/departments/pharmacology-chemical-biology/research/index.html")),
    (parse_emory_sph, ("emory-biostatistics", "Department of Biostatistics and Bioinformatics (Rollins SPH)", "https://sph.emory.edu/faculty-directory?keys=&field_department_target_id%5B176%5D=176")),
    (parse_gsu_dept, ("gsu-cs", "Department of Computer Science", "https://csds.gsu.edu/directory/")),
    (parse_gsu_dept, ("gsu-biology", "Department of Biology", "https://biology.gsu.edu/directory/")),
    (parse_gsu_dept, ("gsu-chemistry", "Department of Chemistry", "https://chemistry.gsu.edu/directory/")),
    (parse_gsu_dept, ("gsu-neuroscience", "Neuroscience Institute", "https://neuroscience.gsu.edu/directory/")),
    (parse_gsu_dept, ("gsu-physics", "Department of Physics and Astronomy", "https://physics-astro.gsu.edu/directory/")),
    (parse_ksu_cs, ("kennesaw-cs", "College of Computing and Software Engineering", "https://www.kennesaw.edu/ccse/academics/computer-science/faculty-staff.php")),
]

results = {}
with ThreadPoolExecutor(max_workers=8) as ex:
    futs = {ex.submit(fn, *args): args[0] for fn, args in TASKS}
    for fut in as_completed(futs):
        sid, inst, unit, burl, recs = fut.result()
        results[sid] = (inst, unit, burl, recs)

summary = []
seen_pi_global_fnl = set()
for _, args in TASKS:
    sid = args[0]
    inst, unit, burl, recs = results[sid]
    labs_out = []
    seen_local = set()
    n_lab = n_fnl = n_dedupe = n_email = 0
    for info in recs:
        pnorm = norm_pi(info["pi"])
        if not pnorm or pnorm in seen_local:
            continue
        seen_local.add(pnorm)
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
            if info["pi_email"]: n_email += 1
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
            if info["pi_email"]: n_email += 1

    city = "Kennesaw" if sid == "kennesaw-cs" else "Atlanta"
    src_obj = {
        "source_id": sid,
        "institution": inst,
        "unit": unit,
        "city": city,
        "checked_on": CHECKED_ON,
        "source_urls": [burl],
        "labs": labs_out,
    }
    (SOURCES_DIR / f"{sid}.json").write_text(json.dumps(src_obj, indent=2, ensure_ascii=False) + "\n")
    summary.append((sid, n_lab, n_fnl, n_dedupe, n_email))

print("\n=== EMORY + GSU + KSU BATCH 2B SUMMARY ===")
tot_l = tot_f = tot_d = tot_e = 0
for sid, nl, nf, nd, ne in summary:
    tot_l += nl; tot_f += nf; tot_d += nd; tot_e += ne
    print(f"  {sid:22s} | labs={nl:3d} | fnl={nf:3d} | deduped={nd:2d} | emails={ne:3d}")
print(f"  {'TOTAL':22s} | labs={tot_l:3d} | fnl={tot_f:3d} | deduped={tot_d:2d} | emails={tot_e:3d}")
