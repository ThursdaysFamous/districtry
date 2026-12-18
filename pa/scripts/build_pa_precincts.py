#!/usr/bin/env python3
"""
Build Pennsylvania's election-precinct file, county by county, from each
county's own published precinct layer, for the app to read same-origin.

    python3 pa/scripts/build_pa_precincts.py            # fetch, check, write
    python3 pa/scripts/build_pa_precincts.py --check    # offline
    python3 pa/scripts/build_pa_precincts.py --watch    # have the layers changed?

NO STATE OFFICE PUBLISHES ONE MAP OF PENNSYLVANIA'S PRECINCTS (the state
calls them election districts). Each county board of elections keeps the
county's (research:
/mnt/project-files/research/precinct-sources-phase2-states-2026-11-29.md).
So on Adam's "Every county" of 2026-11-29 the map is drawn from the counties
that publish their own, biggest first, through the shared module
scripts/statewide_precincts.py and its CountyLayers fetcher, as Arizona's,
Florida's and Colorado's are.

THE COUNTIES DRAWN, each read from a layer the county (or, for Philadelphia,
the city) publishes, with the terms the layer's item states (the ArcGIS
account or county server named, measured 2026-11-29):
  Philadelphia (42101)  "Political_Divisions", account maps.phl.data (City of
                        Philadelphia); 1,703 divisions, each numbered by ward
                        and division (1303 is ward 13, division 3). Terms: as
                        is, and the user holds the city harmless.
  Allegheny (42003)     "Allegheny County Voting District Boundaries", account
                        GISHelp; 1,327 districts. Terms: for information, as
                        is, and the user indemnifies the county.
  Montgomery (42091)    "Montgomery_County_Voting_Districts" on the county's
                        own map server, credited to Montgomery County GIS; 431
                        districts. No terms are named. (Its ArcGIS Online copy
                        Montgomery_County_GE2025_Precincts, 428 records, is
                        the 2025 general election's and is not read.)
  Bucks (42017)         "Bucks County Voting Precincts", account
                        BucksCountyGIS; 304. Terms: "Not for commercial use or
                        resale"; this project is free and sells nothing
                        (Adam ruled on 2026-10-20, for Lansing's wards, that
                        a NonCommercial licence permits its use).
  Delaware (42045)      "Delaware County Voting Areas", the Delaware County
                        Planning Department; 383 precincts in 384 records
                        (Springfield WD03 P02 in two). Its numbers repeat (two
                        each of 14001001-1 and 14002001-1), so the name is the
                        key. No terms are named.
  Chester (42029)       "Election Polling Places and Precincts" layer 1
                        (ChescoMaps); 230. Its licence is Creative Commons
                        Attribution-NonCommercial-ShareAlike (CC BY-NC-SA, no
                        version given), so the card credits the county, names
                        the licence and says this copy, cut to the county line
                        and simplified, is shared under the same licence.
  York (42133)          "DIST_Precinct" in the OPEN_DATA folder of the York
                        County Planning Commission's map server; 161 precincts
                        in 162 records (Jackson 1st District in two). No terms
                        are named.
  Berks (42011)         "Berks County Election Precincts", account
                        BerksCountyGIS (County of Berks); 205. Its PREC_ID
                        repeats (two each of 790001 and 750001), so the name is
                        the key. Its terms forbid copying the data "in its
                        original format" and require anyone "incorporating any
                        County of Berks geospatial data into their product" to
                        cite it on the face of the product with the sentence
                        "Information is based on geospatial data from the
                        County of Berks", which the card prints.
  Dauphin (42043)       "Voting Districts", credited to Dauphin County IT/GIS
                        and Dauphin County Elections and Voter Registration;
                        158. It gives no number for Susquehanna Township's nine
                        wards, so the municipality and name are the key. Its
                        licence field says "N/A".
  Erie (42049)          "voting_precincts_poly" in Polling_App_Layer, account
                        mcamp_eriecopa; 149 precincts, each given only as a
                        number such as 32-0-6 (its name field holds Y or N).
                        No terms are named.
  Washington (42125)    "Elections Precincts of Washington County PA", account
                        jursachr_washco; 180. Terms: for information, and a
                        user who passes the data to a third party indemnifies
                        the county.
  Cambria (42021)       "Voting Precincts" in the GIS_Layers service, account
                        countygis (Cambria County GIS Center); 125 precincts in
                        126 records. No terms are named.
  Schuylkill (42107)    "Elect_Precincts", account mgaeta_schuylkill; 125. No
                        terms are named.
  Cumberland (42041)    "Voting Precincts", account gis_ccpa; 119. No terms
                        are named.
  Centre (42027)        layer 22 of the OpenData service on Centre County's own
                        map server; 87 precincts in 91 records, one of them
                        (Ferguson Northeast 1) an exact copy of another. No
                        terms are named.
  Franklin (42055)      "FC_LocalElectionsBdy" in the ReferenceLayers service
                        on Franklin County's own map server (credit FCGIS); 73.
                        No terms are named.
  Pike (42103)          "Pike County Voting Districts", account
                        jyoder_PikeCounty; 17. No terms are named.
  Bedford (42009)       "Voting_Precinct", account ATCS_bedford (Bedford County
                        Map & Resource Gallery); 40. No terms are named.
  Union (42119) and     "VotingPrecincts" layer 9, account lsmith_unioncounty,
  Snyder (42109)        credited to the Union County Geospatial Information &
                        Technology Department (2025), which holds both
                        counties' precincts (27 and 25) and is read where
                        COUNTY names each. Its NAME_1 and its address, phone
                        and e-mail fields describe polling places and are not
                        read. Terms: for information, not a legal document.
  McKean (42083)        "Voter Polling Place and Precinct Map" layer 5 on
                        McKean County's own server; 42. No terms are named.
  Wyoming (42131)       "VOTING_gdb" layer 1, account WyomingCounty; 28
                        districts, named by ward. No terms are named.

WHAT THE BUILD MEASURED (2026-11-29, from the fetch of that day):
  - Each precinct is cut to its county as the Census draws it, because the
    counties' maps reach past their lines: Berks's by 5.12 km2, Dauphin's by
    3.20 km2, Pike's by 2.63 km2, Washington's by 2.47 km2 and every other
    county's by less than 2 km2, 29.57 km2 in all.
  - 623 pairs of precincts in one county overlap by 1 m2 or more, 324,652 m2
    in all (Franklin's the most, 196,042 m2 in 151 pairs, the largest 41,374
    m2 between its precincts 0062 and 0043), none across a county line; 549
    overlaps the drawing leaves (12,717 m2) are trimmed.
  - The county file carries Erie's share of Lake Erie, which no precinct
    covers: 48.6% of Erie in the county file lies in no precinct, so Erie
    gets a floor of its own. Every other drawn county is covered by its own
    precincts at 200 sample points to at least the general 97%.
  - Census 2020 blocks put 309 people in 21 blocks in no precinct. 95 are in
    five blocks inside Washington County, where its layer leaves small gaps
    between precincts (1,459 of them, the largest 0.0225 km2, at
    -80.28911,40.25988), and the county's own layer answers nothing at
    -80.18645,40.27047, the block with the most (38). 34 are in three blocks
    on Erie's shore of Presque Isle Bay, about 25 km from the county line,
    where Erie's own layer answers nothing at -80.07742,42.15488. The other
    180 are in narrow strips along the edges of Franklin (51, about 113 m from
    the line near Shippensburg), Delaware (24), Allegheny (22), Philadelphia
    (19), Cumberland (17), Dauphin (17), York (15), Washington (13), Cambria
    (1) and Pike (1), where the county's map stops short of the Census county
    line. Nobody in the other eleven counties.
  - The State Capitol is in Dauphin's HARRISBURG WD 04, 67 m inside its line,
    and Dauphin's own layer answers HARRISBURG WD 04 there (and nothing at the
    app's negative point in Lake Erie, 42.62,-79.85).
  - 5,939 precincts, 7.7 MB, 1.65 MB gzipped; mean area 6.31 km2, median 0.70.

NOT DRAWN: the other 45 counties. Lancaster publishes its precincts
("Voting Districts and Polling Locations", 241 districts, read 2026-11-29),
but the item's licence links the county's Disclaimer page, which says "No
part of this data may be reproduced or transmitted in any form ... except as
expressly permitted in writing by the Lancaster County commissioners", and
the database licence on its Request Forms page says the user "may not modify
or alter in any way" the data. Cutting each precinct to its county and
simplifying it alters it, so Lancaster is not drawn until the county gives
written permission (its GIS Data page points to PASDA for free downloads,
not yet read). Lehigh's map server (gis.lehighcounty.org)
answers every path with an Incapsula bot check, which is an access control
and is not worked around; the county's ArcGIS Online account holds only the
25 precincts of its February 2026 special election. Crawford's layer on its
own server answered its count but not its shapes (the query failed eight
times through this project's network on 2026-11-29), so it waits for a
re-read. Searched on ArcGIS Online by name and inside each county's box,
nothing from the county was found for Westmoreland, Luzerne, Northampton,
Lackawanna, Butler, Monroe, Beaver, Lycoming, Mercer, Fayette, Blair, Adams or
Northumberland; layers by personal accounts, universities and townships are
not read. Clinton's map server failed TLS on robots.txt, which reads as
disallow all. Each county with no map is on the letter candidates list (gap
pa-precincts).
"""

