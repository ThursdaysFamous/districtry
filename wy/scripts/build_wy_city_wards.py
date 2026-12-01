#!/usr/bin/env python3
"""
Build wy/data/app/wy-city-wards.json: the three council wards of Cheyenne and
the three of Casper, each read from the map its city or its city's joint GIS
office publishes.

    python3 wy/scripts/build_wy_city_wards.py            # fetch, check, write
    python3 wy/scripts/build_wy_city_wards.py --check    # offline
    python3 wy/scripts/build_wy_city_wards.py --watch    # has either map changed?

The work is scripts/city_ward_maps.py; this file says where each map is and
how to read it. WHICH cities are drawn is read from the seats file the council
roster is built from (wy/data/source/wy-city-council-seats.json): every city
with a seat its own ward's voters elect, less the cities
wy/scripts/build_wy_city_councils.py names in `NOT_DRAWN` (Gillette and
Laramie, each with its reason).

THE MAPS, read on 2026-11-28:
  * Cheyenne: the "City Council" layer, layer 1 of
    administrative_restricted_CLK on maps.clcgisc.com, the map server of the
    Cheyenne/Laramie County GIS Cooperative, three records with a `district`
    number and the ward's council members. Cheyenne's Municipal Elections
    page links the cooperative's voter information map, whose web map draws
    this layer as "City Council". Its names were last edited on 2024-04-22
    and still list a Ward 1 member the city has since replaced; the builder
    asks the layer for its district field and nothing else.
  * Casper: "Casper Ward Boundaries", layer 0 of
    Administrative/Casper_Ward_Boundaries on maps.casperwy.gov, three records
    with a WARDID and the ward's councilors, whose names are the nine the
    city's page names now, citing Ordinance No. 3-22. The city's Ward Map page
    links the city's ward map, whose web map draws this layer.

IS EACH THE MAP IN FORCE. Measured 2026-11-28 against the Census Bureau's
2020 blocks (each populated block's internal point inside the Census outline
of the city): Cheyenne's wards hold 21,011 to 22,435 people, 6.5% apart
around an equal share, and Casper's 19,200 to 20,301, 5.6% apart, which is
what a map drawn on the 2020 census looks like.

EACH IS A MAP OF ITS CITY, measured the same day against the Census outline
of the place: Cheyenne's wards cover 99.3% of it and 2.0% of the wards lies
outside it; Casper's cover 73.5% of it and 0.1% lies outside it. The 26.5% of
Casper the map leaves out is ground with almost no one on it: 13 of the
city's 59,038 people live in no ward, and the largest piece left out lies
north of the river around 42.8724, -106.3306. Cheyenne also has 13 people in
no ward. The floors and ceilings below are five points from those shares.

PUBLISHING GAPS, recorded as evidence for the state-publishing ask (gap
wy-municipal-officeholders): no state office publishes a map of any Wyoming
city's wards.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts"))
sys.path.insert(0, HERE)

import build_wy_city_councils as councils  # noqa: E402
import city_ward_maps as cwm  # noqa: E402

SOURCES = (
    cwm.Source("5613900",  # Cheyenne: covers 99.3%, 2.0% outside
               "https://maps.clcgisc.com/server/rest/services/administrative_restricted_CLK/"
               "administrative_restricted_CLK/FeatureServer/1",
               "district", r"([1-3])", records=3, covers=94.3, outside=7.0,
               drawn_from="the Cheyenne/Laramie County GIS Cooperative's map of the "
                          "city's wards"),
    cwm.Source("5613150",  # Casper: covers 73.5%, 0.1% outside
               "https://maps.casperwy.gov/nrgisc/rest/services/Administrative/"
               "Casper_Ward_Boundaries/MapServer/0",
               "WARDID", r"([1-3])", records=3, covers=68.5, outside=5.1,
               drawn_from="the City of Casper's own map of its wards"),
)

SPEC = cwm.Spec(
    tag="wy",
    label="build_wy_city_wards",
    user_agent="districtry/1.0 (+https://districtry.com/wy/)",
    seats_file="wy-city-council-seats.json",
    out_file="wy-city-wards.json",
    sources=SOURCES,
    undrawn=councils.SPEC.undrawn,
    card_claims=(
        "the map its city publishes",
    ),
    # Each more than 1,300 metres from every ward edge on its map and inside
    # the Census's outline of the city; the ward given is the one the map's
    # own layer answered when asked about the point on 2026-11-28.
    inside=(
        (-104.81390, 41.13329, "5613900-1", "a point in Cheyenne"),
        (-106.27951, 42.84189, "5613150-3", "a point in Casper"),
    ),
    # The Census's internal point of each place (TIGERweb, read 2026-11-28).
    outside=(
        (-105.60647, 41.31181, "a point in Laramie, whose wards are not drawn"),
        (-105.49894, 44.27258, "a point in Gillette, whose wards are not drawn"),
    ),
)

if __name__ == "__main__":
    cwm.main(SPEC, __doc__)
