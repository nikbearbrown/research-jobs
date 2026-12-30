#!/usr/bin/env python3
"""Build Philadelphia Batch 2C:
- fox-chase-cancer (A-Z scientist directory -> profiles with explicit Lab Staff / Lab website)
- udel-cbe (Chemical & Biomolecular Engineering faculty + profile/group links)
- wistar-institute (Scientific Faculty directory)
- swarthmore-cs (CS faculty directory)
"""
import csv
import json
import re
import string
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
PHILA_PREFS = ("upenn-", "drexel-", "temple-", "jefferson-", "udel-", "chop", "wistar", "fox-chase", "monell", "lankenau", "villanova", "swarthmore", "usda-errc", "fpri")


def slugify(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return re.sub(r"-+", "-", s)


def clean_name(name: str) -> str:
    n = re.sub(r"\s+", " ", name).strip()
    n = re.sub(r",\s*(Ph\.?D\.?|M\.?D\.?|D\.?Phil\.?|V\.?M\.?D\.?|M\.?P\.?H\.?|M\.?S\.?|BPharm|Sc\.?D\.?|F\.?A\.?C\.?S\.?|D\.?O\.?|D\.?V\.?M\.?).*$", "", n, flags=re.I).strip()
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


def load_existing_pis(exclude_ids=()):
    seen = {}
    for p in sorted(SOURCES_DIR.glob("*.json")):
        if p.stem in exclude_ids or not p.stem.startswith(PHILA_PREFS):
            continue
        data = json.loads(p.read_text())
        for lab in data.get("labs", []):
            pi = lab.get("pi_name")
            if pi:
                seen[norm_pi(pi)] = (p.stem, lab.get("id"), lab.get("kind"))
    return seen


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


def make_record(source_id, pi_name, title, email, phone, lab_url, lab_name, summary, profile_url, members_url=None, notes=None):
    kind = "research-lab" if (lab_url or lab_name) else "faculty-no-lab"
    lid = f"{source_id}-{slugify(pi_name)}"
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
        "join_page_url": None,
        "join_notes": None,
        "research_summary": summary,
        "profile_url": profile_url,
        "notes": notes,
    }


