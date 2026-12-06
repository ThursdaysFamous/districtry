#!/usr/bin/env python3
"""
Build az/data/app/az-supervisor-districts.json: the supervisorial districts
Arizona's county supervisors are elected from, in the counties that publish a
map of them.

    python3 az/scripts/build_az_supervisor_districts.py            # fetch, check, write
    python3 az/scripts/build_az_supervisor_districts.py --check    # offline
    python3 az/scripts/build_az_supervisor_districts.py --watch    # has a map changed?

The work is scripts/city_ward_maps.py, which draws Utah's, Colorado's,
Alabama's and Nevada's commission districts with the same county outline and
census checks; this file says where each county's map is and how to read it.
WHICH counties are drawn is read from the seats file the County card is built
from (az/data/source/az-county-supervisor-seats.json): every Arizona
supervisor is elected by one district's voters (Arizona Revised Statutes
11-213), and a county is drawn where its page says which district each
supervisor holds and a map below passes the checks. The builder of the County
card (az/scripts/build_az_county_supervisors.py) names the undrawn ones in
its UNDRAWN table, and Greenlee and La Paz name no district at all.

THE MAPS, read on 2026-12-06 with the districtry token, robots.txt first
(services*.arcgis.com answer robots.txt with HTTP 403, which reads as no
policy). Only each layer's district field and geometry are read; the fields
that carry a supervisor's name or contacts never are. Each item's licence was
read first:
  * Cochise (04003): BOS_CochiseCo_2022, owned by the Cochise County GIS
    organisation on ArcGIS Online, three records in `bos`. No licence text.
  * Coconino (04005): Adopted_Districts ("County Supervisor Districts 2025"),
    the Coconino County GIS organisation; the map adopted on 2022-04-12, in
    force from January 2025; five records, "District 1" to "District 5" in
    NAME. A disclaimer, no licence.
  * Maricopa (04013): Maricopa_County_Supervisor_Districts_(2024-), owned by
    the county's Elections Department organisation (item 26c87496), five
    records in `bos`. A disclaimer only. The copy on gis.maricopa.gov is not
    read: its item says it is for internal use only.
  * Mohave (04015): BOS_Districts_Outline, the Mohave County AZ GIS
    organisation, five records in DISTRICT. No licence text. The county's own
    server, mcgis.mohave.gov, disallows every path in its robots.txt and is
    not read.
  * Navajo (04017): SupervisorDistricts layer 9, the Navajo County
    organisation, five records in District. Licensed Creative Commons
    Attribution 4.0, so the card credits the county.
  * Pima (04019): gisdata.pima.gov GISOpenData/Boundaries/MapServer/5, five
    records in DISTRICT. The county's open data terms allow a download and
    use in an application, and not use of the service itself inside another
    public application, so this file is a copy of our own and the app never
    calls the county's server.
  * Pinal (04021): gis.pinal.gov Supervisor_Dist/MapServer/0, five records in
    DISTRICT, "Available for Distribution" (Arizona Revised Statutes 37-178
    as the layer cites it, not read).
  * Yavapai (04025): Supervisor_Districts_for_Yavapai_County layer 8, the
    county's GIS developers organisation, five records in SUPER_DIST. Its item
    describes the districts as approved in 2012. Two controls say this is
    the map in force: the census check below (8.83%), and the county's own
    precincts in effect from 2024 (az/data/app/az-precincts.json, from
    Election_Districts_2024), all 57 of which lie wholly inside one of these
    districts (2026-12-06).
  * Yuma (04027): arcgis.yumacountyaz.gov Elections/MapServer/10, the county's
    own server (robots.txt answers 404), five records in DISTRICT. No licence
    text.

NOT DRAWN (measured 2026-12-06):
  * Apache (04001): the only map found, SupervisorBoundary11102022 (three
    records), is in an ArcGIS Online organisation that does not show its
    owner, so no map published by the county was found.
  * Gila (04007): the county organisation's Election_Geography_view layer 0
    returns 0 records.
  * Graham (04009): the item's licence says commercial use or extraction of
    the data can be purchased.
  * Santa Cruz (04023): the county organisation's County_Supervisor_Districts
    layer 18 draws five districts, "SUPER-1" to "SUPER-5", while the county's
    own page names three supervisors for districts 1 to 3, so which map its
    voters elect by is not settled here.
  Each is on the letters list.

Measured 2026-12-06: the largest and smallest districts differ by Pima
1.88%, Maricopa 3.71%, Pinal 5.10%, Cochise 5.79%, Navajo 6.15%, Yuma 7.50%,
Coconino 8.23%, Yavapai 8.83% and Mohave 9.22% of the even share; nobody in no
district or in two; every map covers 100.0% of its county's Census outline and
lies 0.0% outside it. Every precinct of the seven counties whose precincts the
app draws lies at least 99% inside one district, except one of Navajo's 19
(97.3%).

THE CENSUS CHECK, on every build (census_check in scripts/city_ward_maps.py):
every populated 2020 census block is placed in its district, and the build
stops if the largest and smallest districts differ by more than MAX_RANGE of
the even share, if anyone is in two districts, or if anyone is in none beyond
NOWHERE_MAX.

THE CARD. The Supervisor District layer is the engine's registerCityWardLayer,
given the County card's roster: the district, the supervisor its voters elect,
how the seats are elected and where the names come from, then whose map the
line is drawn from, to within 4 metres.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts"))
import city_ward_maps as cwm  # noqa: E402
sys.path.insert(0, HERE)
from build_az_county_supervisors import UNDRAWN  # noqa: E402

# the most a county's largest and smallest districts may differ, as a share of
# the even share of its 2020 census population (THE CENSUS CHECK above)
MAX_RANGE = 10.0
# county -> the 2020 census people the map leaves in no district, each a
# measured count at the county's edge
NOWHERE_MAX = {}


def src(geoid, layer, field, pattern, records, drawn_from):
    return cwm.Source(geoid, layer, field, pattern, records=records, covers=95.0,
                      outside=5.0, drawn_from=drawn_from)


SOURCES = (
    src("04003", "https://services6.arcgis.com/Yxem0VOcqSy8T6TE/arcgis/rest/services/"
        "BOS_CochiseCo_2022/FeatureServer/0", "bos", r"([1-3])", 3,
        "Cochise County's own map of its supervisor districts"),
    src("04005", "https://services1.arcgis.com/Rlvx5g8pKeK13apH/arcgis/rest/services/"
        "Adopted_Districts/FeatureServer/0", "NAME", r"District ([1-5])", 5,
        "Coconino County's own map of its supervisor districts"),
    src("04013", "https://services.arcgis.com/ykpntM6e3tHvzKRJ/arcgis/rest/services/"
        "Maricopa_County_Supervisor_Districts_(2024-)/FeatureServer/0", "bos", r"([1-5])", 5,
        "the Maricopa County Elections Department's map of the supervisor districts"),
    src("04015", "https://services7.arcgis.com/lmLFfg1NId9XINIK/arcgis/rest/services/"
        "BOS_Districts_Outline/FeatureServer/0", "DISTRICT", r"([1-5])", 5,
        "Mohave County's own map of its supervisor districts"),
    src("04017", "https://services.arcgis.com/cghC2lEIpJ2TRrs5/arcgis/rest/services/"
        "SupervisorDistricts/FeatureServer/9", "District", r"([1-5])", 5,
        "Navajo County's own map of its supervisor districts, shared under the Creative "
        "Commons Attribution 4.0 licence"),
    src("04019", "https://gisdata.pima.gov/arcgis1/rest/services/GISOpenData/Boundaries/"
        "MapServer/5", "DISTRICT", r"([1-5])", 5,
        "Pima County's own map of its supervisor districts"),
    src("04021", "https://gis.pinal.gov/mapping/rest/services/Supervisor_Dist/MapServer/0",
        "DISTRICT", r"([1-5])", 5, "Pinal County's own map of its supervisor districts"),
    src("04025", "https://services1.arcgis.com/BajuNXbtZNiBKFkx/arcgis/rest/services/"
        "Supervisor_Districts_for_Yavapai_County/FeatureServer/8", "SUPER_DIST", r"([1-5])", 5,
        "Yavapai County's own map of its supervisor districts"),
    src("04027", "https://arcgis.yumacountyaz.gov/webgis/rest/services/Elections/MapServer/10",
        "DISTRICT", r"([1-5])", 5, "Yuma County's own map of its supervisor districts"),
)

SPEC = cwm.Spec(
    tag="az",
    label="build_az_supervisor_districts",
    user_agent="districtry/1.0 (+https://districtry.com/az/)",
    seats_file="az-county-supervisor-seats.json",
    out_file="az-supervisor-districts.json",
    sources=SOURCES,
    undrawn=UNDRAWN,
    outlines=cwm.county_outlines,
    outlines_from="az/data/app/state-counties.json (the Census Bureau's county outlines)",
    nouns=("county", "counties"),
    card_noun="supervisor district card",
    extra_check=cwm.census_check(MAX_RANGE, NOWHERE_MAX),
    # each county's District 1's shapely representative point on the map,
    # measured 2026-12-06, each inside its county on the County layer's file
    # (between 1.8 km and 37 km inside its district's edge)
    inside=(
        (-110.43953, 31.50951, "04003-1", "a point in Cochise County"),
        (-112.51366, 35.78727, "04005-1", "a point in Coconino County"),
        (-111.89358, 33.31391, "04013-1", "a point in Maricopa County"),
        (-113.72424, 35.64659, "04015-1", "a point in Mohave County"),
        (-110.64216, 35.98087, "04017-1", "a point in Navajo County"),
        (-111.02505, 32.38131, "04019-1", "a point in Pima County"),
        (-112.06493, 32.99574, "04021-1", "a point in Pinal County"),
        (-112.85557, 34.32470, "04025-1", "a point in Yavapai County"),
        (-114.70138, 32.64920, "04027-1", "a point in Yuma County"),
    ),
    # each county's shapely representative point on the County layer's file,
    # measured 2026-12-06; neither county's districts are drawn
    outside=(
        (-109.44495, 35.23559, "a point in Apache County"),
        (-110.81210, 31.52945, "a point in Santa Cruz County"),
    ),
)

if __name__ == "__main__":
    cwm.main(SPEC, __doc__)
