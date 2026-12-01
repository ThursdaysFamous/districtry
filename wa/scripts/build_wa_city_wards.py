#!/usr/bin/env python3
"""
Build wa/data/app/wa-city-wards.json: the council districts and wards of
eight of Washington's cities of 25,000 or more, each read from a map the
city, or the county that runs its elections, publishes.

    python3 wa/scripts/build_wa_city_wards.py            # fetch, check, write
    python3 wa/scripts/build_wa_city_wards.py --check    # offline
    python3 wa/scripts/build_wa_city_wards.py --watch    # has any map changed?

The work is scripts/city_ward_maps.py; this file says where each map is and
how to read it. WHICH cities are drawn is read from the seats file the council
roster is built from (wa/data/source/wa-city-council-seats.json): every city
with a seat its own district's voters elect, less the two that
wa/scripts/build_wa_city_councils.py names in UNDRAWN with the reason. Kennewick,
Mount Vernon, Camas, Bellingham and Walla Walla tie seats to wards but elect
them citywide, so where a reader lives does not change who represents them,
and they are not drawn.

THE MAPS, read on 2026-11-28:
  * Seattle: Seattle_City_Council_Districts_including_Water layer 1 ("Seattle
    City Council District with Water 2024") in the city's organisation, seven
    records with a C_DISTRICT; last edited 30 September 2026. The city's land-
    only layer of the same districts leaves 1,328 people of 2020 in no
    district (houseboats and piers), and this one none.
  * Tacoma: City_Council_Districts layer 0 in the city's organisation, five
    records with a district and each district's member, whose names match the
    council's profile pages; last edited 28 November 2026.
  * Everett: Everett_City_Council_Districts layer 0 in Snohomish County's
    organisation (the county runs Everett's elections), five records labelled
    "City Of Everett Council District 1" to 5; last edited 12 May 2025.
  * Pasco: Council_Districts layer 11 on the city's own map server
    (gis.pasco-wa.gov), six records with a Council_District of 1 to 6 and one
    for the at-large seat, which `where` leaves out; the city's City Council
    Map and Council District Lookup draw it.
  * Puyallup: P_Council layer 0 in the city's organisation, three records with
    a District; last edited 21 June 2022, after the 2022 redistricting.
  * Bremerton: City_Council_Outlines layer 0 in Kitsap County's organisation
    (the county runs Bremerton's elections), seven records whose DISTRICT is
    Bremerton, which `where` keeps, with a COUNCIL_DISTRICT of 1 to 7; last
    edited 26 November 2025.
  * Spokane: City_Council layer 2 in the city's organisation, three records
    with a District and each district's two members, whose names match the
    council's members page (it spells Paul Dillon "Dillion"); its description
    cites Ordinance C34800 and the 2020 census; last edited 10 November 2026.
  * Pullman: Council_Wards layer 12 in the city's organisation, three records
    named "Ward 1" to "Ward 3"; last edited 25 November 2026.

IS EACH THE MAP IN FORCE. Measured 2026-11-28 against the Census Bureau's 2020
blocks (each populated block's internal point inside the Census outline of the
city), the spread between the most and least populous district: Seattle 1.0%,
Tacoma 1.2%, Everett 5.5%, Pasco 12.5%, Puyallup 1.1%, Bremerton 2.1%,
Spokane 3.5%, Pullman 2.4%. Pullman's three wards hold 10,831, 10,967 and
11,089 people by this count, and the city's redistricting page gives 10,845,
10,967 and 11,089; the 14 between are the people of 2020 in no ward, on the
city's edge. Pasco is above 10%; it is the map the city publishes as current,
with its present members, and no newer one was found; the spread is recorded
here, not corrected.

EACH IS A MAP OF ITS CITY, measured the same day against the Census outline of
the place (share of the city covered, share of the map outside it): Seattle
74.8% and 0.0%; Tacoma 99.0% and 2.0%; Everett 71.9% and 0.4%; Pasco 99.8% and
0.3%; Puyallup 99.8% and 0.3%; Bremerton 99.8% and 1.4%; Spokane 99.8% and
0.2%; Pullman 99.2% and 1.1%. The Census outlines of Seattle and Everett take
in open water of Puget Sound and Port Gardner that no district reaches; no
person counted in 2020 in Seattle and 2 in Everett live outside every district.
The floors and ceilings below are five points from those shares.

PUBLISHING GAPS, recorded as evidence for the state-publishing ask (gap
wa-municipal-officeholders): no state office publishes a map of any
Washington city's council districts. Yakima's is served only from the city's
map server, whose robots.txt disallows every path for every reader, and
Wenatchee publishes none that this project found (UNDRAWN in
wa/scripts/build_wa_city_councils.py).
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts"))
sys.path.insert(0, HERE)

import build_wa_city_councils as councils  # noqa: E402
import city_ward_maps as cwm  # noqa: E402

SOURCES = (
    cwm.Source("5363000",  # Seattle: covers 74.8%, 0.0% outside
               "https://services.arcgis.com/ZOyb2t4B0UYuYNYH/arcgis/rest/services/Seattle_City_Council_Districts_including_Water/FeatureServer/1",
               "C_DISTRICT", r"([1-7])", records=7, covers=69.8, outside=5.0,
               drawn_from="Seattle's own map of its council districts"),
    cwm.Source("5370000",  # Tacoma: covers 99.0%, 2.0% outside
               "https://services3.arcgis.com/SCwJH1pD8WSn5T5y/arcgis/rest/services/City_Council_Districts/FeatureServer/0",
               "district", r"([1-5])", records=5, covers=94.0, outside=7.0,
               drawn_from="Tacoma's own map of its council districts"),
    cwm.Source("5322640",  # Everett: covers 71.9%, 0.4% outside
               "https://services6.arcgis.com/z6WYi9VRHfgwgtyW/arcgis/rest/services/Everett_City_Council_Districts/FeatureServer/0",
               "District", r"City Of Everett Council District ([1-5])", records=5,
               covers=66.9, outside=5.4,
               drawn_from="Snohomish County's map of Everett's council districts"),
    cwm.Source("5353545",  # Pasco: covers 99.8%, 0.3% outside
               "https://gis.pasco-wa.gov/gs/rest/services/Citybase_Published_Layers/Council_Districts/FeatureServer/11",
               "Council_District", r"([1-6])", records=6, covers=94.8, outside=5.3,
               where="Council_District IN ('1','2','3','4','5','6')",
               drawn_from="Pasco's own map of its council districts"),
    cwm.Source("5356695",  # Puyallup: covers 99.8%, 0.3% outside
               "https://services8.arcgis.com/5K6vnOH0GkPyJs6A/arcgis/rest/services/P_Council/FeatureServer/0",
               "District", r"([1-3])", records=3, covers=94.8, outside=5.3,
               drawn_from="Puyallup's own map of its council districts"),
    cwm.Source("5307695",  # Bremerton: covers 99.8%, 1.4% outside
               "https://services6.arcgis.com/qt3UCV9x5kB4CwRA/arcgis/rest/services/City_Council_Outlines/FeatureServer/0",
               "COUNCIL_DISTRICT", r"([1-7])", records=7, covers=94.8, outside=6.4,
               where="DISTRICT='Bremerton'",
               drawn_from="Kitsap County's map of Bremerton's council districts"),
    cwm.Source("5367000",  # Spokane: covers 99.8%, 0.2% outside
               "https://services.arcgis.com/3PDwyTturHqnGCu0/arcgis/rest/services/City_Council/FeatureServer/2",
               "District", r"([1-3])", records=3, covers=94.8, outside=5.2,
               drawn_from="Spokane's own map of its council districts"),
    cwm.Source("5356625",  # Pullman: covers 99.2%, 1.1% outside
               "https://services7.arcgis.com/Tg1NKl9jSAarBGJc/arcgis/rest/services/Council_Wards/FeatureServer/12",
               "Name", r"Ward ([1-3])", records=3, covers=94.2, outside=6.1,
               drawn_from="Pullman's own map of its council wards"),
)

SPEC = cwm.Spec(
    tag="wa",
    label="build_wa_city_wards",
    user_agent="districtry/1.0 (+https://districtry.com/wa/)",
    seats_file="wa-city-council-seats.json",
    out_file="wa-city-wards.json",
    sources=SOURCES,
    undrawn=councils.SPEC.undrawn,
    card_claims=(
        "the map its city publishes",
    ),
    # Each more than 400 metres from every district edge on its map and
    # inside the Census's outline of the city; the district given is the one
    # the map's own layer answered when asked about the point on 2026-11-28.
    inside=(
        (-122.36361, 47.63020, "5363000-7", "a point in Seattle"),
        (-122.46300, 47.18859, "5370000-5", "a point in Tacoma"),
        (-122.21694, 47.90718, "5322640-5", "a point in Everett"),
        (-119.10700, 46.23627, "5353545-6", "a point in Pasco"),
        (-122.26682, 47.16556, "5356695-3", "a point in Puyallup"),
        (-122.74112, 47.52897, "5307695-7", "a point in Bremerton"),
        (-117.45264, 47.70461, "5367000-3", "a point in Spokane"),
        (-117.15324, 46.72722, "5356625-3", "a point in Pullman"),
    ),
    # The Census's internal point of each place (TIGERweb, read 2026-11-28).
    outside=(
        (-122.59657, 45.63716, "a point in Vancouver, which elects its council at large"),
        (-122.15747, 47.59742, "a point in Bellevue, which elects its council at large"),
    ),
)

if __name__ == "__main__":
    cwm.main(SPEC, __doc__)