def build_fox_chase(seen_pis):
    sci_links = []
    seen_h = set()
    for ch in string.ascii_lowercase:
        u = f"https://www.foxchase.org/find-scientist?letter={ch}"
        res = fetch(u)
        if res["status"] != 200 or not res.get("html"):
            continue
        soup = BeautifulSoup(res["html"], "html.parser")
        main = soup.find("main") or soup.body
        for a in main.find_all("a", href=True):
            h = a["href"].strip()
            t = re.sub(r"\s+", " ", a.get_text(" ", strip=True))
            if t and h.startswith("/") and len(h.split("/")) == 2 and h not in seen_h:
                if any(x in h for x in ("find-", "about", "research", "clinical", "patients", "giving", "news", "careers", "contact", "events", "locations")):
                    continue
                if len(t.split()) >= 2:
                    seen_h.add(h)
                    sci_links.append((t, "https://www.foxchase.org" + h))
    print(f"Fox Chase A-Z discovered {len(sci_links)} scientists")

    # Prioritize PhD / MD-PhD researchers (most likely to run wet/computational labs)
    records = []
    local_seen = set()
    fetched = 0
    for raw_t, pu in sci_links:
        nm = clean_name(raw_t)
        np = norm_pi(nm)
        if not nm or np in local_seen or np in seen_pis:
            continue
        # Only fetch profile pages for PhD / DPhil / ScD scientists (skip pure clinical MDs unless <= 120 total)
        if len(sci_links) > 100 and not re.search(r"Ph\.?D|D\.?Phil|Sc\.?D", raw_t, re.I):
            continue
        fetched += 1
        pr = fetch(pu)
        if pr["status"] != 200 or not pr.get("html"):
            continue
        psoup = BeautifulSoup(pr["html"], "html.parser")
        pmain = psoup.find("main") or psoup.body
        ptxt = pmain.get_text("\n")
        has_lab_staff = "Lab Staff" in ptxt
        m_phone = re.search(r"Lab Phone:\s*(\d{3}[\s.-]\d{3}[\s.-]\d{4})", ptxt)
        phone = m_phone.group(1) if m_phone else None
        # Check for external lab website
        lab_web = None
        for a in pmain.find_all("a", href=True):
            at = a.get_text(" ", strip=True).lower()
            ah = a["href"].strip()
            if ah.startswith("http") and "foxchase.org" not in ah and re.search(r"lab|group|website", at):
                if not any(b in ah.lower() for b in ("pubmed", "orcid", "scholar", "twitter", "linkedin", "facebook", "youtube", "temple.edu")):
                    lab_web = ah
                    break
        title = None
        for l in [x.strip() for x in ptxt.splitlines() if x.strip()][:35]:
            if re.search(r"\b(Professor|Chair|Director|Investigator|Member)\b", l) and len(l) < 120 and "participates in" not in l.lower():
                title = l
                break
        summary = None
        for p in pmain.find_all("p"):
            pt = re.sub(r"\s+", " ", p.get_text(" ", strip=True))
            if len(pt) >= 80 and not re.search(r"cookie|copyright|fox chase|participates in|appointment", pt, re.I):
                summary = pt[:400]
                break

        local_seen.add(np)
        if has_lab_staff or lab_web or phone:
            last = nm.split()[-1]
            lab_name = f"{last} Lab"
            rec = make_record(
                "fox-chase-cancer",
                nm,
                title or "Research Faculty, Fox Chase Cancer Center",
                None,  # Fox Chase obfuscates emails via Cloudflare email-protection
                phone,
                lab_web or pu,
                lab_name,
                summary,
                pu,
                members_url=pu if has_lab_staff else None,
                notes="Fox Chase scientist profile with explicit Lab Staff/Lab Phone; email protected by Cloudflare email obfuscation",
            )
        else:
            rec = make_record(
                "fox-chase-cancer",
                nm,
                title or "Research Faculty, Fox Chase Cancer Center",
                None,
                None,
                None,
                None,
                summary,
                pu,
                notes="Fox Chase scientist profile does not list Lab Staff or a lab website",
            )
        records.append(rec)
        seen_pis[np] = ("fox-chase-cancer", rec["id"], rec["kind"])
    write_source("fox-chase-cancer", "Fox Chase Cancer Center", "Research Faculty", "Philadelphia, PA", ["https://www.foxchase.org/find-scientist"], records)


def build_udel_cbe(seen_pis):
    url = "https://cbe.udel.edu/people/faculty/"
    soup = BeautifulSoup(fetch(url)["html"], "html.parser")
    main = soup.find("main") or soup.body
    lines = [l.strip() for l in main.get_text("\n").splitlines() if l.strip()]
    # Find emails and look 1-3 lines above for name + title
    records = []
    local_seen = set()
    for i, l in enumerate(lines):
        em = clean_email(l)
        if not em or not em.endswith("udel.edu") or em.startswith(("cbe", "info", "engr")):
            continue
        # Search back up to 3 lines for a name
        nm = None
        title = None
        for back in range(1, 4):
            if i - back < 0:
                break
            cand = lines[i - back]
            if re.search(r"Professor|Chair|Lecturer|Instructor|Director", cand, re.I):
                title = cand
            elif len(cand.split()) >= 2 and len(cand) < 55 and not "@" in cand and not re.search(r"Phone|Office|Hall|Lab|Faculty", cand):
                nm = clean_name(cand)
                break
        if not nm:
            continue
        np = norm_pi(nm)
        if np in local_seen or np in seen_pis:
            continue
        local_seen.add(np)
        rec = make_record("udel-cbe", nm, title or "Faculty, Chemical & Biomolecular Engineering", em, None, None, None, None, url, "UD CBE faculty directory lists name, title, and email without lab URLs")
        records.append(rec)
        seen_pis[np] = ("udel-cbe", rec["id"], "faculty-no-lab")
    write_source("udel-cbe", "University of Delaware", "Department of Chemical and Biomolecular Engineering", "Newark, DE", [url], records)


