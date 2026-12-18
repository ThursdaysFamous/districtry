#!/usr/bin/env python3
"""
Build Colorado's election-precinct file, county by county, from each county's
own published precinct layer, for the app to read same-origin.

    python3 co/scripts/build_co_precincts.py            # fetch, check, write
    python3 co/scripts/build_co_precincts.py --check    # offline
    python3 co/scripts/build_co_precincts.py --watch    # have the layers changed?

NO STATE OFFICE PUBLISHES ONE MAP OF COLORADO'S PRECINCTS. Each county clerk
and recorder sets the county's precincts (research:
/mnt/project-files/research/precinct-sources-phase2-states-2026-11-29.md).
So on Adam's "Every county" of 2026-11-29 the map is drawn from the counties
that publish their own, biggest first, through the shared module
scripts/statewide_precincts.py and its CountyLayers fetcher, as Arizona's and
Florida's are.

THE COUNTIES DRAWN, each read from a layer the county publishes (the ArcGIS
organisation, account or county server named, measured 2026-11-29):
  El Paso (08041)      "Precincts" in the county's HubPublic service, credited
                       to the Clerk and Recorder's Office; 339 precincts. The
                       layer gives no edit date. Precincts 1, 2 and 3 are
                       slivers of 0.06 km2 or less with no one living in them
                       in 2020, and are drawn as the county numbers them.
  Denver (08031)       "Election Precincts", the City and County of Denver
                       (geospatialDENVER); 301 precincts.
  Jefferson (08059)    "County Precinct", Jefferson County, Colorado GIS
                       (CC BY 4.0); 298 precincts in 302 records, each
                       numbered with the state's ten-digit precinct number.
  Adams (08001)        "Voter Precincts", Adams County Colorado Government
                       (CC BY 4.0); 283 precincts.
  Douglas (08035)      "Voter Precincts" (PRECINCTS_View), Douglas County, CO;
                       216 precincts.
  Boulder (08013)      "Precincts", Boulder County's own map server (CC BY
                       4.0); 193 precincts, numbered with the state's number.
  Weld (08123)         "Precincts_open_data", account WeldCounty, which says
                       the precincts took effect on 19 January 2022; 198
                       precincts, numbered with the state's number. Its terms
                       say the product was developed for Weld County's
                       internal use and give it without warranty; they do not
                       forbid copying it.
  Pueblo (08101)       "Election Precincts" on Pueblo County's own map server
                       (Landbase/PuebloCounty_ElectionPrecincts); 152.
  Mesa (08077)         "Voting Precincts" in Mesa County GIS's Open_Data
                       service (CC BY); 67 precincts.
  Broomfield (08014)   "Precincts", the City and County of Broomfield (account
                       BroomfieldOpenData); 58 precincts numbered with the
                       state's number. Its three records numbered 0000000000
                       (0.41 km2, 0.22 km2 and a sliver, with no one living in
                       them in 2020) are not precincts and are not read.
  Garfield (08045)     "Garfield County Voter Precincts" on the county's own
                       map server; 27 precincts.
  Summit (08117)       "Voting Precincts", County of Summit; 20 precincts.
  Routt (08107)        "Routt County Voting Precincts", Routt County GIS; 19.
  Teller (08119)       "Precincts 2025", account tellergis, "final precinct
                       boundaries for 2025 realignment"; 13 precincts.
  Pitkin (08097)       "Voter Precincts" on Pitkin County's own map server; 12.
  Archuleta (08007)    "Voting Precincts" in Archuleta County's
                       ElectionGeography_public service; 8 precincts.
  Saguache (08109)     "SaguVotingPrecincts", account slvgis, credited to the
                       San Luis Valley GIS/GPS Authority; 7 precincts.
  Gilpin (08047)       "Voting Precincts of Gilpin County Colorado" on Gilpin
                       County's own server; 6 precincts.
  Ouray (08091)        "Voter Precincts", Ouray County; 5 precincts.

WHAT THE BUILD MEASURED (2026-11-29, from the fetch of that day):
  - Each precinct is cut to its county as the Census draws it, because the
    counties' maps reach past their lines: Pitkin's by 22.18 km2, Routt's by
    3.78 km2, Garfield's by 3.12 km2, Boulder's by 2.68 km2, Saguache's by
    2.43 km2 and every other county's by less than 2 km2, 42.63 km2 in all.
  - 237 pairs of precincts in one county overlap by 1 m2 or more, 333,147 m2
    in all (Garfield's the most, 269,246 m2 in 33 pairs, the largest 80,189
    m2 between its precincts 20 and 26), none across a county line; 237
    overlaps the drawing leaves (1,876 m2) are trimmed.
  - Every drawn county is covered by its own precincts at 200 sample points
    to at least 99% (Summit's lowest, 2 points in none), so no county needs a
    floor of its own. Census 2020 blocks put 110 people in 15 blocks in no
    precinct, in narrow strips along the edges of Jefferson (77), Gilpin
    (12), Boulder (11) and Teller (10), where the county's map stops short of
    the Census county line; nobody in the other fifteen counties.
  - The State Capitol is in Denver's precinct 604, 92 m inside its line, and
    Denver's own layer answers 604 there (and nothing at the Wyoming point
    41.15,-105.9).

NOT DRAWN: the other 45 counties. Arapahoe's map server (gis.arapahoegov.com)
answers robots.txt with "Disallow: /arcgis/", and its one ArcGIS Online copy
dates from 2017. Larimer's GIS download page refuses this project's reader
(HTTP 403); read once in Adam's Chrome on 2026-11-29, it lists "Voter
Precincts" in a download served from apps.larimer.org, whose robots.txt
disallows every path. Elbert publishes its precincts adopted in January 2022,
but its terms forbid storing or transmitting the material on any other
website without the county's permission. San Miguel's layer was last edited
in September 2020 and Lake's in June 2021, before the counties redrew their
precincts for the 2021 maps, so neither is read. Grand's map server
(gis.co.grand.co.us:6443) reset the connection when asked for robots.txt,
which reads as disallow all. Colorado College's GIS lab drew several small
counties' precincts in 2022 and 2023, and personal accounts hold copies for
Las Animas, Eagle, La Plata and Delta; none is a government publisher, so
none is read. Each county with no map is on the letter candidates list (gap
co-precincts).
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts"))

import statewide_precincts as sp  # noqa: E402

CROSS_OVERLAPS = 0   # pairs of precincts in two counties overlapping by 1 m2 or more, after the cut
SAME_OVERLAPS = 237  # pairs in one county

LAYERS = {
    "08001": {"layer": "https://services3.arcgis.com/4PNQOtAivErR7nbT/arcgis/rest/services/"
                       "Voter_Precincts/FeatureServer/0",
              "out_fields": "Precinct", "measure": "Shape__Area"},
    "08007": {"layer": "https://services5.arcgis.com/b1fZk1fY2MHCTEXz/arcgis/rest/services/"
                       "ElectionGeography_public/FeatureServer/1",
              "out_fields": "precinctid", "measure": "Shape__Area"},
    "08013": {"layer": "https://maps.bouldercounty.org/arcgis/rest/services/POLITICAL/"
                       "PRECINCTS/MapServer/0",
              "out_fields": "PRECINCT"},
    "08014": {"layer": "https://services1.arcgis.com/vXSRPZbyyOmH9pek/arcgis/rest/services/"
                       "Precincts/FeatureServer/0",
              "out_fields": "PRECINCT_NAME", "measure": "Shape__Area",
              "where": "PRECINCT_NAME <> '0000000000'"},
    "08031": {"layer": "https://services1.arcgis.com/zdB7qR0BtYrg0Xpl/arcgis/rest/services/"
                       "ODC_ELEC_ELECTIONPRECINCTS_A/FeatureServer/34",
              "out_fields": "PRECINCT", "measure": "Shape__Area"},
    "08035": {"layer": "https://services.arcgis.com/seTexOicoRXDvRsJ/arcgis/rest/services/"
                       "PRECINCTS_View/FeatureServer/0",
              "out_fields": "PRECINCT"},
    "08041": {"layer": "https://gisservices.elpasoco.com/arcgis2/rest/services/HubPublic/"
                       "Precincts/FeatureServer/0",
              "out_fields": "PRECINCT", "measure": "Shape__Area"},
    "08045": {"layer": "https://maps.garfield-county.com/arcgis/rest/services/webmaps/"
                       "precincts/MapServer/0",
              "out_fields": "PRECINCT"},
    "08047": {"layer": "https://gis.gilpincounty.org/server/rest/services/Hosted/"
                       "Voting_Precincts_of_Gilpin_County_Colorado/FeatureServer/1",
              "out_fields": "precinctid", "measure": "SHAPE__Area"},
    "08059": {"layer": "https://gisportal.jeffco.us/server/rest/services/County_Precinct/"
                       "FeatureServer/12",
              "out_fields": "COUNTYPRECINCT", "measure": "Shape__Area"},
    "08077": {"layer": "https://mcgis.mesacounty.us/arcgis/rest/services/maps/Open_Data/"
                       "FeatureServer/20",
              "out_fields": "Precinct", "measure": "Shape__Area"},
    "08091": {"layer": "https://services7.arcgis.com/pehZWDHjiyZAAcRP/arcgis/rest/services/"
                       "Voter_Precincts/FeatureServer/0",
              "out_fields": "Precinct", "measure": "Shape__Area"},
    "08097": {"layer": "https://maps.pitkincounty.com/arcgis/rest/services/Hosted/"
                       "VoterPrecinct/FeatureServer/0",
              "out_fields": "precinct", "measure": "SHAPE__Area"},
    "08101": {"layer": "https://maps.co.pueblo.co.us/outside/rest/services/Landbase/"
                       "PuebloCounty_ElectionPrecincts/MapServer/0",
              "out_fields": "PRECINCT_N"},
    "08107": {"layer": "https://services6.arcgis.com/VxFGFP4XeHMTNgVs/arcgis/rest/services/"
                       "Routt_County_Voting_Precincts/FeatureServer/0",
              "out_fields": "PRECINCTID", "measure": "Shape__Area"},
    "08109": {"layer": "https://services1.arcgis.com/zH7gQ37AKcpvTX6d/arcgis/rest/services/"
                       "SaguVotingPrecincts/FeatureServer/30",
              "out_fields": "Precinct", "measure": "Shape__Area"},
    "08117": {"layer": "https://services6.arcgis.com/dmNYNuTJZDtkcRJq/arcgis/rest/services/"
                       "Voting_Precincts/FeatureServer/12",
              "out_fields": "PRECINCTID", "measure": "Shape__Area"},
    "08119": {"layer": "https://services5.arcgis.com/haXoJFLDtvxGvyC1/arcgis/rest/services/"
                       "Precincts_2025/FeatureServer/0",
              "out_fields": "Precinct", "measure": "Shape__Area"},
    "08123": {"layer": "https://services.arcgis.com/ewjSqmSyHJnkfBLL/arcgis/rest/services/"
                       "Precincts_open_data/FeatureServer/0",
              "out_fields": "PRECINCT,COUNTY", "measure": "Shape__Area"},
}

# What the card says each county's map is; build and --check refuse when the
# card no longer says it.
SOURCES = {
    "08001": "From Adams County's layer of its voter precincts.",
    "08007": "From Archuleta County's layer of its voting precincts.",
    "08013": "From Boulder County's layer of its precincts.",
    "08014": "From the City and County of Broomfield's layer of its election precincts.",
    "08031": "From the City and County of Denver's layer of its election precincts.",
    "08035": "From Douglas County's layer of its voter precincts.",
    "08041": "From El Paso County's layer of its precincts, which the Clerk and Recorder's "
             "Office keeps.",
    "08045": "From Garfield County's layer of its voter precincts.",
    "08047": "From Gilpin County's layer of its voting precincts.",
    "08059": "From Jefferson County's layer of its precincts.",
    "08077": "From Mesa County's layer of its voting precincts.",
    "08091": "From Ouray County's layer of its voter precincts.",
    "08097": "From Pitkin County's layer of its voter precincts.",
    "08101": "From Pueblo County's layer of its election precincts.",
    "08107": "From Routt County's layer of its voting precincts.",
    "08109": "From the San Luis Valley GIS/GPS Authority's layer of Saguache County's "
             "voting precincts.",
    "08117": "From Summit County's layer of its voting precincts.",
    "08119": "From Teller County's layer of its precincts as realigned in 2025.",
    "08123": "From Weld County's layer of its precincts in effect since 19 January 2022.",
}

NUMBER_FIELD = {"08001": "Precinct", "08007": "precinctid", "08013": "PRECINCT",
                "08014": "PRECINCT_NAME", "08031": "PRECINCT", "08035": "PRECINCT",
                "08041": "PRECINCT", "08045": "PRECINCT", "08047": "precinctid",
                "08059": "COUNTYPRECINCT", "08077": "Precinct", "08091": "Precinct",
                "08097": "precinct", "08101": "PRECINCT_N", "08107": "PRECINCTID",
                "08109": "Precinct", "08117": "PRECINCTID", "08119": "Precinct",
                "08123": "PRECINCT"}


def _text(v):
    if isinstance(v, float) and v.is_integer():
        v = int(v)
    return str(v).strip() if v is not None and str(v).strip() != "" else None


def read(props):
    g = props.get("_county")
    if g not in NUMBER_FIELD:
        sp.fail(SPEC, "no reader for county %s" % g)
    if g == "08123" and _text(props.get("COUNTY")) != "62":
        sp.fail(SPEC, "a Weld record names another county: %r" % (props,))
    num = _text(props.get(NUMBER_FIELD[g]))
    if not num:
        sp.fail(SPEC, "a record in county %s with no precinct number: %r" % (g, props))
    out = {"key": "%s:%s" % (g, num), "number": num, "countyFips": g,
           "_measure": props.get("_area")}
    if props.get("_edited"):
        out["edited"] = props["_edited"][:10]
    return out


SPEC = sp.Spec(
    tag="co",
    label="build_co_precincts",
    layer=None,
    user_agent="districtry/1.0 (+https://districtry.com/co/)",
    out_fields="",
    expect=2222,
    expect_counties=64,
    counties_drawn=LAYERS,
    state_bbox={"minLng": -109.06, "minLat": 36.99, "maxLng": -102.04, "maxLat": 41.01},
    read=read,
    out_file="co-precincts.json",
    multipart_records=4,
    pace=1.0,
    interval="4",
    required=("key", "number", "countyFips"),
    card_claims=tuple(SOURCES[g] for g in sorted(SOURCES)) + (
        "It draws the precincts of 19 of Colorado's 64 counties",),
    fetcher=sp.CountyLayers(LAYERS),
    clip_to_county=True,
    trim_drawn=True,
    resolve=lambda feats, counties: sp.resolve_overlaps(
        SPEC, feats, counties, CROSS_OVERLAPS, SAME_OVERLAPS),
)

if __name__ == "__main__":
    sp.main(SPEC, __doc__)
