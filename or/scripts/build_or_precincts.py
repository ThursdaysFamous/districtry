#!/usr/bin/env python3
"""
Build Oregon's election-precinct file, county by county, from each county's
own published precinct layer, for the app to read same-origin.

    python3 or/scripts/build_or_precincts.py            # fetch, check, write
    python3 or/scripts/build_or_precincts.py --check    # offline
    python3 or/scripts/build_or_precincts.py --watch    # have the layers changed?

NO STATE OFFICE PUBLISHES ONE MAP OF OREGON'S PRECINCTS. Each county clerk
keeps the county's (research:
/mnt/project-files/research/precinct-sources-phase2-states-2026-11-29.md).
So on Adam's "Every county" of 2026-11-29 the map is drawn from the counties
that publish their own, biggest first, through the shared module
scripts/statewide_precincts.py and its CountyLayers fetcher, as Arizona's,
Florida's, Colorado's and Pennsylvania's are.

THE COUNTIES DRAWN, each read from a layer the county (for Lane, the Lane
Geographic Data Consortium) publishes, with the terms the layer's item
states (the ArcGIS account or county server named, measured 2026-11-29),
biggest county first:
  Multnomah (41051)     "Elections_PrecinctSplits_2024", account Multnomah
                        County Maps; 300 precinct splits joined into 110
                        precincts by their Precinct field. Some splits cross
                        themselves, so each part is repaired on its own and
                        the parts unioned (union_parts). No terms are named.
                        (Metro's RLIS "Voter Precincts" layer also holds the
                        three Portland-area counties, under the RLIS Open
                        Database licence; it is not read.)
  Washington (41067)    "ElectionGeography_public" layer 1, account Washington
                        County, Oregon; 245 records joined into 145 precincts.
                        No terms are named.
  Clackamas (41005)     "Voter Precincts", account Clackamas County GIS
                        (CCGIS); 119 precincts. The layer also has two records
                        numbered 0 (Oswego Lake and the Willamette), which are
                        not read. Terms: as is, no warranty.
  Lane (41039)          "Election_Precinct__Public", account Lane Geographic
                        Data Consortium (LGDC); 66 precincts, each a number.
                        No terms are named.
  Marion (41047)        "Election Precincts", account Marion County Oregon;
                        118. Terms: "Open Data", not a legal record or survey.
  Jackson (41029)       "Voting_Precincts" on Jackson County's own map server;
                        57 records joined into 50 precincts, read by number
                        only (two pieces of one precinct carry no name). Its
                        item asks for credit to "Jackson County Elections and
                        Jackson County GIS in any subsequent works derived
                        from its data", which the card prints.
  Deschutes (41017)     "Voting Precinct", account Deschutes County; 56
                        records joined into 50. No terms are named.
  Douglas (41019)       "DCOR_Precinct_2021" layer 114, account Douglas
                        County, OR, described as the precincts from the 2020
                        redistricting; 29, last edited 2022-02-22, so the card
                        says "as drawn in 2021". No terms are named.
  Yamhill (41071)       "Election Precincts", account Yamhill County; 23. No
                        terms are named.
  Polk (41053)          "Precinct" in Klop_core on Polk County's own map
                        server; 17 records joined into 16. Its "On-Line Data
                        License Agreement" allows "read-only access to the
                        Product by other persons through the means of the
                        Internet" where Polk's disclaimer is shown, which the
                        card prints word for word; its sections 2.2(b) and 5
                        limit copies and distribution without the county's
                        written consent. Adam chose on 2026-11-29 to use it
                        with the disclaimer.
  Klamath (41035)       "County Voting Precincts" in KC_Precincts, Klamath
                        County GIS Department; 52 records joined into 45.
                        Terms: "For Reference Only".
  Clatsop (41007)       "Precincts" in Political_boundaries, account Clatsop
                        County Oregon GIS; 53 records joined into 25. Terms: a
                        disclaimer that the county is not responsible for
                        errors or misuse.
  Tillamook (41057)     "Voting Precincts", account Tillamook County AGOL; 29.
                        No terms are named.
  Union (41061)         "Voter Precincts", account unioncounty_jasonfouts in
                        Union County's organisation (which keeps its name
                        private), the same account that publishes the county's
                        zoning, tax code and clerk layers, and the precinct
                        layer in the county's own "Clerk" map; 19, last edited
                        2023-10-18. No terms are named.
  Crook (41013)         layer 0 of OpenData/Boundary_Group on Crook County's
                        own map server; 17. Terms: no warranty, for reference.
  Hood River (41027)    "Voting Precincts", account Hood River County GIS; 13.
                        No terms are named.

WHAT THE BUILD MEASURED (2026-11-29, from the fetch of that day):
  - Each precinct is cut to its county as the Census draws it, because the
    counties' maps reach past their lines: Klamath's by 17.17 km2, Douglas's
    by 9.84 km2, Clackamas's by 4.84 km2, Clatsop's by 4.54 km2, Lane's by
    3.59 km2, Union's by 3.55 km2 and every other county's by less than 2 km2.
  - 335 pairs of precincts in one county overlap by 1 m2 or more, 1,810,854
    m2 in all (Union's the most, 1,200,098 m2 in 24 pairs, the largest
    743,682 m2 between its precincts 7 and 15; Lane's 727 and 1890 share
    260,985 m2), none across a county line; 190 overlaps the drawing leaves
    (2,228 m2) are trimmed.
  - Joining a precinct's parts as one list of polygons and repairing the list
    whole dropped ground where parts cross themselves: Multnomah's 5202 lost
    one of its 17 splits, and 2,870 people in 61 blocks fell in no precinct.
    Unioning the parts, each repaired first, leaves 6.
  - The county file carries water no precinct covers: 17.2% of Clatsop (the
    Columbia's mouth and the Pacific shore), 17.3% of Tillamook and 2.2% of
    Lane (the Pacific shore and bays). Hood River's layer draws no precinct
    over 643.8 km2 of the county's forested south (46.6% of the county),
    where 14 people live. Those four counties get floors of their own; every
    other drawn county is covered by its own precincts at 200 sample points
    to at least the general 97%.
  - Census 2020 blocks put 127 people in 9 blocks in no precinct: 74 in two
    blocks on Tillamook's shore (Tillamook's own layer answers nothing at
    -123.9517,45.43899, the block with 42), 16 in one Clackamas block whose
    point lies in the area Clackamas numbers 0, 14 in Hood River's south, and
    9 in Lane, 8 in Douglas and 6 in Multnomah, each one block at the edge of
    the county's map. Nobody in the other ten counties.
  - The State Capitol is in Marion's precinct 310, 33 m inside its line, and
    Marion's own layer answers 310 there.
  - 874 precincts, 4.1 MB, 0.98 MB gzipped; mean area 102.78 km2, median
    4.83. The 16 counties hold 3,506,746 of Oregon's 4,237,256 people (82.8%).

NOT DRAWN: the other 20 counties, none of which publishes a precinct layer
an ArcGIS search by name and by the county's outline found on 2026-11-29:
Baker, Benton, Columbia, Coos, Curry, Gilliam, Grant, Harney, Jefferson,
Josephine, Lake, Lincoln, Linn, Malheur, Morrow, Sherman, Umatilla, Wallowa,
Wasco and Wheeler. A "VotingPrecincts" layer over Umatilla's ground (account
ian.freel, no organisation, described as "heavily modified from the original
layer") is not a county publication and is not read. They are in the
or-precincts gap record and the letter candidates file
(/mnt/project-files/letters/least-complete-states-letter-candidates.md).
"""