import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts"))

import statewide_precincts as sp  # noqa: E402

CROSS_OVERLAPS = 0   # pairs of precincts in two counties overlapping by 1 m2 or more, after the cut
SAME_OVERLAPS = 623  # pairs in one county

LAYERS = {
    "42003": {"layer": "https://services1.arcgis.com/vdNDkVykv9vEWFX4/arcgis/rest/services/"
                       "Allegheny_County_Election_Districts/FeatureServer/0",
              "out_fields": "NAME,LABEL,Muni_War_1,MWD_PAD_1", "measure": "Shape__Area"},
    "42009": {"layer": "https://services2.arcgis.com/tXFMtuwRfEDEFdnG/arcgis/rest/services/"
                       "Voting_Precinct/FeatureServer/0",
              "out_fields": "precinctid,name"},
    "42011": {"layer": "https://services3.arcgis.com/dGYe1jDYrTw1wwpc/arcgis/rest/services/"
                       "Berks_County_Election_Precincts_Public/FeatureServer/0",
              "out_fields": "PREC_ID,NAME,MUNI_NAME", "measure": "Shape__Area"},
    "42017": {"layer": "https://services3.arcgis.com/SP47Tddf7RK32lBU/arcgis/rest/services/"
                       "Bucks_County_Voting_Precincts/FeatureServer/0",
              "out_fields": "nameplace,precinctid,NAMELSAD10"},
    "42021": {"layer": "https://services1.arcgis.com/Fw15y9AZK02r2ZNA/arcgis/rest/services/"
                       "GIS_Layers/FeatureServer/10",
              "out_fields": "PRECINCTID,NAME", "measure": "Shape__Area"},
    "42027": {"layer": "https://gissites4.centrecountypa.gov/arcgis/rest/services/"
                       "OpenData/MapServer/22",
              "out_fields": "NAME,Precinct"},
    "42029": {"layer": "https://services.arcgis.com/G4S1dGvn7PIgYd6Y/arcgis/rest/services/"
                       "ElectionPollingPlaces/FeatureServer/1",
              "out_fields": "PRECINCTID,NAME", "measure": "Shape__Area"},
    "42041": {"layer": "https://services1.arcgis.com/1Cfo0re3un0w6a30/arcgis/rest/services/"
                       "Voting_Precincts/FeatureServer/0",
              "out_fields": "MUNI,Precinct,District", "measure": "Shape__Area"},
    "42043": {"layer": "https://services2.arcgis.com/EEtiX55QzkHKYQKY/arcgis/rest/services/"
                       "DC_VotingDistricts/FeatureServer/0",
              "out_fields": "MCD_NAME,NAME2,PRECINCT_I"},
    "42045": {"layer": "https://services3.arcgis.com/n2RXARD7dbpeC4OO/arcgis/rest/services/"
                       "Delaware_County_Voting_Areas/FeatureServer/1",
              "out_fields": "precinctid,name", "measure": "Shape__Area"},
    "42049": {"layer": "https://services8.arcgis.com/15sffEBrvVwNdaNA/arcgis/rest/services/"
                       "Polling_App_Layer/FeatureServer/1",
              "out_fields": "precinctid", "measure": "Shape__Area"},
    "42055": {"layer": "https://fcgis.franklincountypa.gov/fcgishosting/rest/services/"
                       "FranklinGIS/ReferenceLayers/MapServer/6",
              "out_fields": "PRECINCTID,NAME,PrecinctLngName"},
    "42083": {"layer": "https://gis.mckeancountypa.gov/server/rest/services/"
                       "Voter_Polling_Place_and_Precinct_Map/FeatureServer/5",
              "out_fields": "municipali,name,precinctnum"},
    "42091": {"layer": "https://gis.montcopa.org/arcgis/rest/services/"
                       "Voters/Montgomery_County_Voting_Districts/FeatureServer/1",
              "out_fields": "Full_Muni_Name,Precinct_Name,Precinct_Number"},
    "42101": {"layer": "https://services.arcgis.com/fLeGjb7u4uXqeF9q/arcgis/rest/services/"
                       "Political_Divisions/FeatureServer/0",
              "out_fields": "division_num,short_div_num", "measure": "Shape__Area"},
    "42103": {"layer": "https://services6.arcgis.com/xIGA1KfsQZHmSD90/arcgis/rest/services/"
                       "Pike_County_Voting_Districts/FeatureServer/0",
              "out_fields": "FullName,LABEL", "measure": "Shape__Area"},
    "42107": {"layer": "https://services1.arcgis.com/5X0VJhfr7n6bBVwH/arcgis/rest/services/"
                       "Elect_Precincts/FeatureServer/0",
              "out_fields": "NAME", "measure": "Shape__Area"},
    "42109": {"layer": "https://services1.arcgis.com/oX0kbxItOpLtURFa/arcgis/rest/services/"
                       "VotingPrecincts/FeatureServer/9",
              "out_fields": "COUNTY,NAME",
              "where": "COUNTY = 'Snyder County'"},
    "42119": {"layer": "https://services1.arcgis.com/oX0kbxItOpLtURFa/arcgis/rest/services/"
                       "VotingPrecincts/FeatureServer/9",
              "out_fields": "COUNTY,NAME",
              "where": "COUNTY = 'Union County'"},
    "42125": {"layer": "https://services2.arcgis.com/LgK9DpUhNjdU0HLy/arcgis/rest/services/"
                       "Elections_Precincts/FeatureServer/0",
              "out_fields": "munic,district_n", "measure": "Shape__Area"},
    "42131": {"layer": "https://services.arcgis.com/0POQ0PQT9pHLMnL2/arcgis/rest/services/"
                       "VOTING_gdb/FeatureServer/1",
              "out_fields": "MUN_NAME,WARD"},
    "42133": {"layer": "https://arcweb1.ycpc.org/server/rest/services/"
                       "OPEN_DATA/DIST_Precinct/FeatureServer/0",
              "out_fields": "PRECINCT_NAME,PRECINCT_ID,MUNI_NAME", "measure": "Shape__Area"},
}