def build_wistar(seen_pis):
    url = "https://www.wistar.org/about-wistar/who-we-are/scientific-faculty/"
    soup = BeautifulSoup(fetch(url)["html"], "html.parser")
    lines = [l.strip() for l in soup.get_text("\n").splitlines() if l.strip()]
    records = []
    local_seen = set()
    in_fac = False
    for i, l in enumerate(lines):
        if l in ("Professors", "Associate Professors", "Assistant Professors"):
            in_fac = True
            continue
        if in_fac and l in ("Emeritus Professors", "Adjunct Faculty", "Wistar Leadership", "Contact Us"):
            break
        if not in_fac:
            continue
        if re.search(r",\s*(Ph\.?D\.?|M\.?D\.?|D\.?V\.?M\.?|D\.?Phil\.?)", l) and len(l) < 75 and not re.search(r"Professor|Director|Dean|Program|Center|Facility", l):
            nm = clean_name(l)
            np = norm_pi(nm)
            if not nm or len(nm.split()) < 2 or np in local_seen or np in seen_pis:
                continue
            local_seen.add(np)
            title = lines[i + 1] if i + 1 < len(lines) else "Scientific Faculty, The Wistar Institute"
            rec = make_record("wistar-institute", nm, title[:120], None, None, None, None, None, url, "Listed on Wistar Scientific Faculty directory; page does not link individual lab websites")
            records.append(rec)
            seen_pis[np] = ("wistar-institute", rec["id"], "faculty-no-lab")
    write_source("wistar-institute", "The Wistar Institute", "Scientific Faculty", "Philadelphia, PA", [url], records)


def build_swarthmore(seen_pis):
    url = "https://www.swarthmore.edu/computer-science/faculty-staff"
    soup = BeautifulSoup(fetch(url)["html"], "html.parser")
    main = soup.find("main") or soup.body
    lines = [l.strip() for l in main.get_text("\n").splitlines() if l.strip()]
    records = []
    local_seen = set()
    for a in main.find_all("a", href=re.compile(r"^mailto:")):
        em = clean_email(a["href"])
        if not em or "swarthmore.edu" not in em or any(x in em.split("@")[0] for x in ("cs", "info", "admin", "office")):
            continue
        # find nearest preceding name text
        blk = a.find_parent(["div", "li", "tr", "article", "section"])
        if not blk:
            continue
        txt = [x.strip() for x in blk.get_text("\n").splitlines() if x.strip()]
        nm = None
        for t in txt[:5]:
            if len(t.split()) >= 2 and len(t) < 50 and "@" not in t and not re.search(r"Professor|Chair|Phone|Office|Website|Profile|Science|Hall", t, re.I):
                nm = clean_name(t)
                break
        if not nm:
            continue
        np = norm_pi(nm)
        if np in local_seen or np in seen_pis:
            continue
        local_seen.add(np)
        rec = make_record("swarthmore-cs", nm, "Faculty, Computer Science", em, None, None, None, None, url, "Swarthmore CS directory lists faculty profiles/personal pages without named research labs")
        records.append(rec)
        seen_pis[np] = ("swarthmore-cs", rec["id"], "faculty-no-lab")
    write_source("swarthmore-cs", "Swarthmore College", "Department of Computer Science", "Swarthmore, PA", [url], records)


def update_targets(statuses):
    rows = []
    with open(TARGETS_CSV, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        fieldnames = reader.fieldnames
        for r in reader:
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
    my_ids = ("fox-chase-cancer", "udel-cbe", "wistar-institute", "swarthmore-cs")
    seen_pis = load_existing_pis(exclude_ids=my_ids)
    build_fox_chase(seen_pis)
    build_udel_cbe(seen_pis)
    build_wistar(seen_pis)
    build_swarthmore(seen_pis)
    update_targets({
        "fox-chase-cancer": ("partial", "https://www.foxchase.org/find-scientist", "Collected Fox Chase Cancer Center PhD/MD-PhD scientists with explicit Lab Staff/Lab Phone"),
        "udel-cbe": ("partial", "https://cbe.udel.edu/people/faculty/", "Collected UD CBE faculty directory"),
        "wistar-institute": ("partial", "https://www.wistar.org/about-wistar/who-we-are/scientific-faculty/", "Collected Wistar Scientific Faculty directory (no individual lab URLs on listing)"),
        "swarthmore-cs": ("partial", "https://www.swarthmore.edu/computer-science/faculty-staff", "Collected Swarthmore CS faculty directory"),
    })


if __name__ == "__main__":
    main()
