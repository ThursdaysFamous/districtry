#!/usr/bin/env python3
"""
Build nv/data/app/nv-city-wards.json: the council wards of Las Vegas (six),
Henderson (four), Reno (six), North Las Vegas (four) and Sparks (five), each
read from a map its city or its county publishes.

    python3 nv/scripts/build_nv_city_wards.py            # fetch, check, write
    python3 nv/scripts/build_nv_city_wards.py --check    # offline
    python3 nv/scripts/build_nv_city_wards.py --watch    # has any map changed?

The work is scripts/city_ward_maps.py; this file says where each map is and
how to read it. WHICH cities are drawn is read from the seats file the council
roster is built from (nv/data/source/nv-city-council-seats.json): every city
with a seat its own ward's voters elect. Carson City elects its mayor and all
four supervisors at large, so its wards decide only where a supervisor must
live, and they are not drawn.

THE MAPS, read on 2026-11-28:
  * Las Vegas: "Six Council Wards" (CLV_WARDS), layer 337 of Council_Wards on
    ArcGIS Online in the City of Las Vegas' own organisation, six records with
    a WARD number and 84 more with WARD '0', the islands of unincorporated
    Clark County inside the city, which the builder leaves out. Its records
    were last rewritten in September 2026.
  * Henderson: "City Council Wards", layer 2 of
    public/OpenDataAdministrativeBoundaries on the City of Henderson's own map
    server, four records with a WARD number and the ward's member, whose names
    are the four the city's page names now.
  * Reno: "City Wards", layer 0 of PublicWorks/City_Wards on the City of
    Reno's own map server, six records with a WARD_NUM. The city's older
    Reno_Wards service draws five wards and was not used.
  * North Las Vegas: the city publishes no ward map this project could find
    (its own site refuses this project's reader with an Akamai "Access
    Denied", and ArcGIS Online lists none). Clark County's GIS office
    publishes every city's wards in the county as "Ward", layer 5 of
    OpenData/PoliticalBoundaries on the county's map server ("Clark County
    Voter Wards" in its free-data dictionary); the builder reads the four
    records with PLACE 80 and a WARD number, which are labelled with the four
    members the city's page names now.
  * Sparks: "Wards", layer 4 of Accela/AccelaSparks on the City of Sparks' own
    map server, five records with a Ward number and the ward's member, whose
    names are the five the city's page names now.

IS EACH THE MAP IN FORCE. Measured 2026-11-28 against the Census Bureau's
2020 blocks (each populated block's internal point inside the Census outline
of the city): Las Vegas' wards hold 104,417 to 109,401 people, 4.7% apart;
Reno's 43,038 to 45,003, 4.5%; North Las Vegas' 64,269 to 66,735, 3.8%; and
Sparks' 21,218 to 22,144, 4.3%: each is what a map drawn on the 2020 census
looks like. Henderson's hold 71,616 to 90,148, 23.3% apart, so its map was
not drawn to equal 2020 census counts. It is the map the city publishes, and
Clark County's ward layer draws the same lines (it gives every Henderson ward
the same people); the card says whose map it is. Clark County's layer gives
Las Vegas' wards the same people as the city's own, to within 90 a ward.

EACH IS A MAP OF ITS CITY, measured the same day against the Census outline
of the place: each map covers 99.9% of its city and 0.2% or less of it lies
outside. The maps of Las Vegas, Henderson, North Las Vegas and Sparks leave
no one in no ward, and Reno's leaves 52 people. The floors and ceilings below are five points
from those shares.

PUBLISHING GAPS, recorded as evidence for the state-publishing ask (gap
nv-municipal-officeholders): no state office publishes a map of any Nevada
city's wards, and North Las Vegas publishes none that this project could
read.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts"))
sys.path.insert(0, HERE)

import build_nv_city_councils as councils  # noqa: E402
import city_ward_maps as cwm  # noqa: E402

SOURCES = (
    cwm.Source("3240000",  # Las Vegas: covers 99.9%, 0.2% outside
               "https://services1.arcgis.com/F1v0ufATbBQScMtY/ArcGIS/rest/services/"
               "Council_Wards/FeatureServer/337",
               "WARD", r"([1-6])", where="WARD<>'0'", records=6, covers=94.9, outside=5.2,
               drawn_from="the City of Las Vegas' own map of its wards"),
    cwm.Source("3231900",  # Henderson: covers 99.9%, 0.1% outside
               "https://maps.cityofhenderson.com/arcgis/rest/services/public/"
               "OpenDataAdministrativeBoundaries/MapServer/2",
               "WARD", r"([1-4])", records=4, covers=94.9, outside=5.1,
               drawn_from="the City of Henderson's own map of its wards"),
    cwm.Source("3260600",  # Reno: covers 99.9%, 0.1% outside
               "https://pwmaps.reno.gov/server/rest/services/PublicWorks/City_Wards/MapServer/0",
               "WARD_NUM", r"([1-6])", records=6, covers=94.9, outside=5.1,
               drawn_from="the City of Reno's own map of its wards"),
    cwm.Source("3251800",  # North Las Vegas: covers 99.9%, 0.0% outside
               "https://maps.clarkcountynv.gov/arcgis/rest/services/OpenData/"
               "PoliticalBoundaries/MapServer/5",
               "WARD", r"([1-4])", where="PLACE=80 AND WARD>0", records=4, covers=94.9,
               outside=5.0,
               drawn_from="Clark County's map of North Las Vegas' wards"),
    cwm.Source("3268400",  # Sparks: covers 99.9%, 0.1% outside
               "https://gis.sparksnv.gov/server/rest/services/Accela/AccelaSparks/MapServer/4",
               "Ward", r"([1-5])", records=5, covers=94.9, outside=5.1,
               drawn_from="the City of Sparks' own map of its wards"),
)

SPEC = cwm.Spec(
    tag="nv",
    label="build_nv_city_wards",
    user_agent="districtry/1.0 (+https://districtry.com/nv/)",
    seats_file="nv-city-council-seats.json",
    out_file="nv-city-wards.json",
    sources=SOURCES,
    undrawn=councils.SPEC.undrawn,
    card_claims=(
        "the map its city publishes",
    ),
    # Each more than 800 metres from every ward edge on its map and inside
    # the Census's outline of the city; the ward given is the one the map's
    # own layer answered when asked about the point on 2026-11-28.
    inside=(
        (-115.24241, 36.18096, "3240000-1", "a point in Las Vegas"),
        (-115.10770, 35.96084, "3231900-2", "a point in Henderson"),
        (-119.76715, 39.48910, "3260600-3", "a point in Reno"),
        (-115.14708, 36.28208, "3251800-4", "a point in North Las Vegas"),
        (-119.72435, 39.59635, "3268400-5", "a point in Sparks"),
    ),
    # The Census's internal point of each place (TIGERweb, read 2026-11-28).
    outside=(
        (-119.74737, 39.15306, "a point in Carson City, which elects every seat at large"),
        (-115.13552, 36.08715, "a point in Paradise, which no city governs"),
        (-119.77712, 39.61032, "a point in Sun Valley, which no city governs"),
    ),
)

if __name__ == "__main__":
    cwm.main(SPEC, __doc__)
