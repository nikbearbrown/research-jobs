#!/usr/bin/env python3
"""Install reviewed New York batch-4 lab records from cached official pages.

Facts are read from pages cached by scripts/fetch.py on 2026-12-29.
Unknown fields stay null. Prior lab records are not rewritten.

Run from the repo root:
    python3 scripts/install_nyc_batch4.py
"""
from __future__ import annotations

import csv
import json
import re
import unicodedata
from pathlib import Path
from urllib.parse import urljoin

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent.parent
CHECKED_ON = "2026-12-29"
ROCK_LISTING = "https://www.rockefeller.edu/our-scientists/heads-of-laboratories/"
MSK_LISTING = "https://www.mskcc.org/research-areas/labs"
LOCATION = "The Rockefeller University, 1230 York Avenue, New York, NY 10065"

PRIOR_ROCK_IDS = {
    "rockefeller-university-gregory-alushin",
    "rockefeller-university-cori-bargmann",
    "rockefeller-university-paul-bieniasz",
    "rockefeller-university-kivanc-birsoy",
    "rockefeller-university-steve-bonilla",
    "rockefeller-university-sean-brady",
    "rockefeller-university-ali-brivanlou",
    "rockefeller-university-elizabeth-campbell",
    "rockefeller-university-junyue-cao",
    "rockefeller-university-brian-chait",
    "rockefeller-university-jue-chen",
    "rockefeller-university-joel-cohen",
    "rockefeller-university-paul-cohen",
    "rockefeller-university-barry-coller",
    "rockefeller-university-frederick-cross",
    "rockefeller-university-robert-darnell",
    "rockefeller-university-seth-darst",
    "rockefeller-university-titia-de-lange",
    "rockefeller-university-vincent-fischetti",
    "rockefeller-university-avi-flamholz",
    "rockefeller-university-winrich-freiwald",
    "rockefeller-university-jeffrey-friedman",
    "rockefeller-university-elaine-fuchs",
    "rockefeller-university-hironori-funabiki",
    "rockefeller-university-charles-gilbert",
    "rockefeller-university-mary-hatten",
    "rockefeller-university-nathaniel-heintz",
    "rockefeller-university-erich-jarvis",
    "rockefeller-university-tarun-kapoor",
}
PRIOR_MSK_IDS = {
    "msk-research-labs-omar-abdel-wahab",
    "msk-research-labs-prasad-adusumilli",
    "msk-research-labs-maria-akhmanova",
    "msk-research-labs-heeseon-an",
    "msk-research-labs-cristina-antonescu",
    "msk-research-labs-naama-aviram",
    "msk-research-labs-daniel-bachovchin",
    "msk-research-labs-vinod-balachandran",
    "msk-research-labs-mary-baylies",
    "msk-research-labs-colin-begg",
}
SKIP_MSK_NAMES = {"sean brady", "hironori funabiki"}


def lab(**kwargs):
    fields = [
        "id", "kind", "lab_name", "pi_name", "pi_title", "pi_email",
        "accepting_grad_students", "lab_website", "location", "phone",
        "admin_name", "admin_email", "research_summary", "member_count",
        "member_breakdown", "members_page_url", "join_page_url", "join_notes",
        "profile_url", "notes",
    ]
    row = {k: None for k in fields}
    row["kind"] = "research-lab"
    row.update(kwargs)
    missing = [k for k in fields if k not in row]
    if missing:
        raise SystemExit(f"{row.get('id')}: missing {missing}")
    return {k: row[k] for k in fields}


def slugify(value: str) -> str:
    value = unicodedata.normalize("NFKD", value)
    value = "".join(ch for ch in value if not unicodedata.combining(ch))
    value = value.lower().replace("'", "").replace(".", "")
    value = re.sub(r"[^a-z0-9]+", "-", value).strip("-")
    return value


def cache_html(url: str) -> str:
    host = url.split("/")[2]
    for meta in (ROOT / "cache" / host).glob("*.meta.json"):
        data = json.loads(meta.read_text())
        if data.get("url") == url:
            html_path = Path(str(meta).replace(".meta.json", ".html"))
            if html_path.exists():
                return html_path.read_text(encoding="utf-8", errors="replace")
    raise SystemExit(f"cached HTML missing for {url}")