# What the card says each county's map is; build and --check refuse when the
# card no longer says it.
SOURCES = {
    "42003": "From Allegheny County's layer of its voting districts.",
    "42009": "From Bedford County's layer of its voting precincts.",
    "42011": ("From Berks County's layer of its election precincts. Information is based on "
              "geospatial data from the County of Berks."),
    "42017": "From Bucks County's layer of its voting precincts.",
    "42021": "From Cambria County's layer of its voting precincts.",
    "42027": "From Centre County's layer of its voting precincts.",
    "42029": ("From Chester County's layer of its voting precincts, which the county shares "
              "under the Creative Commons Attribution-NonCommercial-ShareAlike licence (CC "
              "BY-NC-SA). This copy, cut to the county line and simplified, is shared under "
              "the same licence."),
    "42041": "From Cumberland County's layer of its voting precincts.",
    "42043": "From Dauphin County's layer of its voting districts.",
    "42045": "From the Delaware County Planning Department's layer of the county's voting precincts.",
    "42049": "From Erie County's layer of its voting precincts.",
    "42055": "From Franklin County's layer of its local election districts.",
    "42083": "From McKean County's layer of its voter precincts.",
    "42091": "From Montgomery County's layer of its voting districts.",
    "42101": "From the City of Philadelphia's layer of its political divisions.",
    "42103": "From Pike County's layer of its voting districts.",
    "42107": "From Schuylkill County's layer of its election precincts.",
    "42109": "From Union County's layer of Snyder County's voting precincts.",
    "42119": "From Union County's layer of its voting precincts.",
    "42125": "From Washington County's layer of its election precincts.",
    "42131": "From Wyoming County's layer of its voting districts.",
    "42133": "From York County's layer of its precincts.",
}


