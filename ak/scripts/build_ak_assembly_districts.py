#!/usr/bin/env python3
"""
Build ak/data/app/ak-assembly-districts.json: the assembly districts of the
Alaska boroughs whose districts elect their own members, each from the map
the borough publishes.

    python3 ak/scripts/build_ak_assembly_districts.py            # fetch, check, write
    python3 ak/scripts/build_ak_assembly_districts.py --check    # offline
    python3 ak/scripts/build_ak_assembly_districts.py --watch    # has a map changed?

The work is scripts/city_ward_maps.py, which draws Arizona's, Utah's,
Colorado's, Alabama's and Nevada's county board districts with the same county
outline and census checks; this file says where each borough's map is and how
to read it. WHICH boroughs are drawn is read from the seats file the Borough
card is built from (ak/data/source/ak-borough-assembly-seats.json): every
borough with a seat its own district's voters elect, which are Kenai
Peninsula and Matanuska-Susitna (ak/scripts/build_ak_borough_officials.py
says what shows it for each). Anchorage's six districts are drawn by the
Anchorage Assembly District layer (ak/scripts/build_ak_city_wards.py), from
the City card's roster. Denali and Juneau tie seats to districts and every
voter votes for every seat, so neither is drawn; the other boroughs' pages do
not say how their seats are elected.

THE MAPS, read on 2026-12-06 with the districtry token, robots.txt first
(services*.arcgis.com answer robots.txt with HTTP 403, which reads as no
policy). Only each layer's district field and geometry are read; the fields
that carry a member's name, telephone, e-mail address or photograph never
are. Each item's licence was read first:
  * Kenai Peninsula (02122): "KPB Assembly Districts" (Assembly_Districts_view,
    item 492a253a, owned by the Kenai Peninsula Borough organisation, "the
    election districts ... as described in Chapter 22.30 of the Kenai
    Peninsula Borough Code"), nine records in District_Number. A disclaimer of
    liability, no licence.
  * Matanuska-Susitna (02170): "Administrative Assembly Districts" on the
    borough's own server, maps.matsugov.us (robots.txt read first), item
    5881a893, owned by the Matanuska-Susitna Borough organisation, seven
    records in DISTNUM; its description says the districts were redrawn after
    the 2020 census. Its licence designates the data copyrighted, lets a
    recipient "use this digital data as a source for which to create other
    electronic data, electronic maps, or paper maps", bars passing the
    original data to a third party "without value added or without the
    written authorization" of the borough's Office of Information Technology,
    and asks a published dataset to carry its citation and say how the data
    were changed, which the card's line does (`drawn_from`).

MEASURED 2026-12-06 (the build prints each figure): Matanuska-Susitna's map
covers 100.0% of the borough's Census outline and Kenai Peninsula's 76.3%
(SOURCES says why), neither reaching past it. 2020 census people per district
differ by 8.71% in Kenai Peninsula (6,226 to 6,795) and 8.09% in
Matanuska-Susitna (14,647 to 15,884), and nobody is in no district.

THE CENSUS CHECK, on every build (census_check in scripts/city_ward_maps.py):
every populated 2020 census block is placed in its district, and the build
stops if the largest and smallest districts differ by more than MAX_RANGE of
the even share, if anyone is in two districts, or if anyone is in none beyond
NOWHERE_MAX.

THE CARD. The Borough Assembly District layer is the engine's
registerCityWardLayer, given the Borough card's roster: the district, the
members its voters elect, how the seats are elected and where the names come
from, then whose map the line is drawn from, to within 4 metres.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts"))
import city_ward_maps as cwm  # noqa: E402

# the most a borough's largest and smallest districts may differ, as a share
# of the even share of its 2020 census population (THE CENSUS CHECK above)
MAX_RANGE = 10.0
# borough -> the 2020 census people the map leaves in no district, each a
# measured count at the borough's edge
NOWHERE_MAX = {}

SOURCES = (
    cwm.Source("02122",
               "https://services.arcgis.com/ba4DH9pIcqkXJVfl/arcgis/rest/services/"
               "Assembly_Districts_view/FeatureServer/0",
               # covers 76.3% of the Census outline (measured 2026-12-06): the
               # outline takes in Cook Inlet and Gulf of Alaska water, 35.2% of
               # its area by the Census's own AREAWATER and AREALAND (TIGERweb
               # State_County layer 1, read 2026-12-06: 22,543 and 41,484 km2),
               # and the census check places every populated block in a district
               "District_Number", r"([1-9])", records=9, covers=75.0, outside=5.0,
               drawn_from="the Kenai Peninsula Borough's own map"),
    cwm.Source("02170",
               "https://maps.matsugov.us/map/rest/services/OpenData/"
               "Administrative_AssemblyDistricts/FeatureServer/0",
               "DISTNUM", r"([1-7])", records=7, covers=80.0, outside=5.0,
               # the citation the borough's licence asks for, with the date the
               # item was last modified (2026-08-31, read 2026-12-06); the card
               # adds that the lines are drawn to within 4 metres
               drawn_from="the Matanuska-Susitna Borough's own map. \"Administrative Assembly "
                          "Districts\", current as of August 31, 2026, was originally obtained "
                          "from the Matanuska-Susitna Borough Office of Information Technology, "
                          "and was used to create this product. The Matanuska-Susitna Borough "
                          "assumes no responsibility for the completeness or accuracy of the "
                          "data contained within"),
)

SPEC = cwm.Spec(
    tag="ak",
    label="build_ak_assembly_districts",
    user_agent="districtry/1.0 (+https://districtry.com/ak/)",
    seats_file="ak-borough-assembly-seats.json",
    out_file="ak-assembly-districts.json",
    sources=SOURCES,
    undrawn={},
    outlines=cwm.county_outlines,
    outlines_from="ak/data/app/state-counties.json (the Census Bureau's borough outlines)",
    nouns=("borough", "boroughs"),
    card_noun="borough assembly district card",
    extra_check=cwm.census_check(MAX_RANGE, NOWHERE_MAX),
    # the point farthest inside each borough's District 1 on the map
    # (measured 2026-12-06 in Alaska Albers: 2.0 km inside Kenai Peninsula's,
    # 11.0 km inside Matanuska-Susitna's), each inside its borough on the
    # Borough layer's file
    inside=(
        (-151.11794, 60.51569, "02122-1", "a point in Kenai Peninsula Borough"),
        (-149.08271, 61.75539, "02170-1", "a point in Matanuska-Susitna Borough"),
    ),
    # each borough's shapely representative point on the Borough layer's file,
    # measured 2026-12-06; no assembly district is drawn in either
    outside=(
        (-149.93668, 63.51784, "a point in Denali Borough"),
        (-146.37023, 64.85516, "a point in Fairbanks North Star Borough"),
    ),
)

if __name__ == "__main__":
    cwm.main(SPEC, __doc__)
