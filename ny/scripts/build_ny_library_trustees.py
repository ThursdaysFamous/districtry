#!/usr/bin/env python3
"""
Build ny/data/app/ny-library-trustees.json: every New York public and
association library's board of trustees, from the State Education Department's
own records, joined to the two things the app answers with — the library's
point on the nearest-library card, and (where the voters elect the board and
the library's service area is a school district) that district's polygon on
the Library District layer.

THE SOURCE IS A RECORDS REQUEST, NOT A PAGE. NYSED answered Adam's Freedom of
Information Law request FL-CE-26/2223 on 2026-12-16 with "2025 Public and
Association Library Trustees": Section 10 of every library's 2025 Annual Report
to the State Library (selection code, status, first and last name, office, and
the month and year each term begins and ends). The workbook is committed byte
for byte at ny/data/source/nysed/ny-library-trustees-2025.xlsx and nothing here
edits it. The request letter carries the requester's own contact details and is
deliberately NOT committed.

THE SHEET'S SHAPE, MEASURED 2026-12-17. One header row per library, then one
row per seat. The header row carries the library name in column A and the
selection code in column B ("EP - board members are elected in a public
election", "EA - ... elected by the library association membership", "A - ...
appointed by municipality(ies)", "O - other (specify using the State note)");
its other columns hold the seat count, not a person. A seat row has a blank
column B and status "Filled", "Vacant" or blank (a blank row is padding the
report form leaves, and is skipped). 6,768 rows, 761 distinct names, 762 header
rows: "Patterson Library" is two libraries (Westfield and Patterson, NY), which
is why the join below is by the State's institution code and never by name.

THE STATE NOTES ARE NOT IN THE SHEET. "O - other" and the office "Other (Add
State Note)" both point at a free-text note the report form collects and the
reply did not include. The card says "chosen another way" and "Other office"
rather than guessing what the note says.

TWO MORE STATE PUBLISHERS, BOTH SNAPSHOTTED BESIDE THE WORKBOOK so this build is
offline and repeatable (each file's _source block says how it was read):
  - ny-library-points.json: NYSED's library institutions with their SED codes
    and points, as ITS publishes them. The app's library card reads the same
    records live and joins this file on SED_CODE.
  - ny-library-directory.json: the State Library's "Find Your Public Library"
    directory, the only published source of each library's TYPE ("Public School
    District", "Association Town", ...). The type says what the library's
    chartered service area is.

THE NAME JOIN (sheet -> SED code), in order, each step taken only when it names
exactly one institution:
  1. the normalized name equals one LEGAL_NAME;
  2. the directory prints the sheet's exact name, and the point nearest the
     directory's location shares the name's significant words;
  3. the significant words alone name one institution in the same county;
  4. OVERRIDES below, each with the reason it is right.
Every institution is claimed at most once. A library none of these places is
reported and left off the card rather than guessed (MAX_UNPLACED).

WHICH BOARDS GET A POLYGON. A school district public library's chartered
service area IS its school district, and its trustees are elected by that
district's voters (Education Law sec. 260; the State Library's "Types of Public
Libraries: A Comparison"). So a library whose sheet code is EP and whose
directory type is "Public School District" or "Association School District" is
drawn as its school district, taken from ny-school-districts.json. WHICH
district is the State's own coding: an institution's SED code begins with the
county, town and district digits of the school district it belongs to, so the
library's first six digits name the district's. The control is geometric: the
library's own point must lie inside that district's polygon, or the build
refuses.

Sullivan County's two published library districts get their boards by an
explicit two-row table (SULLIVAN), each held to the same control.

Every other voter-elected board (special legislative districts, town and
association libraries that report a public election) is named on the
nearest-library card only, until the State Library publishes or sends the
service areas it maps (nysl.nysed.gov/libdev/libs/service-area-maps prints them
as PDFs only).

Usage:
  python3 ny/scripts/build_ny_library_trustees.py          # write
  python3 ny/scripts/build_ny_library_trustees.py --check  # fail on drift
"""

import argparse
import collections
import json
import os
import re
import sys

import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
INSTANCE = os.path.dirname(HERE)
ROOT = os.path.dirname(INSTANCE)
SOURCE = os.path.join(INSTANCE, "data", "source", "nysed")
APP = os.path.join(INSTANCE, "data", "app")
WORKBOOK = os.path.join(SOURCE, "ny-library-trustees-2025.xlsx")
POINTS = os.path.join(SOURCE, "ny-library-points.json")
DIRECTORY = os.path.join(SOURCE, "ny-library-directory.json")
SCHOOL_DISTRICTS = os.path.join(APP, "ny-school-districts.json")
SULLIVAN_DISTRICTS = os.path.join(APP, "sullivan-library-districts.json")
OUT = os.path.join(APP, "ny-library-trustees.json")

