#!/usr/bin/env python3
"""
Build Florida's election-precinct file, county by county, from each county's
own published precinct layer, for the app to read same-origin.

    python3 fl/scripts/build_fl_precincts.py            # fetch, check, write
    python3 fl/scripts/build_fl_precincts.py --check    # offline
    python3 fl/scripts/build_fl_precincts.py --watch    # have the layers changed?

NO STATE OFFICE PUBLISHES ONE MAP OF FLORIDA'S PRECINCTS. Each county's
Supervisor of Elections keeps the county's precincts and sends a map of them
to the Division of Elections, which publishes no statewide layer of them
(research: /mnt/project-files/research/precinct-sources-phase2-states-2026-11-29.md).
So on Adam's "Every county" of 2026-11-29 the map is drawn from the counties
that publish their own, biggest first, through the shared module
scripts/statewide_precincts.py and its CountyLayers fetcher, as Arizona's is.

THE COUNTIES DRAWN, each read from a layer the county or its Supervisor of
Elections publishes (the ArcGIS organisation or account named, measured
2026-11-29):
  Miami-Dade (12086)   "Precinct", Miami-Dade County, Florida (owner
                       MDPublisher); 757 precincts, numbered without names.
  Broward (12011)      "Broward County Voter Precincts 2026", Broward County
                       GIS, overwritten on 15 June 2026 with the Supervisor of
                       Elections' changes; 346 precincts.
  Palm Beach (12099)   "Precincts" (Precincts_2026), Palm Beach County GIS;
                       812 numbered precincts. Its 813th record, numbered
                       NP, is 3,170 km2 in 118 pieces: the Everglades, Lake
                       Okeechobee, the sea and every other piece of the
                       county outside the 812. The layer does not say what
                       NP stands for, and it is not read as a precinct.
  Hillsborough (12057) "HCSOE_2026_Precincts", published in Hillsborough
                       County's ArcGIS organisation by a Supervisor of
                       Elections account (matthew.mchugh.soe) from the
                       Supervisor's own download; 446 precincts.
  Orange (12095)       "Precincts" (OCSOE_Precincts), the Orange County SOE
                       organisation: the boundaries adopted by the county
                       commission on 2 June 2026 (Resolution 2026-M-23), in
                       effect for elections after 4 June 2026; 263 precincts.
  Pinellas (12103)     "Pinellas_VotingPrecinct", Pinellas County eGIS, the
                       Supervisor of Elections' 2026 precincts; 288.
  Volusia (12127)      "Election Precincts", County of Volusia; 156 precincts
                       in 220 parts, each part a record the county letters
                       (210A, 210B), drawn and named as the county names it.
  Osceola (12097)      "Osceola County Voter Precincts", account OsceolaGIS
                       (organisation not public), last edited 18 September
                       2024; 141 precincts in 175 records.
  Leon (12073)         "Precincts" in the Supervisor of Elections' current
                       districts service on Leon County's intervector server;
                       137 precincts in 141 records.
  Alachua (12001)      "Voting Precincts", Alachua County Board of County
                       Commissioners; 63 precincts.
  St. Johns (12109)    "PRECINCT_12109", account sjcsoegis (organisation not
                       public); 55 precincts.
  Highlands (12055)    "Voting Precinct", Highlands County Board of County
                       Commissioners; 37 precincts in 38 records. The layer
                       also prints each polling place's street address, which
                       is never read.
  Putnam (12107)       "Voting Precincts", account putnam.opendata (its hub
                       layer; organisation not public); 37 precincts in 38
                       records.
  Sumter (12119)       "Voting Precincts", Sumter County BOCC GIS; 33
                       precincts. The layer's NAME is each precinct's polling
                       place, so it is not printed as the precinct's name.
  Nassau (12089)       "SOE Precinct Boundary", Nassau County Florida GIS; 18
                       precincts.

The fifteen hold 12,168,060 of Florida's 21,538,187 people (56.5%, Census
2020).

WHAT THE BUILD MEASURED (2026-11-29, from the fetch of that day):
  - Each precinct is cut to its county as the Census draws it, because the
    counties' maps reach past their lines: Miami-Dade's by 123.16 km2, two
    pieces over the Atlantic of 62 and 60 km2, Leon's by 3.22 km2, Volusia's
    by 2.36 km2, Hillsborough's by 2.17 km2 and every other county's by less
    than 1.5 km2.
  - Leon's precinct 9000 (6,480 m2) lies wholly inside its precinct 5207,
    whose outline has no hole for it, so `resolve` cuts it out of 5207 before
    the shared step gives out the overlaps (which would give 5207 all of it,
    its key coming first). The build stops if another county's map holds a
    precinct inside another.
  - 635 pairs of precincts in one county overlap by 1 m2 or more, 202,520 m2
    in all, none across a county line; 337 overlaps the drawing leaves
    (7,921 m2) are trimmed.
  - The county file carries each county's water, which the counties' maps
    leave out of every precinct, and Broward's and Palm Beach's maps leave
    out their Everglades: 66.4% of Broward in the county file, 57.5% of
    Pinellas, 51.4% of Palm Beach, 19.3% of Hillsborough, 18.2% of St.
    Johns, 11.7% of Volusia and 7.8% of Nassau lie in no precinct, so those
    seven get floors of their own. Census 2020 blocks put 1,481 people in
    Palm Beach outside every numbered precinct (inside its NP record), 603
    in Broward, 526 of them in a 0.14 km2 piece of North Lauderdale that the
    layer leaves out (its own query at that point returns nothing), and 18
    in Hillsborough; nobody in the other twelve counties.

NOT DRAWN YET: the other 52 counties. Searched 2026-11-29 on ArcGIS Online by
name and inside each county's box: Duval, Lee, Polk, Brevard, Pasco,
Sarasota, Manatee, Collier, Marion and Lake have no layer found from the
county. The Supervisor of Elections sites of Duval, Lee and Polk (and of
Hillsborough and Pinellas, whose maps came from their counties) answer this
project's reader with HTTP 403. Seminole's layer (SEM_Voter_Precincts) says
it is the precincts as of 2022, drawn for internal planning, and is not
read. Each county with no map is on the letter candidates list (gap
fl-precincts).
"""

