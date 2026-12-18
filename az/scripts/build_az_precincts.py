#!/usr/bin/env python3
"""
Build Arizona's election-precinct file, county by county, from each county's
own published precinct layer, for the app to read same-origin.

NO STATE OFFICE PUBLISHES ONE MAP OF ARIZONA'S PRECINCTS (research:
/mnt/project-files/research/precinct-sources-phase2-states-2026-11-29.md),
so on Adam's "Every county" of 2026-11-29 the map is drawn from the counties
that publish their own, biggest first, through the shared module
scripts/statewide_precincts.py and its CountyLayers fetcher. Everything after
the fetch is the code every statewide precinct file goes through.

THE COUNTIES DRAWN, each read from a layer the county itself publishes (the
ArcGIS organisation named, measured 2026-11-29):
  Maricopa (04013)  "Maricopa County Voting Precincts (2026-)", Maricopa
                    County Enterprise GIS (item owner MaricopaElectionsGIS);
                    956 precincts.
  Pima (04019)      "Districts - Voter Precincts" in the county's GISOpenData
                    Boundaries service on gisdata.pima.gov; 265 precincts,
                    numbered without names.
  Yavapai (04025)   "Election Districts" (Election_Districts_2024), Yavapai
                    County ArcGIS Organization; 57 precincts, EFFECTIVE_YEAR
                    2024 on every one.
  Mohave (04015)    "Voting Precincts 2024", Mohave County Arizona GIS; 24
                    precincts, numbered 201 to 224.
  Coconino (04005)  "County Voting Precincts", CoconinoCountyGIS; 56 precincts
                    (Flagstaff's sixteen are each named "FLAGSTAFF").
  Cochise (04003)   "Cochise County Election Precincts (2022)", Cochise County
                    GIS; 55 precincts.
  Navajo (04017)    "Vote Precincts", Navajo County (older maps are separate
                    services, '22-'23 and before); 19 precincts, read where
                    ToDate is empty so a retired one never ships.
  Gila (04007)      "GilaPrecincts_2022_12", Gila County, Arizona; 39
                    precincts.
  Graham (04009)    the Voting Precinct layer of Graham County's Voting map
                    ("based on 2012 data", its description says); 23 precincts.
  Greenlee (04011)  "Voter Precincts" (VoterPrecinct2282024), published by a
                    Greenlee County account (aadams_greenleeco); 6 precincts
                    in 14 parts, each part a record (3.1 to 3.4 are Clifton's),
                    and each part is drawn and named as the county names it.
That is 1,508 precincts and precinct parts in 10 of the 15 counties, which
held 6,388,000 of the state's 7,151,502 people in 2020 (89%).

NOT DRAWN, each searched for on ArcGIS Online by name and on the web
(2026-11-29) with no layer found from the county: Pinal (whose treasurer's
site answers this project's client with HTTP 403), Yuma, Apache, Santa Cruz
and La Paz. The layers found for those counties were published by a campaign
group's account (TPActionGIS's "Super Chase Precincts") or by individual
accounts outside any county, and are not read. Each county is on the letter
candidates list.

EACH PRECINCT IS CUT TO ITS COUNTY'S CENSUS OUTLINE (clip_to_county), because
the counties' own lines do not meet: before the cut, 72 pairs of precincts in
two counties overlapped, and some layers reach past the county's own line.
MEASURED on the build of 2026-11-29, the cut took
Cochise 1.35 km2, Coconino 5.49, Gila 2.28, Graham 4.18, Greenlee 1.84,
Maricopa 6.29, Mohave 31.26, Navajo 0.48, Pima 2.17 and Yavapai 1.69; after it
no precinct overlaps one in another county (CROSS_OVERLAPS), 85 pairs within a
county overlapped by 1,888,503 m2 in all and were resolved (SAME_OVERLAPS),
and simplifying to 4 metres left 81 small overlaps (1,440 m2) for trim_drawn
to remove. The shipped file is 5,218,986 bytes, 1,413,270 gzipped.

THE CARD names each precinct as its county numbers and names it, names the
county's layer, and gives the layer's own edit date (Pima's service is a map
service with no edit date for the layer, so its card gives the date the
county last edited that precinct).
"""

