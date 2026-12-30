#!/usr/bin/env python3
"""Audit 20 batch-5 profile-only NYC labs and write a separable enrichment receipt.

This script does not modify source files or generated lab records.
Unknowns stay null. Current member counts stay null when a roster mixes
current and former members.

Run from the repo root:
    python3 scripts/enrich_nyc_batch6_audit.py
"""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent.parent
CHECKED_ON = "2026-12-29"
AUDIT_URLS = ROOT / "data" / "raw" / "new-york" / "batch6-audit-urls.txt"
OUT = ROOT / "data" / "expansion" / "new-york" / "2026-12-29" / "batch6" / "enrichment-receipt.json"
PROFILE_ONLY_NOTE = ROOT / "data" / "expansion" / "new-york" / "2026-12-29" / "batch6" / "profile-only-coverage.json"

BATCH5_MSK_START = "msk-research-labs-"
WEILL_PROFILE_ONLY = [
    "weill-cornell-pathology-giorgio-inghirami",
    "weill-cornell-pathology-steven-josefowicz",
    "weill-cornell-pathology-benjamin-kleaveland",
    "weill-cornell-pathology-massimo-loda",
    "weill-cornell-pathology-luigi-marchionni",
    "weill-cornell-pathology-antonio-marzio",
    "weill-cornell-pathology-jorge-moscat",
    "weill-cornell-pathology-anna-seung-ha-nam",
    "weill-cornell-pathology-timothy-ryan",
]


def load_cache(url: str):
    for meta in (ROOT / "cache").rglob("*.meta.json"):
        try:
            data = json.loads(meta.read_text())
        except (OSError, json.JSONDecodeError):
            continue
        cached = data.get("url") or ""
        final = data.get("final_url") or ""
        if cached.rstrip("/") == url.rstrip("/") or final.rstrip("/") == url.rstrip("/"):
            html_path = Path(str(meta).replace(".meta.json", ".html"))
            if html_path.exists():
                raw = html_path.read_bytes()
                return data, raw.decode("utf-8", errors="replace"), hashlib.sha256(raw).hexdigest()
    return None, None, None


def source_labs():
    labs = []
    for stem in ("msk-research-labs", "weill-cornell-pathology", "columbia-biochemistry"):
        src = json.loads((ROOT / "data" / "sources" / f"{stem}.json").read_text())
        labs.extend(src["labs"])
    return labs


def profile_only_records(labs):
    """Batch-5 profile-only set: MSK pages 9-19 plus Weill labs from Inghirami onward.

    Columbia BMB batch-5 records have lab_website and are excluded.
    """
    msk = json.loads((ROOT / "data" / "sources" / "msk-research-labs.json").read_text())["labs"]
    # Batch 5 appended 102 MSK labs after the earlier 77.
    msk_batch5 = msk[77:]
    weill = json.loads((ROOT / "data" / "sources" / "weill-cornell-pathology.json").read_text())["labs"]
    weill_batch5 = [lab for lab in weill if lab["id"] >= "weill-cornell-pathology-giorgio-inghirami" or lab["pi_name"] in {
        "Giorgio Inghirami", "Steven Josefowicz", "Benjamin Kleaveland", "Massimo Loda",
        "Luigi Marchionni", "Antonio Marzio", "Jorge Moscat", "Anna (Seung Ha) Nam",
        "Pengbo Zhou", "Liron Bar-Peled", "Benjamin Greenbaum", "Lewis Cantley", "John Blenis",
    }]
    # Stable selection: the 13 Weill labs installed in batch 5 are the last 13.
    weill_batch5 = weill[-13:]
    selected = msk_batch5 + weill_batch5
    return selected


def card_is_former(text: str) -> bool:
    if re.search(r"\b(former|alumni|alumnus|alumna)\b", text, re.I):
        return True
    if re.search(r"20\d\d\s*[–-]\s*20\d\d", text) and "PRESENT" not in text.upper():
        return True
    return False


def audit_page(url: str) -> dict:
    meta, html, sha = load_cache(url)
    if not html:
        return {
            "url": url,
            "fetched": False,
            "status": None,
            "sha256": None,
            "official_lab_page": False,
            "members_list_observed": False,
            "member_cards": None,
            "former_or_dated_cards": None,
            "member_count": None,
            "members_page_url": None,
            "join_page_url": None,
            "join_route": None,
            "linked_lab_website": None,
            "excerpt": None,
            "limitation": "Cached page was not found.",
        }
    soup = BeautifulSoup(html, "lxml")
    text = soup.get_text(" ", strip=True)
    cards = soup.select(".lab-member")
    former = sum(1 for card in cards if card_is_former(card.get_text(" ", strip=True)))
    links = []
    for anchor in soup.select("a"):
        href = anchor.get("href") or ""
        label = anchor.get_text(" ", strip=True)
        links.append((label, href))
    linked_site = None
    for label, href in links:
        if "lab website" in label.lower() and href.startswith("http"):
            linked_site = href
            break
        join_url = None
        join_route = None
        for label, href in links:
            low = (label + " " + href).lower()
            lab_join = (
                "join the lab" in low
                or href.endswith("/join.html")
                or ("/career-opportunities" in href and "/labs/" in href)
                or (href.endswith("/open-positions") and "/labs/" in href)
            )
            if lab_join:
                join_url = href if href.startswith("http") else "https://www.mskcc.org" + href
                join_route = (
                    f"Lab page links {label or href}. "
                    "That linked page was not fetched, and no dated vacancy was read."
                )
                break
    if join_route is None and "open positions" in text.lower():
        join_route = "Open Positions section points at the generic MSK Career Center; no lab-specific dated vacancy was read."
        join_url = None
    members_observed = bool(cards) or ("members" in text.lower() and "people" in text.lower() and "mskcc.org" in url)
    limitation = None
    member_count = None
    if cards:
        limitation = (
            f"Page shows {len(cards)} member cards, including {former} cards with former or closed date ranges. "
            "Current member_count stays null."
        )
    elif "weill.cornell.edu" in url:
        limitation = "Official Weill lab page was read. No people or members roster is shown on this page."
        if linked_site:
            limitation += f" The page links lab website {linked_site}, which was not fetched in this audit."
    excerpt = " | ".join(text.split()[:40])[:400]
    return {
        "url": url,
        "fetched": True,
        "status": meta.get("status"),
        "sha256": sha,
        "official_lab_page": True,
        "members_list_observed": members_observed,
        "member_cards": len(cards) if cards else 0,
        "former_or_dated_cards": former if cards else 0,
        "member_count": member_count,
        "members_page_url": url if members_observed else None,
        "join_page_url": join_url,
        "join_route": join_route,
        "linked_lab_website": linked_site,
        "excerpt": excerpt,
        "limitation": limitation,
        "checked_on": CHECKED_ON,
    }


