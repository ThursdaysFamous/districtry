#!/usr/bin/env python3
"""
Build Wyoming's election-precinct file, county by county, from each county's
own published precinct layer, for the app to read same-origin.

    python3 wy/scripts/build_wy_precincts.py            # fetch, check, write
    python3 wy/scripts/build_wy_precincts.py --check    # offline
    python3 wy/scripts/build_wy_precincts.py --watch    # have the layers changed?

NO STATE OFFICE PUBLISHES ONE MAP OF WYOMING'S PRECINCTS. Each county clerk
keeps the county's (research:
/mnt/project-files/research/precinct-sources-phase2-states-2026-11-29.md).
So on Adam's "Every county" of 2026-11-29 the map is drawn from the counties
that publish their own, biggest first, through the shared module
scripts/statewide_precincts.py and its CountyLayers fetcher, as Arizona's,
Florida's, Colorado's, Pennsylvania's and Oregon's are.

THE COUNTIES DRAWN, each read from a layer the county publishes, with the
terms the layer's item states (the ArcGIS account or county server named,
measured 2026-11-29), biggest county first. None names a licence.
  Laramie (56021)       layer 0 ("Precincts") of administrative_restricted_CLK
                        on the Cheyenne and Laramie County GIS Cooperative's
                        map server (maps.clcgisc.com), the service the city
                        ward builder reads Cheyenne's wards from (its layer
                        1); 43 records joined into 42 precincts (4-3 in two),
                        each record dated, the latest 2022-09-15 (the server
                        gives no layer date). The service's copyright line
                        names the Cooperative; no terms are named.
  Natrona (56025)       layer 0 ("Precincts") of County_Elections/
                        Precincts_2018 on the Natrona Regional Geospatial
                        Cooperative's map server, credited to the Natrona
                        County Clerk and the Natrona County Elections
                        Department and described as "The Precinct boundaries
                        for the 2026 elections"; 61 records joined into 46
                        precincts, the latest record edited 2026-07-01 (the
                        server gives no layer date). Its address and polling
                        place fields are not read.
  Campbell (56005)      "County Precincts", layer 7 of
                        CampbellCountyWY_BeaconUpdated, account
                        SG_CampbellCountyWY in Campbell County GIS's
                        organisation; 57 records joined into 37 precincts.
                        Each record carries its own date (LASTUPDATE), which
                        the card gives; the layer's date moves every night.
                        Its polling place, phone and party committee fields
                        are not read.
  Fremont (56013)       "VOTER PRECINCTS", layer 270, account chip1951, which
                        publishes Fremont County's hub, parcels, roads and
                        fire districts, described as "Fremont County Voter
                        Precincts"; 32, each a name that carries its number
                        (Arapahoe 8-1), read by name.
  Sheridan (56033)      "District Precinct Boundaries with Labels for Sheridan
                        Wyoming view", account rimmell, which publishes
                        Sheridan County's GIS hub and election maps; the
                        county's own "Election Ballot Viewer" map (edited
                        2026-11-04) shows this layer. 32 precincts numbered
                        as 0101 (and one 0101s). Its fields keep the Census
                        2010 names; NAME10 holds polling place names and is
                        not read.
  Teton (56039)         "precinct2022", layer 1 of WY_Teton_Voter_Precincts_
                        view, Teton County (WY) Emergency Management; 18
                        records, 17 precincts and the split 02 of 01-05,
                        which the card shows as a part. Terms: as is.
  Uinta (56041)         "Precints", account gawelling, which publishes Uinta
                        County's zoning, parcels and roads and the county's
                        own "Uinta County Voting Precincts 2026" map; 21
                        records joined into 14. Its Location field is not
                        read.
  Carbon (56007)        "Election Precincts", account CarbonCountyWYGIS; 29,
                        each a name that carries its number (LEO 6-1). Two
                        pairs share a district_precinct (ENCAMPMENT 12-1-0 and
                        12-1-1 OUTSIDE, MEDICINE BOW 7-1 and 7-1-2), so the
                        name is the key.
  Washakie (56043)      "Voter Precincts", layer 2 of
                        WashakieCountyWY_BeaconUpdated, account
                        SG_WashakieCountyWY; 9 records joined into 5 precincts,
                        numbered district-precinct (5-1 to 5-3 are Worland's
                        wards; four of the five records of 5-5 are small
                        slivers). Republished every night, so no date shown.
  Hot Springs (56017)   "Precincts & Polling Place", layer 22 of
                        HotSpringsCountyWY_BeaconUpdated, account
                        SG_HotSpringsWY; 5 precincts. The layer's other 8
                        records are polling places and their electioneering
                        buffers, left out by the query, and its poll_place
                        field is not read. Republished every night, so no
                        date shown.

WHAT THE BUILD MEASURED (2026-11-29, from the fetch of that day):
  - Each precinct is cut to its county as the Census draws it, because the
    counties' maps reach past their lines: Fremont's by 12.64 km2, Hot
    Springs's by 5.13 km2, Carbon's by 2.58 km2, Washakie's by 2.27 km2 and
    every other county's by less than 2 km2.
  - 107 pairs of precincts in one county overlap by 1 m2 or more, 3,167,720 m2
    in all (Carbon's the most, 2,786,993 m2 in 42 pairs, the largest 505,522
    m2 between ELK MOUNTAIN 9-1 and SARATOGA 11-2 OUTSIDE; Washakie's 3-1 and
    5-5 share 347,376 m2), none across a county line; 77 overlaps the drawing
    leaves (15,580 m2) are trimmed.
  - Every drawn county is covered by its own precincts at all 200 sample
    points.
  - Census 2020 blocks put 16 people in one block in Casper in no precinct;
    Natrona's own layer answers nothing at that block's point
    (-106.30544,42.84266). Nobody in the other nine counties.
  - The State Capitol is in Laramie's precinct 1-3, 264 m inside its line,
    and the Cooperative's layer answers 1-3 there. In downtown Casper
    (42.84940,-106.32530) the file and Natrona's own layer both answer
    precinct 1-2, 416 m inside its line.
  - 260 precincts, 1.7 MB, 0.42 MB gzipped; mean area 430.00 km2, median
    5.63. The ten counties hold 368,272 of Wyoming's 576,851 people (63.8%).

NOT DRAWN: the other 13 counties. An ArcGIS search of every item titled or
tagged as precincts or voting districts over Wyoming, and of each county
organisation's election items, on 2026-11-29 found no county precinct layer
for Sweetwater, Albany, Park, Lincoln, Converse, Goshen, Big Horn, Sublette,
Platte, Johnson, Crook, Weston or Niobrara. (Laramie's layer was found on
the Cooperative's own map server, not in that search.) Sweetwater: only the City of Green River's layer of the city's own precincts
(2023). Lincoln: "PrecinctRoads" holds no precinct shapes. Weston: a
"WestonViewer_Voting" layer of 10 voting districts last edited 2016-05-25,
not read. They are in the wy-precincts gap record and the letter candidates
file (/mnt/project-files/letters/least-complete-states-letter-candidates.md).
"""

