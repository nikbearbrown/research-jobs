#!/usr/bin/env python3
"""Shared helpers for Los Angeles region source builders.

All extraction operates strictly on cached official pages fetched via
scripts/fetch.py. Unknown fields stay None (null in JSON); nothing is guessed.
"""
import csv
import hashlib
import json
import re
import urllib.parse
from pathlib import Path
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent.parent
CACHE_DIR = ROOT / "cache"
TARGETS_CSV = ROOT / "data" / "targets.csv"

EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
PHONE_RE = re.compile(r"\b(?:\+?1[-.\s]?)?\(?\d{3}\)?[-.\s]\d{3}[-.\s]\d{4}\b")
PEOPLE_LINK_RE = re.compile(r"\b(people|team|members|group|lab members|personnel|faculty|researchers|staff)\b", re.I)
JOIN_LINK_RE = re.compile(r"\b(join|openings|positions|careers|opportunities|prospective|hiring|recruiting|work with us)\b", re.I)
ALUMNI_HEADING_RE = re.compile(r"\b(alumni|former|past|graduated|previous|emerit)\b", re.I)


def slugify(text: str) -> str:
    s = text.lower().strip()
    s = re.sub(r"[^a-z0-9]+", "-", s)
    return s.strip("-")


from fetch import _cache_paths as _fetch_cache_paths

def cache_paths(url: str):
    """Use scripts/fetch.py's exact _cache_paths helper (returns html_path, meta_path)."""
    html_p, _meta = _fetch_cache_paths(url)
    return html_p, html_p


def load_cached_soup(url: str):
    html_p, _ = cache_paths(url)
    if not html_p.exists():
        return None
    return BeautifulSoup(html_p.read_text(errors="ignore"), "lxml")


def decode_cfemail(hex_str: str) -> str | None:
    try:
        r = int(hex_str[:2], 16)
        return "".join(chr(int(hex_str[i:i+2], 16) ^ r) for i in range(2, len(hex_str), 2))
    except Exception:
        return None


def extract_emails(soup: BeautifulSoup, domain_hint: str | None = None) -> list[str]:
    if soup is None:
        return []
    found = []
    # Cloudflare-obfuscated emails rendered visibly in browsers
    for el in soup.select("[data-cfemail]"):
        dec = decode_cfemail(el.get("data-cfemail", ""))
        if dec and EMAIL_RE.fullmatch(dec):
            found.append(dec.lower())
    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        if href.lower().startswith("mailto:"):
            addr = href[7:].split("?")[0].strip().lower()
            if EMAIL_RE.fullmatch(addr):
                found.append(addr)
    txt = soup.get_text(" ", strip=True)
    for m in EMAIL_RE.findall(txt):
        found.append(m.lower())
    # Also handle explicitly obfuscated emails like "user [at] cs [dot] ucla [dot] edu"
    for m in re.finditer(r"\b([A-Za-z0-9._%+-]+)\s*(?:\[at\]|\(at\)|\sat\s)\s*([A-Za-z0-9.-]+(?:\s*(?:\[dot\]|\(dot\)|\.)\s*[A-Za-z0-9-]+)*\s*(?:\[dot\]|\(dot\)|\.)\s*(?:edu|org|com|gov|net|io|ai))\b", txt, re.I):
        dom = re.sub(r"\s*(?:\[dot\]|\(dot\))\s*", ".", m.group(2)).replace(" ", "")
        cand = f"{m.group(1)}@{dom}".lower()
        if EMAIL_RE.fullmatch(cand):
            found.append(cand)
    # Deduplicate preserving order, drop obvious junk/placeholder addresses
    seen = set()
    clean = []
    for e in found:
        if e in seen:
            continue
        if any(bad in e for bad in ("example.com", "sentry.io", "wixpress", "yourdomain", "email@")):
            continue
        seen.add(e)
        clean.append(e)
    if domain_hint:
        clean.sort(key=lambda x: (0 if domain_hint in x else 1))
    return clean


