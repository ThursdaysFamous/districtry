#!/usr/bin/env python3
"""
Build ut/data/app/ut-commission-districts.json: the districts county council
and commission members are elected from, in the Utah counties whose own page
says each district's voters elect a member.

    python3 ut/scripts/build_ut_commission_districts.py            # fetch, check, write
    python3 ut/scripts/build_ut_commission_districts.py --check    # offline
    python3 ut/scripts/build_ut_commission_districts.py --watch    # has the map changed?

The work is scripts/city_ward_maps.py, which draws Colorado's, Alabama's and
Nevada's commission districts with the same county outline and census checks;
this file says where each county's map is and how to read it. WHICH counties
elect by district is read from the seats file the County card is built from
(ut/data/source/ut-county-commission-seats.json): Salt Lake (six district
seats beside three at large) and Grand (five district seats beside two at
large), each from the county's own page. Morgan, Tooele, Wasatch and Cache
name districts or regions but their pages do not say whether a district's own
voters elect its member, so they are not drawn.

THE MAPS, read on 2026-12-03 with the districtry token (robots.txt first:
services1.arcgis.com and services.arcgis.com answer robots.txt with HTTP 403,
which reads as no policy):
  * Salt Lake (49035): the county clerk's layer
    Clerk_County_Council_Boundaries_2022to2032, owned by the Salt Lake County
    organisation on ArcGIS Online, six records numbered 1 to 6 in DISTRICT. Its
    item carries no licence text. The county's other council layers carry
    each member's name and e-mail; they are not read.
  * Grand (49019): the county's layer "Grand County Voting Districts 2022"
    (District_Modified_Dissolved), five records numbered 1 to 5 in districtr,
    owned by the Grand County organisation; its item carries no licence text.
    The county's Voting District Map page links its Voter Dashboard, whose map
    (modified 2025-10-29) draws "Grand County Districts" from
    Voting/Voting_Districts_2022 on gis.grandcountyutah.net:6443, which resets
    this reader's connection on robots.txt, so that copy is not read. Control,
    2026-12-03: the county's 2022 precinct layer (New_Precincts, 29 records,
    each with its District), merged by district, covers each of the five
    districts with 0.000 km2 of difference.

Measured 2026-12-03: Salt Lake 1.02% (196,524 to 198,540 people, the figures
the clerk's layer itself records), Grand 5.95% (1,877 to 1,992); nobody in no
district; both maps cover 100.0% of the county's Census outline and lie 0.0%
outside it.

THE CENSUS CHECK, on every build (census_check in scripts/city_ward_maps.py):
every populated 2020 census block is placed in its district, and the build
stops if the largest and smallest districts differ by more than MAX_RANGE of
the even share, if anyone is in two districts, or if anyone is in none.

THE CARD. The County Commission District layer is the engine's
registerCityWardLayer, given the County card's roster: the district, the
member its voters elect, how the seats are elected and where the names come
from, then whose map the line is drawn from, to within 4 metres.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts"))
import city_ward_maps as cwm  # noqa: E402

# the most a county's largest and smallest districts may differ, as a share of
# the even share of its 2020 census population (THE CENSUS CHECK above)
MAX_RANGE = 10.0

SOURCES = (
    cwm.Source("49035",
               "https://services1.arcgis.com/DJP723NX3ukQ2LtF/ArcGIS/rest/services/"
               "Clerk_County_Council_Boundaries_2022to2032/FeatureServer/0",
               "DISTRICT", r"([1-6])(?:\.0)?", records=6, covers=95.0, outside=5.0,
               drawn_from="the Salt Lake County Clerk's map of its council districts"),
    cwm.Source("49019",
               "https://services.arcgis.com/0E4njVXbuDRKPlUN/arcgis/rest/services/"
               "District_Modified_Dissolved/FeatureServer/0",
               "districtr", r"([1-5])(?:\.0)?", records=5, covers=95.0, outside=5.0,
               drawn_from="Grand County's own map of its 2022 voting districts"),
)
DRAWN = {s.geoid for s in SOURCES}

SPEC = cwm.Spec(
    tag="ut",
    label="build_ut_commission_districts",
    user_agent="districtry/1.0 (+https://districtry.com/ut/)",
    seats_file="ut-county-commission-seats.json",
    out_file="ut-commission-districts.json",
    sources=SOURCES,
    undrawn={},
    outlines=cwm.county_outlines,
    outlines_from="ut/data/app/state-counties.json (the Census Bureau's county outlines)",
    nouns=("county", "counties"),
    card_noun="county commission district card",
    extra_check=cwm.census_check(MAX_RANGE),
    # each district's shapely representative point on the map, measured
    # 2026-12-03: Salt Lake District 1's about 5.7 km inside its edge and Grand
    # District 1's about 37 km, each inside its county on the County layer's file
    inside=(
        (-112.03593, 40.80176, "49035-1", "a point in Salt Lake County"),
        (-109.57451, 38.99910, "49019-1", "a point in Grand County"),
    ),
    # inside Utah County on the County layer's file, measured 2026-12-03; its
    # commission is not drawn
    outside=(
        (-111.65853, 40.23384, "a point in Utah County"),
    ),
)

if __name__ == "__main__":
    cwm.main(SPEC, __doc__)
