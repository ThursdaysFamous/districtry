#!/usr/bin/env python3
"""
Build co/data/app/co-city-wards.json: the council wards and districts of
nineteen of Colorado's cities and towns of 25,000 or more, each read from a
map the city or town publishes.

    python3 co/scripts/build_co_city_wards.py            # fetch, check, write
    python3 co/scripts/build_co_city_wards.py --check    # offline
    python3 co/scripts/build_co_city_wards.py --watch    # has any map changed?

The work is scripts/city_ward_maps.py; this file says where each map is and
how to read it. WHICH cities are drawn is read from the seats file the council
roster is built from (co/data/source/co-city-council-seats.json): every city
with a seat its own ward's voters elect, less the four that
co/scripts/build_co_city_councils.py names in UNDRAWN with the reason.

THE MAPS, read on 2026-11-28:
  * Denver: ODC_ADMN_COUNCILDIST_A layer 3 in the City and County of Denver's
    organisation, eleven records with a DIST_NUM and a twelfth, the at-large
    seat with no district, which `where` leaves out; last edited 29 June 2026.
  * Colorado Springs: CityCouncilDistricts2023 layer 0 in the city's
    organisation, six records with a DISTRICT. Its member names are those of
    2023 and are not read. The city's Council District Viewer layers, edited
    in 2026, still draw the 2012 plan (their description says so; 18.4% apart
    on the 2020 census) and are not used.
  * Aurora: OpenData layer 22 on the city's own map server (ags.auroragov.org),
    six records with a WARDNUM and each ward's member, whose names match the
    council page.
  * Fort Collins: DistrictPrecinct layer 0 in the city's organisation, 67
    precincts each carrying its council district, merged into six districts
    (`dissolve`); last edited 23 November 2026.
  * Lakewood: Wards_Update layer 0 in the city's organisation, five records
    with a WARD.
  * Thornton: PoliticalDistricts layer 0 on the city's own map server
    (maps.thorntonco.gov), four records with a WARD; the council page's "Find
    Your Ward" map draws it.
  * Arvada: Council_Districts layer 1 in the city's organisation, four records
    labelled "District 1" to "District 4" with each district's member, whose
    names match the council page; last edited 18 October 2026.
  * Pueblo: Precincts_by_Council_District layer 2 (Precincts_w_Dist_2022to2026)
    in the city's organisation, 110 precincts each carrying its council
    district and the district's member, merged into four districts; last
    edited 5 January 2026. The city's CouncilDistricts2020 layer (2021) names
    members of 2021 and is not used. The precincts are merged without the
    1 cm closing (dissolve_close=False): with it, wards 1 and 2 were drawn
    over one another in thin strips after simplifying (measured 2026-11-28).
  * Greeley: VotingInfo layer 1 on the city's own map server
    (gis.greeleygov.com), read through its FeatureServer because the
    MapServer returns no geometry: four records with a WARD in Roman numerals
    and three empty ones, which `where` leaves out. The City Clerk's
    elections page links the city's Precinct & Ward Finder, whose map draws
    this service.
  * Centennial: Council_Council_Districts layer 0 on the city's own map server
    (maps.centennialco.gov), four records with a DISTRICTID and each
    district's two members; the city's City Council Districts map page draws
    it.
  * Longmont: CityMapOverlays layer 3 on the city's own map server
    (maps.ci.longmont.co.us), three records labelled "Ward 1" to "Ward 3" and
    four for the mayor and the at-large members, which `where` leaves out.
  * Loveland: CityCouncilWards layer 0 on the city's own map server
    (mapserv.cityofloveland.org), four records labelled "Ward 1" to "Ward 4"
    with each ward's two members, whose names match the council page.
  * Broomfield: DistrictCouncilWards layer 0 in the City and County of
    Broomfield's organisation, five records labelled "WARD-1" to "WARD-5";
    each ward's own update date is June 2023.
  * Castle Rock: ElectionDistrictsCache layer 0 on the town's own map server
    (maps.crgov.com), six districts with a DIST_ID, one of them in two
    records, and areas labelled "Under Review" with no district, which `where`
    leaves out. The town's Election Districts page: "The Election Commission
    approved the 2021 Election District Map", with each newly annexed
    property's district set by the commission until 2027.
  * Littleton: City_Council_District layer 60 in the city's organisation,
    four records with a DISTRICTID and two for the at-large members, which
    `where` leaves out; last edited 24 January 2026.
  * Brighton: Ward_Districts layer 0 on the city's own map server
    (maps.brightonco.gov), four records with a Ward_Dist, approved in 2022.
  * Wheat Ridge: CouncilDistricts layer 0 in the city's organisation, four
    records with a DistrictNumber.
  * Erie: OpenData layer 20 ("Home Rule Districts") on the town's own map
    server (eags.erieco.gov), three records labelled "District 1" to "District
    3". The records keep the folder name of the plan they were drawn as
    ("Home Rule Districting/Proposed Plan #2"); the town's Election Districts
    page links its Council Districts map, which draws this layer, and each
    record's population (10,877, 9,943 and 9,822) is within 6% of what the
    2020 census gives the same ground inside the town.
  * Fountain: Council_Wards layer 0 in the city's organisation, three records
    with a Ward and each ward's member, whose names match the council page;
    last edited 28 March 2025.

IS EACH THE MAP IN FORCE. Measured 2026-11-28 against the Census Bureau's 2020
blocks (each populated block's internal point inside the Census outline of the
city), the spread between the most and least populous ward: Denver 8.3%,
Colorado Springs 1.9%, Aurora 16.4%, Fort Collins 8.3%, Lakewood 6.7%,
Thornton 5.8%, Arvada 4.6%, Pueblo 3.1%, Greeley 42.3%, Centennial 12.5%,
Longmont 7.3%, Loveland 12.2%, Broomfield 26.9%, Castle Rock 13.1%, Littleton
7.4%, Brighton 3.7%, Wheat Ridge 3.0%, Erie 14.5%, Fountain 39.9%. Seven are
above 10%. Castle Rock's town charter allows 15% at each evaluation, measured
in electors. Greeley's is the map the City Clerk's ward finder draws for the
November 2026 election. Fountain's matches El Paso County's count of the
November 2025 election: Wards 1 and 3 hold 8,602 and 8,607 people on the map
and had 5,331 and 5,371 registered voters, and the rest of the city's 18,496
voters, 7,794, are Ward 2's, 1.46 times Ward 1's, as its 12,560 people are.
Aurora's, Broomfield's, Centennial's and Loveland's are the maps each city
publishes as current, with its present members where the map names any, and
no newer one was found; the spread is recorded here, not corrected.

EACH IS A MAP OF ITS CITY, measured the same day against the Census outline of
the place (share of the city covered, share of the map outside it): Denver
99.9% and 0.1%; Colorado Springs 97.5% and 0.1%; Aurora 99.9% and 0.4%; Fort
Collins 99.8% and 0.6%; Lakewood 99.7% and 0.3%; Thornton 99.6% and 0.9%;
Arvada 99.7% and 2.5%; Pueblo 99.6% and 0.3%; Greeley 99.3% and 0.0%;
Centennial 99.6% and 0.5%; Longmont 99.6% and 0.5%; Loveland 99.6% and 0.7%;
Broomfield 99.8% and 0.2%; Castle Rock 99.8% and 0.4%; Littleton 99.8% and
0.3%; Brighton 99.6% and 1.1%; Wheat Ridge 99.8% and 0.5%; Erie 99.4% and
5.3%; Fountain 95.8% and 4.3%. Colorado Springs's 2023 map covers less of the
2020 outline's successor because the city has annexed land since. The floors
and ceilings below are five points from those shares.

PUBLISHING GAPS, recorded as evidence for the state-publishing ask (gap
co-municipal-officeholders): no state office publishes a map of any Colorado
city's wards, and four of the twenty-three cities whose wards elect members
publish none this project can read (UNDRAWN in
co/scripts/build_co_city_councils.py).
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts"))
sys.path.insert(0, HERE)

import build_co_city_councils as councils  # noqa: E402
import city_ward_maps as cwm  # noqa: E402

ROMAN = {"I": "1", "II": "2", "III": "3", "IV": "4"}

SOURCES = (
    cwm.Source("0820000",  # Denver: covers 99.9%, 0.1% outside
               "https://services1.arcgis.com/zdB7qR0BtYrg0Xpl/arcgis/rest/services/ODC_ADMN_COUNCILDIST_A/FeatureServer/3",
               "DIST_NUM", r"([0-9]{1,2})", records=11, covers=94.9, outside=5.1,
               where="DIST_NUM IS NOT NULL",
               drawn_from="the City and County of Denver's own map of its council districts"),
    cwm.Source("0816000",  # Colorado Springs: covers 97.5%, 0.1% outside
               "https://services1.arcgis.com/V0JDguEsaeBdf94U/arcgis/rest/services/CityCouncilDistricts2023/FeatureServer/0",
               "DISTRICT", r"([1-6])", records=6, covers=92.5, outside=5.1,
               drawn_from="the City of Colorado Springs's own map of its 2023 council districts"),
    cwm.Source("0804000",  # Aurora: covers 99.9%, 0.4% outside
               "https://ags.auroragov.org/aurora/rest/services/OpenData/MapServer/22",
               "WARDNUM", r"([1-6])", records=6, covers=94.9, outside=5.4,
               drawn_from="the City of Aurora's own map of its council wards"),
    cwm.Source("0827425",  # Fort Collins: covers 99.8%, 0.6% outside; 67 precincts for 6 districts
               "https://services1.arcgis.com/dLpFH5mwVvxSN4OE/arcgis/rest/services/DistrictPrecinct/FeatureServer/0",
               "DIST", r"([1-6])", records=67, parts=61, dissolve=True, covers=94.8, outside=5.6,
               drawn_from="the City of Fort Collins's own map of its council districts"),
    cwm.Source("0843000",  # Lakewood: covers 99.7%, 0.3% outside
               "https://services.arcgis.com/PFikmPaTMlt2KX1O/arcgis/rest/services/Wards_Update/FeatureServer/0",
               "WARD", r"([1-5])", records=5, covers=94.7, outside=5.3,
               drawn_from="the City of Lakewood's own map of its wards"),
    cwm.Source("0877290",  # Thornton: covers 99.6%, 0.9% outside
               "https://maps.thorntonco.gov/citydevweb/rest/services/PoliticalDistricts/MapServer/0",
               "WARD", r"([1-4])", records=4, covers=94.6, outside=5.9,
               where="WARD IS NOT NULL",
               drawn_from="the City of Thornton's own map of its wards"),
    cwm.Source("0803455",  # Arvada: covers 99.7%, 2.5% outside
               "https://services1.arcgis.com/eQyVgDz2cjhzbzN7/arcgis/rest/services/Council_Districts/FeatureServer/1",
               "DISTRICT", r"District ([1-4])", records=4, covers=94.7, outside=7.5,
               drawn_from="the City of Arvada's own map of its council districts"),
    cwm.Source("0862000",  # Pueblo: covers 99.6%, 0.3% outside; 110 precincts for 4 districts
               "https://services1.arcgis.com/IL17xsvNU5Bmw3RY/arcgis/rest/services/Precincts_by_Council_District/FeatureServer/2",
               "D_CounDist", r"([1-4])", records=110, parts=106, dissolve=True, dissolve_close=False, covers=94.6, outside=5.3,
               drawn_from="the City of Pueblo's own map of its council districts"),
    cwm.Source("0832155",  # Greeley: covers 99.3%, 0.0% outside
               "https://gis.greeleygov.com/arcgis_svr/rest/services/Data_Services/VotingInfo/FeatureServer/1",
               "WARD", r"(I|II|III|IV)", records=4, covers=94.3, outside=5.0, rename=ROMAN,
               where="WARD IN ('I','II','III','IV')",
               drawn_from="the City of Greeley's own map of its voting wards"),
    cwm.Source("0812815",  # Centennial: covers 99.6%, 0.5% outside
               "https://maps.centennialco.gov/arcgis/rest/services/Council_Council_Districts/FeatureServer/0",
               "DISTRICTID", r"([1-4])", records=4, covers=94.6, outside=5.5,
               drawn_from="the City of Centennial's own map of its council districts"),
    cwm.Source("0845970",  # Longmont: covers 99.6%, 0.5% outside
               "https://maps.ci.longmont.co.us/arcgis_public/rest/services/Longmont/CityMapOverlays/MapServer/3",
               "Ward", r"Ward ([1-3])", records=3, covers=94.6, outside=5.5,
               where="Ward LIKE 'Ward %'",
               drawn_from="the City of Longmont's own map of its wards"),
    cwm.Source("0846465",  # Loveland: covers 99.6%, 0.7% outside
               "https://mapserv.cityofloveland.org/arcgis/rest/services/layers/CityCouncilWards/FeatureServer/0",
               "NAME", r"Ward ([1-4])", records=4, covers=94.6, outside=5.7,
               drawn_from="the City of Loveland's own map of its council wards"),
    cwm.Source("0809280",  # Broomfield: covers 99.8%, 0.2% outside
               "https://services1.arcgis.com/vXSRPZbyyOmH9pek/arcgis/rest/services/DistrictCouncilWards/FeatureServer/0",
               "WARD", r"WARD-([1-5])", records=5, covers=94.8, outside=5.2,
               drawn_from="the City and County of Broomfield's own map of its council wards"),
    cwm.Source("0812415",  # Castle Rock: covers 99.8%, 0.4% outside
               "https://maps.crgov.com/web/rest/services/Accessibility/ElectionDistrictsCache/MapServer/0",
               "DIST_ID", r"([1-6])", records=7, parts=1, covers=94.8, outside=5.4,
               where="DIST_ID IS NOT NULL",
               drawn_from="the Town of Castle Rock's own map of its 2021 election districts"),
    cwm.Source("0845255",  # Littleton: covers 99.8%, 0.3% outside
               "https://services6.arcgis.com/lJUBf9F1fZJRB4zT/arcgis/rest/services/City_Council_District/FeatureServer/60",
               "DISTRICTID", r"([1-4])", records=4, covers=94.8, outside=5.3,
               where="DISTRICTID <> 'At Large'",
               drawn_from="the City of Littleton's own map of its council districts"),
    cwm.Source("0808675",  # Brighton: covers 99.6%, 1.1% outside
               "https://maps.brightonco.gov/public/rest/services/CoreLayers/Ward_Districts/MapServer/0",
               "Ward_Dist", r"([1-4])", records=4, covers=94.6, outside=6.1,
               drawn_from="the City of Brighton's own map of its wards"),
    cwm.Source("0884440",  # Wheat Ridge: covers 99.8%, 0.5% outside
               "https://services1.arcgis.com/aZEZgA7GEh819dvL/arcgis/rest/services/CouncilDistricts/FeatureServer/0",
               "DistrictNumber", r"([1-4])", records=4, covers=94.8, outside=5.5,
               drawn_from="the City of Wheat Ridge's own map of its council districts"),
    cwm.Source("0824950",  # Erie: covers 99.4%, 5.3% outside
               "https://eags.erieco.gov/arcgis/rest/services/OpenData/MapServer/20",
               "Name", r"District ([1-3])", records=3, covers=94.4, outside=10.3,
               drawn_from="the Town of Erie's own map of its council districts"),
    cwm.Source("0827865",  # Fountain: covers 95.8%, 4.3% outside
               "https://services.arcgis.com/5gc69Jsswzt1M6r4/arcgis/rest/services/Council_Wards/FeatureServer/0",
               "Ward", r"([1-3])", records=3, covers=90.8, outside=9.3,
               drawn_from="the City of Fountain's own map of its council wards"),
)

SPEC = cwm.Spec(
    tag="co",
    label="build_co_city_wards",
    user_agent="districtry/1.0 (+https://districtry.com/co/)",
    seats_file="co-city-council-seats.json",
    out_file="co-city-wards.json",
    sources=SOURCES,
    undrawn=councils.SPEC.undrawn,
    card_claims=(
        "the map its city publishes",
    ),
    # Each more than 400 metres from every ward edge on its map and inside
    # the Census's outline of the city; the ward given is the one the map's
    # own layer answered when asked about the point on 2026-11-28.
    inside=(
        (-104.69094, 39.84165, "0820000-11", "a point in Denver"),
        (-104.65459, 38.89498, "0816000-6", "a point in Colorado Springs"),
        (-104.68433, 39.60201, "0804000-6", "a point in Aurora"),
        (-105.09110, 40.59029, "0827425-6", "a point in Fort Collins"),
        (-105.14985, 39.65280, "0843000-5", "a point in Lakewood"),
        (-104.96407, 39.93483, "0877290-4", "a point in Thornton"),
        (-105.21073, 39.83293, "0803455-4", "a point in Arvada"),
        (-104.63695, 38.22325, "0862000-4", "a point in Pueblo"),
        (-104.76863, 40.42704, "0832155-4", "a point in Greeley"),
        (-104.79168, 39.61372, "0812815-4", "a point in Centennial"),
        (-105.12878, 40.18542, "0845970-3", "a point in Longmont"),
        (-105.01344, 40.43589, "0846465-4", "a point in Loveland"),
        (-104.97558, 40.00954, "0809280-5", "a point in Broomfield"),
        (-104.89786, 39.32689, "0812415-6", "a point in Castle Rock"),
        (-105.02900, 39.58200, "0845255-4", "a point in Littleton"),
        (-104.77834, 39.96725, "0808675-4", "a point in Brighton"),
        (-105.11710, 39.78047, "0884440-4", "a point in Wheat Ridge"),
        (-105.03198, 40.02232, "0824950-3", "a point in Erie"),
        (-104.64244, 38.71854, "0827865-3", "a point in Fountain"),
    ),
    # The Census's internal point of each place (TIGERweb, read 2026-11-28).
    outside=(
        (-105.06151, 39.88012, "a point in Westminster, which elects its council at large"),
        (-105.25125, 40.02443, "a point in Boulder, which elects its council at large"),
    ),
)

if __name__ == "__main__":
    cwm.main(SPEC, __doc__)