import datetime
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts"))

import statewide_precincts as sp  # noqa: E402

CROSS_OVERLAPS = 0   # pairs of precincts in two counties overlapping by 1 m2 or more, after the cut
SAME_OVERLAPS = 635  # pairs in one county

# a layer published in degrees has areas well under one, which the
# fingerprint's whole units would round to nothing
DEGREES = 1e8

LAYERS = {
    "12001": {"layer": "https://services1.arcgis.com/MiBZ4u97DWldovjI/arcgis/rest/services/"
                       "Voting_Precincts/FeatureServer/0",
              "out_fields": "PRECINCT", "measure": "Shape__Area"},
    "12011": {"layer": "https://services.arcgis.com/JMAJrTsHNLrSsWf5/arcgis/rest/services/"
                       "VoterPrecincts2026/FeatureServer/3",
              "out_fields": "PRECINCT", "measure": "Shape__Area", "measure_scale": DEGREES},
    "12055": {"layer": "https://services2.arcgis.com/xEhz4K4uxbjGXOPE/arcgis/rest/services/"
                       "Voting_Precinct_(agol)/FeatureServer/3",
              "out_fields": "CombndPCT", "measure": "Shape__Area"},
    "12057": {"layer": "https://services.arcgis.com/apTfC6SUmnNfnxuF/arcgis/rest/services/"
                       "HCSOE_2026_Precincts/FeatureServer/0",
              "out_fields": "PRECINCT", "measure": "Shape__Area"},
    "12073": {"layer": "https://intervector.leoncountyfl.gov/intervector/rest/services/MapServices/"
                       "SOE_DistrictsCurrent_D_WM/MapServer/0",
              "out_fields": "PRECINCT,LASTCHG", "measure": "Shape_Area"},
    "12086": {"layer": "https://services.arcgis.com/8Pc9XBTAsYuxx9Ny/arcgis/rest/services/"
                       "Precinct_gdb/FeatureServer/0",
              "out_fields": "ID", "measure": "Shape__Area"},
    "12089": {"layer": "https://services5.arcgis.com/F73IhFZbCCYUexxB/arcgis/rest/services/"
                       "SOE_Precinct_Boundary/FeatureServer/19",
              "out_fields": "PRECINCT", "measure": "Shape__Area"},
    "12095": {"layer": "https://services8.arcgis.com/KROpZDerJ9MICPIU/arcgis/rest/services/"
                       "OCSOE_Precincts/FeatureServer/0",
              "out_fields": "Precinct", "measure": "Shape__Area", "measure_scale": DEGREES},
    "12097": {"layer": "https://services6.arcgis.com/9zKHLCgIwu2HFA5O/arcgis/rest/services/"
                       "Osceola_County_Voter_Precincts/FeatureServer/4",
              "out_fields": "Precinct", "measure": "Shape__Area"},
    "12099": {"layer": "https://services1.arcgis.com/ZWOoUZbtaYePLlPw/arcgis/rest/services/"
                       "PRECINCTS/FeatureServer/0",
              "out_fields": "PRECINCT", "measure": "Shape__Area", "measure_scale": DEGREES,
              "where": "PRECINCT <> 'NP'"},
    "12103": {"layer": "https://services.arcgis.com/f5HgUpxURgEzTccH/arcgis/rest/services/"
                       "Pinellas_VotingPrecinct_view/FeatureServer/0",
              "out_fields": "PRECINCTID", "measure": "SHAPE__Area"},
    "12107": {"layer": "https://services1.arcgis.com/YZc1OyqL6jbIOeOv/arcgis/rest/services/"
                       "Voting_Precincts/FeatureServer/0",
              "out_fields": "PRECINCTID", "measure": "Shape__Area"},
    "12109": {"layer": "https://services.arcgis.com/1H6r6pdNYrwylBWv/arcgis/rest/services/"
                       "PRECINCT_12109/FeatureServer/0",
              "out_fields": "PRECINCT", "measure": "Shape__Area"},
    "12119": {"layer": "https://services8.arcgis.com/FTrtUCmxaVKdPC5e/arcgis/rest/services/"
                       "Voting_Precincts/FeatureServer/0",
              "out_fields": "PRECINCTID,COUNTY", "measure": "Shape__Area"},
    "12127": {"layer": "https://maps5.vcgov.org/arcgis/rest/services/Open_Data/"
                       "Open_Data_2/FeatureServer/10",
              "out_fields": "Precinct_Number,Precinct_Num", "measure": "Shape__Area"},
}

