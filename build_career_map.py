"""
PUBLIC COPY (GitHub). The lists of Swiss institutions are empty here, because some entries name
small employers: swiss_place() keeps only city names and OTHER_REGION_RULES is empty. The
published map (index.html) was built with the full lists, so a rebuild with this copy places
more Swiss institutions under "Switzerland (other)" and leaves more language regions not coded.
The coded data are not published; the script documents how the map was built.

build_career_map.py  -  interactive career map for the thesis (version of 25 November 2026)

WHAT CHANGED SINCE 11 NOVEMBER
- Field comes from the column "field" of the corrected master data (1 SSH, 2 STEM, 3 Health), as in
  Chapters 4 and 5. Before, it came from field_2025 or the faculty, and the 28 professors of UZH's
  Faculty of Business, Economics and Informatics stayed "SSH/STEM".
- University comes from academic_institution_2025, the column behind the thesis counts (ETHZ 172,
  UZH 136). Before, it came from the ID prefix (ETHZ 173, UZH 135): one professor differs, listed
  in the new sheet university_conflicts.
- Time is counted from the highest degree, as in Chapter 4 (the first PhD; for professors without a
  PhD, the latest graduation year of their highest other degree).
- New, computed with the rules of the Chapter 4 scripts so that the figures match the thesis:
  the order of the main positions (the groups of Table 12) and professorships held before the
  appointment.
- New on the page: colour and filter by the order of positions, a view "Stages before the
  appointment", two panels in Dimensions, a footer with version, citation and DOI.
- New sheets in the checks workbook: thesis_checks (the map's figures next to the thesis figures)
  and university_conflicts.
- Country code "ja" (not a country code) is read as Japan ("jp") and listed in the sheet codes.
- Option --d3: the drawing library inside the page, so that the map opens without internet, as
  the map of 19 November did.

LOGIC
1. Input. MASTER_DATA (sheets degrees_wide and positions; one row per professor in
   degrees_wide, one row per position in positions). Every cell is read as text and
   trimmed. The page template is inside this file; the world outline comes from
   world.json or from an earlier built map page (--world accepts both).
2. People (485). University from academic_institution_2025 (1 USI, 2 UZH, 3 UNIL, 4 ETHZ),
   the column the thesis counts use (ETHZ 172, UZH 136, UNIL 121, USI 56); the ID prefix
   (CH0005 UNIL, CH0009 UZH, CH0010 USI, CH0012 ETHZ) only if it is empty. Professors whose
   ID prefix points to another university are listed in the sheet university_conflicts.
   Field from "field" (1 SSH, 2 STEM, 3 Health); only if it is empty, from field_2025 or
   the faculty code (coding scheme A.14). Gender 1 = Female, 2 = Male.
   Career path 1-4 = Internationals, Transiters, Returners, Nationals.
   Appointment = first_faculty_appointment_start (A.16), the first professorship at the
   hiring university. Entry rank = first_faculty_appointment_title (A.18).
   PhD year = the earliest PhD graduation year (phd, phd_2, phd_3).
   Highest degree year = the PhD year; for professors with no PhD recorded, the latest
   graduation year of the highest other degree (master, then bachelor). A PhD recorded
   without a year gives no year (as in Chapter 4: 476 professors with both years).
3. Degrees become steps (bachelor, master, PhD, habilitation, with _2.._4). End year =
   graduation year. Start year = the start year in the CV; if missing, it is estimated
   from the graduation year: bachelor 3, master 2, PhD 4, habilitation 1 year. A degree
   with a start year but no graduation year gets an estimated end the same way.
   Estimated years are flagged (est = True). Degrees without any year, and degrees that
   began after the appointment year, are left out (sheets left_out, after_appointment).
4. Positions become steps. A career ends with the first professorship at the hiring
   university: positions that began after the appointment year are left out (and those
   coded "after the first professorial appointment" in that year); end years and
   "Present" are cut at the appointment year. The first professorship itself becomes the
   final step "Appointment as Assistant / Associate / Full Professor" at the hiring
   university in the appointment year (A.16 and A.18); the position row coded as the
   first professorial appointment is replaced by this step. Positions without a start
   year or without a country are left out.
5. Phase (before / during / after the PhD). Positions: the coded
   timing_relative_to_highest_degree (C.11). Degrees: PhD = during, habilitation =
   after, other degrees before, or after if completed after the first PhD year. Without
   a PhD year, the highest degree takes the PhD's place.
6. Space, three levels.
   - Country (ISO code; "uk" -> GB; a cell with two codes uses the first one).
   - Language area of the hiring university (German for ETHZ and UZH, French for UNIL,
     Italian for USI). Abroad: the official languages of the country as coded in the data
     (official_languages_country, *_country_languages). In Switzerland: the language
     region of the institution's location (rules below; Fribourg and Biel/Bienne are
     bilingual German/French). lang_same = True / False, empty = not coded.
   - Institution: map places are the four universities, other Swiss institutions grouped
     by city, and countries abroad. The hiring university is the place equal to the
     professor's university.
7. Spine = degrees, main positions (main_positions = 1), faculty positions and the
   appointment. A mark on the map moves along its spine; a move is a change of place
   between two consecutive spine steps, counted at each level of space.
8. Sector: HEI (type_institution = 1) or outside higher education (0), as coded.
9. Chapter 4 measures, from the positions sheet with the rules of the Chapter 4 scripts
   (ch4_common.py): positions before the first professorship (timing_relative_to_first_
   faculty_position = 1) with a start year, not starting after the appointment year; end
   year "Present" = 2025, then cut at the appointment year.
   - Order of the main positions (Table 12). Main positions after the highest degree
     (timing_relative_to_highest_degree = 3) are put on stages: 1 Teaching/Research
     assistant; 2 Postdoc, Fellowship; 3 Lecturer, Senior collaborator, Researcher,
     Privatdozent; 4 Faculty. Practitioner positions are not on a stage. Each professor goes
     into the first group that fits: no main position after the highest degree; at least one
     practitioner position; a lower stage after a higher one (the lower position starts in a
     later year than the higher one and not before it ended); otherwise rising order, by the
     highest stage: postdoc (1 or 2), below the professorship (3), professorship elsewhere (4).
   - Earlier professorship: any Faculty position kept by these rules, abroad, in
     Switzerland, or both.
10. Outputs: one self-contained HTML page and a checks workbook (sheets people, steps and
   checks, including thesis_checks). --public writes a page without identifiers,
   institution names, job titles and faculties (the GitHub version).

Usage (PowerShell):
  python build_career_map.py --data MASTER_DATA_12112026_corrected.xlsx --world world.json --d3 d3.min.js --out career_map_ch4.html --checks career_map_ch4_checks.xlsx
  python build_career_map.py --data MASTER_DATA_12112026_corrected.xlsx --world world.json --d3 d3.min.js --out index.html --public
Optional: --swiss-regions file.xlsx (columns institution, region = de / fr / it / de-fr)
overrides the language region of Swiss institutions; --version (default 1.0.0) and --doi
(e.g. 10.5281/zenodo.1234567, once Zenodo has given one) are shown in the page footer.
--d3 d3.min.js puts the drawing library inside the page, so the map opens without internet
(only the Excel download needs it). Without --d3 the page loads d3 from cdnjs.
"""
import argparse
import datetime
import json
import random
import re
from pathlib import Path

import pandas as pd

UNI = {"CH0005": "UNIL", "CH0009": "UZH", "CH0010": "USI", "CH0012": "ETHZ"}
UNI_CODE = {"1": "USI", "2": "UZH", "3": "UNIL", "4": "ETHZ"}   # academic_institution_2025
# title in the page footer ("Cite as", shown once a DOI is given); keep it equal to the reference in the thesis
CITE_TITLE = "Professor careers in Switzerland: Interactive career map and analysis scripts"
UNI_NAME = {"UNIL": "University of Lausanne", "UZH": "University of Zurich",
            "USI": "Università della Svizzera italiana", "ETHZ": "ETH Zurich"}
HIRING_LANG = {"ETHZ": "de", "UZH": "de", "UNIL": "fr", "USI": "it"}
CAREER_PATH = {"1": "Internationals", "2": "Transiters", "3": "Returners", "4": "Nationals"}
GENDER = {"1": "Female", "2": "Male", "female": "Female", "male": "Male"}
FIELD_CODE = {"1": "SSH", "2": "STEM", "3": "Health"}
ENTRY = {"1": "Assistant Professor", "2": "Associate Professor", "3": "Full Professor", "0": "Other title"}
FACULTY = {
    "UNIL": {1: "SSH|Faculty of Arts", 2: "Health|Biology and Medicine", 3: "STEM|Geosciences and Environment",
             4: "SSH|Law, Criminal Justice and Public Administration", 5: "SSH|Social and Political Sciences"},
    "UZH": {1: "SSH|Theology and Study of Religion", 2: "SSH|Arts and Social Sciences",
            3: "SSH/STEM|Business, Economics and Informatics", 4: "Health|Medicine", 5: "STEM|Science",
            6: "SSH|Law", 7: "Health|Vetsuisse"},
    "USI": {1: "SSH|Academy of Architecture", 2: "SSH|Theology", 3: "Health|Biomedical Sciences",
            4: "SSH|Communication, Culture and Society", 5: "SSH|Economics", 6: "STEM|Informatics"},
    "ETHZ": {1: "STEM|Architecture", 2: "STEM|Biology", 3: "STEM|Biosystems Science and Engineering",
             4: "STEM|Chemistry and Applied Biosciences", 5: "STEM|Civil, Environmental and Geomatic Eng.",
             6: "STEM|Computer Science", 7: "STEM|Earth and Planetary Sciences", 8: "STEM|Environmental Systems Science",
             9: "Health|Health Sciences and Technology", 10: "SSH|Humanities, Social and Political Sciences",
             11: "STEM|Information Technology and Electrical Eng.", 12: "SSH|Management, Technology and Economics",
             13: "STEM|Materials", 14: "STEM|Mathematics", 15: "STEM|Mechanical and Process Eng.", 16: "STEM|Physics"},
}
POSITION_TYPE = {1: "Adjunct faculty", 2: "Faculty", 3: "Honorary professorship", 4: "Fellowship", 5: "Internship",
                 6: "Lecturer", 7: "Postdoc", 8: "Traineeship", 9: "Senior collaborator",
                 10: "Teaching/Research assistant", 11: "Privatdozent", 12: "Practitioner", 13: "Researcher",
                 14: "Mobility during bachelor", 15: "Mobility during master", 16: "Mobility during PhD", 17: "Visiting"}
PHASE_CODE = {"1": "before", "2": "during", "3": "after"}
DEG_LEVEL = {"bachelor": 1, "master": 2, "phd": 3, "habilitation": 4}
DEG_LABEL = {"bachelor": "Bachelor", "master": "Master", "phd": "PhD", "habilitation": "Habilitation"}
DEG_LEN = {"bachelor": 3, "master": 2, "phd": 4, "habilitation": 1}
# Chapter 4: stages of the main positions (Table 12) and the groups, in the order shown on the page
STAGE = {"Teaching/Research assistant": 1, "Postdoc": 2, "Fellowship": 2, "Lecturer": 3, "Senior collaborator": 3,
         "Researcher": 3, "Privatdozent": 3, "Faculty": 4}
SEQ_GROUPS = ["Rising order: postdoc", "Rising order: below the professorship", "Rising order: professorship elsewhere",
              "At least one practitioner position", "A lower stage after a higher one",
              "No main position after the highest degree"]
# figures reported in the thesis (Chapter 4, draft of 23-24 Nov 2026), for the sheet thesis_checks
THESIS = {"professors": 485, "university": {"ETHZ": 172, "UZH": 136, "UNIL": 121, "USI": 56}, "field": {"SSH": 184, "STEM": 201, "Health": 100},
          "career_path": {"Internationals": 199, "Transiters": 114, "Returners": 105, "Nationals": 67},
          "entry_rank": {"Assistant Professor": 258, "Associate Professor": 116, "Full Professor": 111},
          "women": 207, "years_n": 476, "years_median": 8, "years_iqr": "6-13",
          "years_by_university": "7 / 9 / 9 / 12", "years_by_field": "7 / 8 / 12", "years_by_rank": "7 / 11 / 15",
          "seq_groups": [86, 131, 125, 94, 19, 30],
          "earlier_any": 173, "earlier_abroad": 147, "earlier_ch": 32, "earlier_both": 6,
          "full_if_abroad": "75 of 147", "full_if_only_ch": "10 of 26"}
LANG_FIX = {"dr": "de"}            # typo in the language lists ("dr, fr, it, rm")
COUNTRY_FIX = {"uk": "gb"}
COUNTRY_TYPO = {"ja": "jp"}       # codes that are not ISO 3166 codes (one PhD in Japan coded "ja"); listed in the sheet codes
SWISS_REGION_LANGS = {"de": {"de"}, "fr": {"fr"}, "it": {"it"}, "de-fr": {"de", "fr"}}
SWISS_REGION_NODE = {"de": "CH-de", "fr": "CH-fr", "it": "CH-it", "de-fr": "CH-bi", None: "CH-nc"}


def txt(v):
    if v is None or (isinstance(v, float) and pd.isna(v)):
        return None
    s = str(v).strip(" \t\r\n   ﻿")
    return s or None


def year(v):
    s = txt(v)
    if not s:
        return None
    m = re.fullmatch(r"((?:19|20)\d\d)(\.0)?", s)
    return int(m.group(1)) if m else None


def country_of(v, eterid=None):
    """Cleaned ISO code (lower case) and a note when the cell needed fixing."""
    s = (txt(v) or "").lower()
    note = None
    if "," in s:
        note = f"two codes '{s}': first used"
        s = s.split(",")[0].strip()
    s = COUNTRY_FIX.get(s, s)
    if s in COUNTRY_TYPO:
        note = f"code '{s}' is not a country code: read as '{COUNTRY_TYPO[s]}'"
        s = COUNTRY_TYPO[s]
    if not s and eterid and re.fullmatch(r"[A-Z]{2}\d{4}", eterid):
        s = eterid[:2].lower()
        note = "country from ETER ID"
    return (s or None), note


def langs_of(v):
    s = (txt(v) or "").lower()
    out = []
    for t in re.split(r"[,;/ ]+", s):
        t = LANG_FIX.get(t, t)
        if t and t not in out:
            out.append(t)
    return out


def highest_degree_year(r):
    """Year of the highest degree, as in Chapter 4: the earliest PhD year; with no PhD recorded, the
    latest graduation year of the highest other degree (master, then bachelor)."""
    phd_years = [year(r.get(c)) for c in ("phd_graduation_year", "phd_graduation_year_2", "phd_graduation_year_3")]
    phd_years = [y for y in phd_years if y]
    if phd_years or any(txt(r.get(c)) for c in ("phd_institution", "phd_institution_2", "phd_institution_3")):
        return (min(phd_years) if phd_years else None), "PhD"
    for lv in ("master", "bachelor"):
        ys = [year(r.get(f"{lv}_graduation_year{sfx}")) for sfx in ("", "_2", "_3", "_4")]
        ys = [y for y in ys if y]
        if ys:
            return max(ys), lv.capitalize()
    return None, None


def ch4_measures(pos, people):
    """Order of the main positions (Table 12) and earlier professorships, with the rules of the
    Chapter 4 scripts. Returns {id: (group, earlier professorship)} and the number of main positions
    of types without a stage (expected 0)."""
    appt = {p["id"]: p["appointment"] for p in people}
    rows = []
    for _, r in pos.iterrows():
        pid = txt(r.get("profile_identifier"))
        if pid not in appt or txt(r.get("timing_relative_to_first_faculty_position")) != "1":
            continue
        sy = year(r.get("start_year"))
        a = appt[pid]
        if sy is None or (a is not None and sy > a):
            continue
        ey = 2025 if (txt(r.get("end_year")) or "").lower() == "present" else year(r.get("end_year"))
        if ey is not None and a is not None:
            ey = min(ey, a)
        code = txt(r.get("all_positions"))
        rows.append({"id": pid, "type": POSITION_TYPE.get(int(code)) if code and code.isdigit() else None,
                     "main": txt(r.get("main_positions")) == "1",
                     "after": txt(r.get("timing_relative_to_highest_degree")) == "3",
                     "start": sy, "end": ey, "country": (txt(r.get("country")) or "").lower()})
    by = {}
    for q in rows:
        by.setdefault(q["id"], []).append(q)
    out, other_types = {}, 0
    for pid in appt:
        mine = by.get(pid, [])
        main = [q for q in mine if q["after"] and q["main"]]
        staged = [q for q in main if q["type"] in STAGE]
        other_types += sum(1 for q in main if q["type"] not in STAGE and q["type"] != "Practitioner")
        back = any(STAGE[lo["type"]] < STAGE[hi["type"]] and lo["start"] > hi["start"]
                   and lo["start"] >= (hi["end"] if hi["end"] is not None else float("inf"))
                   for hi in staged for lo in staged)
        top = max((STAGE[q["type"]] for q in staged), default=None)
        if not main:
            g = SEQ_GROUPS[5]
        elif any(q["type"] == "Practitioner" for q in main):
            g = SEQ_GROUPS[3]
        elif back:
            g = SEQ_GROUPS[4]
        elif top == 4:
            g = SEQ_GROUPS[2]
        elif top == 3:
            g = SEQ_GROUPS[1]
        elif top in (1, 2):
            g = SEQ_GROUPS[0]
        else:
            g = None
        fac = [q for q in mine if q["type"] == "Faculty"]
        ab = any(q["country"] != "ch" for q in fac)
        ch = any(q["country"] == "ch" for q in fac)
        out[pid] = (g, "Both" if ab and ch else "Abroad" if ab else "Switzerland" if ch else None)
    return out, other_types


def thesis_checks(people):
    """The map's figures next to the figures reported in the thesis."""
    import statistics
    import numpy as np
    rows = []

    def add(check, value, thesis):
        rows.append({"check": check, "map": value, "thesis": thesis, "same": "yes" if str(value) == str(thesis) else "NO"})

    def med(v):
        m = statistics.median(v) if v else None
        return int(m) if m is not None and float(m).is_integer() else m
    add("professors", len(people), THESIS["professors"])
    for k in ("university", "field", "career_path", "entry_rank"):
        for v, t in THESIS[k].items():
            add(f"{k}: {v}", sum(1 for p in people if p[k] == v), t)
    add("women", sum(1 for p in people if p["gender"] == "Female"), THESIS["women"])
    yrs = {p["id"]: p["appointment"] - p["hd_year"] for p in people if p["appointment"] and p["hd_year"]}
    v = list(yrs.values())
    add("years from the highest degree to the appointment: professors", len(v), THESIS["years_n"])
    add("years: median", med(v), THESIS["years_median"])
    q1, q3 = np.percentile(v, [25, 75])
    add("years: interquartile range", f"{q1:g}-{q3:g}", THESIS["years_iqr"])
    by = lambda key, vals: " / ".join(str(med([yrs[p["id"]] for p in people if p["id"] in yrs and p[key] == x])) for x in vals)
    add("years: median ETHZ / UZH / UNIL / USI", by("university", ["ETHZ", "UZH", "UNIL", "USI"]), THESIS["years_by_university"])
    add("years: median STEM / SSH / Health", by("field", ["STEM", "SSH", "Health"]), THESIS["years_by_field"])
    add("years: median assistant / associate / full", by("entry_rank", ["Assistant Professor", "Associate Professor", "Full Professor"]),
        THESIS["years_by_rank"])
    for g, t in zip(SEQ_GROUPS, THESIS["seq_groups"]):
        add(f"order of positions: {g}", sum(1 for p in people if p["seq_group"] == g), t)
    e = [p["earlier_prof"] for p in people]
    add("earlier professorship: any", sum(1 for x in e if x), THESIS["earlier_any"])
    add("earlier professorship: abroad (incl. both)", sum(1 for x in e if x in ("Abroad", "Both")), THESIS["earlier_abroad"])
    add("earlier professorship: Switzerland (incl. both)", sum(1 for x in e if x in ("Switzerland", "Both")), THESIS["earlier_ch"])
    add("earlier professorship: both", sum(1 for x in e if x == "Both"), THESIS["earlier_both"])
    ab = [p for p in people if p["earlier_prof"] in ("Abroad", "Both")]
    chs = [p for p in people if p["earlier_prof"] == "Switzerland"]
    add("full professors among those with one abroad", f"{sum(1 for p in ab if p['entry_rank'] == 'Full Professor')} of {len(ab)}",
        THESIS["full_if_abroad"])
    add("full professors among those with one only in Switzerland",
        f"{sum(1 for p in chs if p['entry_rank'] == 'Full Professor')} of {len(chs)}", THESIS["full_if_only_ch"])
    return rows


# ---------------------------------------------------------------- Swiss places and regions
ETER_PLACE = {"CH0001": "Basel", "CH0002": "Bern", "CH0003": "Fribourg", "CH0004": "Geneva", "CH0005": "UNIL",
              "CH0006": "Lucerne", "CH0007": "Neuchâtel", "CH0008": "St. Gallen", "CH0009": "UZH", "CH0010": "USI",
              "CH0011": "Lausanne (other)", "CH0012": "ETHZ"}


def has(n, key):
    """key appears in n at the start of a word ('sion' matches 'Sion' but not 'Mission')."""
    return re.search(r"(?<![a-zà-ÿ])" + re.escape(key), n) is not None


def swiss_place(name, eterid, hei):
    """Map a Swiss institution to a map place (one of the four universities or a city) from its
    name. The ETER ID is not used: in the positions sheet many positions outside the four
    universities carry the ETER ID of the professor's own university (see eterid_conflicts)."""
    n = (name or "").lower()
    if "svizzera italiana" in n or re.search(r"\busi\b", n):
        return "USI", "name"
    if (re.search(r"\beth\b", n) or re.search(r"\bethz\b", n) or "eidgenössische technische hochschule z" in n
            or ("federal institute of technology" in n and ("zurich" in n or "zürich" in n))):
        return "ETHZ", "name"
    if "university of zurich" in n or "universität zürich" in n or "universitat zurich" in n or re.search(r"\buzh\b", n):
        return "UZH", "name"
    if "university of lausanne" in n or "université de lausanne" in n or re.search(r"\bunil\b", n):
        return "UNIL", "name"
    if any(has(n, k) for k in ["ticino", "lugano", "bellinzona", "locarno", "mendrisio"]):   # public copy: city names only
        return "Ticino (other)", "name"
    rules = [("Zurich (other)", ["zurich", "zürich"]),   # public copy: city names only
             ("Bern", ["bern"]),
             ("Basel", ["basel"]),
             ("Lausanne (other)", ["lausanne"]),
             ("Geneva", ["geneva", "genève", "geneve"]),
             ("Fribourg", ["fribourg"]),
             ("Neuchâtel", ["neuch"]),
             ("St. Gallen", ["gallen"]),
             ("Lucerne", ["lucern", "luzern"])]
    for place, keys in rules:
        if any(has(n, k) for k in keys):
            return place, "name"
    return "Switzerland (other)", "no place in the name"


PLACE_REGION = {"ETHZ": "de", "UZH": "de", "Zurich (other)": "de", "Bern": "de", "Basel": "de", "St. Gallen": "de",
                "Lucerne": "de", "UNIL": "fr", "Lausanne (other)": "fr", "Geneva": "fr", "Neuchâtel": "fr",
                "USI": "it", "Ticino (other)": "it", "Fribourg": "de-fr"}
# institutions outside the city places: location named in the institution's name or well known
OTHER_REGION_RULES = []   # public copy: empty (the full list names small employers; it is kept with the data)


