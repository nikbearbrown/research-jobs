#!/usr/bin/env python3
"""Polite depth crawler for SF Bay Area batch-2 lab websites.
Respects robots.txt, per-host 1.0s rate limit, honest UA.
Finds members_page_url, join_page_url, verified mailto emails, dated openings,
and dumps clean people-page text for eye-verification of current-only rosters.
"""
import concurrent.futures
import json
import re
import ssl
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import urllib.robotparser
from pathlib import Path
from bs4 import BeautifulSoup

ROOT = Path("/workspace/research-jobs")
OUT_FILE = Path("/tmp/sf_batch2_depth_results.json")
USER_AGENT = "research-jobs-bot/0.1 (+https://github.com/nikbearbrown/research-jobs; contact: agents@humanitarians.ai)"
MIN_INTERVAL = 1.0
TIMEOUT = 10

BATCH2_IDS = [
    "stanford-biology",
    "stanford-me",
    "stanford-ee",
    "stanford-chemistry",
    "stanford-med-genetics",
    "berkeley-me",
    "berkeley-bioengineering",
    "berkeley-chemistry",
    "berkeley-mcb",
    "ucsf-bioengineering-therapeutic-sciences",
    "ucsf-cellular-molecular-pharmacology",
    "ucsf-bchsi",
    "gladstone-institutes",
    "cz-biohub-sf",
    "arc-institute",
]

SKIP_HOSTS = {
    "nature.com", "www.nature.com", "science.org", "www.science.org",
    "pubmed.ncbi.nlm.nih.gov", "scholar.google.com", "orcid.org",
    "linkedin.com", "www.linkedin.com", "twitter.com", "x.com",
    "github.com", "youtube.com", "www.youtube.com", "wikipedia.org",
    "en.wikipedia.org", "www.markjosephstudio.com", "markjosephstudio.com",
    "facebook.com", "www.facebook.com", "instagram.com", "www.instagram.com",
}

PEOPLE_TEXT_RE = re.compile(
    r"\b(people|members|lab\s+members|team|our\s+team|group\s+members|the\s+group|researchers|personnel|lab\s+personnel|current\s+members|meet\s+the\s+team|group)\b",
    re.I,
)
PEOPLE_PATH_RE = re.compile(
    r"/(people|members|lab-members|team|our-team|group-members|personnel|researchers|group)(/|$|\.|\?)",
    re.I,
)
JOIN_TEXT_RE = re.compile(
    r"\b(join|join\s+us|join\s+the\s+lab|openings|open\s+positions|positions|opportunities|careers|jobs|hiring|prospective|work\s+with\s+us|apply|recruiting|available\s+positions)\b",
    re.I,
)
JOIN_PATH_RE = re.compile(
    r"/(join|join-us|join-the-lab|openings|positions|open-positions|opportunities|careers|jobs|hiring|prospective|apply|recruiting)(/|$|\.|\?)",
    re.I,
)
EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
DATED_OPENING_RE = re.compile(
    r"(posted|updated|deadline|apply\s+by|review\s+begins|open\s+until|closing\s+date|2025|2026|2027)[^\n]{0,80}(postdoc|phd|student|technician|research\s+associate|scientist|engineer|fellow|position|opening|role)",
    re.I,
)

host_locks_guard = threading.Lock()
host_locks = {}
host_last_req = {}
robots_cache = {}
robots_locks = {}

SSL_CTX = ssl.create_default_context()
SSL_CTX.check_hostname = False
SSL_CTX.verify_mode = ssl.CERT_NONE


def get_host_lock(host):
    with host_locks_guard:
        if host not in host_locks:
            host_locks[host] = threading.Lock()
        return host_locks[host]


def check_robots(url):
    parsed = urllib.parse.urlsplit(url)
    origin = f"{parsed.scheme}://{parsed.netloc}"
    with host_locks_guard:
        if origin in robots_cache:
            rp = robots_cache[origin]
            return True if rp is None else rp.can_fetch(USER_AGENT, url)
        rlock = robots_locks.setdefault(origin, threading.Lock())
    with rlock:
        if origin in robots_cache:
            rp = robots_cache[origin]
            return True if rp is None else rp.can_fetch(USER_AGENT, url)
        rp = urllib.robotparser.RobotFileParser()
        robots_url = f"{origin}/robots.txt"
        try:
            req = urllib.request.Request(robots_url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=5, context=SSL_CTX) as resp:
                body = resp.read(65536).decode("utf-8", errors="replace")
            rp.parse(body.splitlines())
        except Exception:
            rp = None
        robots_cache[origin] = rp
        return True if rp is None else rp.can_fetch(USER_AGENT, url)