# What the card says each county's map is; build and --check refuse when the
# card no longer says it.
SOURCES = {
    "12001": "From Alachua County's layer of its voting precincts.",
    "12011": "From Broward County's layer of its voter precincts for 2026, which the county "
             "updated from the Supervisor of Elections' changes in June 2026.",
    "12055": "From Highlands County's layer of its voting precincts.",
    "12057": "From the Hillsborough County Supervisor of Elections' 2026 precincts, "
             "published in the county's map library.",
    "12073": "From the Leon County Supervisor of Elections' layer of its current precincts.",
    "12086": "From Miami-Dade County's layer of its voting precincts.",
    "12089": "From Nassau County's layer of the Supervisor of Elections' current precincts.",
    "12095": "From the Orange County Supervisor of Elections' layer of the precincts in use "
             "since 4 June 2026.",
    "12097": "From Osceola County's layer of its voter precincts.",
    "12099": "From Palm Beach County's layer of its voting precincts for 2026.",
    "12103": "From Pinellas County's layer of the Supervisor of Elections' 2026 voting "
             "precincts.",
    "12107": "From Putnam County's layer of its voting precincts.",
    "12109": "From the St. Johns County Supervisor of Elections' layer of its precincts.",
    "12119": "From Sumter County's layer of its voting precincts.",
    "12127": "From Volusia County's layer of its election precincts, drawn in parts: each "
             "part is a piece of the precinct the county letters separately.",
}


def _day(ms):
    return datetime.datetime.fromtimestamp(ms / 1000.0, datetime.timezone.utc).strftime("%Y-%m-%d")


def _text(v):
    if isinstance(v, float) and v.is_integer():
        v = int(v)
    return str(v).strip() if v is not None and str(v).strip() != "" else None


NUMBER_FIELD = {"12001": "PRECINCT", "12011": "PRECINCT", "12055": "CombndPCT",
                "12057": "PRECINCT", "12073": "PRECINCT", "12086": "ID", "12089": "PRECINCT",
                "12095": "Precinct", "12097": "Precinct", "12099": "PRECINCT",
                "12103": "PRECINCTID", "12107": "PRECINCTID", "12109": "PRECINCT",
                "12119": "PRECINCTID"}


def _number_and_part(g, p):
    """(number, part) as the county writes them; part only where the county
    letters pieces of one precinct separately."""
    if g == "12127":
        num, part = _text(p.get("Precinct_Num")), _text(p.get("Precinct_Number"))
        if not num or not part or not part.startswith(num) or not part[len(num):].isalpha():
            sp.fail(SPEC, "a Volusia record reads differently: %r" % (p,))
        return num, part
    if g == "12119" and _text(p.get("COUNTY")) != "SUMTER":
        sp.fail(SPEC, "a Sumter record names another county: %r" % (p,))
    if g not in NUMBER_FIELD:
        sp.fail(SPEC, "no reader for county %s" % g)
    return _text(p.get(NUMBER_FIELD[g])), None


