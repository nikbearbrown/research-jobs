#!/usr/bin/env python3
"""Install the reviewed New York batch-2 lab records into source files.

Facts below were read from official pages cached by scripts/fetch.py on
2026-12-29. Unknown fields stay null. This script does not fetch pages.

Run from the repo root:
    python3 scripts/install_nyc_batch2.py
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHECKED_ON = "2026-12-29"
PILOT_IDS = {
    "cornell-tech-mor-naaman",
    "nyu-computer-science-kenneth-perlin",
    "nyu-computer-science-daniele-panozzo",
    "columbia-computer-science-elias-bareinboim",
    "columbia-computer-science-brian-smith",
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


CORNELL_LABS = [
    lab(
        id="cornell-tech-thijs-roumen",
        lab_name="Matter of Tech Lab",
        pi_name="Thijs Roumen",
        pi_title="Assistant Professor",
        pi_email="thijs.roumen@cornell.edu",
        lab_website="https://www.matteroftechlab.org/",
        location="Tata Innovation Center, 11 E Loop Rd, New York, NY 10044",
        research_summary="Studies digital fabrication tools that let non-experts build on shared models, including portability, remixing, and hardware troubleshooting.",
        member_count=10,
        member_breakdown="1 PI, 1 postdoc, 8 PhD students",
        members_page_url="https://www.matteroftechlab.org/",
        join_page_url="https://www.matteroftechlab.org/",
        join_notes="Lab homepage Applications section asks PhD applicants to use a form and apply through Cornell Information Science or Computer Science. Master's and intern inquiries use a separate form. No dated vacancy census is shown.",
        profile_url="https://tech.cornell.edu/people/thijs-roumen/",
        notes="Cornell Tech profile says Roumen directs the Matter of Tech lab and links Lab Website https://www.matteroftechlab.org/. Profile title Assistant Professor, Jacobs Technion-Cornell Institute; email thijs.roumen@cornell.edu. Homepage lists Team then Alumni; alumni excluded. Three PhD students are marked co-advised and are included because the Team list presents them as current members. Lab contact email is a Gmail address and is not recorded as pi_email. Guessed /team URL returned 404. accepting_grad_students is null because the Applications text is a general recruiting note, not a current-cycle yes/no.",
    ),
    lab(
        id="cornell-tech-angelique-taylor",
        lab_name="Artificial Intelligence and Robotics Lab (AIRLab)",
        pi_name="Angelique Taylor",
        pi_title="Andrew H. and Ann R. Tisch Assistant Professor",
        pi_email="amt298@cornell.edu",
        lab_website="https://liquetaylor.wixstudio.com/airlab",
        location="Cornell Tech, 2 West Loop Road, New York, NY 10044",
        research_summary="Designs robots, AI, and augmented-reality systems that work with human teams in safety-critical settings such as healthcare.",
        member_count=14,
        member_breakdown="1 PI, 1 postdoc, 5 PhD students, 4 master's students, 3 undergraduate students",
        members_page_url="https://liquetaylor.wixstudio.com/airlab/people",
        join_page_url="https://www.angeliquemtaylor.com/",
        join_notes="Personal site AIRLab Recruitment section asks prospective PhD students to include Taylor's name on the Cornell PhD application and links an Apply Online form. No dated vacancy census is shown.",
        profile_url="https://tech.cornell.edu/people/angelique-taylor/",
        notes="Cornell Tech profile says Taylor directs AIRLab and links Website https://www.angeliquemtaylor.com/. Personal site links AIRLab to https://liquetaylor.wixstudio.com/airlab and also to https://sites.coecis.cornell.edu/ataylor/home/. People page lists current members then AIRLab Alumni; alumni excluded. Guessed /airlab path on angeliquemtaylor.com returned 404. accepting_grad_students is null.",
    ),
]

COLUMBIA_LABS = [
    lab(
        id="columbia-computer-science-zishen-wan",
        lab_name="Wan Lab",
        pi_name="Zishen Wan",
        pi_title="Assistant Professor of Computer Science",
        pi_email="zishen.wan@columbia.edu",
        lab_website="https://wan-research-group.github.io/",
        location="522 CSB, Columbia University, New York, NY",
        phone="857-999-6367",
        research_summary="Builds computing systems for emerging AI workloads and develops agentic AI methods that design and verify computing systems.",
        join_page_url="https://wan-research-group.github.io/join.html",
        join_notes="Join page states 2-3 fully funded PhD positions for Fall 2027, applications due December 2026, and asks applicants to apply to Columbia CS or EE and mention Prof. Zishen Wan. This is a recruiting statement, not an independently verified vacancy census.",
        profile_url="https://zishenwan.github.io/",
        notes="Columbia CS labs listing names Wan Lab and links https://www.cs.columbia.edu/labs/wan-lab/, which rendered empty. Faculty listing: Assistant Professor of Computer Science, office 522 CSB, phone 857-999-6367, email zishen.wan@columbia.edu, and personal site https://zishenwan.github.io/ which links Wan Lab. People page shows no named roster, so member_count stays null. Department lab page was not used as a roster. Columbia /wp-json/ was not used.",
    ),
]

TANDON_LABS = [
    lab(
        id="nyu-tandon-julian-togelius",
        lab_name="Game Innovation Lab",
        pi_name="Julian Togelius",
        pi_title="Director / Associate Professor",
        lab_website="https://game.engineering.nyu.edu/",
        location="NYU Tandon School of Engineering, 370 Jay Street, Room 612, Brooklyn, NY",
        admin_email="gameinnovationlab@nyu.edu",
        research_summary="Studies technical and engineering problems in games and simulations, including game AI, procedural content generation, and player modeling.",
        member_count=9,
        member_breakdown="1 director, 1 sys-admin / project advisor, 7 PhD students",
        members_page_url="https://game.engineering.nyu.edu/about/",
        join_page_url="https://game.engineering.nyu.edu/about/",
        join_notes="About page says NYU students interested in research should contact a faculty member on the People list, and outside organizations should write to GameInnovationLab@nyu.edu. No dated vacancy is shown.",
        notes="NYU Tandon labs-and-groups listing names Game Innovation Lab and links http://game.engineering.nyu.edu/. About page People section names Julian Togelius as Director / Associate Professor and lists the other current names used for the count. No PI email is shown on the pages read. Lab email is recorded as admin_email. accepting_grad_students is null.",
    ),
    lab(
        id="nyu-tandon-chen-feng",
        lab_name="AI4CE Lab",
        pi_name="Chen Feng",
        pi_title="Associate Professor at NYU",
        pi_email="cfeng@nyu.edu",
        lab_website="https://ai4ce.github.io/",
        location="NYU Center for Robotics and Embodied Intelligence (CREO), 370 Jay Street, Brooklyn, NY 11201",
        research_summary="Develops algorithms and systems that help intelligent agents understand and interact with materials and humans in unstructured environments.",
        member_count=28,
        member_breakdown="1 faculty, 3 postdoctoral fellows and research partners, 12 PhD students, 8 MS students, 4 undergraduates",
        members_page_url="https://ai4ce.github.io/people",
        join_page_url="https://ai4ce.github.io/openings",
        join_notes="Openings page asks interested people to fill in a form rather than email the PI. It says the lab does not currently have funding for postdoctoral researchers, and that the PI advises PhD students from several NYU units. This is a recruiting page, not a dated vacancy census.",
        notes="Tandon labs listing names AI4CE Lab and links https://ai4ce.github.io/. People page states Current 28 and lists Faculty, Postdoctoral Fellows & Research Partners, Ph.D. Students, M.S. Students, and Undergraduates; Ph.D. Alumni and Alumni are excluded. Count uses the page's Current 28, which includes Bilal Sher listed as Founder and CEO of Building Diagnostic Robotics under research partners. Contact page writes the email as 'cfeng at nyu dot edu'. accepting_grad_students is null.",
    ),
    lab(
        id="nyu-tandon-aziza-almanakly",
        lab_name="ALMA Lab",
        pi_name="Aziza Almanakly",
        pi_title="Assistant Professor, Electrical and Computer Engineering",
        pi_email="aa5258@nyu.edu",
        lab_website="https://alma.engineering.nyu.edu/",
        location="NYU Tandon School of Engineering, 370 Jay Street, Brooklyn, NY 11201",
        research_summary="Uses superconducting circuits to study microwave quantum optics and to build quantum sensing and interconnect tools.",
        member_count=4,
        member_breakdown="1 PI, 2 PhD students, 1 undergraduate student",
        members_page_url="https://alma.engineering.nyu.edu/team",
        join_page_url="https://alma.engineering.nyu.edu/join",
        join_notes="Join page asks prospective students and researchers to contact Professor Aziza Almanakly with research interests and experience. No dated vacancy is shown.",
        notes="Tandon labs listing names ALMA Lab and links https://alma.engineering.nyu.edu/. Team page lists Principal Investigator, Graduate Students, and Undergraduates. accepting_grad_students is null.",
    ),
    lab(
        id="nyu-tandon-justin-bui",
        lab_name="Bui Lab",
        pi_name="Justin C. Bui",
        pi_title="Assistant Professor of Chemical Engineering",
        pi_email="justinbui@nyu.edu",
        lab_website="https://www.builabnyu.com/",
        location="6 MetroTech Center, Brooklyn, NY 11201",
        research_summary="Develops electrochemical technologies for clean chemical synthesis and environmental remediation, combining experiment, modeling, and automation.",
        member_count=14,
        member_breakdown="1 PI, 3 postdoctoral researchers, 6 PhD students, 2 master's students, 2 undergraduate students",
        members_page_url="https://www.builabnyu.com/about.html",
        join_page_url="https://www.builabnyu.com/about.html#join",
        join_notes="Team page Join section says PhD students apply through NYU Tandon Chemical and Biomolecular Engineering and may email Justin; postdocs and NYU undergraduates or MS students may also write. No dated vacancy census is shown.",
        notes="Tandon labs listing names Bui Lab and links https://www.builabnyu.com/. Team page sections used: Principal Investigator, Postdoctoral Researchers, PhD Students, Master's Students, Undergraduate Students. Alumni excluded. Contact page email is Cloudflare-obfuscated and decodes to justinbui@nyu.edu. accepting_grad_students is null.",
    ),
    lab(
        id="nyu-tandon-yuki-miura",
        lab_name="Climate, Energy, and Risk Analytics (CERA) Lab",
        pi_name="Yuki Miura",
        pi_title="Assistant Professor",
        pi_email="yuki.miura@nyu.edu",
        lab_website="https://yukimiura.org/",
        location="370 Jay Street, 13th Floor, Brooklyn, NY 11201",
        research_summary="Combines physics-based modeling, machine learning, and optimization to study how extreme events disrupt infrastructure and which investments reduce losses.",
        member_count=14,
        member_breakdown="1 PI, 2 PhD students, 2 visiting PhD students, 1 visiting student, 1 visiting scholar, 2 undergraduate students, 5 master's students",
        members_page_url="https://yukimiura.org/group/",
        join_page_url="https://yukimiura.org/join-us/",
        join_notes="Join Us page says the lab is looking for PhD students, postdocs, visiting MS/PhD students, and undergraduate/MS interns, and describes application materials. No dated vacancy census is shown.",
        profile_url="https://yukimiura.org/investigator/",
        notes="Tandon labs listing names CERA Lab, directed by Assistant Professor Yuki Miura, and links the lab site. Group page lists current sections then Alumni; alumni excluded. Postdoc Researchers heading has no names. Email on the page is written reversed as 'ude.uyn@aruim.ikuy' and is recorded in conventional order. accepting_grad_students is null.",
    ),
    lab(
        id="nyu-tandon-chinmay-hegde",
        lab_name="DICE Lab",
        pi_name="Chinmay Hegde",
        pi_title="Associate Professor at NYU Tandon",
        pi_email="chinmay.h@nyu.edu",
        lab_website="https://chinmayhegde.github.io/lab/",
        research_summary="Studies theoretical and applied deep learning and machine learning in engineering.",
        member_count=3,
        member_breakdown="1 PI, 2 PhD students",
        members_page_url="https://chinmayhegde.github.io/lab/",
        join_notes="Lab page Open positions text says the PI would look to recruit 1 or 2 PhD students in the 2025-2026 application cycle. That cycle is past as of the 2026-12-29 check, so it is not treated as a current opening.",
        profile_url="https://chinmayhegde.github.io/",
        notes="Tandon labs listing names the Data, Intelligence and Computation in Engineering (DICE) Lab, led by Associate Professor Chinmay Hegde. Lab page Current members lists two PhD students; Alumni excluded. Page also notes a sabbatical until August 2026. No separate join URL was recorded. accepting_grad_students is null.",
    ),
    lab(
        id="nyu-tandon-justin-cappos",
        lab_name="Secure Systems Laboratory (SSL)",
        pi_name="Justin Cappos",
        pi_title="Professor and Lab Director",
        pi_email="jcappos@nyu.edu",
        lab_website="https://ssl.engineering.nyu.edu/",
        phone="(646) 997 3116",
        research_summary="Builds practical open-source systems that improve software-update, supply-chain, and systems security at scale.",
        member_count=17,
        member_breakdown="1 faculty, 3 postdocs, 6 PhD students, 2 undergraduate students, 4 master's students, 1 high school student",
        members_page_url="https://ssl.engineering.nyu.edu/people",
        join_page_url="https://ssl.engineering.nyu.edu/collaborate",
        join_notes="Lab site has a Collaborate page. No dated vacancy census was recorded from that page.",
        profile_url="https://ssl.engineering.nyu.edu/personalpages/jcappos/",
        notes="Tandon labs listing names Secure Systems Laboratory under Professor Justin Cappos. People page sections Faculty, Postdocs, PhD Students, and Other Students were counted; alumni are linked separately and excluded. Cappos homepage shows jcappos@nyu.edu and (646) 997 3116; title there is Professor, Computer Science & Engineering. accepting_grad_students is null.",
    ),
    lab(
        id="nyu-tandon-liam-holt",
        lab_name="Holt Lab",
        pi_name="Liam Holt",
        pi_title="Associate Professor",
        lab_website="https://www.liamholtlab.org/",
        location="435 East 30th Street, New York, NY 10016",
        phone="646-501-4599",
        research_summary="Studies how mechanical compression and molecular crowding affect cell biology and diseases such as cancer, aging, and neurodegeneration.",
        member_count=11,
        member_breakdown="1 PI, 6 postdocs, 3 graduate students, 1 scientific programmer",
        members_page_url="https://www.liamholtlab.org/people-1",
        join_page_url="https://www.liamholtlab.org/contact",
        join_notes="Contact/Join page asks prospective graduate students to apply to the NYU Vilcek graduate program and postdocs to use the contact form. No dated vacancy census is shown.",
        notes="Tandon labs listing names Holt Lab and links https://www.liamholtlab.org/. People page lists current titled members then ALUMINATI; alumni excluded. Nongyun Wang is named immediately before the alumni heading with no role and is not counted. Lab email is a Gmail address and is not recorded as pi_email. accepting_grad_students is null.",
    ),
    lab(
        id="nyu-tandon-todd-hudson",
        lab_name="Hudson Lab",
        pi_name="Todd E. Hudson",
        pi_title="Professor of Physical Medicine and Rehabilitation",
        lab_website="https://www.hudsonlab.org/",
        research_summary="Develops biomarkers and Bayesian models of sensory and motor control, including eye and arm movements in healthy and disease states.",
        notes="Tandon labs listing names Hudson Lab and links https://www.hudsonlab.org/. Lab homepage names Todd E. Hudson and describes NYU Grossman and Tandon appointments. No roster, email, phone, or join page was shown on the pages read, so those fields stay null.",
    ),
    lab(
        id="nyu-tandon-hao-su",
        lab_name="Biomechatronics and Intelligent Robotics Lab",
        pi_name="Hao Su",
        pi_title="Associate Professor of Biomedical Engineering",
        pi_email="hao.su@nyu.edu",
        lab_website="https://haosu-robotics.github.io/index.html",
        location="Office: 6 Metrotech Center, Brooklyn; Lab: 370 Jay St, 1st floor, Brooklyn",
        research_summary="Develops mechatronic and learning-based robots for surgery, humanoid manipulation, and exoskeletons.",
        member_count=22,
        member_breakdown="1 faculty, 14 graduate students, 7 undergraduate students",
        members_page_url="https://haosu-robotics.github.io/people.html",
        join_page_url="https://haosu-robotics.github.io/joining.html",
        join_notes="Opportunities page invites applications for funded PhD and postdoc positions. No dated vacancy census is shown.",
        profile_url="https://engineering.nyu.edu/faculty/hao-su",
        notes="Tandon labs listing names Biomechatronics and Intelligent Robotics Lab and links the lab site. People page lists Faculty, Graduate Students, and Undergraduate Students, then Lab Alumni; alumni excluded. Several undergraduates are listed with NC State or Duke affiliations and are counted because the page presents them as current undergraduate students. Email is written as 'hao.su at nyu.edu'. accepting_grad_students is null.",
    ),
    lab(
        id="nyu-tandon-teresa-davoli",
        lab_name="Davoli Lab",
        pi_name="Teresa Davoli",
        pi_title="Associate Professor, Institute for Systems Genetics, Department of Biochemistry and Molecular Pharmacology",
        pi_email="teresa.davoli@nyulangone.org",
        lab_website="https://www.davolilab.com/",
        location="Institute for Systems Genetics, NYU School of Medicine, 435 East 30th Street, New York, NY 10016",
        research_summary="Studies the causes and consequences of aneuploidy in cancer, including effects on therapy response.",
        member_count=25,
        member_breakdown="1 PI, 1 research assistant professor, 3 senior scientists, 2 postdoctoral fellows, 6 PhD or MD-PhD candidates, 2 research associates, 10 undergraduate student interns",
        members_page_url="https://www.davolilab.com/team",
        join_page_url="https://www.davolilab.com/open-positions",
        join_notes="Open Positions page says the lab currently has two positions open for postdoctoral researchers or senior scientists and gives Teresa Davoli's email. This is a lab posting statement, not an independently verified vacancy census.",
        notes="Tandon labs listing names Davoli Lab and links https://www.davolilab.com. Team page lists current members then Alumni and Collaborators; those two sections are excluded. Pooja Vikraman is listed as co-mentored by the Davoli and Holt labs and is counted on this roster because the Davoli Team page lists her as a current member. accepting_grad_students is null.",
    ),
    lab(
        id="nyu-tandon-constantine-kontokosta",
        lab_name="Urban Intelligence Lab",
        pi_name="Constantine E. Kontokosta",
        pi_title="Professor of Urban Science and Planning",
        lab_website="http://www.urbanintelligencelab.org/",
        location="370 Jay Street, 12th Floor, Brooklyn, NY 11201",
        research_summary="Uses data science and urban science to study climate resilience, housing, mobility, and neighborhood dynamics with public-sector partners.",
        member_count=6,
        member_breakdown="1 director, 1 research scientist / lab manager, 3 research fellows or PhD candidates, 1 undergraduate research assistant",
        members_page_url="http://www.urbanintelligencelab.org/team-2",
        join_notes="Lab homepage says specific openings will be posted when available and welcomes inquiries from students and researchers. No dated vacancy is shown.",
        notes="Tandon labs listing names Urban Intelligence Lab and links http://www.urbanintelligencelab.org/. Team page lists Kontokosta as director. Yuan Lai is listed but his bio says he is an Assistant Professor at Tsinghua University, so he is excluded from the count. No email is shown. accepting_grad_students is null.",
    ),
    lab(
        id="nyu-tandon-elza-erkip",
        lab_name="Communication and Information Theory (CommIT) Group",
        pi_name="Elza Erkip",
        pi_title="Institute Professor, Department of Electrical and Computer Engineering",
        pi_email="elza@nyu.edu",
        lab_website="https://wp.nyu.edu/elza_erkip/",
        location="370 Jay Street, 9th Floor, Brooklyn, NY 11201",
        research_summary="Studies theoretical foundations and designs of wireless and social networks using information theory, communication theory, and machine learning.",
        member_count=4,
        member_breakdown="1 faculty, 3 PhD students",
        members_page_url="https://wp.nyu.edu/elza_erkip/group-members/current-members/",
        notes="Tandon labs listing names the CommIT Group led by Professor Elza Erkip and links the lab site. Current Members page lists Faculty and Ph.D. Students; Former Members were not counted. wp.nyu.edu Crawl-delay 30 was honored. No join page was recorded. accepting_grad_students is null.",
    ),
    lab(
        id="nyu-tandon-ryan-hartman",
        lab_name="Hartman Research Laboratory",
        pi_name="Ryan L. Hartman",
        pi_title="Full Professor",
        pi_email="ryan.hartman@nyu.edu",
        lab_website="https://wp.nyu.edu/hartmanlab/",
        location="6 Metrotech Center, Brooklyn, NY 11201",
        phone="+1 (646) 997-3958",
        research_summary="Studies chemical reaction engineering, continuous-flow microreactors, and machine-learning methods for faster reaction discovery.",
        join_page_url="https://wp.nyu.edu/hartmanlab/",
        join_notes="Lab homepage posts a Postdoctoral Associate Position Opening and links an Interfolio application. This is a lab posting statement, not an independently verified vacancy census.",
        notes="Tandon labs listing names Hartman Research Lab and links the lab site. Current Members listing is paginated and member cards show last-updated dates from 2021 to 2024, so a complete current roster was not established and member_count stays null. wp.nyu.edu Crawl-delay 30 was honored. accepting_grad_students is null.",
    ),
    lab(
        id="nyu-tandon-rumi-chunara",
        lab_name="Chunara Lab",
        pi_name="Rumi Chunara",
        pi_title="Associate Professor, NYU Computer Science & Engineering, NYU School of Global Public Health",
        lab_website="https://wp.nyu.edu/chunaralab/",
        research_summary="Develops computational and statistical methods that acquire and use data to improve population-level public health.",
        member_count=5,
        member_breakdown="1 PI, 4 PhD students",
        members_page_url="https://wp.nyu.edu/chunaralab/people/",
        profile_url="https://rumichunara.github.io/",
        notes="Tandon labs listing names Chunara Lab and links the lab site. People page lists Chunara and four PhD students, then Alumni; alumni excluded. Lab homepage points readers to http://healthdatasci.org for the Center for Health Data Science; that center site was not used as the lab roster. No email is shown on the pages read. wp.nyu.edu Crawl-delay 30 was honored. accepting_grad_students is null.",
    ),
    lab(
        id="nyu-tandon-eugene-vinitsky",
        lab_name="EMERGE Lab",
        pi_name="Eugene Vinitsky",
        lab_website="https://emerge-lab.github.io/",
        research_summary="Develops learning, simulation, and data methods for capable and safe multi-agent systems in autonomy and transportation.",
        member_count=12,
        member_breakdown="1 PI, 7 PhD students, 2 master's students, 1 research assistant",
        members_page_url="https://emerge-lab.github.io/team",
        join_page_url="https://emerge-lab.github.io/prospective-members",
        join_notes="Prospective Members page asks applicants to apply to NYU CUE or Transportation Engineering and mention Eugene Vinitsky, and says he can co-supervise CSE students at Tandon. No dated vacancy census is shown.",
        notes="Tandon labs listing names Emerge Lab and links https://emerge-lab.github.io. Team page lists Current Lab Members then Graduated Students and Past Visitors; those later sections are excluded. Lab homepage excerpt read here does not itself name NYU; the Tandon listing and prospective-members page tie the lab to NYU Tandon. No PI title or email is shown on the pages read. accepting_grad_students is null.",
    ),
]

ROCKEFELLER_LABS = [
    lab(
        id="rockefeller-university-gregory-alushin",
        lab_name="Laboratory of Structural Biophysics and Mechanobiology",
        pi_name="Gregory M. Alushin",
        pi_title="Associate Professor",
        lab_website="http://alushinlab.rockefeller.edu/",
        location="1230 York Avenue, New York, NY 10065",
        research_summary="Studies how forces regulate protein structure and function, including how cells sense mechanical cues.",
        profile_url="https://www.rockefeller.edu/our-scientists/heads-of-laboratories/1154-gregory-m-alushin",
        notes="Rockefeller Heads of Laboratories listing names Gregory M. Alushin and this laboratory. Profile links Lab website http://alushinlab.rockefeller.edu/. Lab homepage loaded; /people/ and /joinus/ returned ERR_CONNECTION_CLOSED and were not bypassed, so member_count and join fields stay null. No PI email is shown on the Rockefeller profile.",
    ),
    lab(
        id="rockefeller-university-cori-bargmann",
        lab_name="Lulu and Anthony Wang Laboratory of Neural Circuits and Behavior",
        pi_name="Cori Bargmann",
        pi_title="Torsten N. Wiesel Professor",
        pi_email="cori@rockefeller.edu",
        lab_website="https://www.rockefeller.edu/research/2232-bargmann-laboratory/",
        location="1230 York Ave., New York, NY 10065",
        research_summary="Studies how genes, experience, and neural circuits generate and modify behavior in C. elegans.",
        member_count=15,
        member_breakdown="1 PI, 2 research associates, 4 postdoctoral associates, 2 biomedical fellows, 2 graduate fellows, 1 temporary helper, 1 laboratory manager, 1 research specialist, 1 laboratory technician",
        members_page_url="https://www.rockefeller.edu/research/bargmann-laboratory/189154-lab-members",
        join_page_url="https://www.rockefeller.edu/research/2232-bargmann-laboratory/",
        join_notes="Lab page describes postdoctoral application materials and graduate admission through the David Rockefeller Graduate Program and the Tri-Institutional MD-PhD program. No dated vacancy census is shown.",
        profile_url="https://www.rockefeller.edu/our-scientists/heads-of-laboratories/958-cori-bargmann",
        notes="Rockefeller Heads of Laboratories listing names Cori Bargmann and this laboratory. Lab Members page lists the current names used for the count. Lab page shows cori@rockefeller.edu. accepting_grad_students is null.",
    ),
    lab(
        id="rockefeller-university-paul-bieniasz",
        lab_name="Laboratory of Retrovirology",
        pi_name="Paul Bieniasz",
        pi_title="Purnell W. Choppin Professor",
        lab_website="https://www.bieniasz-hatziioannou.org/",
        location="The Rockefeller University, 1230 York Avenue, New York, NY 10065",
        research_summary="Studies how host genes influence virus replication, with emphasis on immunodeficiency viruses and related host defenses.",
        member_count=22,
        member_breakdown="1 head of lab, 1 research professor, 1 lab manager, 1 administrator, 1 lab helper, 5 research assistants, 2 research associates, 1 senior research associate, 2 PhD or MD/PhD candidates, 5 postdoctoral associates, 1 clinical fellow",
        members_page_url="https://www.bieniasz-hatziioannou.org/lab-members",
        join_page_url="https://www.bieniasz-hatziioannou.org/contact-us",
        profile_url="https://www.rockefeller.edu/our-scientists/heads-of-laboratories/956-paul-bieniasz",
        notes="Rockefeller Heads of Laboratories listing names Paul Bieniasz and Laboratory of Retrovirology, and the profile links the lab website. Lab members page lists Paul Bieniasz as Head of Lab and Theodora Hatziioannou as Research Professor; both are counted with the other current names. Alumni are on a separate page and excluded. No PI email is shown on the Rockefeller profile or lab pages read. accepting_grad_students is null.",
    ),
    lab(
        id="rockefeller-university-kivanc-birsoy",
        lab_name="Laboratory of Metabolic Regulation and Genetics",
        pi_name="Kivanç Birsoy",
        pi_title="Joseph L. Goldstein Professor",
        lab_website="http://birsoylab.rockefeller.edu/",
        location="1230 York Ave, New York, NY 10065",
        phone="(212) 327-7874",
        research_summary="Studies how cells sense and use nutrients, including metabolic pathways that support cancer growth.",
        members_page_url="http://birsoylab.rockefeller.edu/team-3-1",
        profile_url="https://www.rockefeller.edu/our-scientists/heads-of-laboratories/1120-kivanc-birsoy",
        notes="Rockefeller Heads of Laboratories listing names Kivanç Birsoy and this laboratory. Lab homepage shows the York Avenue address and a partial phone '(212) 327-7874'. Team page lists current names and Alumni, but Gokhan Unlu appears both in the current team and under Alumni as Postdoc 2019-2026, so a reliable current count was not recorded. No PI email is shown on the Rockefeller profile.",
    ),
    lab(
        id="rockefeller-university-steve-bonilla",
        lab_name="Laboratory of RNA Structural Biology and Biophysics",
        pi_name="Steve L. Bonilla",
        pi_title="Assistant Professor",
        pi_email="sbonilla@rockefeller.edu",
        lab_website="https://www.bonillalab.org/",
        location="The Rockefeller University, 1230 York Avenue, New York, NY 10065",
        research_summary="Studies how RNA three-dimensional structural dynamics regulate viral life cycles, using cryo-EM and biophysical methods.",
        member_count=13,
        member_breakdown="1 PI, 3 visiting students or fellows, 4 PhD or MD-PhD students, 2 postdoctoral associates, 1 research assistant, 1 lab manager, 1 research specialist",
        members_page_url="https://www.bonillalab.org/currentmembers",
        join_page_url="https://www.bonillalab.org/join-us",
        profile_url="https://www.rockefeller.edu/our-scientists/heads-of-laboratories/12052-steve-l-bonilla",
        notes="Rockefeller Heads of Laboratories listing names Steve L. Bonilla and this laboratory. Current Members page lists the names used for the count, then Lab Alumni; alumni excluded. Visiting members listed under Current Members are included. PI email is written on the page as 'sbonilla [at] rockefeller [dot] edu'. accepting_grad_students is null.",
    ),
    lab(
        id="rockefeller-university-sean-brady",
        lab_name="Laboratory of Genetically Encoded Small Molecules",
        pi_name="Sean F. Brady",
        pi_title="Evnin Professor",
        lab_website="https://bradylab.rockefeller.edu/",
        location="The Rockefeller University, 1230 York Avenue, New York, NY 10065",
        research_summary="Develops techniques to discover genetically encoded small molecules from bacteria that are otherwise hard to study.",
        member_count=13,
        member_breakdown="1 PI, 1 research associate, 1 bioinformatics specialist, 2 research assistants, 5 postdoctoral associates or fellows, 3 graduate fellows",
        members_page_url="https://bradylab.rockefeller.edu/people/",
        join_page_url="https://bradylab.rockefeller.edu/contact-positions-links/",
        join_notes="Contact/Positions page says the lab always has openings for postdocs, PhD students, and staff. This is a general recruiting statement, not a dated vacancy census.",
        profile_url="https://www.rockefeller.edu/our-scientists/heads-of-laboratories/965-sean-f-brady",
        notes="Rockefeller Heads of Laboratories listing names Sean F. Brady and this laboratory. People page lists the current names used for the count. No PI email is shown on the Rockefeller profile. accepting_grad_students is null.",
    ),
    lab(
        id="rockefeller-university-ali-brivanlou",
        lab_name="Laboratory of Synthetic Embryology",
        pi_name="Ali H. Brivanlou",
        pi_title="Robert and Harriet Heilbrunn Professor",
        pi_email="brvnlou@rockefeller.edu",
        lab_website="http://xenopus.rockefeller.edu/",
        location="The Rockefeller University, 1230 York Avenue, New York, NY 10065",
        research_summary="Studies stem-cell biology and molecular embryology, including human embryonic stem-cell lines derived in the laboratory.",
        members_page_url="http://xenopus.rockefeller.edu/about/Lab_Members",
        profile_url="https://www.rockefeller.edu/our-scientists/heads-of-laboratories/868-ali-h-brivanlou",
        notes="Rockefeller Heads of Laboratories listing names Ali H. Brivanlou and Laboratory of Synthetic Embryology. Lab site also uses the name Laboratory of Stem Cell Biology and Molecular Embryology. Lab Members page lists only Brivanlou and shows email brvnlou@rockefeller.edu as written; that incomplete page is not used as a lab size, so member_count stays null.",
    ),
    lab(
        id="rockefeller-university-elizabeth-campbell",
        lab_name="Laboratory of Molecular Pathogenesis",
        pi_name="Elizabeth Campbell",
        pi_title="Corinne P. Greenberg Women & Science Professor",
        lab_website="https://www.darstcampbell.com/",
        location="The Rockefeller University, 1230 York Avenue, New York, NY 10065",
        research_summary="Studies transcriptional regulation in Mycobacterium tuberculosis and related molecular pathogenesis, including viral replication complexes.",
        member_count=18,
        member_breakdown="1 PI, 2 senior research associates, 4 postdoctoral fellows or associates, 5 graduate fellows, 2 biomedical fellows, 1 clinical scholar, 1 research assistant, 1 administrative assistant, 1 guest investigator",
        members_page_url="https://www.darstcampbell.com/the-campbell-lab.html",
        join_page_url="https://www.darstcampbell.com/join-us.html",
        join_notes="Shared lab homepage says the Campbell Lab does not accept high school, undergraduate, or graduate students directly and points applicants to Rockefeller outreach, SURF, and graduate programs.",
        profile_url="https://www.rockefeller.edu/our-scientists/heads-of-laboratories/12379-elizabeth-campbell",
        notes="Rockefeller Heads of Laboratories listing names Elizabeth Campbell and Laboratory of Molecular Pathogenesis. Profile links https://www.darstcampbell.com/, a shared Campbell and Darst lab site. Count is from the Campbell Lab Members page. Several members are described as working with both Darst and Campbell labs and are included because that page lists them. Guest investigator and administrative assistant are included because the same page lists them. No PI email is shown on the Rockefeller profile. accepting_grad_students is null.",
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
            if row["id"] in PILOT_IDS:
                raise SystemExit(f"refusing to rewrite pilot lab {row['id']}")
            # keep previously written batch-2 row if re-run
            continue
        out.append(row)
    return out


def update_targets() -> None:
    path = ROOT / "data" / "targets.csv"
    raw = path.read_bytes()
    if b"\r\n" not in raw:
        raise SystemExit("targets.csv is no longer CRLF; refusing to rewrite")
    text = raw.decode("utf-8")
    replacements = {
        'cornell-tech,Cornell Tech,university,Cornell University,New York,https://tech.cornell.edu/,https://tech.cornell.edu/people/faculty/,,checked,1,"PI-led labs: lab name, PI, email, lab admin, lab site, member count, join page",new-york-2026-12-29,"Bounded five-lab pilot; one named lab recorded from official faculty and lab pages. Cornell Tech research/labs listing is shared facilities, not PI labs. Remaining Cornell Tech labs not collected.",partial':
        'cornell-tech,Cornell Tech,university,Cornell University,New York,https://tech.cornell.edu/,https://tech.cornell.edu/people/faculty/,,checked,1,"PI-led labs: lab name, PI, email, lab admin, lab site, member count, join page",new-york-2026-12-29,"Partial: five-lab pilot plus Matter of Tech Lab and AIRLab. Remaining Cornell Tech faculty labs not collected. Cornell Tech research/labs listing is shared facilities, not PI labs.",partial',
        'nyu-computer-science,NYU Computer Science,university-department,New York University Courant Institute of Mathematical Sciences,New York,https://cs.nyu.edu/,https://cs.nyu.edu/dynamic/people/faculty/,,checked,1,"PI-led labs: lab name, PI, email, lab admin, lab site, member count, join page",new-york-2026-12-29,"Bounded five-lab pilot; two named labs recorded from the CS research-areas listing and official lab pages. Remaining NYU CS labs not collected. Legacy faculty URL returned 403 to the project User-Agent and was not bypassed.",partial':
        'nyu-computer-science,NYU Computer Science,university-department,New York University Courant Institute of Mathematical Sciences,New York,https://cs.nyu.edu/,https://cs.nyu.edu/dynamic/people/faculty/,,checked,1,"PI-led labs: lab name, PI, email, lab admin, lab site, member count, join page",new-york-2026-12-29,"Partial: five-lab pilot recorded two named NYU CS labs. Remaining NYU CS labs not collected. Legacy faculty URL returned 403 to the project User-Agent and was not bypassed.",partial',
        'columbia-computer-science,Columbia Computer Science,university-department,Columbia University,New York,https://www.cs.columbia.edu/,https://www.cs.columbia.edu/people/faculty/,https://www.cs.columbia.edu/research/labs/,checked,1,"PI-led labs: lab name, PI, email, lab admin, lab site, member count, join page",new-york-2026-12-29,"Bounded five-lab pilot; two named labs recorded from the department labs listing and official lab pages. Department lab pages rendered empty; lab sites used. Remaining Columbia CS labs not collected.",partial':
        'columbia-computer-science,Columbia Computer Science,university-department,Columbia University,New York,https://www.cs.columbia.edu/,https://www.cs.columbia.edu/people/faculty/,https://www.cs.columbia.edu/research/labs/,checked,1,"PI-led labs: lab name, PI, email, lab admin, lab site, member count, join page",new-york-2026-12-29,"Partial: five-lab pilot plus Wan Lab. Department lab pages rendered empty; lab sites used. Remaining Columbia CS labs not collected.",partial',
    }
    for old, new in replacements.items():
        if old in text:
            text = text.replace(old, new, 1)
        elif new not in text:
            raise SystemExit(f"targets.csv row not found for update: {old[:40]}")
    additions = [
        'nyu-tandon,NYU Tandon School of Engineering,university,New York University,New York,https://engineering.nyu.edu/,https://engineering.nyu.edu/research/labs-and-groups,,checked,1,"PI-led labs: lab name, PI, email, lab admin, lab site, member count, join page",new-york-2026-12-29,"Partial: 16 named labs recorded from the official labs-and-groups listing and lab sites. NYU Abu Dhabi labs on that listing (Zam, Qasaimeh AMMLab) were not recorded as NYC labs. Remaining Tandon labs not collected.",partial',
        'rockefeller-university,The Rockefeller University,university,The Rockefeller University,New York,https://www.rockefeller.edu/,https://www.rockefeller.edu/our-scientists/heads-of-laboratories/,,checked,1,"PI-led labs: lab name, PI, email, lab admin, lab site, member count, join page",new-york-2026-12-29,"Partial: 8 named laboratories recorded from the official Heads of Laboratories listing, scientist profiles, and lab sites. Listing says 72 biomedical laboratories; remaining Rockefeller labs not collected.",partial',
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
                "Partial: Gronk NYC batch 2 added 27 named labs from Cornell Tech, Columbia CS, "
                "NYU Tandon and Rockefeller, for 32 NYC labs total with the five-lab pilot. "
                "See data/expansion/new-york/2026-12-29/. Do not mark the region complete."
            )
        if row["region_id"] == "washington-baltimore":
            if row["owner"] != "muse" or row["status"] != "in-progress":
                raise SystemExit("Washington-Baltimore claim row changed unexpectedly")
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def update_readme() -> None:
    path = ROOT / "README.md"
    text = path.read_text()
    old = (
        "Gronk claimed New York on 2026-12-29 (`data/expansion/new-york/2026-12-29/claim-receipt.json`) "
        "and completed a bounded five-lab functionality pilot, not a region directory. Three new partial "
        "targets (`cornell-tech`, `nyu-computer-science`, `columbia-computer-science`) and five named labs "
        "were added from official institutional and lab pages: Social Technologies Lab (Cornell Tech), "
        "Future Reality Lab and Geometric Computing Lab (NYU CS), Causal Artificial Intelligence Lab and "
        "Computer-Enabled Abilities Laboratory (Columbia CS). Before this pilot: 7,071 labs, 668 source files, "
        "778 targets. After: 7,076 labs, 671 source files, 781 targets. Boston/Cambridge 7,003 and "
        "Washington–Baltimore 68 records are unchanged. All five NYC labs have a roster count and an "
        "institutional PI email; two are small (10 or fewer). Join/contact pages are recorded where the "
        "source shows them and are not treated as verified current vacancies. New York remains in-progress/partial. "
        "Remaining work includes the rest of Cornell Tech, NYU CS, Columbia CS, other NYC institutions, and "
        "field-level review. See `data/expansion/new-york/2026-12-29/` and `scripts/collect_nyc_pilot.py` / "
        "`scripts/validate_nyc_pilot.py`."
    )
    new = (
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
    if old not in text:
        if "batch 2" in text and "7,103 labs" in text:
            return
        raise SystemExit("README national New York paragraph not found for update")
    path.write_text(text.replace(old, new, 1))


def main() -> None:
    cornell = load("cornell-tech")
    columbia = load("columbia-computer-science")
    nyu_cs = load("nyu-computer-science")
    for src, expected in (
        (cornell, "cornell-tech-mor-naaman"),
        (columbia, "columbia-computer-science-elias-bareinboim"),
        (nyu_cs, "nyu-computer-science-kenneth-perlin"),
    ):
        ids = [row["id"] for row in src["labs"]]
        if expected not in ids:
            raise SystemExit(f"pilot lab missing from {src['id']}")
    cornell["labs"] = merge_labs(cornell["labs"], CORNELL_LABS)
    cornell["listing_urls"] = list(dict.fromkeys(cornell["listing_urls"] + [
        "https://tech.cornell.edu/people/thijs-roumen/",
        "https://tech.cornell.edu/people/angelique-taylor/",
        "https://www.matteroftechlab.org/",
        "https://liquetaylor.wixstudio.com/airlab/people",
    ]))
    columbia["labs"] = merge_labs(columbia["labs"], COLUMBIA_LABS)
    columbia["listing_urls"] = list(dict.fromkeys(columbia["listing_urls"] + [
        "https://wan-research-group.github.io/",
        "https://wan-research-group.github.io/join.html",
    ]))
    dump("cornell-tech", cornell)
    dump("columbia-computer-science", columbia)
    dump("nyu-computer-science", nyu_cs)
    dump("nyu-tandon", {
        "id": "nyu-tandon",
        "institution": "New York University",
        "unit": "Tandon School of Engineering",
        "city": "New York, NY",
        "checked_on": CHECKED_ON,
        "listing_urls": ["https://engineering.nyu.edu/research/labs-and-groups"],
        "labs": TANDON_LABS,
        "non_lab_people": [],
    })
    dump("rockefeller-university", {
        "id": "rockefeller-university",
        "institution": "The Rockefeller University",
        "unit": "Heads of Laboratories",
        "city": "New York, NY",
        "checked_on": CHECKED_ON,
        "listing_urls": [
            "https://www.rockefeller.edu/our-scientists/heads-of-laboratories/",
            "https://www.rockefeller.edu/research/",
        ],
        "labs": ROCKEFELLER_LABS,
        "non_lab_people": [],
    })
    update_targets()
    update_regions()
    update_readme()
    print(f"cornell-tech labs: {len(cornell['labs'])}")
    print(f"columbia-computer-science labs: {len(columbia['labs'])}")
    print(f"nyu-computer-science labs: {len(nyu_cs['labs'])}")
    print(f"nyu-tandon labs: {len(TANDON_LABS)}")
    print(f"rockefeller-university labs: {len(ROCKEFELLER_LABS)}")
    print(f"batch-2 additions: {len(CORNELL_LABS)+len(COLUMBIA_LABS)+len(TANDON_LABS)+len(ROCKEFELLER_LABS)}")


if __name__ == "__main__":
    main()
