#!/usr/bin/env python3
"""
Build mo/data/app/mo-city-wards.json: the council wards and districts of
nineteen of Missouri's cities of 25,000 or more, each read from a map its city
or its county's election board publishes.

    python3 mo/scripts/build_mo_city_wards.py            # fetch, check, write
    python3 mo/scripts/build_mo_city_wards.py --check    # offline
    python3 mo/scripts/build_mo_city_wards.py --watch    # has any map changed?

The work is scripts/city_ward_maps.py; this file says where each map is and
how to read it. WHICH cities are drawn is read from the seats file the council
roster is built from (mo/data/source/mo-city-council-seats.json): every city
with a seat its own ward's voters elect, less the five that
mo/scripts/build_mo_city_councils.py names in UNDRAWN with the reason.

THE MAPS, read on 2026-11-28:
  * Kansas City: Data_Layers/Council_Districts layer 0 on the city's own map
    server (maps2.kcmo.org), six records with a DISTRICT and the names of each
    district's two members, which match the city's council page.
  * St. Louis: Census_2020___2021_Wards_v2 layer 0 in the City of St. Louis's
    organisation (Census 2020 - 2021 Wards), fourteen records with a Ward.
  * Springfield: City_Council_Zones layer 3 in the City of Springfield's
    organisation, four records with a ZONE_NUM and each zone's member, whose
    names match the city's council page.
  * Columbia: View_Services/Wards layer 0 on the city's own map server
    (gis.gocolumbiamo.com), six records whose Ward is written out ("First" to
    "Sixth"), each carrying ordinance 24957 of 21 March 2022 and the ward's
    member, whose names match the city's council page.
  * Independence: Cadastral/City_Council_Districts layer 0 on the city's own
    map server (gisportal.indepmo.org), four records with a DISTRICTID. It is
    also where District 1 is read as vacant.
  * Lee's Summit: City_Officials layer 2 on the city's own map server
    (maps.cityofls.net), four records with a DISTRICT and each district's two
    members, whose names match the city's council page.
  * St. Joseph: City_Council_Map_WFL1 layer 1 in Buchanan County GIS's
    organisation, four records with a DISTRICTID and each district's member,
    whose names match the city's council page; last edited 2 December 2025.
  * St. Charles: Wards_2022 layer 0 ("Wards Authoritative") in the City of
    St. Charles's organisation, ten records with a WardNum and an eleventh, a
    Community Development Block Grant area with no ward, which `where` leaves
    out; last edited 19 November 2026.
  * Wentzville: City_Wards_March_2026 layer 31 in the City of Wentzville's
    organisation, three records labelled "Ward 1" to "Ward 3", whose aldermen
    match the city's page.
  * Cape Girardeau: Boundaries_Dataset layer 40 (Ward Council Members) in the
    City of Cape Girardeau's organisation, six records with a WARD. Its
    member names are a year old (Ward 1's has changed) and are not read, and
    nor is its address field.
  * Liberty: CityWards layer 0 in the City of Liberty's organisation, four
    records labelled "Ward 1" to "Ward 4" with each ward's two members, whose
    names match the city's council page. The Clay County Board of Election
    Commissioners' City Council layer draws the same four wards (2020
    population within 60 people in every ward).
  * Raytown: Zoning_Wards_WFL1 layer 0 in the City of Raytown's organisation
    (owner edwardp@raytown.mo.us), five records with a Wards and a sixth
    (OBJECTID 1, Ward 4) with no geometry, which `where` leaves out.
  * Ballwin, Chesterfield, Florissant, Hazelwood, Maryland Heights, University
    City and Wildwood: Municipality_Wards_Jan2026 layer 0 in the St. Louis
    County Election Board's organisation, which the board uses to run the
    county's elections, one record per ward labelled "City of <city> Ward N"
    and selected by `where` on the city's name.

IS EACH THE MAP IN FORCE. Measured 2026-11-28 against the Census Bureau's 2020
blocks (each populated block's internal point inside the Census outline of the
city), the spread between the most and least populous ward: Kansas City 4.2%,
St. Louis 9.8%, Springfield 6.2%, Columbia 5.6%, Independence 0.2%, Lee's
Summit 8.0%, St. Joseph 16.2%, St. Charles 17.6%, Wentzville 2.0%, Cape
Girardeau 2.9%, Liberty 18.8%, Raytown 4.0%, Ballwin 2.5%, Chesterfield 2.2%,
Florissant 6.1%, Hazelwood 9.9%, Maryland Heights 18.4%, University City 3.1%,
Wildwood 5.1%. Four are above 10%. Liberty's and Maryland Heights's are the
wards their county's election board draws; St. Joseph's layer gives each
district a population that sums to about the 2010 count and names the
members elected since; St. Charles's is the city's own "Wards Authoritative"
layer, edited this month. Each is the map the city or the board publishes as
current, and no newer one was found; the spread is recorded here, not
corrected.

EACH IS A MAP OF ITS CITY, measured the same day against the Census outline of
the place (share of the city covered, share of the map outside it): Kansas
City 99.8% and 0.2%; St. Louis 100.0% and 0.1%; Springfield 99.6% and 0.2%;
Columbia 99.8% and 0.3%; Independence 99.8% and 0.0%; Lee's Summit 99.9% and
0.1%; St. Joseph 99.6% and 0.1%; St. Charles 99.3% and 4.4%; Wentzville
98.6% and 5.1%; Cape Girardeau 99.2% and 4.0%; Liberty 99.5% and 1.3%;
Raytown 99.6% and 0.3%; Ballwin 99.5% and 1.3%; Chesterfield 99.9% and 0.1%;
Florissant 99.8% and 0.2%; Hazelwood 99.7% and 1.1%; Maryland Heights 99.5%
and 0.1%; University City 99.8% and 0.2%; Wildwood 99.8% and 0.1%. The floors
and ceilings below are five points from those shares.

PUBLISHING GAPS, recorded as evidence for the state-publishing ask (gap
mo-municipal-officeholders): no state office publishes a map of any Missouri
city's wards; the St. Louis County Election Board publishes its
municipalities' wards in one layer, and five of the twenty-four cities whose
wards elect members publish none this project can read (UNDRAWN in
mo/scripts/build_mo_city_councils.py).
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts"))
sys.path.insert(0, HERE)

import build_mo_city_councils as councils  # noqa: E402
import city_ward_maps as cwm  # noqa: E402

STL_COUNTY = ("https://services6.arcgis.com/wkbq75VVf2MvUvs7/arcgis/rest/services/"
              "Municipality_Wards_Jan2026/FeatureServer/0")
ORDINALS = {"First": "1", "Second": "2", "Third": "3", "Fourth": "4", "Fifth": "5", "Sixth": "6"}


def st_louis_county(geoid, city, wards, covers, outside):
    return cwm.Source(geoid, STL_COUNTY, "ward", r"City of %s Ward ([1-9])" % city, records=wards,
                      covers=covers, outside=outside, where="municipality='City of %s'" % city,
                      drawn_from="the St. Louis County Election Board's map of %s's wards" % city)


SOURCES = (
    cwm.Source("2938000",  # Kansas City: covers 99.8%, 0.2% outside
               "https://maps2.kcmo.org/kcgis/rest/services/Data_Layers/Council_Districts/FeatureServer/0",
               "DISTRICT", r"([1-6])", records=6, covers=94.8, outside=5.2,
               drawn_from="the City of Kansas City's own map of its council districts"),
    cwm.Source("2965000",  # St. Louis: covers 100.0%, 0.1% outside
               "https://services6.arcgis.com/HZXbCkpCSqbGd0vK/arcgis/rest/services/"
               "Census_2020___2021_Wards_v2/FeatureServer/0",
               "Ward", r"([0-9]{1,2})", records=14, covers=95.0, outside=5.1,
               drawn_from="the City of St. Louis's own map of its wards"),
    cwm.Source("2970000",  # Springfield: covers 99.6%, 0.2% outside
               "https://services1.arcgis.com/aOss8CrQf3pARS5q/arcgis/rest/services/City_Council_Zones/FeatureServer/3",
               "ZONE_NUM", r"([1-4])", records=4, covers=94.6, outside=5.2,
               drawn_from="the City of Springfield's own map of its council zones"),
    cwm.Source("2915670",  # Columbia: covers 99.8%, 0.3% outside
               "https://gis.gocolumbiamo.com/arcgis/rest/services/View_Services/Wards/MapServer/0",
               "Ward", r"(First|Second|Third|Fourth|Fifth|Sixth)", records=6, covers=94.8, outside=5.3,
               rename=ORDINALS,
               drawn_from="the City of Columbia's own map of its wards"),
    cwm.Source("2935000",  # Independence: covers 99.8%, 0.0% outside
               "https://gisportal.indepmo.org/giscoi/rest/services/Cadastral/City_Council_Districts/FeatureServer/0",
               "DISTRICTID", r"([1-4])", records=4, covers=94.8, outside=5.0,
               drawn_from="the City of Independence's own map of its council districts"),
    cwm.Source("2941348",  # Lee's Summit: covers 99.9%, 0.1% outside
               "https://maps.cityofls.net/arcgis/rest/services/City_Officials/MapServer/2",
               "DISTRICT", r"([1-4])", records=4, covers=94.9, outside=5.1,
               drawn_from="the City of Lee's Summit's own map of its council districts"),
    cwm.Source("2964550",  # St. Joseph: covers 99.6%, 0.1% outside
               "https://services2.arcgis.com/wTcQ72xtx5Lnk2YJ/arcgis/rest/services/City_Council_Map_WFL1/FeatureServer/1",
               "DISTRICTID", r"([1-4])", records=4, covers=94.6, outside=5.1,
               drawn_from="Buchanan County GIS's map of St. Joseph's council districts"),
    cwm.Source("2964082",  # St. Charles: covers 99.3%, 4.4% outside
               "https://services.arcgis.com/p44fQSGBTnSRR4hh/arcgis/rest/services/Wards_2022/FeatureServer/0",
               "WardNum", r"([0-9]{1,2})", records=10, covers=94.3, outside=9.4,
               where="WardNum IS NOT NULL",
               drawn_from="the City of St. Charles's own map of its wards"),
    cwm.Source("2978442",  # Wentzville: covers 98.6%, 5.1% outside
               "https://services2.arcgis.com/PhrOBa64VhLxWQwF/arcgis/rest/services/City_Wards_March_2026/FeatureServer/31",
               "WARD", r"Ward ([1-3])", records=3, covers=93.6, outside=10.1,
               drawn_from="the City of Wentzville's own map of its wards"),
    cwm.Source("2911242",  # Cape Girardeau: covers 99.2%, 4.0% outside
               "https://services3.arcgis.com/iGXvjlKTUcBWNV3d/arcgis/rest/services/Boundaries_Dataset/FeatureServer/40",
               "WARD", r"([1-6])", records=6, covers=94.2, outside=9.0,
               drawn_from="the City of Cape Girardeau's own map of its wards"),
    cwm.Source("2942032",  # Liberty: covers 99.5%, 1.3% outside
               "https://services.arcgis.com/70vcD5tpfNSJmyxA/arcgis/rest/services/CityWards/FeatureServer/0",
               "NAME", r"Ward ([1-4])", records=4, covers=94.5, outside=6.3,
               drawn_from="the City of Liberty's own map of its wards"),
    cwm.Source("2960788",  # Raytown: covers 99.6%, 0.3% outside
               "https://services.arcgis.com/uvK9g9FYIeMv0hlB/arcgis/rest/services/Zoning_Wards_WFL1/FeatureServer/0",
               "Wards", r"([1-5])", records=5, covers=94.6, outside=5.3,
               where="OBJECTID<>1",
               drawn_from="the City of Raytown's own map of its wards"),
    st_louis_county("2903160", "Ballwin", 4, 94.5, 6.3),            # covers 99.5%, 1.3% outside
    st_louis_county("2913600", "Chesterfield", 4, 94.9, 5.1),       # covers 99.9%, 0.1% outside
    st_louis_county("2924778", "Florissant", 9, 94.8, 5.2),         # covers 99.8%, 0.2% outside
    st_louis_county("2931276", "Hazelwood", 8, 94.7, 6.1),          # covers 99.7%, 1.1% outside
    st_louis_county("2946586", "Maryland Heights", 4, 94.5, 5.1),   # covers 99.5%, 0.1% outside
    st_louis_county("2975220", "University City", 3, 94.8, 5.2),    # covers 99.8%, 0.2% outside
    st_louis_county("2979820", "Wildwood", 8, 94.8, 5.1),           # covers 99.8%, 0.1% outside
)

SPEC = cwm.Spec(
    tag="mo",
    label="build_mo_city_wards",
    user_agent="districtry/1.0 (+https://districtry.com/mo/)",
    seats_file="mo-city-council-seats.json",
    out_file="mo-city-wards.json",
    sources=SOURCES,
    undrawn=councils.SPEC.undrawn,
    card_claims=(
        "the map its city publishes",
    ),
    # Each more than 400 metres from every ward edge on its map and inside
    # the Census's outline of the city; the ward given is the one the map's
    # own layer answered when asked about the point on 2026-11-28.
    inside=(
        (-94.57703, 38.94034, "2938000-6", "a point in Kansas City"),
        (-90.19764, 38.65679, "2965000-14", "a point in St. Louis"),
        (-93.25893, 37.14321, "2970000-4", "a point in Springfield"),
        (-92.31269, 38.91461, "2915670-6", "a point in Columbia"),
        (-94.42651, 39.05389, "2935000-4", "a point in Independence"),
        (-94.34009, 38.92389, "2941348-4", "a point in Lee's Summit"),
        (-94.79189, 39.74791, "2964550-4", "a point in St. Joseph"),
        (-90.51678, 38.80337, "2964082-10", "a point in St. Charles"),
        (-90.86372, 38.82990, "2978442-3", "a point in Wentzville"),
        (-89.60322, 37.27112, "2911242-6", "a point in Cape Girardeau"),
        (-94.40313, 39.21906, "2942032-4", "a point in Liberty"),
        (-94.46842, 38.96872, "2960788-5", "a point in Raytown"),
        (-90.55440, 38.57250, "2903160-4", "a point in Ballwin"),
        (-90.62158, 38.66046, "2913600-4", "a point in Chesterfield"),
        (-90.29141, 38.80475, "2924778-9", "a point in Florissant"),
        (-90.37790, 38.80465, "2931276-8", "a point in Hazelwood"),
        (-90.47631, 38.74743, "2946586-4", "a point in Maryland Heights"),
        (-90.33517, 38.67579, "2975220-3", "a point in University City"),
        (-90.62958, 38.57423, "2979820-8", "a point in Wildwood"),
    ),
    # The Census's internal point of each place (TIGERweb, read 2026-11-28).
    outside=(
        (-90.42088, 38.57936, "a point in Kirkwood, which elects its council at large"),
        (-90.31445, 38.50231, "a point in Mehlville, which no city governs"),
    ),
)

if __name__ == "__main__":
    cwm.main(SPEC, __doc__)
