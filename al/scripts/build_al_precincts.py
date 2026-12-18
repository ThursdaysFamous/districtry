#!/usr/bin/env python3
"""
Build Alabama's election-precinct file, county by county, from each county's
published precinct layer, for the app to read same-origin.

    python3 al/scripts/build_al_precincts.py            # fetch, check, write
    python3 al/scripts/build_al_precincts.py --check    # offline
    python3 al/scripts/build_al_precincts.py --watch    # have the layers changed?

NO STATE OFFICE PUBLISHES ONE MAP OF ALABAMA'S PRECINCTS. Each county's board
of registrars keeps the county's (research:
/mnt/project-files/research/precinct-sources-phase2-states-2026-11-29.md).
So on Adam's "Every county" of 2026-11-29 the map is drawn from the counties
whose precincts are published, biggest first, through the shared module
scripts/statewide_precincts.py and its CountyLayers fetcher, as Wyoming's and
Oregon's are.

THE COUNTIES DRAWN, biggest first, each with the layer read, its owner and
the terms its item states (measured 2026-11-29). None names a licence.
  Mobile (01097)        "VoterPrecincts", layer 3 of Political_Boundaries_of_
                        Mobile_County, the Mobile County Commission's
                        organisation, described as the authoritative source
                        for all election data, for public use; 80 voting
                        districts numbered 1 to 80, edited 2025-01-30. The
                        county's newer elections service on its own server
                        (gis.mobilecountyal.gov) is disallowed by its
                        robots.txt. PollingName and Address are not read.
  Madison (01089)       "Precincts_2026", the City of Madison's organisation;
                        all 79 of Madison County's precincts (the same 79
                        numbers as Keet's copy), edited 2026-04-20. Address
                        and PlaceNam are not read.
  Baldwin (01003)       "AL05_Precincts" in Keet Consulting Services'
                        organisation (account maps_apps); 63 precincts, edited
                        2026-02-18. Baldwin County's own layer ("Precinct
                        Map_WFL1", 2023-10-17) holds its Census 2020 voting
                        districts (49), not its current precincts.
  Shelby (01117)        "VoterPrecinct2026" (layer VoterPrecincts_with_
                        VotingCenter_addresses), account jcrowell@shelbyal.com,
                        from the county's GIS production database; 38
                        precincts, edited 2026-11-02. VotingCenter and Name are
                        not read.
  Lee (01081)           "Voting Precincts" (layer ElectoralDistricts_Voting_
                        Precincts), the Lee County Commission GIS
                        organisation; 25 precincts, edited 2026-10-29. NAME,
                        Address and City are not read.
  Houston (01069)       "AL38_Precincts", layer 9 of Houston_otherlayers_gdb,
                        Keet's; 27 precincts, edited 2023-04-12. NAME (the
                        polling place) is not read.
  Lauderdale (01077)    "AL41_precinct_part_polygons", Keet's; 96 records with
                        a shape joined into 32 precincts (two records of
                        00114 carry no shape and are left out by the query),
                        edited 2026-07-31. The PP fields (polling place) are
                        not read.
  Elmore (01051)        "VotingPrecinctsNEW", layer 1 of the Elmore County GIS
                        organisation's Elmore_County_Voting_Locations___
                        Precincts; 29 precincts, edited 2025-04-03. Three
                        unnumbered records lie inside precinct 0331, where the
                        county's own Voting_Precincts map service also answers
                        0331, and are left out by the query.
  Russell (01113)       "AL57_Precincts", Keet's; 17 precincts, edited
                        2022-12-27.
  Dale (01045)          "AL26_Precincts", Keet's; 18 precincts, edited
                        2022-12-20.
  Pike (01109)          "PikeCountyALPrecinctsRDOct23", the Pike County
                        Communications District's organisation (the county's
                        911 district); 34 precincts, edited 2023-10-24.
Keet Consulting Services is the private firm that keeps the voter address
and precinct files of those five counties; no county office publishes their
precincts, and Adam chose on 2026-11-29 to use a contractor's copy where no
government copy exists. Their cards name the firm and give the copy's date
as the copy's (editedBy "copy").

WHAT THE BUILD MEASURED (2026-11-29, from the fetch of that day):
  - Each precinct is cut to its county as the Census draws it: Shelby's map
    reaches 1.79 km2 past the county's line, Baldwin's 0.99 km2, every other
    county's less than 0.3 km2.
  - 175 pairs of precincts in one county overlap by 1 m2 or more, 527,578 m2
    in all (Madison's 121 pairs the most, 291,772 m2, the largest 53,505 m2
    between 14 and 13; Lauderdale's 00011 and 00109 share 171,028 m2), none
    across a county line; 88 overlaps the drawing leaves (4,197 m2) are
    trimmed.
  - Every drawn county but Baldwin is covered by its own precincts at all
    200 sample points; Baldwin at 173, because the county file carries its
    share of Mobile Bay and Perdido Bay (17.3% of it), which no precinct
    covers, so it keeps a floor of its own.
  - Census 2020 blocks put nobody in the 11 counties in no precinct.
  - At a point in Madison County (34.73040,-86.58610) the file and the City
    of Madison's layer both answer precinct 4, 895 m inside its line; in
    Mobile County (30.69070,-88.04200) both answer 43, and in Houston County
    (31.22320,-85.39050) the file and Keet's layer both answer 0037. The State
    Capitol is in Montgomery County, which is not drawn.
  - 442 precincts, 2.6 MB, 0.68 MB gzipped; mean area 55.07 km2, median
    36.08. The 11 counties hold 1,862,255 of Alabama's 5,024,279 people
    (37.1%).

NOT DRAWN: the other 56 counties. An ArcGIS search over Alabama on
2026-11-29 of every item titled or tagged as precincts, voting districts,
beats or VTDs, and per county of every item titled as precincts, voting,
elections, wards, beats or polling, found:
  - Tuscaloosa: the county's precinct layers say "Any further distribution
    of this data requires the permission of Tuscaloosa County", so it is
    left out.
  - Montgomery: the county's map server (gis.mc-ala.org) reset the
    connection for robots.txt three times, which reads as disallow.
  - Morgan: Keet's own server (web2.kcsgis.com) failed certificate
    verification for robots.txt, which reads as disallow.
  - Jefferson: the county's map server (jccgis.jccal.org) lists no precinct
    layer; its only precinct items are a consultant's of 2020 and cities'.
  - Autauga and Bullock: layers from accounts whose organisation the search
    does not name, so whose map it is cannot be said. Greene: its 2010
    voting districts.
  - No precinct layer for the rest.
They are in the al-precincts gap record and the letter candidates file
(/mnt/project-files/letters/least-complete-states-letter-candidates.md).
"""

