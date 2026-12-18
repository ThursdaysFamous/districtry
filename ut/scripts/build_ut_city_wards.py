#!/usr/bin/env python3
"""
Build ut/data/app/ut-city-wards.json: the council districts of seventeen of
Utah's cities and metro townships of 25,000 or more, each read from a map the
city, or the government that runs its elections, publishes.

    python3 ut/scripts/build_ut_city_wards.py            # fetch, check, write
    python3 ut/scripts/build_ut_city_wards.py --check    # offline
    python3 ut/scripts/build_ut_city_wards.py --watch    # has any map changed?

The work is scripts/city_ward_maps.py; this file says where each map is and
how to read it. WHICH cities are drawn is read from the seats file the council
roster is built from (ut/data/source/ut-city-council-seats.json): every city
with a seat its own district's voters elect, less the one that
ut/scripts/build_ut_city_councils.py names in UNDRAWN with the reason.

THE MAPS, read on 2026-11-28:
  * Salt Lake City: ResidentReprsentation layer 0 ("City Councils") in the
    city's organisation, seven records with a CITYCOUNCIL_ID and each
    district's member, whose names match the council's contact page; the
    council's district map page links the city's Resident Representation
    lookup, which draws it. Last edited 24 September 2026.
  * West Jordan: WJC_Council_2025 layer 2 in the city's organisation, four
    records with a District_Quad and each district's member, whose names
    match the council page; last edited 23 April 2026. The city's older
    Council_Districts layer (2021) names members of 2021 and is not used.
  * Provo: map_provo_org_data_gdb layer 8 (Council_Districts) in the city's
    organisation, five records with a DISTRICT and each district's member;
    the city's Where I Live map draws it.
  * Sandy: City_Council_Districts layer 0 ("Districts") on the city's own map
    server (gis.sandy.utah.gov), four records with a City_Counc and each
    district's member; the city's City Council Districts web map draws it.
  * Ogden: Ogden_Municipal_District layer 0 on the city's own map server
    (data.ogdencity.com), four records with a DISTRICTID of 1 to 4 and four
    more for the at-large seats and the mayor, which `where` leaves out; the
    council page's Elected Officials lookup draws it.
  * South Jordan: Voting layer 2 ("Council Districts 2020") on the city's own
    map server (gis2.southjordanutah.gov), five records with a District; the
    city's City Council Districts web map draws it.
  * Millcreek: Millcreek_City_Council_Dist_2022 layer 2 in the city's
    organisation, four records labelled "District 1" to "District 4" with
    each district's member; titled "2022-2032".
  * Taylorsville: Council_Districts_New layer 4 in the city's organisation,
    five records with a District, each district's member and its population
    (12,732, 12,214, 12,239 and so on); last edited 28 June 2022, after the
    redistricting the city's elections page describes. The city's Council
    District and Zoning Lookup map draws it.
  * Herriman: Herriman_Districts layer 1 ("Districts2022") in the city's
    organisation, four records with a District and each district's member;
    the council page's district map draws it.
  * Murray: Public_Base_Layers layer 7 ("Murray City Council Districts") on
    the city's own map server (murraycemetery.org), five records with a
    District, each carrying a boundary approval date of 4 January 2022; the
    city's Council District Map draws it.
  * Riverton: Council_District layer 0 ("Riverton_City_Council_Districts_2022")
    in the city's organisation, five records with a DIST_NAME of "D1" to "D5"
    and each district's member, whose names match the council page; last
    edited 25 June 2026.
  * Kearns and Magna: the Greater Salt Lake Municipal Services District's
    Clerk layers on its own map server (gis.msd.utah.gov), which runs both
    places' elections: KearnsCouncilDistricts layer 0, four records with a
    district, and CouncilDistrictsMSD layer 0, whose five records with a
    citytown of Magna `where` keeps.
  * Midvale: City_Council_Districts layer 0 in the city's organisation, five
    records with a Council_District and each district's member, whose names
    and contacts match the council page; last edited 24 November 2026.
  * Cottonwood Heights: Council_Districts layer 15 in the city's
    organisation, four records with a DistrictID and each district's member,
    whose names match the city's page; last edited 11 August 2026. The city's
    own map server (gis.chcity.org) did not answer for its robots.txt
    (HTTP 502 from the proxy, three attempts) and is not read.
  * Holladay: Holladay_Council_Districts layer 0 ("Districts_2022") in the
    city's organisation, five records with a D_STRICT and each district's
    member; last edited 9 November 2026. Each record keeps the label of the
    plan it was drawn as ("Proposed District 1 - 6,174"), and each record's
    population is the one the 2020 census gives the same ground (6,174,
    6,675, 6,540, 6,183 and 6,393).
  * South Salt Lake: Council_Districts layer 2 in the city's organisation,
    five records with a CITY_COUNC; last edited 17 February 2026. The city's
    South Salt Lake City Council Districts web map draws it.

IS EACH THE MAP IN FORCE. Measured 2026-11-28 against the Census Bureau's 2020
blocks (each populated block's internal point inside the Census outline of the
city), the spread between the most and least populous district: Salt Lake
City 4.1%, West Jordan 10.3%, Provo 7.9%, Sandy 11.6%, Ogden 5.6%, South
Jordan 5.1%, Millcreek 2.6%, Taylorsville 12.4%, Herriman 1.6%, Murray 4.9%,
Riverton 11.0%, Kearns 19.5%, Magna 9.1%, Midvale 14.2%, Cottonwood Heights
18.5%, Holladay 7.8%, South Salt Lake 2.1%. Seven are above 10%. Each is the
map its city, or the district that runs its elections, publishes as current,
with its present members where the map names any, and no newer one was
found; the spread is recorded here, not corrected.

EACH IS A MAP OF ITS CITY, measured the same day against the Census outline of
the place (share of the city covered, share of the map outside it): Salt Lake
City 100.0% and 1.3%; West Jordan 99.8% and 0.1%; Provo 74.4% and 0.2%; Sandy
99.8% and 0.7%; Ogden 99.8% and 0.2%; South Jordan 99.8% and 0.1%; Millcreek
99.8% and 0.4%; Taylorsville 99.9% and 0.1%; Herriman 99.9% and 0.1%; Murray
99.6% and 0.2%; Riverton 99.7% and 0.2%; Kearns 99.7% and 0.2%; Magna 99.8%
and 0.1%; Midvale 99.1% and 0.2%; Cottonwood Heights 99.8% and 0.4%; Holladay
99.5% and 0.3%; South Salt Lake 99.3% and 0.6%. Provo's map leaves out about a
quarter of the Census outline, the mountain land east of the city where 9
people were counted in 2020. The floors and ceilings below are five points
from those shares.

PUBLISHING GAPS, recorded as evidence for the state-publishing ask (gap
ut-municipal-officeholders): no state office publishes a map of any Utah
city's council districts, and West Valley City's is served only from a map
server this project cannot read (UNDRAWN in
ut/scripts/build_ut_city_councils.py).
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts"))
sys.path.insert(0, HERE)

import build_ut_city_councils as councils  # noqa: E402
import city_ward_maps as cwm  # noqa: E402

SOURCES = (
    cwm.Source("4967000",  # Salt Lake City: covers 100.0%, 1.3% outside
               "https://services.arcgis.com/mMBpeYj0vPFotzbe/arcgis/rest/services/ResidentReprsentation/FeatureServer/0",
               "CITYCOUNCIL_ID", r"([1-7])", records=7, covers=95.0, outside=6.3,
               drawn_from="Salt Lake City's own map of its council districts"),
    cwm.Source("4982950",  # West Jordan: covers 99.8%, 0.1% outside
               "https://services1.arcgis.com/yznraL2FyB2Sm732/arcgis/rest/services/WJC_Council_2025/FeatureServer/2",
               "District_Quad", r"([1-4])", records=4, covers=94.8, outside=5.1,
               drawn_from="West Jordan's own map of its council districts"),
    cwm.Source("4962470",  # Provo: covers 74.4%, 0.2% outside
               "https://services2.arcgis.com/u1JcjHKiYxDeQU3C/arcgis/rest/services/map_provo_org_data_gdb/FeatureServer/8",
               "DISTRICT", r"([1-5])", records=5, covers=69.4, outside=5.2,
               drawn_from="Provo's own map of its council districts"),
    cwm.Source("4967440",  # Sandy: covers 99.8%, 0.7% outside
               "https://gis.sandy.utah.gov/arcgis/rest/services/Common/City_Council_Districts/MapServer/0",
               "City_Counc", r"([1-4])", records=4, covers=94.8, outside=5.7,
               drawn_from="Sandy's own map of its council districts"),
    cwm.Source("4955980",  # Ogden: covers 99.8%, 0.2% outside
               "https://data.ogdencity.com/server/rest/services/Ogden_Municipal_District/FeatureServer/0",
               "DISTRICTID", r"([1-4])", records=4, covers=94.8, outside=5.2,
               where="DISTRICTID IN ('1','2','3','4')",
               drawn_from="Ogden's own map of its council districts"),
    cwm.Source("4970850",  # South Jordan: covers 99.8%, 0.1% outside
               "https://gis2.southjordanutah.gov/server/rest/services/Voting/Voting/MapServer/2",
               "District", r"([1-5])", records=5, covers=94.8, outside=5.1,
               drawn_from="South Jordan's own map of its council districts"),
    cwm.Source("4950150",  # Millcreek: covers 99.8%, 0.4% outside
               "https://services9.arcgis.com/XRrSFvEwSsReIxuA/arcgis/rest/services/Millcreek_City_Council_Dist_2022/FeatureServer/2",
               "DIST", r"District ([1-4])", records=4, covers=94.8, outside=5.4,
               drawn_from="Millcreek's own map of its council districts"),
    cwm.Source("4975360",  # Taylorsville: covers 99.9%, 0.1% outside
               "https://services3.arcgis.com/2mExWLvPG4dA2gsK/arcgis/rest/services/Council_Districts_New/FeatureServer/4",
               "District", r"([1-5])", records=5, covers=94.9, outside=5.1,
               drawn_from="Taylorsville's own map of its council districts"),
    cwm.Source("4934970",  # Herriman: covers 99.9%, 0.1% outside
               "https://services2.arcgis.com/XBmqwOHlPh25M7aJ/arcgis/rest/services/Herriman_Districts/FeatureServer/1",
               "District", r"([1-4])", records=4, covers=94.9, outside=5.1,
               drawn_from="Herriman's own map of its council districts"),
    cwm.Source("4953230",  # Murray: covers 99.6%, 0.2% outside
               "https://murraycemetery.org/web/rest/services/Public_Base_Layers/MapServer/7",
               "District", r"([1-5])", records=5, covers=94.6, outside=5.2,
               drawn_from="Murray's own map of its council districts"),
    cwm.Source("4964340",  # Riverton: covers 99.7%, 0.2% outside
               "https://services2.arcgis.com/yvbiF5oSclyHzhNm/arcgis/rest/services/Council_District/FeatureServer/0",
               "DIST_NAME", r"D([1-5])", records=5, covers=94.7, outside=5.2,
               drawn_from="Riverton's own map of its council districts"),
    cwm.Source("4940470",  # Kearns: covers 99.7%, 0.2% outside
               "https://gis.msd.utah.gov/server/rest/services/Clerk/KearnsCouncilDistricts/FeatureServer/0",
               "district", r"([1-4])", records=4, covers=94.7, outside=5.2,
               drawn_from="the Greater Salt Lake Municipal Services District's map of Kearns's council districts"),
    cwm.Source("4947290",  # Magna: covers 99.8%, 0.1% outside
               "https://gis.msd.utah.gov/server/rest/services/Clerk/CouncilDistrictsMSD/FeatureServer/0",
               "district", r"([1-5])", records=5, covers=94.8, outside=5.1,
               where="citytown='Magna'",
               drawn_from="the Greater Salt Lake Municipal Services District's map of Magna's council districts"),
    cwm.Source("4949710",  # Midvale: covers 99.1%, 0.2% outside
               "https://services6.arcgis.com/8xmMYBLanDLIUCUt/arcgis/rest/services/City_Council_Districts/FeatureServer/0",
               "Council_District", r"([1-5])", records=5, covers=94.1, outside=5.2,
               drawn_from="Midvale's own map of its council districts"),
    cwm.Source("4916270",  # Cottonwood Heights: covers 99.8%, 0.4% outside
               "https://services2.arcgis.com/3v8WCLenemzHlYhU/arcgis/rest/services/Council_Districts/FeatureServer/15",
               "DistrictID", r"([1-4])", records=4, covers=94.8, outside=5.4,
               drawn_from="Cottonwood Heights's own map of its council districts"),
    cwm.Source("4936070",  # Holladay: covers 99.5%, 0.3% outside
               "https://services6.arcgis.com/mGvwEqK9FI5j4ecF/arcgis/rest/services/Holladay_Council_Districts/FeatureServer/0",
               "D_STRICT", r"([1-5])", records=5, covers=94.5, outside=5.3,
               drawn_from="Holladay's own map of its council districts"),
    cwm.Source("4971070",  # South Salt Lake: covers 99.3%, 0.6% outside
               "https://services5.arcgis.com/3nLdZUaMqOeKxP26/arcgis/rest/services/Council_Districts/FeatureServer/2",
               "CITY_COUNC", r"([1-5])", records=5, covers=94.3, outside=5.6,
               drawn_from="South Salt Lake's own map of its council districts"),
)

SPEC = cwm.Spec(
    tag="ut",
    label="build_ut_city_wards",
    user_agent="districtry/1.0 (+https://districtry.com/ut/)",
    seats_file="ut-city-council-seats.json",
    out_file="ut-city-wards.json",
    sources=SOURCES,
    undrawn=councils.SPEC.undrawn,
    card_claims=(
        "the map its city publishes",
    ),
    # Each more than 400 metres from every district edge on its map and
    # inside the Census's outline of the city; the district given is the one
    # the map's own layer answered when asked about the point on 2026-11-28.
    inside=(
        (-111.84725, 40.71967, "4967000-7", "a point in Salt Lake City"),
        (-112.02961, 40.58772, "4982950-4", "a point in West Jordan"),
        (-111.65780, 40.23806, "4962470-5", "a point in Provo"),
        (-111.83604, 40.54986, "4967440-4", "a point in Sandy"),
        (-111.94389, 41.19293, "4955980-4", "a point in Ogden"),
        (-111.99324, 40.55318, "4970850-5", "a point in South Jordan"),
        (-111.78727, 40.68544, "4950150-4", "a point in Millcreek"),
        (-111.96983, 40.65716, "4975360-5", "a point in Taylorsville"),
        (-111.98518, 40.47495, "4934970-4", "a point in Herriman"),
        (-111.87660, 40.63971, "4953230-5", "a point in Murray"),
        (-111.93652, 40.51129, "4964340-5", "a point in Riverton"),
        (-112.00823, 40.64580, "4940470-4", "a point in Kearns"),
        (-112.06903, 40.69153, "4947290-5", "a point in Magna"),
        (-111.91490, 40.61242, "4949710-5", "a point in Midvale"),
        (-111.79229, 40.60239, "4916270-4", "a point in Cottonwood Heights"),
        (-111.81947, 40.64644, "4936070-5", "a point in Holladay"),
        (-111.89876, 40.69325, "4971070-5", "a point in South Salt Lake"),
    ),
    # The Census's internal point of each place (TIGERweb, read 2026-11-28).
    outside=(
        (-111.69946, 40.29807, "a point in Orem, which elects its council at large"),
        (-111.96073, 41.07742, "a point in Layton, which elects its council at large"),
    ),
)

if __name__ == "__main__":
    cwm.main(SPEC, __doc__)