sys.path.insert(0, os.path.join(ROOT, "scripts"))
from statewide_precincts import bbox, point_in_geometry   # noqa: E402

REPORT_YEAR = 2025
RECEIVED = "2026-12-16"
REQUEST = "FL-CE-26/2223"

# Measured 2026-12-17; floors, so a re-issued sheet that silently lost rows
# refuses instead of shipping a thinner card.
MIN_LIBRARIES = 755
MIN_FILLED = 5500
MIN_DRAWN = 150
# The Buffalo and Erie County and Onondaga County central libraries, which the
# State's point layer does not list (it lists their member libraries).
MAX_UNPLACED = 2
# Sullivan's two library districts and the drawn school districts share some
# ground: sampled on a 120 x 120 grid over each Sullivan district, 88 of 6,089
# points (1.45%) in Mamakating also fall in a drawn school district (Port Jervis
# 55, Ellenville 27, Fallsburg 6) and 45 of 7,055 (0.64%) in E.B. Crawford,
# measured 2026-12-17. The layer's dispatcher asks the Sullivan entry first, so
# there the Sullivan district answers. A ceiling, so a redrawn map that overlaps
# a whole district refuses instead.
OVERLAP_MAX_PCT = 2.0
OVERLAP_GRID = 120

SELECTION = {"EP": "public", "EA": "members", "A": "appointed", "O": "other"}
DRAWN_TYPES = ("Public School District", "Association School District")

# The three New York City systems have no row in NYSED's point layer; the city
# dataset the card reads names each branch's system with these codes.
NYC_SYSTEMS = {
    "New York Public Library": "NYPL",
    "Brooklyn Public Library": "BPL",
    "Queens Borough Public Library": "QPL",
}

# Sheet name -> SED codes, consumed in sheet order, for the libraries steps 1-3
# cannot place. Each was read off the points file and the directory side by side
# on 2026-12-17.
OVERRIDES = {
    # Two libraries share the name. The sheet lists libraries system by system,
    # alphabetically within a system: the first sits between Olean and Portville
    # (Chautauqua-Cattaraugus, so Westfield's), the second among the Mid-Hudson
    # libraries (Patterson, Putnam County). One institution in each county.
    "Patterson Library": ["062901700009", "480102700007"],
    # "North East" against the State's "NORTHEAST": the same library at the same
    # point (6 m apart in the two State files), one word or two.
    "North East- Millerton Library": ["131101700007"],
    # "Harriett" against the State's "HARRIET".
    "Fred And Harriett Taylor Memorial Library": ["572901700011"],
}

# Sullivan's two drawn library districts (the county's own names) and the
# sheet's name for the library each one is.
SULLIVAN = {
    "Mamakating Library District": "Mamakating Library",
    "E.B. Crawford Memorial Library District": "Ethelbert B. Crawford Public Library",
}

STOP = set("""library libraries public free pub lib libary the of and association assoc
inc district memorial community society ny dist sch cen school central p l""".split())