def cf_decode(hexstr: str) -> str:
    key = int(hexstr[:2], 16)
    return "".join(chr(int(hexstr[i:i + 2], 16) ^ key) for i in range(2, len(hexstr), 2))


def first_sentence(text: str | None) -> str | None:
    if not text:
        return None
    text = re.sub(r"\s+", " ", text).strip()
    if not text or text.lower().startswith("view publications"):
        return None
    abbrev = {"Dr", "Mr", "Ms", "Mrs", "Prof", "MD", "PhD", "Jr", "Sr"}
    end = None
    for match in re.finditer(r"[.!?]\s+", text):
        before = text[:match.start()].split()
        word = before[-1].strip(".,") if before else ""
        if len(word) <= 2 or word in abbrev:
            continue
        end = match.start() + 1
        break
    sentence = text[:end].strip() if end else text
    if len(sentence) < 20:
        return None
    return sentence


def rockefeller_listing() -> list[dict]:
    soup = BeautifulSoup(cache_html(ROCK_LISTING), "lxml")
    rows = []
    for a in soup.select("a.ru-expandable-grid__link-overlay"):
        href = urljoin(ROCK_LISTING, a.get("href") or "")
        parts = [p.strip() for p in a.parent.get_text("|", strip=True).split("|") if p.strip()]
        if len(parts) < 3:
            continue
        rows.append({
            "pi_name": parts[0],
            "lab_name": parts[1],
            "pi_title": parts[2],
            "profile_url": href,
            "slug": href.rstrip("/").split("/")[-1],
        })
    return rows


def rockefeller_profile(url: str, lab_name: str) -> dict:
    soup = BeautifulSoup(cache_html(url), "lxml")
    lines = [ln.strip() for ln in soup.get_text("\n", strip=True).splitlines() if ln.strip()]
    name_line = ""
    if "Submit" in lines:
        name_line = lines[lines.index("Submit") + 1]
    deceased = bool(re.search(r"\(\d{4}-\d{4}\)", name_line))
    website = None
    for a in soup.find_all("a", href=True):
        label = a.get_text(" ", strip=True)
        href = a["href"]
        if label == "Lab website" or label == lab_name:
            if href.startswith("http"):
                website = href
                if label == "Lab website":
                    break
    summary = None
    if lab_name in lines:
        idx = lines.index(lab_name)
        parts = []
        j = idx - 1
        if j >= 0 and lines[j] == "Play":
            j -= 1
        while j >= 0 and len(parts) < 6:
            parts.append(lines[j])
            joined = " ".join(reversed(parts))
            if joined.endswith(".") and len(joined) > 40:
                summary = first_sentence(joined) or joined
                break
            j -= 1
    return {"deceased": deceased, "name_line": name_line, "website": website, "summary": summary}


def extract_rockefeller() -> list[dict]:
    recorded_slugs = {
        "1154-gregory-m-alushin", "958-cori-bargmann", "956-paul-bieniasz",
        "1120-kivanc-birsoy", "12052-steve-l-bonilla", "965-sean-f-brady",
        "868-ali-h-brivanlou", "12379-elizabeth-campbell", "8704-junyue-cao",
        "902-brian-t-chait", "1103-jue-chen", "940-joel-e-cohen",
        "1112-paul-cohen", "934-barry-s-coller", "947-frederick-r-cross",
        "952-robert-b-darnell", "959-seth-a-darst", "871-titia-de-lange",
        "1160-vincent-a-fischetti", "12573-avi-i-flamholz", "974-winrich-freiwald",
        "1163-jeffrey-m-friedman", "1166-elaine-fuchs", "1169-hironori-funabiki",
        "1172-charles-d-gilbert", "1180-mary-e-hatten", "1181-nathaniel-heintz",
        "1186-a-james-hudspeth", "1159-erich-d-jarvis", "1187-tarun-kapoor",
    }
    out = []
    for row in rockefeller_listing():
        if row["slug"] in recorded_slugs:
            continue
        profile = rockefeller_profile(row["profile_url"], row["lab_name"])
        if profile["deceased"]:
            print(f"skip deceased Rockefeller profile {row['pi_name']}: {profile['name_line']}")
            continue
        first = slugify(row["pi_name"].split()[0])
        last = slugify(row["pi_name"].split()[-1])
        extra = ""
        if profile["website"] and "cornell.edu" in profile["website"]:
            extra = " Profile links a Cornell group page as the lab website."
        if row["pi_name"] == "Amy E. Shyer":
            extra += " Profile says the Laboratory of Morphogenesis is co-led by Shyer and Alan Rodrigues."
        notes = (
            f"Rockefeller Heads of Laboratories listing and scientist profile name {row['pi_name']} "
            f"and {row['lab_name']}. "
            f"{'Profile links the lab website shown. ' if profile['website'] else 'No lab website is linked on the profile, so lab_website stays null. '}"
            f"No PI email is shown on the Rockefeller profile. Roster pages were not read in this batch, "
            f"so member_count stays null. accepting_grad_students is null.{extra}"
        )
        out.append(lab(
            id=f"rockefeller-university-{first}-{last}",
            lab_name=row["lab_name"],
            pi_name=row["pi_name"],
            pi_title=row["pi_title"],
            lab_website=profile["website"],
            location=LOCATION,
            research_summary=profile["summary"],
            profile_url=row["profile_url"],
            notes=notes,
        ))
    return out