def find_subpages(soup: BeautifulSoup, base_url: str):
    """Find best internal people_url and join_url from a cached homepage soup."""
    if soup is None:
        return None, None
    base_host = urllib.parse.urlparse(base_url).netloc.lower()
    people_u = None
    join_u = None
    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        if not href or href.startswith("#") or href.startswith("mailto:") or href.startswith("javascript:"):
            continue
        absu = urllib.parse.urljoin(base_url, href).split("#")[0]
        if urllib.parse.urlparse(absu).netloc.lower() != base_host:
            continue
        if absu.rstrip("/") == base_url.rstrip("/"):
            continue
        lbl = a.get_text(" ", strip=True)
        path_l = urllib.parse.urlparse(absu).path.lower()
        if not people_u and (PEOPLE_LINK_RE.search(lbl) or re.search(r"/(people|team|members|group|personnel|lab-members)(/|$|\.html)", path_l)):
            if not re.search(r"alumni|publication|paper|course|books-by", path_l) and not re.search(r"(bbe|cms|ee|galcit)\.caltech\.edu/people/?$", absu.lower()):
                people_u = absu
        if not join_u and (JOIN_LINK_RE.search(lbl) or re.search(r"/(join|openings|positions|careers|opportunities|prospective|hiring|apply)(/|$|\.html)", path_l)):
            join_u = absu
    return people_u, join_u


def extract_join_notes(soup: BeautifulSoup) -> tuple[str | None, bool | None]:
    """Extract concise verified join instructions and accepting_grad_students boolean if explicitly stated."""
    if soup is None:
        return None, None
    main = soup.find("main") or soup.find("article") or soup.body or soup
    paragraphs = []
    for el in main.find_all(["p", "li"]):
        t = re.sub(r"\s+", " ", el.get_text(" ", strip=True))
        if len(t) < 25 or len(t) > 600:
            continue
        if re.search(r"\b(looking for|recruiting|seeking|openings?|positions?|prospective|interested in joining|phd|postdoc|undergrad|apply|send (?:your|an)|contact|email)\b", t, re.I):
            paragraphs.append(t)
    if not paragraphs:
        return None, None
    joined = " ".join(paragraphs[:3])
    if len(joined) > 420:
        joined = joined[:417].rstrip() + "..."
    accepting = None
    low = joined.lower()
    if re.search(r"(looking for|recruiting|seeking|accepting|openings? for).{0,60}(phd|doctoral|graduate|grad student)", low):
        accepting = True
    elif re.search(r"(not accepting|no openings|not recruiting).{0,40}(phd|graduate|grad student)", low):
        accepting = False
    return joined, accepting


def extract_summary(soup: BeautifulSoup, fallback: str | None = None) -> str | None:
    if soup is None:
        return fallback
    meta = soup.find("meta", attrs={"name": "description"})
    if meta and meta.get("content") and len(meta["content"].strip()) > 35:
        s = re.sub(r"\s+", " ", meta["content"].strip())
        return s[:300]
    main = soup.find("main") or soup.find("article") or soup.body or soup
    for p in main.find_all("p"):
        t = re.sub(r"\s+", " ", p.get_text(" ", strip=True))
        if len(t) >= 55 and not re.search(r"cookie|javascript|skip to|copyright|all rights reserved", t, re.I):
            # Take first 1-2 sentences up to 280 chars
            if len(t) > 280:
                cut = t[:280].rsplit(".", 1)[0]
                t = (cut + ".") if len(cut) > 60 else (t[:277] + "...")
            return t
    return fallback


def update_target_status(target_id: str, new_status: str, note_append: str | None = None):
    with open(TARGETS_CSV, newline="", encoding="utf-8") as fh:
        rows = list(csv.reader(fh))
    header = rows[0]
    status_idx = header.index("status")
    notes_idx = header.index("notes")
    for r in rows[1:]:
        if r and r[0] == target_id:
            r[status_idx] = new_status
            if note_append and note_append not in r[notes_idx]:
                r[notes_idx] = (r[notes_idx] + "; " + note_append).strip("; ")
            break
    with open(TARGETS_CSV, "w", newline="", encoding="utf-8") as fh:
        csv.writer(fh, lineterminator="\n").writerows(rows)
