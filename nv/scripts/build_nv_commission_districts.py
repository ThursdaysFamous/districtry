#!/usr/bin/env python3
"""
Build nv/data/app/nv-commission-districts.json: the districts county
commissioners are elected from, in the Nevada counties whose voters elect
commissioners by district and whose map may be published.

    python3 nv/scripts/build_nv_commission_districts.py            # fetch, check, write
    python3 nv/scripts/build_nv_commission_districts.py --check    # offline
    python3 nv/scripts/build_nv_commission_districts.py --watch    # has the map changed?

The work is scripts/city_ward_maps.py, which draws Colorado's and Alabama's
commission districts with the same county outline and census checks; this
file says where each county's map is and how to read it. WHICH counties elect
by district is read from the seats file the County card is built from
(nv/data/source/nv-county-commission-seats.json): Clark (NRS 244.016) and
Washoe (its own page, and NRS 244.014).

THE MAPS, read on 2026-12-03 (robots.txt first; maps.clarkcountynv.gov and
wcgisweb.washoecounty.us answer robots.txt with HTTP 404, which allows all):
  * Clark (32003): the county's own server,
    AdminServ/CommissionerDistrict_p layer 0, seven records lettered A to G in
    COMMISSION. Clark County GIS gives its election districts away as free data
    under a disclaimer only ("for reference only ... WITHOUT WARRANTY"), on its
    Free GIS Data page. The layer's NAME field, which carries each
    commissioner's name, is not read.
  * Washoe (32031) is NOT DRAWN. Its own layer (OpenData/OpenData layer 4,
    "Commissioner Districts") is issued under Washoe County's Geospatial
    Digital Data License Agreement
    (washoecounty.gov/gis/files/pdfs/GISDataLicenseAgreement.pdf, read
    2026-12-03), which permits internal use and lists "mass distribution of a
    new product" and "mass copying or reproduction for distribution" as
    restricted, so it is left out and recorded for a letter (gap
    nv-commission-district-maps).

THE CENSUS CHECK, on every build (census_check in scripts/city_ward_maps.py):
every populated 2020 census block is placed in its district, and the build
stops if the largest and smallest districts differ by more than MAX_RANGE of
the even share, if anyone is in two districts, or if anyone is in none.
Measured 2026-12-03: Clark 3.99%, nobody in no district; the districts cover
99.9% of the county's Census outline and lie 0.1% outside it.

THE CARD. The County Commission District layer is the engine's
registerCityWardLayer, given the County card's roster: the district, the
commissioner its voters elect, how the seats are elected and where the names
come from, then whose map the line is drawn from, to within 4 metres.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts"))
import city_ward_maps as cwm  # noqa: E402

# the most a county's largest and smallest districts may differ, as a share of
# the even share of its 2020 census population (THE CENSUS CHECK above)
MAX_RANGE = 10.0

WASHOE_WHY = ("Washoe County's commission districts are not drawn: its map is licensed for "
              "internal use, not for distribution (gap nv-commission-district-maps)")

SOURCES = (
    cwm.Source("32003",
               "https://maps.clarkcountynv.gov/arcgis/rest/services/AdminServ/"
               "CommissionerDistrict_p/FeatureServer/0",
               "COMMISSION", r"([A-G])", records=7, covers=95.0, outside=5.0,
               drawn_from="Clark County's own map of its commission districts"),
)
DRAWN = {s.geoid for s in SOURCES}

SPEC = cwm.Spec(
    tag="nv",
    label="build_nv_commission_districts",
    user_agent="districtry/1.0 (+https://districtry.com/nv/)",
    seats_file="nv-county-commission-seats.json",
    out_file="nv-commission-districts.json",
    sources=SOURCES,
    undrawn={"32031": WASHOE_WHY},
    outlines=cwm.county_outlines,
    outlines_from="nv/data/app/state-counties.json (the Census Bureau's county outlines)",
    nouns=("county", "counties"),
    card_noun="county commission district card",
    extra_check=cwm.census_check(MAX_RANGE),
    # District A's shapely representative point on the map, measured
    # 2026-12-03: about 11 km inside its edge, and inside Clark County on the
    # County layer's file
    inside=(
        (-114.99640, 35.55871, "32003-A", "a point in Clark County"),
    ),
    # the State Capitol, in Carson City, which the County card's file has no
    # board of county commissioners for
    outside=(
        (-119.76627, 39.16404, "the State Capitol, in Carson City"),
    ),
)

if __name__ == "__main__":
    cwm.main(SPEC, __doc__)
