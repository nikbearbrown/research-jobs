#!/usr/bin/env python3
"""Atlanta Depth Pass Step 1: Discover people_url, join_url, and dump candidate roster pages for eye-verification."""
import json, re, sys, threading, urllib.parse
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from urllib.parse import urljoin
from bs4 import BeautifulSoup

ROOT = Path("/workspace/research-jobs")
sys.path.insert(0, str(ROOT / "scripts"))
from fetch import fetch

SOURCES_DIR = ROOT / "data" / "sources"
ROSTER_DIR = Path("/tmp/atlanta_rosters")
ROSTER_DIR.mkdir(parents=True, exist_ok=True)

ATL_PREFIXES = ("gatech-", "emory-", "gsu-", "kennesaw-")

_locks = {}
_lm = threading.Lock()
def safe_fetch(url):
    h = urllib.parse.urlsplit(url).netloc.lower()
    if h.endswith(".gatech.edu") or h == "gatech.edu":
        h = "gatech.edu"
    elif h.endswith(".emory.edu") or h == "emory.edu":
        h = "emory.edu"
    with _lm:
        lk = _locks.setdefault(h, threading.Lock())
    with lk:
        try:
            return fetch(url)
        except Exception as e:
            return {"status": f"err:{e}", "html": "", "text": ""}

PEOPLE_RE = re.compile(r"\b(people|members|team|group\s*members|lab\s*members|current\s*members|researchers|students|personnel|who\s*we\s*are)\b", re.I)
JOIN_RE = re.compile(r"\b(join|join\s*us|openings|positions|opportunities|prospective|hiring|apply|careers|work\s*with\s*us|recruiting)\b", re.I)
SKIP_HREF_RE = re.compile(r"(mailto:|tel:|javascript:|\.pdf$|facebook|twitter|linkedin|github|scholar\.google|youtube|instagram)", re.I)

# Collect all Atlanta research-labs that have a dedicated lab website (not just a dept profile page)
tasks = []
for f in sorted(SOURCES_DIR.glob("*.json")):
    if not f.stem.startswith(ATL_PREFIXES):
        continue
    src = json.loads(f.read_text())
    for idx, lab in enumerate(src["labs"]):
        if lab.get("kind") != "research-lab":
            continue
        u = lab.get("url") or ""
        if not u.startswith(("http://", "https://")):
            continue
        # Skip plain department profile pages (unlikely to have lab people/join nav)
        if re.search(r"gatech\.edu/(people|faculty|directory|bio|user|users)/|emory\.edu/people/bios|gsu\.edu/profile/", u, re.I):
            continue
        tasks.append((f.stem, idx, lab["id"], lab["name"], lab.get("pi"), u))

print(f"Checking {len(tasks)} Atlanta dedicated lab websites...", flush=True)

blocked_hosts = []

def check_lab(item):
    sid, idx, lid, name, pi, u = item
    r = safe_fetch(u)
    st = str(r.get("status", ""))
    html = r.get("html") or ""
    if "robots" in st.lower() or st in ("403", "429"):
        return (sid, idx, lid, None, None, st, None)
    if not html or len(html) < 200:
        return (sid, idx, lid, None, None, st, None)

    final_u = r.get("url") or u
    base_host = urllib.parse.urlsplit(final_u).netloc.lower()
    soup = BeautifulSoup(html, "html.parser")

    people_url = None
    join_url = None

    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        if not href or SKIP_HREF_RE.search(href):
            continue
        full = urljoin(final_u, href).split("#")[0]
        parsed = urllib.parse.urlsplit(full)
        if parsed.netloc.lower() != base_host:
            continue
        txt = re.sub(r"\s+", " ", a.get_text(" ", strip=True))
        comb = txt + " " + parsed.path
        if not people_url and PEOPLE_RE.search(comb) and len(txt) < 40:
            people_url = full
        if not join_url and JOIN_RE.search(comb) and len(txt) < 50:
            join_url = full

    # Fetch people page (or use homepage if it has member sections) and save compact text for eye-verification
    roster_text = None
    target_p = people_url or final_u
    if people_url and people_url.rstrip("/") != final_u.rstrip("/"):
        rp = safe_fetch(people_url)
        phtml = rp.get("html") or ""
    else:
        phtml = html

    if phtml:
        ps = BeautifulSoup(phtml, "html.parser")
        for t in ps.find_all(["script", "style", "noscript", "footer"]):
            t.decompose()
        pmain = ps.find("main") or ps.find("article") or ps
        lines = [re.sub(r"\s+", " ", ln).strip() for ln in pmain.get_text("\n").splitlines()]
        lines = [ln for ln in lines if ln and len(ln) < 160]
        if len(lines) >= 3:
            roster_text = "\n".join(lines[:140])

    return (sid, idx, lid, people_url, join_url, st, roster_text)

found_people = 0
found_join = 0
blocked = 0
updates = {}  # sid -> list of (idx, people_url, join_url)
roster_index = []

with ThreadPoolExecutor(max_workers=8) as ex:
    futs = {ex.submit(check_lab, t): t for t in tasks}
    for fut in as_completed(futs):
        sid, idx, lid, purl, jurl, st, rtext = fut.result()
        if "robots" in st.lower() or st in ("403", "429"):
            blocked += 1
            blocked_hosts.append((lid, st))
            continue
        if purl: found_people += 1
        if jurl: found_join += 1
        if purl or jurl:
            updates.setdefault(sid, []).append((idx, purl, jurl))
        if rtext and purl:
            (ROSTER_DIR / f"{lid}.txt").write_text(f"LAB_ID: {lid}\nPEOPLE_URL: {purl}\n---\n{rtext}\n")
            roster_index.append(lid)

# Apply discovered people_url and join_url to source JSONs
for sid, items in updates.items():
    p = SOURCES_DIR / f"{sid}.json"
    src = json.loads(p.read_text())
    for idx, purl, jurl in items:
        if purl: src["labs"][idx]["people_url"] = purl
        if jurl: src["labs"][idx]["join_url"] = jurl
    p.write_text(json.dumps(src, indent=2, ensure_ascii=False) + "\n")

print(f"DONE: checked={len(tasks)} | people_url={found_people} | join_url={found_join} | blocked={blocked} | saved_rosters={len(roster_index)}")
if blocked_hosts:
    print("Blocked sample:", blocked_hosts[:15])
