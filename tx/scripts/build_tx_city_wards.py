#!/usr/bin/env python3
"""
Build tx/data/app/tx-city-wards.json: the council and commission districts of
45 of Texas's cities of 25,000 or more, each read from a map the city or its
county publishes.

    python3 tx/scripts/build_tx_city_wards.py            # fetch, check, write
    python3 tx/scripts/build_tx_city_wards.py --check    # offline
    python3 tx/scripts/build_tx_city_wards.py --watch    # has any map changed?

The work is scripts/city_ward_maps.py; this file says where each map is and
how to read it. WHICH cities are drawn is read from the seats file the council
roster is built from (tx/data/source/tx-city-council-seats.json): every city
with a seat its own district's voters elect, 63 in all, less the 18 that
tx/scripts/build_tx_city_councils.py's UNDRAWN table names with the reason.
Cities that tie each seat to a place or district and elect it citywide (Plano,
Richardson and others) are not drawn, because where a reader lives does not
change who represents them.

THE MAPS, each found on ArcGIS Online, on the city's own map server, or through
a map the city's own pages link to, and read on 2026-11-29 with the districtry
token, robots.txt read first on every host. "The city's organisation" is an
ArcGIS Online organisation that names itself for the city; where an
organisation gives no name, what ties it to the city is written beside it.
  * Arlington: OD_PoliticalBoundary layer 0 on the city's own map server
    (gis2.arlingtontx.gov), Districts 1 to 5 by DISTRICTID; the layer's
    records 6 to 8 are the at-large seats and are not read.
  * Austin: BOUNDARIES_single_member_districts layer 0 in the city's
    organisation, ten records; last edited 28 November 2026.
  * Balch Springs: District_Boundaries layer 1 in the city's organisation,
    Places 3 to 7.
  * Baytown: Council_Districts layer 7 in the city's organisation, six
    records labelled "District 1" to "District 6"; last edited 18 February
    2026.
  * Cibolo: 2023_Council_Districts layer 0 in the city's organisation, Places
    1 to 4.
  * Dallas: CouncilBoundaries layer 0 in the city's organisation ("City of
    Dallas GIS Services"), 14 records; last edited 16 June 2025.
  * Duncanville, Farmers Branch, Irving and Lancaster: Dallas County's
    City_SMD_20250722 layer 0 (the county's organisation, "Dallas County GIS
    Information Technology"), which draws the single-member districts of
    every city in the county, read for each city by its FIRST_City_Whole;
    last edited 14 April 2026. Each of the four lies wholly in Dallas County.
    Duncanville's own 2024_Council_Dist layer is not used: its districts are
    12.8% apart on the 2020 census and the county's 9.2%. Farmers Branch's
    own Council_Districts_public layer (2021) is not used: 48.3% apart, the
    county's 3.6%. Irving's own LocalDistrict layer (last edited 17 June
    2021) is not used: it carries two different records for District 6.
  * Galveston: City_Council_Districts layer 0, six records with a DISTRICTNO,
    in the organisation of the city's "City of Galveston - Voting
    Information" map, which the city's council page links; last edited 16
    June 2026.
  * Garland: BASEMAP/COUNCIL_DISTRICTS layer 0 on the city's own map server
    (maps2.garlandtx.gov), eight records, each naming its present member.
  * Grand Prairie: Council_Districts layer 373 in the city's organisation,
    six records; last edited 8 October 2026.
  * Fort Worth: CIVIC/OpenData_Boundaries layer 2 ("Council Districts") on
    the city's own map server (mapit.fortworthtexas.gov), Districts 2 to 11.
  * Houston: CouncilDistrict2024 layer 0 in the city's organisation ("City of
    Houston GIS"), Districts A to K; last edited 15 September 2023.
  * La Porte: COUNCIL_DISTRICTS_Web_AppBuilder_Single_Services layer 0 in the
    city's organisation, six records; last edited 5 July 2024.
  * Laredo: "OL - Council Districts (New)" layer 4 in the city's
    organisation, eight records, its description dating them to 2022; last
    edited 12 February 2025.
  * Lubbock: Council_Districts layer 0 in the city's organisation, six
    records; last edited 22 April 2026.
  * Midland: Council_District_Collab layer 2 in the city's organisation
    ("City of Midland-GIS"), its subtypes 1 to 4 ("Council District 1" to
    "Council District 4"); subtypes 5 and 6 are the at-large seats and the
    mayor and are not read. Last edited 16 November 2026.
  * Odessa: Local_District_(public_view) layer 4 in the city's organisation
    ("City of Odessa-Geointelligence"), the layer of the "City Council
    Districts" map the city's council page links, Districts 1 to 5; the
    at-large record (district 0) is not read. Last edited 25 November 2026.
  * The Colony: Council_Districts layer 140 in the city's organisation,
    Places 3 to 6; last edited 8 November 2024.
  * McKinney: OpenData/Addresses_Boundaries layer 2 on the city's own map
    server (maps.mckinneytexas.org), four records.
  * Sugar Land: Voting_Council_District_Map layer 2 on the city's own map
    server (interactivemaps.sugarlandtx.gov), four records.
  * Rosenberg: AGOL_INDV_CouncilDistricts layer 39 on the city's own map
    server (maps.rosenbergtx.gov), four records.
  * Seguin: Council_Districts_Open_Data layer 0 on the city's own map server
    (gis.seguintexas.gov), eight records, each naming its present member.
  * Tyler: Tyler_Council_Districts layer 4 on the city's own map server
    (gis.cityoftyler.net), six records, each naming its present member.
  * Corpus Christi: Single_Member_District layer 0 in the ArcGIS Online
    account ccgisadmin, whose organisation gives no name; every record links
    its member's page on corpuschristitx.gov, and the item says "The Single
    Member District was last updated February 2022."
  * Georgetown: PublicWebMaps/CityCouncilDistricts_WebMap layer 2 on the
    city's own map server (gis.georgetowntexas.gov), the layer of the "City
    Council Districts" map the city's council page links, seven records.
  * Greenville: CityCouncil layer 432, six records with a District, in the
    organisation of the account GreenvilleTx, whose "City Council Map" draws
    it; each record names its present member. Last edited 10 August 2026.
  * Beaumont: Ward_Map_WFL1 layer 0 in the city's organisation ("City of
    Beaumont, Texas"), Wards 1 to 4; last edited 21 October 2025.
  * Temple: TempleCi_CD_IP1_JPB_EDGE_Export_AdoptedDec162021 layer 0 in Bell
    County's organisation, four records; its name dates the plan to 16
    December 2021.
  * Texarkana: TxkTXWards layer 0, "Texarkana Texas City Wards Layer",
    published by Texarkana Water Utilities' GIS account through ArcGIS
    Online's utility service, six records, each naming its present member.
  * Harlingen: Harlingen_Single_Member_Districts_2022 layer 0 in the
    organisation of the account harlingen, which also publishes the city's
    city limits; five records labelled "District 1" to "District 5".
  * El Paso: RepresentativeDistricts layer 0 on the city's own map server
    (gis.elpasotexas.gov), eight records, each naming its present member. A
    copy in another ArcGIS Online organisation names members who have left
    and is not read.
  * Texas City: Commissioner_Districts_ReadOnly_view layer 17, four records,
    in the organisation of the city's "Zoning Search Tool", which the city's
    map portal links; last edited 24 December 2025.
  * Victoria: City_of_Victoria_Council_Districts layer 0 (Districts 1 to 4)
    and City_of_Victoria_Super_Council_Districts layer 0 (Super Districts 5
    and 6), both in the ArcGIS Online account covgis, whose organisation
    gives no name; every record links its district's page on victoriatx.gov.
    A point in Victoria lies in one of each. Last edited 24 August 2023.
  * Weslaco: COW_SINGLE_MEMBER_DISTRICTS layer 2 ("SINGLE MEMBER DISTRICTS
    (02/21/24)"), the layer of the "Commissioner Districts Map" the city's
    commission page links. It labels Josh Pedraza's district "District 5"
    where the commission page labels it District 1; each record names its
    commissioner, so the builder reads the map's District 5 as the page's
    District 1 (`rename`). Last edited 7 September 2026.
  * San Antonio: CouncilDistricts layer 2 in the account CoSAGIS_Opendata,
    whose item reads "The City of San Antonio dataset defines the area of the
    City Council Districts"; ten records, each naming its present member.
    Its description still names the 2012 plan. Last edited 16 November 2026.
  * Port Arthur: Official_Redistricting_Lines_for_Port_Arthur_ layer 0, four
    records, the layer of the "New Council District and Precinct Map" the
    city's council page links; last edited 7 September 2022. 20.0% of the
    map lies outside the Census outline of the city, so each district is
    cut to that outline (`clip`).
  * Kyle: KCH-ESRI/VotingDistrict layer 0, Districts 2, 4 and 6, the three
    whose voters elect their own member, read through ArcGIS Online's utility
    service the way the city's "Address Lookup-Jurisdiction" map reads it
    (the city's council page links that map; the service behind it answers
    "Token Required" when asked directly).
  * Nacogdoches: Boundaries_Sync layer 41 ("Wards") in the organisation of
    the account CITY_OF_NACOGDOCHES, the layer of the "Council Wards" map the
    city's council page links; five records for its four wards, labelled "NE
    Ward" to "SW Ward" and read as the page's Northeast to Southwest (the
    Northwest Ward in two pieces). Last edited 14 May 2026.
  * San Angelo: elections_p layer 2 ("Single Member Districts"), six records,
    in the organisation of the account COSAGISDivision, the layer of the
    "Elections App" the city's council page links; last edited 1 July 2025.
  * Socorro: Districts_2022 layer 36 in the organisation of the city's
    "Districts Map", which the city's council page links; four district
    records, each naming its present representative, and one at-large record
    that is not read. The layer is titled "Soccoro-Draft_Map_A". The
    organisation's older Districts layer (last edited 12 July 2022) names
    members who have left and draws districts 28.5% apart on the 2020 census;
    it is not read. Last edited 27 December 2024.
  * New Braunfels: OpenData/AddressesBoundaries layer 2 on the city's own map
    server (gismaps.newbraunfels.gov), 13 records for its six districts,
    each naming its present member.
  * Bryan: PublishedWebMapServices/Council layer 0 on the city's own map
    server (maps.bryantx.gov), the layer of the city's "Bryan City Council
    and Single Member Districts" map, five records.

IS EACH THE MAP IN FORCE. Measured 2026-11-29 against the Census Bureau's 2020
blocks (each populated block's internal point inside the Census outline of the
city), the spread between the most and least populous district: Arlington
7.1%, Austin 7.7%, Balch Springs 16.1%, Baytown 5.5%, Cibolo 8.9%, Dallas
10.0%, Duncanville 9.2%, Farmers Branch 3.6%, Galveston 8.2%, Garland 9.7%,
Grand Prairie 9.3%, Irving 8.3%, Lancaster 9.5%, Fort Worth 9.8%, Houston
9.6%, La Porte 20.6%, Laredo 9.0%, Lubbock 7.5%, Midland 5.1%, Odessa 6.0%,
The Colony 7.7%, McKinney 6.2%, Sugar Land 6.7%, Rosenberg 9.0%, Seguin 16.5%,
Tyler 9.0%, Corpus Christi 9.2%, Georgetown 4.3%, Greenville 45.8%, Beaumont
4.7%, Temple 7.0%, Texarkana 6.4%, Harlingen 8.5%, El Paso 9.9%, Texas City
6.3%, Victoria 7.3% (its super districts 6.6%), Weslaco 7.2%, San Antonio
8.8%, Port Arthur 8.1%, Kyle 8.5%, Nacogdoches 9.4%, San Angelo 3.5%, Socorro
4.4%, New Braunfels 3.6%, Bryan 8.2%. Four are above 15%: Balch Springs, La
Porte, Seguin and Greenville. Each is the map its city publishes as current,
Seguin's and Greenville's records name the present members, and no newer map
was found; the spread is recorded here, not corrected. People of 2020 in no
district, on a city's edge or in ground annexed since its map was drawn:
Grand Prairie 608, Farmers Branch 435, Temple 254, Houston 202, Port Arthur
128, Weslaco 67, Harlingen 63, Fort Worth 43, Baytown 33, Corpus Christi 29,
McKinney 29, Texas City 27, Greenville 23, Dallas 21, El Paso 20, San Angelo
20, Seguin 16, San Antonio 15, Lancaster 11, Sugar Land 11, Georgetown 8,
Socorro 7, Lubbock 4, Galveston 3, Laredo 3, Victoria 2.

EACH IS A MAP OF ITS CITY, measured the same day against the Census outline of
the place (share of the city covered, share of the map outside it), written
beside each source below. The floors and ceilings are five points from those
shares. Galveston's map covers 25.0% of the Census outline, with 3 people of
2020 in the rest; The Colony's 84.1%, with none; Grand Prairie's 92.0%. A
point there answers no district. Austin's map reaches 6.9% beyond the outline
and McKinney's 4.1%, and neither is cut: each is the city's own map.

PUBLISHING GAPS, recorded as evidence for the state-publishing ask (gap
tx-municipal-officeholders): no state office publishes a map of any Texas
city's council districts, and 18 of the 63 cities whose districts elect
members publish none this project can read.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts"))
sys.path.insert(0, HERE)

import build_tx_city_councils as councils  # noqa: E402
import city_ward_maps as cwm  # noqa: E402

DALLAS_COUNTY = ("https://services3.arcgis.com/zqe2kwz79KUqUvxC/arcgis/rest/services/"
                 "City_SMD_20250722/FeatureServer/0")


def _own(city, what="council districts"):
    return "the City of %s's own map of its %s" % (city, what)


def _dallas_county(geoid, city, pattern, records, covers, outside):
    return cwm.Source(geoid, DALLAS_COUNTY, "City_SMD", pattern, records=records,
                      covers=covers, outside=outside, where="FIRST_City_Whole='%s'" % city,
                      drawn_from="Dallas County's map of %s's council districts" % city)


SOURCES = (
    cwm.Source("4804000",  # Arlington: covers 99.8%, 0.2% outside
               "https://gis2.arlingtontx.gov/agsext2/rest/services/OpenData/OD_PoliticalBoundary/MapServer/0",
               "DISTRICTID", r"([1-5])", records=5, covers=94.8, outside=5.2,
               where="DISTRICTID >= 1 AND DISTRICTID <= 5", drawn_from=_own("Arlington")),
    cwm.Source("4805000",  # Austin: covers 99.9%, 6.9% outside
               "https://services.arcgis.com/0L95CJ0VTaxqcmED/arcgis/rest/services/"
               "BOUNDARIES_single_member_districts/FeatureServer/0",
               "COUNCIL_DISTRICT", r"([0-9]+)", records=10, covers=94.9, outside=11.9,
               drawn_from=_own("Austin")),
    cwm.Source("4805372",  # Balch Springs: covers 99.8%, 0.4% outside
               "https://services5.arcgis.com/HmZrfXtpyBP9VLYQ/arcgis/rest/services/District_Boundaries/FeatureServer/1",
               "District", r"Place ([3-7])", records=5, covers=94.8, outside=5.4,
               drawn_from=_own("Balch Springs", "council places")),
    cwm.Source("4806128",  # Baytown: covers 98.9%, 1.9% outside
               "https://services8.arcgis.com/2iaYWEMdQLPv0ZUw/arcgis/rest/services/Council_Districts/FeatureServer/7",
               "District", r"District ([1-6])", records=6, covers=93.9, outside=6.9,
               drawn_from=_own("Baytown")),
    cwm.Source("4814920",  # Cibolo: covers 99.4%, 1.6% outside
               "https://services3.arcgis.com/D32JCd9p0r1BYMwd/arcgis/rest/services/2023_Council_Districts/FeatureServer/0",
               "Place", r"Place ([1-4])", records=4, covers=94.4, outside=6.6,
               drawn_from=_own("Cibolo", "2023 council places")),
    cwm.Source("4819000",  # Dallas: covers 99.7%, 0.3% outside
               "https://services2.arcgis.com/rwnOSbfKSwyTBcwN/arcgis/rest/services/CouncilBoundaries/FeatureServer/0",
               "DISTRICT", r"([0-9]+)", records=14, covers=94.7, outside=5.3,
               drawn_from=_own("Dallas")),
    _dallas_county("4821628", "Duncanville", r"Duncanville 0([1-5])", 5, 94.8, 5.1),  # 99.8%, 0.1%
    _dallas_county("4825452", "Farmers Branch", r"Farmers Branch 0([1-5])", 5, 94.8, 6.5),  # 99.8%, 1.5%
    _dallas_county("4837000", "Irving", r"Irving 0([1-7])", 6, 94.8, 5.1),  # 99.8%, 0.1%
    _dallas_county("4841212", "Lancaster", r"Lancaster 0([1-6])", 6, 94.7, 5.1),  # 99.7%, 0.1%
    cwm.Source("4828068",  # Galveston: covers 25.0%, 0.0% outside
               "https://services2.arcgis.com/uGo7PKALPg93ZiO2/arcgis/rest/services/City_Council_Districts/FeatureServer/0",
               "DISTRICTNO", r"([1-6])", records=6, covers=20.0, outside=5.0,
               drawn_from=_own("Galveston")),
    cwm.Source("4829000",  # Garland: covers 99.8%, 0.2% outside
               "https://maps2.garlandtx.gov/server1/rest/services/BASEMAP/COUNCIL_DISTRICTS/MapServer/0",
               "DISTRICT_NUMBER", r"([1-8])", records=8, covers=94.8, outside=5.2,
               drawn_from=_own("Garland")),
    cwm.Source("4830464",  # Grand Prairie: covers 92.0%, 0.2% outside
               "https://services2.arcgis.com/CqeHAxo0ujDIfHnl/arcgis/rest/services/Council_Districts/FeatureServer/373",
               "DISTRICT_NUM", r"([1-6])", records=6, covers=87.0, outside=5.2,
               drawn_from=_own("Grand Prairie")),
    cwm.Source("4827000",  # Fort Worth: covers 99.7%, 0.7% outside
               "https://mapit.fortworthtexas.gov/ags/rest/services/CIVIC/OpenData_Boundaries/MapServer/2",
               "DISTRICT", r"([0-9]+)", records=10, covers=94.7, outside=5.7,
               drawn_from=_own("Fort Worth")),
    cwm.Source("4835000",  # Houston: covers 99.7%, 3.9% outside
               "https://services.arcgis.com/NummVBqZSIJKUeVR/arcgis/rest/services/CouncilDistrict2024/FeatureServer/0",
               "DISTRICT", r"([A-K])", records=11, covers=94.7, outside=8.9,
               drawn_from=_own("Houston")),
    cwm.Source("4841440",  # La Porte: covers 98.1%, 1.2% outside
               "https://services3.arcgis.com/K8W2oZWmBOVHwjhP/arcgis/rest/services/"
               "COUNCIL_DISTRICTS_Web_AppBuilder_Single_Services/FeatureServer/0",
               "District", r"([1-6])", records=6, covers=93.1, outside=6.2,
               drawn_from=_own("La Porte")),
    cwm.Source("4841464",  # Laredo: covers 98.8%, 0.2% outside
               "https://services3.arcgis.com/h9QEFLHkUI1SIRs7/arcgis/rest/services/OL___Council_Districts__New_/FeatureServer/4",
               "DISTRICT", r"([1-8])", records=8, covers=93.8, outside=5.2,
               drawn_from=_own("Laredo", "2022 council districts")),
    cwm.Source("4845000",  # Lubbock: covers 99.8%, 1.2% outside
               "https://services2.arcgis.com/eYXun6c1pgy8Qpta/arcgis/rest/services/Council_Districts/FeatureServer/0",
               "DISTRICT", r"([1-6])", records=6, covers=94.8, outside=6.2,
               drawn_from=_own("Lubbock")),
    cwm.Source("4848072",  # Midland: covers 99.9%, 1.5% outside
               "https://services.arcgis.com/0H6bQdxd9223gQB5/arcgis/rest/services/Council_District_Collab/FeatureServer/2",
               "SUBTYPEFIELD", r"([1-4])", records=4, covers=94.9, outside=6.5,
               where="SUBTYPEFIELD <= 4", drawn_from=_own("Midland")),
    cwm.Source("4853388",  # Odessa: covers 99.5%, 1.3% outside
               "https://services6.arcgis.com/96XBo0KviQ3nV6zg/arcgis/rest/services/"
               "Local_District_(public_view)/FeatureServer/4",
               "DISTRICTID", r"([1-5])", records=5, covers=94.5, outside=6.3,
               where="DISTRICTID <> '0'", drawn_from=_own("Odessa")),
    cwm.Source("4872530",  # The Colony: covers 84.1%, 2.5% outside
               "https://services7.arcgis.com/NtagReHcEIgwlvoP/arcgis/rest/services/Council_Districts/FeatureServer/140",
               "PLACE", r"Place ([3-6])", records=4, covers=79.1, outside=7.5,
               drawn_from=_own("The Colony", "council places")),
    cwm.Source("4845744",  # McKinney: covers 99.7%, 4.1% outside
               "https://maps.mckinneytexas.org/mckinney/rest/services/OpenData/Addresses_Boundaries/MapServer/2",
               "DIST", r"([1-4])", records=4, covers=94.7, outside=9.1,
               drawn_from=_own("McKinney")),
    cwm.Source("4870808",  # Sugar Land: covers 99.7%, 0.4% outside
               "https://interactivemaps.sugarlandtx.gov/512/rest/services/Interactive_Map/"
               "Voting_Council_District_Map/MapServer/2",
               "District", r"([1-4])", records=4, covers=94.7, outside=5.4,
               drawn_from=_own("Sugar Land")),
    cwm.Source("4863284",  # Rosenberg: covers 99.4%, 0.2% outside
               "https://maps.rosenbergtx.gov/server/rest/services/AGOL/AGOL_INDV_CouncilDistricts/FeatureServer/39",
               "DIST", r"([1-4])", records=4, covers=94.4, outside=5.2,
               drawn_from=_own("Rosenberg")),
    cwm.Source("4866644",  # Seguin: covers 99.6%, 2.8% outside
               "https://gis.seguintexas.gov/arcgis/rest/services/Data_Download/Council_Districts_Open_Data/FeatureServer/0",
               "council_district", r"([1-8])", records=8, covers=94.6, outside=7.8,
               drawn_from=_own("Seguin")),
    cwm.Source("4874144",  # Tyler: covers 99.7%, 0.5% outside
               "https://gis.cityoftyler.net/arcgis/rest/services/Tyler_Council_Districts/FeatureServer/4",
               "DISTRICTID", r"([1-6])", records=6, covers=94.7, outside=5.5,
               drawn_from=_own("Tyler")),
    cwm.Source("4817000",  # Corpus Christi: covers 99.6%, 5.2% outside
               "https://services.arcgis.com/0J4ZNc4NaTguvRy0/arcgis/rest/services/Single_Member_District/FeatureServer/0",
               "District", r"([1-5])", records=5, covers=94.6, outside=10.2,
               drawn_from="Corpus Christi's map of its single-member districts, last updated February 2022"),
    cwm.Source("4829336",  # Georgetown: covers 99.4%, 0.9% outside
               "https://gis.georgetowntexas.gov/arcgis/rest/services/PublicWebMaps/"
               "CityCouncilDistricts_WebMap/MapServer/2",
               "District", r"([1-7])", records=7, covers=94.4, outside=5.9,
               drawn_from=_own("Georgetown")),
    cwm.Source("4830920",  # Greenville: covers 99.7%, 0.2% outside
               "https://services3.arcgis.com/PbnvqazCuoNZ4rzO/arcgis/rest/services/CityCouncil/FeatureServer/432",
               "District", r"([1-6])", records=6, covers=94.7, outside=5.2,
               drawn_from=_own("Greenville")),
    cwm.Source("4807000",  # Beaumont: covers 99.8%, 0.4% outside
               "https://services.arcgis.com/wyDgaTdYqIafVmj4/arcgis/rest/services/Ward_Map_WFL1/FeatureServer/0",
               "Ward", r"([1-4])", records=4, covers=94.8, outside=5.4,
               drawn_from=_own("Beaumont", "wards")),
    cwm.Source("4872176",  # Temple: covers 96.9%, 0.6% outside
               "https://services3.arcgis.com/jjDKBbyoUNyhuTYf/arcgis/rest/services/"
               "TempleCi_CD_IP1_JPB_EDGE_Export_AdoptedDec162021/FeatureServer/0",
               "DISTRICT", r"([1-4])", records=4, covers=91.9, outside=5.6,
               drawn_from="Bell County's map of Temple's council districts, adopted 16 December 2021"),
    cwm.Source("4872368",  # Texarkana: covers 99.9%, 0.4% outside
               "https://utility.arcgis.com/usrsvcs/servers/7e895da725f847c38be60f72aa97e1c1/rest/services/"
               "TxkTXWards/MapServer/0",
               "districtid", r"([1-6])", records=6, covers=94.9, outside=5.4,
               drawn_from="Texarkana Water Utilities' map of Texarkana, Texas's wards"),
    cwm.Source("4832372",  # Harlingen: covers 98.0%, 1.3% outside
               "https://services3.arcgis.com/gSCPzHZGMdbiljnH/arcgis/rest/services/"
               "Harlingen_Single_Member_Districts_2022/FeatureServer/0",
               "DISTRICT", r"District ([1-5])", records=5, covers=93.0, outside=6.3,
               drawn_from=_own("Harlingen", "2022 single-member districts")),
    cwm.Source("4824000",  # El Paso: covers 99.8%, 0.1% outside
               "https://gis.elpasotexas.gov/arcgis/rest/services/RepresentativeDistricts/FeatureServer/0",
               "DISTRICT", r"([1-8])", records=8, covers=94.8, outside=5.1,
               drawn_from=_own("El Paso", "representative districts")),
    cwm.Source("4872392",  # Texas City: covers 98.9%, 2.9% outside
               "https://services7.arcgis.com/2iAOv9D7729Bn31m/arcgis/rest/services/"
               "Commissioner_Districts_ReadOnly_view/FeatureServer/17",
               "District", r"([1-4])", records=4, covers=93.9, outside=7.9,
               drawn_from=_own("Texas City", "commissioner districts")),
    cwm.Source("4875428",  # Victoria's districts: covers 99.6%, 0.1% outside
               "https://services6.arcgis.com/z8Duli34FfmN3nn5/arcgis/rest/services/"
               "City_of_Victoria_Council_Districts/FeatureServer/0",
               "District", r"([1-4])", records=4, covers=94.6, outside=5.1, wards=range(1, 5),
               drawn_from=_own("Victoria")),
    cwm.Source("4875428",  # Victoria's super districts: covers 99.6%, 0.1% outside
               "https://services6.arcgis.com/z8Duli34FfmN3nn5/arcgis/rest/services/"
               "City_of_Victoria_Super_Council_Districts/FeatureServer/0",
               "District", r"([56])", records=2, covers=94.6, outside=5.1, wards=(5, 6),
               word="Super District", key="4875428-sd",
               drawn_from=_own("Victoria", "super districts")),
    cwm.Source("4877272",  # Weslaco: covers 99.4%, 0.8% outside
               "https://services7.arcgis.com/9yzEIJbAp0HzkDjg/arcgis/rest/services/COW_SINGLE_MEMBER_DISTRICTS/FeatureServer/2",
               "District_N", r"District ([2-5])", records=4, rename={"5": "1"}, covers=94.4, outside=5.8,
               drawn_from=_own("Weslaco", "single-member districts of 21 February 2024")),
    cwm.Source("4865000",  # San Antonio: covers 99.9%, 0.6% outside
               "https://services.arcgis.com/g1fRTDLeMgspWrYp/arcgis/rest/services/CouncilDistricts/FeatureServer/2",
               "District", r"([0-9]+)", records=10, covers=94.9, outside=5.6,
               drawn_from=_own("San Antonio")),
    cwm.Source("4858820",  # Port Arthur: covers 95.6%, 20.0% outside
               "https://services1.arcgis.com/kFBW8xGuknyS8WK0/arcgis/rest/services/"
               "Official_Redistricting_Lines_for_Port_Arthur_/FeatureServer/0",
               "DISTRICT", r"([1-4])", records=4, covers=90.6, outside=25.0, clip=True,
               drawn_from=_own("Port Arthur")),
    cwm.Source("4839952",  # Kyle: covers 99.6%, 0.7% outside
               "https://utility.arcgis.com/usrsvcs/servers/bf8ee5e64eff46598ba7d5984055356e/rest/services/"
               "KCH-ESRI/VotingDistrict/FeatureServer/0",
               "District", r"([246])", records=3, covers=94.6, outside=5.7,
               drawn_from=_own("Kyle")),
    cwm.Source("4850256",  # Nacogdoches: covers 99.9%, 0.1% outside
               "https://services.arcgis.com/yA8uipuHzEEjGgU1/arcgis/rest/services/Boundaries_Sync/FeatureServer/41",
               "ward", r"(NE|NW|SE|SW) Ward", records=5, parts=1, covers=94.9, outside=5.1,
               rename={"NE": "Northeast", "NW": "Northwest", "SE": "Southeast", "SW": "Southwest"},
               drawn_from=_own("Nacogdoches", "wards")),
    cwm.Source("4864472",  # San Angelo: covers 99.7%, 0.1% outside
               "https://services7.arcgis.com/FMMKUgitF67uKfgb/arcgis/rest/services/elections_p/FeatureServer/2",
               "DISTRICTID", r"([1-6])", records=6, covers=94.7, outside=5.1,
               drawn_from=_own("San Angelo", "single-member districts")),
    cwm.Source("4868636",  # Socorro: covers 99.3%, 1.0% outside
               "https://services7.arcgis.com/qFZTU3XIcy565xhg/arcgis/rest/services/Districts_2022/FeatureServer/36",
               "DISTRICT", r"([1-4])", records=4, covers=94.3, outside=6.0,
               where="DISTRICT <> 'At-Large'", drawn_from=_own("Socorro")),
    cwm.Source("4850820",  # New Braunfels: covers 99.8%, 0.8% outside; 13 records for 6 districts
               "https://gismaps.newbraunfels.gov/arcserverwa22/rest/services/OpenData/AddressesBoundaries/MapServer/2",
               "District", r"([1-6])", records=13, parts=7, covers=94.8, outside=5.8,
               drawn_from=_own("New Braunfels")),
    cwm.Source("4810912",  # Bryan: covers 99.8%, 0.3% outside
               "https://maps.bryantx.gov/server/rest/services/PublishedWebMapServices/Council/MapServer/0",
               "DISTRICT", r"([1-5])(?:\.0)?", records=5, covers=94.8, outside=5.3,
               drawn_from=_own("Bryan", "single-member districts")),
)

SPEC = cwm.Spec(
    tag="tx",
    label="build_tx_city_wards",
    user_agent=councils.USER_AGENT,
    seats_file="tx-city-council-seats.json",
    out_file="tx-city-wards.json",
    sources=SOURCES,
    undrawn=councils.SPEC.undrawn,
    card_claims=(
        "the map its city publishes",
    ),
    # Each more than 300 metres from every district edge on its map and inside
    # the Census's outline of the city; the district given is the one the
    # map's own layer answered when asked about the point on 2026-11-29.
    inside=(
        (-97.06399, 32.71038, "4804000-5", "a point in Arlington"),  # 546 m from a ward edge; the layer answers [5]
        (-97.77793, 30.35630, "4805000-10", "a point in Austin"),  # 1698 m from a ward edge; the layer answers [10]
        (-96.59034, 32.71333, "4805372-7", "a point in Balch Springs"),  # 460 m from a ward edge; the layer answers ['Place 7']
        (-94.94861, 29.72665, "4806128-6", "a point in Baytown"),  # 896 m from a ward edge; the layer answers ['District 6']
        (-98.20223, 29.56316, "4814920-4", "a point in Cibolo"),  # 1240 m from a ward edge; the layer answers ['Place 4']
        (-96.80433, 32.80685, "4819000-14", "a point in Dallas"),  # 878 m from a ward edge; the layer answers ['14']
        (-96.90849, 32.66792, "4821628-5", "a point in Duncanville"),  # 673 m from a ward edge; the layer answers ['Duncanville 05']
        (-96.86455, 32.93928, "4825452-5", "a point in Farmers Branch"),  # 807 m from a ward edge; the layer answers ['Farmers Branch 05']
        (-94.90979, 29.23276, "4828068-6", "a point in Galveston"),  # 1368 m from a ward edge; the layer answers [6]
        (-96.97563, 32.84838, "4837000-7", "a point in Irving"),  # 793 m from a ward edge; the layer answers ['Irving 07']
        (-96.78486, 32.62978, "4841212-6", "a point in Lancaster"),  # 718 m from a ward edge; the layer answers ['Lancaster 06']
        (-96.64513, 32.93315, "4829000-8", "a point in Garland"),  # 1175 m from a ward edge; the layer answers ['8']
        (-97.02248, 32.61163, "4830464-6", "a point in Grand Prairie"),  # 1544 m from a ward edge; the layer answers [6]
        (-97.28646, 32.76032, "4827000-11", "a point in Fort Worth"),  # 951 m from a ward edge; the layer answers ['11']
        (-95.45922, 29.63765, "4835000-K", "a point in Houston"),  # 3254 m from a ward edge; the layer answers ['K']
        (-95.06906, 29.65946, "4841440-6", "a point in La Porte"),  # 570 m from a ward edge; the layer answers ['6']
        (-99.51143, 27.52015, "4841464-8", "a point in Laredo"),  # 1258 m from a ward edge; the layer answers ['8']
        (-101.92277, 33.59380, "4845000-6", "a point in Lubbock"),  # 1659 m from a ward edge; the layer answers [6]
        (-102.20393, 31.93834, "4848072-4", "a point in Midland"),  # 784 m from a ward edge; the layer answers [4]
        (-96.87290, 33.09745, "4872530-6", "a point in The Colony"),  # 405 m from a ward edge; the layer answers ['Place 6']
        (-96.72796, 33.19737, "4845744-4", "a point in McKinney"),  # 1034 m from a ward edge; the layer answers [4]
        (-95.63821, 29.56442, "4870808-4", "a point in Sugar Land"),  # 1550 m from a ward edge; the layer answers [4]
        (-95.75927, 29.53881, "4863284-4", "a point in Rosenberg"),  # 576 m from a ward edge; the layer answers [4]
        (-97.93450, 29.59278, "4866644-8", "a point in Seguin"),  # 655 m from a ward edge; the layer answers ['8']
        (-95.29179, 32.28386, "4874144-6", "a point in Tyler"),  # 1197 m from a ward edge; the layer answers ['6']
        (-97.38504, 27.66493, "4817000-5", "a point in Corpus Christi"),  # 2043 m from a ward edge; the layer answers [5]
        (-97.62625, 30.62611, "4829336-7", "a point in Georgetown"),  # 658 m from a ward edge; the layer answers ['7']
        (-96.12649, 33.14571, "4830920-6", "a point in Greenville"),  # 1105 m from a ward edge; the layer answers [6]
        (-94.08753, 30.03487, "4807000-4", "a point in Beaumont"),  # 632 m from a ward edge; the layer answers ['4']
        (-97.43077, 31.10995, "4872176-4", "a point in Temple"),  # 1275 m from a ward edge; the layer answers ['4']
        (-94.06748, 33.47721, "4872368-6", "a point in Texarkana"),  # 1180 m from a ward edge; the layer answers ['6']
        (-97.76202, 26.18482, "4832372-5", "a point in Harlingen"),  # 967 m from a ward edge; the layer answers ['District 5']
        (-96.96975, 28.83885, ["4875428-4", "4875428-6"], "a point in Victoria's District 4 and Super District 6"),  # 1189 m from a District edge; the District layer answers ['4']
        (-97.99686, 26.17886, "4877272-4", "a point in Weslaco"),  # 660 m from a ward edge; the layer answers ['District 4']
        (-98.40355, 29.56820, "4865000-10", "a point in San Antonio"),  # 3367 m from a ward edge; the layer answers [10]
        (-106.50615, 31.80570, "4824000-8", "a point in El Paso"),  # 2617 m from a ward edge; the layer answers ['8']
        (-93.99931, 29.91673, "4858820-4", "a point in Port Arthur"),  # 2559 m from a ward edge; the layer answers ['4']
        (-102.39023, 31.84257, "4853388-5", "a point in Odessa"),  # 1276 m from a ward edge; the layer answers ['5']
        (-97.00484, 28.85726, ["4875428-3", "4875428-6"], "a point in Victoria's District 3 and Super District 6"),  # 1570 m from a Super District edge; the Super District layer answers ['6']
        (-94.82260, 29.47715, "4872392-4", "a point in Texas City"),  # 5718 m from a ward edge; the layer answers ['4']
        (-97.85512, 30.00724, "4839952-6", "a point in Kyle"),  # 710 m from a ward edge; the layer answers [6]
        (-94.67020, 31.60042, "4850256-Southwest", "a point in Nacogdoches"),  # 837 m from a ward edge; the layer answers ['SW Ward']
        (-100.50234, 31.42727, "4864472-6", "a point in San Angelo"),  # 1457 m from a ward edge; the layer answers ['6']
        (-98.12740, 29.67226, "4850820-6", "a point in New Braunfels"),  # 518 m from a ward edge; the layer answers [6]
        (-96.47804, 30.64045, "4810912-5", "a point in Bryan"),  # 1405 m from a ward edge; the layer answers [5.0]
        (-106.27570, 31.61475, "4868636-4", "a point in Socorro"),  # 933 m from a ward edge; the layer answers ['4']
    ),
    # The Census's internal point of each place (TIGERweb, read 2026-11-29).
    outside=(
        (-96.74794, 33.05077, "a point in Plano, which elects every place at large"),
        (-96.70807, 32.97229, "a point in Richardson, whose places the whole city elects"),
        (-96.58416, 32.75955, "a point in Mesquite, whose districts Dallas County's map draws and this one does not"),
    ),
)

if __name__ == "__main__":
    cwm.main(SPEC, __doc__)
