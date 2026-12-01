#!/usr/bin/env python3
"""
Build al/data/app/al-city-wards.json: the council districts and wards of
fourteen of Alabama's cities of 25,000 or more, each read from a map its city
publishes.

    python3 al/scripts/build_al_city_wards.py            # fetch, check, write
    python3 al/scripts/build_al_city_wards.py --check    # offline
    python3 al/scripts/build_al_city_wards.py --watch    # has any map changed?

The work is scripts/city_ward_maps.py; this file says where each map is and
how to read it. WHICH cities are drawn is read from the seats file the council
roster is built from (al/data/source/al-city-council-seats.json): every city
with a seat its own district's voters elect, less the seven that
al/scripts/build_al_city_councils.py names in UNDRAWN with the reason.

THE MAPS, read on 2026-11-28, each from the city's own map server or its own
ArcGIS Online organisation:
  * Birmingham: CityCouncil/CouncilDistricts layer 0 on gisweb.birminghamal.gov,
    nine records with a DISTRICT.
  * Montgomery: SDE_City_Council layer 0 on gis.montgomeryal.gov, nine records
    labelled "District 1" to "District 9". (The city's web pages refuse this
    project's reader; its map server does not.)
  * Mobile: COUNCIL_DISTRICTS_ADOPTED_OCT23_PENDING_2025_ELECTION_view layer 0
    in the City of Mobile's organisation, seven records with a NAME2_DISTRICT:
    the districts adopted in October 2023 for the 2025 election.
  * Auburn: Civic/VotingWards layer 13 on the City of Auburn's own map server
    (ocean.auburnalabama.org), "the current Voting Wards layer", eight records
    with a WARD and the ward's council member, whose names match the city's
    Council Members page. It is the layer the city's Civic Info map reads
    (its Council Members page links that map with the Voting layers on).
  * Tuscaloosa: Tuscaloosa_Administrative_Areas layer 0 in the City of
    Tuscaloosa's organisation, seven records with a district_id.
  * Dothan: DistrictsCommissioners layer 0 ("Commission_District_Latest") in
    the City of Dothan's organisation, six records labelled "District 1" to
    "District 6", last edited on 1 December 2025. It is also where the
    commissioners' names are read (the city's website did not answer).
  * Madison: DV_VotingBaseMapPro1_MIL1 layer 12 on madmaps1.madisonal.gov,
    ten records over seven districts with a Designation.
  * Prattville: Prattville_City_Council_Districts_2025 layer 30 in the City of
    Prattville's organisation, eight records over seven districts labelled
    "D1" to "D7".
  * Alabaster: VotingWards_Current_VIEW layer 30 in the City of Alabaster's
    organisation, seven records labelled "Ward 1" to "Ward 7" (the wards of
    ordinance 24-199 of 24 June 2024).
  * Northport: NportCouncilDist2024 layer 0 in the City of Northport's
    organisation, five records with a DISTRICT.
  * Opelika: Opelika_Basemap_Future layer 22 on explore.opelika-al.gov, five
    records labelled "Ward 1" to "Ward 5".
  * Daphne: Council_Districts_Current_view layer 1 in the City of Daphne's
    organisation, eight records over seven districts labelled "District 1" to
    "District 7".
  * Bessemer: Voting_Districts2 layer 0 in the City of Bessemer's own
    organisation (Bessemer Interactive Maps, which the council page links as
    the City Interactive Maps), ten records over seven districts labelled
    "District 1" to "District 7", three of them in two parts ("District 4.1"
    and "District 4.2"); last edited 15 September 2025. Its Counciler field
    still gives surnames from before the 2025 election and is not read.
  * Homewood: New_Council_Wards layer 0 in the City of Homewood's
    organisation, four wards labelled "Ward 1" to "Ward 4" and a record for
    the mayor's citywide seat, which is left out.

IS EACH THE MAP IN FORCE. Measured 2026-11-28 against the Census Bureau's 2020
blocks (each populated block's internal point inside the Census outline of the
city), the spread between the most and least populous district: Birmingham
6.7%, Montgomery 8.6%, Mobile 7.3%, Auburn 13.0%, Tuscaloosa 10.1%, Dothan 7.3%, Madison
12.5%, Prattville 9.9%, Alabaster 8.5%, Northport 13.9%, Opelika 4.2%, Daphne
8.7%, Bessemer 8.6%, Homewood 5.6%. Each was drawn on the 2020 census.

EACH IS A MAP OF ITS CITY, measured the same day against the Census outline of
the place (share of the city covered, share of the map outside it): Birmingham
98.8% and 0.6%; Montgomery 99.9% and 0.9%; Mobile 99.4% and 0.1%; Auburn
99.4% and 1.1%; Tuscaloosa
99.6% and 4.4%; Dothan 99.3% and 0.6%; Madison 99.4% and 0.5%; Prattville
99.8% and 1.8%; Alabaster 99.7% and 3.1%; Northport 99.0% and 6.1%; Opelika
99.4% and 0.4%; Daphne 99.8% and 10.8% (land annexed since 2020, by the
outlines' shapes); Bessemer 99.4% and 1.8%; Homewood 99.6% and 1.3%. The floors and ceilings below are
five points from those shares.

PUBLISHING GAPS, recorded as evidence for the state-publishing ask (gap
al-municipal-officeholders): no state office publishes a map of any Alabama
city's council districts, and seven of the twenty-one cities whose districts
elect members publish none this project can read (UNDRAWN in
al/scripts/build_al_city_councils.py).
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts"))
sys.path.insert(0, HERE)

import build_al_city_councils as councils  # noqa: E402
import city_ward_maps as cwm  # noqa: E402

SOURCES = (
    cwm.Source("0107000",  # Birmingham: covers 98.8%, 0.6% outside
               "https://gisweb.birminghamal.gov/arcgis/rest/services/CityCouncil/CouncilDistricts/MapServer/0",
               "DISTRICT", r"([1-9])", records=9, covers=93.8, outside=5.6,
               drawn_from="the City of Birmingham's own map of its council districts"),
    cwm.Source("0151000",  # Montgomery: covers 99.9%, 0.9% outside
               "https://gis.montgomeryal.gov/server/rest/services/SDE_City_Council/MapServer/0",
               "District", r"District ([1-9])", records=9, covers=94.9, outside=5.9,
               drawn_from="the City of Montgomery's own map of its council districts"),
    cwm.Source("0150000",  # Mobile: covers 99.4%, 0.1% outside
               "https://services3.arcgis.com/AcvBA1fcgucsFQvO/arcgis/rest/services/"
               "COUNCIL_DISTRICTS_ADOPTED_OCT23_PENDING_2025_ELECTION_view/FeatureServer/0",
               "NAME2_DISTRICT", r"([1-7])", records=7, covers=94.4, outside=5.1,
               drawn_from="the City of Mobile's own map of its council districts"),
    cwm.Source("0103076",  # Auburn: covers 99.4%, 1.1% outside
               "https://ocean.auburnalabama.org/arcgis/rest/services/Civic/VotingWards/MapServer/13",
               "WARD", r"([1-8])", records=8, covers=94.4, outside=6.1,
               drawn_from="the City of Auburn's own map of its wards"),
    cwm.Source("0177256",  # Tuscaloosa: covers 99.6%, 4.4% outside
               "https://services1.arcgis.com/DADyRNMb7tdzKmmq/arcgis/rest/services/"
               "Tuscaloosa_Administrative_Areas/FeatureServer/0",
               "district_id", r"([1-7])", records=7, covers=94.6, outside=9.4,
               drawn_from="the City of Tuscaloosa's own map of its council districts"),
    cwm.Source("0121184",  # Dothan: covers 99.3%, 0.6% outside
               "https://services.arcgis.com/UXN4FGWBfn79LLPC/arcgis/rest/services/"
               "DistrictsCommissioners/FeatureServer/0",
               "RepNameD", r"District ([1-6])", records=6, covers=94.3, outside=5.6,
               drawn_from="the City of Dothan's own map of its commission districts"),
    cwm.Source("0145784",  # Madison: covers 99.4%, 0.5% outside
               "https://madmaps1.madisonal.gov/server/rest/services/DV_VotingBaseMapPro1_MIL1/MapServer/12",
               "Designation", r"([1-7])", records=10, parts=3, covers=94.4, outside=5.5,
               drawn_from="the City of Madison's own map of its council districts"),
    cwm.Source("0162328",  # Prattville: covers 99.8%, 1.8% outside
               "https://services1.arcgis.com/fWUhmUATXl9W5CJW/arcgis/rest/services/"
               "Prattville_City_Council_Districts_2025/FeatureServer/30",
               "District", r"D([1-7])", records=8, parts=1, covers=94.8, outside=6.8,
               drawn_from="the City of Prattville's own map of its council districts"),
    cwm.Source("0100820",  # Alabaster: covers 99.7%, 3.1% outside
               "https://services5.arcgis.com/Z1v85DZS9DpIp2Y6/arcgis/rest/services/"
               "VotingWards_Current_VIEW/FeatureServer/30",
               "Ward", r"Ward ([1-7])", records=7, covers=94.7, outside=8.1,
               drawn_from="the City of Alabaster's own map of its wards"),
    cwm.Source("0155200",  # Northport: covers 99.0%, 6.1% outside
               "https://services2.arcgis.com/3u10F1chkeawsUZY/arcgis/rest/services/"
               "NportCouncilDist2024/FeatureServer/0",
               "DISTRICT", r"([1-5])", records=5, covers=94.0, outside=11.1,
               drawn_from="the City of Northport's own map of its council districts"),
    cwm.Source("0157048",  # Opelika: covers 99.4%, 0.4% outside
               "https://explore.opelika-al.gov/server/rest/services/Opelika_Basemap_Future/MapServer/22",
               "WARD", r"Ward ([1-5])", records=5, covers=94.4, outside=5.4,
               drawn_from="the City of Opelika's own map of its wards"),
    cwm.Source("0119648",  # Daphne: covers 99.8%, 10.8% outside
               "https://services7.arcgis.com/7c7D9V3dsU3qPDB8/arcgis/rest/services/"
               "Council_Districts_Current_view/FeatureServer/1",
               "Dist_Name", r"District ([1-7])", records=8, parts=1, covers=94.8, outside=15.8,
               drawn_from="the City of Daphne's own map of its council districts"),
    cwm.Source("0105980",  # Bessemer: covers 99.4%, 1.8% outside
               "https://services3.arcgis.com/SDcIl6cLonwsLfu4/arcgis/rest/services/"
               "Voting_Districts2/FeatureServer/0",
               "DistNum", r"District ([1-7])(?:\.[12])?", records=10, parts=3, covers=94.4, outside=6.8,
               drawn_from="the City of Bessemer's own map of its council districts"),
    cwm.Source("0135800",  # Homewood: covers 99.6%, 1.3% outside
               "https://services8.arcgis.com/aC6pR154SayQRkkS/arcgis/rest/services/"
               "New_Council_Wards/FeatureServer/0",
               "WardNum", r"Ward ([1-4])", records=4, covers=94.6, outside=6.3,
               where="WardNum LIKE 'Ward%'",
               drawn_from="the City of Homewood's own map of its wards"),
)

SPEC = cwm.Spec(
    tag="al",
    label="build_al_city_wards",
    user_agent="districtry/1.0 (+https://districtry.com/al/)",
    seats_file="al-city-council-seats.json",
    out_file="al-city-wards.json",
    sources=SOURCES,
    undrawn=councils.SPEC.undrawn,
    card_claims=(
        "the map its city publishes",
    ),
    # Each more than 300 metres from every district edge on its map and inside
    # the Census's outline of the city; the district given is the one the
    # map's own layer answered when asked about the point on 2026-11-28.
    inside=(
        (-86.85493, 33.54458, "0107000-9", "a point in Birmingham"),
        (-86.17835, 32.36038, "0151000-9", "a point in Montgomery"),
        (-88.19337, 30.72558, "0150000-7", "a point in Mobile"),
        (-85.52333, 32.61764, "0103076-8", "a point in Auburn"),
        (-87.53587, 33.17325, "0177256-7", "a point in Tuscaloosa"),
        (-85.44787, 31.25683, "0121184-6", "a point in Dothan"),
        (-86.75802, 34.73637, "0145784-7", "a point in Madison"),
        (-86.45354, 32.45190, "0162328-7", "a point in Prattville"),
        (-86.84219, 33.19503, "0100820-7", "a point in Alabaster"),
        (-87.64676, 33.24226, "0155200-5", "a point in Northport"),
        (-85.27658, 32.72740, "0157048-5", "a point in Opelika"),
        (-87.86831, 30.66292, "0119648-7", "a point in Daphne"),
        (-86.78006, 33.47017, "0135800-4", "a point in Homewood"),
        (-86.94697, 33.39804, "0105980-7", "a point in Bessemer"),
    ),
    # The Census's internal point of each place (TIGERweb, read 2026-11-28).
    outside=(
        (-86.80942, 33.37513, "a point in Hoover, which elects its council at large"),
        (-86.64194, 33.64657, "a point in Grayson Valley, which no city governs"),
    ),
)

if __name__ == "__main__":
    cwm.main(SPEC, __doc__)