import os
import re
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts"))

import statewide_precincts as sp  # noqa: E402

CROSS_OVERLAPS = 0   # pairs of precincts in two counties overlapping by 1 m2 or more, after the cut
SAME_OVERLAPS = 107  # pairs in one county

A = "Shape__Area"
AGO = "https://services%s.arcgis.com/%s/arcgis/rest/services/%s"
LAYERS = {
    "56005": {"layer": AGO % ("3", "4bXlKnUVV4OdWWbc", "CampbellCountyWY_BeaconUpdated/FeatureServer/7"),
              "out_fields": "PRECINCTNU,LASTUPDATE", "measure": A},
    "56007": {"layer": AGO % ("1", "qEJ3hgR2R81AFChw", "Election_Precincts/FeatureServer/0"),
              "out_fields": "name,district_precinct"},
    "56013": {"layer": AGO % ("8", "rlGvD2ZEQWYJHMZp", "VOTER_PRECINCTS/FeatureServer/270"),
              "out_fields": "Precincts", "measure": A},
    "56017": {"layer": AGO % ("5", "pEpADGtGAxLth6gk", "HotSpringsCountyWY_BeaconUpdated/FeatureServer/22"),
              "out_fields": "precinct,name", "measure": A,
              # the layer also draws each polling place ("pplace") and the
              # electioneering buffer round it ("buffer"), which are not precincts
              "where": "precinct NOT IN ('buffer', 'pplace')"},
    # the layer the city ward builder reads Cheyenne's wards from (its layer 1)
    "56021": {"layer": "https://maps.clcgisc.com/server/rest/services/administrative_restricted_CLK/"
                       "administrative_restricted_CLK/FeatureServer/0",
              "out_fields": "precinct,last_edited_date", "measure": A},
    "56025": {"layer": "https://maps.casperwy.gov/nrgisc/rest/services/County_Elections/"
                       "Precincts_2018/MapServer/0",
              "out_fields": "PRECINCT"},
    "56033": {"layer": AGO % ("5", "V4b98G4pSkzvUam9",
                              "District_Precinct_Boundaries_with_Labels_for_Sheridan_Wyoming_view/FeatureServer/0"),
              "out_fields": "VTDST10_1"},
    "56039": {"layer": AGO % ("9", "6ukHJ1QHS9lvQoRO", "WY_Teton_Voter_Precincts_view/FeatureServer/1"),
              "out_fields": "precinct,split", "measure": A},
    "56041": {"layer": AGO % ("", "3lhSvleboHW33hAj", "Precints/FeatureServer/0"),
              "out_fields": "PRECINT", "measure": A},
    "56043": {"layer": AGO % ("6", "ZaepYkZEwJCIdB2c", "WashakieCountyWY_BeaconUpdated/FeatureServer/2"),
              "out_fields": "WardNo,PrecinctNo,DistrictNo", "measure": A},
}