import datetime
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts"))

import statewide_precincts as sp  # noqa: E402

CROSS_OVERLAPS = 0   # pairs of precincts in two counties overlapping by 1 m2 or more, after the cut
SAME_OVERLAPS = 85   # pairs in one county

LAYERS = {
    "04003": {"layer": "https://services6.arcgis.com/Yxem0VOcqSy8T6TE/arcgis/rest/services/"
                       "Ele_Precinct2022/FeatureServer/0",
              "out_fields": "prct_num,prct_name"},
    "04005": {"layer": "https://services1.arcgis.com/Rlvx5g8pKeK13apH/arcgis/rest/services/"
                       "Voting_Precincts/FeatureServer/0",
              "out_fields": "VOTENUM,VOTENAME", "measure": "Shape__Area"},
    "04007": {"layer": "https://services1.arcgis.com/PEZ16KoOWXoETFQ5/arcgis/rest/services/"
                       "GilaPrecincts_2022_12/FeatureServer/0",
              "out_fields": "COUNTYFP10,PrecinctNum,NAME20", "measure": "Shape__Area"},
    "04009": {"layer": "https://services.arcgis.com/rr5PkYU3R3HXxyDH/arcgis/rest/services/"
                       "Voting_WFL1/FeatureServer/3",
              "out_fields": "Precinct_Number,Precinct_ENR,ENR", "measure": "Shape__Area"},
    "04011": {"layer": "https://services3.arcgis.com/RUEfB1MgvBVnXMHq/arcgis/rest/services/"
                       "VoterPrecinct2282024/FeatureServer/0",
              "out_fields": "PPartName,County,District", "measure": "Shape__Area"},
    "04013": {"layer": "https://services.arcgis.com/ykpntM6e3tHvzKRJ/arcgis/rest/services/"
                       "Maricopa_County_Voting_Precincts_(2026_)/FeatureServer/0",
              "out_fields": "BdVal,PctNum,DistrictFullName"},
    "04015": {"layer": "https://services7.arcgis.com/lmLFfg1NId9XINIK/arcgis/rest/services/"
                       "Voting_Precincts_2023/FeatureServer/0",
              "out_fields": "VOTE,NAME", "measure": "Shape__Area"},
    # the layer is in degrees: an area of 0.148 would round to nothing
    "04017": {"layer": "https://services.arcgis.com/cghC2lEIpJ2TRrs5/arcgis/rest/services/"
                       "VotePrecincts/FeatureServer/10",
              "out_fields": "PrecinctNumber,PrecinctName,ToDate", "where": "ToDate IS NULL",
              "measure": "Shape__Area", "measure_scale": 1e8},
    "04019": {"layer": "https://gisdata.pima.gov/arcgis1/rest/services/GISOpenData/"
                       "Boundaries/MapServer/8",
              "out_fields": "PRECINCT,last_edited_date", "measure": "Shape.STArea()"},
    "04025": {"layer": "https://services1.arcgis.com/BajuNXbtZNiBKFkx/ArcGIS/rest/services/"
                       "Election_Districts_2024_WFL1/FeatureServer/0",
              "out_fields": "PRECINCT,PREC_NUM,PRECID_NAME,EFFECTIVE_YEAR",
              "measure": "Shape__Area"},
}

# What the card says each county's map is; build and --check refuse when the
# card no longer says it.
SOURCES = {
    "04003": "From Cochise County's layer of its 2022 election precincts.",
    "04005": "From Coconino County's layer of its voting precincts.",
    "04007": "From Gila County's layer of its precincts as of December 2022, the date in "
             "the layer's name.",
    "04009": "From the voting precinct layer of Graham County's map of voting places, "
             "which says it is based on 2012 data.",
    "04011": "From Greenlee County's layer of its voter precincts, drawn in parts: each "
             "part is a piece of the precinct the county numbers separately.",
    "04013": "From the Maricopa County Elections Department's layer of the voting "
             "precincts in use from 2026.",
    "04015": "From Mohave County's layer of its voting precincts for 2024.",
    "04017": "From Navajo County's layer of its current voting precincts.",
    "04019": "From the voter precincts layer in Pima County's open data.",
    "04025": "From Yavapai County's layer of its election precincts, in effect from 2024.",
}


