#!/usr/bin/env python3
"""
Build fl/data/app/fl-commission-districts.json: the districts whose own voters
elect a Florida county's commissioners, in the counties that publish a map of
them.

    python3 fl/scripts/build_fl_commission_districts.py            # fetch, check, write
    python3 fl/scripts/build_fl_commission_districts.py --check    # offline
    python3 fl/scripts/build_fl_commission_districts.py --watch    # has a map changed?

The work is scripts/city_ward_maps.py, which draws Arizona's, Alaska's,
Utah's, Colorado's, Alabama's and Nevada's county board districts with the
same county outline and census checks; this file says where each county's map
is and how to read it. WHICH districts are drawn is read from the seats file
the County card is built from (fl/data/source/fl-county-commissioner-seats.json):
every seat a page read says its district's own voters elect
(fl/scripts/build_fl_county_commissioners.py proves the sentence that says so
on that page). A county whose whole electorate elects every commissioner is
not drawn, and Hillsborough's Districts 5 to 7 and Pinellas's 1 to 3, which
the whole county elects, are not drawn either. The County card's builder names
the undrawn counties in its UNDRAWN table. Duval's governing body is
Jacksonville's City Council, whose districts the City Council District layer
draws (fl/scripts/build_fl_city_wards.py).

THE MAPS, read on 2026-12-06 with the districtry token, robots.txt first
(services*.arcgis.com answer robots.txt with HTTP 403, which reads as no
policy; the counties' own servers answer 404, which allows all). Only each
layer's district field and geometry are read; the fields that carry a
member's name, telephone or e-mail address never are. Each item's licence was
read first:
  * Brevard (12009): gis.brevardfl.gov Base_Map/General_WKID2881/MapServer/1,
    the county's own GIS server (item e6151443, "Brevard County Commissioner
    Districts", owned by the Brevard County Board of County Commissioners
    organisation), five records in CNTYCOM. No licence text. (The county's
    main website, www.brevardfl.gov, refuses this project's reader; its GIS
    server answers it.)
  * Escambia (12033): gismaps.myescambia.com Individual_Layers/
    Commissioner_Districts/MapServer/0, the county's own server, the layer the
    county's web map "New Escambia County Florida Commissioner Districts 2021"
    draws; five records in DISTRICT. No licence text.
  * Hillsborough (12057): maps.hillsboroughcounty.org DSD_Viewer_Governance/
    MapServer/0, the county's own server, four records in DISTRICT: the four
    single-member districts. No licence text.
  * Leon (12073): intervector.leoncountyfl.gov SOE_DistrictsCurrent_D_WM/
    MapServer/1, "Leon County Commission Districts 2022" (item b8bf6024, the
    Tallahassee-Leon County GIS organisation, published for the Supervisor of
    Elections), five records in DISTRICT. A disclaimer of liability, no
    licence.
  * Miami-Dade (12086): gisweb.miamidade.gov MD_CommissionDistrict/MapServer/2,
    the county's own server, 13 records in ID; its metadata reads "Access
    constraints: For Public Access".
  * Pinellas (12103): egis.pinellas.gov PublicWebGIS/Districts/MapServer/2,
    "BCC Single Member Districts", the county's own server, four records in
    DISTRICTID: Districts 4 to 7. No licence text.
  * Sarasota (12115): ags3.scgov.net Hosted/BCCDistrictAdopted/FeatureServer/0,
    the county's own server (item 304d7d87, the Sarasota County GIS
    organisation), five records in districtnumber. A disclaimer of
    liability, no licence.
  * Volusia (12127): maps5.vcgov.org Redistricting/MapServer/18, the "County
    Council Districts" layer of the county's "Current (2021) Boundaries"
    group, five records in COUNCIL. The county's Open_Data copy (Open_Data_2
    layer 6) holds the same five areas under a description of the 2011 map,
    so the redistricting service's own label is the one read. No licence
    text.

NOT DRAWN (measured 2026-12-06), each on the letters list:
  * Manatee (12081): BCC_DISTRICTS_LEGAL (item 4bc1efa3, the Manatee County
    organisation) reads "This data may be used without further constraint
    provided this entire metadata document accompanies the dataset", which a
    map file in this app cannot do.
  * Palm Beach (12099): COMM_DIST_PY's licence says the data are "distributed
    subject to and with a copy of a License", a personal use licence with
    commercial, publication and intergovernmental riders.
  * Bradford, Franklin, Hamilton, Holmes, Lafayette and Madison: an ArcGIS
    Online search for each county's commission districts (the districtry
    token, 2026-12-06) returned no layer published by the county, and no
    county server with one was found.

THE CENSUS CHECK, on every build (census_check in scripts/city_ward_maps.py):
every populated 2020 census block is placed in its district, and the build
stops if the largest and smallest districts differ by more than MAX_RANGE of
the even share, if anyone is in two districts, or if anyone is in none beyond
NOWHERE_MAX.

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
sys.path.insert(0, HERE)
from build_fl_county_commissioners import UNDRAWN  # noqa: E402

# the most a county's largest and smallest districts may differ, as a share of
# the even share of its 2020 census population (THE CENSUS CHECK above)
MAX_RANGE = 10.0
# county -> the 2020 census people the map leaves in no district, each a
# measured count at the county's edge
NOWHERE_MAX = {
    # three census blocks 2, 235 and 313 metres outside the map's lines
    # (measured 2026-12-06)
    "12086": 31,
}


# Each county's Census outline takes in its water: the share of the outline
# that is land (TIGERweb State_County layer 1, AREALAND and AREAWATER, read
# 2026-12-06) is Brevard 65.2%, Escambia 58.4%, Hillsborough
# 76.9%, Leon 95.2%, Miami-Dade 79.5%, Pinellas 31.8%, Sarasota 57.0% and
# Volusia 76.9%. Every map covers more than its county's land share
# (measured 2026-12-06: 83.1%, 59.6%, 99.5%, 100.0%, 82.8%, 52.6%, 61.4% and
# 88.1%), and the census check places every populated block in a
# district, so `covers` is set a little under each measured share.
def src(geoid, layer, field, pattern, records, drawn_from, covers=95.0):
    return cwm.Source(geoid, layer, field, pattern, records=records, covers=covers,
                      outside=5.0, drawn_from=drawn_from)


SOURCES = (
    src("12009", "https://gis.brevardfl.gov/gissrv/rest/services/Base_Map/General_WKID2881/"
        "MapServer/1", "CNTYCOM", r"([1-5])", 5,
        "Brevard County's own map of its commission districts", covers=80.0),
    src("12033", "https://gismaps.myescambia.com/arcgis/rest/services/Individual_Layers/"
        "Commissioner_Districts/MapServer/0", "DISTRICT", r"([1-5])", 5,
        "Escambia County's own map of its commission districts", covers=57.0),
    src("12057", "https://maps.hillsboroughcounty.org/arcgis/rest/services/DSD_Viewer_Services/"
        "DSD_Viewer_Governance/MapServer/0", "DISTRICT", r"([1-4])", 4,
        "Hillsborough County's own map of its single-member commission districts"),
    src("12073", "https://intervector.leoncountyfl.gov/intervector/rest/services/MapServices/"
        "SOE_DistrictsCurrent_D_WM/MapServer/1", "DISTRICT", r"([1-5])", 5,
        "the Tallahassee-Leon County GIS map of the commission districts, published for "
        "the Supervisor of Elections"),
    src("12086", "https://gisweb.miamidade.gov/arcgis/rest/services/MD_CommissionDistrict/"
        "MapServer/2", "ID", r"([1-9]|1[0-3])", 13,
        "Miami-Dade County's own map of its commission districts", covers=80.0),
    src("12103", "https://egis.pinellas.gov/gis/rest/services/PublicWebGIS/Districts/MapServer/2",
        "DISTRICTID", r"([4-7])", 4,
        "Pinellas County's own map of its single-member commission districts", covers=50.0),
    src("12115", "https://ags3.scgov.net/server/rest/services/Hosted/BCCDistrictAdopted/"
        "FeatureServer/0", "districtnumber", r"([1-5])", 5,
        "Sarasota County's own map of its commission districts", covers=59.0),
    src("12127", "https://maps5.vcgov.org/arcgis/rest/services/Redistricting/MapServer/18",
        "COUNCIL", r"([1-5])", 5, "Volusia County's own map of its County Council districts",
        covers=85.0),
)

SPEC = cwm.Spec(
    tag="fl",
    label="build_fl_commission_districts",
    user_agent="districtry/1.0 (+https://districtry.com/fl/)",
    seats_file="fl-county-commissioner-seats.json",
    out_file="fl-commission-districts.json",
    sources=SOURCES,
    undrawn=UNDRAWN,
    outlines=cwm.county_outlines,
    outlines_from="fl/data/app/state-counties.json (the Census Bureau's county outlines)",
    nouns=("county", "counties"),
    card_noun="commission district card",
    extra_check=cwm.census_check(MAX_RANGE, NOWHERE_MAX),
    # each county's lowest-numbered drawn district's shapely representative
    # point on the map, measured 2026-12-06, each inside its county on the
    # County layer's file (between 0.8 km and 7.4 km inside its district's edge)
    inside=(
        (-80.76242, 28.55883, "12009-1", "a point in Brevard County"),
        (-87.43115, 30.30426, "12033-1", "a point in Escambia County"),
        (-82.49253, 27.92789, "12057-1", "a point in Hillsborough County"),
        (-84.23633, 30.36857, "12073-1", "a point in Leon County"),
        (-80.25425, 25.93470, "12086-1", "a point in Miami-Dade County"),
        (-82.74866, 28.07108, "12103-4", "a point in Pinellas County"),
        (-82.38360, 27.29968, "12115-1", "a point in Sarasota County"),
        (-81.39969, 29.14233, "12127-1", "a point in Volusia County"),
    ),
    # each county's shapely representative point on the County layer's file,
    # measured 2026-12-06; no commission district is drawn in any of them
    outside=(
        (-82.45969, 27.42584, "a point in Manatee County"),
        (-80.43360, 26.64429, "a point in Palm Beach County"),
        (-81.29516, 28.56659, "a point in Orange County"),
    ),
)

if __name__ == "__main__":
    cwm.main(SPEC, __doc__)
