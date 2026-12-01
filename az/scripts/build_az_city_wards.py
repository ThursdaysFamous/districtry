#!/usr/bin/env python3
"""
Build az/data/app/az-city-wards.json: the council districts of six of
Arizona's cities of 25,000 or more, each read from Maricopa County Elections'
map of city council districts.

    python3 az/scripts/build_az_city_wards.py            # fetch, check, write
    python3 az/scripts/build_az_city_wards.py --check    # offline
    python3 az/scripts/build_az_city_wards.py --watch    # has any map changed?

The work is scripts/city_ward_maps.py; this file says where each map is and
how to read it. WHICH cities are drawn is read from the seats file the council
roster is built from (az/data/source/az-city-council-seats.json): every city
with a seat its own district's voters elect. Tucson ties each seat to a ward
and elects it citywide, so where a reader lives does not change who
represents them, and it is not drawn.

THE MAP, read on 2026-11-28: Maricopa_County_City_Council_Districts layer 0
in Maricopa County's organisation (the county runs these cities' elections),
76 records, each with a Juris (the city) and a BdName ("PHOENIX DIST 1",
"GLENDALE DIST 2 - SAHUARO", "PEORIA DIST 5 - ACACIA"); last edited 1
January 2026. Every district is in the layer twice, as two records with the
same shape, so each city's records are merged by district (`dissolve`)
without the closing that fills hairline gaps, which identical shapes do not
have. Phoenix has eight districts and Mesa, Glendale, Peoria, Surprise and
Buckeye six each. Glendale's districts carry their names, which are the names
the city's council page uses (Cholla, Sahuaro, Barrel, Ocotillo, Cactus and
Yucca). Peoria's council page names its districts (Acacia, Ironwood,
Mesquite, Palo Verde, Pine and Willow) without numbers, and the county gives
both; the seats file keys them by the county's number because Palo Verde is
two words. Surprise's districts carry names in the county's layer, and the
city's own pages number them, so they are drawn by number.

IS EACH THE MAP IN FORCE. Measured 2026-11-28 against the Census Bureau's 2020
blocks (each populated block's internal point inside the Census outline of the
city), the spread between the most and least populous district: Phoenix 4.0%,
Mesa 8.0%, Glendale 8.0%, Peoria 9.8%, Surprise 7.4%, Buckeye 7.4%, each
under 10%, which a map drawn from the 2020 census would be. Surprise's
redistricting page says its present map was adopted on 6 June 2023 for the
2024 elections. 42 people of 2020 in Phoenix and 60 in Buckeye are in no
district, on the city's edge.

EACH IS A MAP OF ITS CITY, measured the same day against the Census outline of
the place (share of the city covered, share of the map outside it), written
beside each source below. The floors and ceilings are five points from those
shares. The county draws its districts over ground outside the cities as
well: 26.2% of Glendale's districts, 9.1% of Mesa's and 7.6% of Buckeye's lie
outside the city's outline, much of it county islands inside the city's outer
line (Glendale's 61.8 km2 outside, 22.4 km2 of it islands; Buckeye's 84.0 km2,
81.1 of it islands). A point there is in no city, so its voters elect no
council member, and every district is cut to the Census outline of its city
(`clip`) after it is measured; the card says so.

PUBLISHING GAPS, recorded as evidence for the state-publishing ask (gap
az-municipal-officeholders): no state office publishes a map of any Arizona
city's council districts; Maricopa County's is the only map, and it covers
only the cities whose elections the county runs.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts"))
sys.path.insert(0, HERE)

import build_az_city_councils as councils  # noqa: E402
import city_ward_maps as cwm  # noqa: E402

MARICOPA = ("https://services.arcgis.com/ykpntM6e3tHvzKRJ/arcgis/rest/services/"
            "Maricopa_County_City_Council_Districts/FeatureServer/0")
GLENDALE = {"CHOLLA": "Cholla", "SAHUARO": "Sahuaro", "BARREL": "Barrel",
            "OCOTILLO": "Ocotillo", "CACTUS": "Cactus", "YUCCA": "Yucca"}


def _city(geoid, juris, pattern, districts, covers, outside, rename=None):
    return cwm.Source(geoid, MARICOPA, "BdName", pattern, records=2 * districts, parts=districts,
                      covers=covers, outside=outside, where="Juris='%s'" % juris,
                      dissolve=True, dissolve_close=False, rename=rename, clip=True,
                      drawn_from="Maricopa County Elections' map of %s's council districts, "
                      "cut to the Census Bureau's outline of the city" % juris.title())


SOURCES = (
    # Phoenix: covers 99.9%, 0.7% outside
    _city("0455000", "PHOENIX", r"PHOENIX DIST ([1-8])", 8, covers=94.9, outside=5.7),
    # Mesa: covers 99.8%, 9.1% outside
    _city("0446000", "MESA", r"MESA DIST ([1-6])", 6, covers=94.8, outside=14.1),
    # Glendale: covers 100.0%, 26.2% outside
    _city("0427820", "GLENDALE", r"GLENDALE DIST [1-6] - ([A-Z]+)", 6, covers=95.0, outside=31.2,
          rename=GLENDALE),
    # Peoria: covers 99.9%, 0.3% outside. Each number held to the name Peoria's
    # page gives it, so a renumbering stops the build
    _city("0454050", "PEORIA", r"PEORIA DIST ([1-6]) - (?:(?<=1 - )MESQUITE|(?<=2 - )IRONWOOD|"
          r"(?<=3 - )PALO VERDE|(?<=4 - )WILLOW|(?<=5 - )ACACIA|(?<=6 - )PINE)", 6,
          covers=94.9, outside=5.3),
    # Surprise: covers 99.6%, 0.2% outside
    _city("0471510", "SURPRISE", r"SURPRISE DIST ([1-6]) - [A-Z ]+", 6, covers=94.6, outside=5.2),
    # Buckeye: covers 99.6%, 7.6% outside
    _city("0407940", "BUCKEYE", r"BUCKEYE DIST ([1-6])", 6, covers=94.6, outside=12.6),
)

SPEC = cwm.Spec(
    tag="az",
    label="build_az_city_wards",
    user_agent="districtry/1.0 (+https://districtry.com/az/)",
    seats_file="az-city-council-seats.json",
    out_file="az-city-wards.json",
    sources=SOURCES,
    undrawn=councils.SPEC.undrawn,
    card_claims=(
        "the map its county publishes",
    ),
    inside=(
        (-112.65154, 33.41070, "0407940-1", "a point in Buckeye"),
        (-112.18598, 33.57267, "0427820-Barrel", "a point in Glendale"),
        (-111.79664, 33.44477, "0446000-1", "a point in Mesa"),
        (-112.21593, 33.58576, "0454050-5", "a point in Peoria"),
        (-112.16262, 33.73343, "0455000-1", "a point in Phoenix"),
        (-112.44482, 33.72543, "0471510-1", "a point in Surprise"),
    ),
    outside=(
        (-112.33565, 33.52229, "a county island inside Glendale's outer line, in the county's "
                               "district map and in no city (TIGERweb, 2026-11-28)"),
        (-110.92648, 32.22174, "a point in Tucson, whose wards the whole city elects"),
        (-111.84130, 33.30297, "a point in Chandler, which elects its council at large"),
    ),
)

if __name__ == "__main__":
    cwm.main(SPEC, __doc__)