def swiss_region(name, place, override):
    """Language region of a Swiss institution: de, fr, it, de-fr (bilingual) or None."""
    n = (name or "").strip()
    if n.lower() in override:
        return override[n.lower()], "your file"
    if place in PLACE_REGION:
        return PLACE_REGION[place], f"city place: {place}"
    low = n.lower()
    for reg, keys in OTHER_REGION_RULES:
        for k in keys:
            if has(low, k):
                return reg, f"name contains '{k}'"
    return None, "not coded"


# ---------------------------------------------------------------- build
def build(args):
    xl = Path(args.data)
    deg = pd.read_excel(xl, sheet_name="degrees_wide", dtype=str)
    pos = pd.read_excel(xl, sheet_name="positions", dtype=str)
    deg.columns = [txt(c) for c in deg.columns]
    pos.columns = [txt(c) for c in pos.columns]
    override = {}
    if args.swiss_regions:
        o = pd.read_excel(args.swiss_regions, dtype=str)
        for _, r in o.iterrows():
            if txt(r.get("institution")) and txt(r.get("region")) in SWISS_REGION_LANGS:
                override[txt(r["institution"]).lower()] = txt(r["region"])

    people, steps, left, after, appt_chk, code_notes, eter_conf = [], [], [], [], [], [], []
    swiss_inst = {}
    from collections import Counter
    field_from = Counter()
    uni_conf = []

    def space(pid, uni, country, eterid, name, langs_cell, src, hei=True):
        c, note = country_of(country, eterid)
        if note:
            code_notes.append({"id": pid, "source": src, "institution": name, "cell": txt(country), "note": note})
        if not c:
            return None
        node = c.upper()
        if c == "ch":
            place, how = swiss_place(name, eterid, hei)
            reg, rule = swiss_region(name, place, override)
            if eterid in ETER_PLACE and ETER_PLACE[eterid] != place:
                eter_conf.append({"id": pid, "source": src, "institution": name, "eterid": eterid,
                                  "place_from_name": place, "place_from_eterid": ETER_PLACE[eterid]})
            key = (name or "").strip()
            d = swiss_inst.setdefault(key, {"institution": key, "n_steps": 0, "place": place, "place_from": how,
                                            "region": reg or "", "rule": rule})
            d["n_steps"] += 1
            lang_node = SWISS_REGION_NODE[reg]
            same = None if reg is None else HIRING_LANG[uni] in SWISS_REGION_LANGS[reg]
        else:
            place = node
            L = langs_of(langs_cell)
            lang_node = node
            same = (HIRING_LANG[uni] in L) if L else None
        return {"country_node": node, "place": place, "lang_node": lang_node, "lang_same": same}

    for _, r in deg.iterrows():
        pid = txt(r["identifier"])
        coded, pre = UNI_CODE.get(txt(r.get("academic_institution_2025")) or ""), UNI.get((pid or "")[:6])
        uni = coded or pre
        if not pid or not uni:
            continue
        if coded and pre and coded != pre:
            uni_conf.append({"id": pid, "university (academic_institution_2025, used)": coded, "university (ID prefix)": pre,
                             "academic_faculty_department_2025": txt(r.get("academic_faculty_department_2025")),
                             "field": txt(r.get("field")),
                             "first faculty position in positions": None})
        fac_code = txt(r.get("academic_faculty_department_2025"))
        fac = FACULTY[uni].get(int(fac_code)) if fac_code and fac_code.isdigit() else None
        field = (FIELD_CODE.get(txt(r.get("field")) or "") or FIELD_CODE.get(txt(r.get("field_2025")) or "")
                 or (fac.split("|")[0] if fac else None))
        field_from["field" if FIELD_CODE.get(txt(r.get("field")) or "") else
                   "field_2025" if FIELD_CODE.get(txt(r.get("field_2025")) or "") else "faculty" if fac else "none"] += 1
        hd_year, hd_kind = highest_degree_year(r)
        appt = year(r.get("first_faculty_appointment_start"))
        entry = ENTRY.get(txt(r.get("first_faculty_appointment_title")) or "", None)
        phd_years = [year(r.get(c)) for c in ["phd_graduation_year", "phd_graduation_year_2", "phd_graduation_year_3"]]
        phd_years = [y for y in phd_years if y]
        phd_year = min(phd_years) if phd_years else None
        people.append({"id": pid, "university": uni, "field": field, "faculty": fac.split("|")[1] if fac else None,
                       "gender": GENDER.get((txt(r.get("gender")) or "").lower()),
                       "career_path": CAREER_PATH.get(txt(r.get("career_path")) or ""),
                       "appointment": appt, "phd_year": phd_year, "hd_year": hd_year, "hd_kind": hd_kind,
                       "entry_rank": entry})
        # degrees
        degs = []
        for lv in ["bachelor", "master", "phd", "habilitation"]:
            for sfx in ["", "_2", "_3", "_4"]:
                inst = txt(r.get(f"{lv}_institution{sfx}"))
                if not inst:
                    continue
                endc = "habilitation_completion_year" if lv == "habilitation" else f"{lv}_graduation_year{sfx}"
                startc = f"{lv}_start_year{sfx}"
                end, start = year(r.get(endc)), year(r.get(startc))
                est = False
                if end and not start:
                    start, est = end - DEG_LEN[lv], True
                elif start and not end:
                    end, est = start + DEG_LEN[lv], True
                elif not start and not end:
                    left.append({"id": pid, "kind": "degree", "what": f"{lv}{sfx}", "institution": inst, "reason": "no year"})
                    continue
                if start > end:
                    start, est = end - DEG_LEN[lv], True
                if appt and start > appt:
                    after.append({"id": pid, "position_id": None, "institution": inst, "type": DEG_LABEL[lv],
                                  "start": start, "timing": "degree begun after the appointment"})
                    continue
                sp = space(pid, uni, r.get(f"{lv}_country{sfx}"), txt(r.get(f"{lv}_institution_eterid{sfx}")), inst,
                           r.get(f"{lv}_country_languages{sfx}"), f"{lv}{sfx}")
                if not sp:
                    left.append({"id": pid, "kind": "degree", "what": f"{lv}{sfx}", "institution": inst, "reason": "no country"})
                    continue
                degs.append({"id": pid, "position_id": None, "type": DEG_LABEL[lv], "title": None, "institution": inst,
                             "year_start": start, "year_end": end, "est": est, "spine": True, "edu": True, "hei": True,
                             "app": False, "level": DEG_LEVEL[lv], **sp})
        # phase of degrees
        anchor = phd_year
        if anchor is None and degs:
            top = max(degs, key=lambda d: (d["level"], d["year_end"]))
            top["_anchor"] = True
            anchor = top["year_end"]
        for d in degs:
            if d["type"] == "PhD" or d.get("_anchor"):
                d["phase"] = "during"
            elif d["type"] == "Habilitation":
                d["phase"] = "after"
            else:
                d["phase"] = "after" if anchor is not None and d["year_end"] > anchor else "before"
            d.pop("_anchor", None)
        steps.extend(degs)
        # appointment step
        if appt:
            steps.append({"id": pid, "position_id": None, "type": f"Appointment as {entry or 'professor'}", "title": entry,
                          "institution": UNI_NAME[uni], "year_start": appt, "year_end": appt, "est": False, "spine": True,
                          "edu": False, "hei": True, "app": True, "level": 9, "phase": "after",
                          "country_node": "CH", "place": uni, "lang_node": SWISS_REGION_NODE[PLACE_REGION[uni]],
                          "lang_same": True})

    P = {p["id"]: p for p in people}
    ch4, other_types = ch4_measures(pos, people)
    for p in people:
        p["seq_group"], p["earlier_prof"] = ch4.get(p["id"], (None, None))
    info = {"field_from": dict(field_from), "main positions without a stage (expected 0)": other_types}
    for c in uni_conf:      # where the coded first faculty position is, to help decide which university is right
        f = pos[(pos["profile_identifier"].map(txt) == c["id"]) & (pos["timing_relative_to_first_faculty_position"].map(txt) == "2")]
        c["first faculty position in positions"] = "; ".join(f"{txt(r.get('title'))}, {txt(r.get('institution'))}, {txt(r.get('start_year'))}"
                                                            for _, r in f.iterrows()) or None
    info["university_conflicts"] = pd.DataFrame(uni_conf, columns=["id", "university (academic_institution_2025, used)",
        "university (ID prefix)", "academic_faculty_department_2025", "field", "first faculty position in positions"])
    code2 = {}
    for _, r in pos.iterrows():
        pid = txt(r.get("profile_identifier"))
        if pid not in P:
            continue
        p = P[pid]
        appt = p["appointment"]
        t1 = txt(r.get("timing_relative_to_first_faculty_position"))
        sy = year(r.get("start_year"))
        ey_raw = txt(r.get("end_year"))
        ey = appt if (ey_raw or "").lower() == "present" else year(ey_raw)
        code = txt(r.get("all_positions"))
        ptype = POSITION_TYPE.get(int(code)) if code and code.isdigit() else None
        inst = txt(r.get("institution"))
        base = {"id": pid, "position_id": txt(r.get("position_id")), "institution": inst, "type": ptype,
                "start": sy, "timing": t1}
        if t1 == "2":
            code2.setdefault(pid, []).append(sy)
            continue                                  # replaced by the appointment step
        if sy is None:
            left.append({"id": pid, "kind": "position", "what": txt(r.get("position_id")), "institution": inst,
                         "reason": "no start year"})
            continue
        if appt and (sy > appt or (sy == appt and t1 == "4")):
            after.append(base)
            continue
        if ey is None or ey < sy:
            ey = sy
        if appt and ey > appt:
            ey = appt
        ti = txt(r.get("type_institution"))
        sp = space(pid, p["university"], r.get("country"), txt(r.get("eterid")), inst,
                   r.get("official_languages_country"), "position", hei=(ti == "1"))
        if not sp:
            left.append({"id": pid, "kind": "position", "what": txt(r.get("position_id")), "institution": inst,
                         "reason": "no country"})
            continue
        main = txt(r.get("main_positions")) == "1"
        steps.append({"id": pid, "position_id": txt(r.get("position_id")), "type": ptype or "Position",
                      "title": txt(r.get("title")), "institution": inst, "year_start": sy, "year_end": ey, "est": False,
                      "spine": bool(main or code == "2"), "edu": False,
                      "hei": None if ti not in ("0", "1") else ti == "1", "app": False, "level": 5,
                      "phase": PHASE_CODE.get(txt(r.get("timing_relative_to_highest_degree")) or ""), **sp})
    for p in people:
        c2 = code2.get(p["id"], [])
        if not c2:
            appt_chk.append({"id": p["id"], "appointment_A16": p["appointment"], "coded_first_appointment_start": None,
                             "note": "no position coded as the first professorial appointment"})
        elif p["appointment"] not in c2:
            appt_chk.append({"id": p["id"], "appointment_A16": p["appointment"],
                             "coded_first_appointment_start": ", ".join(str(x) for x in c2),
                             "note": "start year of the coded position differs; A.16 used"})
    # order
    S = pd.DataFrame(steps)
    S = S.sort_values(["id", "year_start", "level", "year_end"], kind="stable")
    S["order"] = S.groupby("id").cumcount() + 1
    S = S.drop(columns=["level"])
    return people, S, pd.DataFrame(left), pd.DataFrame(after), pd.DataFrame(appt_chk), pd.DataFrame(code_notes), \
        pd.DataFrame(sorted(swiss_inst.values(), key=lambda d: (d["region"] != "", -d["n_steps"]))), pd.DataFrame(eter_conf), info


def world_of(path):
    s = Path(path).read_text(encoding="utf-8")
    if path.lower().endswith(".json"):
        return s.strip()
    m = re.search(r"const WORLD\s*=\s*(\[.*?\]);\s*\n", s, re.S)
    if not m:
        raise SystemExit("Could not find the world outline in " + path)
    return m.group(1)


def page_data(people, S, public, version=None, doi=None):
    keep = ["id", "type", "title", "institution", "place", "country_node", "lang_node", "lang_same", "year_start",
            "year_end", "est", "spine", "order", "phase", "hei", "app"]
    rows = []
    for r in S[keep].itertuples(index=False):
        d = r._asdict()
        for k, v in d.items():
            if isinstance(v, float) and pd.isna(v):
                d[k] = None
            elif hasattr(v, "item"):
                d[k] = v.item()
        rows.append(d)
    ppl = [{k: v for k, v in p.items() if k != "hd_kind"} for p in people]
    if public:
        rnd = random.Random(20261111)
        ids = [p["id"] for p in ppl]
        rnd.shuffle(ids)
        alias = {pid: f"P{i + 1:03d}" for i, pid in enumerate(ids)}
        for p in ppl:
            p["id"] = alias[p["id"]]
            p["faculty"] = None
        for d in rows:
            d["id"] = alias[d["id"]]
            d["title"] = None
            if not d["app"]:
                d["institution"] = ("Degree" if d["type"] in DEG_LABEL.values() else
                                    "Higher education institution" if d["hei"] else
                                    "Organisation outside higher education" if d["hei"] is False else "Organisation")
    return {"sample": "ch4", "public": public, "made": datetime.date.today().isoformat(), "version": version, "doi": doi, "cite_title": CITE_TITLE,
            "people": ppl, "steps": rows}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", required=True, help="MASTER_DATA_*.xlsx")
    ap.add_argument("--world", required=True, help="world.json or an earlier built map page (.html)")
    ap.add_argument("--out", required=True, help="the map page to write (.html)")
    ap.add_argument("--checks", help="the checks workbook to write (.xlsx)")
    ap.add_argument("--public", action="store_true", help="page without identifiers, institution names, titles, faculties")
    ap.add_argument("--swiss-regions", help="optional .xlsx with columns institution, region (de / fr / it / de-fr)")
    ap.add_argument("--version", default="1.0.0", help="version shown in the page footer (default 1.0.0)")
    ap.add_argument("--doi", help="Zenodo DOI shown in the page footer, e.g. 10.5281/zenodo.1234567")
    ap.add_argument("--d3", help="d3.min.js (d3 version 7): put the drawing library inside the page, so that the map "
                                 "opens without internet and does not depend on a website in the archived copy")
    ap.add_argument("--template", help=argparse.SUPPRESS)
    args = ap.parse_args()

    people, S, left, after, appt_chk, codes, swiss, eter_conf, info = build(args)
    data = page_data(people, S, args.public, args.version, args.doi)
    checks = thesis_checks(people)
    tpl = Path(args.template).read_text(encoding="utf-8") if args.template else TEMPLATE
    assert "/*DATA*/" in tpl and "/*WORLD*/" in tpl, "template placeholders missing"
    page = tpl.replace("/*DATA*/", json.dumps(data, ensure_ascii=False, separators=(",", ":")))
    page = page.replace("/*WORLD*/", world_of(args.world))
    if args.d3:
        page = inline_d3(page, args.d3)
    Path(args.out).write_text(page, encoding="utf-8")

    n_deg = int(S["edu"].sum())
    nonhei = int((S["hei"] == False).sum())  # noqa: E712
    swiss_nc = int(((S["country_node"] == "CH") & S["lang_same"].isna()).sum())
    abroad_nc = int(((S["country_node"] != "CH") & S["lang_same"].isna()).sum())
    summary = [
        ("professors", len(people)),
        ("steps (degrees, positions, appointments)", len(S)),
        ("degrees", n_deg),
        ("degrees with an estimated start or end year", int(S["est"].sum())),
        ("positions outside higher education", nonhei),
        ("positions and degrees left out: began after the appointment", len(after)),
        ("rows left out: no year or no country", len(left)),
        ("professors without a PhD year", sum(1 for p in people if p["phd_year"] is None)),
        ("Swiss steps without a language region", swiss_nc),
        ("steps abroad without a language list", abroad_nc),
        ("country codes that cannot be placed on the map",
         ", ".join(sorted(set(S["country_node"]) - KNOWN_NODES)) or "none"),
        ("appointment checks (A.16 vs the coded first appointment)", len(appt_chk)),
        ("Swiss steps whose ETER ID disagrees with the name", len(eter_conf)),
        ("field still 'SSH/STEM'", sum(1 for p in people if p["field"] == "SSH/STEM")),
        ("professors whose ID prefix points to another university (sheet university_conflicts)", len(info["university_conflicts"])),
        ("field taken from (column: professors)", ", ".join(f"{k}: {v}" for k, v in info["field_from"].items())),
        ("professors with a year for the highest degree", sum(1 for p in people if p["hd_year"])),
        ("main positions of types without a stage (expected 0)", info["main positions without a stage (expected 0)"]),
        ("thesis checks that differ (sheet thesis_checks)", sum(1 for c in checks if c["same"] != "yes")),
    ]
    print(f"written {args.out} ({len(page) / 1e6:.1f} MB{', public version' if args.public else ''}"
          f"{', d3 inside the page (opens without internet)' if args.d3 else ', d3 from the internet'})")
    for k, v in summary:
        print(f"  {k}: {v}")
    for _, c in info["university_conflicts"].iterrows():
        print(f"  CHECK: {c['id']} is coded at {c.iloc[1]} (academic_institution_2025) but its ID prefix says {c.iloc[2]}; "
              f"first faculty position: {c.iloc[5]}")
    for c in checks:
        if c["same"] != "yes":
            print(f"  DIFFERS FROM THE THESIS: {c['check']}: map {c['map']}, thesis {c['thesis']}")
    if args.checks:
        about = pd.DataFrame([
            ("Made", datetime.datetime.now().strftime("%Y-%m-%d %H:%M") + f" from {xl_name(args.data)} by build_career_map.py"),
            ("people", "One row per professor: id, university, field (column field), faculty, gender, career_path, appointment (A.16), phd_year (earliest PhD), hd_year and hd_kind (highest degree, as in Chapter 4), entry_rank (A.18), seq_group (order of the main positions, Table 12) and earlier_prof (professorship before the appointment: Abroad, Switzerland, Both), both with the rules of the Chapter 4 scripts."),
            ("thesis_checks", "The map's figures next to the figures reported in the thesis (Chapter 4). 'same' = yes when they agree."),
            ("steps", "One row per degree, position or appointment, up to the first professorship. spine = degree, main or faculty position, or the appointment; edu = degree; hei = sector (True = HEI); est = estimated start or end year; app = the appointment; phase = before / during / after the PhD; country_node, place (institution level), lang_node, lang_same (True = in the hiring university's language area; empty = not coded)."),
            ("swiss_institutions", "Every Swiss institution with its map place and language region and the rule used. Empty region = not coded: fill a file with columns institution, region and pass it with --swiss-regions."),
            ("left_out", "Degrees and positions not on the map (no year or no country)."),
            ("after_appointment", "Positions and degrees that began after the first professorship (not part of the career)."),
            ("appointment_check", "Professors whose coded first-appointment position is missing or starts in another year than A.16."),
            ("codes", "Cells whose country code was fixed or derived."),
            ("university_conflicts", "Professors whose ID prefix (CH0005 UNIL, CH0009 UZH, CH0010 USI, CH0012 ETHZ) points to another university than academic_institution_2025. The map uses academic_institution_2025, like the thesis; correct the master if the coded university is wrong."),
            ("eterid_conflicts", "Swiss steps whose ETER ID points to another place than the institution name (the name is used). Many positions outside the four universities carry the ETER ID of the professor's own university."),
            ("summary", "Counts of this run."),
        ], columns=["sheet", "content"])
        with pd.ExcelWriter(args.checks, engine="openpyxl") as xw:
            about.to_excel(xw, sheet_name="About", index=False)
            pd.DataFrame(people).to_excel(xw, sheet_name="people", index=False)
            S.to_excel(xw, sheet_name="steps", index=False)
            swiss.to_excel(xw, sheet_name="swiss_institutions", index=False)
            left.to_excel(xw, sheet_name="left_out", index=False)
            after.to_excel(xw, sheet_name="after_appointment", index=False)
            appt_chk.to_excel(xw, sheet_name="appointment_check", index=False)
            codes.to_excel(xw, sheet_name="codes", index=False)
            info["university_conflicts"].to_excel(xw, sheet_name="university_conflicts", index=False)
            eter_conf.to_excel(xw, sheet_name="eterid_conflicts", index=False)
            pd.DataFrame(summary, columns=["check", "value"]).to_excel(xw, sheet_name="summary", index=False)
            pd.DataFrame(checks).to_excel(xw, sheet_name="thesis_checks", index=False)
            for ws in xw.book.worksheets:
                ws.freeze_panes = "A2"
                for col in ws.columns:
                    w = max(len(str(c.value or "")) for c in list(col)[:200])
                    ws.column_dimensions[col[0].column_letter].width = min(60, max(9, w + 2))
        print(f"written {args.checks}")


def xl_name(p):
    return Path(p).name


D3_TAG = '<script src="https://cdnjs.cloudflare.com/ajax/libs/d3/7.9.0/d3.min.js"></script>'
D3_LICENSE = """d3 (https://d3js.org), Copyright 2010-2023 Mike Bostock. ISC License:
Permission to use, copy, modify, and/or distribute this software for any purpose
with or without fee is hereby granted, provided that the above copyright notice
and this permission notice appear in all copies.
THE SOFTWARE IS PROVIDED "AS IS" AND THE AUTHOR DISCLAIMS ALL WARRANTIES WITH
REGARD TO THIS SOFTWARE INCLUDING ALL IMPLIED WARRANTIES OF MERCHANTABILITY AND
FITNESS. IN NO EVENT SHALL THE AUTHOR BE LIABLE FOR ANY SPECIAL, DIRECT,
INDIRECT, OR CONSEQUENTIAL DAMAGES OR ANY DAMAGES WHATSOEVER RESULTING FROM LOSS
OF USE, DATA OR PROFITS, WHETHER IN AN ACTION OF CONTRACT, NEGLIGENCE OR OTHER
TORTIOUS ACTION, ARISING OUT OF OR IN CONNECTION WITH THE USE OR PERFORMANCE OF
THIS SOFTWARE."""


def inline_d3(page, path):
    """Replace the link to d3 on the internet by the library itself (with its license)."""
    lib = Path(path).read_text(encoding="utf-8")
    if "d3js.org v7" not in lib[:300]:
        raise SystemExit(f"{path} does not look like d3 version 7 (d3.min.js from https://d3js.org)")
    if "</script" in lib.lower():
        raise SystemExit(f"{path} cannot be put inside the page")
    if D3_TAG not in page:
        raise SystemExit("the link to d3 is missing in the page template")
    return page.replace(D3_TAG, "<script>/*\n" + D3_LICENSE + "\n*/\n" + lib + "\n</script>")


KNOWN_NODES = {"CH", "AR", "AT", "AU", "BE", "BH", "BO", "BR", "CA", "CL", "CM", "CN", "CO", "CZ", "DE", "DK", "EC",
               "EG", "ES", "FI", "FR", "GB", "GR", "HK", "HR", "HU", "IE", "IL", "IN", "IR", "IS", "IT", "JM", "JP",
               "KG", "KR", "LB", "LI", "LU", "MG", "MT", "MW", "MX", "MY", "NL", "NO", "NZ", "PL", "PT", "RO", "RS",
               "RU", "SA", "SE", "SG", "SK", "TR", "TZ", "UA", "US", "ZA"}

