#!/usr/bin/env python3
"""
Build Missouri's election-precinct file, county by county, from each election
authority's published precinct layer, for the app to read same-origin.

    python3 mo/scripts/build_mo_precincts.py            # fetch, check, write
    python3 mo/scripts/build_mo_precincts.py --check    # offline
    python3 mo/scripts/build_mo_precincts.py --watch    # have the layers changed?

NO STATE OFFICE PUBLISHES ONE MAP OF MISSOURI'S PRECINCTS. Each of the 116
election authorities keeps its own: the county clerk in most counties, and a
board of election commissioners in St. Louis County, the City of St. Louis,
Kansas City (its part in Jackson County), Jackson County outside Kansas City,
Clay and Platte (research:
/mnt/project-files/research/precinct-sources-phase2-states-2026-11-29.md).
So on Adam's "Every county" of 2026-11-29 the map is drawn from the
authorities whose precincts are published, biggest first, through the shared
module scripts/statewide_precincts.py and its CountyLayers fetcher, as
Alabama's and Wyoming's are. Jackson County is read from two layers, Kansas
City's board's and the county's, which CountyLayers takes as a list.

THE COUNTIES DRAWN, biggest first, each with the layer read, its owner and
the terms its item states (measured 2026-11-29). None names a licence.
  St. Louis County      "November 3, 2026 General Election - Precincts", the
  (29189)               St. Louis County Election Board's organisation; 1,213
                        precincts, 239 of them typed "Nonresidential
                        Precinct" (the card names those Nonresidential),
                        edited 2026-09-22.
  Jackson (29095)       Outside Kansas City, "Jackson County Precincts"
                        (layer Jackson_County_7-2023), the Jackson County,
                        Missouri GIS organisation; 647 records joined into
                        221 precincts by name, edited 2024-02-27. Inside
                        Kansas City, "Precincts 2023 view", the Kansas City
                        Board of Election Commissioners' organisation; 436
                        precincts, named "WD n PCT n" (written here "Ward n
                        Precinct n"), edited 2025-03-14. Home_Poll_Name and
                        Home_Poll_Address are not read.
  St. Charles (29183)   "ElectionGeography_public" layer 9, VotingPrecincts,
                        St. Charles County Government's organisation; 115
                        precincts, edited 2026-09-03. Its licence field holds
                        Esri's Apache licence for the solution template the
                        layer was made from.
  St. Louis city        "Precincts 2024 Standard", the City of St. Louis's
  (29510)               organisation; 207 precincts ("the standard set of
                        precincts", without special business districts),
                        edited 2025-09-08.
  Greene (29077)        "FebSampleBallot" layer 1, Voter District Outlines,
                        the layer of the Sample Ballot Map that Greene
                        County's election website (vote.greenecountymo.gov)
                        links to; 464 records joined into 118 voting
                        districts, edited 2026-10-27. location and address
                        (the polling place) are not read.
  Clay (29047)          "BallotLookup112026PL_WFL1", ballot styles for the
                        3 November 2026 election, credited "Election Board,
                        Clay County, MO" and owned by a voteclaycountymo.gov
                        account; 104 records with a precinct name joined into
                        82 precincts, edited 2026-09-21. One record names no
                        precinct and is left out by the query. POLLING_PLACE
                        and POLL_ADDRESS are not read.
  Jefferson (29099)     "Voting Precincts", Jefferson County, Missouri's
                        organisation, kept by the county clerk and the
                        assessor; 88 records, edited 2025-09-10; a
                        disclaimer of warranty and no condition. It draws
                        Kimmswick's two ward precincts as one shape (the
                        whole city) and Parkdale's three the same way, so the
                        file carries each shape once, named for all its
                        precincts ("Kimmswick W-1 or W-2"); 84 precincts.
  Jasper (29097)        "Voting Precincts", Jasper County, MO GIS's
                        organisation; 74 records joined into 69 precincts,
                        edited 2019-09-17. The Polling_ fields are not read.
  Franklin (29071)      "PRECINCT11_3_2026", the precinct layer of the
                        Franklin County Map the county's website links to;
                        35 precincts as combined for the 3 November 2026
                        election, edited 2026-10-19.
  Buchanan (29021)      "Voting Information Map_New_WFL1" layer 3, Buchanan
                        County GIS's organisation; 22 precincts, edited
                        2026-10-19. NAME (the polling place) is not read.
  Cape Girardeau        "Elections PublicView" layer 0, the county's account
  (29031)               (CapeGCoMo, which publishes its parcels and address
                        points); 221 records joined into 32 precincts by
                        number, edited 2025-02-28. PollingID is not read.

WHAT THE BUILD MEASURED (2026-11-29, from the fetch of that day):
  - Each precinct is cut to its county as the Census draws it: Franklin's map
    reaches 4.87 km2 past the county's line, Jefferson's 3.01, St. Charles's
    2.81, every other county's 1.91 km2 or less.
  - 905 pairs of precincts in one county overlap by 1 m2 or more, 1,976,291
    m2 in all, none across a county line. Jackson's 462 pairs: 288 within the
    county's map (174,170 m2), 99 within Kansas City's (3,943 m2) and 75
    where the two maps meet (244,388 m2). Cape Girardeau's 28 pairs hold
    1,073,335 m2, 896,188 of it between 25 and 22; Jefferson's 54, 242,922
    m2; Jasper's 14, 123,258 m2. Each overlap goes to the precinct whose key
    comes first; 527 overlaps the drawing leaves (28,281 m2) are trimmed.
  - Every drawn county is covered by its own precincts at 195 or more of 200
    sample points (Clay's 195, where the record that names no precinct
    lies).
  - Census 2020 blocks put 332 of the 3,601,104 people in the drawn counties
    in no precinct (Jefferson 225, Clay 93, Buchanan 9, St. Charles 5), every
    block within 1.7 km of a precinct.
  - At a point in St. Louis County (38.64950,-90.32370) the file and the
    Election Board's layer both answer HAD012, 243 m inside its line; in
    Kansas City (39.03900,-94.58000) both answer Ward 6 Precinct 24, 36 m
    inside; in Greene County (37.20900,-93.29230) both answer 9B, 211 m
    inside; in Jackson County outside Kansas City (39.09110,-94.41550) both
    answer Blue 04-05, 88 m inside. 38.57920,-92.17350 is in Cole County,
    which is not drawn.
  - 2,634 precincts, 3.2 MB, 0.64 MB gzipped; mean area 6.01 km2, median
    0.91. The 11 hold 3,601,104 of Missouri's 6,154,913 people (58.5%).

NOT DRAWN: the other 104 counties. An ArcGIS search over Missouri on
2026-11-29 of every item titled as precincts, voting districts, wards or
elections, and per county for the largest, found:
  - Boone: the county's precinct layers carry a licence agreement that
    allows internal use only and forbids distribution without the county's
    written consent, so it is left out.
  - Platte and Cass: only cities' layers (Parkville; Raymore and Belton).
  - Pettis: a layer from an account whose organisation the search does not
    name, so whose map it is cannot be said.
  - Greene's Senate and legislative districts are on the county's own map
    server; no other county's precinct layer was found.
They are in the mo-voting-precincts gap record and the letter candidates file
(/mnt/project-files/letters/least-complete-states-letter-candidates.md).
"""