def _t(v):
    if v is None:
        return None
    if isinstance(v, float) and v.is_integer():
        v = int(v)
    s = re.sub(r"\s+", " ", str(v)).strip()
    return s or None


def _join(*parts):
    return " ".join(p for p in (_t(x) for x in parts) if p) or None


# county -> (number, name) as the county writes them. Where a county's own
# number is wrong or missing for some precincts (Berks gives two precincts
# each of 790001 and 750001, Delaware two each of 14001001-1, 14002001-1,
# Dauphin none for Susquehanna Township's nine wards), the name is the key.
NAMING = {
    "42003": lambda p: (None, _t(p.get("Muni_War_1"))),
    "42009": lambda p: (None, _t(p.get("name"))),
    "42011": lambda p: (None, _t(p.get("NAME"))),
    "42017": lambda p: (_t(p.get("precinctid")), _t(p.get("nameplace"))),
    "42021": lambda p: (_t(p.get("PRECINCTID")), _t(p.get("NAME"))),
    "42027": lambda p: (_t(p.get("Precinct")), _t(p.get("NAME"))),
    "42029": lambda p: (_t(p.get("PRECINCTID")), _t(p.get("NAME"))),
    "42041": lambda p: (None, _t(p.get("Precinct"))),
    "42043": lambda p: (None, _join(p.get("MCD_NAME"), p.get("NAME2"))),
    "42045": lambda p: (None, _t(p.get("name"))),
    "42049": lambda p: (_t(p.get("precinctid")), None),
    "42055": lambda p: (_t(p.get("PRECINCTID")), _t(p.get("NAME"))),
    "42083": lambda p: (None, _t(p.get("name"))),
    "42091": lambda p: (None, _t(p.get("Precinct_Name"))),
    "42101": lambda p: (_t(p.get("division_num")), None),
    "42103": lambda p: (None, _t(p.get("LABEL"))),
    "42107": lambda p: (None, _t(p.get("NAME"))),
    "42109": lambda p: (None, _t(p.get("NAME"))),
    "42119": lambda p: (None, _t(p.get("NAME"))),
    "42125": lambda p: (None, _join(p.get("munic"), p.get("district_n"))),
    "42131": lambda p: (None, _t(p.get("WARD"))),
    "42133": lambda p: (None, _t(p.get("PRECINCT_NAME"))),
}
# the Union County GIS layer holds Union's and Snyder's precincts
COUNTY_FIELD = {"42119": "Union County", "42109": "Snyder County"}


