#!/usr/bin/env python3
"""
Build fl/data/app/fl-city-wards.json: the council and commission districts of
25 of Florida's cities of 25,000 or more, each read from a map the city or
its county publishes.

    python3 fl/scripts/build_fl_city_wards.py            # fetch, check, write
    python3 fl/scripts/build_fl_city_wards.py --check    # offline
    python3 fl/scripts/build_fl_city_wards.py --watch    # has any map changed?

The work is scripts/city_ward_maps.py; this file says where each map is and
how to read it. WHICH cities are drawn is read from the seats file the council
roster is built from (fl/data/source/fl-city-council-seats.json): every city
with a seat its own district's voters elect, 31 in all, less the six that
fl/scripts/build_fl_city_councils.py's UNDRAWN table names with the reason
(Tampa, Pensacola, Tamarac, North Lauderdale, Winter Garden and Bonita
Springs). Cities that tie each seat to a district and elect it
citywide (St. Petersburg, Port St. Lucie, Lakeland and others) are not drawn,
because where a reader lives does not change who represents them.

THE MAPS, each found on ArcGIS Online or the city's own map server and read on
2026-11-29 with the districtry token, robots.txt read first on every host:
  * Fort Lauderdale: CityCommissionDistricts layer 0 on the city's own map
    server (gis.fortlauderdale.gov), four records with a DISTRICTID.
  * Hollywood: CommissionDistricts layer 0 in the city's organisation, six
    records with a district number; last edited 25 November 2026.
  * Pembroke Pines: CC_Districts layer 0 in the city's organisation, four
    records with a DISTRICT; last edited 21 January 2025.
  * Deerfield Beach: Commission_Districts layer 0 in the city's organisation
    ("Commission Districts 2025"), four records; its description: "The latest
    boundary was approved by resolution 2024/087, on Jun 4, 2024."
  * Pompano Beach: Commission_District layer 0 in the city's organisation,
    five records with a DISTRICTID; last edited 15 July 2024.
  * Davie: AdministrativeAreas_wm layer 4 ("Town Council Districts 2021") on
    the town's own map server (gis.davie-fl.gov), four records; layer 5 there
    is the 2012 map, which is not read.
  * Miami: Commission_Districts layer 0 in the city's organisation, five
    records with a COMDISTID; last edited 17 December 2025.
  * Miami Gardens and North Miami: Miami-Dade County's MiamiGardensDistrict
    and NorthMiamiDistrict layers (the county's Elections Department runs
    both cities' elections), four records each with an ID; last edited 27
    September 2024 and 5 April 2023. North Miami's own council district layer
    (COUNCIL_DISTRICT_MAP_WFL1, last edited 2 June 2025) is not used: its
    districts are 18.5% apart on the 2020 census and the county's 4.8%.
  * Boynton Beach: CommissionDistricts layer 0 on the city's own map server
    (gispub.bbfl.us), titled "(Live)" on ArcGIS Online, four records with a
    COMM_DIST. Its description still calls it "the second of four
    alternative Commission District boundaries presented to the City"; each
    record names the district's present commissioner.
  * Lake Worth Beach: HostedService_CommissionDistricts layer 0 in the city's
    organisation, four records labelled "District 1" to "District 4"; last
    edited 10 November 2026. The city's older City_Commissioner_Districts
    layer (last edited 30 March 2022) draws different lines, 72.1% apart on
    the 2020 census, and is not read.
  * Deltona: City_of_Deltona_Commission_Districts_Aug2019 layer 8
    ("DeltonaCityCommissionDistrictBoundaries") in the city's organisation,
    six records with a CC_District; last edited 12 May 2026.
  * Orlando: OrlandoPoliticalCommDist layer 0 in the city's organisation, six
    records with a CommissionerDistrictID; last edited 22 November 2026. Its
    description still dates the boundaries to 2011.
  * Ormond Beach: City_Commission_Zones layer 0 in the city's organisation,
    four records with a Zone; last edited 20 November 2026.
  * Daytona Beach: AdministrativeData layer 0 ("Commission Zones") on the
    city's own map server (gis2.codb.us), six records with a DISTRICTID.
  * Gainesville: City_of_Gainesville_Commissioner_Districts_view layer 0 in
    Alachua County's organisation, four records with a WRD; last edited 10
    September 2025.
  * Fort Myers: Wards1 layer 0 in the city's organisation, six records with a
    Ward; last edited 28 November 2026.
  * Fort Pierce: FP_CityCommissioner_ElectionDistricts layer 0 in the city's
    organisation, two records labelled "District 1" and "District 2", each
    electing two commissioners; last edited 24 September 2026.
  * Key West: Single_Member_Commission_Districts_2021 layer 0 in the city's
    organisation, seven records labelled "District I" to "District VI"
    (District III in two pieces); last edited 9 November 2026.
  * Leesburg: CommissionDistrictsNew layer 0 in the city's organisation
    ("LSBGCommDist2021Edit"), five records with a DIST; last edited 24 March
    2022.
  * Panama City: Commission_Districts_2022 layer 0 in the city's organisation,
    eight records for four wards (Wards 3 and 4 in several pieces); its
    description: "On December 13th 2022, the City commission passed
    Ordinance No. 3134 that redefined the ward boundaries".
  * Sanford: ElectoralDistricts layer 0 in the city's organisation, four
    records with a DISTRICTID; its description: "City of Sanford Commisssion
    districts redrawn after 2020 Decennial Census."
  * Sarasota: CommissionDistricts layer 0 in the city's organisation, three
    records with a Commission_District; last edited 6 November 2019.
  * Ocoee: Electedofficialstest_MIL1 layer 5 on the city's own map server
    (maps.ocoee.org), 108 records carrying a DISTRICT, merged by district
    (`dissolve`). The service's name calls it a test; its layer 4 names each
    district's present commissioner over the same ground.
  * Jacksonville (read 2026-12-06): "Council District" layer 7 of the City of
    Jacksonville's own map server (maps.coj.net, PlanItGeoTrees/MapServer),
    14 records with a DISTRICT; only that field is read, never the fields
    beside it that name each district's member and their contacts. No
    licence text. Jacksonville is consolidated with Duval County, so the map
    covers the whole county, the four other cities in it included, and the
    County card names this council for Duval (fl/index.html). Its districts
    hold 67,585 to 74,659 of the 2020 census's people, 9.95% of the even share
    apart (measured on the county's blocks, 2026-12-06).

IS EACH THE MAP IN FORCE. Measured 2026-11-29 against the Census Bureau's 2020
blocks (each populated block's internal point inside the Census outline of the
city), the spread between the most and least populous district: Fort
Lauderdale 4.1%, Hollywood 4.5%, Pembroke Pines 5.2%, Deerfield Beach 11.9%,
Pompano Beach 11.5%, Davie 3.6%, Miami 7.6%, Miami Gardens 0.4%, North Miami
4.8%, Boynton Beach 5.5%, Lake Worth Beach 19.4%, Deltona 6.3%, Orlando 10.0%,
Ormond Beach 4.8%, Daytona Beach 9.8%, Gainesville 8.4%, Fort Myers 5.1%, Fort
Pierce 0.4%, Key West 43.2%, Leesburg 13.4%, Panama City 7.6%, Sanford 5.4%,
Sarasota 8.2%, Ocoee 6.4%. Five are above 10%. Deerfield Beach's map was
approved in 2024. Key West's records carry the city's own count of each
district (4,117 to 4,655 people), which a census block that straddles a line
moves by hundreds in a city this small. Pompano Beach's, Lake Worth Beach's
and Leesburg's are the maps each city publishes as current, and no newer one
was found; the spread is recorded here, not corrected. People of 2020 in no
district, on a city's edge or in ground annexed since its map was drawn:
Leesburg 518, Pompano Beach 674, Gainesville 80, Daytona Beach 40, Orlando 33,
Sanford 28, Panama City 19, Deltona 15, Sarasota 14.

EACH IS A MAP OF ITS CITY, measured the same day against the Census outline of
the place (share of the city covered, share of the map outside it), written
beside each source below. The floors and ceilings are five points from those
shares. Key West's map covers 84.4% of the city, Leesburg's 85.5% and
Sarasota's 78.5%: Key West's and Sarasota's outlines take in water, and
Leesburg has annexed land since 2022. A point there answers no district.

PUBLISHING GAPS, recorded as evidence for the state-publishing ask (gap
fl-municipal-officeholders): no state office publishes a map of any Florida
city's council districts, and six of the 31 cities whose districts elect
members publish none this project can read.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts"))
sys.path.insert(0, HERE)

import build_fl_city_councils as councils  # noqa: E402
import city_ward_maps as cwm  # noqa: E402

ROMAN = {"I": "1", "II": "2", "III": "3", "IV": "4", "V": "5", "VI": "6"}
MIAMI_DADE = "https://services.arcgis.com/8Pc9XBTAsYuxx9Ny/arcgis/rest/services/"


def _own(city, what="commission districts"):
    return "the City of %s's own map of its %s" % (city, what)


SOURCES = (
    cwm.Source("1224000",  # Fort Lauderdale: covers 99.8%, 0.2% outside
               "https://gis.fortlauderdale.gov/server/rest/services/CityCommissionDistricts/FeatureServer/0",
               "DISTRICTID", r"([1-4])", records=4, covers=94.8, outside=5.2,
               drawn_from=_own("Fort Lauderdale")),
    cwm.Source("1232000",  # Hollywood: covers 94.7%, 0.4% outside
               "https://services1.arcgis.com/lfAczuQbfdRGdFQE/arcgis/rest/services/CommissionDistricts/FeatureServer/0",
               "DISTRICT_", r"([1-6])", records=6, covers=89.7, outside=5.4,
               drawn_from=_own("Hollywood")),
    cwm.Source("1255775",  # Pembroke Pines: covers 99.7%, 0.2% outside
               "https://services6.arcgis.com/OlJkQnf39yF1a7pM/arcgis/rest/services/CC_Districts/FeatureServer/0",
               "DISTRICT", r"([1-4])", records=4, covers=94.7, outside=5.2,
               drawn_from=_own("Pembroke Pines")),
    cwm.Source("1216725",  # Deerfield Beach: covers 99.8%, 0.5% outside
               "https://services1.arcgis.com/yJ4j7ns7W6juha0m/arcgis/rest/services/Commission_Districts/FeatureServer/0",
               "NAME", r"([1-4])", records=4, covers=94.8, outside=5.5,
               drawn_from=_own("Deerfield Beach")),
    cwm.Source("1258050",  # Pompano Beach: covers 99.2%, 0.3% outside
               "https://services.arcgis.com/HnPbdNoPBNAJ6Oel/arcgis/rest/services/Commission_District/FeatureServer/0",
               "DISTRICTID", r"([1-5])", records=5, covers=94.2, outside=5.3,
               drawn_from=_own("Pompano Beach")),
    cwm.Source("1216475",  # Davie: covers 99.2%, 0.2% outside
               "https://gis.davie-fl.gov/gis/rest/services/AdminAreas/AdministrativeAreas_wm/MapServer/4",
               "DISTRICTID", r"([1-4])", records=4, covers=94.2, outside=5.2,
               drawn_from="the Town of Davie's own map of its 2021 council districts"),
    cwm.Source("1245000",  # Miami: covers 99.2%, 0.5% outside
               "https://services1.arcgis.com/CvuPhqcTQpZPT9qY/arcgis/rest/services/Commission_Districts/FeatureServer/0",
               "COMDISTID", r"([1-5])", records=5, covers=94.2, outside=5.5,
               drawn_from=_own("Miami")),
    cwm.Source("1245060",  # Miami Gardens: covers 99.8%, 0.2% outside
               MIAMI_DADE + "MiamiGardensDistrict_gdb/FeatureServer/0",
               "ID", r"([1-4])", records=4, covers=94.8, outside=5.2,
               drawn_from="Miami-Dade County's map of Miami Gardens's council districts"),
    cwm.Source("1249450",  # North Miami: covers 100.0%, 0.7% outside
               MIAMI_DADE + "NorthMiamiDistrict_gdb/FeatureServer/0",
               "ID", r"([1-4])", records=4, covers=95.0, outside=5.7,
               drawn_from="Miami-Dade County's map of North Miami's council districts"),
    cwm.Source("1207875",  # Boynton Beach: covers 99.7%, 0.4% outside
               "https://gispub.bbfl.us/pubmap/rest/services/Mapping/CommissionDistricts/MapServer/0",
               "COMM_DIST", r"([1-4])", records=4, covers=94.7, outside=5.4,
               drawn_from=_own("Boynton Beach")),
    cwm.Source("1239081",  # Lake Worth Beach: covers 100.0%, 0.0% outside
               "https://services.arcgis.com/7WhCoUCKiV0gpuKp/arcgis/rest/services/"
               "HostedService_CommissionDistricts/FeatureServer/0",
               "DISTRICT", r"District ([1-4])", records=4, covers=95.0, outside=5.0,
               drawn_from=_own("Lake Worth Beach")),
    cwm.Source("1217200",  # Deltona: covers 99.8%, 0.4% outside
               "https://services8.arcgis.com/6cL9bvCl36WFhJd3/arcgis/rest/services/"
               "City_of_Deltona_Commission_Districts_Aug2019/FeatureServer/8",
               "CC_District", r"([1-6])", records=6, covers=94.8, outside=5.4,
               drawn_from=_own("Deltona")),
    cwm.Source("1253000",  # Orlando: covers 99.6%, 0.9% outside
               "https://services5.arcgis.com/mMuoPCaIYD4wEgDl/arcgis/rest/services/OrlandoPoliticalCommDist/FeatureServer/0",
               "CommissionerDistrictID", r"([1-6])", records=6, covers=94.6, outside=5.9,
               drawn_from=_own("Orlando")),
    cwm.Source("1253150",  # Ormond Beach: covers 98.9%, 2.5% outside
               "https://services5.arcgis.com/tHety5Dlgpjia0CW/arcgis/rest/services/City_Commission_Zones/FeatureServer/0",
               "Zone", r"([1-4])", records=4, covers=93.9, outside=7.5,
               drawn_from=_own("Ormond Beach", "commission zones")),
    cwm.Source("1216525",  # Daytona Beach: covers 99.4%, 0.2% outside
               "https://gis2.codb.us/arcgis/rest/services/BaseFeatures/AdministrativeData/MapServer/0",
               "DISTRICTID", r"([1-6])", records=6, covers=94.4, outside=5.2,
               drawn_from=_own("Daytona Beach", "commission zones")),
    cwm.Source("1225175",  # Gainesville: covers 99.8%, 0.3% outside
               "https://services1.arcgis.com/MiBZ4u97DWldovjI/arcgis/rest/services/"
               "City_of_Gainesville_Commissioner_Districts_view/FeatureServer/0",
               "WRD", r"([1-4])", records=4, covers=94.8, outside=5.3,
               drawn_from="Alachua County's map of Gainesville's commission districts"),
    cwm.Source("1224125",  # Fort Myers: covers 99.7%, 0.2% outside
               "https://services1.arcgis.com/T37xMyv8DRNzouiI/arcgis/rest/services/Wards1/FeatureServer/0",
               "Ward", r"([1-6])", records=6, covers=94.7, outside=5.2,
               drawn_from=_own("Fort Myers", "wards")),
    cwm.Source("1224300",  # Fort Pierce: covers 98.3%, 3.1% outside
               "https://services1.arcgis.com/oDRzuf2MGmdEHAbQ/arcgis/rest/services/"
               "FP_CityCommissioner_ElectionDistricts/FeatureServer/0",
               "District", r"District ([12])", records=2, covers=93.3, outside=8.1,
               drawn_from=_own("Fort Pierce")),
    cwm.Source("1236550",  # Key West: covers 84.4%, 0.6% outside
               "https://services3.arcgis.com/aIpcLPHSEqH4LbLl/arcgis/rest/services/"
               "Single_Member_Commission_Districts_2021/FeatureServer/0",
               "District", r"District (I|II|III|IV|V|VI)", records=7, parts=1, rename=ROMAN,
               covers=79.4, outside=5.6,
               drawn_from=_own("Key West")),
    cwm.Source("1239875",  # Leesburg: covers 85.5%, 2.8% outside
               "https://services.arcgis.com/G6KtuA4UmA7KXzkM/arcgis/rest/services/CommissionDistrictsNew/FeatureServer/0",
               "DIST", r"([1-5])", records=5, covers=80.5, outside=7.8,
               drawn_from=_own("Leesburg")),
    cwm.Source("1254700",  # Panama City: covers 99.7%, 0.5% outside
               "https://services3.arcgis.com/RfAh242jlP6Nb5vP/arcgis/rest/services/Commission_Districts_2022/FeatureServer/0",
               "WardNumber", r"([1-4])", records=8, parts=4, covers=94.7, outside=5.5,
               drawn_from=_own("Panama City", "wards")),
    cwm.Source("1263650",  # Sanford: covers 97.6%, 2.7% outside
               "https://services1.arcgis.com/EPXb1p5YttfWtj8l/arcgis/rest/services/ElectoralDistricts/FeatureServer/0",
               "DISTRICTID", r"([1-4])", records=4, covers=92.6, outside=7.7,
               drawn_from=_own("Sanford")),
    cwm.Source("1264175",  # Sarasota: covers 78.5%, 0.1% outside
               "https://services3.arcgis.com/AWDwYUpli8WqpWxQ/arcgis/rest/services/CommissionDistricts/FeatureServer/0",
               "Commission_District", r"([1-3])", records=3, covers=73.5, outside=5.1,
               drawn_from=_own("Sarasota")),
    cwm.Source("1235000",  # Jacksonville: covers 95.2%, 2.0% outside (2026-12-06)
               "https://maps.coj.net/coj/rest/services/PlanItGeoTrees/PlanItGeoTrees/MapServer/7",
               "DISTRICT", r"([1-9]|1[0-4])", records=14, covers=90.2, outside=7.0,
               drawn_from="the City of Jacksonville's own map of its council districts"),
    cwm.Source("1251075",  # Ocoee: covers 98.3%, 0.5% outside; 108 records for 4 districts
               "https://maps.ocoee.org/arcgis/rest/services/Electedofficialstest_MIL1/MapServer/5",
               "DISTRICT", r"([1-4])", records=108, parts=104, dissolve=True, covers=93.3, outside=5.5,
               drawn_from=_own("Ocoee")),
)

SPEC = cwm.Spec(
    tag="fl",
    label="build_fl_city_wards",
    user_agent=councils.USER_AGENT,
    seats_file="fl-city-council-seats.json",
    out_file="fl-city-wards.json",
    sources=SOURCES,
    undrawn=councils.SPEC.undrawn,
    card_claims=(
        "the map its city publishes",
    ),
    # Each more than 350 metres from every district edge on its map and inside
    # the Census's outline of the city; the district given is the one the
    # map's own layer answered when asked about the point on 2026-11-29.
    inside=(
        (-80.14518, 26.10181, "1224000-4", "a point in Fort Lauderdale"),
        (-80.19089, 26.00649, "1232000-6", "a point in Hollywood"),
        (-80.40875, 26.00774, "1255775-4", "a point in Pembroke Pines"),
        (-80.16087, 26.30813, "1216725-4", "a point in Deerfield Beach"),
        (-80.15810, 26.22710, "1258050-5", "a point in Pompano Beach"),
        (-80.33019, 26.08931, "1216475-4", "a point in Davie"),
        (-80.19967, 25.81232, "1245000-5", "a point in Miami"),
        (-80.26085, 25.92981, "1245060-4", "a point in Miami Gardens"),
        (-80.21233, 25.89270, "1249450-4", "a point in North Miami"),
        (-80.08987, 26.55886, "1207875-4", "a point in Boynton Beach"),
        (-80.05182, 26.60986, "1239081-4", "a point in Lake Worth Beach"),
        (-81.17654, 28.87872, "1217200-6", "a point in Deltona"),
        (-81.44545, 28.49208, "1253000-6", "a point in Orlando"),
        (-81.08139, 29.27064, "1253150-4", "a point in Ormond Beach"),
        (-81.04081, 29.20250, "1216525-6", "a point in Daytona Beach"),
        (-82.33853, 29.66309, "1225175-4", "a point in Gainesville"),
        (-81.79005, 26.58091, "1224125-6", "a point in Fort Myers"),
        (-80.40602, 27.38563, "1224300-2", "a point in Fort Pierce"),
        (-81.79787, 24.55155, "1236550-6", "a point in Key West"),
        (-81.81097, 28.82264, "1239875-5", "a point in Leesburg"),
        (-85.69741, 30.17807, "1254700-4", "a point in Panama City"),
        (-81.32567, 28.79175, "1263650-4", "a point in Sanford"),
        (-82.51354, 27.33383, "1264175-3", "a point in Sarasota"),
        (-81.52370, 28.61461, "1251075-4", "a point in Ocoee"),
        (-81.58464, 30.35554, "1235000-1", "a point in Jacksonville"),
    ),
    # The Census's internal point of each place (TIGERweb, read 2026-11-29).
    outside=(
        (-80.30287, 25.86994, "a point in Hialeah, which elects its council at large"),
        (-82.64564, 27.76361, "a point in St. Petersburg, whose districts the whole city elects in the general election"),
    ),
)

if __name__ == "__main__":
    cwm.main(SPEC, __doc__)