def strip_degrees(name: str) -> str:
    name = re.sub(r"\s+", " ", name).strip()
    name = re.sub(r",?\s+(MD|PhD|M\.D\.|Ph\.D\.)(,?\s+(MD|PhD|M\.D\.|Ph\.D\.))*$", "", name, flags=re.I)
    return name.strip(" ,")


def msk_id(pi_name: str) -> str:
    parts = [p for p in re.split(r"\s+", pi_name) if p and p not in {"Jr.", "Jr", "Sr.", "Sr"}]
    parts = [p for p in parts if not re.fullmatch(r"[A-Z]\.?", p)]
    first = slugify(parts[0])
    last = slugify(parts[-1])
    return f"msk-research-labs-{first}-{last}"


def named_lab_from_blurb(blurb: str | None) -> str | None:
    if not blurb:
        return None
    patterns = [
        r"\b(Cancer Nanotechnology Laboratory)\b",
        r"\b(Functional MRI Laboratory)\b",
        r"\bThe ([A-Z][A-Za-z0-9'’.\- ]+? (?:Lab|laboratory|Laboratory))\b",
        r"\b([A-Z][A-Za-z0-9'’.\-]+ [Ll]ab)\b",
    ]
    for pattern in patterns:
        match = re.search(pattern, blurb)
        if match:
            return match.group(1).strip()
    return None


