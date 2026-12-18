#!/usr/bin/env python3
"""
Build co/data/app/co-commission-districts.json: the districts county
commissioners are elected from, in the three Colorado counties whose voters
elect commissioners by district, each read from the county's own map.

    python3 co/scripts/build_co_commission_districts.py            # fetch, check, write
    python3 co/scripts/build_co_commission_districts.py --check    # offline
    python3 co/scripts/build_co_commission_districts.py --watch    # has any map changed?

The work is scripts/city_ward_maps.py, which draws Colorado's city council
wards the same way and Alabama's commission districts with the same two county
checks; this file says where each county's map is and how to read it. WHICH
counties are drawn is read from the seats file the County card is built from
(co/data/source/co-county-commission-seats.json): every county with a seat its
own district's voters elect. The Secretary of State's audit files of the
3 November 2026 general show that only El Paso, Arapahoe and Weld (its three
district seats) elect so; every other county's commissioners are elected by
the whole county (co/scripts/build_co_county_commissioners.py, EL PASO,
ARAPAHOE AND WELD ELECT BY DISTRICT), and a district a whole county votes for
is not drawn (Adam's choice is pending on whether to draw those too).

THE MAPS, read on 2026-12-03 (robots.txt first; the ArcGIS Online hosts answer
robots.txt with HTTP 403, which RFC 9309 reads as no policy):
  * El Paso (08041): Commissioner_Districts_Web_Map, whose layers 12 to 16 are
    "Commissioner District 1" to "5", one record each with a COM_DIST, edited
    2026-08 (item d14a1b6af6094afe86125ab31fa9e740, credited to "El Paso
    County, Colorado"). Its terms: "provided for public informational and
    reference purposes", with no ban on copying. The county's own server
    (gisservices.elpasoco.com, HubPublic/CommissionerDistricts) carries the
    same districts under "No part of this document or data contained hereon
    may be reproduced ... or distributed without the specific written approval
    of the Board of County Commissioners", so it is not read. An older layer in
    the same organisation (Commissioner_Districts, edited 2022-01) differs by
    10.45% on the 2020 census, so it is not the map in force.
  * Arapahoe (08005): County_Commissioners layer 5 in the organisation
    "Arapahoe County Online GIS", five records with a DISTRICT_NUM, edited
    2025-05-21; the item names no licence. Its commissioner name field is not
    read.
  * Weld (08123): Commissioner_Districts_open_data layer 0 in Weld County
    Government's organisation, three records "Commissioner District 1" to "3",
    "effective 1/19/2022", edited 2025-11-12. Its terms say it was "developed
    solely for internal use" and give no warranty; they do not forbid copying,
    and the county publishes it as open data.

THE CENSUS CHECK, on every build (census_check in scripts/city_ward_maps.py):
every populated 2020 census block is placed in its district, and the build
stops if a county's largest and smallest districts differ by more than
MAX_RANGE of the even share, if anyone is in two districts, or if the number in
none is not the one recorded in NOWHERE. Measured 2026-12-03: Weld 3.04%,
Arapahoe 3.85%, El Paso 4.02%. Arapahoe's map leaves 18 people at the
county's edge in no district (its districts cover 99.9% of the Census outline).

THE CARD. The County Commission District layer is the engine's
registerCityWardLayer, given the County card's roster: the district, the
commissioner its voters elect, Weld's two seats the whole county elects, how
the seats are elected and where the names come from, then whose map the line
is drawn from, to within 4 metres.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts"))

import city_ward_maps as cwm  # noqa: E402

AGO = "https://services%s.arcgis.com/%s/arcgis/rest/services/%s"
# the most a county's largest and smallest districts may differ, as a share of
# the even share of its 2020 census population (THE CENSUS CHECK above)
MAX_RANGE = 10.0
# people in no district at the county's edge, measured 2026-12-03
NOWHERE = {"08005": 18}
EL_PASO = AGO % ("3", "r1Gf4AJYRBIM0N25",
                 "Commissioner_Districts_Web_Map/FeatureServer/%d")

SOURCES = tuple(
    # El Paso publishes one layer per district: each is a source of its own,
    # and each covers only its own share of the county
    cwm.Source("08041", EL_PASO % (11 + n), "COM_DIST", r"(%d)" % n, records=1,
               covers=1.0, outside=1.0, wards=(str(n),), key="08041-%d" % n,
               drawn_from="El Paso County's own map of its commissioner districts")
    for n in range(1, 6)
) + (
    cwm.Source("08005",  # Arapahoe: covers 99.9%, 0.0% outside
               AGO % ("2", "OSbOBWdLkmvu5I9F", "County_Commissioners/FeatureServer/5"),
               "DISTRICT_NUM", r"([1-5])", records=5, covers=95.0, outside=5.0,
               drawn_from="Arapahoe County's own map of its commissioner districts"),
    cwm.Source("08123",  # Weld: covers 100.0%, 0.0% outside
               AGO % ("", "ewjSqmSyHJnkfBLL", "Commissioner_Districts_open_data/FeatureServer/0"),
               "DISTRICT", r"Commissioner District ([1-3])", records=3, covers=95.0,
               outside=5.0,
               drawn_from="Weld County's own map of its commissioner districts, in effect "
                          "since January 19, 2022"),
)

SPEC = cwm.Spec(
    tag="co",
    label="build_co_commission_districts",
    user_agent="districtry/1.0 (+https://districtry.com/co/)",
    seats_file="co-county-commission-seats.json",
    out_file="co-commission-districts.json",
    sources=SOURCES,
    undrawn={},
    outlines=cwm.county_outlines,
    outlines_from="co/data/app/state-counties.json (the Census Bureau's county outlines)",
    nouns=("county", "counties"),
    card_noun="county commission district card",
    extra_check=cwm.census_check(MAX_RANGE, NOWHERE),
    # each District 1's shapely representative point on its map, measured
    # 2026-12-03: about 5.5 km, 0.9 km and 16 km inside its edge, and inside
    # its county on the County layer's file
    inside=(
        (-104.73453, 39.01350, "08041-1", "a point in El Paso County"),
        (-105.01648, 39.62254, "08005-1", "a point in Arapahoe County"),
        (-104.26199, 40.67541, "08123-1", "a point in Weld County"),
    ),
    # the State Capitol, in Denver, which has no board of county commissioners
    outside=(
        (-104.98480, 39.73930, "the State Capitol, in Denver, which has no commission"),
    ),
)

if __name__ == "__main__":
    cwm.main(SPEC, __doc__)