def norm(name):
    s = str(name).lower().replace("&", " and ").replace("`", "'")
    s = re.sub(r"[^a-z0-9 ]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def significant(name):
    return frozenset(t for t in norm(name).split() if t not in STOP and len(t) > 1)


def metres(a_lat, a_lng, b_lat, b_lng):
    import math
    return math.hypot((a_lat - b_lat) * 111000.0,
                      (a_lng - b_lng) * 111000.0 * math.cos(math.radians(a_lat)))


def sed(code):
    """NYSED's institution code, 12 digits. The point layer stores it as a
    string with the county's leading zero dropped on 187 of 762 rows
    ('62901700009' for 062901700009), so both sides are padded before any
    comparison; the app pads the live layer's value the same way."""
    code = str(code).strip()
    if not code.isdigit() or len(code) > 12:
        raise SystemExit("not an SED code: %r" % code)
    return code.zfill(12)


def clean(value):
    return "" if value is None else str(value).strip()


def read_sheet():
    """[{name, code, seats: [row...]}] in sheet order."""
    sheet = openpyxl.load_workbook(WORKBOOK, read_only=True).worksheets[0]
    rows = list(sheet.iter_rows(values_only=True))
    if not rows or clean(rows[0][0]) != "2025 Public and Association Library Trustees":
        raise SystemExit("workbook title changed: %r" % (rows[0][:1] if rows else None))
    libraries, current = [], None
    for row in rows[2:]:
        row = [clean(v) for v in row]
        if row[1]:
            code = row[1].split(" ")[0]
            if code not in SELECTION:
                raise SystemExit("unknown selection code %r for %r" % (row[1], row[0]))
            current = {"name": row[0], "code": code, "seats": []}
            libraries.append(current)
        elif current and row[0] == current["name"]:
            current["seats"].append(row)
        elif any(row[2:]):
            raise SystemExit("seat row outside its library: %r" % row)
    return libraries


# A term date prints only when its year is four digits. The sheet also holds
# "N/A" (ex officio seats with no term), "27" and "26" (one library's whole
# board), "2028--" and one longer run of digits; each of those is left off the
# card rather than read as the year it probably means. Counted, not raised.
UNREADABLE_DATES = []


def month_year(month, year):
    if not year or year.upper() == "N/A":
        return None
    if not re.match(r"^\d{4}$", year):
        UNREADABLE_DATES.append(year)
        return None
    return (month + " " + year) if month and month.upper() != "N/A" else year


OFFICE_ORDER = {"President": 0, "Vice President": 1, "Secretary": 2, "Financial Officer": 3,
                "Trustee": 4}


def office(value):
    if value == "Other (Add State Note)":
        return "Other office"
    return value or None


def board(seats):
    """(people, vacant, unnamed). A seat the sheet marks Filled with no name is
    counted, so the card can say a seat is held by someone the report does not
    name, rather than dropping it or calling it vacant."""
    people, vacant, unnamed = [], 0, 0
    for row in seats:
        status = row[2]
        if status == "Vacant":
            vacant += 1
            continue
        # A blank status with a name is a named trustee whose report left the
        # status box empty (one row, Pember Library's, on 2026-12-17): the
        # report still lists them with an office and a term, so they print.
        if status not in ("Filled", ""):
            raise SystemExit("unknown seat status %r: %r" % (status, row))
        if status == "" and not (row[3] or row[4]):
            continue
        name = " ".join(p for p in (row[3], row[4]) if p)
        if not name:
            unnamed += 1
            continue
        person = {"name": name}
        if office(row[5]):
            person["office"] = office(row[5])
        start, end = month_year(row[6], row[7]), month_year(row[8], row[9])
        if start:
            person["from"] = start
        if end:
            person["to"] = end
        people.append(person)
    # Officers first, in the report form's own order, then trustees; the sheet
    # lists a board in no stated order, so this only groups it.
    people.sort(key=lambda p: OFFICE_ORDER.get(p.get("office"), len(OFFICE_ORDER)))
    return people, vacant, unnamed


def place(libraries, points, directory):
    """Sheet library -> SED code, by the four steps in the docstring."""
    by_name = collections.defaultdict(list)
    for p in points:
        by_name[norm(p["name"])].append(p)
    by_sig = collections.defaultdict(list)
    for p in points:
        by_sig[significant(p["name"])].append(p)
    dir_by_name = collections.defaultdict(list)
    for d in directory:
        dir_by_name[norm(d["name"])].append(d)
    by_sed = {p["sed"]: p for p in points}
    claimed, placed, unplaced = {}, {}, []
    overrides = {k: list(v) for k, v in OVERRIDES.items()}

    def claim(lib, point, how):
        if point["sed"] in claimed:
            return False
        claimed[point["sed"]] = lib["name"]
        placed[id(lib)] = (point, how)
        return True

    pending = []
    for lib in libraries:
        if lib["name"] in NYC_SYSTEMS:
            continue
        if overrides.get(lib["name"]):
            if not claim(lib, by_sed[overrides[lib["name"]].pop(0)], "override"):
                raise SystemExit("override for %r claims a taken code" % lib["name"])
            continue
        hits = by_name.get(norm(lib["name"]), [])
        if len(hits) == 1 and claim(lib, hits[0], "name"):
            continue
        pending.append(lib)
    still = []
    for lib in pending:
        entries = dir_by_name.get(norm(lib["name"]), [])
        sig = significant(lib["name"])
        if len(entries) == 1 and sig:
            d = entries[0]
            near = sorted(points, key=lambda p: metres(d["lat"], d["lng"], p["lat"], p["lng"]))[0]
            words = significant(near["name"])
            if (sig <= words or words <= sig) and words and claim(lib, near, "directory"):
                continue
        still.append(lib)
    for lib in still:
        sig = significant(lib["name"])
        county = None
        entries = dir_by_name.get(norm(lib["name"]), [])
        if len(entries) == 1:
            county = (entries[0]["county"] or "").upper()
        cands = [p for s, ps in by_sig.items() if sig and (s == sig or (s and (s <= sig or sig <= s)))
                 for p in ps if p["sed"] not in claimed and (county is None or p["county"] == county)]
        if len(cands) == 1 and claim(lib, cands[0], "words"):
            continue
        unplaced.append(lib["name"])
    return placed, unplaced


def directory_by_sed(points, directory):
    """SED code -> the directory's entry for that library: the one entry with
    the same name, else the nearest entry within 250 m whose significant words
    match. The directory is keyed by name and the point layer by code, so this
    is how a library's TYPE reaches the code the app joins on."""
    by_name = collections.defaultdict(list)
    for d in directory:
        by_name[norm(d["name"])].append(d)
    out = {}
    for p in points:
        same = by_name.get(norm(p["name"]), [])
        if len(same) == 1:
            out[p["sed"]] = same[0]
            continue
        words = significant(p["name"])
        near = [d for d in directory if metres(p["lat"], p["lng"], d["lat"], d["lng"]) <= 250]
        near = [d for d in near if words and (significant(d["name"]) <= words or words <= significant(d["name"])
                                              or len(significant(d["name"]) & words) * 2 >= len(words))]
        if len(near) == 1:
            out[p["sed"]] = near[0]
    return out


DISTRICT_WORDS = set("csd ufsd sd city central school district union free acad academy and of the "
                     "common cen sch dis".split())


def district_words(name):
    words = [w for w in norm(name).replace("ctr ", "center ").split() if w not in DISTRICT_WORDS]
    return words


def same_district(sdl, schooldist):
    """The State's 'School District Location' text and the district file's
    name agree when their first significant words agree to four letters —
    the two publishers abbreviate differently ("VAN HORNESVILLE-OWEN D. YOUNG
    CSD" against "VAN HORNSVILLE", "CTR MORICHES UFSD" against "CENTER
    MORICHES") but never name a different place first."""
    a, b = district_words(sdl), district_words(schooldist)
    return bool(a and b) and a[0][:4] == b[0][:4]


def school_district_for(point, districts):
    """The one school district this library belongs to, or None.

    TWO STATE PUBLISHERS MUST AGREE. The district polygon that contains the
    library's own point must be the district NYSED names for the library:
    either by the code (a location-coded SED code begins with its district's
    county, town and district digits) or, for the 8000000... codes that carry
    no location, by the point layer's School District Location text."""
    inside = [f for f in districts if point_in_geometry((point["lng"], point["lat"]), f["geometry"])]
    codes = sorted(set(f["properties"]["SED_CODE_1"] for f in inside if f["properties"].get("SED_CODE_1")))
    if len(codes) != 1:
        return None, "point is in %d districts %r" % (len(codes), codes)
    code = codes[0]
    names = [f["properties"]["SCHOOLDIST"] for f in inside]
    if not point["sed"].startswith("8000000") and point["sed"][:6] == code[:6]:
        return code, "code"
    if any(same_district(point["sdl"] or "", n) for n in names):
        return code, "location"
    return None, "%s is in %s but the State places it in %r" % (point["sed"], names, point["sdl"])


def sullivan_overlap(feature, drawn_features):
    """(points of the grid inside the Sullivan district, those also inside a
    drawn school district)."""
    box = bbox(feature["geometry"])
    boxes = [(bbox(f["geometry"]), f) for f in drawn_features]
    inside = shared = 0
    for i in range(OVERLAP_GRID):
        for j in range(OVERLAP_GRID):
            x = box[0] + (box[2] - box[0]) * (i + 0.5) / OVERLAP_GRID
            y = box[1] + (box[3] - box[1]) * (j + 0.5) / OVERLAP_GRID
            if not point_in_geometry((x, y), feature["geometry"]):
                continue
            inside += 1
            if any(b[0] <= x <= b[2] and b[1] <= y <= b[3] and point_in_geometry((x, y), f["geometry"])
                   for b, f in boxes):
                shared += 1
    return inside, shared


def build():
    libraries = read_sheet()
    points = [dict(p, sed=sed(p["sed"])) for p in json.load(open(POINTS))["libraries"]]
    directory = json.load(open(DIRECTORY))["libraries"]
    placed, unplaced = place(libraries, points, directory)
    entry_for = directory_by_sed(points, directory)
    districts = json.load(open(SCHOOL_DISTRICTS))["features"]

    out, drawn, refused, filled = {}, {}, [], 0
    for lib in libraries:
        people, vacant, unnamed = board(lib["seats"])
        filled += len(people)
        record = {"name": lib["name"], "chosen": SELECTION[lib["code"]]}
        if lib["name"] in NYC_SYSTEMS:
            key = NYC_SYSTEMS[lib["name"]]
            point = None
        elif id(lib) in placed:
            point = placed[id(lib)][0]
            key = point["sed"]
        else:
            continue
        entry = entry_for.get(key) if point else None
        if entry and entry.get("type"):
            record["type"] = entry["type"]
        record["board"] = people
        if vacant:
            record["vacant"] = vacant
        if unnamed:
            record["unnamed"] = unnamed
        if key in out:
            raise SystemExit("two sheet libraries on one key %s: %r and %r"
                             % (key, out[key]["name"], lib["name"]))
        out[key] = record
        if point and lib["code"] == "EP" and record.get("type") in DRAWN_TYPES:
            code, why = school_district_for(point, districts)
            if code is None:
                refused.append((lib["name"], why))
                continue
            if code in drawn:
                raise SystemExit("two drawn libraries in one school district %s: %r and %r"
                                 % (code, drawn[code], key))
            drawn[code] = key
            record["schoolDistrict"] = code

    sullivan = {}
    sullivan_feats = json.load(open(SULLIVAN_DISTRICTS))["features"]
    by_name = {f["properties"]["name"]: f for f in sullivan_feats}
    sed_by_sheet = {lib["name"]: placed[id(lib)][0] for lib in libraries if id(lib) in placed}
    for district, sheet_name in sorted(SULLIVAN.items()):
        point = sed_by_sheet[sheet_name]
        if not point_in_geometry((point["lng"], point["lat"]), by_name[district]["geometry"]):
            raise SystemExit("%s is not inside %s" % (sheet_name, district))
        sullivan[district] = point["sed"]

    drawn_features = [f for f in districts if f["properties"].get("SED_CODE_1") in drawn]
    for feature in sullivan_feats:
        inside, shared = sullivan_overlap(feature, drawn_features)
        pct = 100.0 * shared / inside if inside else 0.0
        print("overlap: %s %d of %d sampled points (%.2f%%) in a drawn school district"
              % (feature["properties"]["name"], shared, inside, pct), file=sys.stderr)
        if pct > OVERLAP_MAX_PCT:
            raise SystemExit("%s overlaps drawn school districts by %.2f%% (ceiling %.1f%%)"
                             % (feature["properties"]["name"], pct, OVERLAP_MAX_PCT))

    if len(out) < MIN_LIBRARIES:
        raise SystemExit("only %d libraries placed (floor %d)" % (len(out), MIN_LIBRARIES))
    if filled < MIN_FILLED:
        raise SystemExit("only %d filled seats (floor %d)" % (filled, MIN_FILLED))
    if len(drawn) < MIN_DRAWN:
        raise SystemExit("only %d school-district libraries drawn (floor %d)" % (len(drawn), MIN_DRAWN))
    if len(unplaced) > MAX_UNPLACED:
        raise SystemExit("%d libraries unplaced (ceiling %d): %r" % (len(unplaced), MAX_UNPLACED, unplaced))
    if refused:
        raise SystemExit("school-district control failed: %r" % refused)

    payload = {
        "_comment": "Generated by ny/scripts/build_ny_library_trustees.py from NYSED's reply to "
                    "records request " + REQUEST + "; never hand-edit.",
        "source": {
            "label": "Each library's " + str(REPORT_YEAR) + " Annual Report to the New York State "
                     "Library, Section 10 (Trustees), sent by the State Education Department",
            "reportYear": REPORT_YEAR,
            "received": RECEIVED,
        },
        "libraries": dict(sorted(out.items())),
        "sullivan": sullivan,
    }
    return payload, unplaced


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--check", action="store_true", help="fail when the committed file differs")
    args = parser.parse_args()
    payload, unplaced = build()
    text = json.dumps(payload, ensure_ascii=False, separators=(",", ":"), sort_keys=False) + "\n"
    libs = payload["libraries"]
    print("ny-library-trustees: %d libraries, %d people, %d drawn as their school district; "
          "unplaced %d %r" % (len(libs), sum(len(r["board"]) for r in libs.values()),
                              sum(1 for r in libs.values() if "schoolDistrict" in r),
                              len(unplaced), unplaced), file=sys.stderr)
    if args.check:
        current = open(OUT, encoding="utf-8").read() if os.path.exists(OUT) else ""
        if current != text:
            raise SystemExit("ny-library-trustees.json is stale: run "
                             "python3 ny/scripts/build_ny_library_trustees.py")
        return
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(text)


if __name__ == "__main__":
    main()
