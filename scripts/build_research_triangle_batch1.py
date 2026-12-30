#!/usr/bin/env python3
"""Build Research Triangle Batch 1:
- niehs-dir (NIH NIEHS Division of Intramural Research — named PI-led Groups in RTP)
- duke-bme (Duke Biomedical Engineering faculty profiles + lab websites)
- duke-ece (Duke Electrical & Computer Engineering faculty profiles + lab websites)
- duke-mems (Duke Mechanical Engineering & Materials Science faculty profiles + lab websites)
- duke-cs (Duke Computer Science faculty directory + explicit lab websites)
"""
import csv
import json
import re
import sys
from pathlib import Path
from urllib.parse import urljoin
from bs4 import BeautifulSoup

ROOT = Path("/workspace/research-jobs")
sys.path.insert(0, str(ROOT / "scripts"))
from fetch import fetch

SOURCES_DIR = ROOT / "data" / "sources"
TARGETS_CSV = ROOT / "data" / "targets.csv"
CHECKED_ON = "2026-12-30"


def slugify(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return re.sub(r"-+", "-", s)


def clean_name(name: str) -> str:
    n = re.sub(r"\s+", " ", name).strip()
    n = re.sub(r",\s*(Ph\.?D\.?|M\.?D\.?|D\.?Phil\.?|V\.?M\.?D\.?|M\.?P\.?H\.?|M\.?S\.?|Sc\.?D\.?|D\.?V\.?M\.?|M\.?P\.?H\.?).*$", "", n, flags=re.I).strip()
    n = re.sub(r"^(Dr\.?|Prof\.?)\s+", "", n, flags=re.I).strip()
    n = re.sub(r"\s+(Ph\.?D\.?|M\.?D\.?)$", "", n, flags=re.I).strip()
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


BAD_EXT = (
    "pubmed.ncbi", "ncbi.nlm.nih.gov", "orcid.org", "scholar.google", "twitter.com",
    "x.com", "linkedin.com", "facebook.com", "youtube.com", "instagram.com",
    "scholars.duke.edu", "admissions.", "apply.", "giving.", "alumni.", "pratt.duke.edu",
    "duke.edu/about", "researchgate.net", "scopus.com",
)


def is_duke_lab_link(text: str, href: str, own_host: str) -> bool:
    if not href or not href.startswith("http"):
        return False
    lh = href.lower()
    lt = text.lower().strip()
    if any(b in lh for b in BAD_EXT):
        return False
    if any(b in lt for b in ("pubmed", "google scholar", "orcid", "cv", "curriculum vitae", "linkedin", "twitter", "scholars@duke", "publications", "apply", "visit", "directory")):
        return False
    if re.search(r"\blab\b|\blaboratory\b|\bresearch\s+group\b|\bgroup\b", lt):
        return True
    if own_host not in lh and ("sites.duke.edu" in lh or "labs.duke.edu" in lh or re.search(r"lab|group", lh)):
        return True
    return False


def make_lab_name(pi_name: str, lbl: str) -> str:
    if lbl:
        s = re.sub(r"\s*(website|web\s*site|site|homepage|home\s+page|page)\s*$", "", lbl, flags=re.I).strip()
        if s and s.lower() not in ("lab", "laboratory", "research", "group", "website", "personal website"):
            return s
    last = pi_name.split()[-1] if pi_name else "Unknown"
    return f"{last} Lab"


def make_record(source_id, pi_name, title, email, phone, lab_url, lab_name, summary, profile_url, members_url=None, join_url=None, notes=None):
    kind = "research-lab" if (lab_url or lab_name) else "faculty-no-lab"
    lid = f"{source_id}-{slugify(pi_name or lab_name)}"
    return {
        "id": lid,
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
        "members_page_url": members_url if kind == "research-lab" else None,
        "member_count": None,
        "member_breakdown": None,
        "join_page_url": join_url if kind == "research-lab" else None,
        "join_notes": None,
        "research_summary": summary,
        "profile_url": profile_url,
        "notes": notes,
    }


def write_source(sid, inst, unit, city, urls, records):
    out = {
        "id": sid,
        "institution": inst,
        "unit": unit,
        "city": city,
        "checked_on": CHECKED_ON,
        "listing_urls": urls,
        "labs": records,
    }
    (SOURCES_DIR / f"{sid}.json").write_text(json.dumps(out, indent=2) + "\n")
    rl = sum(1 for r in records if r["kind"] == "research-lab")
    fn = sum(1 for r in records if r["kind"] == "faculty-no-lab")
    print(f"{sid}: {rl} labs, {fn} fnolab, {sum(1 for r in records if r['pi_email'])} emails, {sum(1 for r in records if r['members_page_url'])} people")


def build_niehs(seen_pis):
    url = "https://www.niehs.nih.gov/research/scientistSearch/laboratories"
    soup = BeautifulSoup(fetch(url)["html"], "html.parser")
    art = soup.find("article") or soup.find(id="main-content") or soup.find("main")
    groups = []
    seen_u = set()
    for a in art.find_all("a", href=True):
        t = re.sub(r"\s+", " ", a.get_text(" ", strip=True))
        h = urljoin(url, a["href"].strip())
        if "/research/atniehs/labs/" not in h or h in seen_u:
            continue
        # Only PI-led Groups (skip parent Branches, Laboratories, Core Facilities, Centers, Consortia, Units)
        if not t.endswith("Group"):
            continue
        if re.search(r"Support|Core|Facility|Center|Consortium|Branch|Clinical\s+.*Unit|Program|Laboratory$", t, re.I):
            continue
        seen_u.add(h)
        groups.append((t, h))
    print(f"NIEHS discovered {len(groups)} PI-led research groups")

    records = []
    local_seen = set()
    for gname, gurl in groups:
        res = fetch(gurl)
        if res["status"] != 200 or not res.get("html"):
            continue
        gsoup = BeautifulSoup(res["html"], "html.parser")
        main = gsoup.find("article") or gsoup.find("main") or gsoup.body
        txt = main.get_text("\n")
        # Find PI name: look for Principal Investigator / Group Lead / Senior Investigator
        pi_name = None
        email = None
        phone = None
        members_url = None
        for a in main.find_all("a", href=True):
            ah = urljoin(gurl, a["href"].strip())
            at = a.get_text(" ", strip=True)
            if ah.startswith("mailto:") and not email:
                em = clean_email(ah)
                if em and "niehs.nih.gov" in em and not em.startswith(("webcenter", "info")):
                    email = em
            if not members_url and re.search(r"group\s*members|people|staff|team", at, re.I) and "niehs.nih.gov" in ah:
                members_url = ah
            if not pi_name and "/staff/" in ah and len(at.split()) >= 2:
                cand = clean_name(at)
                if not re.search(r"staff|scientists|people|members|group", cand, re.I):
                    pi_name = cand
        if not pi_name:
            m_pi = re.search(r"([A-Z][a-z]+(?:\s+[A-Z]\.?)?\s+[A-Z][a-z\-]+),\s*(?:Ph\.?D\.?|M\.?D\.?)", txt)
            if m_pi:
                pi_name = clean_name(m_pi.group(1))
        m_ph = re.search(r"(?:Tel|Phone)\s*(\d{3}-\d{3}-\d{4})", txt)
        if m_ph:
            phone = m_ph.group(1)
        summary = None
        for p in main.find_all("p"):
            pt = re.sub(r"\s+", " ", p.get_text(" ", strip=True))
            if len(pt) >= 80 and not re.search(r"official website|federal government|cookie|nih websites", pt, re.I):
                summary = pt[:400]
                break

        if not pi_name:
            continue
        key = norm_pi(pi_name)
        if key in local_seen or (pi_name and key in seen_pis):
            continue
        local_seen.add(key)
        rec = make_record(
            "niehs-dir",
            pi_name,
            "Principal Investigator, NIEHS Division of Intramural Research" if pi_name else None,
            email,
            phone,
            gurl,
            gname,
            summary,
            gurl,
            members_url=members_url or gurl,
            notes="NIH NIEHS intramural research group in Research Triangle Park, NC",
        )
        records.append(rec)
        if pi_name:
            seen_pis[key] = ("niehs-dir", rec["id"], "research-lab")
    write_source("niehs-dir", "National Institute of Environmental Health Sciences (NIH)", "Division of Intramural Research", "Research Triangle Park, NC", [url], records)


def build_duke_pratt(sid, unit, list_url, seen_pis):
    soup = BeautifulSoup(fetch(list_url)["html"], "html.parser")
    main = soup.find("main") or soup.body
    own_host = list_url.split("/")[2]
    profs = []
    seen_u = set()
    for a in main.find_all("a", href=True):
        h = urljoin(list_url, a["href"].strip())
        t = clean_name(a.get_text(" ", strip=True))
        if f"{own_host}/people/" in h and len(t.split()) >= 2 and h not in seen_u:
            if any(x in h.lower() for x in ("/staff", "/students", "/postdoc", "/emerit")):
                continue
            seen_u.add(h)
            profs.append((t, h))

    records = []
    local_seen = set()
    for nm, pu in profs:
        np = norm_pi(nm)
        if np in local_seen or np in seen_pis:
            continue
        pr = fetch(pu)
        if pr["status"] != 200 or not pr.get("html"):
            continue
        psoup = BeautifulSoup(pr["html"], "html.parser")
        pmain = psoup.find("main") or psoup.body
        email = None
        for a in pmain.find_all("a", href=re.compile(r"^mailto:")):
            email = clean_email(a["href"])
            if email:
                break
        title = None
        for l in [x.strip() for x in pmain.get_text("\n").splitlines() if x.strip()][:25]:
            if re.search(r"\b(Professor|Instructor|Lecturer|Chair)\b", l) and len(l) < 130:
                title = l
                break
        lab_url = None
        lab_lbl = None
        for a in pmain.find_all("a", href=True):
            at = a.get_text(" ", strip=True)
            ah = urljoin(pu, a["href"].strip())
            if is_duke_lab_link(at, ah, own_host):
                lab_url = ah
                lab_lbl = at
                break
        lab_name = make_lab_name(nm, lab_lbl) if lab_url else None
        summary = None
        for p in pmain.find_all("p"):
            pt = re.sub(r"\s+", " ", p.get_text(" ", strip=True))
            if len(pt) >= 70 and not re.search(r"cookie|copyright|duke university", pt, re.I):
                summary = pt[:400]
                break
        local_seen.add(np)
        note = None if lab_url else f"Duke {sid.split('-')[1].upper()} profile does not name a lab or link a lab website"
        rec = make_record(sid, nm, title, email, None, lab_url, lab_name, summary, pu, notes=note)
        records.append(rec)
        seen_pis[np] = (sid, rec["id"], rec["kind"])
    write_source(sid, "Duke University", unit, "Durham, NC", [list_url], records)


def build_duke_cs(seen_pis):
    url = "https://cs.duke.edu/people/faculty"
    soup = BeautifulSoup(fetch(url)["html"], "html.parser")
    main = soup.find("main") or soup.body
    records = []
    local_seen = set()
    for a in main.find_all("a", href=re.compile(r"^mailto:")):
        em = clean_email(a["href"])
        if not em or "duke.edu" not in em:
            continue
        card = a.find_parent(["div", "li", "tr", "article"])
        if not card:
            continue
        if not card.find(["h2", "h3", "h4", "strong"]) and card.parent and len(card.parent.get_text()) < 1800:
            card = card.parent
        h = card.find(["h2", "h3", "h4", "strong", "a"])
        nm = clean_name(h.get_text(" ", strip=True)) if h else ""
        if not nm or "@" in nm or len(nm.split()) < 2:
            continue
        np = norm_pi(nm)
        if np in local_seen or np in seen_pis:
            continue
        local_seen.add(np)
        lab_url = None
        lab_lbl = None
        for la in card.find_all("a", href=True):
            lt = la.get_text(" ", strip=True)
            lh = urljoin(url, la["href"].strip())
            if lh.startswith("mailto:"):
                continue
            if is_duke_lab_link(lt, lh, "cs.duke.edu"):
                lab_url = lh
                lab_lbl = lt
                break
        lab_name = make_lab_name(nm, lab_lbl) if lab_url else None
        note = None if lab_url else "Duke CS faculty listing does not name a lab or link a lab website"
        rec = make_record("duke-cs", nm, "Faculty, Computer Science", em, None, lab_url, lab_name, None, url, notes=note)
        records.append(rec)
        seen_pis[np] = ("duke-cs", rec["id"], rec["kind"])
    write_source("duke-cs", "Duke University", "Department of Computer Science", "Durham, NC", [url], records)


def update_targets(statuses):
    rows = []
    with open(TARGETS_CSV, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        fieldnames = reader.fieldnames
        for r in reader:
            if r.get("listed_in") == "research-triangle-2026-12-30":
                if not r.get("category"):
                    r["category"] = "national-lab" if r["id"] in ("niehs-dir", "epa-rtp") else ("research-institute" if r["id"] in ("rti-international", "nccu-brite", "unc-lineberger") else "university-department")
                if not r.get("city"):
                    if r["id"].startswith("duke-") or r["id"].startswith("nccu-"):
                        r["city"] = "Durham, NC"
                    elif r["id"].startswith("unc-"):
                        r["city"] = "Chapel Hill, NC"
                    elif r["id"].startswith("ncsu-"):
                        r["city"] = "Raleigh, NC"
                    else:
                        r["city"] = "Research Triangle Park, NC"
                if not r.get("priority"):
                    r["priority"] = "1"
                if not r.get("collect"):
                    r["collect"] = "PI-led labs: lab name, PI, email, lab admin, lab site, member count, join page"
                if not r.get("url_from"):
                    r["url_from"] = "checked"
            if r["id"] in statuses:
                st, url, note = statuses[r["id"]]
                r["status"] = st
                if url:
                    r["people_url"] = url
                if note:
                    r["notes"] = note
            rows.append(r)
    with open(TARGETS_CSV, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)


def main():
    seen_pis = {}
    build_niehs(seen_pis)
    build_duke_pratt("duke-bme", "Department of Biomedical Engineering", "https://bme.duke.edu/faculty", seen_pis)
    build_duke_pratt("duke-ece", "Department of Electrical and Computer Engineering", "https://ece.duke.edu/faculty", seen_pis)
    build_duke_pratt("duke-mems", "Department of Mechanical Engineering and Materials Science", "https://mems.duke.edu/faculty", seen_pis)
    build_duke_cs(seen_pis)

    update_targets({
        "niehs-dir": ("partial", "https://www.niehs.nih.gov/research/scientistSearch/laboratories", "Collected NIEHS intramural PI-led research groups in Research Triangle Park (parent branches, core facilities, support groups, clinical/service units excluded)"),
        "duke-bme": ("partial", "https://bme.duke.edu/faculty", "Collected Duke BME faculty profiles and explicit lab websites"),
        "duke-ece": ("partial", "https://ece.duke.edu/faculty", "Collected Duke ECE faculty profiles and explicit lab websites, deduped against BME"),
        "duke-mems": ("partial", "https://mems.duke.edu/faculty", "Collected Duke MEMS faculty profiles and explicit lab websites, deduped against BME/ECE"),
        "duke-cs": ("partial", "https://cs.duke.edu/people/faculty", "Collected Duke CS faculty directory and explicit lab websites"),
    })


if __name__ == "__main__":
    main()