SOURCES = {
    "56005": "From Campbell County's layer of its precincts.",
    "56007": "From Carbon County's layer of its election precincts.",
    "56013": "From Fremont County's layer of its voter precincts.",
    "56017": "From Hot Springs County's layer of its precincts.",
    "56021": ("From the Cheyenne and Laramie County GIS Cooperative's layer of Laramie "
              "County's precincts."),
    "56025": ("From the Natrona County Clerk's layer of the county's precincts for the 2026 "
              "elections."),
    "56033": "From Sheridan County's layer of its precincts, which numbers each one.",
    "56039": "From Teton County Emergency Management's layer of Teton County's voter precincts.",
    "56041": "From Uinta County's layer of its voting precincts.",
    "56043": "From Washakie County's layer of its voter precincts.",
}


# Layers the county's Beacon site republishes every night, so the layer's edit
# date is the night's and says nothing about the precincts: no date is shown
BEACON = ("56017", "56043")


def _t(v):
    if v is None:
        return None
    if isinstance(v, float) and v.is_integer():
        v = int(v)
    s = re.sub(r"\s+", " ", str(v)).strip()
    return s or None


def _washakie(p):
    # District 5's wards are Worland's precincts 1 to 3; its rural precinct 5
    # and District 3's precinct 1 carry no ward (blank or 0)
    d, w, n = _t(p.get("DistrictNo")), _t(p.get("WardNo")), _t(p.get("PrecinctNo"))
    if not d or not n or w not in (None, "0", n):
        sp.fail(SPEC, "a Washakie record reads differently: %r" % (p,))
    return "%s-%s" % (d, n), None, None


def _teton(p):
    num, split = _t(p.get("precinct")), _t(p.get("split"))
    return num, None, ("%s-%s" % (num, split) if split else None)


# county -> (number, name, part) as the county writes them; a county whose
# name carries the number (Carbon's LEO 6-1, Fremont's Arapahoe 8-1) is read
# by name alone
NAMING = {
    "56005": lambda p: (_t(p.get("PRECINCTNU")), None, None),
    # two names share district_precinct 12-01 (Encampment 12-1-0 and
    # 12-1-1 Outside) and two 07-01 (Medicine Bow 7-1 and 7-1-2)
    "56007": lambda p: (None, _t(p.get("name")), None),
    "56013": lambda p: (None, _t(p.get("Precincts")), None),
    "56017": lambda p: (_t(p.get("precinct")), _t(p.get("name")), None),
    "56021": lambda p: (_t(p.get("precinct")), None, None),
    "56025": lambda p: (_t(p.get("PRECINCT")), None, None),
    "56033": lambda p: (_t(p.get("VTDST10_1")), None, None),
    "56039": _teton,
    "56041": lambda p: (_t(p.get("PRECINT")), None, None),
    "56043": _washakie,
}


def read(props):
    g = props.get("_county")
    if g not in NAMING:
        sp.fail(SPEC, "no reader for county %s" % g)
    num, name, part = NAMING[g](props)
    if not (num or name):
        sp.fail(SPEC, "a record in county %s with no precinct number or name: %r" % (g, props))
    out = {"key": "%s:%s" % (g, part or num or name), "countyFips": g,
           "_measure": props.get("_area")}
    if num:
        out["number"] = num
    if name:
        out["name"] = name
    if part:
        out["part"] = part
    dated = props.get({"56005": "LASTUPDATE", "56021": "last_edited_date"}.get(g, ""))
    if dated:
        # Campbell and Laramie date each precinct (the card's editedBy "precinct")
        out["edited"] = time.strftime("%Y-%m-%d", time.gmtime(dated / 1000))
    elif g not in BEACON and props.get("_edited"):
        out["edited"] = props["_edited"][:10]
    return out


SPEC = sp.Spec(
    tag="wy",
    label="build_wy_precincts",
    layer=None,
    user_agent="districtry/1.0 (+https://districtry.com/wy/)",
    out_fields="",
    expect=260,
    expect_counties=23,
    counties_drawn=LAYERS,
    state_bbox={"minLng": -111.06, "minLat": 40.99, "maxLng": -104.05, "maxLat": 45.01},
    read=read,
    out_file="wy-precincts.json",
    multipart_records=47,
    # Campbell and Laramie date each record, and the parts of one precinct can differ
    part_latest=("edited",),
    union_parts=True,
    pace=1.0,
    interval="4",
    required=("key", "countyFips"),
    card_claims=tuple(SOURCES[g] for g in sorted(SOURCES)) + (
        "It draws the precincts of 10 of Wyoming's 23 counties",),
    fetcher=sp.CountyLayers(LAYERS),
    clip_to_county=True,
    trim_drawn=True,
    resolve=lambda feats, counties: sp.resolve_overlaps(
        SPEC, feats, counties, CROSS_OVERLAPS, SAME_OVERLAPS),
)

if __name__ == "__main__":
    sp.main(SPEC, __doc__)
