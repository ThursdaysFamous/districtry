#!/usr/bin/env python3
"""
Build mt/data/app/mt-city-wards.json: the five council wards of Billings, the
six of Missoula and the twelve commissioner districts of Butte-Silver Bow,
each read from the map its city publishes.

    python3 mt/scripts/build_mt_city_wards.py            # fetch, check, write
    python3 mt/scripts/build_mt_city_wards.py --check    # offline
    python3 mt/scripts/build_mt_city_wards.py --watch    # has any map changed?

The work is scripts/city_ward_maps.py; this file says where each map is and
how to read it. WHICH cities are drawn is read from the seats file the council
roster is built from (mt/data/source/mt-city-council-seats.json): every city
with a seat its own ward's or district's voters elect. Great Falls, Bozeman
and Helena elect every seat at large and have no wards.

THE MAPS, read on 2026-11-28:
  * Billings: layer 3 of ArcOnline_Public/Election_Districts_EXT on
    billingsgis.com, the city's own map server, five records with a WARD
    number and the ward's two members, whose names are the ten the city's
    page names now. The city's Election Districts map draws this layer.
  * Missoula: "Council Wards", layer 1 of Council_Wards_mso on ArcGIS Online,
    "City of Missoula authoritative data service for its Council Wards",
    eleven records with a WardNumber: Ward 6 is published as six records, one
    large and five small islands of the city, which are drawn as further
    parts of the ward. The city's City Council page links its ward map, which
    draws this layer. Its records were last rewritten on 2026-11-26, and the
    city's PDF ward map was updated on 2026-11-23.
  * Butte-Silver Bow: "Commissioner_Districts", layer 0 of a service on
    ArcGIS Online in the city and county's own organisation, twelve records
    with a District number, from the district finder the Council of
    Commissioners page links. The layer is named "Districts_2021" and was last
    edited on 2023-03-21; its names still list a District 1 commissioner the
    city and county has since replaced, and the builder asks the layer for its
    district field and nothing else. The Montana State Library publishes every county's
    commissioner districts on gisservice.mt.gov, whose robots.txt disallows
    /arcgis/, so it was not read.

IS EACH THE MAP IN FORCE. Measured 2026-11-28 against the Census Bureau's
2020 blocks (each populated block's internal point inside the Census outline
of the city): Billings' wards hold 23,350 to 23,530 people, 0.8% apart around
an equal share, which is what a map drawn on the 2020 census looks like.
Butte-Silver Bow's districts hold 2,756 to 3,102, and District 12 2,411; the
layer's own population fields give every district 2,844 to 2,857 people.
District 12 also takes in the town of Walkerville, which the Census draws
outside Butte-Silver Bow (the layer answers District 12 at Walkerville's
internal point), so its people are not counted here. Missoula's wards hold 10,850
to 14,334, 28.3% apart: either the map was not drawn on the 2020 census, or
the city has grown unevenly since. It is the map the city publishes and links
from its City Council page, and the card says whose map it is.

EACH IS A MAP OF ITS CITY, measured the same day against the Census outline
of the place: Billings' wards cover 99.4% of it and 0.8% of the wards lies
outside it, with 110 people in no ward; Missoula's cover 99.6% and 3.5% lies
outside, 33 people in no ward; Butte-Silver Bow's districts cover all of it
and 0.4% lies outside (Walkerville), no one in no district. The floors and
ceilings below are five points from those shares.

PUBLISHING GAPS, recorded as evidence for the state-publishing ask (gap
mt-municipal-officeholders): no state office publishes a map of any Montana
city's wards that this project may read.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts"))
sys.path.insert(0, HERE)

import build_mt_city_councils as councils  # noqa: E402
import city_ward_maps as cwm  # noqa: E402

SOURCES = (
    cwm.Source("3006550",  # Billings: covers 99.4%, 0.8% outside
               "https://billingsgis.com/arcgis_public/rest/services/ArcOnline_Public/"
               "Election_Districts_EXT/MapServer/3",
               "WARD", r"([1-5])", records=5, covers=94.4, outside=5.8,
               drawn_from="the City of Billings' own map of its wards"),
    cwm.Source("3050200",  # Missoula: covers 99.6%, 3.5% outside
               "https://services.arcgis.com/HfwHS0BxZBQ1E5DY/ArcGIS/rest/services/"
               "Council_Wards_mso/FeatureServer/1",
               "WardNumber", r"([1-6])", records=11, parts=5, covers=94.6, outside=8.5,
               drawn_from="the City of Missoula's own map of its wards"),
    cwm.Source("3011397",  # Butte-Silver Bow: covers 100.0%, 0.4% outside
               "https://services.arcgis.com/fx7Bgf8S8sf5BcNs/arcgis/rest/services/"
               "Commissioner_Districts/FeatureServer/0",
               "District", r"(\d{1,2})", records=12, covers=95.0, outside=5.4,
               drawn_from="Butte-Silver Bow's own map of its commissioner districts"),
)

SPEC = cwm.Spec(
    tag="mt",
    label="build_mt_city_wards",
    user_agent="districtry/1.0 (+https://districtry.com/mt/)",
    seats_file="mt-city-council-seats.json",
    out_file="mt-city-wards.json",
    sources=SOURCES,
    undrawn=councils.SPEC.undrawn,
    card_claims=(
        "the map its city publishes",
    ),
    # Each more than 600 metres from every ward edge on its map and inside
    # the Census's outline of the city; the ward given is the one the map's
    # own layer answered when asked about the point on 2026-11-28.
    inside=(
        (-108.51280, 45.79208, "3006550-1", "a point in Billings"),
        (-114.00059, 46.86325, "3050200-3", "a point in Missoula"),
        (-112.52402, 45.98981, "3011397-7", "a point in Butte-Silver Bow"),
    ),
    # The Census's internal point of each place (TIGERweb, read 2026-11-28).
    outside=(
        (-111.29997, 47.50252, "a point in Great Falls, which elects at large"),
        (-111.05755, 45.68392, "a point in Bozeman, which elects at large"),
        (-112.01875, 46.59547, "a point in Helena, which elects at large"),
    ),
)

if __name__ == "__main__":
    cwm.main(SPEC, __doc__)