import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts"))

import statewide_precincts as sp  # noqa: E402

CROSS_OVERLAPS = 0   # pairs of precincts in two counties overlapping by 1 m2 or more, after the cut
SAME_OVERLAPS = 335  # pairs in one county

A = "Shape__Area"
LAYERS = {
    "41005": {"layer": "https://services3.arcgis.com/I2eWXOndpF9m8oKC/arcgis/rest/services/"
                       "Voter_Precincts/FeatureServer/0",
              "out_fields": "PREC", "measure": A,
              # PREC 0 is Oswego Lake and the Willamette River, not a precinct
              "where": "PREC <> 0"},
    "41007": {"layer": "https://services8.arcgis.com/l89P2qlKPxgrFDLw/arcgis/rest/services/"
                       "Political_boundaries/FeatureServer/1",
              "out_fields": "Precinct_Number,Precinct_Name"},
    "41013": {"layer": "https://gis.crookcountyor.gov/server/rest/services/OpenData/"
                       "Boundary_Group/MapServer/0",
              "out_fields": "precinct"},
    "41017": {"layer": "https://services1.arcgis.com/znO8Hz1SuVVohYhZ/arcgis/rest/services/"
                       "Voting_Precinct/FeatureServer/0",
              "out_fields": "PRECINCT", "measure": A},
    "41019": {"layer": "https://services6.arcgis.com/nxEeSkbuddqUS9zv/arcgis/rest/services/"
                       "DCOR_Precinct_2021/FeatureServer/114",
              "out_fields": "PrecinctName,Comment", "measure": A},
    "41027": {"layer": "https://services7.arcgis.com/xtfQPw7zwSRPkcfN/arcgis/rest/services/"
                       "Voting_Precincts_Configured/FeatureServer/0",
              "out_fields": "VotingPrec", "measure": A},
    "41029": {"layer": "https://jcportal.jacksoncountyor.gov/server/rest/services/"
                       "AdministrativeBoundary/Voting_Precincts/MapServer/0",
              "out_fields": "PrecinctNumber,PrecinctName"},
    "41035": {"layer": "https://services.arcgis.com/H6Mh1bySxR4oHx6x/arcgis/rest/services/"
                       "KC_Precincts/FeatureServer/1",
              "out_fields": "PRECINCT_"},
    "41039": {"layer": "https://services3.arcgis.com/NbWCmkRTtvyr63CT/arcgis/rest/services/"
                       "Election_Precinct__Public/FeatureServer/0",
              "out_fields": "election_precinct_number", "measure": A},
    "41047": {"layer": "https://services1.arcgis.com/sYGZnQPdJ0azuLyn/arcgis/rest/services/"
                       "ElectionPrecincts/FeatureServer/0",
              "out_fields": "Precinct", "measure": A},
    "41051": {"layer": "https://services5.arcgis.com/x7DNZL1YqNQVNykA/arcgis/rest/services/"
                       "Elections_PrecinctSplits_2024/FeatureServer/0",
              "out_fields": "Precinct,Split", "measure": A},
    "41053": {"layer": "https://maps.co.polk.or.us/arcserv2/rest/services/Klop_core/"
                       "Precinct/FeatureServer/0",
              "out_fields": "precinct"},
    "41057": {"layer": "https://services3.arcgis.com/JnnlTIrcZLzs7d68/arcgis/rest/services/"
                       "Voting_Precincts/FeatureServer/0",
              "out_fields": "PRECINCT,PRECNAME", "measure": A},
    "41061": {"layer": "https://services8.arcgis.com/2u6YTNFrXNL3rusb/arcgis/rest/services/"
                       "Precincts/FeatureServer/0",
              "out_fields": "Precinct", "measure": A},
    "41067": {"layer": "https://services1.arcgis.com/LX1Oq2Zzv8CmxRHo/arcgis/rest/services/"
                       "ElectionGeography_public/FeatureServer/1",
              "out_fields": "precinctid,county", "measure": A},
    "41071": {"layer": "https://services6.arcgis.com/toubSXwoan3LMhOW/arcgis/rest/services/"
                       "Election_Precincts/FeatureServer/0",
              "out_fields": "precinct22", "measure": A},
}