import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts"))

import statewide_precincts as sp  # noqa: E402

CROSS_OVERLAPS = 0   # pairs of precincts in two counties overlapping by 1 m2 or more, after the cut
SAME_OVERLAPS = 175  # pairs in one county

A = "Shape__Area"
AGO = "https://services%s.arcgis.com/%s/arcgis/rest/services/%s"
KEET = "1", "zy9BjwmbzZfnd8kx"
LAYERS = {
    "01097": {"layer": AGO % ("2", "dJHAcAx6kccDBtM6", "Political_Boundaries_of_Mobile_County/FeatureServer/3"),
              "out_fields": "DISTRICT"},
    "01089": {"layer": AGO % ("3", "x30BNDiAn8ea61Vv", "2026_Precincts/FeatureServer/0"),
              "out_fields": "PrecNum", "measure": A},
    "01003": {"layer": AGO % (KEET + ("AL05_Precincts_gdb_02122026/FeatureServer/0",)),
              "out_fields": "Precinct", "measure": A},
    "01117": {"layer": AGO % ("7", "rlLdOn8r3xxx5WJs", "VoterPrecinct2023/FeatureServer/0"),
              "out_fields": "Precinct"},
    "01081": {"layer": AGO % ("5", "swomwLs3iGyK80EW", "Voting_Precincts/FeatureServer/1"),
              "out_fields": "PRECINCTID"},
    "01069": {"layer": AGO % (KEET + ("Houston_otherlayers_gdb/FeatureServer/9",)),
              "out_fields": "Precinct", "measure": A},
    "01077": {"layer": AGO % (KEET + ("lauderdale_precinct_parts_gdb/FeatureServer/0",)),
              "out_fields": "Precinct", "measure": "SHAPE__Area",
              # two of precinct 00114's twelve parts carry no shape (2026-11-29)
              "where": "SHAPE__Area IS NOT NULL"},
    "01051": {"layer": AGO % ("9", "F8Xig6Pjld0x0gpn",
                              "Elmore_County_Voting_Locations___Precincts/FeatureServer/1"),
              "out_fields": "DISTRICT", "measure": A,
              # three unnumbered records lie inside precinct 0331, which the
              # county's own Voting_Precincts map service also draws there
              "where": "DISTRICT IS NOT NULL"},
    "01113": {"layer": AGO % (KEET + ("AL57_VAM_Layers_gdb/FeatureServer/7",)),
              "out_fields": "Precinct", "measure": A},
    "01045": {"layer": AGO % (KEET + ("AL26_VAM_Layers_gdb/FeatureServer/7",)),
              "out_fields": "Precinct", "measure": A},
    "01109": {"layer": AGO % ("7", "HugTCvhyQ1Yngrdc",
                              "Pike_County_AL_Precincts_Oct_2023/FeatureServer/121"),
              "out_fields": "Precinct_2020", "measure": A},
}