def read(props):
    g = props.get("_county")
    num, part = _number_and_part(g, props)
    if not num:
        sp.fail(SPEC, "a record in county %s with no precinct number: %r" % (g, props))
    out = {"key": "%s:%s" % (g, part or num), "number": num, "countyFips": g,
           "_measure": props.get("_area")}
    if part:
        out["part"] = part
    edited = props.get("_edited") or (_day(props["LASTCHG"]) if props.get("LASTCHG") else None)
    if edited:
        out["edited"] = edited[:10]
    return out


ENCLAVES = 1  # Leon's precinct 9000, inside its precinct 5207 (measured 2026-11-29)


def resolve(feats, counties):
    """Cut each precinct lying wholly inside another precinct of its county
    out of that precinct, then give out the rest of the overlaps as every
    builder does. The shared step gives an overlap within a county to the
    precinct whose key comes first, so a precinct drawn inside another whose
    outline has no hole for it would lose all its ground."""
    from shapely.geometry import mapping, shape  # noqa: PLC0415
    from shapely.strtree import STRtree  # noqa: PLC0415
    from shapely.validation import make_valid  # noqa: PLC0415

    geoms = [sp._polygonal(make_valid(shape(f["geometry"]))) for f in feats]
    tree, found = STRtree(geoms), []
    for i, g in enumerate(geoms):
        for j in (int(x) for x in tree.query(g)):
            same = feats[i]["properties"]["countyFips"] == feats[j]["properties"]["countyFips"]
            if j != i and same and g.area < geoms[j].area \
                    and g.intersection(geoms[j]).area >= 0.999 * g.area:
                found.append((i, j))
    if len(found) != ENCLAVES:
        sp.fail(SPEC, "%d precincts lie inside another, expected %d: %s" % (
            len(found), ENCLAVES, ", ".join("%s in %s" % (
                feats[i]["properties"]["key"], feats[j]["properties"]["key"]) for i, j in found)))
    feats = list(feats)
    for i, j in found:
        geoms[j] = sp._polygonal(geoms[j].difference(geoms[i]))
        feats[j] = dict(feats[j], geometry=mapping(geoms[j]))
        print("cut %s (%.0f m2) out of %s" % (feats[i]["properties"]["key"], sp._m2(geoms[i]),
                                             feats[j]["properties"]["key"]), file=sys.stderr)
    return sp.resolve_overlaps(SPEC, feats, counties, CROSS_OVERLAPS, SAME_OVERLAPS)


SPEC = sp.Spec(
    tag="fl",
    label="build_fl_precincts",
    layer=None,
    user_agent="districtry/1.0 (+https://districtry.com/fl/)",
    out_fields="",
    expect=3653,
    expect_counties=67,
    counties_drawn=LAYERS,
    state_bbox={"minLng": -87.64, "minLat": 24.39, "maxLng": -79.97, "maxLat": 31.01},
    read=read,
    out_file="fl-precincts.json",
    multipart_records=41,
    pace=1.0,
    interval="4",
    required=("key", "number", "countyFips"),
    card_claims=tuple(SOURCES[g] for g in sorted(SOURCES)) + (
        "It draws the precincts of 15 of Florida's 67 counties",),
    fetcher=sp.CountyLayers(LAYERS),
    clip_to_county=True,
    trim_drawn=True,
    # Each floor is five points below the share of that county's sample the
    # build measured on 2026-11-29 (in brackets). The county file carries the
    # county's water, and Broward's and Palm Beach's their Everglades, which
    # the county's layer leaves out of every precinct (the share of the
    # county file outside every precinct after the colon). Census 2020 blocks
    # put 1,481 people in Palm Beach, 603 in Broward and 18 in Hillsborough
    # outside every precinct, and nobody in the other twelve counties.
    tiling_floor_by_county={
        "12011": 0.26,  # Broward (0.310): 66.4%
        "12057": 0.72,  # Hillsborough (0.775): 19.3%
        "12089": 0.88,  # Nassau (0.935): 7.8%
        "12099": 0.38,  # Palm Beach (0.430): 51.4%
        "12103": 0.41,  # Pinellas (0.465): 57.5%
        "12109": 0.76,  # St. Johns (0.815): 18.2%
        "12127": 0.77,  # Volusia (0.825): 11.7%
    },
    resolve=resolve,
)

if __name__ == "__main__":
    sp.main(SPEC, __doc__)
