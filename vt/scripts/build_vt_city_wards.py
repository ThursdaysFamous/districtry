#!/usr/bin/env python3
"""
Build vt/data/app/vt-city-wards.json: the eight wards and four districts of
the City of Burlington, Vermont's one city of 25,000 people or more, read from
the map the city publishes.

    python3 vt/scripts/build_vt_city_wards.py            # fetch, check, write
    python3 vt/scripts/build_vt_city_wards.py --check    # offline
    python3 vt/scripts/build_vt_city_wards.py --watch    # has the map changed?

The work is scripts/city_ward_maps.py; this file says where the map is and how
to read it. WHICH cities are drawn is read from the seats file the council
roster is built from (vt/data/source/vt-city-council-seats.json): every city
with a seat its own ward's or district's voters elect.

THE MAP, read on 2026-11-28: "City Wards 2024", layer 0 of the City_Wards_2024
service on the City of Burlington's own map server (maps.burlingtonvt.gov),
listed on the city's open data portal (data.burlingtonvt.gov, ArcGIS item
29bc6cb78a9f4f508f3db1542d37e1a6, owner BurlingtonOpenData): eight records,
"Ward 1" to "Ward 8". The builder asks for the ward field and nothing else.
The host sends its certificate without the intermediate that signed it, as
www2.burlingtonvt.gov does (vt/scripts/build_vt_city_councils.py), so it is
read with the pinned "ssl2buy-emea-rsa-dv" in scripts/aia_bundle.py.

IT IS THE CHARTER'S MAP. The city charter (24 App. V.S.A. chapter 3, section
2, as Act M-8 of 2026, signed 27 April 2026, restates it) describes the
districts and wards "for the annual meeting of 2024 and all City elections
thereafter" by streets, with 27 approximate coordinates along the lines; 24 of
the 27 lie within 5 metres of a ward line on this map and the other three 34,
82 and 176 metres from one, measured 2026-11-28. The charter refers to the
council's map "Ward Redistricting, 8 Wards - 4 Districts, 12 Councilors,
Approved Map (December 2 V1.3)", dated 8 December 2022. The city's own ward
lookup for voters (www2.burlingtonvt.gov/Clerk/Elections/Map/) draws its 2024
wards from a file of its own, and its eight wards and this layer's agree to an
intersection-over-union of 0.9998 or more each.

THE DISTRICTS ARE PAIRS OF WARDS. Section 2(b) says each district "comprises
two wards": East, Wards 1 and 8; Central, Wards 2 and 3; South, Wards 5 and 6;
North, Wards 4 and 7. The city publishes no district layer of 2024 (its
lookup's district file is dated 2015), so the districts are this layer's wards
joined in those pairs (`dissolve`), which is what the charter says they are.

POPULATION. Measured against the Census Bureau's 2020 blocks (each populated
block's internal point inside the Census outline of the city), the wards hold
4,770 to 6,985 people, 39.6% apart around an equal share, and the districts
10,686 to 11,755, 9.6% apart. The layer's own population field gives other
figures (4,236 to 5,833, summing to 40,299 of the city's 44,743), which it
does not explain; the charter, not the count, is what shows this is the map
in force.

IT IS A MAP OF ITS CITY, measured on 2026-11-28 against the Census outline of
the place: its wards cover 66.9% of the place, and none of them lies outside
it. The Census outline takes in a wide stretch of Lake Champlain, which the
city's map leaves out; every populated block's internal point is in a ward.
The floor and ceiling below are five points from those shares.

PUBLISHING GAPS, recorded as evidence for the state-publishing ask (gap
vt-municipal-officeholders): no state office publishes a map of any Vermont
city's wards.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts"))
sys.path.insert(0, HERE)

import city_ward_maps as cwm  # noqa: E402

LAYER = ("https://maps.burlingtonvt.gov/arcgis/rest/services/City_Wards_2024/"
         "FeatureServer/0")
WARD = r"Ward ([1-8])"
# Charter section 2(b): the two wards each district comprises.
DISTRICT_OF = {"1": "East", "8": "East", "2": "Central", "3": "Central",
               "5": "South", "6": "South", "4": "North", "7": "North"}

SOURCES = (
    cwm.Source("5010675",  # Burlington's wards: covers 66.9%, 0.0% outside
               LAYER, "shortname", WARD, records=8, covers=61.9, outside=5.0,
               wards=range(1, 9), intermediate="ssl2buy-emea-rsa-dv",
               drawn_from="the City of Burlington's own map of its wards, which the city "
                   "charter describes"),
    cwm.Source("5010675",  # the same eight records joined in the charter's pairs
               LAYER, "shortname", WARD, records=8, covers=61.9, outside=5.0,
               wards=("Central", "East", "North", "South"), word="District",
               key="5010675-districts", rename=DISTRICT_OF, dissolve=True, parts=4,
               intermediate="ssl2buy-emea-rsa-dv",
               drawn_from="the City of Burlington's own map of its wards, two wards to a "
                   "district as the city charter sets them"),
)

SPEC = cwm.Spec(
    tag="vt",
    label="build_vt_city_wards",
    user_agent="districtry/1.0 (+https://districtry.com/vt/)",
    seats_file="vt-city-council-seats.json",
    out_file="vt-city-wards.json",
    sources=SOURCES,
    undrawn={},
    card_claims=(
        "the map its city publishes",
    ),
    # 541 metres inside Ward 7 of the city's map, which the map's own layer
    # answered when asked about the point on 2026-11-28; Ward 7 is in the North
    # District (charter section 2(b)).
    inside=(
        (-73.23673, 44.50795, ["5010675-7", "5010675-North"], "a point in Burlington"),
    ),
    # The Vermont State House, the instance's ground-truth point.
    outside=(
        (-72.58085, 44.26216, "the State House in Montpelier, a city of fewer than 25,000"),
    ),
)

if __name__ == "__main__":
    cwm.main(SPEC, __doc__)