# Keet Consulting Services is a private firm that keeps these counties'
# voter address and precinct files; Adam chose on 2026-11-29 to use its
# copies where no government office publishes the county's precincts
KEET_COUNTIES = ("01003", "01069", "01077", "01113", "01045")
_KEET = ("From the copy of %s County's precincts that Keet Consulting Services, a private "
         "firm that keeps the county's voter address files, publishes; no county office "
         "publishes one.")
SOURCES = {
    "01097": "From the Mobile County Commission's layer of the county's voting districts.",
    "01089": "From the City of Madison's layer of Madison County's 2026 precincts.",
    "01003": _KEET % "Baldwin",
    "01117": "From Shelby County's layer of its 2026 voter precincts.",
    "01081": "From the Lee County Commission's layer of the county's voting precincts.",
    "01069": _KEET % "Houston",
    "01077": _KEET % "Lauderdale",
    "01051": "From Elmore County's layer of its voting precincts.",
    "01113": _KEET % "Russell",
    "01045": _KEET % "Dale",
    "01109": "From the Pike County Communications District's layer of the county's precincts.",
}

FIELD = {g: v["out_fields"] for g, v in LAYERS.items()}


def _t(v):
    if v is None:
        return None
    if isinstance(v, float) and v.is_integer():
        v = int(v)
    s = re.sub(r"\s+", " ", str(v)).strip()
    return s or None


def read(props):
    g = props.get("_county")
    if g not in FIELD:
        sp.fail(SPEC, "no reader for county %s" % g)
    num = _t(props.get(FIELD[g]))
    if not num:
        sp.fail(SPEC, "a record in county %s with no precinct number: %r" % (g, props))
    out = {"key": "%s:%s" % (g, num), "countyFips": g, "number": num,
           "_measure": props.get("_area")}
    if props.get("_edited"):
        out["edited"] = props["_edited"][:10]
    return out


SPEC = sp.Spec(
    tag="al",
    label="build_al_precincts",
    layer=None,
    user_agent="districtry/1.0 (+https://districtry.com/al/)",
    out_fields="",
    expect=442,
    expect_counties=67,
    counties_drawn=LAYERS,
    state_bbox={"minLng": -88.48, "minLat": 30.14, "maxLng": -84.88, "maxLat": 35.01},
    read=read,
    out_file="al-precincts.json",
    multipart_records=64,
    union_parts=True,
    pace=1.0,
    interval="4",
    required=("key", "countyFips"),
    card_claims=tuple(SOURCES[g] for g in sorted(SOURCES)) + (
        "It draws the precincts of 11 of Alabama's 67 counties",),
    fetcher=sp.CountyLayers(LAYERS),
    # Five points below the share of the county's sample the build measured
    # on 2026-11-29 (in brackets); the county file carries Baldwin's share of
    # Mobile Bay and Perdido Bay, which no precinct covers
    tiling_floor_by_county={
        "01003": 0.81,  # Baldwin (0.865)
    },
    clip_to_county=True,
    trim_drawn=True,
    resolve=lambda feats, counties: sp.resolve_overlaps(
        SPEC, feats, counties, CROSS_OVERLAPS, SAME_OVERLAPS),
)

if __name__ == "__main__":
    sp.main(SPEC, __doc__)