def extract_msk() -> tuple[list[dict], list[str]]:
    skipped = []
    out = []
    seen = set()
    urls = [MSK_LISTING] + [f"{MSK_LISTING}?page={n}" for n in range(1, 8)]
    for page_no, url in enumerate(urls, start=1):
        if page_no == 1:
            continue
        soup = BeautifulSoup(cache_html(url), "lxml")
        for card in soup.select(".msk-baseball-card"):
            heading = card.select_one(".msk-baseball-card__heading")
            if not heading:
                continue
            raw_name = heading.get_text(" ", strip=True)
            pi_name = strip_degrees(raw_name)
            href = urljoin(MSK_LISTING, heading.get("href") or "")
            body_el = card.select_one(".msk-baseball-card__body")
            blurb = body_el.get_text(" ", strip=True) if body_el else ""
            eyebrow_el = card.select_one(".msk-baseball-card__eyebrow-text")
            eyebrow = eyebrow_el.get_text(" ", strip=True) if eyebrow_el else ""
            program = eyebrow if eyebrow and len(eyebrow) < 80 else None
            if pi_name.lower() in SKIP_MSK_NAMES or "rockefeller.edu" in href:
                skipped.append(f"{pi_name} on {url} links an already recorded Rockefeller laboratory")
                continue
            if "Timothy Ryan" in blurb and "Funabiki" in raw_name:
                skipped.append(f"MSK listing card on {url} mixes Hironori Funabiki and Timothy Ryan; not recorded")
                continue
            email = None
            email_note = "No email is shown on the listing card. "
            cf = card.select_one("[data-cfemail]")
            if cf and cf.get("data-cfemail"):
                decoded = cf_decode(cf["data-cfemail"])
                if decoded.lower().endswith("@mskcc.org") or decoded.lower().endswith(".mskcc.org"):
                    email = decoded
                    email_note = "Email is shown on the listing after Cloudflare decoding. "
                elif decoded.lower().endswith("@choderalab.org"):
                    email = decoded
                    email_note = "Listing shows the lab-domain address after Cloudflare decoding. "
                else:
                    email_note = "Listing shows a non-institutional address, which was not recorded as pi_email. "
            lab_name = named_lab_from_blurb(blurb)
            summary = first_sentence(blurb)
            if summary and pi_name.split()[-1] not in summary and "studies" not in summary.lower() and "focus" not in summary.lower() and "lab" not in summary.lower():
                # Keep the official first sentence when it describes the work.
                pass
            lab_id = msk_id(pi_name)
            if lab_id in seen or lab_id in PRIOR_MSK_IDS:
                skipped.append(f"duplicate MSK id {lab_id}")
                continue
            seen.add(lab_id)
            extra = ""
            if "/cancer-care/doctors/" in href:
                extra = " Listing links a doctor profile rather than a lab page."
            if "/research-teams/" in href:
                extra = " Listing links a research-team laboratory page."
            notes = (
                f"MSK Research Labs listing page {page_no} names {pi_name}"
                f"{' under ' + program if program else ''}. "
                f"{'Listing blurb names this laboratory. ' if lab_name else 'Listing does not give a separate lab name, so lab_name stays null. '}"
                f"{email_note}"
                f"Roster pages were not read in this batch, so member_count stays null. "
                f"accepting_grad_students is null.{extra}"
            )
            out.append(lab(
                id=lab_id,
                lab_name=lab_name,
                pi_name=pi_name,
                pi_title=program,
                pi_email=email,
                research_summary=summary,
                profile_url=href,
                notes=notes,
            ))
    return out, skipped


def load(stem: str) -> dict:
    return json.loads((ROOT / "data" / "sources" / f"{stem}.json").read_text())


def dump(stem: str, data: dict) -> None:
    path = ROOT / "data" / "sources" / f"{stem}.json"
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def merge_labs(existing: list[dict], additions: list[dict], locked: set[str]) -> list[dict]:
    by_id = {row["id"]: row for row in existing}
    out = list(existing)
    for row in additions:
        if row["id"] in by_id:
            if row["id"] in locked:
                raise SystemExit(f"refusing to rewrite prior lab {row['id']}")
            continue
        out.append(row)
    return out


def update_targets(rock_count: int, msk_count: int) -> None:
    path = ROOT / "data" / "targets.csv"
    raw = path.read_bytes()
    if b"\r\n" not in raw:
        raise SystemExit("targets.csv is no longer CRLF; refusing to rewrite")
    text = raw.decode("utf-8")
    old_rock = 'Partial: 29 named laboratories recorded from the official Heads of Laboratories listing and scientist profiles. Listing says 72 biomedical laboratories; remaining Rockefeller labs not collected. A. James Hudspeth was not recorded because the profile shows 1945-2025.'
    new_rock = (
        f"Partial: {rock_count} named laboratories recorded from the official Heads of Laboratories listing and scientist profiles. "
        "Listing overlay shows 75 heads; listing text also says 72 biomedical laboratories. "
        "A. James Hudspeth was not recorded because the profile shows 1945-2025. Remaining Rockefeller heads after this pass: none on the current listing, pending field-level review."
    )
    old_msk = "Partial: 10 named labs recorded from page 1 of the official Research Labs listing. Listing reports 183 faculty members across 19 pages; remaining MSK labs not collected."
    new_msk = (
        f"Partial: {msk_count} named labs recorded from pages 1-8 of the official Research Labs listing. "
        "Listing reports 183 faculty members across 19 pages; remaining MSK labs not collected. "
        "Sean Brady and Hironori Funabiki cards point at Rockefeller laboratories already recorded. "
        "One page-5 card mixes Hironori Funabiki and Timothy Ryan and was not recorded."
    )
    if old_rock not in text or old_msk not in text:
        raise SystemExit("NYC target notes not found for batch-4 update")
    text = text.replace(old_rock, new_rock, 1).replace(old_msk, new_msk, 1)
    path.write_bytes(text.encode("utf-8"))