def _day(ms):
    return datetime.datetime.fromtimestamp(ms / 1000.0, datetime.timezone.utc).strftime("%Y-%m-%d")


def _text(v):
    return str(v).strip() if v is not None and str(v).strip() != "" else None


def _number_and_name(g, p):
    """(number, name, part) as the county writes them; None where it has none."""
    if g == "04013":
        full = _text(p.get("DistrictFullName")) or ""
        if not full.endswith(" Voting Precinct") or int(p["BdVal"]) != p.get("PctNum"):
            sp.fail(SPEC, "a Maricopa record reads differently: %r" % (p,))
        return _text(p["BdVal"]), full[:-len(" Voting Precinct")], None
    if g == "04019":
        return _text(p.get("PRECINCT")), None, None
    if g == "04025":
        num, name = p.get("PREC_NUM"), _text(p.get("PRECINCT"))
        if p.get("PRECID_NAME") != "%s - %s" % (num, name) or str(p.get("EFFECTIVE_YEAR")) != "2024":
            sp.fail(SPEC, "a Yavapai record reads differently: %r" % (p,))
        return _text(num), name, None
    if g == "04015":
        return _text(p.get("VOTE")), _text(p.get("NAME")), None
    if g == "04005":
        return _text(p.get("VOTENUM")), _text(p.get("VOTENAME")), None
    if g == "04003":
        return _text(p.get("prct_num")), _text(p.get("prct_name")), None
    if g == "04017":
        return _text(p.get("PrecinctNumber")), _text(p.get("PrecinctName")), None
    if g == "04007":
        if p.get("COUNTYFP10") != "007":
            sp.fail(SPEC, "a Gila record names another county: %r" % (p,))
        return _text(p.get("PrecinctNum")), _text(p.get("NAME20")), None
    if g == "04009":
        num, name = p.get("Precinct_Number"), _text(p.get("ENR"))
        if p.get("Precinct_ENR") != "%03d %s" % (num, name):
            sp.fail(SPEC, "a Graham record reads differently: %r" % (p,))
        return _text(num), name, None
    if g == "04011":
        part = _text(p.get("PPartName")) or ""
        if p.get("County") != "04011" or "." not in part:
            sp.fail(SPEC, "a Greenlee record reads differently: %r" % (p,))
        return part.split(".")[0], _text(p.get("District")), part
    sp.fail(SPEC, "no reader for county %s" % g)


def read(props):
    g = props.get("_county")
    num, name, part = _number_and_name(g, props)
    out = {"key": "%s:%s" % (g, part or num), "number": num, "countyFips": g,
           "_measure": props.get("_area")}
    if name:
        out["name"] = name
    if part:
        out["part"] = part
    edited = props.get("_edited") or (
        _day(props["last_edited_date"]) if props.get("last_edited_date") else None)
    if edited:
        out["edited"] = edited[:10]
    return out


SPEC = sp.Spec(
    tag="az",
    label="build_az_precincts",
    layer=None,
    user_agent="districtry/1.0 (+https://districtry.com/az/)",
    out_fields="",
    expect=1508,
    expect_counties=15,
    counties_drawn=LAYERS,
    state_bbox={"minLng": -114.82, "minLat": 31.33, "maxLng": -109.04, "maxLat": 37.01},
    read=read,
    out_file="az-precincts.json",
    pace=1.0,
    interval="4",
    required=("key", "number", "countyFips", "edited"),
    card_claims=tuple(SOURCES[g] for g in sorted(SOURCES)) + (
        "It draws the precincts of 10 of Arizona's 15 counties",),
    fetcher=sp.CountyLayers(LAYERS),
    clip_to_county=True,
    trim_drawn=True,
    resolve=lambda feats, counties: sp.resolve_overlaps(
        SPEC, feats, counties, CROSS_OVERLAPS, SAME_OVERLAPS),
)

if __name__ == "__main__":
    sp.main(SPEC, __doc__)
