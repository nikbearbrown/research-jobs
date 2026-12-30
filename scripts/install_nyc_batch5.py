#!/usr/bin/env python3
"""Install reviewed New York batch-5 lab records from cached official pages.

Facts are read from pages cached by scripts/fetch.py on 2026-12-29.
Unknown fields stay null. Prior lab records are not rewritten.

Run from the repo root:
    python3 scripts/install_nyc_batch5.py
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
MSK_LISTING = "https://www.mskcc.org/research-areas/labs"
WEILL_LISTING = "https://pathology.weill.cornell.edu/research/research-laboratories"
COLUMBIA_LISTING = "https://www.biochem.cuimc.columbia.edu/research-labs"
WEILL_LOCATION = "Pathology & Laboratory Medicine, 1300 York Avenue, New York, NY 10065"

DEGREE_TOKENS = {
    "MD", "PHD", "MS", "MSC", "DSC", "DPHIL", "FACP", "FACS", "FACR",
    "FRCPC", "MPH", "MBA", "MA", "PHARMD",
}

WEILL_REMAINING = [
    {
        "lab_name": "Laboratory of Lymphomagenesis and Humanized Mouse Models",
        "pi_name": "Giorgio Inghirami",
        "pi_title": "Vice Chair for Hematopathology, Professor of Pathology and Laboratory Medicine",
        "profile_url": "https://pathology.weill.cornell.edu/research/research-labs/laboratory-lymphomagenesis-and-humanized-mouse-models",
    },
    {
        "lab_name": "Laboratory of Epigenetics and Immunity",
        "pi_name": "Steven Josefowicz",
        "pi_title": "Associate Professor of Pathology and Laboratory Medicine",
        "profile_url": "https://pathology.weill.cornell.edu/research/research-labs/laboratory-epigenetics-and-immunity",
    },
    {
        "lab_name": "Regulatory Noncoding RNA",
        "pi_name": "Benjamin Kleaveland",
        "pi_title": "Assistant Professor of Pathology and Laboratory Medicine",
        "profile_url": "https://pathology.weill.cornell.edu/research/research-labs/regulatory-noncoding-rna",
    },
    {
        "lab_name": "Metabolic Alterations in Prostate Tumorigenesis",
        "pi_name": "Massimo Loda",
        "pi_title": "David D. Thompson Professor & Chair of Pathology and Laboratory Medicine, Weill Cornell Medicine, Pathologist-in-Chief, New York Presbyterian Hospital-Weill Cornell Campus",
        "profile_url": "https://pathology.weill.cornell.edu/research/research-labs/metabolic-alterations-prostate-tumorigenesis",
    },
    {
        "lab_name": "Computational and Systems Pathology",
        "pi_name": "Luigi Marchionni",
        "pi_title": "Vice Chair for Computational and Systems Pathology, Associate Professor of Pathology and Laboratory Medicine",
        "profile_url": "https://pathology.weill.cornell.edu/research/research-labs/computational-and-systems-pathology",
    },
    {
        "lab_name": "Proteolytic Degradation in Immuno-Oncology",
        "pi_name": "Antonio Marzio",
        "pi_title": "Assistant Professor of Pathology and Laboratory Medicine",
        "profile_url": "https://pathology.weill.cornell.edu/research/research-labs/proteolytic-degradation-immuno-oncology",
    },
    {
        "lab_name": "Inflammatory and Metabolic Pathways in Cancer",
        "pi_name": "Jorge Moscat",
        "pi_title": "Vice Chair for the Division of Cell and Cancer Pathobiology, Homer T. Hirst III Professor of Oncology in Pathology",
        "profile_url": "https://pathology.weill.cornell.edu/research/research-labs/inflammatory-and-metabolic-pathways-cancer",
    },
    {
        "lab_name": "Laboratory of Neoplastic Hematopoiesis",
        "pi_name": "Anna (Seung Ha) Nam",
        "pi_title": "Assistant Professor of Pathology and Laboratory Medicine",
        "profile_url": "https://pathology.weill.cornell.edu/research/research-labs/laboratory-neoplastic-hematopoiesis",
    },
    {
        "lab_name": "Laboratory of Stem Cell Aging and Cancer",
        "pi_name": "Ji-Hye Paik",
        "pi_title": "Associate Professor of Pathology and Laboratory Medicine",
        "profile_url": "https://pathology.weill.cornell.edu/research/research-labs/laboratory-stem-cell-aging-and-cancer",
    },
    {
        "lab_name": "Oncogenic Transcription Factors in Prostate Cancer",
        "pi_name": "David Rickman",
        "pi_title": "Professor of Pathology and Laboratory Medicine",
        "profile_url": "https://pathology.weill.cornell.edu/research/research-labs/oncogenic-transcription-factors-prostate-cancer",
    },
    {
        "lab_name": "Laboratory of Molecular and Translational Vascular Research",
        "pi_name": "Teresa Sanchez",
        "pi_title": "Associate Professor of Pathology and Laboratory Medicine, Associate Professor of Neuroscience",
        "profile_url": "https://pathology.weill.cornell.edu/research/research-labs/laboratory-molecular-and-translational-vascular-research",
    },
    {
        "lab_name": "Laboratory of Epigenetics and Genomic Integrity",
        "pi_name": "Jessica K. Tyler",
        "pi_title": "Professor of Pathology and Laboratory Medicine",
        "profile_url": "https://pathology.weill.cornell.edu/research/research-labs/laboratory-epigenetics-and-genomic-integrity",
    },
    {
        "lab_name": "Proteolytic Oncogenesis",
        "pi_name": "Pengbo Zhou",
        "pi_title": "Professor of Pathology and Laboratory Medicine",
        "profile_url": "https://pathology.weill.cornell.edu/research/research-labs/proteolytic-oncogenesis",
    },
]

COLUMBIA_CONFIRMED = [
    {
        "lab_name": "Landweber Lab",
        "pi_name": "Laura Landweber",
        "pi_title": "Principal Investigator",
        "profile_url": "https://www.biochem.cuimc.columbia.edu/research/research-labs/landweber-lab",
        "lab_website": "https://www.biochem.cuimc.columbia.edu/research/research-labs/landweber-lab",
        "listing_blurb": "The Landweber Lab studies novel genetic systems in microbial eukaryotes, bringing a strongly mechanistic approach to understanding genome evolution and diversity.",
        "page_name": "Laura Landweber",
    },
    {
        "lab_name": "Maniatis Lab",
        "pi_name": "Tom Maniatis",
        "pi_title": "Principal Investigator",
        "profile_url": "https://www.biochem.cuimc.columbia.edu/research/research-labs/maniatis-lab",
        "lab_website": "https://www.biochem.cuimc.columbia.edu/research/research-labs/maniatis-lab",
        "listing_blurb": "The Maniatis lab is involved in understanding fundamental mechanisms of transcription and RNA splicing in the nervous system and how they bear on neuronal connectivity and neurodegenerative diseases.",
        "page_name": "Tom Maniatis",
    },
    {
        "lab_name": "Palmer Lab",
        "pi_name": "Arthur G. Palmer III",
        "pi_title": "Principal Investigator",
        "profile_url": "https://www.biochem.cuimc.columbia.edu/research/research-labs/palmer-lab",
        "lab_website": "https://www.biochem.cuimc.columbia.edu/research/research-labs/palmer-lab",
        "listing_blurb": "The Palmer Laboratory in the Department of Biochemistry and Molecular Biophysics uses NMR spectroscopy to study the structures and dynamical properties of proteins and other macromolecules.",
        "page_name": "Arthur G. Palmer III",
    },
    {
        "lab_name": "Sternberg Lab",
        "pi_name": "Samuel Sternberg",
        "pi_title": None,
        "profile_url": "https://www.biochem.cuimc.columbia.edu/research/research-labs/sternberg-lab",
        "lab_website": "https://www.sternberglab.org/",
        "listing_blurb": "The Sternberg Lab focuses on mechanisms of nucleic acid targeting by RNA-guided bacterial immune systems and on the development of these systems for genome engineering applications.",
        "page_name": "Samuel Sternberg",
    },
    {
        "lab_name": "Al-Hashimi Lab",
        "pi_name": "Hashim M. Al-Hashimi",
        "pi_title": "Principal Investigator",
        "profile_url": "https://www.biochem.cuimc.columbia.edu/research/research-labs/al-hashimi-lab",
        "lab_website": "https://www.biochem.cuimc.columbia.edu/research/research-labs/al-hashimi-lab",
        "listing_blurb": "The goal of the Al-Hashimi laboratory is to develop new methods for ‘imaging’ the dynamics of nucleic acids at atomic resolution.",
        "page_name": "Hashim M. Al-Hashimi",
    },
]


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
    value = value.replace("Ł", "L").replace("ł", "l")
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


def strip_degrees(name: str) -> str:
    name = re.sub(r"\s+", " ", name).strip()
    parts = [p.strip() for p in name.split(",")]
    keep = [parts[0]]
    for part in parts[1:]:
        tokens = [tok.replace(".", "").upper() for tok in part.split() if tok]
        if tokens and all(tok in DEGREE_TOKENS for tok in tokens):
            continue
        keep.append(part)
    return ", ".join(keep).strip()


def person_id(prefix: str, pi_name: str) -> str:
    cleaned = re.sub(r"\([^)]*\)", " ", pi_name)
    parts = [p for p in re.split(r"\s+", cleaned) if p and p not in {"Jr.", "Jr", "Sr.", "Sr", "III", "II", "IV"}]
    parts = [p for p in parts if not re.fullmatch(r"[A-Z]\.?", p)]
    if len(parts) < 2:
        raise SystemExit(f"cannot build id for {pi_name}")
    return f"{prefix}-{slugify(parts[0])}-{slugify(parts[-1])}"


def named_lab_from_blurb(blurb: str | None) -> str | None:
    if not blurb:
        return None
    patterns = [
        r"\b(Laboratory of Experimental Cancer Immunogenomics)\b",
        r"\bThe ([A-ZŁ][A-Za-z0-9'’.\-Łł ]+? (?:Lab|laboratory|Laboratory))\b",
        r"\b([A-ZŁ][A-Za-z0-9'’.\-Łł]+ [Ll]ab)\b",
    ]
    for pattern in patterns:
        match = re.search(pattern, blurb)
        if match:
            return match.group(1).strip()
    return None


def institutional_email(email: str) -> bool:
    email = email.lower()
    return email.endswith("@mskcc.org") or email.endswith(".mskcc.org") or email.endswith("@sloankettering.edu")


def extract_msk(prior_ids: set[str], prior_names: set[str]) -> tuple[list[dict], list[str]]:
    skipped = []
    out = []
    seen = set()
    listing_text = BeautifulSoup(cache_html(MSK_LISTING), "lxml").get_text(" ", strip=True)
    if "183 Faculty" not in listing_text and "183 faculty" not in listing_text.lower():
        raise SystemExit("MSK listing no longer reports 183 faculty members")
    for page_no, page_idx in enumerate(range(8, 19), start=9):
        url = f"{MSK_LISTING}?page={page_idx}"
        soup = BeautifulSoup(cache_html(url), "lxml")
        cards = soup.select(".msk-baseball-card")
        expected = 3 if page_no == 19 else 10
        if len(cards) != expected:
            raise SystemExit(f"MSK page {page_no} has {len(cards)} cards, expected {expected}")
        for card in cards:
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
            if pi_name.lower() in prior_names:
                skipped.append(f"{pi_name} already recorded under another source")
                continue
            if "rockefeller.edu" in href:
                skipped.append(f"{pi_name} on {url} links a Rockefeller laboratory")
                continue
            if "Timothy A. Ryan" in pi_name or "Timothy Ryan" in pi_name:
                skipped.append(
                    f"{pi_name} on MSK listing page {page_no} links a Weill Cornell faculty directory page; "
                    "no Weill lab page was read, so no lab was recorded from the faculty card"
                )
                continue
            email = None
            email_note = "No email is shown on the listing card. "
            cf = card.select_one("[data-cfemail]")
            if cf and cf.get("data-cfemail"):
                decoded = cf_decode(cf["data-cfemail"])
                if institutional_email(decoded):
                    email = decoded
                    email_note = "Email is shown on the listing after Cloudflare decoding. "
                else:
                    email_note = "Listing shows a non-institutional address, which was not recorded as pi_email. "
            lab_name = named_lab_from_blurb(blurb)
            summary = first_sentence(blurb)
            lab_id = person_id("msk-research-labs", pi_name)
            if lab_id in seen or lab_id in prior_ids:
                skipped.append(f"duplicate MSK id {lab_id}")
                continue
            seen.add(lab_id)
            extra = ""
            if "/cancer-care/doctors/" in href:
                extra = " Listing links a doctor profile rather than a lab page."
            if "/research-teams/" in href:
                extra = " Listing links a research-team laboratory page."
            if href.rstrip("/").endswith("/johnson-lim"):
                extra = " Listing links the same johnson-lim lab page already recorded for Kojo S. Elenitoba-Johnson; this card names a distinct investigator."
            if "weill.cornell.edu" in href or "cornell.edu" in href:
                extra = " Listing links a Cornell page rather than an MSK lab page."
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


def extract_weill(prior_ids: set[str]) -> list[dict]:
    listing = BeautifulSoup(cache_html(WEILL_LISTING), "lxml").get_text("\n", strip=True)
    out = []
    for row in WEILL_REMAINING:
        if row["lab_name"] not in listing or row["pi_name"].split()[0] not in listing:
            raise SystemExit(f"Weill listing no longer names {row['lab_name']} / {row['pi_name']}")
        page = BeautifulSoup(cache_html(row["profile_url"]), "lxml").get_text(" ", strip=True)
        if row["pi_name"].split()[-1] not in page and row["pi_name"].split()[0] not in page:
            raise SystemExit(f"Weill lab page does not name {row['pi_name']}: {row['profile_url']}")
        lab_id = person_id("weill-cornell-pathology", row["pi_name"])
        if lab_id in prior_ids:
            raise SystemExit(f"duplicate Weill id {lab_id}")
        notes = (
            f"Weill Cornell Pathology Research Laboratories listing names {row['lab_name']} and {row['pi_name']}. "
            f"The linked lab page also names {row['pi_name']}. "
            "Department address on the listing is recorded as location. "
            "Lab-page emails are member addresses or unlabeled, so pi_email stays null. "
            "Roster was not counted, so member_count stays null. accepting_grad_students is null."
        )
        out.append(lab(
            id=lab_id,
            lab_name=row["lab_name"],
            pi_name=row["pi_name"],
            pi_title=row["pi_title"],
            location=WEILL_LOCATION,
            profile_url=row["profile_url"],
            notes=notes,
        ))
    return out


def extract_columbia(prior_ids: set[str]) -> list[dict]:
    listing = BeautifulSoup(cache_html(COLUMBIA_LISTING), "lxml").get_text(" ", strip=True)
    out = []
    for row in COLUMBIA_CONFIRMED:
        if row["lab_name"] not in listing:
            raise SystemExit(f"Columbia listing no longer names {row['lab_name']}")
        page = BeautifulSoup(cache_html(row["profile_url"]), "lxml").get_text(" ", strip=True)
        if row["page_name"] not in page:
            raise SystemExit(f"Columbia lab page does not name {row['page_name']}: {row['profile_url']}")
        lab_id = person_id("columbia-biochemistry", row["pi_name"])
        if lab_id in prior_ids:
            raise SystemExit(f"duplicate Columbia id {lab_id}")
        website_note = (
            "Listing links the external lab site. "
            if row["lab_website"] != row["profile_url"]
            else "Department lab page is recorded as the lab website. "
        )
        notes = (
            f"Columbia BMB Research Labs listing names {row['lab_name']}. "
            f"The linked lab page names {row['page_name']}. "
            f"{website_note}"
            "No PI email is shown on the pages read. Roster was not read, so member_count stays null. "
            "accepting_grad_students is null."
        )
        out.append(lab(
            id=lab_id,
            lab_name=row["lab_name"],
            pi_name=row["pi_name"],
            pi_title=row["pi_title"],
            lab_website=row["lab_website"],
            research_summary=first_sentence(row["listing_blurb"]),
            profile_url=row["profile_url"],
            notes=notes,
        ))
    return out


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


def update_targets(msk_count: int, weill_count: int, columbia_count: int) -> None:
    path = ROOT / "data" / "targets.csv"
    raw = path.read_bytes()
    if b"\r\n" not in raw:
        raise SystemExit("targets.csv is no longer CRLF; refusing to rewrite")
    text = raw.decode("utf-8")
    replacements = {
        "Partial: 77 named labs recorded from pages 1-8 of the official Research Labs listing. Listing reports 183 faculty members across 19 pages; remaining MSK labs not collected. Sean Brady and Hironori Funabiki cards point at Rockefeller laboratories already recorded. One page-5 card mixes Hironori Funabiki and Timothy Ryan and was not recorded.": (
            f"Partial: {msk_count} named labs recorded from pages 1-19 of the official Research Labs listing. "
            "Listing reports 183 faculty members across 19 pages. "
            "Sean Brady and Hironori Funabiki cards point at Rockefeller laboratories already recorded. "
            "One page-5 card mixes Hironori Funabiki and Timothy Ryan and was not recorded. "
            "Timothy A. Ryan on page 14 links a Weill Cornell faculty directory page and was not recorded from that faculty card. "
            "Field-level review is still pending."
        ),
        "Partial: 14 named laboratories recorded from the official pharmacology laboratories listing and lab sites. Other Mount Sinai departments and unread pharmacology lab sites not collected.": (
            "Partial: 14 named laboratories recorded from the official pharmacology laboratories listing and lab sites. "
            "Remaining pharmacology lab sites were rechecked: Filizola and Ma'ayan pages loaded but did not name the PI in the page text read; "
            "Iyengar returned a robot challenge; Aggarwal returned an empty response; Sobie closed the connection; Xue returned Cloudflare 522; Zhou returned a Cloudflare DNS error. "
            "Not bypassed. Other Mount Sinai departments not collected."
        ),
        "Partial: 8 named laboratories recorded from the official Pathology Research Laboratories listing. Remaining pathology labs and other Weill Cornell units not collected.": (
            f"Partial: {weill_count} named laboratories recorded from the official Pathology Research Laboratories listing and lab pages. "
            "The current listing labs are recorded. Other Weill Cornell units not collected. Field-level review is still pending."
        ),
        "Partial: 7 named labs recorded from the official Research Labs listing and lab pages. Remaining BMB labs not collected. Fitzpatrick lab page closed the connection; Frank lab page returned 404.": (
            f"Partial: {columbia_count} named labs recorded from the official Research Labs listing and lab pages. "
            "Remaining BMB labs were not recorded where the lab page did not name the PI, the page was a department news page, or the fetch failed. "
            "Fitzpatrick lab page closed the connection; Frank lab page returned a 404 body; Lomvardas, Mann, Sims and Zuker timed out. Not bypassed."
        ),
    }
    for old, new in replacements.items():
        if old not in text:
            raise SystemExit(f"NYC target notes not found for batch-5 update: {old[:80]}")
        text = text.replace(old, new, 1)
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
                f"Partial: Gronk NYC batch 5 added {added} named labs from MSK Research Labs pages 9-19, "
                f"remaining Weill Cornell Pathology labs, and Columbia BMB labs whose pages name the PI, "
                f"for {nyc_total} NYC labs total. See data/expansion/new-york/2026-12-29/. Do not mark the region complete."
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


def update_readme(added: int, nyc_total: int, generated: int, msk_added: int, weill_added: int, columbia_added: int) -> None:
    path = ROOT / "README.md"
    text = path.read_text()
    old = (
        "Gronk claimed New York on 2026-12-29 (`data/expansion/new-york/2026-12-29/claim-receipt.json`) "
        "and first completed a bounded five-lab functionality pilot. Batch 2 added 27 named labs, for 32 NYC "
        "labs. Batch 3 added 60 more named labs from official Rockefeller, MSK, Mount Sinai pharmacology, "
        "Weill Cornell Pathology and Columbia BMB pages, for 92 NYC labs total. Batch 4 added 112 more "
        "named labs from the remaining Rockefeller Heads of Laboratories listing and MSK Research Labs pages 2-8, "
        "for 204 NYC labs total. New partial targets include `msk-research-labs`, `mount-sinai-pharmacology`, "
        "`weill-cornell-pathology`, `columbia-biochemistry` and `cuny-asrc`. Before the NYC work: 7,071 labs, "
        "668 source files, 778 targets. After batch 2: 7,103 labs, 673 source files, 783 targets. After batch 3: "
        "7,163 labs, 677 source files, 788 targets. After batch 4: 7,275 labs, 677 source files, 788 targets. "
        "Boston/Cambridge 7,003 and Washington–Baltimore 68 records are unchanged. Join/contact pages and lab "
        "recruiting statements are recorded where shown and are not treated as verified current vacancies. "
        "Unknown counts stay null. New York remains in-progress/partial. Remaining work includes the rest of "
        "MSK, Mount Sinai, Weill Cornell, Columbia, NYU, CUNY, Cornell Tech, and field-level review. "
        "See `data/expansion/new-york/2026-12-29/` and `scripts/collect_nyc_batch4.py` / "
        "`scripts/validate_nyc_batch4.py`."
    )
    new = (
        "Gronk claimed New York on 2026-12-29 (`data/expansion/new-york/2026-12-29/claim-receipt.json`) "
        "and first completed a bounded five-lab functionality pilot. Batch 2 added 27 named labs, for 32 NYC "
        "labs. Batch 3 added 60 more named labs from official Rockefeller, MSK, Mount Sinai pharmacology, "
        "Weill Cornell Pathology and Columbia BMB pages, for 92 NYC labs total. Batch 4 added 112 more "
        "named labs from the remaining Rockefeller Heads of Laboratories listing and MSK Research Labs pages 2-8, "
        f"for 204 NYC labs total. Batch 5 added {added} more named labs from MSK Research Labs pages 9-19 "
        f"({msk_added}), remaining Weill Cornell Pathology labs ({weill_added}) and Columbia BMB labs whose "
        f"pages name the PI ({columbia_added}), for {nyc_total} NYC labs total. New partial targets include "
        "`msk-research-labs`, `mount-sinai-pharmacology`, `weill-cornell-pathology`, `columbia-biochemistry` "
        "and `cuny-asrc`. Before the NYC work: 7,071 labs, 668 source files, 778 targets. After batch 2: "
        "7,103 labs, 673 source files, 783 targets. After batch 3: 7,163 labs, 677 source files, 788 targets. "
        f"After batch 4: 7,275 labs, 677 source files, 788 targets. After batch 5: {generated:,} labs, "
        "677 source files, 788 targets. Boston/Cambridge 7,003 and Washington–Baltimore 68 records are unchanged. "
        "Join/contact pages and lab recruiting statements are recorded where shown and are not treated as verified "
        "current vacancies. Unknown counts stay null. New York remains in-progress/partial. Remaining work includes "
        "Mount Sinai, Columbia, NYU, CUNY, Cornell Tech, other Weill Cornell units, and field-level review. "
        "See `data/expansion/new-york/2026-12-29/` and `scripts/collect_nyc_batch5.py` / "
        "`scripts/validate_nyc_batch5.py`."
    )
    if old not in text:
        if "Batch 5 added" in text:
            return
        raise SystemExit("README national New York paragraph not found for update")
    path.write_text(text.replace(old, new, 1))


def existing_pi_names() -> set[str]:
    names = set()
    for path in (ROOT / "data" / "sources").glob("*.json"):
        src = json.loads(path.read_text())
        for row in src.get("labs", []):
            if row.get("pi_name"):
                names.add(row["pi_name"].lower())
    return names


def main() -> None:
    msk = load("msk-research-labs")
    weill = load("weill-cornell-pathology")
    columbia = load("columbia-biochemistry")
    if len(msk["labs"]) != 77:
        raise SystemExit(f"unexpected prior MSK count {len(msk['labs'])}")
    if len(weill["labs"]) != 8:
        raise SystemExit(f"unexpected prior Weill count {len(weill['labs'])}")
    if len(columbia["labs"]) != 7:
        raise SystemExit(f"unexpected prior Columbia count {len(columbia['labs'])}")

    prior_msk = {row["id"] for row in msk["labs"]}
    prior_weill = {row["id"] for row in weill["labs"]}
    prior_columbia = {row["id"] for row in columbia["labs"]}
    msk_adds, skipped = extract_msk(prior_msk, existing_pi_names())
    weill_adds = extract_weill(prior_weill)
    columbia_adds = extract_columbia(prior_columbia)
    added = len(msk_adds) + len(weill_adds) + len(columbia_adds)
    if len(msk_adds) != 102:
        raise SystemExit(f"expected 102 MSK additions, got {len(msk_adds)}")
    if len(weill_adds) != 13:
        raise SystemExit(f"expected 13 Weill additions, got {len(weill_adds)}")
    if len(columbia_adds) != 5:
        raise SystemExit(f"expected 5 Columbia additions, got {len(columbia_adds)}")
    if not (100 <= added <= 150):
        raise SystemExit(f"batch-5 additions {added} outside 100-150")

    msk["labs"] = merge_labs(msk["labs"], msk_adds, prior_msk)
    msk["listing_urls"] = list(dict.fromkeys(
        msk["listing_urls"] + [MSK_LISTING] + [f"{MSK_LISTING}?page={n}" for n in range(1, 19)]
    ))
    weill["labs"] = merge_labs(weill["labs"], weill_adds, prior_weill)
    weill["listing_urls"] = list(dict.fromkeys(weill["listing_urls"] + [WEILL_LISTING]))
    columbia["labs"] = merge_labs(columbia["labs"], columbia_adds, prior_columbia)
    columbia["listing_urls"] = list(dict.fromkeys(columbia["listing_urls"] + [COLUMBIA_LISTING]))
    dump("msk-research-labs", msk)
    dump("weill-cornell-pathology", weill)
    dump("columbia-biochemistry", columbia)

    nyc_total = 204 + added
    generated = 7275 + added
    update_targets(len(msk["labs"]), len(weill["labs"]), len(columbia["labs"]))
    update_regions(nyc_total, added)
    update_readme(added, nyc_total, generated, len(msk_adds), len(weill_adds), len(columbia_adds))

    notes = ROOT / "data" / "raw" / "new-york" / "batch5-collection-notes.md"
    notes.write_text(
        "# New York batch 5 collection notes — 2026-12-29\n\n"
        "Official pages only. robots.txt and 1 request/second/host honored via `scripts/fetch.py`. "
        "No User-Agent override and no bypass.\n\n"
        "## Recorded\n\n"
        f"- MSK: {len(msk_adds)} additional labs from Research Labs listing pages 9-19. Emails decoded from the page "
        "`data-cfemail` values when the address is institutional. Dana Pe'er's listing card shows a non-institutional "
        "address, which was not recorded as pi_email.\n"
        f"- Weill Cornell Pathology: {len(weill_adds)} remaining listing labs. Lab pages name the PI. Unlabeled or member "
        "emails were not recorded as pi_email. Sizes stay null.\n"
        f"- Columbia BMB: {len(columbia_adds)} labs whose department lab page names the PI. Sizes stay null.\n\n"
        "## Not recorded\n\n"
        + "".join(f"- {item}\n" for item in skipped)
        + "- Columbia Axel, Glasgow, Hobert, Sobolevsky and Steckelberg lab pages loaded but did not name the PI in the text read.\n"
        "- Columbia Shapiro lab URL returned the department news page rather than a lab page.\n"
        "- Columbia Tavazoie page says PI: Saeed but does not show the full name; Zhang page names Chaolin but not Chaolin Zhang.\n"
        "- Columbia Fitzpatrick connection closed; Frank page returned a 404 body; Lomvardas, Mann, Sims and Zuker timed out.\n"
        "- Mount Sinai Filizola and Ma'ayan lab sites loaded but did not name the PI in the homepage text read. "
        "Iyengar returned a robot challenge; Aggarwal returned an empty response; Sobie closed the connection; "
        "Xue returned Cloudflare 522; Zhou returned a Cloudflare DNS error. Not bypassed.\n"
        "- Other ranked US regions were not started. Los Angeles remains unclaimed.\n"
    )
    print(f"msk additions: {len(msk_adds)}")
    print(f"weill additions: {len(weill_adds)}")
    print(f"columbia additions: {len(columbia_adds)}")
    print(f"batch-5 additions: {added}")
    for item in skipped:
        print(f"skipped: {item}")


if __name__ == "__main__":
    main()