# What the card says each county's map is; build and --check refuse when the
# card no longer says it.
SOURCES = {
    "41005": "From Clackamas County's layer of its voter precincts.",
    "41007": "From Clatsop County's layer of its precincts.",
    "41013": "From Crook County's layer of its precincts.",
    "41017": "From Deschutes County's layer of its voting precincts.",
    "41019": "From Douglas County's layer of its precincts as drawn in 2021.",
    "41027": "From Hood River County's layer of its voting precincts.",
    "41029": ("From Jackson County's layer of its voting precincts, credited to Jackson County "
              "Elections and Jackson County GIS."),
    "41035": "From Klamath County's layer of its voting precincts.",
    "41039": "From the Lane Geographic Data Consortium's layer of Lane County's election precincts.",
    "41047": "From Marion County's layer of its election precincts.",
    "41051": "From Multnomah County's layer of its precinct splits, joined into whole precincts.",
    "41053": ("From Polk County's layer of its precincts. The information provided by Polk County, "
              "Oregon has been developed to support county business. This product is for "
              "informational purposes and may not have been prepared for, or be suitable for "
              "legal, engineering, or surveying purposes. Polk County is not responsible for "
              "possible errors, omissions, misuse, or misinterpretation."),
    "41057": "From Tillamook County's layer of its voting precincts.",
    "41061": "From Union County's layer of its voter precincts.",
    "41067": "From Washington County's layer of its voting precincts.",
    "41071": "From Yamhill County's layer of its election precincts.",
}


