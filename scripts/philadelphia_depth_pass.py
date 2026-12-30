#!/usr/bin/env python3
"""Depth pass for Philadelphia Batch 2 labs:
1. Visit lab_website homepages (polite via fetch.py) to find People/Members and Join/Positions links.
2. Fetch discovered People/Members pages and dump compact candidate member lines for eye-verification.
"""
import json
import re
import sys
from pathlib import Path
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup

ROOT = Path("/workspace/research-jobs")
sys.path.insert(0, str(ROOT / "scripts"))
from fetch import fetch

SOURCES = [
    "upenn-genetics",
    "upenn-biochemistry-biophysics",
    "upenn-neuroscience",
    "upenn-microbiology",
    "upenn-grasp",
    "udel-bme",
    "udel-cis",
    "temple-bioengineering",
    "jefferson-biochemistry",
    "jefferson-neuroscience",
    "drexel-biomed",
]

PEOPLE_RE = re.compile(r"\b(people|team|members|lab\s*members|group\s*members|personnel|who\s*we\s*are|our\s*team|staff)\b", re.I)
JOIN_RE = re.compile(r"\b(join|join\s*us|openings|positions|opportunities|careers|apply|prospective|hiring|work\s*with\s*us|recruit)\b", re.I)


def same_site(base: str, cand: str) -> bool:
    try:
        bh = urlparse(base).netloc.lower().lstrip("www.")
        ch = urlparse(cand).netloc.lower().lstrip("www.")
        return bh == ch or ch.endswith("." + bh) or bh.endswith("." + ch)
    except Exception:
        return False


def main():
    rosters_to_eye = []
    discovered_people = 0
    discovered_join = 0
    robots_blocked = []

    for sid in SOURCES:
        p = ROOT / "data" / "sources" / f"{sid}.json"
        if not p.exists():
            continue
        data = json.loads(p.read_text())
        changed = False
        for lab in data["labs"]:
            if lab["kind"] != "research-lab":
                continue
            lw = lab.get("lab_website")
            if not lw or not lw.startswith("http"):
                continue
            # Skip institutional profile pages already parsed
            if lw == lab.get("profile_url") and ("jefferson.edu" in lw or "foxchase.org" in lw):
                continue
            if lab.get("members_page_url") and lab.get("join_page_url"):
                continue
            try:
                res = fetch(lw)
            except Exception:
                continue
            if res["status"] == "robots-blocked":
                robots_blocked.append((lab["id"], lw))
                continue
            if res["status"] != 200 or not res.get("html"):
                continue
            soup = BeautifulSoup(res["html"], "html.parser")
            ppl = lab.get("members_page_url")
            jn = lab.get("join_page_url")
            for a in soup.find_all("a", href=True):
                t = re.sub(r"\s+", " ", a.get_text(" ", strip=True))
                h = urljoin(lw, a["href"].strip())
                if not h.startswith("http") or h.startswith(("mailto:", "tel:", "javascript:")):
                    continue
                if not same_site(lw, h):
                    continue
                if not ppl and (PEOPLE_RE.search(t) or re.search(r"/(people|team|members|lab-members|group-members|personnel)/?$", urlparse(h).path, re.I)):
                    if not re.search(r"alumni|former|past", t + " " + h, re.I):
                        ppl = h
                if not jn and (JOIN_RE.search(t) or re.search(r"/(join|join-us|openings|positions|opportunities|prospective)/?$", urlparse(h).path, re.I)):
                    jn = h
            if ppl and ppl != lab.get("members_page_url"):
                lab["members_page_url"] = ppl
                discovered_people += 1
                changed = True
            if jn and jn != lab.get("join_page_url"):
                lab["join_page_url"] = jn
                discovered_join += 1
                changed = True
            if ppl and lab.get("member_count") is None:
                rosters_to_eye.append((sid, lab["id"], lab["pi_name"], ppl))
        if changed:
            p.write_text(json.dumps(data, indent=2) + "\n")

    print(f"Discovered {discovered_people} new people pages, {discovered_join} new join pages, {len(robots_blocked)} robots-blocked")
    if robots_blocked:
        print("Robots-blocked:", robots_blocked[:15])

    # Fetch up to 45 newly discovered people pages for eye-verification
    previews = []
    for sid, lid, pi, ppl in rosters_to_eye[:45]:
        try:
            r = fetch(ppl)
        except Exception:
            continue
        if r["status"] != 200 or not r.get("html"):
            continue
        soup = BeautifulSoup(r["html"], "html.parser")
        main = soup.find("main") or soup.body
        if not main:
            continue
        lines = [re.sub(r"\s+", " ", l.strip()) for l in main.get_text("\n").splitlines() if l.strip()]
        # Truncate at Alumni/Former/Past heading
        curr = []
        stopped = None
        for l in lines:
            if re.match(r"^(alumni|former\s+(members|lab\s+members|students|postdocs|staff)|past\s+(members|students))\b", l, re.I) and len(l) < 60:
                stopped = l
                break
            curr.append(l)
        previews.append({
            "sid": sid,
            "id": lid,
            "pi": pi,
            "url": ppl,
            "stopped": stopped,
            "total_lines": len(curr),
            "sample": curr[:40],
        })
    out_p = ROOT / "cache" / "phila_b2_rosters.json"
    out_p.write_text(json.dumps(previews, indent=2))
    print(f"Saved {len(previews)} roster previews to {out_p}")


if __name__ == "__main__":
    main()