import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts"))

import statewide_precincts as sp  # noqa: E402

CROSS_OVERLAPS = 0   # pairs of precincts in two counties overlapping by 1 m2 or more, after the cut
SAME_OVERLAPS = 905  # pairs in one county

A = "Shape__Area"
DEGREES = 1e8
AGO = "https://services%s.arcgis.com/%s/arcgis/rest/services/%s"
LAYERS = {
    # St. Louis County Board of Election Commissioners, 3 November 2026
    "29189": {"layer": AGO % ("6", "wkbq75VVf2MvUvs7", "11_3_2026_Precincts/FeatureServer/0"),
              "out_fields": "precinct,pct_type", "measure": A},
    # Jackson County outside Kansas City (the county's GIS), and Kansas City
    # inside Jackson County (the Kansas City Board of Election Commissioners)
    "29095": [
        {"tag": "county", "layer": AGO % ("3", "4LOAHoFXfea6Y3Et", "Jackson_County_Precincts/FeatureServer/0"),
         "out_fields": "Precinct", "measure": A, "measure_scale": DEGREES},
        {"tag": "kc", "layer": AGO % ("3", "Ayu3EsYWkD5ZwKLW", "Precincts_2023_view/FeatureServer/22"),
         "out_fields": "Precinct,Name"},
    ],
    "29183": {"layer": AGO % ("1", "YuFpgTDhSxjvnQtm",
                              "ElectionGeography_public_892c9ac2e9d74748b3dd7b83efb79489/FeatureServer/9"),
              "out_fields": "precinctid", "measure": A},
    "29510": {"layer": AGO % ("6", "HZXbCkpCSqbGd0vK", "Precincts_2024_Standard/FeatureServer/0"),
              "out_fields": "Precinct", "measure": A},
    "29077": {"layer": AGO % ("6", "E1lZOgrJSlHhpKQQ", "FebSampleBallot/FeatureServer/1"),
              "out_fields": "votedist", "measure": A},
    "29047": {"layer": AGO % ("3", "kJEeRPrdQ0Y3Jq8x", "BallotLookup112026PL_WFL1/FeatureServer/0"),
              "out_fields": "PRECINCT_NAME", "measure": A, "where": "PRECINCT_NAME <> ''"},
    "29099": {"layer": AGO % ("1", "Ur3TPhgM56qvxaar", "Voting_Precincts/FeatureServer/0"),
              "out_fields": "Precinct,PrecinctCode", "measure": A},
    "29097": {"layer": AGO % ("6", "f6278XvXrNz6PmsX", "Voting_Precincts/FeatureServer/0"),
              "out_fields": "Precinct", "measure": A},
    "29071": {"layer": AGO % ("7", "HM4C7tGF5KT34U6h", "PRECINCT11_3_2026/FeatureServer/0"),
              "out_fields": "PRECINCT", "measure": A},
    "29021": {"layer": AGO % ("2", "wTcQ72xtx5Lnk2YJ", "Voting_Information_Map_New_WFL1/FeatureServer/3"),
              "out_fields": "PRECINCTID", "measure": A},
    "29031": {"layer": AGO % ("2", "lrno2vk99ZWWXL1M", "Elections_PublicView/FeatureServer/0"),
              "out_fields": "Precinct_N", "measure": A},
}