def _t(v):
    if v is None:
        return None
    if isinstance(v, float) and v.is_integer():
        v = int(v)
    s = re.sub(r"\s+", " ", str(v)).strip()
    return s or None


# county -> (number, name) as the county writes them
NAMING = {
    "41005": lambda p: (_t(p.get("PREC")), None),
    "41007": lambda p: (_t(p.get("Precinct_Number")), _t(p.get("Precinct_Name"))),
    "41013": lambda p: (_t(p.get("precinct")), None),
    "41017": lambda p: (_t(p.get("PRECINCT")), None),
    "41019": lambda p: (_t(p.get("PrecinctName")), _t(p.get("Comment"))),
    "41027": lambda p: (_t(p.get("VotingPrec")), None),
    # two pieces of Jackson's precinct 39 carry its number and no name, so
    # Jackson's precincts are read by number alone
    "41029": lambda p: (_t(p.get("PrecinctNumber")), None),
    "41035": lambda p: (_t(p.get("PRECINCT_")), None),
    "41039": lambda p: (_t(p.get("election_precinct_number")), None),
    "41047": lambda p: (_t(p.get("Precinct")), None),
    "41051": lambda p: (_t(p.get("Precinct")), None),
    "41053": lambda p: (_t(p.get("precinct")), None),
    "41057": lambda p: (_t(p.get("PRECINCT")), _t(p.get("PRECNAME"))),
    "41061": lambda p: (_t(p.get("Precinct")), None),
    "41067": lambda p: (_t(p.get("precinctid")), None),
    "41071": lambda p: (_t(p.get("precinct22")), None),
}


def read(props):
    g = props.get("_county")
    if g not in NAMING:
        sp.fail(SPEC, "no reader for county %s" % g)
    if g == "41067" and _t(props.get("county")) != "Washington":
        sp.fail(SPEC, "a Washington record names another county: %r" % (props,))
    num, name = NAMING[g](props)
    if not num:
        sp.fail(SPEC, "a record in county %s with no precinct number: %r" % (g, props))
    out = {"key": "%s:%s" % (g, num), "number": num, "countyFips": g, "_measure": props.get("_area")}
    if name:
        out["name"] = name
    if props.get("_edited"):
        out["edited"] = props["_edited"][:10]
    return out


SPEC = sp.Spec(
    tag="or",
    label="build_or_precincts",
    layer=None,
    user_agent="districtry/1.0 (+https://districtry.com/or/)",
    out_fields="",
    expect=874,
    expect_counties=36,
    counties_drawn=LAYERS,
    state_bbox={"minLng": -124.57, "minLat": 41.99, "maxLng": -116.46, "maxLat": 46.30},
    read=read,
    out_file="or-precincts.json",
    multipart_records=339,
    union_parts=True,
    pace=1.0,
    interval="4",
    required=("key", "number", "countyFips"),
    card_claims=tuple(SOURCES[g] for g in sorted(SOURCES)) + (
        "It draws the precincts of 16 of Oregon's 36 counties",),
    fetcher=sp.CountyLayers(LAYERS),
    # Each floor is five points below the share of that county's sample the
    # build measured on 2026-11-29 (in brackets). The county file carries the
    # county's water (the Columbia, the Pacific shore, bays), which no
    # precinct covers, and Hood River's layer draws no precinct over 644 km2
    # of the county's forested south (the share of the county file outside
    # every precinct after the colon).
    tiling_floor_by_county={
        "41007": 0.78,  # Clatsop (0.835): 17.2%
        "41027": 0.50,  # Hood River (0.550): 46.6%
        "41039": 0.91,  # Lane (0.965): 2.2%
        "41057": 0.71,  # Tillamook (0.765): 17.3%
    },
    clip_to_county=True,
    trim_drawn=True,
    resolve=lambda feats, counties: sp.resolve_overlaps(
        SPEC, feats, counties, CROSS_OVERLAPS, SAME_OVERLAPS),
)

if __name__ == "__main__":
    sp.main(SPEC, __doc__)
