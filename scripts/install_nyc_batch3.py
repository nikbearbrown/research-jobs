#!/usr/bin/env python3
"""Install the reviewed New York batch-3 lab records into source files.

Facts below were read from official pages cached by scripts/fetch.py on
2026-12-29. Unknown fields stay null. This script does not fetch pages.

Run from the repo root:
    python3 scripts/install_nyc_batch3.py
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHECKED_ON = "2026-12-29"
PRIOR_NYC_IDS = {
    "cornell-tech-mor-naaman",
    "nyu-computer-science-kenneth-perlin",
    "nyu-computer-science-daniele-panozzo",
    "columbia-computer-science-elias-bareinboim",
    "columbia-computer-science-brian-smith",
    "cornell-tech-thijs-roumen",
    "cornell-tech-angelique-taylor",
    "columbia-computer-science-zishen-wan",
    "nyu-tandon-julian-togelius",
    "nyu-tandon-chen-feng",
    "nyu-tandon-aziza-almanakly",
    "nyu-tandon-justin-bui",
    "nyu-tandon-yuki-miura",
    "nyu-tandon-chinmay-hegde",
    "nyu-tandon-justin-cappos",
    "nyu-tandon-liam-holt",
    "nyu-tandon-todd-hudson",
    "nyu-tandon-hao-su",
    "nyu-tandon-teresa-davoli",
    "nyu-tandon-constantine-kontokosta",
    "nyu-tandon-elza-erkip",
    "nyu-tandon-ryan-hartman",
    "nyu-tandon-rumi-chunara",
    "nyu-tandon-eugene-vinitsky",
    "rockefeller-university-gregory-alushin",
    "rockefeller-university-cori-bargmann",
    "rockefeller-university-paul-bieniasz",
    "rockefeller-university-kivanc-birsoy",
    "rockefeller-university-steve-bonilla",
    "rockefeller-university-sean-brady",
    "rockefeller-university-ali-brivanlou",
    "rockefeller-university-elizabeth-campbell",
}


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
    row["accepting_grad_students"] = None
    row.update(kwargs)
    missing = [k for k in fields if k not in row]
    if missing:
        raise SystemExit(f"{row.get('id')}: missing {missing}")
    return {k: row[k] for k in fields}


def rock(slug, lab_name, pi_name, title, summary, website, profile, extra=""):
    notes = (
        f"Rockefeller Heads of Laboratories listing and scientist profile name {pi_name} "
        f"and {lab_name}. Profile links the lab website shown. No PI email is shown on the "
        f"Rockefeller profile. Roster pages were not read in this batch, so member_count stays null. "
        f"accepting_grad_students is null.{(' ' + extra) if extra else ''}"
    )
    return lab(
        id=f"rockefeller-university-{slug}",
        lab_name=lab_name,
        pi_name=pi_name,
        pi_title=title,
        lab_website=website,
        location="The Rockefeller University, 1230 York Avenue, New York, NY 10065",
        research_summary=summary,
        profile_url=profile,
        notes=notes,
    )


ROCKEFELLER_LABS = [
    rock("junyue-cao", "Laboratory of Single-Cell Genomics and Population Dynamics", "Junyue Cao",
         "Fisher Center Foundation Associate Professor",
         "Develops single-cell genomic techniques to study the mechanisms of healthy tissue development, aging, and disease.",
         "http://caojunyuelab.org/",
         "https://www.rockefeller.edu/our-scientists/heads-of-laboratories/8704-junyue-cao"),
    rock("brian-chait", "Laboratory of Mass Spectrometry and Gaseous Ion Chemistry", "Brian T. Chait",
         "Camille and Henry Dreyfus Professor",
         "Develops mass spectrometry approaches and other tools to study the structure and function of biomolecular assemblies.",
         "http://lab.rockefeller.edu/chait/",
         "https://www.rockefeller.edu/our-scientists/heads-of-laboratories/902-brian-t-chait"),
    rock("jue-chen", "Laboratory of Membrane Biology and Biophysics", "Jue Chen",
         "William E. Ford Professor",
         "Investigates the structure and function of transporter proteins in the cell membrane.",
         "http://lab.rockefeller.edu/chen/",
         "https://www.rockefeller.edu/our-scientists/heads-of-laboratories/1103-jue-chen"),
    rock("joel-cohen", "Laboratory of Populations", "Joel E. Cohen",
         "Abby Rockefeller Mauzé Professor",
         "Studies living populations using mathematical, statistical, and computational tools.",
         "http://www.rockefeller.edu/labheads/cohenje/cohenpro.php",
         "https://www.rockefeller.edu/our-scientists/heads-of-laboratories/940-joel-e-cohen"),
    rock("paul-cohen", "Weslie R. and William H. Janeway Laboratory of Molecular Metabolism", "Paul Cohen",
         "Albert Resnick, M.D. Associate Professor",
         "Investigates the molecular basis for metabolic diseases and cancer related to obesity.",
         "https://cohenlab.rockefeller.edu/",
         "https://www.rockefeller.edu/our-scientists/heads-of-laboratories/1112-paul-cohen"),
    rock("barry-coller", "Allen and Frances Adler Laboratory of Blood and Vascular Biology", "Barry S. Coller",
         "David Rockefeller Professor",
         "Investigates the role of blood platelets and the mechanisms of blood cell adhesion in vascular disease.",
         "http://www.rockefeller.edu/labheads/coller/intro.php",
         "https://www.rockefeller.edu/our-scientists/heads-of-laboratories/934-barry-s-coller"),
    rock("frederick-cross", "Laboratory of Cell Cycle Genetics", "Frederick R. Cross",
         "Professor",
         "Investigates the molecular basis of cell cycle control.",
         "https://www.rockefeller.edu/research/1978-cross-laboratory/",
         "https://www.rockefeller.edu/our-scientists/heads-of-laboratories/947-frederick-r-cross"),
    rock("robert-darnell", "Laboratory of Molecular Neuro-oncology", "Robert B. Darnell",
         "Robert and Harriet Heilbrunn Professor",
         "Studies RNA regulation to understand language, cognition, autoimmunity and brain disease.",
         "https://www.rockefeller.edu/research/2316-darnell-robert-laboratory/",
         "https://www.rockefeller.edu/our-scientists/heads-of-laboratories/952-robert-b-darnell"),
    rock("seth-darst", "Laboratory of Molecular Biophysics", "Seth A. Darst",
         "Jack Fishman Professor",
         "Investigates the structure, function, and regulation of RNA synthesis in bacteria and viral pathogens.",
         "https://darstcampbell.weebly.com/",
         "https://www.rockefeller.edu/our-scientists/heads-of-laboratories/959-seth-a-darst",
         extra="Profile Lab website is a shared Darst/Campbell site; Campbell's own lab is already recorded separately."),
    rock("titia-de-lange", "Laboratory of Cell Biology and Genetics", "Titia de Lange",
         "Leon Hess Professor",
         "Studies how telomeres protect chromosome ends from the DNA damage response and the role of telomeres in cancer.",
         "http://delangelab.rockefeller.edu/",
         "https://www.rockefeller.edu/our-scientists/heads-of-laboratories/871-titia-de-lange"),
    rock("vincent-fischetti", "Laboratory of Bacterial Pathogenesis and Immunology", "Vincent A. Fischetti",
         "Professor",
         "Studies bacterial infectious diseases and the use of phage lysins and derivatives to treat and prevent infection.",
         "https://www.rockefeller.edu/research/fischetti-laboratory/",
         "https://www.rockefeller.edu/our-scientists/heads-of-laboratories/1160-vincent-a-fischetti"),
    rock("avi-flamholz", "Laboratory of Environmental Microbiology", "Avi I. Flamholz",
         "Assistant Professor",
         "Studies how microbes impact the carbon cycle and influence climate.",
         "https://envmicro.rockefeller.edu/",
         "https://www.rockefeller.edu/our-scientists/heads-of-laboratories/12573-avi-i-flamholz"),
    rock("winrich-freiwald", "Laboratory of Neural Systems", "Winrich Freiwald",
         "Denise A. and Eugene W. Chinery Professor",
         "Studies how the brain processes faces and uses information from the face for social knowledge, cognition, action, and feelings.",
         "http://lab.rockefeller.edu/freiwald/",
         "https://www.rockefeller.edu/our-scientists/heads-of-laboratories/974-winrich-freiwald"),
    rock("jeffrey-friedman", "Laboratory of Molecular Genetics", "Jeffrey M. Friedman",
         "Marilyn M. Simpson Professor",
         "Studies the molecular mechanisms that regulate food intake and body weight.",
         "http://www.rockefeller.edu/labheads/friedman/friedman-lab.php",
         "https://www.rockefeller.edu/our-scientists/heads-of-laboratories/1163-jeffrey-m-friedman"),
    rock("elaine-fuchs", "Robin Chemers Neustein Laboratory of Mammalian Cell Biology and Development", "Elaine Fuchs",
         "Rebecca C. Lancefield Professor",
         "Studies how epithelial stem cells make, maintain, and repair tissues as well as cope with inflammation, aging, and cancer.",
         "http://www.rockefeller.edu/labheads/fuchs/intro.php",
         "https://www.rockefeller.edu/our-scientists/heads-of-laboratories/1166-elaine-fuchs"),
    rock("hironori-funabiki", "Laboratory of Chromosome and Cell Biology", "Hironori Funabiki",
         "Professor",
         "Studies chromosome inheritance, integrity and identity.",
         "https://www.funabikilab.com/",
         "https://www.rockefeller.edu/our-scientists/heads-of-laboratories/1169-hironori-funabiki"),
    rock("charles-gilbert", "Laboratory of Neurobiology", "Charles D. Gilbert",
         "Arthur and Janet Ross Professor",
         "Studies neural mechanisms of visual perception, learning, and memory.",
         "http://www.rockefeller.edu/labheads/gilbert/gilbert-lab.php",
         "https://www.rockefeller.edu/our-scientists/heads-of-laboratories/1172-charles-d-gilbert"),
    rock("mary-hatten", "Laboratory of Developmental Neurobiology", "Mary E. Hatten",
         "Frederick P. Rose Professor",
         "Investigates mechanisms of neuronal differentiation and migration during cerebellar development.",
         "http://lab.rockefeller.edu/hatten/",
         "https://www.rockefeller.edu/our-scientists/heads-of-laboratories/1180-mary-e-hatten"),
    rock("nathaniel-heintz", "Laboratory of Molecular Biology", "Nathaniel Heintz",
         "James and Marilyn Simons Professor",
         "Investigates histological and functional aspects of the mammalian brain in health and disease.",
         "http://www.rockefeller.edu/labheads/heintz/heintz-lab.php",
         "https://www.rockefeller.edu/our-scientists/heads-of-laboratories/1181-nathaniel-heintz"),
    rock("erich-jarvis", "Laboratory of Neurogenetics of Language", "Erich D. Jarvis",
         "Professor",
         "Studies neural and genetic mechanisms of spoken language using song-learning birds and other animals.",
         "https://www.jarvislab.net/",
         "https://www.rockefeller.edu/our-scientists/heads-of-laboratories/1159-erich-d-jarvis"),
    rock("tarun-kapoor", "Selma and Lawrence Ruben Laboratory of Chemistry and Cell Biology", "Tarun Kapoor",
         "Pels Family Professor",
         "Develops and uses chemical tools and approaches to dissect dynamic cellular processes.",
         "https://kapoorlab.rockefeller.edu/",
         "https://www.rockefeller.edu/our-scientists/heads-of-laboratories/1187-tarun-kapoor"),
]


def msk(slug, lab_name, pi_name, title, email, summary, profile, extra=""):
    notes = (
        f"MSK Research Labs listing names {pi_name} under {title}. "
        f"{'Listing blurb names this laboratory. ' if lab_name else 'Listing does not give a separate lab name, so lab_name stays null. '}"
        f"{'Email is shown on the listing after Cloudflare decoding. ' if email else 'No email is shown on the listing card. '}"
        f"Roster pages were not read in this batch, so member_count stays null. accepting_grad_students is null."
        f"{(' ' + extra) if extra else ''}"
    )
    return lab(
        id=f"msk-research-labs-{slug}",
        lab_name=lab_name,
        pi_name=pi_name,
        pi_title=title,
        pi_email=email,
        research_summary=summary,
        profile_url=profile,
        notes=notes,
    )


MSK_LABS = [
    msk("omar-abdel-wahab", None, "Omar Abdel-Wahab", "Molecular Pharmacology Program",
        "abdelwao@mskcc.org",
        "Studies the functional genomics of hematopoietic malignancies.",
        "https://www.mskcc.org/research/ski/labs/omar-abdel-wahab"),
    msk("prasad-adusumilli", None, "Prasad S. Adusumilli", "Memorial Hospital Research Laboratories",
        None,
        "Studies tumor immunology and the development of T-cell-mediated immunotherapy for thoracic malignancies and pleural-based diseases.",
        "https://www.mskcc.org/research-areas/labs/prasad-adusumilli"),
    msk("maria-akhmanova", "Akhmanova laboratory", "Maria Akhmanova", "Cell Biology Program",
        "akhmanm1@mskcc.org",
        "Studies cell invasion and migration through tissues, and how surrounding tissue cells control it.",
        "https://www.mskcc.org/research/ski/labs/maria-akhmanova"),
    msk("heeseon-an", "Heeseon An lab", "Heeseon An", "Chemical Biology Program",
        "AnH@mskcc.org",
        "Studies protein degradation in health and disease using chemical, biological, and proteomics tools.",
        "https://www.mskcc.org/research/ski/labs/heeseon-an"),
    msk("cristina-antonescu", "Antonsecu lab", "Cristina R. Antonescu", "Memorial Hospital Research Laboratories",
        "antonesc@mskcc.org",
        "Studies translocation-associated sarcoma pathogenesis and generating in vitro models.",
        "https://www.mskcc.org/research-areas/labs/cristina-antonescu",
        extra="Listing blurb spells the lab name Antonsecu lab."),
    msk("naama-aviram", "Aviram Lab", "Naama Aviram", "Molecular Biology Program",
        "aviramn@mskcc.org",
        "Investigates the molecular mechanisms that protect microorganisms from their own pathogenic invaders.",
        "https://www.mskcc.org/research/ski/labs/naama-aviram-lab"),
    msk("daniel-bachovchin", None, "Daniel Bachovchin", "Chemical Biology Program",
        "bachovcd@mskcc.org",
        "Designs selective inhibitors to study enzymes and pathways in cancer and immune system signaling.",
        "https://www.mskcc.org/research/ski/labs/daniel-bachovchin"),
    msk("vinod-balachandran", None, "Vinod Balachandran", "Immuno-Oncology Program",
        None,
        "Develops novel immunotherapies for pancreatic cancer.",
        "https://www.mskcc.org/research-areas/labs/vinod-balachandran"),
    msk("mary-baylies", "Baylies laboratory", "Mary Baylies", "Developmental Biology Program",
        "m-baylies@ski.mskcc.org",
        "Studies the mechanisms that form and maintain muscle both during normal development and in disease.",
        "https://www.mskcc.org/research/ski/labs/mary-baylies"),
    msk("colin-begg", None, "Colin Begg", "Computational & Systems Biology Program",
        "beggc@mskcc.org",
        "Works on cancer epidemiology and statistical methods that are applicable to clinical research more broadly.",
        "https://www.mskcc.org/research/ski/labs/colin-begg",
        extra="Listing presents Begg on the Research Labs directory; the blurb describes biostatistics research rather than a wet-lab name."),
]


SINAI_LABS = [
    lab(
        id="mount-sinai-pharmacology-david-bechhofer",
        lab_name="Bechhofer Laboratory",
        pi_name="David Bechhofer",
        pi_title="Professor, Pharmacology and Systems Therapeutics",
        pi_email="David.Bechhofer@mssm.edu",
        lab_website="http://labs.icahn.mssm.edu/bechhoferlab",
        location="Annenberg Building, 19th Floor, Room 19-98, 1468 Madison Avenue, New York, NY 10029",
        phone="212-241-5628",
        research_summary="Studies messenger RNA processing and decay in Bacillus subtilis.",
        member_count=3,
        member_breakdown="1 PI, 1 postdoctoral fellow, 1 associate researcher",
        members_page_url="https://labs.icahn.mssm.edu/bechhoferlab/team/",
        profile_url="https://labs.icahn.mssm.edu/bechhoferlab/team/",
        notes="Mount Sinai Pharmacological Sciences laboratories listing names Bechhofer Laboratory and links the lab site. Team page lists David Bechhofer, Bo Liu and Elizabeth Salvo. Email is shown as David.Bechhofer@mssm.edu. accepting_grad_students is null.",
    ),
    lab(
        id="mount-sinai-pharmacology-jinye-dai",
        lab_name="Dai Laboratory",
        pi_name="Jinye Dai",
        pi_title="Assistant Professor",
        pi_email="jinye.dai@mssm.edu",
        lab_website="https://labs.icahn.mssm.edu/jinyedailab/",
        research_summary="Studies genetic and environmental factors in neuropsychiatric disease and corresponding synaptopathies.",
        member_count=5,
        member_breakdown="1 PI, 1 research associate, 1 postdoctoral fellow, 1 visiting graduate student, 1 high school student",
        members_page_url="https://labs.icahn.mssm.edu/jinyedailab/",
        join_page_url="https://labs.icahn.mssm.edu/jinyedailab/sample-page/",
        join_notes="Lab homepage JOIN US section says students interested in rotation projects should contact Dr. Jinye Dai. No dated vacancy census is shown.",
        notes="Mount Sinai Pharmacological Sciences laboratories listing names Dai Laboratory and links the lab site. Homepage PEOPLE section lists Jinye Dai, Eric Purisic, Joshua Stamos, Tianhua Wang and Fiona Yeung. Other homepage emails belong to lab members and are not recorded as pi_email. accepting_grad_students is null.",
    ),
    lab(
        id="mount-sinai-pharmacology-lakshmi-devi",
        lab_name="Devi Laboratory",
        pi_name="Lakshmi A. Devi",
        pi_title="Professor, Pharmacology and Systems Therapeutics",
        pi_email="lakshmi.devi@mssm.edu",
        lab_website="http://labs.icahn.mssm.edu/devilab/",
        research_summary="Studies neuropeptides, opiate receptor signal transduction, and narcotic addiction.",
        member_count=6,
        member_breakdown="1 PI, 1 associate professor, 1 assistant professor, 1 instructor, 1 postdoctoral fellow, 1 associate researcher",
        members_page_url="https://labs.icahn.mssm.edu/devilab/team/",
        notes="Mount Sinai Pharmacological Sciences laboratories listing names Devi Laboratory and links the lab site. Team page lists six current members and a separate Former Members section; former members are excluded. accepting_grad_students is null.",
    ),
    lab(
        id="mount-sinai-pharmacology-robert-devita",
        lab_name="DeVita Laboratory",
        pi_name="Robert J. DeVita",
        pi_title="Professor, Dorothy H. & Lewis Rosenstiel Department of Pharmacology and Systems Therapeutics",
        pi_email="robert.devita@mssm.edu",
        lab_website="http://labs.icahn.mssm.edu/devita-lab/",
        location="Annenberg Building, 1468 Madison Ave, Floor 19 Room 19-20B",
        phone="212-241-0363",
        research_summary="Works on small molecule drug discovery, chemical biology, and target validation.",
        member_count=5,
        member_breakdown="1 PI, 3 postdoctoral fellows, 1 visiting summer student",
        members_page_url="https://labs.icahn.mssm.edu/devita-lab/members/",
        notes="Mount Sinai Pharmacological Sciences laboratories listing names DeVita Laboratory and links the lab site. Members page lists Robert J. DeVita, three postdoctoral fellows and visiting summer student Daniel O'Connell. accepting_grad_students is null.",
    ),
    lab(
        id="mount-sinai-pharmacology-lahouaria-hadri",
        lab_name="Hadri Laboratory",
        pi_name="Lahouaria Hadri",
        pi_title="Principal Investigator",
        lab_website="https://labs.icahn.mssm.edu/hadrilab/lahouaria-hadri/",
        research_summary="Studies epigenetic alterations in cardiopulmonary vascular disease, calcium handling proteins, and small-molecule inhibitors and target gene therapies.",
        member_count=9,
        member_breakdown="1 PI, 5 postdoctoral fellows, 2 associate researchers, 1 student",
        members_page_url="https://labs.icahn.mssm.edu/hadrilab/meet-the-team/",
        notes="Mount Sinai Pharmacological Sciences laboratories listing names Hadri Laboratory and links the lab site. Meet the team page lists the PI and eight current members; alumni are excluded. No PI email is shown on the pages read. accepting_grad_students is null.",
    ),
    lab(
        id="mount-sinai-pharmacology-jian-jin",
        lab_name="Jin Laboratory",
        pi_name="Jian Jin",
        pi_title="Mount Sinai Endowed Professor in Therapeutics Discovery",
        pi_email="jian.jin@mssm.edu",
        lab_website="http://labs.icahn.mssm.edu/jinlab",
        phone="212-659-8699",
        research_summary="Works on medicinal chemistry and drug discovery, including selective inhibitors of histone methyltransferases, biased GPCR ligands, and degraders targeting oncogenic proteins.",
        profile_url="https://labs.icahn.mssm.edu/jinlab/contact/",
        notes="Mount Sinai Pharmacological Sciences laboratories listing names Jin Laboratory and links the lab site. PI page names Jian Jin and shows jian.jin@mssm.edu. Members page shows group photos and former members but no current named roster, so member_count stays null. accepting_grad_students is null.",
    ),
    lab(
        id="mount-sinai-pharmacology-michael-lazarus",
        lab_name="Lazarus Laboratory",
        pi_name="Michael Lazarus",
        pi_title="Principal Investigator",
        lab_website="http://lazaruslab.org/",
        location="Annenberg building, Floor 19 Room 86, One Gustave L. Levy Place, Box 1603, New York, NY 10029",
        phone="212-241-7770",
        research_summary="Studies cellular mechanisms of nutrient signaling in intracellular glycosylation and autophagy with chemistry, crystallography and mass spectrometry.",
        member_count=6,
        member_breakdown="1 PI, 1 instructor, 2 postdoctoral researchers, 1 PhD student, 1 associate researcher",
        members_page_url="https://lazaruslab.org/people/",
        join_page_url="https://lazaruslab.org/join/",
        join_notes="People page says the lab is always looking for more people and links a Join page. No dated vacancy census is shown.",
        notes="Mount Sinai Pharmacological Sciences laboratories listing names Lazarus Laboratory and links the lab site. People page names Michael Lazarus as Principal Investigator and lists five other current members; alumni are excluded. The page obfuscates emails, so pi_email stays null. accepting_grad_students is null.",
    ),
    lab(
        id="mount-sinai-pharmacology-premkumar-reddy",
        lab_name="Reddy Laboratory",
        pi_name="E. Premkumar Reddy",
        pi_title="Investigator",
        pi_email="premkumarreddy@mssm.edu",
        lab_website="http://labs.icahn.mssm.edu/reddylab/",
        location="Department of Oncological Sciences, Icahn School of Medicine at Mount Sinai, One Gustave L. Levy Place, Box 1130, New York, NY 10029",
        phone="(212) 659-5571",
        research_summary="Studies the role of cell cycle and apoptotic genes in cancer progression and as targets for anticancer drugs.",
        member_count=15,
        member_breakdown="1 investigator, 2 faculty, 3 instructors, 1 lab manager, 5 post-doctoral fellows, 2 research associates, 1 student",
        members_page_url="https://labs.icahn.mssm.edu/reddylab/team/",
        profile_url="http://icahn.mssm.edu/profiles/e-premkumar-reddy",
        notes="Mount Sinai Pharmacological Sciences laboratories listing names Reddy Laboratory and links the lab site. Team page lists the current names used for the count; the investigator is listed twice and counted once. accepting_grad_students is null.",
    ),
    lab(
        id="mount-sinai-pharmacology-avner-schlessinger",
        lab_name="Schlessinger Laboratory",
        pi_name="Avner Schlessinger",
        pi_title="Dr. Amy and James Elster Professor of Molecular Biology",
        pi_email="avner.schlessinger@mssm.edu",
        lab_website="http://www.schlessingerlab.org/",
        phone="212-241-3321",
        research_summary="Works on structural bioinformatics and structure-based drug design of membrane transporters.",
        member_count=6,
        member_breakdown="1 PI, 1 data scientist, 3 PhD students, 1 postdoctoral fellow",
        members_page_url="https://schlessingerlab.org/team/",
        notes="Mount Sinai Pharmacological Sciences laboratories listing names Schlessinger Laboratory and links the lab site. Team page lists Avner Schlessinger and five lab members; previous members are excluded. Contact page shows avner.schlessinger@mssm.edu. accepting_grad_students is null.",
    ),
    lab(
        id="mount-sinai-pharmacology-yi-shi",
        lab_name="Laboratory of Intelligent Biologics Engineering (LIBE)",
        pi_name="Yi Shi",
        lab_website="https://www.shi-lab.org/",
        research_summary="Uses proteomics, structural biology and protein engineering to discover nanobodies and develop programmable medicines.",
        members_page_url="https://www.shi-lab.org/people",
        join_page_url="https://www.shi-lab.org/people#join",
        join_notes="Lab site has a Join us link. People page read in this batch did not list named members, so no vacancy census is recorded.",
        notes="Mount Sinai Pharmacological Sciences laboratories listing names Shi Laboratory and links https://www.shi-lab.org/. Lab homepage names Yi Shi Lab and Laboratory of Intelligent Biologics Engineering (LIBE). People page did not render a named roster, so member_count stays null. No PI email is shown on the pages read. accepting_grad_students is null.",
    ),
    lab(
        id="mount-sinai-pharmacology-daniel-wacker",
        lab_name="Wacker Laboratory",
        pi_name="Daniel Wacker",
        pi_title="Associate Professor",
        pi_email="daniel.wacker@mssm.edu",
        lab_website="http://wackerlab.com/",
        research_summary="Studies the structure of serotonin receptors and transporters and related drug discovery.",
        member_count=7,
        member_breakdown="1 PI, 1 senior scientist, 2 PhD students, 1 postdoctoral researcher, 2 master students",
        members_page_url="https://wackerlab.com/team/",
        join_page_url="http://wackerlab.com/",
        join_notes="Lab site menu includes Current Openings. That page was not read as a vacancy census.",
        notes="Mount Sinai Pharmacological Sciences laboratories listing names Wacker Laboratory and links the lab site. Team page lists seven current members; alumni are excluded. accepting_grad_students is null.",
    ),
    lab(
        id="mount-sinai-pharmacology-martin-walsh",
        lab_name="Walsh Laboratory",
        pi_name="Martin J. Walsh",
        pi_title="Professor, Pharmacological Sciences, Genetics and Genomic Sciences, Pediatrics",
        pi_email="martin.walsh@mssm.edu",
        lab_website="https://labs.icahn.mssm.edu/walshlab/",
        research_summary="Studies mechanisms that regulate chromatin structure and gene transcription.",
        member_count=7,
        member_breakdown="1 PI, 1 assistant professor, 1 senior scientist, 1 postdoc, 2 students, 1 MD fellow",
        members_page_url="https://labs.icahn.mssm.edu/walshlab/team/",
        notes="Mount Sinai Pharmacological Sciences laboratories listing names Walsh Laboratory and links the lab site. Team page lists Martin J. Walsh and six other current members. accepting_grad_students is null.",
    ),
    lab(
        id="mount-sinai-pharmacology-peng-yuan",
        lab_name="Yuan Laboratory",
        pi_name="Peng Yuan",
        pi_title="Professor",
        pi_email="peng.yuan@mssm.edu",
        lab_website="https://labs.icahn.mssm.edu/pengyuanlab/",
        location="Icahn School of Medicine at Mount Sinai, 1 Gustave L. Levy Place, New York, NY 10029",
        phone="212-241-4486",
        research_summary="Studies structure and function of membrane transport proteins that play central roles in physiology and disease.",
        member_count=3,
        member_breakdown="1 lab head, 2 graduate students",
        members_page_url="https://labs.icahn.mssm.edu/pengyuanlab/members/",
        join_page_url="https://labs.icahn.mssm.edu/pengyuanlab/members/",
        join_notes="Members page says multiple postdoctoral and staff scientist positions are available after the lab relocated to Mount Sinai. No dated vacancy census is shown.",
        notes="Mount Sinai Pharmacological Sciences laboratories listing names Yuan Laboratory and links the lab site. Members page names Peng Yuan as Lab Head and two graduate students. accepting_grad_students is null.",
    ),
    lab(
        id="mount-sinai-pharmacology-mone-zaidi",
        lab_name="Zaidi Laboratory",
        pi_name="Mone Zaidi",
        pi_email="mone.zaidi@mountsinai.org",
        lab_website="https://icahn.mssm.edu/profiles/mone-zaidi",
        location="Atran Berg Laboratory Building, Floor 4th floor, Room AB4-06, 1428 Madison Ave, New York, NY 10029",
        research_summary="Conducts translational studies on new drugs for osteoporosis, obesity and neurodegenerative diseases.",
        profile_url="https://icahn.mssm.edu/profiles/mone-zaidi",
        notes="Mount Sinai Pharmacological Sciences laboratories listing names Zaidi Laboratory and links the faculty profile. Profile names Mone Zaidi and shows mone.zaidi@mountsinai.org. No roster is shown, so member_count stays null. accepting_grad_students is null.",
    ),
]


def weill(slug, lab_name, pi_name, title, profile):
    return lab(
        id=f"weill-cornell-pathology-{slug}",
        lab_name=lab_name,
        pi_name=pi_name,
        pi_title=title,
        location="Pathology & Laboratory Medicine, 1300 York Avenue, New York, NY 10065",
        profile_url=profile,
        notes=(
            f"Weill Cornell Pathology Research Laboratories listing names {lab_name} and {pi_name}. "
            "Department address on the listing is recorded as location. No PI email or roster is shown on the listing, "
            "so those fields stay null. accepting_grad_students is null."
        ),
    )


WEILL_LABS = [
    weill("nicholas-brady", "Chromatin Regulators in Prostate Cancer", "Nicholas Brady",
          "Assistant Professor of Pathology and Laboratory Medicine",
          "https://pathology.weill.cornell.edu/research/research-labs/chromatin-regulators-prostate-cancer"),
    weill("ethel-cesarman", "Viral Oncogenesis", "Ethel Cesarman",
          "Professor of Pathology and Laboratory Medicine",
          "https://pathology.weill.cornell.edu/research/research-labs/viral-oncogenesis"),
    weill("selina-chen-kiang", "Cell Cycle", "Selina Chen-Kiang",
          "Professor of Pathology and Laboratory Medicine",
          "https://pathology.weill.cornell.edu/research/research-labs/cell-cycle"),
    weill("annarita-di-lorenzo", "Vascular and Sphingolipid Biology", "Annarita Di Lorenzo",
          "Professor of Pathology and Laboratory Medicine",
          "https://pathology.weill.cornell.edu/research/research-labs/vascular-and-sphingolipid-biology"),
    weill("maria-diaz-meco-conde", "Metabolic and Signaling Vulnerabilities in Prostate Cancer", "Maria Diaz-Meco Conde",
          "Homer T. Hirst Professor of Oncology in Pathology",
          "https://pathology.weill.cornell.edu/research/research-labs/metabolic-and-signaling-vulnerabilities-prostate-cancer"),
    weill("nancy-du", "Cancer Biology", "Yi-Chieh (Nancy) Du",
          "Associate Professor of Pathology and Laboratory Medicine",
          "https://pathology.weill.cornell.edu/research/research-labs/cancer-biology"),
    weill("matthew-greenblatt", "Laboratory of Skeletal Stem Cells", "Matthew B. Greenblatt",
          "Associate Professor of Pathology and Laboratory Medicine",
          "https://pathology.weill.cornell.edu/research/research-labs/laboratory-skeletal-stem-cells"),
    weill("tan-ince", "Cell-of-Origin Epigenetics and Metastasis", "Tan Ince",
          "Chief of the BMH Pathology Service, Professor of Pathology and Laboratory Medicine",
          "https://pathology.weill.cornell.edu/research/research-labs/cell-origin-epigenetics-and-metastasis"),
]


COLUMBIA_LABS = [
    lab(
        id="columbia-biochemistry-andrea-califano",
        lab_name="Systems Biology Lab",
        pi_name="Andrea Califano",
        lab_website="http://califano.c2b2.columbia.edu",
        research_summary="Studies biology from the perspective of the complex networks of gene and protein interactions that define and regulate cell physiology.",
        profile_url="https://www.biochem.cuimc.columbia.edu/research/research-labs/califano-lab",
        notes="Columbia BMB Research Labs listing names Califano Lab and links the department lab page, which names Andrea Califano and Systems Biology Lab. Listing also links http://califano.c2b2.columbia.edu. Roster was not read, so member_count stays null. No PI email is shown on the pages read. accepting_grad_students is null.",
    ),
    lab(
        id="columbia-biochemistry-stephen-goff",
        lab_name="Stephen P. Goff Laboratory",
        pi_name="Stephen P. Goff",
        lab_website="https://microbiology.columbia.edu/goff-lab-home",
        research_summary="Studies replication of Moloney murine leukemia virus and HIV-1.",
        profile_url="https://www.biochem.cuimc.columbia.edu/research/research-labs/goff-lab",
        notes="Columbia BMB Research Labs listing names Goff Lab and links the department lab page, which resolved to the Stephen P. Goff Laboratory homepage. Roster was not read, so member_count stays null. No PI email is shown on the pages read. accepting_grad_students is null.",
    ),
    lab(
        id="columbia-biochemistry-eric-greene",
        lab_name="Greene Lab",
        pi_name="Eric C. Greene",
        pi_email="ecg2108@cumc.columbia.edu",
        lab_website="http://www.thegreenelab.com",
        location="The Greene Lab, 650 W. 168th St. BB536, New York, United States",
        phone="2123422943",
        research_summary="Uses single-molecule optical microscopy to study fundamental interactions between proteins and nucleic acids.",
        profile_url="https://www.biochem.cuimc.columbia.edu/research/research-labs/greene-lab",
        notes="Columbia BMB Research Labs listing names Greene Lab and links the lab site. Lab homepage names Dr. Eric C. Greene and shows ecg2108@cumc.columbia.edu. Roster was not read, so member_count stays null. accepting_grad_students is null.",
    ),
    lab(
        id="columbia-biochemistry-iva-greenwald",
        lab_name="Greenwald Lab",
        pi_name="Iva Greenwald",
        accepting_grad_students=False,
        lab_website="http://www.greenwaldlab.org",
        research_summary="Studies cell-cell interactions, signal transduction, and cell fate specification during C. elegans development, with a focus on LIN-12/Notch.",
        profile_url="https://www.biochem.cuimc.columbia.edu/research/research-labs/greenwald-lab",
        notes="Columbia BMB Research Labs listing names Greenwald Lab and links the lab site. Lab homepage names Iva Greenwald and says the lab is no longer accepting Ph.D. students, so accepting_grad_students is false. The only email on the page is a website-author Gmail address and is not recorded. Roster was not read, so member_count stays null.",
    ),
    lab(
        id="columbia-biochemistry-wayne-hendrickson",
        lab_name="Hendrickson Lab",
        pi_name="Wayne A. Hendrickson",
        lab_website="https://www.biochem.cuimc.columbia.edu/research/research-labs/hendrickson-lab",
        location="701 W. 168th Street, Hammer Building, 5th Floor, HHSC 510, New York, NY 10032",
        research_summary="Focuses on the structure and function of biological molecules.",
        member_count=7,
        member_breakdown="1 PI, 4 associate research scientists, 1 graduate student, 1 executive assistant",
        members_page_url="https://www.biochem.cuimc.columbia.edu/research/research-labs/hendrickson-lab",
        profile_url="https://www.biochem.cuimc.columbia.edu/research/research-labs/hendrickson-lab",
        notes="Columbia BMB Research Labs listing names Hendrickson Lab. Department lab page names Wayne A Hendrickson as Principal Investigator and lists six lab members; PI is included in the count. No PI email is shown. accepting_grad_students is null.",
    ),
    lab(
        id="columbia-biochemistry-barry-honig",
        lab_name="Laboratory of Molecular Biophysics",
        pi_name="Barry Honig",
        pi_email="bh6@cumc.columbia.edu",
        lab_website="http://honig.c2b2.columbia.edu",
        location="Columbia University Irving Medical Center, Department of Systems Biology, 1130 St. Nicholas Avenue, Room 815, NY, NY 10032",
        research_summary="Studies the molecular basis of cell-cell recognition and uses structural information to predict protein function on a genome-wide scale.",
        profile_url="https://www.biochem.cuimc.columbia.edu/research/research-labs/honig-lab",
        notes="Columbia BMB Research Labs listing names Honig Lab and links the lab site. Lab homepage names Barry Honig and Laboratory of Molecular Biophysics, and shows Inquiries:bh6@cumc.columbia.edu. Roster was not read, so member_count stays null. accepting_grad_students is null.",
    ),
    lab(
        id="columbia-biochemistry-eric-kandel",
        lab_name="Kandel Lab",
        pi_name="Eric Kandel",
        lab_website="https://www.biochem.cuimc.columbia.edu/research/research-labs/kandel-lab",
        location="3227 Broadway, Mail Code MC9874, New York, NY 10027",
        research_summary="Studies explicit memory storage in mice and implicit memory storage in the snail Aplysia.",
        member_count=10,
        member_breakdown="1 PI, 2 admin, 7 other lab members",
        members_page_url="https://www.biochem.cuimc.columbia.edu/research/research-labs/kandel-lab",
        profile_url="https://www.biochem.cuimc.columbia.edu/research/research-labs/kandel-lab",
        notes="Columbia BMB Research Labs listing names Kandel Lab. Department lab page names Eric Kandel as Principal Investigator and lists nine lab members including two admin names; PI is included in the count. No PI email is shown. accepting_grad_students is null.",
    ),
]


def load(stem: str) -> dict:
    return json.loads((ROOT / "data" / "sources" / f"{stem}.json").read_text())


def dump(stem: str, data: dict) -> None:
    path = ROOT / "data" / "sources" / f"{stem}.json"
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def merge_labs(existing: list[dict], additions: list[dict]) -> list[dict]:
    by_id = {row["id"]: row for row in existing}
    out = list(existing)
    for row in additions:
        if row["id"] in by_id:
            if row["id"] in PRIOR_NYC_IDS:
                raise SystemExit(f"refusing to rewrite prior NYC lab {row['id']}")
            continue
        out.append(row)
    return out


def update_targets() -> None:
    path = ROOT / "data" / "targets.csv"
    raw = path.read_bytes()
    if b"\r\n" not in raw:
        raise SystemExit("targets.csv is no longer CRLF; refusing to rewrite")
    text = raw.decode("utf-8")
    old = 'rockefeller-university,The Rockefeller University,university,The Rockefeller University,New York,https://www.rockefeller.edu/,https://www.rockefeller.edu/our-scientists/heads-of-laboratories/,,checked,1,"PI-led labs: lab name, PI, email, lab admin, lab site, member count, join page",new-york-2026-12-29,"Partial: 8 named laboratories recorded from the official Heads of Laboratories listing, scientist profiles, and lab sites. Listing says 72 biomedical laboratories; remaining Rockefeller labs not collected.",partial'
    new = 'rockefeller-university,The Rockefeller University,university,The Rockefeller University,New York,https://www.rockefeller.edu/,https://www.rockefeller.edu/our-scientists/heads-of-laboratories/,,checked,1,"PI-led labs: lab name, PI, email, lab admin, lab site, member count, join page",new-york-2026-12-29,"Partial: 29 named laboratories recorded from the official Heads of Laboratories listing and scientist profiles. Listing says 72 biomedical laboratories; remaining Rockefeller labs not collected. A. James Hudspeth was not recorded because the profile shows 1945-2025.",partial'
    if old in text:
        text = text.replace(old, new, 1)
    elif new not in text:
        raise SystemExit("rockefeller target row not found for update")
    additions = [
        'msk-research-labs,Memorial Sloan Kettering Research Labs,hospital,Memorial Sloan Kettering Cancer Center,New York,https://www.mskcc.org/research-areas/labs,https://www.mskcc.org/research-areas/labs,,checked,1,"PI-led labs: lab name, PI, email, lab admin, lab site, member count, join page",new-york-2026-12-29,"Partial: 10 named labs recorded from page 1 of the official Research Labs listing. Listing reports 183 faculty members across 19 pages; remaining MSK labs not collected.",partial',
        'mount-sinai-pharmacology,Mount Sinai Pharmacological Sciences Laboratories,university-department,Icahn School of Medicine at Mount Sinai,New York,https://icahn.mssm.edu/about/departments/pharmacological-sciences/laboratories,https://icahn.mssm.edu/about/departments/pharmacological-sciences/laboratories,,checked,1,"PI-led labs: lab name, PI, email, lab admin, lab site, member count, join page",new-york-2026-12-29,"Partial: 14 named laboratories recorded from the official pharmacology laboratories listing and lab sites. Other Mount Sinai departments and unread pharmacology lab sites not collected.",partial',
        'weill-cornell-pathology,Weill Cornell Pathology Research Laboratories,university-department,Weill Cornell Medicine,New York,https://pathology.weill.cornell.edu/research/research-laboratories,https://pathology.weill.cornell.edu/research/research-laboratories,,checked,1,"PI-led labs: lab name, PI, email, lab admin, lab site, member count, join page",new-york-2026-12-29,"Partial: 8 named laboratories recorded from the official Pathology Research Laboratories listing. Remaining pathology labs and other Weill Cornell units not collected.",partial',
        'columbia-biochemistry,Columbia Biochemistry and Molecular Biophysics,university-department,Columbia University Irving Medical Center,New York,https://www.biochem.cuimc.columbia.edu/research-labs,https://www.biochem.cuimc.columbia.edu/research-labs,,checked,1,"PI-led labs: lab name, PI, email, lab admin, lab site, member count, join page",new-york-2026-12-29,"Partial: 7 named labs recorded from the official Research Labs listing and lab pages. Remaining BMB labs not collected. Fitzpatrick lab page closed the connection; Frank lab page returned 404.",partial',
        'cuny-asrc,CUNY Advanced Science Research Center,university,City University of New York,New York,https://asrc.gc.cuny.edu/,https://asrc.gc.cuny.edu/our-people/faculty-facility-directors/,,checked,1,"PI-led labs: lab name, PI, email, lab admin, lab site, member count, join page",new-york-2026-12-29,"Partial: official faculty-facility-directors and directory pages timed out in Playwright after thin HTTP responses. No CUNY labs recorded. Not bypassed.",partial',
    ]
    if not text.endswith("\r\n"):
        text += "\r\n"
    for row in additions:
        if row.split(",", 1)[0] + "," not in text:
            text += row + "\r\n"
    path.write_bytes(text.encode("utf-8"))


def update_regions() -> None:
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
                "Partial: Gronk NYC batch 3 added 60 named labs from Rockefeller, MSK, Mount Sinai, "
                "Weill Cornell Pathology and Columbia BMB, for 92 NYC labs total. "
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


def update_readme() -> None:
    path = ROOT / "README.md"
    text = path.read_text()
    old = (
        "Gronk claimed New York on 2026-12-29 (`data/expansion/new-york/2026-12-29/claim-receipt.json`) "
        "and first completed a bounded five-lab functionality pilot. A second bounded pass then added 27 "
        "named labs from official Cornell Tech, Columbia CS, NYU Tandon and Rockefeller pages, for 32 NYC "
        "labs total. New partial targets are `cornell-tech`, `nyu-computer-science`, `columbia-computer-science`, "
        "`nyu-tandon` and `rockefeller-university`. Before the NYC work: 7,071 labs, 668 source files, 778 targets. "
        "After the five-lab pilot: 7,076 labs, 671 source files, 781 targets. After batch 2: 7,103 labs, 673 "
        "source files, 783 targets. Boston/Cambridge 7,003 and Washington–Baltimore 68 records are unchanged. "
        "Join/contact pages and lab recruiting statements are recorded where shown and are not treated as "
        "verified current vacancies. Unknown counts stay null. New York remains in-progress/partial. Remaining "
        "work includes the rest of Cornell Tech, NYU CS, Columbia CS, NYU Tandon, Rockefeller, other NYC "
        "institutions, and field-level review. See `data/expansion/new-york/2026-12-29/` and "
        "`scripts/collect_nyc_batch2.py` / `scripts/validate_nyc_batch2.py`."
    )
    new = (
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
    if old not in text:
        if "batch 3" in text and "7,163 labs" in text:
            return
        raise SystemExit("README national New York paragraph not found for update")
    path.write_text(text.replace(old, new, 1))


def main() -> None:
    rockefeller = load("rockefeller-university")
    prior_ids = [row["id"] for row in rockefeller["labs"]]
    for expected in (
        "rockefeller-university-gregory-alushin",
        "rockefeller-university-elizabeth-campbell",
    ):
        if expected not in prior_ids:
            raise SystemExit(f"prior Rockefeller lab missing: {expected}")
    rockefeller["labs"] = merge_labs(rockefeller["labs"], ROCKEFELLER_LABS)
    rockefeller["listing_urls"] = list(dict.fromkeys(rockefeller["listing_urls"] + [
        "https://www.rockefeller.edu/our-scientists/heads-of-laboratories/",
    ]))
    dump("rockefeller-university", rockefeller)
    dump("msk-research-labs", {
        "id": "msk-research-labs",
        "institution": "Memorial Sloan Kettering Cancer Center",
        "unit": "Research Labs",
        "city": "New York, NY",
        "checked_on": CHECKED_ON,
        "listing_urls": ["https://www.mskcc.org/research-areas/labs"],
        "labs": MSK_LABS,
        "non_lab_people": [],
    })
    dump("mount-sinai-pharmacology", {
        "id": "mount-sinai-pharmacology",
        "institution": "Icahn School of Medicine at Mount Sinai",
        "unit": "Department of Pharmacological Sciences",
        "city": "New York, NY",
        "checked_on": CHECKED_ON,
        "listing_urls": ["https://icahn.mssm.edu/about/departments/pharmacological-sciences/laboratories"],
        "labs": SINAI_LABS,
        "non_lab_people": [],
    })
    dump("weill-cornell-pathology", {
        "id": "weill-cornell-pathology",
        "institution": "Weill Cornell Medicine",
        "unit": "Department of Pathology and Laboratory Medicine",
        "city": "New York, NY",
        "checked_on": CHECKED_ON,
        "listing_urls": ["https://pathology.weill.cornell.edu/research/research-laboratories"],
        "labs": WEILL_LABS,
        "non_lab_people": [],
    })
    dump("columbia-biochemistry", {
        "id": "columbia-biochemistry",
        "institution": "Columbia University",
        "unit": "Department of Biochemistry and Molecular Biophysics",
        "city": "New York, NY",
        "checked_on": CHECKED_ON,
        "listing_urls": ["https://www.biochem.cuimc.columbia.edu/research-labs"],
        "labs": COLUMBIA_LABS,
        "non_lab_people": [],
    })
    update_targets()
    update_regions()
    update_readme()
    added = len(ROCKEFELLER_LABS) + len(MSK_LABS) + len(SINAI_LABS) + len(WEILL_LABS) + len(COLUMBIA_LABS)
    print(f"rockefeller-university labs: {len(rockefeller['labs'])}")
    print(f"msk-research-labs labs: {len(MSK_LABS)}")
    print(f"mount-sinai-pharmacology labs: {len(SINAI_LABS)}")
    print(f"weill-cornell-pathology labs: {len(WEILL_LABS)}")
    print(f"columbia-biochemistry labs: {len(COLUMBIA_LABS)}")
    print(f"batch-3 additions: {added}")


if __name__ == "__main__":
    main()
