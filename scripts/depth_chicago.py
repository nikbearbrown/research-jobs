#!/usr/bin/env python3
"""Chicago depth pass: discover people/join pages and dump candidate current-only rosters for eye verification."""
import json, re, sys, threading, urllib.parse
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from urllib.parse import urljoin
from bs4 import BeautifulSoup

ROOT = Path("/workspace/research-jobs")
sys.path.insert(0, str(ROOT / "scripts"))
from fetch import fetch

SOURCES_DIR = ROOT / "data" / "sources"
CHI_SOURCES = [
    "uchicago-cs", "uchicago-pme", "uchicago-physics", "uchicago-statistics",
    "northwestern-cs", "northwestern-bme", "northwestern-ece", "northwestern-me",
    "northwestern-mse", "northwestern-chbe", "northwestern-physics",
    "northwestern-molecular-biosciences", "northwestern-neurobiology",
    "northwestern-feinberg-micro-imm",
    "uic-cs", "uic-bme", "uic-ece", "uic-biology", "uic-chemistry", "uic-physics",
    "ttic", "shirley-ryan-abilitylab",
]

_locks = {}
_lm = threading.Lock()
def sfetch(url):
    h = urllib.parse.urlsplit(url).netloc.lower()
    with _lm:
        lk = _locks.setdefault(h, threading.Lock())
    with lk:
        try:
            return fetch(url)
        except Exception as e:
            return {"status": f"err:{e}", "html": "", "text": ""}

PEOPLE_RE = re.compile(r"\b(people|team|members|group\s+members|lab\s+members|personnel|current\s+members|researchers|our\s+team|our\s+group)\b", re.I)
JOIN_RE = re.compile(r"\b(join|join\s+us|openings|open\s+positions|positions|opportunities|careers|prospective|recruiting|work\s+with\s+us|hiring)\b", re.I)
BAD_HREF = re.compile(r"(mailto:|javascript:|tel:|\.pdf$|twitter\.com|x\.com|linkedin\.com|github\.com|scholar\.google|youtube\.com|facebook\.com|instagram\.com)", re.I)

def same_site(base, target):
    b = urllib.parse.urlsplit(base).netloc.lower().replace("www.", "")
    t = urllib.parse.urlsplit(target).netloc.lower().replace("www.", "")
    if not t: return False
    return b == t or t.endswith("." + b) or b.endswith("." + t)

def discover_lab(item):
    sid, idx, lab = item
    url = lab.get("lab_website")
    if not url or not url.startswith("http"):
        return sid, idx, None, None, None
    res = sfetch(url)
    st = res.get("status")
    if st in ("robots-blocked", 403, 401):
        return sid, idx, None, None, f"blocked:{st}"
    html = res.get("html") or ""
    if st != 200 or len(html) < 200:
        return sid, idx, None, None, f"status:{st}"
    soup = BeautifulSoup(html, "html.parser")
    ppl_url = lab.get("members_page_url")
    join_url = lab.get("join_page_url")
    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        if not href or href.startswith("#") or BAD_HREF.search(href):
            continue
        absu = urljoin(url, href)
        if not same_site(url, absu):
            continue
        txt = a.get_text(" ", strip=True)
        path = urllib.parse.urlsplit(absu).path.lower()
        if not ppl_url and (PEOPLE_RE.search(txt) or re.search(r"/(people|team|members|group|personnel)/?$", path)):
            if "alumni" not in path and "alumni" not in txt.lower():
                ppl_url = absu
        if not join_url and (JOIN_RE.search(txt) or re.search(r"/(join|openings|positions|opportunities|careers|prospective)/?$", path)):
            join_url = absu
    # Check if homepage itself has an openings/join section
    if not join_url:
        body_txt = soup.get_text(" ", strip=True)
        if re.search(r"(we are (currently )?(recruiting|hiring|looking for|seeking)|prospective (students|phd|postdocs|graduate)|open positions|join (the|our) lab)", body_txt, re.I):
            join_url = url
    return sid, idx, ppl_url, join_url, "ok"

def main():
    data = {}
    items = []
    for sid in CHI_SOURCES:
        p = SOURCES_DIR / f"{sid}.json"
        if not p.exists(): continue
        d = json.loads(p.read_text(encoding="utf-8"))
        data[sid] = d
        for idx, lab in enumerate(d["labs"]):
            if lab["kind"] == "research-lab" and lab.get("lab_website"):
                items.append((sid, idx, lab))

    print(f"Discovering people/join pages for {len(items)} Chicago research labs...", flush=True)
    blocked = []
    ppl_found = 0
    join_found = 0
    with ThreadPoolExecutor(max_workers=12) as ex:
        futs = [ex.submit(discover_lab, it) for it in items]
        for f in as_completed(futs):
            sid, idx, ppl_url, join_url, status = f.result()
            lab = data[sid]["labs"][idx]
            if status and status.startswith("blocked:"):
                blocked.append((sid, lab["lab_name"], lab["lab_website"], status))
                note = f"Lab site {status} ({lab['lab_website']}); recorded and not bypassed."
                lab["notes"] = (lab["notes"] + " " + note).strip() if lab.get("notes") else note
            if ppl_url and not lab.get("members_page_url"):
                lab["members_page_url"] = ppl_url
                ppl_found += 1
            if join_url and not lab.get("join_page_url"):
                lab["join_page_url"] = join_url
                join_found += 1

    # Save discovered people/join URLs immediately
    for sid, d in data.items():
        (SOURCES_DIR / f"{sid}.json").write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(f"Discovery done: +{ppl_found} people pages, +{join_found} join pages, {len(blocked)} blocked lab sites", flush=True)
    if blocked:
        print("Blocked lab sites:")
        for b in blocked[:20]:
            print(" ", b)

if __name__ == "__main__":
    main()