def polite_get(url):
    parsed = urllib.parse.urlsplit(url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        return {"status": "bad-url", "url": url}
    host = parsed.netloc.lower()
    if host in SKIP_HOSTS:
        return {"status": "skipped-host", "url": url}
    if not check_robots(url):
        return {"status": "robots-blocked", "url": url}

    lock = get_host_lock(host)
    with lock:
        now = time.monotonic()
        wait = MIN_INTERVAL - (now - host_last_req.get(host, 0))
        if wait > 0:
            time.sleep(wait)
        host_last_req[host] = time.monotonic()

    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "text/html,application/xhtml+xml;q=0.9,*/*;q=0.8",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT, context=SSL_CTX) as resp:
            ctype = resp.headers.get("Content-Type", "")
            if "html" not in ctype.lower() and "text" not in ctype.lower() and ctype:
                return {"status": "non-html", "code": resp.status, "url": resp.geturl()}
            raw = resp.read(500_000)
            html = raw.decode("utf-8", errors="replace")
            final_url = resp.geturl()
            return {"status": "ok", "code": resp.status, "url": final_url, "html": html}
    except urllib.error.HTTPError as e:
        return {"status": f"http-{e.code}", "code": e.code, "url": url}
    except Exception as e:
        return {"status": f"err-{type(e).__name__}", "url": url, "err": str(e)[:120]}


def clean_text(soup):
    for tag in soup(["script", "style", "noscript", "svg", "iframe"]):
        tag.decompose()
    text = soup.get_text("\n", strip=True)
    lines = [re.sub(r"\s+", " ", ln).strip() for ln in text.splitlines()]
    lines = [ln for ln in lines if ln]
    return "\n".join(lines)


def extract_emails(soup):
    emails = []
    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        if href.lower().startswith("mailto:"):
            addr = href[7:].split("?")[0].strip().lower()
            if EMAIL_RE.match(addr) and addr not in emails:
                emails.append(addr)
    return emails


def same_site(base_url, target_url):
    b = urllib.parse.urlsplit(base_url)
    t = urllib.parse.urlsplit(target_url)
    if t.scheme not in ("http", "https"):
        return False
    bh = b.netloc.lower().removeprefix("www.")
    th = t.netloc.lower().removeprefix("www.")
    if bh == th:
        # For shared hosts like sites.google.com or web.stanford.edu, keep same prefix
        if bh in ("sites.google.com", "web.stanford.edu", "med.stanford.edu", "www.cchem.berkeley.edu", "cchem.berkeley.edu", "pharm.ucsf.edu", "radiology.ucsf.edu", "mcb.berkeley.edu"):
            bp = [p for p in b.path.split("/") if p]
            tp = [p for p in t.path.split("/") if p]
            if bp and tp:
                # sites.google.com/site/<name> or /view/<name>
                if bh == "sites.google.com" and len(bp) >= 2 and len(tp) >= 2:
                    return bp[:2] == tp[:2]
                return bp[0] == tp[0]
        return True
    return False