def update_regions(nyc_total: int, added: int) -> None:
    path = ROOT / "data" / "regions.csv"
    with path.open(newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
        fieldnames = list(rows[0].keys())
    for row in rows:
        if row["region_id"] == "new-york":
            row["status"] = "in-progress"
            row["owner"] = "gronk"
            row["last_checked"] = CHECKED_ON
            row["next_action"] = (
                f"Partial: Gronk NYC batch 4 added {added} named labs from remaining Rockefeller heads "
                f"and MSK Research Labs pages 2-8, for {nyc_total} NYC labs total. "
                "See data/expansion/new-york/2026-12-29/. Do not mark the region complete."
            )
        if row["region_id"] == "washington-baltimore":
            if row["owner"] != "muse" or row["status"] != "in-progress":
                raise SystemExit("Washington-Baltimore claim row changed unexpectedly")
        if row["region_id"] == "los-angeles":
            if row["status"] != "unclaimed" or row.get("owner"):
                raise SystemExit("Los Angeles region row changed unexpectedly")
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def update_readme(added: int, nyc_total: int, generated: int) -> None:
    path = ROOT / "README.md"
    text = path.read_text()
    old = (
        "Gronk claimed New York on 2026-12-29 (`data/expansion/new-york/2026-12-29/claim-receipt.json`) "
        "and first completed a bounded five-lab functionality pilot. Batch 2 added 27 named labs, for 32 NYC "
        "labs. Batch 3 added 60 more named labs from official Rockefeller, MSK, Mount Sinai pharmacology, "
        "Weill Cornell Pathology and Columbia BMB pages, for 92 NYC labs total. New partial targets include "
        "`msk-research-labs`, `mount-sinai-pharmacology`, `weill-cornell-pathology`, `columbia-biochemistry` "
        "and `cuny-asrc`. Before the NYC work: 7,071 labs, 668 source files, 778 targets. After batch 2: "
        "7,103 labs, 673 source files, 783 targets. After batch 3: 7,163 labs, 677 source files, 788 targets. "
        "Boston/Cambridge 7,003 and Washington–Baltimore 68 records are unchanged. Join/contact pages and lab "
        "recruiting statements are recorded where shown and are not treated as verified current vacancies. "
        "Unknown counts stay null. New York remains in-progress/partial. Remaining work includes the rest of "
        "Rockefeller, MSK, Mount Sinai, Weill Cornell, Columbia, NYU, CUNY, Cornell Tech, and field-level review. "
        "See `data/expansion/new-york/2026-12-29/` and `scripts/collect_nyc_batch3.py` / "
        "`scripts/validate_nyc_batch3.py`."
    )
    new = (
        "Gronk claimed New York on 2026-12-29 (`data/expansion/new-york/2026-12-29/claim-receipt.json`) "
        "and first completed a bounded five-lab functionality pilot. Batch 2 added 27 named labs, for 32 NYC "
        "labs. Batch 3 added 60 more named labs from official Rockefeller, MSK, Mount Sinai pharmacology, "
        f"Weill Cornell Pathology and Columbia BMB pages, for 92 NYC labs total. Batch 4 added {added} more "
        f"named labs from the remaining Rockefeller Heads of Laboratories listing and MSK Research Labs pages 2-8, "
        f"for {nyc_total} NYC labs total. New partial targets include `msk-research-labs`, `mount-sinai-pharmacology`, "
        "`weill-cornell-pathology`, `columbia-biochemistry` and `cuny-asrc`. Before the NYC work: 7,071 labs, "
        "668 source files, 778 targets. After batch 2: 7,103 labs, 673 source files, 783 targets. After batch 3: "
        f"7,163 labs, 677 source files, 788 targets. After batch 4: {generated:,} labs, 677 source files, 788 targets. "
        "Boston/Cambridge 7,003 and Washington–Baltimore 68 records are unchanged. Join/contact pages and lab "
        "recruiting statements are recorded where shown and are not treated as verified current vacancies. "
        "Unknown counts stay null. New York remains in-progress/partial. Remaining work includes the rest of "
        "MSK, Mount Sinai, Weill Cornell, Columbia, NYU, CUNY, Cornell Tech, and field-level review. "
        "See `data/expansion/new-york/2026-12-29/` and `scripts/collect_nyc_batch4.py` / "
        "`scripts/validate_nyc_batch4.py`."
    )
    if old not in text:
        if "Batch 4 added" in text:
            return
        raise SystemExit("README national New York paragraph not found for update")
    path.write_text(text.replace(old, new, 1))


def main() -> None:
    rockefeller = load("rockefeller-university")
    msk = load("msk-research-labs")
    prior_rock = [row["id"] for row in rockefeller["labs"]]
    prior_msk = [row["id"] for row in msk["labs"]]
    if prior_rock != list(PRIOR_ROCK_IDS) and set(prior_rock) != PRIOR_ROCK_IDS:
        # Order may differ; require the prior set exactly.
        if set(prior_rock) != PRIOR_ROCK_IDS:
            raise SystemExit(f"unexpected prior Rockefeller ids: {prior_rock}")
    if set(prior_msk) != PRIOR_MSK_IDS:
        raise SystemExit(f"unexpected prior MSK ids: {prior_msk}")

    rock_adds = extract_rockefeller()
    msk_adds, skipped = extract_msk()
    if len(rock_adds) != 45:
        raise SystemExit(f"expected 45 remaining Rockefeller labs, got {len(rock_adds)}")
    if not (80 <= len(rock_adds) + len(msk_adds) <= 120):
        raise SystemExit(f"batch-4 additions {len(rock_adds) + len(msk_adds)} outside 80-120")

    rockefeller["labs"] = merge_labs(rockefeller["labs"], rock_adds, PRIOR_ROCK_IDS)
    rockefeller["listing_urls"] = list(dict.fromkeys(rockefeller["listing_urls"] + [ROCK_LISTING]))
    msk["labs"] = merge_labs(msk["labs"], msk_adds, PRIOR_MSK_IDS)
    msk["listing_urls"] = list(dict.fromkeys(
        msk["listing_urls"] + [MSK_LISTING] + [f"{MSK_LISTING}?page={n}" for n in range(1, 8)]
    ))
    dump("rockefeller-university", rockefeller)
    dump("msk-research-labs", msk)

    added = len(rock_adds) + len(msk_adds)
    nyc_total = 92 + added
    generated = 7163 + added
    update_targets(len(rockefeller["labs"]), len(msk["labs"]))
    update_regions(nyc_total, added)
    update_readme(added, nyc_total, generated)

    notes = ROOT / "data" / "raw" / "new-york" / "batch4-collection-notes.md"
    notes.write_text(
        "# New York batch 4 collection notes — 2026-12-29\n\n"
        "Official pages only. robots.txt and 1 request/second/host honored via `scripts/fetch.py`. "
        "No User-Agent override and no bypass.\n\n"
        "## Recorded\n\n"
        f"- Rockefeller: {len(rock_adds)} remaining heads of laboratories from the official listing and scientist profiles. "
        "Rosters were not read, so sizes stay null. No remaining listing head showed a death-year range.\n"
        f"- MSK: {len(msk_adds)} additional labs from Research Labs listing pages 2-8. Emails decoded from the page "
        "`data-cfemail` values when the address is institutional or the lab domain shown on the listing.\n\n"
        "## Not recorded\n\n"
        + "".join(f"- {item}\n" for item in skipped)
        + "- Weill Cornell Pathology remaining listing labs, Mount Sinai pharmacology unread lab sites, and remaining "
        "Columbia BMB labs were rechecked at listing level and left for a later pass so this batch stays within 80-120.\n"
        "- Other ranked US regions were not started. Los Angeles remains unclaimed.\n"
    )
    print(f"rockefeller additions: {len(rock_adds)}")
    print(f"msk additions: {len(msk_adds)}")
    print(f"batch-4 additions: {added}")
    for item in skipped:
        print(f"skipped: {item}")


if __name__ == "__main__":
    main()