def main() -> int:
    labs = source_labs()
    by_profile = {lab.get("profile_url"): lab for lab in labs}
    selected = profile_only_records(labs)
    coverage = {
        "checked_on": CHECKED_ON,
        "batch5_profile_only_count": len(selected),
        "identity_from_official_lab_directory": len(selected),
        "recorded_lab_website": sum(1 for lab in selected if lab.get("lab_website")),
        "recorded_members_page_url": sum(1 for lab in selected if lab.get("members_page_url")),
        "recorded_member_count": sum(1 for lab in selected if lab.get("member_count") is not None),
        "columbia_bmb_batch5_excluded_because_lab_website_recorded": 5,
        "note": (
            "The 115 batch-5 profile-only records are 102 MSK labs from listing pages 9-19 "
            "and 13 Weill Cornell Pathology labs from Giorgio Inghirami through Pengbo Zhou. "
            "Each has identity from an official lab directory and a profile_url. "
            "None of these 115 records has a recorded lab_website, members_page_url, or member_count. "
            "The 5 Columbia BMB batch-5 records have lab_website and are outside this profile-only set."
        ),
        "ids": [lab["id"] for lab in selected],
    }
    if len(selected) != 115:
        raise SystemExit(f"profile-only count {len(selected)}, expected 115")
    if any(lab.get("lab_website") or lab.get("members_page_url") or lab.get("member_count") is not None for lab in selected):
        raise SystemExit("profile-only set is not actually profile-only")

    urls = [line.strip() for line in AUDIT_URLS.read_text().splitlines() if line.strip()]
    if len(urls) != 20:
        raise SystemExit(f"audit URL count {len(urls)}, expected 20")

    records = []
    for url in urls:
        matches = [item for item in labs if item.get("profile_url") == url]
        lab = matches[0] if matches else None
        page = audit_page(url)
        before = None
        if lab:
            before = {
                "id": lab["id"],
                "pi_name": lab.get("pi_name"),
                "lab_website": lab.get("lab_website"),
                "member_count": lab.get("member_count"),
                "members_page_url": lab.get("members_page_url"),
                "join_page_url": lab.get("join_page_url"),
                "join_notes": lab.get("join_notes"),
                "profile_url": lab.get("profile_url"),
            }
        proposed = {
            "lab_website": page.get("linked_lab_website"),
            "member_count": None,
            "members_page_url": page.get("members_page_url"),
            "join_page_url": page.get("join_page_url"),
            "join_route": page.get("join_route"),
        }
        conflict = False
        hold_reason = None
        if before and before.get("lab_website") and proposed["lab_website"] and before["lab_website"] != proposed["lab_website"]:
            conflict = True
            hold_reason = "Existing lab_website differs from the linked site observed in this audit."
        records.append({
            "audit_url": url,
            "matched_existing_id": None if not lab else lab["id"],
            "matched_existing_ids": [item["id"] for item in matches],
            "shared_profile_url": len(matches) > 1,
            "before": before,
            "observed": page,
            "proposed_enrichment_not_applied": proposed,
            "applied_to_source_record": False,
            "conflict_held": conflict,
            "hold_reason": hold_reason,
        })

    receipt = {
        "checked_on": CHECKED_ON,
        "purpose": "Separable provenance enrichment for 20 batch-5 profile-only records. Existing source records were not modified.",
        "baseline_generated_records_unchanged": True,
        "audited": len(records),
        "official_lab_pages_read": sum(1 for row in records if row["observed"]["official_lab_page"]),
        "members_list_observed": sum(1 for row in records if row["observed"]["members_list_observed"]),
        "current_member_counts_recorded": 0,
        "lab_specific_join_routes_observed": sum(1 for row in records if row["observed"]["join_page_url"]),
        "linked_lab_websites_observed_not_fetched": sum(1 for row in records if row["observed"]["linked_lab_website"]),
        "conflicts_held": sum(1 for row in records if row["conflict_held"]),
        "records": records,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(receipt, indent=2, ensure_ascii=False) + "\n")
    PROFILE_ONLY_NOTE.write_text(json.dumps(coverage, indent=2, ensure_ascii=False) + "\n")
    print(f"profile-only records: {len(selected)}")
    print(f"audited: {len(records)}")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
