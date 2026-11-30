#!/usr/bin/env python3
"""
Build md/data/app/md-city-wards.json: the council districts of Baltimore
(fourteen), Bowie (four), College Park (four) and Salisbury (five) and the
wards of Annapolis (eight) and Laurel (two), each read from a map its city
publishes.

    python3 md/scripts/build_md_city_wards.py            # fetch, check, write
    python3 md/scripts/build_md_city_wards.py --check    # offline
    python3 md/scripts/build_md_city_wards.py --watch    # has any map changed?

The work is scripts/city_ward_maps.py; this file says where each map is and
how to read it. WHICH cities are drawn is read from the seats file the council
roster is built from (md/data/source/md-city-council-seats.json): every city
with a seat its own district's or ward's voters elect. Frederick elects five
members by district and is not drawn; the council builder's `undrawn` says
why. Gaithersburg, Rockville and Hagerstown elect every member at large.

THE MAPS, read on 2026-11-28:
  * Baltimore: "Baltimore City Council District", layer 80 of
    Baltimore_City_Council_District on ArcGIS Online, in the City of
    Baltimore's own organisation (the layer of the city's council district
    lookup), fourteen records with an AREA_NAME; last rewritten
    9 September 2025.
  * Annapolis: layer 11 of COAWards in the City of Annapolis' own ArcGIS
    Online organisation (AnnapolisGIS), eight records with a Ward; last
    rewritten 15 January 2026. The city's "Wards 2026" lookup reads another
    layer, City_of_Annapolis_Wards_2025_TEMP, which gave every point the same
    ward when both were measured.
  * Bowie: layer 1 of City_Elections/City_Elections on the City of Bowie's own
    map server, four records with a DISTRICT_NUMBER.
  * College Park: layer 0 of CP_Districts in the City of College Park's own
    ArcGIS Online organisation, four records with a District; last rewritten
    28 April 2022.
  * Laurel: layer 13 of Wards in the City of Laurel's own ArcGIS Online
    organisation, two records with a WARD; its description says the
    boundaries are those in force since November 2012.
  * Salisbury: layer 4 of City_Council_Districts in the City of Salisbury's
    own ArcGIS Online organisation, five records with a district ("DIST3");
    last rewritten 21 November 2026. Its records also carry a number for each
    member, and three of those differ from the numbers the City Council page
    prints; the card prints the council page's.

IS EACH THE MAP IN FORCE. Measured 2026-11-28 against the Census Bureau's
2020 blocks (each populated block's internal point inside the Census outline
of the city): Baltimore's districts hold 41,348 to 43,344 people, 4.8% apart;
Annapolis' wards 4,900 to 5,268, 7.2%; Salisbury's districts 6,513 to 6,667,
2.3%: each is what a map drawn on the 2020 census looks like. Three are not:
  * Bowie's hold 13,880 to 15,931, 14.1% apart. It is the map on the city's
    own map server under City_Elections, and the card says whose map it is.
  * College Park's hold 7,345 to 11,038, 42.5% apart, and that is what its
    charter asks for: section C2-2 makes the measure of a district's size the
    sum of its census population and the residents who voted in the last
    state or city election, so a district of students who seldom vote holds
    more people. The layer was last rewritten in April 2022, after the 2020
    census, and the card says whose map it is.
  * Laurel's two wards hold 13,470 and 16,590, 20.8% apart. The layer's own
    description says its lines are those in force since November 2012, and
    the card says whose map it is.

EACH IS A MAP OF ITS CITY, measured the same day against the Census outline
of the place: Annapolis', Bowie's, College Park's, Laurel's and Salisbury's
each cover 98.7% or more of their city, and Annapolis' has 4.3% of its area
outside the outline (land annexed since 2020, by its shape), each other 0.7%
or less. Baltimore's covers 88.5%: the Census outline of the city takes in
28.8 km2 of water (its AREAWATER, 12.1% of the outline), the harbour and the
Patapsco, and the council map draws the land; none of it lies outside. The
maps leave 50 people in no district in Baltimore, 17 in Bowie and 12 in
Laurel; the others none. The floors and ceilings below are five points from
those shares.

PUBLISHING GAPS, recorded as evidence for the state-publishing ask (gap
md-municipal-officeholders): no state office publishes a map of any Maryland
city's council districts or wards, and Frederick's own map draws no
districts.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts"))
sys.path.insert(0, HERE)

import build_md_city_councils as councils  # noqa: E402
import city_ward_maps as cwm  # noqa: E402

SOURCES = (
    cwm.Source("2404000",  # Baltimore: covers 88.5% (the outline holds 12.1% water), 0.0% outside
               "https://services1.arcgis.com/UWYHeuuJISiGmgXx/arcgis/rest/services/"
               "Baltimore_City_Council_District/FeatureServer/80",
               "AREA_NAME", r"([0-9]{1,2})", records=14, covers=83.5, outside=5.0,
               drawn_from="the City of Baltimore's own map of its council districts"),
    cwm.Source("2401600",  # Annapolis: covers 99.3%, 4.3% outside
               "https://services.arcgis.com/7ww0md22RA7aTw3W/arcgis/rest/services/COAWards/FeatureServer/11",
               "Ward", r"([1-8])", records=8, covers=94.3, outside=9.3,
               drawn_from="the City of Annapolis' own map of its wards"),
    cwm.Source("2408775",  # Bowie: covers 99.2%, 0.3% outside
               "https://gis.cityofbowie.org/arcgis/rest/services/City_Elections/City_Elections/MapServer/1",
               "DISTRICT_NUMBER", r"([1-4])", records=4, covers=94.2, outside=5.3,
               drawn_from="the City of Bowie's own map of its council districts"),
    cwm.Source("2418750",  # College Park: covers 99.8%, 0.2% outside
               "https://services7.arcgis.com/QbUU1hrC1rQBrOiZ/arcgis/rest/services/CP_Districts/FeatureServer/0",
               "District", r"([1-4])", records=4, covers=94.8, outside=5.2,
               drawn_from="the City of College Park's own map of its council districts"),
    cwm.Source("2445900",  # Laurel: covers 98.7%, 0.1% outside
               "https://services1.arcgis.com/AwDuFhONE9qxjJjX/arcgis/rest/services/Wards/FeatureServer/13",
               "WARD", r"([12])", records=2, covers=93.7, outside=5.1,
               drawn_from="the City of Laurel's own map of its wards"),
    cwm.Source("2469925",  # Salisbury: covers 99.2%, 0.7% outside
               "https://services6.arcgis.com/Hx8jJ6McXQ0jnqLk/arcgis/rest/services/"
               "City_Council_Districts/FeatureServer/4",
               "district", r"DIST([1-5])", records=5, covers=94.2, outside=5.7,
               drawn_from="the City of Salisbury's own map of its council districts"),
)

SPEC = cwm.Spec(
    tag="md",
    label="build_md_city_wards",
    user_agent="districtry/1.0 (+https://districtry.com/md/)",
    seats_file="md-city-council-seats.json",
    out_file="md-city-wards.json",
    sources=SOURCES,
    undrawn=councils.SPEC.undrawn,
    card_claims=(
        "the map its city publishes",
    ),
    # Each more than 300 metres from every district edge on its map and inside
    # the Census's outline of the city; the district given is the one the
    # map's own layer answered when asked about the point on 2026-11-28.
    inside=(
        (-76.61622, 39.28396, "2404000-11", "a point in Baltimore"),
        (-76.49158, 38.97609, "2401600-1", "a point in Annapolis"),
        (-76.73822, 38.96949, "2408775-2", "a point in Bowie"),
        (-76.92576, 38.97948, "2418750-3", "a point in College Park"),
        (-76.84442, 39.09684, "2445900-1", "a point in Laurel"),
        (-75.58370, 38.37910, "2469925-2", "a point in Salisbury"),
    ),
    # The Census's internal point of each place (TIGERweb, read 2026-11-28).
    outside=(
        (-77.41169, 39.43853, "a point in Frederick, whose districts are not drawn"),
        (-77.19513, 39.14860, "a point in Gaithersburg, which elects its council at large"),
        (-76.85905, 39.20115, "a point in Columbia, which no city governs"),
    ),
)

if __name__ == "__main__":
    cwm.main(SPEC, __doc__)