SOURCES = {
    "29021": "From Buchanan County's layer of its voting precincts.",
    "29031": "From Cape Girardeau County's layer of its voting districts.",
    "29047": ("From the Clay County Board of Election Commissioners' layer of its precincts "
              "for the 3 November 2026 election."),
    "29071": "From Franklin County's layer of its precincts for the 3 November 2026 election.",
    "29077": "From the sample ballot map on Greene County's election website.",
    "29095": ("Inside Kansas City from the Kansas City Board of Election Commissioners' layer "
              "of the city's precincts; in the rest of the county from Jackson County's layer of "
              "its precincts."),
    "29097": "From Jasper County's layer of its voting precincts.",
    "29099": ("From Jefferson County's layer of its voting precincts, which the county clerk "
              "and the county assessor keep."),
    "29183": "From St. Charles County's layer of its voting precincts.",
    "29189": ("From the St. Louis County Board of Election Commissioners' layer of its "
              "precincts for the 3 November 2026 election."),
    "29510": "From the City of St. Louis's layer of its 2024 precincts.",
}


def _t(v):
    if v is None:
        return None
    if isinstance(v, float) and v.is_integer():
        v = int(v)
    s = re.sub(r"\s+", " ", str(v)).strip()
    return s or None


def _kc(p):
    m = re.match(r"^WD (\d+) PCT (\d+)$", _t(p.get("Name")) or "")
    if not m:
        sp.fail(SPEC, "a Kansas City record whose name is not 'WD n PCT n': %r" % p.get("Name"))
    return None, "Ward %s Precinct %s" % m.groups()


