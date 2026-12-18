#!/usr/bin/env python3
"""
Build ak/data/app/ak-city-wards.json: the six assembly districts of the
Municipality of Anchorage, the one Alaska city of 25,000 people or more whose
districts elect their own members, read from the map the Municipality
publishes.

    python3 ak/scripts/build_ak_city_wards.py            # fetch, check, write
    python3 ak/scripts/build_ak_city_wards.py --check    # offline
    python3 ak/scripts/build_ak_city_wards.py --watch    # has the map changed?

The work is scripts/city_ward_maps.py; this file says where the map is and how
to read it. WHICH cities are drawn is read from the seats file the council
roster is built from (ak/data/source/ak-city-council-seats.json): every city
with a seat its own district's voters elect. Juneau ties six assembly seats
to two districts and every voter in the city and borough votes for each, and
Fairbanks elects every seat by the whole city, so neither is drawn
(ak/scripts/build_ak_city_councils.py says what shows it).

THE MAP, read on 2026-11-28: "Assembly Districts", layer 0 of the
AssemblyDistrict_Links service the Municipality of Anchorage's GIS office
publishes in ArcGIS Online (services2.arcgis.com/Ce3DhLRthdwbHlfF), six
records, each naming its district's two members and their seats, a link to
the district's map book on the Municipality's own server, the source "2022
Redistricting - MOA Assembly", and a publication date of 2026-11-22. The
Assembly's own page says its address lookup reads "District boundaries and
member names" from the Municipality's GIS records. The members it names are
the twelve the Assembly's own feed names, district by district.

IS IT THE CURRENT MAP. Measured against the Census Bureau's 2020 blocks
(each populated block's internal point inside the Census outline of the
municipality), the six districts hold 47,069 to 49,642 people, 5.3% apart
around an equal share: what a map drawn on the 2020 census shows, and the
layer says it is the 2022 redistricting. One populated block, of 340 people
on the shore of Cook Inlet, has its internal point about 50 metres outside
every district, where the Municipality's shoreline and the Census's differ.

IT IS A MAP OF ITS CITY, measured on 2026-11-28 against the Census outline of
the place: its districts cover 90.7% of the place, and 0.1% of them lie
outside it. The Census outline takes in more of Cook Inlet's and Knik Arm's
water than the Municipality's map does, which is the 9.3% left. The floor and
ceiling below are five points from those shares.

PRIVACY. The builder asks the layer for its district field and nothing else.

PUBLISHING GAPS, recorded as evidence for the state-publishing ask (gap
ak-municipal-officeholders): no state office publishes a map of any Alaska
city's or borough's assembly or council districts.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts"))
sys.path.insert(0, HERE)

import city_ward_maps as cwm  # noqa: E402

SOURCES = (
    cwm.Source("0203000",  # Anchorage: covers 90.7%, 0.1% outside
               "https://services2.arcgis.com/Ce3DhLRthdwbHlfF/ArcGIS/rest/services/"
               "AssemblyDistrict_Links/FeatureServer/0",
               "ASSEMBLY_SECTION", r"([1-6])", records=6, covers=85.7, outside=5.1,
               drawn_from="the Municipality of Anchorage's own map"),
)

SPEC = cwm.Spec(
    tag="ak",
    label="build_ak_city_wards",
    user_agent="districtry/1.0 (+https://districtry.com/ak/)",
    seats_file="ak-city-council-seats.json",
    out_file="ak-city-wards.json",
    sources=SOURCES,
    undrawn={},
    card_claims=(
        "the map its city publishes",
    ),
    # 1,194 metres inside District 4 of the Municipality's map and inside the
    # Census's outline of Anchorage (TIGERweb, read 2026-11-28); District 4 is
    # the answer the Municipality's map gave when asked about the point the
    # same day.
    inside=(
        (-149.83983, 61.17362, "0203000-4", "a point in Anchorage"),
    ),
    # The Census's internal point of the place (TIGERweb, read 2026-11-28).
    outside=(
        (-134.17844, 58.37290, "a point in Juneau, which elects every seat by the whole "
                               "city and borough"),
    ),
)

if __name__ == "__main__":
    cwm.main(SPEC, __doc__)