def read(props):
    g = props.get("_county")
    if g not in NAMING:
        sp.fail(SPEC, "no reader for county %s" % g)
    if g in COUNTY_FIELD and _t(props.get("COUNTY")) != COUNTY_FIELD[g]:
        sp.fail(SPEC, "a record read for %s names another county: %r" % (g, props.get("COUNTY")))
    num, name = NAMING[g](props)
    if not num and not name:
        sp.fail(SPEC, "a record in county %s with no precinct number or name: %r" % (g, props))
    out = {"key": "%s:%s" % (g, num or name), "countyFips": g, "_measure": props.get("_area")}
    if num:
        out["number"] = num
    if name:
        out["name"] = name
    if props.get("_edited"):
        out["edited"] = props["_edited"][:10]
    return out


SPEC = sp.Spec(
    tag="pa",
    label="build_pa_precincts",
    layer=None,
    user_agent="districtry/1.0 (+https://districtry.com/pa/)",
    out_fields="",
    expect=5939,
    expect_counties=67,
    counties_drawn=LAYERS,
    state_bbox={"minLng": -80.53, "minLat": 39.71, "maxLng": -74.68, "maxLat": 42.27},
    read=read,
    out_file="pa-precincts.json",
    multipart_records=7,
    pace=1.0,
    interval="4",
    required=("key", "countyFips"),
    card_claims=tuple(SOURCES[g] for g in sorted(SOURCES)) + (
        "It draws the precincts of 22 of Pennsylvania's 67 counties",),
    fetcher=sp.CountyLayers(LAYERS),
    # The floor is five points below the share of Erie's sample the build
    # measured on 2026-11-29 (in brackets). The county file carries Erie's
    # share of Lake Erie, which no precinct covers (the share of the county
    # file outside every precinct after the colon).
    tiling_floor_by_county={
        "42049": 0.50,  # Erie (0.555): 48.6%
    },
    clip_to_county=True,
    trim_drawn=True,
    resolve=lambda feats, counties: sp.resolve_overlaps(
        SPEC, feats, counties, CROSS_OVERLAPS, SAME_OVERLAPS),
)

if __name__ == "__main__":
    sp.main(SPEC, __doc__)