# ---------------------------------------------------------------- page template (HTML, CSS, JavaScript)
# /*DATA*/ and /*WORLD*/ are replaced by the data and the world outline when the page is built.
TEMPLATE = r'''<title>Professor careers in Switzerland: an interactive map</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Barlow+Semi+Condensed:wght@400;500;600;700&family=Newsreader:opsz,wght@6..72,500;6..72,600&display=swap">
<style>
/* Layout: one working screen. Controls on top, fisheye map left, live counts right, moves table below. */
:root{
  --bg:#f1f5fa; --paper:#fbfcfe; --land:#e1e8f1; --land-ch:#cfdbea; --border-land:#c3cfdf;
  --ink:#0f2742; --ink-2:#44546a; --ink-3:#6b7a8f; --rule:#d3deea; --edge:#1b3a5c; --band:#e3ecf6; --g1:#9fb3cc;
  --s1:#2a78d6; --s2:#e34948; --s3:#1baf7a; --s4:#eda100;--s5:#8a94a3; --pc:#7b3fbf; --ps:#c2410c; --po:#6b7a8f;
  --focus:#2a78d6;
  --f-display:"Newsreader",Georgia,"Times New Roman",serif;
  --f-ui:"Barlow Semi Condensed","Arial Narrow","Helvetica Neue",Arial,sans-serif;
}
@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){
  --bg:#0b1626; --paper:#0f1d31; --land:#1a2a40; --land-ch:#24395a; --border-land:#2f4566;
  --ink:#eef3f9; --ink-2:#bfd0e4; --ink-3:#8a9bb3; --rule:#22344d; --edge:#d3deea; --band:#16263d; --g1:#3a5274;
  --s1:#3987e5; --s2:#e34948; --s3:#199e70; --s4:#c98500;--s5:#8a94a3; --pc:#a37ae0; --ps:#f08a4b; --po:#8a9bb3; --focus:#5b9ced; color-scheme:dark}}
:root[data-theme="dark"]{
  --bg:#0b1626; --paper:#0f1d31; --land:#1a2a40; --land-ch:#24395a; --border-land:#2f4566;
  --ink:#eef3f9; --ink-2:#bfd0e4; --ink-3:#8a9bb3; --rule:#22344d; --edge:#d3deea; --band:#16263d; --g1:#3a5274;
  --s1:#3987e5; --s2:#e34948; --s3:#199e70; --s4:#c98500;--s5:#8a94a3; --pc:#a37ae0; --ps:#f08a4b; --po:#8a9bb3; --focus:#5b9ced; color-scheme:dark}
*{box-sizing:border-box}
body{background:var(--bg);color:var(--ink);font-family:var(--f-ui);font-size:15px;line-height:1.4;
  padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px));padding-block:20px 40px}
.wrap{max-width:1320px;margin:0 auto;display:grid;gap:14px}
header{display:flex;flex-wrap:wrap;align-items:flex-end;justify-content:space-between;gap:8px 24px}
h1{font-family:var(--f-display);font-weight:600;font-size:clamp(24px,3.2vw,34px);line-height:1.1;margin:0;text-wrap:balance}
.kicker{font-size:12px;letter-spacing:.09em;text-transform:uppercase;color:var(--ink-3);font-weight:600;margin-bottom:4px}
.sub{color:var(--ink-2);margin:6px 0 0;max-width:68ch}
.controls{display:flex;flex-wrap:wrap;gap:10px 18px;align-items:center;background:var(--paper);border:1px solid var(--rule);border-radius:10px;padding:10px 14px}
.grp{display:flex;align-items:center;gap:8px;flex-wrap:wrap;min-width:0}
.lbl{font-size:11px;letter-spacing:.08em;text-transform:uppercase;color:var(--ink-3);font-weight:600}
button,select{font:inherit;color:var(--ink);background:var(--bg);border:1px solid var(--rule);border-radius:7px;padding:5px 10px;cursor:pointer}
button:focus-visible,select:focus-visible,input:focus-visible{outline:2px solid var(--focus);outline-offset:2px}
#play{min-width:84px;font-weight:600;background:var(--ink);color:var(--paper);border-color:var(--ink)}
.seg{display:inline-flex;border:1px solid var(--rule);border-radius:7px;overflow:hidden}
.seg button{border:0;border-radius:0;background:transparent;padding:5px 10px}
.seg button[aria-pressed="true"]{background:var(--ink);color:var(--paper)}
.time{display:flex;align-items:center;gap:12px;flex:1 1 320px;min-width:0}
#scrub{flex:1;min-width:120px;accent-color:var(--ink)}
#yr{font-variant-numeric:tabular-nums;font-weight:700;font-size:26px;min-width:4.6ch;text-align:right;line-height:1}
#yrsub{font-size:11px;color:var(--ink-3);letter-spacing:.06em;text-transform:uppercase;display:block;text-align:right}
.chips{display:flex;gap:6px;flex-wrap:wrap}
.chip{display:inline-flex;align-items:center;gap:6px;padding:4px 9px}
.chip[aria-pressed="false"]{opacity:.42}
.chip svg{flex:none}
.chip .n{color:var(--ink-3);font-variant-numeric:tabular-nums}
label.tog{display:inline-flex;gap:6px;align-items:center;cursor:pointer;color:var(--ink-2)}
.main{display:grid;grid-template-columns:minmax(0,1fr) 300px;gap:14px;align-items:start}
@media (max-width:900px){.main{grid-template-columns:minmax(0,1fr)}}
.mapbox{background:var(--paper);border:1px solid var(--rule);border-radius:10px;overflow:hidden;position:relative;min-width:0}
#map{display:block;width:100%;height:auto}
.land{fill:var(--land);stroke:var(--border-land);stroke-width:.5}
.land.ch{fill:var(--land-ch)}
.lens{fill:none;stroke:var(--ink-3);stroke-dasharray:2 4;stroke-width:1;opacity:.6}
.lenslbl{fill:var(--ink-3);font-size:11px;letter-spacing:.06em;text-transform:uppercase}
.edge{fill:none;stroke:var(--edge);stroke-linecap:round}
.edge.edu{stroke-dasharray:5 3.5}
.legend{position:absolute;left:10px;bottom:8px;display:flex;flex-wrap:wrap;gap:4px 12px;background:var(--paper);border:1px solid var(--rule);border-radius:7px;padding:5px 9px;font-size:12px;color:var(--ink-2);max-width:calc(100% - 20px)}
.legend span{display:inline-flex;align-items:center;gap:5px}
.lg-hollow{fill:var(--paper);stroke:var(--ink-2);stroke-width:1.6}
.lg-fill{fill:var(--ink-2)}
.lg-edu{stroke:var(--edge);stroke-width:2;stroke-dasharray:5 3.5}
.lg-job{stroke:var(--edge);stroke-width:2}
.status{margin-top:10px;font-size:13px;color:var(--ink-2);font-variant-numeric:tabular-nums}
.conc{stroke-width:1.2;stroke-dasharray:1.5 2.5;opacity:.85}
.pp-c{stroke:var(--pc)} .pp-s{stroke:var(--ps)} .pp-o{stroke:var(--po)}
.halo{fill:none;stroke-width:1.6;pointer-events:none}
.lg-pp{stroke-width:2;stroke-dasharray:1.5 2.5}
.ckey{position:absolute;right:10px;top:8px;display:grid;gap:3px;background:var(--paper);border:1px solid var(--rule);border-radius:7px;padding:5px 9px;font-size:12px;color:var(--ink-2)}
.ckey span{display:flex;align-items:center;gap:6px}
.ckey i{display:inline-block;width:9px;height:9px;border-radius:50%}
.lvl{display:grid;grid-template-columns:auto auto auto auto;gap:6px 10px;font-size:12.5px;align-items:baseline;color:var(--ink-2)}
.lvl>span:nth-child(4n+1){font-size:10.5px;letter-spacing:.06em;text-transform:uppercase;color:var(--ink-3);font-weight:600}
.lvl b{font-size:17px;font-variant-numeric:tabular-nums;color:var(--ink)}
.node{fill:var(--paper);stroke:var(--ink-3);stroke-width:1}
.node.usi{stroke:var(--ink);stroke-width:2}
.nlabel{fill:var(--ink);font-size:11.5px;font-weight:600;paint-order:stroke;stroke:var(--paper);stroke-width:3px;stroke-linejoin:round;pointer-events:none}
.nlabel.sm{font-size:10px;font-weight:500;fill:var(--ink-2)}
.dot{stroke:var(--paper);stroke-width:1.2;cursor:pointer}
.dot.dim{opacity:.18}
.trail{fill:none;stroke:var(--ink);stroke-width:2;stroke-dasharray:4 3;opacity:.8}
.tip{position:absolute;pointer-events:none;background:var(--ink);color:var(--paper);font-size:13px;padding:6px 9px;border-radius:6px;max-width:260px;line-height:1.3;transform:translate(-50%,calc(-100% - 12px))}
.side{display:grid;gap:14px;align-content:start;min-width:0}
.card{background:var(--paper);border:1px solid var(--rule);border-radius:10px;padding:12px 14px;min-width:0}
.card h2{font-size:12px;letter-spacing:.09em;text-transform:uppercase;color:var(--ink-3);margin:0 0 10px;font-weight:600}
.split{display:grid;grid-template-columns:repeat(3,1fr);gap:6px}
.split div{display:grid;gap:2px}
.split b{font-size:24px;font-variant-numeric:tabular-nums;line-height:1}
.split span{font-size:11.5px;color:var(--ink-2);line-height:1.15}
.bars{display:grid;gap:5px}
.bar{display:grid;grid-template-columns:132px 1fr 30px;gap:8px;align-items:center;font-size:13px}
.bar i{display:block;height:9px;background:var(--ink-2);border-radius:0 4px 4px 0;min-width:2px}
.bar em{font-style:normal;font-variant-numeric:tabular-nums;text-align:right;color:var(--ink-2)}
.bar span{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
#person ol{margin:6px 0 0;padding-left:18px;display:grid;gap:3px;font-size:13px}
#person li.cur{font-weight:700}
#person .meta{color:var(--ink-2);font-size:13px}
.hint{color:var(--ink-3);font-size:13px;margin:0}
.lower{display:grid;grid-template-columns:minmax(0,1.45fr) minmax(0,1fr);gap:14px;align-items:start}
.mhead{display:flex;flex-wrap:wrap;gap:8px 12px;align-items:center;margin-bottom:6px}
.mhead .seg button{font-size:13px;padding:4px 8px}
#mnote{margin:4px 0}
.msum{margin:4px 0 8px;font-size:13.5px;color:var(--ink);font-variant-numeric:tabular-nums}
.msum b{font-weight:700}
.tbl{max-height:380px}
@media (max-width:900px){.lower{grid-template-columns:minmax(0,1fr)}}
.tbl{max-height:300px;overflow:auto}
table{border-collapse:collapse;width:100%;font-size:13.5px}
th,td{text-align:left;padding:4px 6px;border-bottom:1px solid var(--rule)}
th{font-size:11px;letter-spacing:.08em;text-transform:uppercase;color:var(--ink-3);font-weight:600;position:sticky;top:0;background:var(--paper)}
td.n{text-align:right;font-variant-numeric:tabular-nums}
.sortb{all:unset;cursor:pointer;font:inherit;letter-spacing:inherit;text-transform:inherit;color:inherit;display:inline-flex;gap:4px;align-items:center}
.sortb:hover{color:var(--ink)}
.sortb:focus-visible{outline:2px solid var(--focus);outline-offset:2px;border-radius:3px}
.sortb span{font-size:10px;min-width:8px}
.notes{color:var(--ink-2);font-size:13.5px;margin:0;padding-left:18px;display:grid;gap:5px}
.search{display:flex;gap:6px;align-items:center}
.search input{font:inherit;color:var(--ink);background:var(--bg);border:1px solid var(--rule);border-radius:7px;padding:5px 9px;width:150px}
.dimbox{display:grid;gap:12px}
.dimbox[hidden],.main[hidden],.lower[hidden],.imgtools[hidden]{display:none}
.grp[hidden]{display:none}   /* the faculty filter in the public version */
.dimhead{display:flex;flex-wrap:wrap;gap:10px 18px;align-items:flex-end;justify-content:space-between}
.dtitle{font-size:18px;margin:0;color:var(--ink);letter-spacing:0;text-transform:none}
.dimctl{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
.dimctl .seg button{font-size:13px;padding:4px 8px}
.dimgrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,560px),1fr));gap:14px;align-items:start}
.dpanel.wide{grid-column:1/-1}
.dpanel td:first-child{white-space:nowrap}
.dpanel h3{font-size:15px;margin:0;color:var(--ink)}
.dpanel .phead{display:flex;justify-content:space-between;gap:8px;align-items:baseline;margin-bottom:4px}
.dpanel .pcopy{font-size:12px;padding:3px 8px}
.dpanel .hint{margin:2px 0 8px}
.dpanel .tbl{max-height:none}
.dpanel td.small{color:var(--ink-3);font-style:italic}
.dpanel tr.all td{font-weight:700;border-top:2px solid var(--rule)}
.dpanel .sw{display:inline-block;width:9px;height:9px;border-radius:2px;margin-right:6px;vertical-align:0}
.boxp{display:block;width:100%;height:auto;margin-top:8px}
.boxp text{fill:var(--ink-2);font-size:11px}
.boxp .bx{fill:var(--s1);fill-opacity:.25;stroke:var(--s1)}
.boxp .md{stroke:var(--ink);stroke-width:2.5}
.boxp .wh{stroke:var(--ink-3)}
.boxp .ax line,.boxp .ax path{stroke:var(--rule)}
.stack{display:flex;height:10px;border-radius:3px;overflow:hidden;min-width:90px;background:var(--rule)}
.stack i{display:block;height:100%}
.dash{color:var(--ink-3);font-size:13px;margin:0 2px}
.imgtools{display:flex;align-items:center;gap:6px;flex-wrap:wrap}
.imgtools button,.pimg{font-size:12.5px;padding:3px 8px}
.phead .btns{display:flex;gap:6px;align-items:center}
.views{display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap}
.tlbox{background:var(--paper);border:1px solid var(--rule);border-radius:10px;min-width:0;padding:10px 12px;overflow-x:auto}
#tl{display:block;width:100%;min-width:640px;height:auto}
.tl-row{fill:var(--band)}
.tl-lab{fill:var(--ink-2);font-size:12px}
.tl-head{fill:var(--ink);font-size:15px;font-weight:700}
.tl-meta{fill:var(--ink-3);font-size:12px}
.tl-bar{stroke-width:1.5}
.tl-txt{font-size:10.5px;pointer-events:none}
.tl-mark{stroke:var(--ink-3);stroke-dasharray:3 3;stroke-width:1}
.tl-marklab{fill:var(--ink-3);font-size:11px}
.tl-play{stroke:var(--focus);stroke-width:2;stroke-dasharray:5 3}
.tl-axis text{fill:var(--ink-3);font-size:11px}
.tl-axis line,.tl-axis path{stroke:var(--rule)}
.tl-conc{fill:var(--s2)}
.tl-conc.pp-c{fill:var(--pc)} .tl-conc.pp-s{fill:var(--ps)} .tl-conc.pp-o{fill:var(--po)}
.tl-bar.est{stroke-dasharray:3 2}
.tl-appt{stroke:var(--ink);stroke-width:2.5}
.tl-after{fill:var(--ink);opacity:.07;pointer-events:none}
.tl-pill{fill:var(--ink)}
.tl-pilltxt{fill:var(--paper);font-size:11.5px;font-weight:700}
.tl-apptbar{stroke:var(--ink)!important;stroke-width:3!important}
.tl-diamond{fill:var(--ink);stroke:var(--paper);stroke-width:1.2}
.tl-empty{fill:var(--ink-3);font-size:15px}
.tl-stats{fill:var(--ink-2);font-size:12.5px;font-weight:600}
.ph-b{fill:var(--land-ch)} .ph-d{fill:var(--s1);opacity:.45} .ph-a{fill:var(--g1)} .ph-n{fill:var(--rule)}
.ph-lab{fill:var(--ink);font-size:10px;font-weight:600;pointer-events:none}
.browse{display:flex;align-items:center;gap:6px;flex-wrap:wrap}
.browse select{max-width:170px}
.browse .n{color:var(--ink-3);font-size:12px;font-variant-numeric:tabular-nums}
#grp{display:block;width:100%;cursor:pointer}
.foot{color:var(--ink-2);font-size:13px;line-height:1.45;border-top:1px solid var(--rule);padding-top:10px;display:grid;gap:4px}
.foot b{color:var(--ink)}
.foot a{color:inherit}
#stg{display:block;width:100%;min-width:640px;height:auto}
.stg-ax text{fill:var(--ink-3);font-size:11px}
.stg-ax line,.stg-ax path{stroke:var(--rule)}
.stg-title{fill:var(--ink);font-size:15px;font-weight:700}
.stg-sub{fill:var(--ink-3);font-size:12px}
.stg-lab{fill:var(--ink-2);font-size:11.5px}
.stg-halo{paint-order:stroke;stroke:var(--paper);stroke-width:3px;stroke-linejoin:round;fill:var(--ink-2)}
.stg-ref{stroke:var(--ink-3);stroke-dasharray:3 3}
.lg-sw{display:inline-block;width:10px;height:10px;border-radius:2px}
@media (prefers-reduced-motion: reduce){*{scroll-behavior:auto}}
</style>

<div class="wrap">
  <header>
    <div>
      <div class="kicker">ETHZ · UZH · UNIL · USI · <span id="npeople"></span> <span id="sampletxt">professors recruited 2017–2025</span></div>
      <h1>Careers in space and time, from the first degree to the first professorship</h1>
      <p class="sub">Each mark is one professor, moving to a new place when a degree or a main position begins. Hollow circle = in a degree; filled circle = position at a higher education institution (HEI); square = position outside higher education. A career ends with the first professorship at the hiring university.</p>
    </div>
  </header>

  <div class="controls" role="group" aria-label="Animation controls">
    <div class="time">
      <button id="play" type="button">Play</button>
      <input id="scrub" type="range" min="0" max="1" step="0.01" aria-label="Time">
      <div><span id="yr">1995</span><span id="yrsub">calendar year</span></div>
    </div>
    <div class="grp"><span class="lbl">Places</span>
      <div class="seg" role="group" aria-label="Place detail">
        <button type="button" id="g-country" aria-pressed="true">Countries</button>
        <button type="button" id="g-lang" aria-pressed="false">Language areas</button>
        <button type="button" id="g-inst" aria-pressed="false">Institutions</button>
      </div>
    </div>
    <div class="grp"><span class="lbl">Show</span>
      <div class="seg" role="group" aria-label="Which steps to show">
        <button type="button" id="v-all" aria-pressed="true">Education + positions</button>
        <button type="button" id="v-edu" aria-pressed="false">Education</button>
        <button type="button" id="v-pos" aria-pressed="false">Positions</button>
      </div>
    </div>
    <div class="grp"><span class="lbl">Phase</span>
      <div class="seg" role="group" aria-label="Phase relative to the PhD">
        <button type="button" id="ph-all" aria-pressed="true">All phases</button>
        <button type="button" id="ph-before" aria-pressed="false">Before PhD</button>
        <button type="button" id="ph-during" aria-pressed="false">During PhD</button>
        <button type="button" id="ph-after" aria-pressed="false">After PhD</button>
      </div>
    </div>
    <div class="grp"><span class="lbl">Time</span>
      <div class="seg" role="group" aria-label="Time axis">
        <button type="button" id="m-cal" aria-pressed="true">Calendar</button>
        <button type="button" id="m-phd" aria-pressed="false">Years since highest degree</button>
        <button type="button" id="m-rel" aria-pressed="false">Years to appointment</button>
      </div>
    </div>
    <div class="grp"><span class="lbl">Speed</span>
      <select id="speed" aria-label="Speed"><option value="1">Slow</option><option value="2.2" selected>Normal</option><option value="4.5">Fast</option></select>
    </div>
    <div class="grp"><span class="lbl">Color by</span>
      <select id="colby" aria-label="Color the marks by"><option value="field" selected>Field</option><option value="university">University</option><option value="career_path">Career path</option><option value="lang">Language area</option><option value="seq">Order of positions</option></select>
    </div>
    <div class="grp"><span class="lbl">Career path</span><div class="chips" id="chips"></div></div>
    <div class="grp"><span class="lbl">University</span>
      <select id="uni" aria-label="University"><option value="">All four</option></select>
    </div>
    <div class="grp"><span class="lbl">Field</span>
      <select id="field" aria-label="Field"><option value="">All fields</option></select>
    </div>
    <div class="grp" id="facgrp"><span class="lbl">Faculty</span>
      <select id="fac" aria-label="Faculty"><option value="">All faculties</option></select>
    </div>
    <div class="grp"><span class="lbl">Gender</span>
      <select id="gender" aria-label="Gender"><option value="">All</option></select>
    </div>
    <div class="grp"><span class="lbl">First appointment</span>
      <select id="yfrom" aria-label="First appointment from year"></select><span class="dash">to</span>
      <select id="yto" aria-label="First appointment to year"></select>
      <span class="n" id="yn"></span>
    </div>
    <div class="grp"><span class="lbl">Entry rank</span>
      <select id="rank" aria-label="Rank at entry"><option value="">All ranks</option></select>
    </div>
    <div class="grp"><span class="lbl">Order of positions</span>
      <select id="seqf" aria-label="Order of the main positions (thesis Table 12)"><option value="">All groups</option></select>
    </div>
    <div class="grp search"><span class="lbl">Find ID</span>
      <input id="q1" list="ids" placeholder="ID" aria-label="Find a person by ID" autocomplete="off">
      <span class="lbl">Compare with</span>
      <input id="q2" list="ids" placeholder="second ID" aria-label="Compare with a second person by ID" autocomplete="off">
      <button type="button" id="qclear">Clear</button>
      <datalist id="ids"></datalist>
    </div>
    <div class="grp">
      <label class="tog"><input type="checkbox" id="t-net" checked> Network of moves</label>
      <label class="tog"><input type="checkbox" id="t-conc" checked> Positions held at the same time</label>
    </div>
  </div>

  <div class="views">
    <div class="seg" role="group" aria-label="View">
      <button type="button" id="view-map" aria-pressed="true">Map</button>
      <button type="button" id="view-tl" aria-pressed="false">Individual timeline</button>
      <button type="button" id="view-grp" aria-pressed="false">Group overview</button>
      <button type="button" id="view-stg" aria-pressed="false">Stages before the appointment</button>
      <button type="button" id="view-dim" aria-pressed="false">Dimensions</button>
    </div>
    <div class="browse"><span class="lbl">Browse filtered</span>
      <button type="button" id="bprev" aria-label="Previous person">‹ Prev</button>
      <select id="browse" aria-label="People matching the filters"></select>
      <button type="button" id="bnext" aria-label="Next person">Next ›</button>
      <span class="n" id="bcount"></span>
    </div>
    <div class="imgtools" id="viewimg"><span class="lbl">Graph</span>
      <button type="button" id="imgdl">Download PNG</button>
      <button type="button" id="imgcp">Copy image</button>
      <span class="hint" id="imgmsg" role="status"></span>
    </div>
  </div>
  <div class="main">
    <div class="tlbox" id="tlbox" hidden>
      <svg id="tl" viewBox="0 0 1000 300" role="img" aria-label="Timeline of degrees and positions for the selected people"></svg>
      <div class="legend" style="position:static;margin-top:8px;display:inline-flex" aria-label="Timeline legend">
        <span><svg width="22" height="12" aria-hidden="true"><rect x="1" y="2" width="20" height="8" rx="2" class="lg-hollow"/></svg>Degree (dashed = start or end estimated)</span>
        <span><svg width="22" height="12" aria-hidden="true"><rect x="1" y="2" width="20" height="8" rx="2" class="lg-fill"/></svg>Position at an HEI</span>
        <span><svg width="22" height="12" aria-hidden="true"><rect x="1" y="2" width="20" height="8" class="lg-fill" style="fill-opacity:.35"/></svg>Position outside higher education</span>
        <span><svg width="22" height="12" aria-hidden="true"><rect x="1" y="4" width="20" height="5" class="tl-conc pp-c"/></svg>2+ institutions before the appointment year: two countries</span>
        <span><svg width="22" height="12" aria-hidden="true"><rect x="1" y="4" width="20" height="5" class="tl-conc pp-s"/></svg>two sectors</span>
        <span><svg width="22" height="12" aria-hidden="true"><rect x="1" y="4" width="20" height="5" class="tl-conc pp-o"/></svg>other</span>
        <span><svg width="22" height="12" aria-hidden="true"><line x1="11" y1="0" x2="11" y2="12" class="tl-appt"/></svg>First professorship at the hiring university</span>
        <span><svg width="22" height="12" aria-hidden="true"><line x1="11" y1="0" x2="11" y2="12" class="tl-play"/></svg>Current year</span>
      </div>
    </div>
    <div class="tlbox" id="grpbox" hidden>
      <canvas id="grp" role="img" aria-label="One row per professor in the current filter, aligned on the first professorship, colored by the number of institutions with a position each year"></canvas>
      <div class="legend" style="position:static;margin-top:8px;display:inline-flex" aria-label="Group overview legend">
        <span><svg width="14" height="12" aria-hidden="true"><rect x="1" y="2" width="12" height="8" style="fill:var(--rule)"/></svg>In education only</span>
        <span><svg width="14" height="12" aria-hidden="true"><rect x="1" y="2" width="12" height="8" style="fill:var(--g1)"/></svg>1 institution</span>
        <span><svg width="14" height="12" aria-hidden="true"><rect x="1" y="2" width="12" height="8" style="fill:var(--s1)"/></svg>2 institutions</span>
        <span><svg width="14" height="12" aria-hidden="true"><rect x="1" y="2" width="12" height="8" style="fill:var(--s2)"/></svg>3+ institutions</span>
        <span><svg width="14" height="12" aria-hidden="true"><rect x="1" y="2" width="12" height="8" style="fill:var(--ink)"/></svg>First professorship</span>
      </div>
    </div>
    <div class="tlbox" id="stgbox" hidden>
      <svg id="stg" viewBox="0 0 1000 440" role="img" aria-label="Share of professors in a degree or on each stage, by year before the first professorship"></svg>
      <div class="legend" id="stgkey" style="position:static;margin-top:8px;display:inline-flex" aria-label="Stages legend"></div>
      <p class="hint" style="margin-top:8px">Main positions only: visiting stays, mobility during degrees, internships and adjunct roles are not counted. When positions run at the same time, the highest stage counts; a practitioner or other position counts only in years without a position on a stage. Stages as in Table 12 of the thesis: 1 teaching or research assistant; 2 postdoc or fellowship; 3 other positions below the professorship (lecturer, senior collaborator, researcher, Privatdozent); 4 a professorship elsewhere. Approximate: the thesis figures come from the analysis scripts.</p>
    </div>
    <div class="mapbox" id="mapbox">
      <svg id="map" viewBox="0 0 1000 600" role="img" aria-label="Animated map of the careers of professors recruited by ETHZ, UZH, UNIL and USI"></svg>
      <div class="tip" id="tip" hidden></div>
      <div class="ckey" id="ckey" aria-label="Color key"></div>
      <div class="legend" aria-label="Map legend">
        <span><svg width="14" height="14" viewBox="-7 -7 14 14" aria-hidden="true"><circle r="4.5" class="lg-hollow"/></svg>Degree</span>
        <span><svg width="14" height="14" viewBox="-7 -7 14 14" aria-hidden="true"><circle r="4.5" class="lg-fill"/></svg>Position at an HEI</span>
        <span><svg width="14" height="14" viewBox="-7 -7 14 14" aria-hidden="true"><rect x="-4" y="-4" width="8" height="8" class="lg-fill"/></svg>Position outside higher education</span>
        <span><svg width="26" height="10" aria-hidden="true"><line x1="1" y1="5" x2="25" y2="5" class="lg-edu"/></svg>Move into a degree</span>
        <span><svg width="26" height="10" aria-hidden="true"><line x1="1" y1="5" x2="25" y2="5" class="lg-job"/></svg>Move into a position</span>
        <span><svg width="26" height="10" aria-hidden="true"><line x1="1" y1="5" x2="25" y2="5" class="lg-pp pp-c"/></svg>Same time: two countries</span>
        <span><svg width="26" height="10" aria-hidden="true"><line x1="1" y1="5" x2="25" y2="5" class="lg-pp pp-s"/></svg>two sectors</span>
        <span><svg width="26" height="10" aria-hidden="true"><line x1="1" y1="5" x2="25" y2="5" class="lg-pp pp-o"/></svg>other</span>
      </div>
    </div>
    <div class="side">
      <div class="card"><h2>Where they are at this moment</h2>
        <div class="lvl" id="split"></div>
        <p class="hint" style="margin-top:6px;font-size:12px">Language area: same = the hiring university’s language.</p>
        <div class="status" id="status"></div>
        <div class="status" id="status2"></div>
      </div>
      <div class="card"><h2>Busiest places now</h2><div class="bars" id="bars"></div></div>
      <div class="card" id="person"><h2>One trajectory</h2><p class="hint">Click a mark on the map to follow one person. Click empty map to clear.</p></div>
    </div>
  </div>

  <section id="dimbox" class="dimbox" hidden aria-label="Dimensions">
    <div class="dimhead">
      <div>
        <h2 class="dtitle">Careers up to the first professorship: space and time</h2>
        <p class="hint" id="dimn"></p>
      </div>
      <div class="dimctl">
        <span class="lbl">Compare by</span>
        <div class="seg" role="group" aria-label="Compare by" id="dimby"></div>
        <button type="button" id="xlsx">Download all (Excel)</button><span class="hint" id="xlsxmsg" role="status"></span>
      </div>
    </div>
    <div class="dimgrid" id="dimgrid"></div>
  </section>

  <div class="lower">
    <div class="card">
      <div class="mhead">
        <h2 style="margin:0">Moves and careers</h2>
        <div class="seg" role="group" aria-label="Table">
          <button type="button" class="mtab" data-tab="moves" aria-pressed="true">Moves</button>
          <button type="button" class="mtab" data-tab="recruit" aria-pressed="false">Recruited from</button>
          <button type="button" class="mtab" data-tab="balance" aria-pressed="false">Balance</button>
          <button type="button" class="mtab" data-tab="paths" aria-pressed="false">Paths</button>
          <button type="button" class="mtab" data-tab="mobility" aria-pressed="false">Mobility</button>
        </div>
        <button type="button" id="copyt">Copy table</button><span class="hint" id="copied" role="status"></span>
      </div>
      <p class="hint" id="mnote"></p>
      <p class="msum" id="msum"></p>
      <div class="tbl"><table id="mtable"><thead id="mth"></thead><tbody id="tb"></tbody></table></div>
    </div>
    <div class="card"><h2>How to read it</h2>
      <ul class="notes">
        <li><b>A career</b> starts with the earliest degree in the CV and ends with the first professorship (assistant, associate or full) at the hiring university. Positions that began later are not shown; end years are cut at the appointment.</li>
        <li><b>Marks.</b> Hollow circle = in a degree; filled circle = position at a higher education institution (HEI); square = position outside higher education. A mark moves along the person’s main path: degrees, main positions, faculty posts and the appointment. Visiting stays, mobility during studies, internships and adjunct roles stay off the main path.</li>
        <li><b>Places.</b> <b>Countries</b> treats Switzerland as one place. <b>Language areas</b> splits Switzerland into its German-, French- and Italian-speaking regions (Fribourg and Biel/Bienne bilingual); abroad, places stay countries. <b>Institutions</b> separates ETHZ, UZH, UNIL and USI from other Swiss institutions (grouped by city; Ticino (other) = EOC, SUPSI, IRB, IOR and similar); abroad, institutions are grouped by country.</li>
        <li><b>Language area of the hiring university</b> (Color by → Language area): a step lies in it when the university’s language (German for ETHZ and UZH, French for UNIL, Italian for USI) is an official language at its location. Abroad: the country’s official languages as coded in the data (so Belgium counts as German-, French- and Dutch-speaking). In Switzerland: the language region of the institution’s location; grey = not coded.</li>
        <li><b>Time.</b> <b>Calendar</b> years; <b>Years since highest degree</b> (year 0 = the first PhD; for professors without a PhD, their highest degree, as in Chapter 4 of the thesis; people without that year are not shown); <b>Years to appointment</b> (year 0 = the first professorship, so the arrival becomes one shared moment).</li>
        <li><b>Field</b> is the field coded for each professor in the thesis data (social sciences and humanities, STEM, health), the same as in Chapters 4 and 5.</li>
        <li><b>Degree start years</b> come from the CV where it gives them; otherwise they are estimated from graduation (bachelor −3, master −2, PhD −4, habilitation −1 years). Estimated bars are dashed in the timeline.</li>
        <li><b>Positions held at the same time</b>: a dotted line goes from a person to any other place where they hold a position in the same year, and a ring marks the person. Color = purpose: two countries; two sectors (HEI and outside higher education, same country); other. Visiting stays, mobility during degrees, internships and traineeships are not counted. A “transition” purpose is not separated yet.</li>
        <li><b>Phase</b> keeps only the steps before, during or after the PhD. Positions use the coded phase (relative to the highest degree); degrees: PhD = during, habilitation = after, other degrees before or after by completion year. Without a PhD, the highest degree takes the PhD’s place.</li>
        <li><b>Individual timeline</b>: one person’s degrees and positions as bars, one row per place, with the PhD and the first professorship marked. Colored ticks under the bars = years with positions at two or more institutions, by purpose. “Compare with” stacks a second person on the same time axis.</li>
        <li><b>Group overview</b>: everyone in the current filter as one thin row, aligned on the first professorship and sorted by years from the highest degree; color = number of institutions with a position that year. Click a row to open that person’s timeline.</li>
        <li><b>Moves and careers</b>: every move (with its phase), where people were just before the appointment (<b>Recruited from</b>), arrivals and departures per place (<b>Balance</b>), the most common sequences of places (<b>Paths</b>) and moves per group (<b>Mobility</b>), all at the current place level. Click a column to sort; <b>Copy table</b> copies it for Excel or Word.</li>
        <li><b>Order of positions</b> (Color by, filter, Dimensions) puts each career in one of the groups of Table 12 of the thesis, by the order of the main positions between the highest degree and the appointment: stages in rising order (highest stage: postdoc, a position below the professorship, or a professorship elsewhere), at least one practitioner position, a lower stage after a higher one, or no main position after the highest degree. It is computed with the rules of the Chapter 4 scripts, so the counts match the thesis.</li>
        <li><b>Stages before the appointment</b> shows, for each of the 20 years before the first professorship, the share of professors in a degree or on each stage, for the current filters.</li>
        <li><b>Dimensions</b> compares groups (field, university, entry rank, gender, cohort, career path, order of positions) on space and time. The figures on this page are approximate and meant for exploration, except the panels marked “as in the thesis” (years from the highest degree, order of positions, earlier professorships), which follow the rules of the Chapter 4 scripts. Every figure in the thesis comes from the analysis scripts.</li>
        <li><b>Graph: Download PNG / Copy image</b> saves the map, timeline or group overview you are looking at, with the filters and year written underneath.</li>
      </ul>
    </div>
  </div>
  <footer class="foot" id="about"></footer>
</div>

<script src="https://cdnjs.cloudflare.com/ajax/libs/d3/7.9.0/d3.min.js"></script>
<script>
const DATA = /*DATA*/;
const WORLD = /*WORLD*/;

const PATHS=["Internationals","Transiters","Returners","Nationals","Others"].filter(k=>k!=="Others"||DATA.people.some(p=>p.career_path==="Others"));
const SHAPE={Internationals:d3.symbolCircle,Transiters:d3.symbolSquare,Returners:d3.symbolTriangle,Nationals:d3.symbolDiamond,Others:d3.symbolCross};
const SVAR={Internationals:"--s1",Transiters:"--s2",Returners:"--s3",Nationals:"--s4",Others:"--s5"};
const FCOL={SSH:"--s1",STEM:"--s2",Health:"--s3","SSH/STEM":"--s5"};
const UCOL={ETHZ:"--s1",UZH:"--s2",UNIL:"--s3",USI:"--s4"};
// order of the main positions between the highest degree and the appointment (thesis Table 12)
const SEQG=["Rising order: postdoc","Rising order: below the professorship","Rising order: professorship elsewhere","At least one practitioner position","A lower stage after a higher one","No main position after the highest degree"];
const SCOL={"Rising order: postdoc":"--s1","Rising order: below the professorship":"--s3","Rising order: professorship elsewhere":"--pc","At least one practitioner position":"--ps","A lower stage after a higher one":"--po","No main position after the highest degree":"--s4"};
const RISING=new Set(SEQG.slice(0,3));
let COLBY="field";
const colVar=(p,step)=>COLBY==="university"?UCOL[p.university]:COLBY==="seq"?(SCOL[p.seq_group]||"--s5"):COLBY==="career_path"?(SVAR[p.career_path]||"--s5"):COLBY==="lang"?(step&&step.lang_same===true?"--s1":step&&step.lang_same===false?"--s4":"--s5"):(FCOL[p.field]||"--s5");
const css=v=>getComputedStyle(document.documentElement).getPropertyValue(v).trim();
const PLACES={ // lat, lon (Swiss cities slightly schematic so they don't overlap)
 "USI":[46.0,8.95],"Ticino (other)":[46.42,8.62],"ETHZ":[47.5,8.38],"UZH":[47.4,8.74],"Zurich (other)":[47.24,8.5],
 "Bern":[46.95,7.45],"Basel":[47.58,7.6],"UNIL":[46.58,6.5],"Lausanne (other)":[46.42,6.8],"Geneva":[46.2,6.12],"Fribourg":[46.72,7.0],"Neuchâtel":[47.05,6.9],"St. Gallen":[47.43,9.4],
 "Lucerne":[47.05,8.3],"Switzerland (other)":[46.72,8.1],CH:[46.8,8.2],
 "CH-de":[47.38,8.6],"CH-fr":[46.5,6.8],"CH-it":[46.1,8.9],"CH-bi":[46.9,7.2],"CH-nc":[46.72,8.05],
 AT:[47.6,14.6],AU:[-25,134],BE:[50.7,4.5],CA:[45.5,-74],CZ:[49.9,15.4],DE:[51.2,10.4],DK:[56.0,9.6],ES:[40.3,-3.7],
 FR:[46.9,2.3],GB:[52.8,-1.6],HU:[47.2,19.3],IE:[53.2,-8.0],IT:[42.9,12.4],MT:[35.9,14.4],NL:[52.3,5.5],NO:[60.5,9.5],
 PL:[52.0,19.2],SE:[59.0,15.8],SG:[1.35,103.8],US:[40.5,-84],
 TR:[39.5,33],JP:[36,138],IL:[31.6,34.9],GR:[39.2,22],IN:[22,79],RU:[55.7,37.6],PT:[39.6,-8.2],SK:[48.7,19.6],CN:[35,104],
 ZA:[-30,25],NZ:[-41,174],HR:[45.3,15.6],UA:[49.2,31.5],LU:[49.75,6.1],KR:[36.5,127.8],RS:[44.1,20.9],IS:[64.9,-18.6],
 BR:[-14,-51],CL:[-33,-71],MX:[23,-102],LI:[47.16,9.55],BH:[26,50.5],FI:[61.9,25.7],JM:[18.1,-77.3],HK:[22.3,114.2],
 EC:[-1.8,-78],TZ:[-6.4,34.9],EG:[26.8,30.8],MG:[-18.8,46.9],BO:[-16.3,-63.6],LB:[33.9,35.9],AR:[-38,-63.6],CM:[7.4,12.4],
 RO:[45.9,25],IR:[32.4,53.7],KG:[41.2,74.8],MW:[-13.3,34.3],MY:[4.2,102],CO:[4.6,-74],SA:[23.9,45]};
const PNAME={"CH-de":"German-speaking CH","CH-fr":"French-speaking CH","CH-it":"Italian-speaking CH","CH-bi":"Bilingual CH (Fribourg, Biel)","CH-nc":"CH, region not coded",TR:"Türkiye",JP:"Japan",IL:"Israel",GR:"Greece",IN:"India",RU:"Russia",PT:"Portugal",SK:"Slovakia",CN:"China",ZA:"South Africa",NZ:"New Zealand",HR:"Croatia",UA:"Ukraine",LU:"Luxembourg",KR:"South Korea",RS:"Serbia",IS:"Iceland",BR:"Brazil",CL:"Chile",MX:"Mexico",LI:"Liechtenstein",BH:"Bahrain",FI:"Finland",JM:"Jamaica",HK:"Hong Kong",EC:"Ecuador",TZ:"Tanzania",EG:"Egypt",MG:"Madagascar",BO:"Bolivia",LB:"Lebanon",AR:"Argentina",CM:"Cameroon",RO:"Romania",IR:"Iran",KG:"Kyrgyzstan",MW:"Malawi",MY:"Malaysia",CO:"Colombia",SA:"Saudi Arabia",CH:"Switzerland",AT:"Austria",AU:"Australia",BE:"Belgium",CA:"Canada",CZ:"Czechia",DE:"Germany",DK:"Denmark",ES:"Spain",FR:"France",GB:"United Kingdom",HU:"Hungary",IE:"Ireland",IT:"Italy",MT:"Malta",NL:"Netherlands",NO:"Norway",PL:"Poland",SE:"Sweden",SG:"Singapore",US:"United States"};
const UNIS=["ETHZ","UZH","UNIL","USI"];
const SWISS=new Set(["USI","ETHZ","UZH","UNIL","Zurich (other)","Lausanne (other)","Ticino (other)","Bern","Basel","Geneva","Fribourg","Neuchâtel","St. Gallen","Lucerne","Switzerland (other)","CH","CH-de","CH-fr","CH-it","CH-bi","CH-nc"]);
const GNAME={country:"countries",lang:"language areas",inst:"institutions"};
const nm=p=>PNAME[p]||p;
const W=1000,H=600, MOVE=0.75, END=2025.99;

// ---------- projection with a fisheye lens on Switzerland ----------
const proj=d3.geoNaturalEarth1().rotate([-20,0]);
proj.fitExtent([[18,18],[W-18,H-18]],{type:"MultiPoint",coordinates:[[-92,27],[42,27],[42,66],[-92,66],[-30,70]]});
let C,R,K,GRAN="country";
const LENS={inst:{c:[8.2,46.8],R:185,K:8,label:"Switzerland enlarged · neighbours compressed"},
            lang:{c:[8.2,46.8],R:185,K:8,label:"Switzerland enlarged · neighbours compressed"},
            country:{c:[9,48.5],R:255,K:2.6,label:"Europe enlarged"}};
const pk=s=>GRAN==="country"?s.country_node:GRAN==="lang"?s.lang_node:s.place;
function fish(x,y){const dx=x-C[0],dy=y-C[1],d=Math.hypot(dx,dy);if(d>=R||d===0)return[x,y];
  const u=d/R, nd=R*(K+1)*u/(K*u+1); return[C[0]+dx/d*nd,C[1]+dy/d*nd];}
const P=ll=>{const p=proj([ll[1],ll[0]]);const f=fish(p[0],p[1]);return[Math.max(14,Math.min(W-14,f[0])),Math.max(14,Math.min(H-14,f[1]))];};
const fishProj={stream:s=>proj.stream({point(x,y){const f=fish(x,y);s.point(f[0],f[1]);},lineStart(){s.lineStart()},lineEnd(){s.lineEnd()},polygonStart(){s.polygonStart()},polygonEnd(){s.polygonEnd()},sphere(){s.sphere()}})};
const NODE={};
function setLens(){const L=LENS[GRAN];C=proj(L.c);R=L.R;K=L.K;for(const k in PLACES)NODE[k]=P(PLACES[k]);}
setLens();

// ---------- data prep ----------
const people=DATA.people.map(p=>({...p}));
const byId=new Map(people.map(p=>[p.id,p]));
const DEG=new Set(["Bachelor","Master","PhD","Habilitation"]);
const isDeg=t=>DEG.has(t);
let SHOW="all", PHASE="all";
let TAB="moves", lastTbl=0, tblDirty=true, lastTable=null;
const inPhase=s=>PHASE==="all"||s.phase===PHASE;
for(const p of people){p.steps=[];p.spine=[];p.spineAll=[];}
for(const s of DATA.steps){const p=byId.get(s.id);if(!p||!NODE[s.place]||!NODE[s.country_node]||!NODE[s.lang_node])continue;p.steps.push(s);}
for(const p of people){
  p.steps.sort((a,b)=>a.year_start-b.year_start||a.order-b.order);
  let lastY=null,dup=0;
  for(const s of p.steps.filter(s=>s.spine)){
    dup=(s.year_start===lastY)?dup+1:0; lastY=s.year_start;
    p.spineAll.push({...s,t:s.year_start+dup*0.3,edu:isDeg(s.type)});
  }
}
function computeMoves(){tblDirty=true;for(const p of people){
  p.spine=p.spineAll.filter(s=>(SHOW==="all"||(SHOW==="edu"?s.edu:!s.edu))&&inPhase(s));
  p.moves=[];for(let i=1;i<p.spine.length;i++){const a=pk(p.spine[i-1]),b=pk(p.spine[i]);if(a!==b)p.moves.push({from:a,to:b,t:p.spine[i].t,kind:p.spine[i].edu?"edu":"job",phase:p.spine[i].phase||"unknown",fromRaw:p.spine[i-1].place,toRaw:p.spine[i].place});}}}
computeMoves();
const yMin=d3.min(people,p=>p.spineAll.length?p.spineAll[0].t:Infinity);
const rng=off=>{const v=people.filter(p=>off(p)!=null&&p.spineAll.length);return[Math.floor(d3.min(v,p=>p.spineAll[0].t-off(p))),Math.ceil(d3.max(v,p=>END-off(p)))];};
const RANGE={cal:[Math.floor(yMin),END],rel:rng(p=>p.appointment),phd:rng(p=>p.hd_year)};

// ---------- state ----------
const st={mode:"cal",T:1995,playing:!matchMedia("(prefers-reduced-motion: reduce)").matches,speed:2.2,paths:new Set(PATHS),fac:"",net:true,conc:false,sel:null,cmp:null,uni:"",field:"",seq:"",view:"map"};
// appointment-year range and 5-year cohorts (ending 2025), clipped to the data
const APPY=people.map(p=>p.appointment).filter(v=>v!=null);
const YMIN=d3.min(APPY), YMAX=d3.max(APPY);
st.yfrom=YMIN; st.yto=YMAX;
const cohortOf=p=>{const y=p.appointment;if(y==null)return null;const hi=2025-5*Math.floor((2025-y)/5),lo=Math.max(hi-4,YMIN);return lo===hi?String(hi):`${lo}–${hi}`;};
const inYears=p=>{const y=p.appointment;if(st.yfrom===YMIN&&st.yto===YMAX)return true;return y!=null&&y>=st.yfrom&&y<=st.yto;};
const entryOf=p=>p.entry_rank||"Not recorded";
const genderOf=p=>p.gender||"Not recorded";
const visible=p=>st.paths.has(p.career_path)&&(!st.uni||p.university===st.uni)&&(!st.field||p.field===st.field)&&(!st.fac||p.university+"|"+p.faculty===st.fac)
  &&(!st.gender||genderOf(p)===st.gender)&&inYears(p)&&(!st.rank||entryOf(p)===st.rank)&&(!st.seq||p.seq_group===st.seq);
const offOf=p=>st.mode==="rel"?(p.appointment??NaN):st.mode==="phd"?(p.hd_year??NaN):0;
const localY=p=>st.T+offOf(p);

// ---------- static map ----------
const svg=d3.select("#map");
const gLand=svg.append("g"), gEdge=svg.append("g"), gConc=svg.append("g"), gTrail=svg.append("g"), gNode=svg.append("g"), gHalo=svg.append("g"), gDot=svg.append("g"), gLab=svg.append("g");
const path=d3.geoPath(fishProj);
const defs=svg.append("defs");
defs.append("marker").attr("id","arr").attr("viewBox","0 0 10 10").attr("refX",9).attr("refY",5).attr("markerUnits","userSpaceOnUse").attr("markerWidth",7).attr("markerHeight",7).attr("orient","auto-start-reverse")
  .append("path").attr("d","M0,1 L9,5 L0,9 z").style("fill","var(--edge)");

const usedSteps=people.flatMap(p=>p.steps);
let nodeSel,labSel;
function drawStatic(){
  setLens();
  gLand.selectAll("*").remove();
  gLand.selectAll("path").data(WORLD).join("path").attr("class",d=>"land"+(d.id==="756"?" ch":"")).attr("d",d=>path(d.g));
  gLand.append("circle").attr("class","lens").attr("cx",C[0]).attr("cy",C[1]).attr("r",R);
  gLand.append("text").attr("class","lenslbl").attr("x",C[0]).attr("y",Math.min(H-8,C[1]+R+14)).attr("text-anchor","middle").text(LENS[GRAN].label);
  const nodes=[...new Set(usedSteps.map(pk))].filter(k=>NODE[k]).map(k=>({k,x:NODE[k][0],y:NODE[k][1]}));
  nodeSel=gNode.selectAll("circle").data(nodes,d=>d.k).join("circle").attr("class",d=>"node"+(UNIS.includes(d.k)||d.k==="CH"?" usi":"")).attr("cx",d=>d.x).attr("cy",d=>d.y).attr("r",3);
  labSel=gLab.selectAll("text").data(nodes,d=>d.k).join("text").attr("class",d=>"nlabel"+(SWISS.has(d.k)&&!UNIS.includes(d.k)?" sm":""))
    .attr("x",d=>d.x+(LABEL_OFF[d.k]||[8,4])[0]).attr("y",d=>d.y+(LABEL_OFF[d.k]||[8,4])[1]).attr("text-anchor",d=>(LABEL_OFF[d.k]||[0,0,"start"])[2]).text(d=>nm(d.k));
  gEdge.selectAll("*").remove();gConc.selectAll("*").remove();gHalo.selectAll("*").remove();gTrail.selectAll("*").remove();
  for(const p of people)p.dx=null;
}
const LABEL_OFF={"USI":[0,24,"middle"],"CH":[0,24,"middle"],"Ticino (other)":[-8,-6,"end"],"ETHZ":[-7,-6,"end"],"UZH":[7,-6,"start"],"Zurich (other)":[7,8,"start"],"UNIL":[-7,-4,"end"],"Lausanne (other)":[-7,8,"end"],"Bern":[-7,4,"end"],"Basel":[-6,-6,"end"],"Geneva":[-7,6,"end"],"Fribourg":[-7,4,"end"],"Neuchâtel":[-7,-4,"end"],"St. Gallen":[7,-4,"start"],"Lucerne":[6,-6,"start"],"Switzerland (other)":[7,4,"start"],"CH-de":[8,-8,"start"],"CH-fr":[0,20,"middle"],"CH-it":[0,24,"middle"],"CH-bi":[-8,-8,"end"],"CH-nc":[8,12,"start"]};
drawStatic();

// dots
let SP=5.2, BIG=false;
const kindOf=step=>isDeg(step.type)?"edu":step.hei===false?"non":"hei";
const symK=(k,big)=>d3.symbol(k==="non"?d3.symbolSquare:d3.symbolCircle,(k==="non"?0.85:1)*(big?48:17))();
const dotSel=gDot.selectAll("path").data(people).join("path").attr("class","dot").attr("d",symK("hei",false))
  .style("fill",p=>`var(${colVar(p,null)})`).attr("opacity",0);
for(const p of people){p.dx=null;p.dy=null;}

// ---------- controls ----------
const chips=d3.select("#chips").selectAll("button").data(PATHS).join("button").attr("type","button").attr("class","chip").attr("aria-pressed","true")
  .html(k=>`<svg width="12" height="12" viewBox="-7 -7 14 14" aria-hidden="true"><path d="${d3.symbol(d3.symbolCircle,70)()}" style="fill:var(${SVAR[k]})"/></svg>${k} <span class="n">${people.filter(p=>p.career_path===k).length}</span>`)
  .on("click",function(e,k){st.paths.has(k)?st.paths.delete(k):st.paths.add(k);if(!st.paths.size)st.paths.add(k);chips.attr("aria-pressed",d=>st.paths.has(d));refreshStatic();});
const cnt=f=>people.filter(f).length;
d3.select("#uni").selectAll("option.u").data(UNIS).join("option").attr("class","u").attr("value",d=>d).text(d=>`${d} (${cnt(p=>p.university===d)})`);
const fields=[...new Set(people.map(p=>p.field).filter(Boolean))].sort();
d3.select("#field").selectAll("option.f").data(fields).join("option").attr("class","f").attr("value",d=>d).text(d=>`${d} (${cnt(p=>p.field===d)})`);
function fillFac(){
  const pool=people.filter(p=>p.faculty&&(!st.uni||p.university===st.uni)&&(!st.field||p.field===st.field));
  const facs=[...d3.rollup(pool,v=>v.length,p=>p.university+"|"+p.faculty)].sort((a,b)=>d3.ascending(a[0],b[0]));
  const sel=d3.select("#fac");
  sel.selectAll("option.f").data(facs,d=>d[0]).join("option").attr("class","f").attr("value",d=>d[0]).text(d=>`${st.uni?"":d[0].split("|")[0]+" · "}${d[0].split("|")[1]} (${d[1]})`);
  st.fac="";sel.property("value","");
}
fillFac();
d3.select("#uni").on("change",e=>{st.uni=e.target.value;fillFac();refreshStatic();});
d3.select("#field").on("change",e=>{st.field=e.target.value;fillFac();refreshStatic();});
d3.select("#fac").on("change",e=>{st.fac=e.target.value;refreshStatic();});
const GENDERS=["Female","Male"].concat(people.some(p=>!p.gender)?["Not recorded"]:[]);
const COHORTS=[...new Set(people.map(cohortOf).filter(Boolean))].sort();
const YEARS=d3.range(YMIN,YMAX+1);
const ENTRIES=["Assistant Professor","Associate Professor","Full Professor","Other title","Not recorded"].filter(r=>people.some(p=>entryOf(p)===r));
d3.select("#gender").selectAll("option.o").data(GENDERS).join("option").attr("class","o").attr("value",d=>d).text(d=>`${d} (${cnt(p=>genderOf(p)===d)})`);
d3.select("#yfrom").selectAll("option").data(YEARS).join("option").attr("value",d=>d).text(d=>d);
d3.select("#yto").selectAll("option").data(YEARS).join("option").attr("value",d=>d).text(d=>d);
d3.select("#yfrom").property("value",YMIN);d3.select("#yto").property("value",YMAX);
function setYears(){let a=+d3.select("#yfrom").property("value"),b=+d3.select("#yto").property("value");if(a>b){[a,b]=[b,a];d3.select("#yfrom").property("value",a);d3.select("#yto").property("value",b);}
  st.yfrom=a;st.yto=b;d3.select("#yn").text(`(${cnt(p=>p.appointment!=null&&p.appointment>=a&&p.appointment<=b)})`);refreshStatic();}
d3.select("#rank").selectAll("option.o").data(ENTRIES).join("option").attr("class","o").attr("value",d=>d).text(d=>`${d} (${cnt(p=>entryOf(p)===d)})`);
d3.select("#gender").on("change",e=>{st.gender=e.target.value;refreshStatic();});
d3.select("#yfrom").on("change",setYears);d3.select("#yto").on("change",setYears);
d3.select("#yn").text(`(${APPY.length})`);
d3.select("#rank").on("change",e=>{st.rank=e.target.value;refreshStatic();});
d3.select("#seqf").selectAll("option.o").data(SEQG.filter(g=>people.some(p=>p.seq_group===g))).join("option").attr("class","o").attr("value",d=>d).text(d=>`${d} (${cnt(p=>p.seq_group===d)})`);
d3.select("#seqf").on("change",e=>{st.seq=e.target.value;refreshStatic();});
d3.select("#speed").on("change",e=>st.speed=+e.target.value);
d3.select("#t-net").on("change",e=>{st.net=e.target.checked;});
d3.select("#t-conc").on("change",e=>{st.conc=e.target.checked;if(!st.conc){gConc.selectAll("*").remove();gHalo.selectAll("*").remove();}});
function drawKey(){const m=COLBY==="field"?[["SSH","--s1"],["STEM","--s2"],["Health","--s3"],["SSH/STEM (to decide)","--s5"]].filter(([l])=>l!=="SSH/STEM (to decide)"||people.some(p=>p.field==="SSH/STEM")):COLBY==="university"?UNIS.map(u=>[u,UCOL[u]]):COLBY==="career_path"?PATHS.map(k=>[k,SVAR[k]]):COLBY==="seq"?SEQG.map(k=>[k,SCOL[k]]):[["In the hiring university’s language area","--s1"],["In another language area","--s4"],["Not coded","--s5"]];
  d3.select("#ckey").html(m.map(([l,v])=>`<span><i style="background:var(${v})"></i>${l}</span>`).join(""));}
function setColby(v){COLBY=v;d3.select("#colby").property("value",v);drawKey();tlKey="";}
d3.select("#colby").on("change",e=>setColby(e.target.value));
drawKey();
const scrub=document.getElementById("scrub");
function setMode(m){
  if(m===st.mode)return;
  // keep the frame meaningful when switching
  st.T = m==="rel" ? -10 : m==="phd" ? -6 : 1995;
  st.mode=m; ["cal","phd","rel"].forEach(k=>d3.select("#m-"+k).attr("aria-pressed",k===m));
  scrub.min=RANGE[m][0];scrub.max=RANGE[m][1]; d3.select("#yrsub").text(m==="cal"?"calendar year":m==="phd"?"years since highest degree":"years to appointment");
  for(const p of people){p.dx=null;}
  tlKey="";
}
function setGran(g){if(g===GRAN)return;GRAN=g;tlKey="";tblDirty=true;["country","lang","inst"].forEach(k=>d3.select("#g-"+k).attr("aria-pressed",k===g));if(g==="lang"&&COLBY!=="lang")setColby("lang");computeMoves();drawStatic();}
function setShow(v){if(v===SHOW)return;SHOW=v;["all","edu","pos"].forEach(k=>d3.select("#v-"+k).attr("aria-pressed",k===v));computeMoves();for(const p of people)p.dx=null;gEdge.selectAll("*").remove();gTrail.selectAll("*").remove();gConc.selectAll("*").remove();gHalo.selectAll("*").remove();}
["all","edu","pos"].forEach(k=>d3.select("#v-"+k).on("click",()=>setShow(k)));
function setPhase(v){if(v===PHASE)return;PHASE=v;["all","before","during","after"].forEach(k=>d3.select("#ph-"+k).attr("aria-pressed",k===v));computeMoves();for(const p of people)p.dx=null;gEdge.selectAll("*").remove();gTrail.selectAll("*").remove();tlKey="";}
["all","before","during","after"].forEach(k=>d3.select("#ph-"+k).on("click",()=>setPhase(k)));
d3.select("#g-country").on("click",()=>setGran("country"));d3.select("#g-lang").on("click",()=>setGran("lang"));d3.select("#g-inst").on("click",()=>setGran("inst"));
d3.select("#m-cal").on("click",()=>setMode("cal"));d3.select("#m-phd").on("click",()=>setMode("phd"));d3.select("#m-rel").on("click",()=>setMode("rel"));
scrub.min=RANGE.cal[0];scrub.max=RANGE.cal[1];scrub.value=st.T;
scrub.addEventListener("input",()=>{st.T=+scrub.value;});
const playBtn=document.getElementById("play");
function setPlay(v){st.playing=v;playBtn.textContent=v?"Pause":"Play";}
playBtn.addEventListener("click",()=>{if(!st.playing&&st.T>=RANGE[st.mode][1]-0.01)st.T=RANGE[st.mode][0];setPlay(!st.playing);});
setPlay(st.playing);
document.getElementById("npeople").textContent=people.length;
document.getElementById("q1").placeholder="e.g. "+(DATA.people[0]?DATA.people[0].id:"");
if(DATA.public){document.getElementById("sampletxt").textContent="professors recruited 2017–2025 · public version (no identifiers, institution names or faculties)";document.getElementById("facgrp").hidden=true;document.getElementById("q1").placeholder="e.g. P001";}

// ---------- per-frame geometry ----------
function curve(a,b,u,bend=0.2){ // point on a gentle arc from a to b
  const mx=(a[0]+b[0])/2,my=(a[1]+b[1])/2,dx=b[0]-a[0],dy=b[1]-a[1];
  const cx=mx-dy*bend,cy=my+dx*bend;
  return[(1-u)*(1-u)*a[0]+2*(1-u)*u*cx+u*u*b[0],(1-u)*(1-u)*a[1]+2*(1-u)*u*cy+u*u*b[1]];
}
function arcD(a,b,shrink,bend=0.2){const mx=(a[0]+b[0])/2,my=(a[1]+b[1])/2,dx=b[0]-a[0],dy=b[1]-a[1],L=Math.hypot(dx,dy)||1;
  const cx=mx-dy*bend,cy=my+dx*bend; // end slightly short of node
  const e=curve(a,b,1-Math.min(.25,shrink/L),bend);
  return`M${a[0]},${a[1]}Q${cx},${cy} ${e[0]},${e[1]}`;}
function stateOf(p){
  const y=localY(p); if(isNaN(y)||!p.spine.length||y<p.spine[0].t||y>END)return null;
  if(SHOW==="edu"||PHASE==="before"||PHASE==="during"){const l=p.spine[p.spine.length-1];if(y>(l.year_end??l.year_start)+0.99)return null;}
  let k=0;for(let i=0;i<p.spine.length;i++)if(p.spine[i].t<=y)k=i;
  const cur=p.spine[k], here=pk(cur);
  if(k>0&&pk(p.spine[k-1])!==here&&y-cur.t<MOVE){
    const u=d3.easeCubicInOut((y-cur.t)/MOVE);return{place:here,raw:cur.place,step:cur,moving:true,pos:curve(NODE[pk(p.spine[k-1])],NODE[here],u)};}
  return{place:here,raw:cur.place,step:cur,moving:false};
}
const fmtT=t=>st.mode==="cal"?Math.floor(t):(t>=0?"+":"−")+Math.abs(Math.trunc(t));

let tipP=null;
// ---------- moves and careers tables ----------
const TSORT={moves:{k:"n",dir:"desc"},recruit:{k:"total",dir:"desc"},balance:{k:"in",dir:"desc"},paths:{k:"n",dir:"desc"},mobility:{k:"order",dir:"asc"}};
const PH={before:"Before PhD",during:"During PhD",after:"After PhD",unknown:"Unknown"};
const NOTES={
  moves:"Each change of place along a person’s main path, up to the current year, at the current place level (at the Language areas level, places abroad are countries). Into = what the person moves into; Phase = when the move happens relative to the PhD.",
  recruit:"Last place on the main path before the first professorship, for people appointed by the current year. “Same university” = an internal hire. The Show and Phase filters do not apply here.",
  balance:"Moves into and out of each place so far. Net above 0 = more arrivals than departures. The summary line uses the city level, so moves inside Switzerland are counted too.",
  paths:"The sequence of places up to the first professorship (or the current year if earlier), most common first, split by career path. Top 40 shown.",
  mobility:"Moves before the first professorship per person, by career path and field. Uses each whole career up to the appointment, not the time slider. The move into the professorship itself is not counted, so “no move” means the whole path before it stayed in one place."};
const pct=(a,b)=>b?Math.round(100*a/b)+"%":"–";
function renderTables(vis){
  const cols=[],rows=[];let sum="";
  if(TAB==="moves"){
    const E=new Map();
    for(const p of vis){const y=localY(p);for(const m of p.moves){if(m.t+MOVE>y)break;const k=[m.from,m.to,m.kind,m.phase].join("→");E.set(k,(E.get(k)||0)+1);}}
    for(const [k,n] of E){const [f,t,kind,ph]=k.split("→");rows.push({from:nm(f),to:nm(t),into:kind==="edu"?"Degree":"Position",phase:PH[ph]||ph,n});}
    cols.push({k:"from",l:"From"},{k:"to",l:"To"},{k:"into",l:"Into"},{k:"phase",l:"Phase"},{k:"n",l:"Moves",num:1});
    const tot=d3.sum(rows,r=>r.n), byPh=d3.rollup(rows,v=>d3.sum(v,r=>r.n),r=>r.phase);
    sum=`<b>${tot}</b> moves so far · before PhD ${pct(byPh.get("Before PhD")||0,tot)} · during PhD ${pct(byPh.get("During PhD")||0,tot)} · after PhD ${pct(byPh.get("After PhD")||0,tot)}`;
  }
  if(TAB==="recruit"){
    const M=new Map();let nA=0,nCH=0,nIn=0,nAll=0;
    for(const p of vis){const appt=p.appointment;if(!appt||localY(p)<appt)continue;
      const pre=p.spineAll.filter(s=>!s.app&&s.year_start<=appt);const last=pre[pre.length-1];if(!last)continue;
      const internal=last.place===p.university, key=internal?"Same university (internal)":(GRAN==="country"&&SWISS.has(last.place))?"Elsewhere in Switzerland":nm(pk(last));
      nAll++; if(internal)nIn++; else if(SWISS.has(last.place))nCH++; else nA++;
      const r=M.get(key)||{origin:key,ETHZ:0,UZH:0,UNIL:0,USI:0,total:0};r[p.university]++;r.total++;M.set(key,r);}
    rows.push(...M.values());
    cols.push({k:"origin",l:"Last place before appointment"},...UNIS.map(u=>({k:u,l:u,num:1})),{k:"total",l:"Total",num:1});
    sum=`<b>${nAll}</b> appointed so far · from abroad <b>${pct(nA,nAll)}</b> · from elsewhere in Switzerland <b>${pct(nCH,nAll)}</b> · internal <b>${pct(nIn,nAll)}</b>`;
  }
  if(TAB==="balance"){
    const I=new Map(),O=new Map();let cin=0,cout=0,cwith=0,cab=0;
    for(const p of vis){const y=localY(p);for(const m of p.moves){if(m.t+MOVE>y)break;I.set(m.to,(I.get(m.to)||0)+1);O.set(m.from,(O.get(m.from)||0)+1);}
      // city-level classification for the summary
      const sp=p.spine;for(let i=1;i<sp.length;i++){if(sp[i].t+MOVE>y)break;const a=sp[i-1].place,b=sp[i].place;if(a===b)continue;
        const sa=SWISS.has(a),sb=SWISS.has(b);if(!sa&&sb)cin++;else if(sa&&!sb)cout++;else if(sa&&sb)cwith++;else cab++;}}
    for(const pl of new Set([...I.keys(),...O.keys()])){const i=I.get(pl)||0,o=O.get(pl)||0;rows.push({place:nm(pl),in:i,out:o,net:i-o});}
    cols.push({k:"place",l:"Place"},{k:"in",l:"In",num:1},{k:"out",l:"Out",num:1},{k:"net",l:"Net",num:1,signed:1});
    sum=`Into Switzerland <b>${cin}</b> · out of Switzerland <b>${cout}</b> · within Switzerland <b>${cwith}</b> · between other countries <b>${cab}</b>`;
  }
  if(TAB==="paths"){
    const M=new Map();
    for(const p of vis){const lim=Math.min(localY(p),p.appointment??Infinity);
      const seq=[];for(const s of p.spine){if(s.t>lim)break;const k=nm(pk(s));if(seq[seq.length-1]!==k)seq.push(k);}
      if(!seq.length)continue;const key=seq.join(" → ");const r=M.get(key)||{path:key,steps:seq.length,n:0,...Object.fromEntries(PATHS.map(c=>[c,0]))};r.n++;r[p.career_path]++;M.set(key,r);}
    rows.push(...M.values());
    cols.push({k:"path",l:"Path"},{k:"n",l:"People",num:1},...PATHS.map(c=>({k:c,l:c,num:1})));
    sum=`<b>${M.size}</b> different paths among <b>${d3.sum(rows,r=>r.n)}</b> people`;
  }
  if(TAB==="mobility"){
    const groups=[...PATHS.map((c,i)=>({order:i,group:c,f:p=>p.career_path===c})),...[...new Set(vis.map(p=>p.field).filter(Boolean))].sort().map((f,i)=>({order:10+i,group:"Field: "+f,f:p=>p.field===f})),{order:99,group:"All",f:()=>true}];
    for(const g of groups){const ps=vis.filter(g.f).filter(p=>p.appointment);if(!ps.length)continue;
      const mv=ps.map(p=>{const out=[];const sp=p.spineAll.filter(q=>!q.app&&q.year_start<=p.appointment);for(let i=1;i<sp.length;i++)if(pk(sp[i])!==pk(sp[i-1]))out.push({t:sp[i].t});return out;});const cnt=mv.map(a=>a.length);
      const gaps=mv.filter(a=>a.length>=2).map(a=>d3.mean(a.slice(1).map((m,i)=>m.t-a[i].t)));
      rows.push({order:g.order,group:g.group,people:ps.length,mean:+d3.mean(cnt).toFixed(1),median:d3.median(cnt),none:Math.round(100*cnt.filter(c=>c===0).length/ps.length),gap:gaps.length?+d3.mean(gaps).toFixed(1):null});}
    cols.push({k:"group",l:"Group"},{k:"people",l:"People",num:1},{k:"mean",l:"Avg. moves",num:1},{k:"median",l:"Median",num:1},{k:"none",l:"No move (%)",num:1},{k:"gap",l:"Avg. years between moves",num:1});
    sum="Moves before the first professorship, at the current place level ("+GNAME[GRAN]+").";
  }
  // sort
  const S=TSORT[TAB];const col=cols.find(c=>c.k===S.k)||{k:S.k};const dir=S.dir==="asc"?1:-1;
  rows.sort((a,b)=>{const x=a[S.k],y=b[S.k];const c=(typeof x==="number"||typeof y==="number")?((x??-1e9)-(y??-1e9)):String(x).localeCompare(String(y));return dir*c||((b.n??b.total??b.in??0)-(a.n??a.total??a.in??0));});
  const shown=TAB==="paths"?rows.slice(0,40):rows;
  lastTable={cols,rows:shown};
  d3.select("#mnote").text(NOTES[TAB]);
  d3.select("#msum").html(sum);
  d3.select("#mth").html(`<tr>${cols.map(c=>`<th aria-sort="${c.k===S.k?(S.dir==="asc"?"ascending":"descending"):"none"}"${c.num?' style="text-align:right"':""}><button type="button" class="sortb" data-k="${c.k}">${c.l}<span>${c.k===S.k?(S.dir==="asc"?"▲":"▼"):""}</span></button></th>`).join("")}</tr>`);
  const fmt=(c,v)=>v==null?"–":c.signed&&v>0?"+"+v:v;
  d3.select("#tb").html(shown.length?shown.map(r=>`<tr>${cols.map(c=>`<td${c.num?' class="n"':""}>${fmt(c,r[c.k])}</td>`).join("")}</tr>`).join(""):`<tr><td colspan="${cols.length}" class="hint">Nothing yet at this point in time.</td></tr>`);
}
d3.select("#mth").on("click",e=>{const b=e.target.closest(".sortb");if(!b)return;const k=b.dataset.k,S=TSORT[TAB];
  if(S.k===k)S.dir=S.dir==="asc"?"desc":"asc";else{S.k=k;S.dir=["from","to","into","phase","origin","place","path","group"].includes(k)?"asc":"desc";}tblDirty=true;});
d3.selectAll(".mtab").on("click",function(){TAB=this.dataset.tab;d3.selectAll(".mtab").attr("aria-pressed",function(){return this.dataset.tab===TAB;});tblDirty=true;});
d3.select("#copyt").on("click",()=>{if(!lastTable)return;
  const tsv=[lastTable.cols.map(c=>c.l).join("\t"),...lastTable.rows.map(r=>lastTable.cols.map(c=>r[c.k]??"").join("\t"))].join("\n");
  const done=m=>{d3.select("#copied").text(m);setTimeout(()=>d3.select("#copied").text(""),2500);};
  try{navigator.clipboard.writeText(tsv).then(()=>done("Copied – paste into Excel or Word"),()=>{selectTable();done("Selected – press Ctrl+C");});}catch(e){selectTable();done("Selected – press Ctrl+C");}});
function selectTable(){const r=document.createRange();r.selectNode(document.getElementById("mtable"));const s=window.getSelection();s.removeAllRanges();s.addRange(r);}

function frame(){
  const vis=people.filter(visible);
  const S=new Map(); for(const p of vis)S.set(p,stateOf(p));
  // resting slots (sunflower) per node
  const at=d3.group([...S].filter(([p,s])=>s&&!s.moving),([p,s])=>s.place);
  const occ=new Map();
  for(const [pl,arr] of at){occ.set(pl,arr.length);arr.sort((a,b)=>d3.ascending(a[0].id,b[0].id));
    arr.forEach(([p,s],i)=>{const a=i*2.39996,r=i===0?0:SP*Math.sqrt(i);s.pos=[NODE[pl][0]+r*Math.cos(a),NODE[pl][1]+r*Math.sin(a)];});}
  // dots
  dotSel.each(function(p){
    const s=S.get(p); const el=d3.select(this);
    if(!s){el.attr("opacity",0).style("pointer-events","none");p.dx=null;return;}
    if(p.dx==null||s.moving){p.dx=s.pos[0];p.dy=s.pos[1];}else{p.dx+=(s.pos[0]-p.dx)*0.25;p.dy+=(s.pos[1]-p.dy)*0.25;}
    const k=kindOf(s.step); if(p._k!==k){el.attr("d",symK(k,BIG));p._k=k;}
    const col=`var(${colVar(p,s.step)})`,ed=k==="edu";
    el.style("fill",ed?"var(--paper)":col).style("stroke",ed?col:"var(--paper)").style("stroke-width",ed?1.5:null);
    el.attr("transform",`translate(${p.dx.toFixed(1)},${p.dy.toFixed(1)})`).attr("opacity",1).style("pointer-events","auto")
      .classed("dim",st.sel&&st.sel!==p);
  });
  dotSel.filter(p=>!visible(p)).attr("opacity",0).style("pointer-events","none");
  // nodes sized by occupancy
  nodeSel.attr("r",d=>occ.get(d.k)?3+1.6*Math.sqrt(occ.get(d.k)):2.2).style("opacity",d=>occ.get(d.k)?1:.55);
  // network edges up to now
  const E=new Map();
  if(st.net)for(const p of vis){const y=localY(p);for(const m of p.moves){if(m.t+MOVE>y)break;const k=m.from+"→"+m.to+"→"+m.kind;E.set(k,(E.get(k)||0)+1);}}
  const ed=[...E].map(([k,n])=>{const [f,t,kind]=k.split("→");return{k,f,t,kind,n};});
  gEdge.selectAll("path").data(ed,d=>d.k).join("path").attr("class",d=>"edge"+(d.kind==="edu"?" edu":"")).attr("marker-end","url(#arr)")
    .attr("d",d=>arcD(NODE[d.f],NODE[d.t],6,d.kind==="edu"?0.3:0.2)).attr("stroke-width",d=>Math.min(7,0.5+0.75*Math.sqrt(d.n))).attr("stroke-opacity",d=>Math.min(.6,.14+.06*Math.sqrt(d.n)));
  // positions held at the same time (purpose: two countries, two sectors, other)
  const cl=[],halo=[],PPN={c:0,s:0,o:0};let n2=0;
  for(const [p,s] of S){if(!s||!s.pos||p.dx==null)continue;const y=localY(p);
    const act=activePos(p,y,true),pp=purposeOf(act);if(!pp)continue;n2++;PPN[pp]++;
    if(st.conc){halo.push({id:p.id,x:p.dx,y:p.dy,pp});
      if(!s.moving)for(const q of act){const qp=pk(q);if(qp!==s.place&&NODE[qp])cl.push({id:p.id+"|"+qp,a:[p.dx,p.dy],b:NODE[qp],pp});}}}
  const uniq=st.conc?[...new Map(cl.map(c=>[c.id,c])).values()]:[];
  gConc.selectAll("line").data(uniq,d=>d.id).join("line").attr("class",d=>"conc pp-"+d.pp)
    .attr("x1",d=>d.a[0]).attr("y1",d=>d.a[1]).attr("x2",d=>d.b[0]).attr("y2",d=>d.b[1]);
  gHalo.selectAll("circle").data(st.conc?halo:[],d=>d.id).join("circle").attr("class",d=>"halo pp-"+d.pp).attr("r",BIG?7.5:4.6).attr("cx",d=>d.x).attr("cy",d=>d.y).style("opacity",d=>st.sel&&st.sel.id!==d.id?.2:.9);
  // labels: show where something is happening
  const active=new Set([...occ.keys(),...ed.filter(d=>d.n>=2).flatMap(d=>[d.f,d.t])]);
  labSel.style("opacity",d=>active.has(d.k)||UNIS.includes(d.k)?1:0)
    .filter(d=>d.k==="USI"||d.k==="CH").attr("y",d=>d.y+16+SP*Math.sqrt(occ.get(d.k)||0));
  // side panel: the three levels of space, sector, positions held at the same time
  let ne=0,nh=0,nn=0,ch=0,ab=0,ls=0,lo=0,lnc=0,iu=0,io=0;
  for(const [p,s] of S){if(!s)continue;const k=kindOf(s.step);k==="edu"?ne++:k==="non"?nn++:nh++;
    s.step.country_node==="CH"?ch++:ab++; s.step.lang_same===true?ls++:s.step.lang_same===false?lo++:lnc++; s.raw===p.university?iu++:io++;}
  const cell=(n,l)=>`<span><b>${n}</b> ${l}</span>`;
  d3.select("#split").html(`<span>Country</span>${cell(ch,"Switzerland")}${cell(ab,"abroad")}<span></span>`+
    `<span>Language area</span>${cell(ls,"same")}${cell(lo,"other")}${lnc?cell(lnc,"not coded"):"<span></span>"}`+
    `<span>Institution</span>${cell(iu,"hiring univ.")}${cell(io,"other")}<span></span>`);
  d3.select("#status").text(`${ne} in a degree · ${nh} in a position at an HEI · ${nn} outside higher education`);
  d3.select("#status2").text(`${n2} holding positions at 2+ institutions`+(n2?` (two countries ${PPN.c} · two sectors ${PPN.s} · other ${PPN.o})`:""));
  const top=[...occ].sort((a,b)=>b[1]-a[1]).slice(0,7),mx=d3.max(top,d=>d[1])||1;
  d3.select("#bars").html(top.length?top.map(([k,n])=>`<div class="bar"><span title="${nm(k)}">${nm(k)}</span><i style="width:${(n/mx*100).toFixed(0)}%"></i><em>${n}</em></div>`).join(""):`<p class="hint">Nobody in the data yet at this time.</p>`);
  // tables (throttled)
  const nowT=performance.now(); if(nowT-lastTbl>250||tblDirty){lastTbl=nowT;tblDirty=false;renderTables(vis);}
  // selected trail + card
  drawSelected(S);
  if(tipP)showTip(tipP,S.get(tipP));
}
function drawSelected(S){
  const p=st.sel;
  if(!p||!visible(p)){gTrail.selectAll("path").remove();return;}
  const pts=p.spine.filter((s,i,a)=>i===0||pk(s)!==pk(a[i-1]));
  const d=pts.slice(1).map((s,i)=>arcD(NODE[pk(pts[i])],NODE[pk(s)],4)).join("");
  gTrail.selectAll("path").data([d]).join("path").attr("class","trail").attr("d",d=>d);
  const s=S.get(p), y=localY(p);
  const li=p.steps.map(q=>{const isDeg=["Bachelor","Master","PhD","Habilitation"].includes(q.type);
    const when=isDeg?`grad. ${q.year_end??"?"}`:(q.year_end&&q.year_end!==q.year_start?`${q.year_start}–${q.year_end}`:`${q.year_start}`);
    const cur=s&&q.year_start<=y&&y<=(q.year_end??q.year_start)+0.99;
    return`<li class="${cur?"cur":""}" style="${inPhase(q)?"":"opacity:.45"}">${when} · ${q.type} · ${q.institution} <span class="meta">(${nm(pk(q))}${q.phase?" · "+q.phase+" PhD":""}${q.hei===false?" · outside higher education":""})</span></li>`;}).join("");
  const seq=p.spineAll.map(q=>nm(pk(q))).filter((v,i,a)=>i===0||v!==a[i-1]).join(" →\u200b ");
  d3.select("#person").html(`<h2>One trajectory</h2><div><b>${p.id}</b> · ${p.university} · ${p.field||""}${p.career_path?" · "+p.career_path:""}</div><div class="meta">${p.faculty?p.faculty+" · ":""}PhD ${p.phd_year??"–"} · first professorship ${p.appointment??"?"}${p.entry_rank?" ("+p.entry_rank+")":""}</div><div class="meta" style="margin-top:4px">${seq}</div><ol>${li}</ol>`);
}
function showTip(p,s){
  const tip=document.getElementById("tip");
  if(!s){tip.hidden=true;return;}
  const box=document.getElementById("map").getBoundingClientRect(),k=box.width/W;
  tip.hidden=false; tip.style.left=(p.dx*k)+"px"; tip.style.top=(p.dy*k)+"px";
  tip.innerHTML=`<b>${p.id}</b> · ${p.university} · ${p.field||""}<br>${s.moving?"moving to ":""}${nm(s.place)}: ${s.step.type}, ${s.step.institution}`;
}
dotSel.on("mouseenter",(e,p)=>{tipP=p;}).on("mouseleave",()=>{tipP=null;document.getElementById("tip").hidden=true;})
  .on("click",(e,p)=>{e.stopPropagation();st.sel=st.sel===p?null:p;d3.select("#q1").property("value",st.sel?st.sel.id:"");tlKey="";if(!st.sel)resetCard();});
svg.on("click",()=>{st.sel=null;d3.select("#q1").property("value","");tlKey="";resetCard();});
function resetCard(){d3.select("#person").html(`<h2>One trajectory</h2><p class="hint">Click a mark on the map to follow one person. Click empty map to clear.</p>`);gTrail.selectAll("path").remove();}
function refreshStatic(){const n=people.filter(visible).length,big=n<=120;SP=big?5.2:2.9;BIG=big;for(const p of people)p._k=null;dotSel.style("stroke-width",big?1.2:.6);
  for(const p of people)if(!visible(p))p.dx=null;if(st.sel&&!visible(st.sel)){st.sel=null;resetCard();}}

// ---------- search by ID ----------
d3.select("#ids").selectAll("option").data(people.map(p=>p.id).sort((a,b)=>a.localeCompare(b,undefined,{numeric:true}))).join("option").attr("value",d=>d);
function showAll(){st.paths=new Set(PATHS);chips.attr("aria-pressed",true);st.uni="";st.field="";st.fac="";st.gender="";st.rank="";st.seq="";st.yfrom=YMIN;st.yto=YMAX;["#uni","#field","#gender","#rank","#seqf"].forEach(k=>d3.select(k).property("value",""));d3.select("#yfrom").property("value",YMIN);d3.select("#yto").property("value",YMAX);d3.select("#yn").text(`(${APPY.length})`);fillFac();refreshStatic();}
function pick(which,val){
  const p=byId.get((val||"").trim().toUpperCase());
  if(!p)return false;
  if(!visible(p))showAll();
  if(which===1)st.sel=p;else st.cmp=p;
  tlKey="";return true;
}
d3.select("#q1").on("change",e=>{if(!pick(1,e.target.value))e.target.setCustomValidity("No person with this ID");else e.target.setCustomValidity("");});
d3.select("#q2").on("change",e=>{if(!e.target.value){st.cmp=null;tlKey="";return;}if(!pick(2,e.target.value))e.target.setCustomValidity("No person with this ID");else e.target.setCustomValidity("");});
d3.select("#qclear").on("click",()=>{st.sel=null;st.cmp=null;d3.select("#q1").property("value","");d3.select("#q2").property("value","");resetCard();tlKey="";});

// ---------- views ----------
let sKey="";
function setView(v){st.view=v;["map","tl","grp","stg","dim"].forEach(k=>d3.select("#view-"+k).attr("aria-pressed",k===v));
  document.querySelector(".main").hidden=v==="dim";document.querySelector(".lower").hidden=v==="dim";document.getElementById("dimbox").hidden=v!=="dim";document.getElementById("viewimg").hidden=v==="dim";if(v==="dim")drawDims();
  document.getElementById("mapbox").hidden=v!=="map";document.getElementById("tlbox").hidden=v!=="tl";document.getElementById("grpbox").hidden=v!=="grp";document.getElementById("stgbox").hidden=v!=="stg";tlKey="";gKey="";sKey="";}
d3.select("#view-map").on("click",()=>setView("map"));d3.select("#view-tl").on("click",()=>setView("tl"));d3.select("#view-grp").on("click",()=>setView("grp"));d3.select("#view-dim").on("click",()=>setView("dim"));d3.select("#view-stg").on("click",()=>setView("stg"));

// ---------- individual timeline ----------
const tl=d3.select("#tl");
const NOT_POS=new Set(["Visiting","Mobility during bachelor","Mobility during master","Mobility during PhD","Internship","Traineeship"]);
let tlKey="", tlX=null, tlPanels=[];
const offSafe=p=>{const o=offOf(p);return isNaN(o)?0:o;}; // people without a PhD year: calendar years in the timeline
const xOf=(p,y)=>y-offSafe(p);
function lanes(steps){ // pack overlapping bars in one row into lanes
  const ends=[];for(const s of steps){let k=ends.findIndex(e=>e<s.a);if(k<0){k=ends.length;ends.push(0);}ends[k]=s.b;s.lane=k;}return Math.max(1,ends.length);}
// ---------- dimensions page ----------
const DIMBY=[{k:"field",l:"Field",f:p=>p.field||"Not recorded",order:["SSH","STEM","Health","SSH/STEM","Not recorded"]},
  {k:"university",l:"University",f:p=>p.university,order:UNIS},
  {k:"entry",l:"Entry rank",f:entryOf,order:ENTRIES},
  {k:"gender",l:"Gender",f:genderOf,order:["Female","Male","Not recorded"]},
  {k:"cohort",l:"Appointment cohort",f:p=>cohortOf(p)||"Not recorded",order:[...COHORTS,"Not recorded"]},
  {k:"career_path",l:"Career path",f:p=>p.career_path||"Not recorded",order:[...PATHS,"Not recorded"]},
  {k:"seq",l:"Order of positions",f:p=>p.seq_group||"Not recorded",order:[...SEQG,"Not recorded"]}];
let DIM="field", DIMT={};
const POSTDOC=new Set(["Postdoc","Fellowship"]);
// positions active at time y (fractional y in the animation, whole years elsewhere), without degrees and short stays
function activePos(p,y,usePhase){return p.steps.filter(q=>!isDeg(q.type)&&!NOT_POS.has(q.type)&&(!usePhase||inPhase(q))&&q.year_start<=y&&y<(q.year_end??q.year_start)+1);}
// purpose of holding positions at 2+ institutions: two countries, else two sectors, else other
function purposeOf(act){if(new Set(act.map(q=>q.institution)).size<2)return null;if(new Set(act.map(q=>q.country_node)).size>1)return "c";if(new Set(act.map(q=>q.hei===false)).size>1)return "s";return "o";}
function dimOf(p){
  if(p._d)return p._d;
  const appt=p.appointment, phd=p.hd_year, ps=personStats(p);
  const before=p.steps.filter(s=>!s.app&&(!appt||s.year_start<=appt));
  const phds=p.steps.filter(s=>s.type==="PhD").sort((a,b)=>a.year_end-b.year_end);
  const phdC=phds.length?phds[0].country_node:null;
  const pre=p.spineAll.filter(s=>!s.app&&appt&&s.year_start<=appt), last=pre[pre.length-1];
  const origin=!last?null:last.place===p.university?"internal":last.country_node==="CH"?"ch":"abroad";
  const pd=before.filter(s=>POSTDOC.has(s.type));const pdy=new Set();
  for(const s of pd)for(let y=s.year_start;y<=(s.year_end??s.year_start);y++)pdy.add(y);
  const sp=p.spineAll.filter(s=>!s.app&&(!appt||s.year_start<=appt));
  let cm=0,lm=0,im=0;for(let i=1;i<sp.length;i++){if(sp[i].country_node!==sp[i-1].country_node)cm++;if(sp[i].lang_same!=null&&sp[i-1].lang_same!=null&&sp[i].lang_same!==sp[i-1].lang_same)lm++;if(sp[i].institution!==sp[i-1].institution)im++;}
  const jobs=before.filter(s=>!isDeg(s.type)&&!NOT_POS.has(s.type));
  const lastJob=[...pre].reverse().find(s=>!isDeg(s.type));
  const abroad=before.filter(s=>s.country_node!=="CH"), chs=before.filter(s=>s.country_node==="CH");
  return p._d={yrs:ps.yrs,conc:(appt&&phd!=null)?ps.conc:null,cc:ps.cc,cs:ps.cs,co:ps.co,phdC,phdCH:phdC==null?null:phdC==="CH",origin,
    pdN:pd.length,pdY:pdy.size,nNon:jobs.filter(s=>s.hei===false).length,nonhei:jobs.length?jobs.some(s=>s.hei===false):null,lastNon:lastJob?lastJob.hei===false:null,
    abN:abroad.length,abSame:abroad.filter(s=>s.lang_same===true).length,anyOther:before.length?before.some(s=>s.lang_same===false):null,chOther:chs.length?chs.some(s=>s.lang_same===false):null,nc:before.filter(s=>s.lang_same==null).length,
    countries:ps.countries,insts:ps.insts,cm,lm,im};
}
const q=(a,f)=>a.length?Math.round(10*d3.quantile([...a].sort(d3.ascending),f))/10:null;
const r1=v=>v==null||isNaN(v)?null:Math.round(v*10)/10;
const share=(a,f)=>{const v=a.filter(x=>x!=null);return v.length?Math.round(100*v.filter(f).length/v.length):null;};
const share1=(a,f)=>{const v=a.filter(x=>x!=null);return v.length?Math.round(1000*v.filter(f).length/v.length)/10:null;}; // one decimal, as in the thesis tables
function dimGroups(vis){
  const D=DIMBY.find(d=>d.k===DIM);const g=d3.group(vis,D.f);
  const keys=(D.order||[...g.keys()].sort()).filter(k=>g.has(k));
  return [...keys.map(k=>({group:k,ps:g.get(k)})),{group:"All",ps:vis,all:1}];
}
const PANELS=[
 {k:"overview",t:"Overview",sh:"Overview",note:"One line per group. Percentages use the people with that information recorded. Approximate: the thesis figures come from the analysis scripts.",
  cols:[{k:"group",l:"Group"},{k:"n",l:"People",num:1},{k:"women",l:"Women %",num:1},{k:"yrs",l:"Median yrs highest degree→professorship",num:1},{k:"phdab",l:"PhD abroad %",num:1},{k:"recab",l:"Last step abroad %",num:1},{k:"internal",l:"Last step at hiring univ. %",num:1},{k:"conc",l:"Positions at the same time %",num:1},{k:"non",l:"Any position outside HE %",num:1},{k:"pd",l:"Postdoc/fellowship %",num:1}],
  row:(ps,d)=>({n:ps.length,women:share(ps.map(p=>p.gender?p:null),p=>p.gender==="Female"),yrs:q(d.map(x=>x.yrs).filter(v=>v!=null),.5),
    phdab:share(d.map(x=>x.phdCH),v=>v===false),recab:share(d.map(x=>x.origin),v=>v==="abroad"),internal:share(d.map(x=>x.origin),v=>v==="internal"),
    conc:share(d.map(x=>x.conc),v=>v>0),non:share(d.map(x=>x.nonhei),v=>v===true),pd:share(d.map(x=>x.pdN),v=>v>0)})},
 {k:"time",t:"Years from the highest degree to the first professorship (as in the thesis)",sh:"Years to professorship",note:"Years from the highest degree (the first PhD; for professors without a PhD, their highest degree) to the first professorship at the hiring university, for people with both years, as in Chapter 4 of the thesis. Box = middle 50%; whiskers = 10th to 90th percentile.",
  cols:[{k:"group",l:"Group"},{k:"n",l:"With both years",num:1},{k:"med",l:"Median",num:1},{k:"p25",l:"25th pct",num:1},{k:"p75",l:"75th pct",num:1},{k:"mean",l:"Mean",num:1},{k:"min",l:"Min",num:1},{k:"max",l:"Max",num:1}],
  row:(ps,d)=>{const v=d.map(x=>x.yrs).filter(v=>v!=null);return{n:v.length,med:q(v,.5),p25:q(v,.25),p75:q(v,.75),mean:r1(d3.mean(v)),min:d3.min(v),max:d3.max(v),_v:v};},box:1},
 {k:"conc",t:"Positions held at the same time",sh:"Same time",note:"Years from the highest degree to the year before the appointment with positions at two or more institutions (visiting stays, mobility during degrees, internships and traineeships not counted). Purpose of a year: two countries; otherwise two sectors (HEI and outside higher education); otherwise other. “Transition” is not separated yet.",
  cols:[{k:"group",l:"Group"},{k:"n",l:"With both years",num:1},{k:"any",l:"Any such year %",num:1},{k:"avg",l:"Avg. years (all)",num:1},{k:"avgc",l:"Avg. years (if any)",num:1},{k:"share",l:"Share of post-PhD years %",num:1},{k:"pc",l:"Two countries (of these years) %",num:1},{k:"ps",l:"Two sectors %",num:1},{k:"po",l:"Other %",num:1}],
  row:(ps,d)=>{const v=d.filter(x=>x.conc!=null);const c=v.filter(x=>x.conc>0);const yrs=d3.sum(v,x=>Math.max(x.yrs??0,0)),T=d3.sum(v,x=>x.conc);
    return{n:v.length,any:share(v.map(x=>x.conc),x=>x>0),avg:r1(d3.mean(v,x=>x.conc)),avgc:r1(d3.mean(c,x=>x.conc)),share:yrs?Math.round(100*T/yrs):null,
      pc:T?Math.round(100*d3.sum(v,x=>x.cc)/T):null,ps:T?Math.round(100*d3.sum(v,x=>x.cs)/T):null,po:T?Math.round(100*d3.sum(v,x=>x.co)/T):null};}},
 {k:"postdoc",t:"Postdoctoral stage",sh:"Postdoc",note:"Postdoc and fellowship positions before the first professorship. Years = calendar years covered, overlaps counted once.",
  cols:[{k:"group",l:"Group"},{k:"n",l:"People",num:1},{k:"any",l:"Any postdoc %",num:1},{k:"avgn",l:"Avg. positions (if any)",num:1},{k:"medy",l:"Median years (if any)",num:1},{k:"multi",l:"2+ postdocs %",num:1}],
  row:(ps,d)=>{const w=d.filter(x=>x.pdN>0);return{n:d.length,any:share(d.map(x=>x.pdN),v=>v>0),avgn:r1(d3.mean(w,x=>x.pdN)),medy:q(w.map(x=>x.pdY),.5),multi:share(d.map(x=>x.pdN),v=>v>=2)};}},
 {k:"entry",t:"Rank at entry",sh:"Entry rank",note:"Rank of the first professorship at the hiring university. Years = from the highest degree to that appointment (median).",
  cols:[{k:"group",l:"Group"},{k:"n",l:"People",num:1},{k:"asst",l:"Assistant %",num:1},{k:"assoc",l:"Associate %",num:1},{k:"full",l:"Full %",num:1},{k:"yA",l:"Median yrs (assistant)",num:1},{k:"yS",l:"Median yrs (associate)",num:1},{k:"yF",l:"Median yrs (full)",num:1}],
  row:(ps,d)=>{const e=ps.map(p=>p.entry_rank||null);const y=r=>q(ps.filter(p=>p.entry_rank===r).map(dimOf).map(x=>x.yrs).filter(v=>v!=null),.5);
    return{n:ps.length,asst:share(e,v=>v==="Assistant Professor"),assoc:share(e,v=>v==="Associate Professor"),full:share(e,v=>v==="Full Professor"),yA:y("Assistant Professor"),yS:y("Associate Professor"),yF:y("Full Professor")};}},
 {k:"sector",t:"Positions outside higher education",sh:"Sector",note:"Positions before the first professorship at organisations other than higher education institutions (hospitals, firms, research institutes, public bodies), as coded. Visiting stays, mobility during degrees, internships and traineeships not counted.",
  cols:[{k:"group",l:"Group"},{k:"n",l:"People",num:1},{k:"any",l:"Any position outside HE %",num:1},{k:"avg",l:"Avg. such positions (if any)",num:1},{k:"last",l:"Last position before appointment outside HE %",num:1}],
  row:(ps,d)=>{const w=d.filter(x=>x.nNon>0);return{n:d.length,any:share(d.map(x=>x.nonhei),v=>v===true),avg:r1(d3.mean(w,x=>x.nNon)),last:share(d.map(x=>x.lastNon),v=>v===true)};}},
 {k:"lang",t:"Language areas",sh:"Language areas",note:"Language area of the hiring university: German for ETHZ and UZH, French for UNIL, Italian for USI. Abroad: the country’s official languages as coded; in Switzerland: the language region of the institution’s location. Degrees and positions before the appointment.",
  cols:[{k:"group",l:"Group"},{k:"n",l:"People",num:1},{k:"ab",l:"Steps abroad",num:1},{k:"abs",l:"Abroad in the hiring language %",num:1},{k:"other",l:"Any step in another language area %",num:1},{k:"chother",l:"Any Swiss step in another language region %",num:1},{k:"nc",l:"Steps not coded",num:1}],
  row:(ps,d)=>{const A=d3.sum(d,x=>x.abN),AS=d3.sum(d,x=>x.abSame);return{n:d.length,ab:A,abs:A?Math.round(100*AS/A):null,other:share(d.map(x=>x.anyOther),v=>v===true),chother:share(d.map(x=>x.chOther),v=>v===true),nc:d3.sum(d,x=>x.nc)};}},
 {k:"mobility",t:"Moves before the first professorship",sh:"Moves",note:"A move = a change between two consecutive degrees or main positions: of country, of language area (into or out of the hiring university’s language area), or of institution. Countries and institutions = distinct ones in the career.",
  cols:[{k:"group",l:"Group"},{k:"n",l:"People",num:1},{k:"countries",l:"Avg. countries",num:1},{k:"insts",l:"Avg. institutions",num:1},{k:"cm",l:"Avg. moves between countries",num:1},{k:"lm",l:"Avg. moves between language areas",num:1},{k:"im",l:"Avg. moves between institutions",num:1},{k:"one",l:"One country only %",num:1}],
  row:(ps,d)=>({n:d.length,countries:r1(d3.mean(d,x=>x.countries)),insts:r1(d3.mean(d,x=>x.insts)),cm:r1(d3.mean(d,x=>x.cm)),lm:r1(d3.mean(d,x=>x.lm)),im:r1(d3.mean(d,x=>x.im)),one:share(d.map(x=>x.countries),v=>v===1)})},
 {k:"origin",t:"PhD origin and last step before the appointment",sh:"PhD origin",note:"Where the first PhD was obtained against where people were just before the appointment. The bar shows the last step: hiring university, elsewhere in Switzerland, abroad.",
  cols:[{k:"group",l:"Group"},{k:"n",l:"People",num:1},{k:"phdch",l:"PhD in CH %",num:1},{k:"top",l:"Top PhD countries abroad"},{k:"abch",l:"PhD abroad → last step in CH %",num:1},{k:"chab",l:"PhD in CH → last step abroad %",num:1},{k:"bar",l:"Last step",bar:1}],
  row:(ps,d)=>{const ab=d.filter(x=>x.phdCH===false),ch=d.filter(x=>x.phdCH===true);
    const top=[...d3.rollup(ab,v=>v.length,x=>x.phdC)].sort((a,b)=>b[1]-a[1]).slice(0,3).map(([c,n])=>`${nm(c)} ${n}`).join(", ");
    const o=d.filter(x=>x.origin);return{n:d.length,phdch:share(d.map(x=>x.phdCH),v=>v===true),top,
      abch:share(ab.map(x=>x.origin),v=>v!=="abroad"),chab:share(ch.map(x=>x.origin),v=>v==="abroad"),
      bar:[["internal",o.filter(x=>x.origin==="internal").length],["ch",o.filter(x=>x.origin==="ch").length],["abroad",o.filter(x=>x.origin==="abroad").length]],
      _barTxt:o.length?`hiring university ${share(o.map(x=>x.origin),v=>v==="internal")}% / CH ${share(o.map(x=>x.origin),v=>v==="ch")}% / abroad ${share(o.map(x=>x.origin),v=>v==="abroad")}%`:""};},cross:1},
 {k:"seq",t:"Order of the main positions (as in the thesis, Table 12)",sh:"Order of positions",note:"Main positions between the highest degree and the appointment. Each professor is in the first group that fits: no main position; at least one practitioner position; a lower stage after a higher one; otherwise stages in rising order, by the highest stage reached (1 teaching or research assistant, 2 postdoc or fellowship, 3 other positions below the professorship, 4 a professorship elsewhere). Computed with the rules of the Chapter 4 scripts, so the figures for all professors match the thesis. Percent of the row, one decimal.",
  cols:[{k:"group",l:"Group"},{k:"n",l:"People",num:1},{k:"a",l:"Rising: postdoc %",num:1,dec:1},{k:"b",l:"Rising: below the professorship %",num:1,dec:1},{k:"c",l:"Rising: professorship elsewhere %",num:1,dec:1},{k:"rise",l:"All rising %",num:1,dec:1},{k:"d",l:"Practitioner position %",num:1,dec:1},{k:"e",l:"Lower stage after a higher one %",num:1,dec:1},{k:"f",l:"No main position %",num:1,dec:1}],
  row:(ps,d)=>{const g=ps.map(p=>p.seq_group||null),s=k=>share1(g,v=>v===SEQG[k]);return{n:ps.length,a:s(0),b:s(1),c:s(2),rise:share1(g,v=>RISING.has(v)),d:s(3),e:s(4),f:s(5)};}},
 {k:"earlier",t:"Professorship held before the appointment (as in the thesis)",sh:"Earlier professorship",note:"A faculty position at another institution before the first professorship at the hiring university, computed with the rules of the Chapter 4 scripts. Abroad includes the few professors who held one both abroad and in Switzerland. The last three columns give the share appointed as full professors.",
  cols:[{k:"group",l:"Group"},{k:"n",l:"People",num:1},{k:"any",l:"Any %",num:1,dec:1},{k:"ab",l:"Abroad %",num:1,dec:1},{k:"ch",l:"Only in Switzerland %",num:1,dec:1},{k:"fab",l:"Full professor if abroad %",num:1,dec:1},{k:"fch",l:"Full professor if only in Switzerland %",num:1,dec:1},{k:"fno",l:"Full professor if none %",num:1,dec:1}],
  row:(ps,d)=>{const e=ps.map(p=>p.earlier_prof||"none");const full=f=>share1(ps.filter(f).map(p=>p.entry_rank||null),v=>v==="Full Professor");
    return{n:ps.length,any:share1(e,v=>v!=="none"),ab:share1(e,v=>v==="Abroad"||v==="Both"),ch:share1(e,v=>v==="Switzerland"),fab:full(p=>p.earlier_prof==="Abroad"||p.earlier_prof==="Both"),fch:full(p=>p.earlier_prof==="Switzerland"),fno:full(p=>!p.earlier_prof)};}}
];
const OCOL={internal:"var(--ink)",ch:"var(--s1)",abroad:"var(--s4)"};
d3.select("#dimby").selectAll("button").data(DIMBY).join("button").attr("type","button").attr("aria-pressed",d=>d.k===DIM).text(d=>d.l)
  .on("click",(e,d)=>{DIM=d.k;d3.select("#dimby").selectAll("button").attr("aria-pressed",x=>x.k===DIM);drawDims();});
function drawDims(){
  const vis=people.filter(visible).filter(p=>p.appointment);
  const groups=dimGroups(vis);const D=DIMBY.find(d=>d.k===DIM);
  for(const p of people)p._d=null;
  d3.select("#dimn").text(`${vis.length} people in the current filters · rows: ${D.l.toLowerCase()} · groups under 10 people in grey italics`);
  DIMT={};
  const grid=d3.select("#dimgrid");grid.selectAll("*").remove();
  const ORD=["overview","time","seq","earlier","entry","conc","postdoc","sector","lang","mobility","origin"];
  for(const P of [...PANELS].sort((a,b)=>ORD.indexOf(a.k)-ORD.indexOf(b.k))){
    const rows=groups.map(g=>({group:g.group,_all:g.all,_small:g.ps.length<10,...P.row(g.ps,g.ps.map(dimOf))}));
    DIMT[P.k]={title:P.t,cols:P.cols,rows};
    const card=grid.append("div").attr("class","card dpanel"+(["overview","origin","conc","lang","mobility","seq","earlier"].includes(P.k)?" wide":""));
    const h=card.append("div").attr("class","phead");h.append("h3").text(P.t);
    const hb=h.append("div").attr("class","btns");
    if(P.box){hb.append("button").attr("type","button").attr("class","pimg").text("PNG").attr("aria-label","Download the box plot as PNG").on("click",function(){const n=card.select("svg.boxp").node();if(n)exportImg(n,"years_to_professorship_by_"+DIM,"download",this);});
      hb.append("button").attr("type","button").attr("class","pimg").text("Copy image").on("click",function(){const n=card.select("svg.boxp").node();if(n)exportImg(n,"years_to_professorship_by_"+DIM,"copy",this);});}
    hb.append("button").attr("type","button").attr("class","pcopy").text("Copy").attr("aria-label","Copy table").on("click",function(){copyTSV(P.k,this);});
    card.append("p").attr("class","hint").text(P.note);
    const tbl=card.append("div").attr("class","tbl").append("table");
    tbl.append("thead").append("tr").selectAll("th").data(P.cols).join("th").style("text-align",c=>c.num?"right":null).text(c=>c.l);
    const tr=tbl.append("tbody").selectAll("tr").data(rows).join("tr").attr("class",r=>r._all?"all":null);
    tr.selectAll("td").data(r=>P.cols.map(c=>({c,r}))).join("td")
      .attr("class",({c,r})=>[c.num?"n":"",r._small&&!r._all?"small":""].join(" ").trim()||null)
      .html(({c,r})=>{const v=r[c.k];
        const swv=DIM==="field"?FCOL[v]:DIM==="university"?UCOL[v]:DIM==="career_path"?SVAR[v]:DIM==="seq"?SCOL[v]:null;
        if(c.k==="group"&&swv&&!r._all)return `<span class="sw" style="background:var(${swv})"></span>${v}`;
        if(c.bar){const tot=d3.sum(v,x=>x[1]);return tot?`<div class="stack" title="${r._barTxt}">${v.map(([k,n])=>`<i style="width:${100*n/tot}%;background:${OCOL[k]}"></i>`).join("")}</div>`:"–";}
        if(typeof v==="number"&&c.dec&&c.k!=="n")return v.toFixed(1);
        return v==null||v===""?"–":v;});
    if(P.k==="origin")card.append("p").attr("class","hint").html(`<span class="sw" style="background:${OCOL.internal}"></span>hiring university &nbsp;<span class="sw" style="background:${OCOL.ch}"></span>elsewhere in Switzerland &nbsp;<span class="sw" style="background:${OCOL.abroad}"></span>abroad`);
    if(P.box)drawBox(card,rows);
    if(P.cross)drawCross(card,vis);
  }
}
function drawBox(card,rows){
  const R=rows.filter(r=>r._v&&r._v.length);if(!R.length)return;
  const W=560,L=150,RH=22,Hh=R.length*RH+44;const x=d3.scaleLinear().domain([0,Math.max(10,d3.max(R,r=>d3.max(r._v)))]).nice().range([L,W-12]);
  const svg=card.append("svg").attr("class","boxp").attr("viewBox",`0 0 ${W} ${Hh}`).attr("role","img").attr("aria-label","Box plot of years from the highest degree to the first professorship by group");
  R.forEach((r,i)=>{const y=i*RH+12,v=[...r._v].sort(d3.ascending),p10=d3.quantile(v,.1),p90=d3.quantile(v,.9);const g=svg.append("g");
    g.append("text").attr("x",L-8).attr("y",y+4).attr("text-anchor","end").text(`${r.group} (${v.length})`);
    g.append("line").attr("class","wh").attr("x1",x(p10)).attr("x2",x(p90)).attr("y1",y).attr("y2",y);
    g.append("rect").attr("class","bx").attr("x",x(r.p25)).attr("width",Math.max(1,x(r.p75)-x(r.p25))).attr("y",y-7).attr("height",14).attr("rx",2);
    g.append("line").attr("class","md").attr("x1",x(r.med)).attr("x2",x(r.med)).attr("y1",y-7).attr("y2",y+7);});
  svg.append("g").attr("class","ax").attr("transform",`translate(0,${R.length*RH+4})`).call(d3.axisBottom(x).ticks(8).tickSize(4)).append("text").attr("x",(L+W-12)/2).attr("y",34).attr("text-anchor","middle").text("years from the highest degree to the first professorship");
}
function drawCross(card,vis){
  const d=vis.map(dimOf);const rowsK=[["ch","PhD in Switzerland",x=>x.phdCH===true],["ab","PhD abroad",x=>x.phdCH===false],["no","No PhD recorded",x=>x.phdCH==null]];
  const cols=[["internal","Hiring university"],["ch","Elsewhere in CH"],["abroad","Abroad"]];
  const rows=rowsK.map(([k,l,f])=>{const s=d.filter(f).filter(x=>x.origin);const r={phd:l,total:s.length};for(const [c] of cols)r[c]=s.filter(x=>x.origin===c).length;return r;}).filter(r=>r.total);
  DIMT.cross={title:"PhD × last step",cols:[{k:"phd",l:"PhD"},...cols.map(([k,l])=>({k,l,num:1})),{k:"total",l:"Total",num:1}],rows};
  card.append("h3").style("margin-top","12px").text("PhD place × last step before the appointment (current filters)");
  const t=card.append("div").attr("class","tbl").append("table");
  t.append("thead").append("tr").html(`<th>PhD</th>${cols.map(([k,l])=>`<th style="text-align:right">${l}</th>`).join("")}<th style="text-align:right">Total</th>`);
  t.append("tbody").html(rows.map(r=>`<tr><td>${r.phd}</td>${cols.map(([c])=>`<td class="n">${r[c]} <span class="hint">(${Math.round(100*r[c]/r.total)}%)</span></td>`).join("")}<td class="n">${r.total}</td></tr>`).join(""));
}
function tsvOf(T){return [T.cols.map(c=>c.l).join("\t"),...T.rows.map(r=>T.cols.map(c=>c.bar?(r._barTxt||""):(r[c.k]??"")).join("\t"))].join("\n");}
function copyTSV(k,btn){const T=DIMT[k];if(!T)return;let txt=tsvOf(T);if(k==="origin"&&DIMT.cross)txt+="\n\n"+tsvOf(DIMT.cross);
  const ok=()=>{btn.textContent="Copied";setTimeout(()=>btn.textContent="Copy",1800);};
  try{navigator.clipboard.writeText(txt).then(ok,()=>{btn.textContent="Copy failed";});}catch(e){btn.textContent="Copy failed";}}
function filterText(){const f=[];const D=DIMBY.find(d=>d.k===DIM);f.push(["Compare by",D.l]);
  f.push(["Career paths",[...st.paths].join(", ")]);f.push(["University",st.uni||"All four"]);f.push(["Field",st.field||"All"]);f.push(["Faculty",st.fac?st.fac.replace("|"," · "):"All"]);
  f.push(["Gender",st.gender||"All"]);f.push(["First professorship",`${st.yfrom}–${st.yto}`]);f.push(["Entry rank",st.rank||"All"]);f.push(["Order of positions",st.seq||"All"]);f.push(["Phase",PHASE==="all"?"All":PHASE+" PhD"]);f.push(["Places",GNAME[GRAN]]);
  f.push(["People",people.filter(visible).filter(p=>p.appointment).length]);f.push(["Made",new Date().toISOString().slice(0,10)]);return f;}
let XLSXlib=null;
function loadXLSX(){if(window.XLSX)return Promise.resolve(window.XLSX);if(XLSXlib)return XLSXlib;
  XLSXlib=new Promise((ok,no)=>{const sc=document.createElement("script");sc.src="https://cdnjs.cloudflare.com/ajax/libs/xlsx/0.18.5/xlsx.full.min.js";sc.onload=()=>ok(window.XLSX);sc.onerror=()=>{XLSXlib=null;no(new Error("load"));};document.head.appendChild(sc);});return XLSXlib;}
d3.select("#xlsx").on("click",async()=>{
  const msg=t=>d3.select("#xlsxmsg").text(t);msg("Preparing…");
  if(st.view!=="dim")drawDims();
  let X;try{X=await loadXLSX();}catch(e){msg("Could not load the Excel library (needs internet).");return;}
  const wb=X.utils.book_new();
  X.utils.book_append_sheet(wb,X.utils.aoa_to_sheet([["Filters",""],...filterText()]),"Filters");
  const sheet=(T,name)=>{const aoa=[T.cols.map(c=>c.l),...T.rows.map(r=>T.cols.map(c=>c.bar?(r._barTxt||""):(r[c.k]??"")))];X.utils.book_append_sheet(wb,X.utils.aoa_to_sheet(aoa),name.slice(0,31));};
  for(const P of PANELS)sheet(DIMT[P.k],P.sh);
  if(DIMT.cross)sheet(DIMT.cross,"PhD x last step");
  const buf=X.write(wb,{bookType:"xlsx",type:"array"});
  const name=`career_map_tables_by_${DIM}.xlsx`;
  let dl=null;try{dl=window.claude&&window.claude.use?await window.claude.use("downloads"):null;}catch(e){dl=null;}
  if(dl){try{await dl.save({filename:name,data:new Blob([buf])});msg("Saved.");}catch(e){msg(e&&e.code==="declined"?"Download cancelled.":"Download not available here.");}}
  else{try{X.writeFile(wb,name);msg("Downloaded.");}catch(e){msg("Download not available here.");}}
  setTimeout(()=>msg(""),4000);
});

// ---------- graph export (PNG download / copy) ----------
const STYLE_PROPS=["fill","fill-opacity","stroke","stroke-width","stroke-opacity","stroke-dasharray","opacity","font-size","font-family","font-weight","font-style","visibility","display","paint-order","stroke-linecap","stroke-linejoin"];
function inlineStyles(src,dst){
  const cs=getComputedStyle(src);let st="";for(const k of STYLE_PROPS){const v=cs.getPropertyValue(k);if(v)st+=`${k}:${v};`;}
  dst.setAttribute("style",st);
  const a=src.children,b=dst.children;for(let i=0;i<a.length;i++)if(b[i])inlineStyles(a[i],b[i]);
}
function footerText(){const D=DIMBY.find(d=>d.k===DIM);const f=filterText().filter(([k])=>!["Made","Compare by"].includes(k)).map(([k,v])=>`${k}: ${v}`).join(" · ");
  const yr=st.view==="dim"?"":` · ${document.getElementById("yr").textContent} ${document.getElementById("yrsub").textContent}`;return f+yr;}
function svgToCanvas(svg,scale){
  return new Promise((ok,no)=>{
    const vb=svg.viewBox.baseVal,w=vb&&vb.width?vb.width:svg.clientWidth,h=vb&&vb.height?vb.height:svg.clientHeight;
    const clone=svg.cloneNode(true);inlineStyles(svg,clone);
    clone.setAttribute("xmlns","http://www.w3.org/2000/svg");clone.setAttribute("width",w);clone.setAttribute("height",h);
    const xml=new XMLSerializer().serializeToString(clone);
    const img=new Image();img.onload=()=>{const c=document.createElement("canvas");c.width=w*scale;c.height=h*scale;const g=c.getContext("2d");g.scale(scale,scale);g.drawImage(img,0,0,w,h);ok(c);};
    img.onerror=()=>no(new Error("render"));img.src="data:image/svg+xml;charset=utf-8,"+encodeURIComponent(xml);});
}
async function nodeToBlob(node){
  const scale=2;let src;
  if(node.tagName.toLowerCase()==="canvas")src=node;else src=await svgToCanvas(node,scale);
  const pad=16*scale,foot=34*scale,W=src.width+2*pad,H=src.height+2*pad+foot;
  const c=document.createElement("canvas");c.width=W;c.height=H;const g=c.getContext("2d");
  const cs=getComputedStyle(document.body);g.fillStyle=cs.getPropertyValue("--paper").trim()||"#fff";g.fillRect(0,0,W,H);
  g.drawImage(src,pad,pad);
  g.fillStyle=cs.getPropertyValue("--ink-3").trim()||"#666";g.font=`${11*scale}px system-ui,sans-serif`;
  const txt=footerText(),maxW=W-2*pad;let line="",y=src.height+pad+18*scale;
  for(const w of txt.split(" ")){const t=line?line+" "+w:w;if(g.measureText(t).width>maxW){g.fillText(line,pad,y);line=w;y+=14*scale;}else line=t;}
  if(line)g.fillText(line,pad,y);
  return await new Promise(r=>c.toBlob(r,"image/png"));
}
async function exportImg(node,name,mode,btn){
  const say=t=>{if(btn&&btn.id!=="imgdl"&&btn.id!=="imgcp"){const o=btn.textContent;btn.textContent=t.split(" –")[0];setTimeout(()=>btn.textContent=o,2200);}else{d3.select("#imgmsg").text(t);setTimeout(()=>d3.select("#imgmsg").text(""),3000);}};
  let blob;try{blob=await nodeToBlob(node);}catch(e){say("Could not render the image");return;}
  if(mode==="copy"){
    try{if(!window.ClipboardItem)throw 0;await navigator.clipboard.write([new ClipboardItem({"image/png":blob})]);say("Copied – paste into Word or PowerPoint");}
    catch(e){say("Copy not allowed here – use Download PNG");}
    return;}
  const file=`${name}.png`;let dl=null;try{dl=window.claude&&window.claude.use?await window.claude.use("downloads"):null;}catch(e){dl=null;}
  if(dl){try{await dl.save({filename:file,data:blob});say("Saved");}catch(e){say(e&&e.code==="declined"?"Download cancelled":"Download not available here");}return;}
  try{const u=URL.createObjectURL(blob),a=document.createElement("a");a.href=u;a.download=file;document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(u),4000);say("Downloaded");}catch(e){say("Download not available here");}
}
function currentGraph(){
  if(st.view==="map")return [document.getElementById("map"),"career_map_"+document.getElementById("yr").textContent.replace(/[^0-9+−-]/g,"")];
  if(st.view==="tl")return [document.getElementById("tl"),"timeline_"+[st.sel,st.cmp].filter(Boolean).map(p=>p.id).join("_vs_")];
  if(st.view==="grp")return [document.getElementById("grp"),"group_overview"];
  if(st.view==="stg")return [document.getElementById("stg"),"stages_before_the_appointment"];
  return [null,""];
}
d3.select("#imgdl").on("click",function(){const [n,f]=currentGraph();if(n)exportImg(n,f,"download",this);});
d3.select("#imgcp").on("click",function(){const [n,f]=currentGraph();if(n)exportImg(n,f,"copy",this);});

function personStats(p){
  const appt=p.appointment, phd=p.hd_year;   // years are counted from the highest degree, as in Chapter 4
  const pre=p.steps.filter(s=>!s.app);
  const countries=new Set(pre.map(s=>s.country_node)).size, insts=new Set(pre.map(s=>s.institution)).size;
  let conc=0,cc=0,cs=0,co=0;
  if(appt&&phd!=null)for(let y=phd;y<appt;y++){const pp=purposeOf(activePos(p,y,false));if(pp){conc++;if(pp==="c")cc++;else if(pp==="s")cs++;else co++;}}
  return {yrs:(appt&&phd!=null)?appt-phd:null,countries,insts,conc,cc,cs,co};
}
function buildTimeline(){
  tl.selectAll("*").remove();tlPanels=[];
  const ps=[st.sel,st.cmp].filter(Boolean).filter((p,i,a)=>a.indexOf(p)===i);
  if(!ps.length){tl.attr("viewBox","0 0 1000 120");tl.append("text").attr("class","tl-empty").attr("x",500).attr("y",64).attr("text-anchor","middle").text("Type an ID above, browse the filtered people, or click a mark on the map.");return;}
  const all=ps.map(p=>p.steps.map(s=>({s,p,a:xOf(p,s.year_start),b:xOf(p,(s.year_end??s.year_start))+1,place:pk(s),deg:isDeg(s.type)})));
  const lo=Math.floor(d3.min(all.flat(),d=>d.a))-1, hi=Math.ceil(d3.max(all.flat(),d=>d.b))+1;
  tlX=d3.scaleLinear().domain([lo,hi]).range([170,985]);
  let y0=8; const LH=19, RIB=60, PILL=78, ROWS=104;
  ps.forEach((p,pi)=>{
    const bars=all[pi], g=tl.append("g").attr("transform",`translate(0,${y0})`), stx=personStats(p);
    g.append("text").attr("class","tl-head").attr("x",0).attr("y",14).text(`${p.id} · ${p.university} · ${p.field||""}${p.career_path?" · "+p.career_path:""}`);
    g.append("text").attr("class","tl-meta").attr("x",0).attr("y",31).text(`${p.faculty?p.faculty+" · ":""}${p.phd_year?"first PhD "+p.phd_year:"no PhD year"} · first professorship ${p.appointment??"?"}${p.entry_rank?" ("+p.entry_rank+")":""}`);
    g.append("text").attr("class","tl-stats").attr("x",0).attr("y",48).text(`Up to the appointment: ${stx.yrs!=null?stx.yrs+" years from the highest degree":"no year for the highest degree"} · ${stx.countries} ${stx.countries===1?"country":"countries"} · ${stx.insts} institutions · ${stx.conc} ${stx.conc===1?"year":"years"} at 2+ institutions${stx.conc?` (two countries ${stx.cc}, two sectors ${stx.cs}, other ${stx.co})`:""}`);
    // phase ribbon (PhD start from the CV, or estimated)
    const phd=p.phd_year, segs=[];
    const phs=p.steps.filter(s=>s.type==="PhD").sort((a,b)=>a.year_end-b.year_end)[0];
    if(phd){const ds=xOf(p,phs?phs.year_start:phd-4), de=xOf(p,phd)+1;
      segs.push(["before",lo,ds,"Before PhD","ph-b"],["during",ds,de,phs&&!phs.est?"PhD":"PhD (start est.)","ph-d"],["after",de,hi,"After PhD","ph-a"]);}
    else segs.push(["none",lo,hi,"No PhD year in the data","ph-n"]);
    for(const [k,a,b,lab,cl] of segs){if(b<=a)continue;const x=tlX(a),w=tlX(b)-tlX(a);
      g.append("rect").attr("class",cl).attr("x",x).attr("y",RIB).attr("width",w).attr("height",12).attr("opacity",PHASE==="all"||PHASE===k?1:.3);
      if(w>lab.length*5.6+8)g.append("text").attr("class","ph-lab").attr("x",x+4).attr("y",RIB+9.5).text(lab);}
    const order=[...new Set(bars.slice().sort((a,b)=>a.a-b.a).map(d=>d.place))];
    let ry=ROWS; const rows=[];
    for(const pl of order){const rb=bars.filter(d=>d.place===pl).sort((a,b)=>a.a-b.a);const n=lanes(rb);rows.push({pl,y:ry,h:n*LH+6,rb});ry+=n*LH+10;}
    const apX=p.appointment?tlX(xOf(p,p.appointment)):null;
    const rowsEnd=ry+16;
    for(const r of rows){
      g.append("rect").attr("class","tl-row").attr("x",165).attr("y",r.y).attr("width",825).attr("height",r.h).attr("rx",5);
      g.append("text").attr("class","tl-lab").attr("x",158).attr("y",r.y+r.h/2+4).attr("text-anchor","end").text(nm(r.pl));
      for(const d of r.rb){
        const col=`var(${colVar(p,d.s)})`, x=tlX(d.a), w=Math.max(4,tlX(d.b)-tlX(d.a)-1), yy=r.y+3+d.lane*LH;
        const el=g.append("g").attr("class","tl-item").datum(d);
        const isAppt=!!d.s.app, non=!d.deg&&d.s.hei===false;
        el.append("rect").attr("class","tl-bar"+(isAppt?" tl-apptbar":"")+(d.s.est?" est":"")).attr("x",x).attr("y",yy).attr("width",w).attr("height",LH-4).attr("rx",non?0:3)
          .style("fill",d.deg?"var(--paper)":col).style("stroke",col).style("fill-opacity",d.deg?1:non?.35:.85);
        if(isAppt)el.append("path").attr("class","tl-diamond").attr("d",d3.symbol(d3.symbolDiamond,70)()).attr("transform",`translate(${x},${yy+(LH-4)/2})`);
        const label=`${d.s.title||d.s.type} · ${d.s.institution}`;
        if(w>60)el.append("text").attr("class","tl-txt").attr("x",x+5).attr("y",yy+11).style("fill",d.deg||non?"var(--ink)":"var(--paper)")
          .text(label.length>w/6?label.slice(0,Math.max(4,Math.floor(w/6)-1))+"…":label);
        el.append("title").text(`${d.s.title&&d.s.title!==d.s.type?d.s.title+" ("+d.s.type+")":d.s.type} · ${d.s.institution}\n${d.deg?d.s.year_start+"–"+(d.s.year_end??"?")+(d.s.est?" (estimated)":""):(d.s.year_start+"–"+(d.s.year_end??""))} · ${nm(d.place)} · ${d.s.phase?d.s.phase+" PhD":"phase unknown"}${non?" · outside higher education":""} · ${d.s.lang_same===true?"hiring university’s language area":d.s.lang_same===false?"another language area":"language area not coded"}`);
      }
    }
    if(apX!=null)g.append("rect").attr("class","tl-after").attr("x",apX).attr("y",ROWS-2).attr("width",Math.max(0,990-apX)).attr("height",rowsEnd-ROWS+2);
    const cy=ry+2;
    g.append("text").attr("class","tl-lab").attr("x",158).attr("y",cy+8).attr("text-anchor","end").text("2+ institutions");
    for(let yr=Math.floor(lo);yr<hi;yr++){
      const real=yr+offSafe(p), pp=purposeOf(activePos(p,real,false));
      if(pp&&(p.appointment==null||real<p.appointment))g.append("rect").attr("class","tl-conc pp-"+pp).attr("x",tlX(yr)).attr("y",cy).attr("width",Math.max(2,tlX(yr+1)-tlX(yr)-1)).attr("height",9).append("title").text(`${real}: positions at 2+ institutions (${pp==="c"?"two countries":pp==="s"?"two sectors":"other"})`);
    }
    const bottom=cy+14;
    if(phd){const x=tlX(xOf(p,phd)+0.5);
      g.append("line").attr("class","tl-mark").attr("x1",x).attr("x2",x).attr("y1",RIB+14).attr("y2",bottom);
      g.append("text").attr("class","tl-marklab").attr("x",x-4).attr("y",PILL+13).attr("text-anchor","end").text("PhD "+phd);}
    if(apX!=null){
      g.append("line").attr("class","tl-appt").attr("x1",apX).attr("x2",apX).attr("y1",PILL).attr("y2",bottom);
      const lab=`First professorship · ${p.appointment} · ${p.university}`, w=lab.length*6.4+16;
      const px=Math.min(apX-w/2>170?apX-w/2:apX,990-w);
      g.append("rect").attr("class","tl-pill").attr("x",px).attr("y",PILL).attr("width",w).attr("height",18).attr("rx",9);
      g.append("text").attr("class","tl-pilltxt").attr("x",px+w/2).attr("y",PILL+13).attr("text-anchor","middle").text(lab);}
    const play=g.append("line").attr("class","tl-play").attr("y1",RIB).attr("y2",bottom);
    tlPanels.push({p,g,play});
    y0+=bottom+30;
  });
  tl.append("g").attr("class","tl-axis").attr("transform",`translate(0,${y0-18})`)
    .call(d3.axisBottom(tlX).ticks(Math.min(12,hi-lo)).tickFormat(v=>st.mode==="cal"?String(v):(v>0?"+":v<0?"−":"")+Math.abs(v)));
  if(st.mode==="phd"&&ps.some(p=>p.hd_year==null))tl.append("text").attr("class","tl-meta").attr("x",170).attr("y",y0+8).text("People without a year for the highest degree are shown in calendar years.");
  tl.attr("viewBox",`0 0 1000 ${y0+12}`);
}

// ---------- browse the filtered people ----------
const byNum=(a,b)=>a.localeCompare(b,undefined,{numeric:true});
let browseIds=[];
function fillBrowse(){
  browseIds=people.filter(visible).map(p=>p.id).sort(byNum);
  const sel=d3.select("#browse");
  sel.selectAll("option").data(["",...browseIds],d=>d).join("option").attr("value",d=>d).text(d=>d||"Choose a person…");
  sel.property("value",st.sel&&browseIds.includes(st.sel.id)?st.sel.id:"");
  d3.select("#bcount").text(`${browseIds.length} people`);
}
function browseTo(id){if(!id)return;pick(1,id);d3.select("#q1").property("value",id);d3.select("#browse").property("value",id);if(st.view==="map")setView("tl");}
d3.select("#browse").on("change",e=>browseTo(e.target.value));
d3.select("#bprev").on("click",()=>{if(!browseIds.length)return;const i=st.sel?browseIds.indexOf(st.sel.id):0;browseTo(browseIds[(i<=0?browseIds.length:i)-1]);});
d3.select("#bnext").on("click",()=>{if(!browseIds.length)return;const i=st.sel?browseIds.indexOf(st.sel.id):-1;browseTo(browseIds[(i+1)%browseIds.length]);});
const _refresh=refreshStatic; refreshStatic=function(){_refresh();fillBrowse();gKey="";sKey="";tblDirty=true;if(st.view==="dim")drawDims();};

// ---------- group overview ----------
const gc=document.getElementById("grp");
let gRows=[],gKey="",gX=null,gRowH=3,gH=0; const gTop=24;
function drawGroup(){
  const vis=people.filter(visible).filter(p=>p.appointment);
  const span=p=>p.hd_year?p.appointment-p.hd_year:999; // people without a year for the highest degree go last
  vis.sort((a,b)=>span(a)-span(b)||byNum(a.id,b.id));
  const W2=1000, rowH=Math.max(2,Math.min(9,Math.floor(640/Math.max(1,vis.length)))), H2=gTop+vis.length*rowH+40;
  const dpr=window.devicePixelRatio||1; gc.width=W2*dpr; gc.height=H2*dpr; gc.style.aspectRatio=`${W2} / ${H2}`;
  const c=gc.getContext("2d"); c.setTransform(dpr,0,0,dpr,0,0); c.clearRect(0,0,W2,H2);
  const lo=-30,hi=1; gX=d3.scaleLinear().domain([lo,hi]).range([60,990]);
  const col={edu:css("--rule"),g1:css("--g1"),g2:css("--s1"),g3:css("--s2"),appt:css("--ink"),txt:css("--ink-3"),bg:css("--band")};
  c.fillStyle=col.bg; c.fillRect(gX(lo),gTop,gX(hi)-gX(lo),vis.length*rowH);
  vis.forEach((p,i)=>{
    const y=gTop+i*rowH, off=p.appointment, steps=p.steps.filter(inPhase);
    for(let r=lo;r<hi;r++){const yr=off+r; if(yr>2025)break;
      const act=steps.filter(s=>s.year_start<=yr&&yr<=(s.year_end??s.year_start));
      const n=new Set(act.filter(s=>!isDeg(s.type)&&!NOT_POS.has(s.type)).map(s=>s.institution)).size;
      let f=n>=3?col.g3:n===2?col.g2:n===1?col.g1:(act.some(s=>isDeg(s.type))?col.edu:null);
      if(r===0)f=col.appt;
      if(f){c.fillStyle=f;c.fillRect(gX(r),y,Math.max(1,gX(r+1)-gX(r)-0.5),Math.max(1,rowH-(rowH>3?1:0)));}
    }
  });
  const si=vis.indexOf(st.sel);
  if(si>=0){c.strokeStyle=col.appt;c.lineWidth=1.5;c.strokeRect(gX(lo)-3,gTop+si*rowH-1.5,gX(hi)-gX(lo)+6,rowH+2);}
  const font=getComputedStyle(document.body).fontFamily;
  c.fillStyle=col.txt;c.font="12px "+font;c.textAlign="left";
  c.fillText(`${vis.length} professors in the current filter · sorted by years from the highest degree to the first professorship (no year: at the bottom) · click a row to open the timeline`,60,15);
  c.font="11px "+font;c.textAlign="center";
  for(let r=-30;r<=0;r+=5)c.fillText(r>0?"+"+r:r<0?"−"+(-r):"0",gX(r),gTop+vis.length*rowH+16);
  c.fillText("Years to the first professorship",(gX(lo)+gX(hi))/2,gTop+vis.length*rowH+32);
  gRows=vis;gRowH=rowH;gH=H2;
}
function rowAt(e){const r=gc.getBoundingClientRect(),y=(e.clientY-r.top)*gH/r.height,i=Math.floor((y-gTop)/gRowH);return gRows[i]||null;}
gc.addEventListener("mousemove",e=>{const p=rowAt(e);gc.title=p?`${p.id} · ${p.university} · ${p.field||""}`:"";});
gc.addEventListener("click",e=>{const p=rowAt(e);if(!p)return;st.sel=p;d3.select("#q1").property("value",p.id);d3.select("#browse").property("value",p.id);setView("tl");});
matchMedia("(prefers-color-scheme: dark)").addEventListener?.("change",()=>{gKey="";tlKey="";sKey="";});

function updateTimeline(){
  if(st.view==="stg"){const k=[[...st.paths].join(),st.uni,st.field,st.fac,st.gender,st.rank,st.yfrom,st.yto,st.seq].join("|");if(k!==sKey){sKey=k;drawStages();}return;}
  if(st.view==="grp"){const k=[[...st.paths].join(),st.uni,st.field,st.fac,st.gender,st.rank,st.yfrom,st.yto,st.seq,PHASE,st.sel?.id].join("|");if(k!==gKey){gKey=k;drawGroup();}return;}
  if(st.view!=="tl")return;
  const key=[st.sel?.id,st.cmp?.id,st.mode,GRAN,PHASE,COLBY].join("|");
  if(key!==tlKey){tlKey=key;buildTimeline();}
  if(d3.select("#browse").property("value")!==(st.sel?.id||"")&&st.sel&&browseIds.includes(st.sel.id))d3.select("#browse").property("value",st.sel.id);
  for(const {p,g,play} of tlPanels){
    const y=localY(p), x=tlX(isNaN(y)?st.T:y-offOf(p));
    play.attr("x1",x).attr("x2",x);
    g.selectAll(".tl-item").attr("opacity",d=>{const act=d.s.year_start<=y&&y<=(d.s.year_end??d.s.year_start)+0.99;return !inPhase(d.s)?.15:act?1:.5;});
  }
}


// ---------- stages before the appointment ----------
// For each year before the first professorship: in a degree, on a stage (main positions, as in Table 12),
// in a practitioner or other main position, or nothing recorded. The highest stage counts when positions overlap.
const STAGEOF={"Teaching/Research assistant":1,"Postdoc":2,"Fellowship":2,"Lecturer":3,"Senior collaborator":3,"Researcher":3,"Privatdozent":3,"Faculty":4};
const SCAT=[["deg","In a degree","--land-ch"],["s1","Teaching or research assistant","--g1"],["s2","Postdoc or fellowship","--s1"],["s3","Below the professorship","--s3"],["s4","Professorship elsewhere","--pc"],["pr","Practitioner","--ps"],["oth","Other main position","--s5"],["none","Nothing recorded","--paper"]];
const SBACK=20;
function stageAt(p,y){
  let best=0,pr=false,oth=false,deg=false;
  for(const s of p.steps){
    if(s.app)continue;const e=s.year_end??s.year_start;if(y<s.year_start||y>e)continue;
    if(isDeg(s.type)){deg=true;continue;}
    if(!s.spine)continue;
    const k=STAGEOF[s.type];if(k){if(k>best)best=k;}else if(s.type==="Practitioner")pr=true;else oth=true;}
  return best?"s"+best:pr?"pr":oth?"oth":deg?"deg":"none";
}
function drawStages(){
  const g=d3.select("#stg");g.selectAll("*").remove();
  const vis=people.filter(visible).filter(p=>p.appointment);
  const W3=1000,H3=440,m={l:56,r:230,t:58,b:50};
  g.append("text").attr("class","stg-title").attr("x",m.l).attr("y",22).text("What the professors were doing in each year before their first professorship");
  g.append("text").attr("class","stg-sub").attr("x",m.l).attr("y",41).text(`${vis.length} professors in the current filters · share of professors in each year · main positions only`);
  if(!vis.length){g.append("text").attr("class","tl-empty").attr("x",W3/2).attr("y",H3/2).attr("text-anchor","middle").text("No professors in the current filters.");d3.select("#stgkey").html("");return;}
  const keys=SCAT.map(d=>d[0]), col=k=>`var(${SCAT.find(c=>c[0]===k)[2]})`, lab=k=>SCAT.find(c=>c[0]===k)[1];
  const rows=d3.range(-SBACK,0).map(r=>{const c={r};for(const k of keys)c[k]=0;for(const p of vis)c[stageAt(p,p.appointment+r)]++;for(const k of keys)c[k]/=vis.length;return c;});
  const series=d3.stack().keys(keys)(rows);
  const x=d3.scaleLinear().domain([-SBACK,-1]).range([m.l,W3-m.r]);
  const y=d3.scaleLinear().domain([0,1]).range([H3-m.b,m.t]);
  const area=d3.area().x(d=>x(d.data.r)).y0(d=>y(d[0])).y1(d=>y(d[1])).curve(d3.curveMonotoneX);
  g.append("g").selectAll("path").data(series).join("path").attr("d",area).style("fill",d=>col(d.key)).style("stroke","var(--paper)").style("stroke-width",.6)
    .append("title").text(d=>lab(d.key));
  // reference line: the median number of years from the highest degree in the current filters
  const allY=vis.map(p=>p.hd_year!=null?p.appointment-p.hd_year:null).filter(v=>v!=null);
  const md=allY.length?d3.median(allY):null;
  if(md!=null&&md>=1&&md<=SBACK){const xm=x(-md);
    g.append("line").attr("class","stg-ref").attr("x1",xm).attr("x2",xm).attr("y1",m.t).attr("y2",H3-m.b);
    const lr=xm>(m.l+W3-m.r)/2;   // label on the side of the line with more room
    g.append("text").attr("class","stg-sub stg-halo").attr("x",lr?xm-5:xm+5).attr("y",m.t+14).attr("text-anchor",lr?"end":"start").text(`median year of the highest degree (${md} years before)`);}
  // labels for bands of 3% or more in the last year, spread so they do not overlap
  const last=series.map(sr=>({k:sr.key,v:sr[sr.length-1][1]-sr[sr.length-1][0],c:(sr[sr.length-1][0]+sr[sr.length-1][1])/2})).filter(d=>d.v>=.03);
  const pos=last.map(d=>({...d,yy:y(d.c)})).sort((a,b)=>b.yy-a.yy);
  for(let i=1;i<pos.length;i++)if(pos[i-1].yy-pos[i].yy<14)pos[i].yy=pos[i-1].yy-14;
  const lg=g.append("g").selectAll("g").data(pos).join("g").attr("transform",d=>`translate(${W3-m.r+10},${d.yy})`);
  lg.append("rect").attr("x",0).attr("y",-6).attr("width",10).attr("height",10).attr("rx",2).style("fill",d=>col(d.k)).style("stroke","var(--rule)");
  lg.append("text").attr("class","stg-lab").attr("x",15).attr("y",3).text(d=>`${lab(d.k)} ${Math.round(100*d.v)}%`);
  g.append("text").attr("class","stg-sub").attr("x",W3-m.r+10).attr("y",m.t-10).text("one year before:");
  g.append("g").attr("class","stg-ax").attr("transform",`translate(0,${H3-m.b})`).call(d3.axisBottom(x).ticks(SBACK).tickFormat(v=>"−"+Math.abs(v)))
    .append("text").attr("x",(m.l+W3-m.r)/2).attr("y",38).attr("text-anchor","middle").text("years before the first professorship at the hiring university");
  g.append("g").attr("class","stg-ax").attr("transform",`translate(${m.l},0)`).call(d3.axisLeft(y).ticks(5).tickFormat(d3.format(".0%")));
  d3.select("#stgkey").html(SCAT.map(([k,l,v])=>`<span><i class="lg-sw" style="background:var(${v});border:1px solid var(--rule)"></i>${l}</span>`).join(""));
}

// ---------- footer: version, data, citation ----------
(function(){const f=document.getElementById("about");if(!f)return;
  const ver=DATA.version?` · version ${DATA.version}`:"";
  const doi=DATA.doi?` · <a href="https://doi.org/${DATA.doi}">https://doi.org/${DATA.doi}</a>`:"";
  f.innerHTML=`<div><b>Professor careers in Switzerland</b>${ver}${doi} · built ${DATA.made} from the coded CVs of ${people.length} professors whose first professorship at ETHZ, UZH, UNIL or USI began in 2017–2025.</div>`+
    `<div>Part of the PhD thesis of Pınar Eldemir, Università della Svizzera italiana, 2026.${DATA.public?" Public version: professors appear under codes; the names of institutions other than the four universities, position titles and faculties are removed.":""}</div>`+
    `<div>Figures on this page are for exploration; the thesis figures come from the analysis scripts. Panels marked “as in the thesis” follow the same rules.</div>`+
    (DATA.doi?`<div>Cite as: Eldemir, P. (2026). <i>${DATA.cite_title}</i> (Version ${DATA.version}) [Computer software]. Zenodo. https://doi.org/${DATA.doi}</div>`:"");})();

// ---------- loop ----------
let last=performance.now();
function tick(now){
  const dt=Math.min(.1,(now-last)/1000);last=now;
  if(st.playing){st.T+=dt*st.speed/2.2*1.6;if(st.T>=RANGE[st.mode][1]){st.T=RANGE[st.mode][1];setPlay(false);}}
  scrub.value=st.T; document.getElementById("yr").textContent=fmtT(st.T);
  frame(); updateTimeline(); requestAnimationFrame(tick);
}
refreshStatic(); fillBrowse(); frame(); requestAnimationFrame(tick);
</script>
'''

if __name__ == "__main__":
    main()