def find_subpages(base_url, soup):
    people_candidates = []
    join_candidates = []
    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        if not href or href.startswith("#") or href.startswith("mailto:") or href.startswith("javascript:"):
            continue
        abs_url = urllib.parse.urljoin(base_url, href).split("#")[0]
        if not same_site(base_url, abs_url):
            continue
        if abs_url.rstrip("/") == base_url.rstrip("/"):
            continue
        txt = re.sub(r"\s+", " ", a.get_text(" ", strip=True))
        path = urllib.parse.urlsplit(abs_url).path
        if re.search(r"\.(pdf|jpg|png|gif|zip|doc|docx|ppt|mp4)$", path, re.I):
            continue

        # Score people link
        pscore = 0
        if PEOPLE_TEXT_RE.search(txt) and len(txt) <= 35:
            pscore += 3
        if PEOPLE_PATH_RE.search(path):
            pscore += 3
        if re.search(r"\b(alumni|former|past)\b", txt + " " + path, re.I):
            pscore -= 5
        if pscore >= 3:
            people_candidates.append((pscore, len(path), abs_url, txt))

        # Score join link
        jscore = 0
        if JOIN_TEXT_RE.search(txt) and len(txt) <= 45:
            jscore += 3
        if JOIN_PATH_RE.search(path):
            jscore += 3
        if re.search(r"\b(donate|giving|newsletter|mailing)\b", txt + " " + path, re.I):
            jscore -= 5
        if jscore >= 3:
            join_candidates.append((jscore, len(path), abs_url, txt))

    people_candidates.sort(key=lambda x: (-x[0], x[1]))
    join_candidates.sort(key=lambda x: (-x[0], x[1]))
    people_url = people_candidates[0][2] if people_candidates else None
    join_url = join_candidates[0][2] if join_candidates else None
    return people_url, join_url


def process_lab(item):
    sid, lab = item
    url = lab.get("lab_website")
    res = {
        "source_id": sid,
        "lab_id": lab["id"],
        "pi_name": lab.get("pi_name"),
        "lab_name": lab.get("lab_name"),
        "lab_website": url,
        "home_status": None,
        "members_page_url": None,
        "join_page_url": None,
        "emails": [],
        "people_text": None,
        "join_text": None,
        "dated_openings_hits": [],
    }
    if not url:
        res["home_status"] = "no-url"
        return res

    home = polite_get(url)
    res["home_status"] = home["status"]
    if home["status"] != "ok":
        return res

    final_home = home["url"]
    soup = BeautifulSoup(home["html"], "lxml")
    emails = extract_emails(soup)
    people_url, join_url = find_subpages(final_home, soup)

    # Check if homepage itself is a people/join page or has inline roster
    home_txt = clean_text(BeautifulSoup(home["html"], "lxml"))

    if people_url:
        p_resp = polite_get(people_url)
        if p_resp["status"] == "ok":
            res["members_page_url"] = p_resp["url"]
            psoup = BeautifulSoup(p_resp["html"], "lxml")
            for em in extract_emails(psoup):
                if em not in emails:
                    emails.append(em)
            ptxt = clean_text(psoup)
            res["people_text"] = ptxt[:8000]
    if join_url:
        j_resp = polite_get(join_url)
        if j_resp["status"] == "ok":
            res["join_page_url"] = j_resp["url"]
            jsoup = BeautifulSoup(j_resp["html"], "lxml")
            for em in extract_emails(jsoup):
                if em not in emails:
                    emails.append(em)
            jtxt = clean_text(jsoup)
            res["join_text"] = jtxt[:4000]
            for m in DATED_OPENING_RE.finditer(jtxt):
                res["dated_openings_hits"].append(m.group(0)[:140])

    # Also check homepage for dated openings if no join page
    if not join_url:
        for m in DATED_OPENING_RE.finditer(home_txt):
            res["dated_openings_hits"].append(m.group(0)[:140])

    res["emails"] = emails[:10]
    return res


def main():
    items = []
    for sid in BATCH2_IDS:
        p = ROOT / "data" / "sources" / f"{sid}.json"
        src = json.loads(p.read_text())
        for lab in src["labs"]:
            if lab.get("kind") == "research-lab" and lab.get("lab_website"):
                items.append((sid, lab))
    print(f"Crawling {len(items)} batch-2 lab websites across {len(BATCH2_IDS)} sources...", flush=True)
    t0 = time.monotonic()
    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=14) as ex:
        for i, r in enumerate(ex.map(process_lab, items), 1):
            results.append(r)
            if i % 50 == 0 or i == len(items):
                ok = sum(1 for x in results if x["home_status"] == "ok")
                ppl = sum(1 for x in results if x["members_page_url"])
                jn = sum(1 for x in results if x["join_page_url"])
                print(f"  [{i}/{len(items)}] {time.monotonic()-t0:.1f}s | ok={ok} people={ppl} join={jn}", flush=True)
    OUT_FILE.write_text(json.dumps(results, indent=2))
    print(f"Saved {len(results)} results to {OUT_FILE}", flush=True)


if __name__ == "__main__":
    main()