# Jefferson County's layer draws each of these cities' ward precincts as the
# whole city, so the precincts share one shape and the line between them is
# not drawn; the file carries the shape once, named for all of them
JEFFERSON_SHARED = {
    "Kimmswick W-1": "Kimmswick W-1 or W-2", "Kimmswick W-2": "Kimmswick W-1 or W-2",
    "Parkdale W-1": "Parkdale W-1, W-2 or W-3", "Parkdale W-2": "Parkdale W-1, W-2 or W-3",
    "Parkdale W-3": "Parkdale W-1, W-2 or W-3",
}


def _jefferson(p):
    name = _t(p.get("Precinct"))
    if name in JEFFERSON_SHARED:
        return None, JEFFERSON_SHARED[name]
    return _t(p.get("PrecinctCode")), name


def _stlco(p):
    kind = _t(p.get("pct_type"))
    if kind not in ("Voting Precinct", "Nonresidential Precinct"):
        sp.fail(SPEC, "a St. Louis County precinct of an unknown type: %r" % kind)
    return _t(p.get("precinct")), "Nonresidential" if kind == "Nonresidential Precinct" else None


NAMING = {
    "29189": _stlco,
    "29095/county": lambda p: (None, _t(p.get("Precinct"))),
    "29095/kc": _kc,
    "29183": lambda p: (_t(p.get("precinctid")), None),
    "29510": lambda p: (None, _t(p.get("Precinct"))),
    "29077": lambda p: (_t(p.get("votedist")), None),
    "29047": lambda p: (None, _t(p.get("PRECINCT_NAME"))),
    "29099": _jefferson,
    "29097": lambda p: (None, _t(p.get("Precinct"))),
    "29071": lambda p: (None, _t(p.get("PRECINCT"))),
    "29021": lambda p: (_t(p.get("PRECINCTID")), None),
    "29031": lambda p: (_t(p.get("Precinct_N")), None),
}


def read(props):
    g = props.get("_county")
    k = "%s/%s" % (g, props["_tag"]) if props.get("_tag") else g
    if k not in NAMING:
        sp.fail(SPEC, "no reader for %s" % k)
    num, name = NAMING[k](props)
    if not num and not name:
        sp.fail(SPEC, "a record in %s with no precinct number or name: %r" % (k, props))
    out = {"key": "%s:%s" % (k, num or name), "countyFips": g, "_measure": props.get("_area")}
    if num:
        out["number"] = num
    if name:
        out["name"] = name
    if props.get("_edited"):
        out["edited"] = props["_edited"][:10]
    return out


SPEC = sp.Spec(
    tag="mo",
    label="build_mo_precincts",
    layer=None,
    user_agent="districtry/1.0 (+https://districtry.com/mo/)",
    out_fields="",
    expect=2634,
    expect_counties=115,
    counties_drawn=LAYERS,
    state_bbox={"minLng": -95.78, "minLat": 35.99, "maxLng": -89.09, "maxLat": 40.62},
    read=read,
    out_file="mo-precincts.json",
    multipart_records=992,
    union_parts=True,
    pace=1.0,
    interval="4",
    required=("key", "countyFips"),
    card_claims=tuple(SOURCES[g] for g in sorted(SOURCES)) + (
        "It draws the precincts of 10 of Missouri's 114 counties and the City of St. Louis",),
    fetcher=sp.CountyLayers(LAYERS),
    clip_to_county=True,
    trim_drawn=True,
    resolve=lambda feats, counties: sp.resolve_overlaps(
        SPEC, feats, counties, CROSS_OVERLAPS, SAME_OVERLAPS),
)

if __name__ == "__main__":
    sp.main(SPEC, __doc__)
