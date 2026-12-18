#!/usr/bin/env python3
"""
Build nm/data/app/nm-city-wards.json: the council districts of Albuquerque
(nine), Rio Rancho (six), Santa Fe (four), Hobbs (six), Clovis (four), Carlsbad
(four) and Alamogordo (six) and the wards of Roswell (five), each read from a
map its city publishes.

    python3 nm/scripts/build_nm_city_wards.py            # fetch, check, write
    python3 nm/scripts/build_nm_city_wards.py --check    # offline
    python3 nm/scripts/build_nm_city_wards.py --watch    # has any map changed?

The work is scripts/city_ward_maps.py; this file says where each map is and
how to read it. WHICH cities are drawn is read from the seats file the council
roster is built from (nm/data/source/nm-city-council-seats.json): every city
with a seat its own district's or ward's voters elect. Las Cruces and
Farmington elect by district and are not drawn; the council builder's
`undrawn` says why.

THE MAPS, read on 2026-11-28:
  * Albuquerque: "City Council Districts", layer 0 of
    agis/City_Council_Districts on the City of Albuquerque's own map server,
    nine records with a DISTRICTNUMBER.
  * Rio Rancho: "Council Districts 2020", layer 1 of E1_Districts_for_Lookup
    on ArcGIS Online, in the organisation of the city's GIS office (the
    layer of its "Council District Lookup Map"), six records with a DISTRICT.
  * Santa Fe: layer 7 of Who_is_My_Councilor_MIL1 on the City of Santa Fe's
    own map server, four records with a CouncilDis written as a decimal
    ("3.0").
  * Roswell: "City of Roswell Council Wards", layer 3 of
    City_of_Roswell_Political_Boundaries in the City of Roswell's own ArcGIS
    Online organisation, five records with a WARD_NO.
  * Hobbs: layer 0 of City_Commission_Districts_gdb in the City of Hobbs' own
    ArcGIS Online organisation, six records with a DistNum.
  * Clovis: layer 0 of City_Commission_Zones in the City of Clovis' own ArcGIS
    Online organisation, four records with a DISTRICT.
  * Carlsbad: "Council Wards", layer 0 of Council_Wards on ArcGIS Online, the
    layer of the "City Council District Map" the city's Elected Officials
    page links to, four records with an ID.
  * Alamogordo: "Commission Districts", layer 5 of Administrative_base in the
    City of Alamogordo's own ArcGIS Online organisation, six records with a
    DISTRICTNUM, each carrying its commissioner's name; last rewritten
    3 October 2026.

IS EACH THE MAP IN FORCE. Measured 2026-11-28 against the Census Bureau's
2020 blocks (each populated block's internal point inside the Census outline
of the city): Albuquerque's districts hold 59,917 to 65,343 people, 8.7%
apart; Rio Rancho's 16,986 to 18,009, 5.9%; Santa Fe's 21,068 to 22,715,
7.5%; Roswell's wards 9,413 to 10,006, 6.1%; Hobbs' districts 6,470 to 6,960,
7.3%; Clovis' 9,284 to 9,848, 5.9%; Carlsbad's 7,716 to 8,301, 7.2%: each is
what a map drawn on the 2020 census looks like. Alamogordo's hold 4,600 to
5,632, 20.0% apart, so its map was not drawn to equal 2020 census counts. It
is the map the city publishes, its records were rewritten in October 2026
with the commissioners now serving, and the card says whose map it is.

EACH IS A MAP OF ITS CITY, measured the same day against the Census outline
of the place: each map covers 99.2% or more of its city, and Hobbs' has 3.1%
of its area outside the outline (land annexed since 2020, by its shape), each
other 1.0% or less. Albuquerque's map leaves 154 people in no district, Santa
Fe's 10 and Alamogordo's 11; the others none. The floors and ceilings below
are five points from those shares.

PUBLISHING GAPS, recorded as evidence for the state-publishing ask (gap
nm-municipal-officeholders): no state office publishes a map of any New
Mexico city's council districts; Las Cruces publishes its map only where this
project may not read it, and Farmington publishes none this project could
read.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts"))
sys.path.insert(0, HERE)

import build_nm_city_councils as councils  # noqa: E402
import city_ward_maps as cwm  # noqa: E402

SOURCES = (
    cwm.Source("3502000",  # Albuquerque: covers 99.9%, 0.3% outside
               "https://plagisweb.cabq.gov/agismaps/rest/services/agis/City_Council_Districts/FeatureServer/0",
               "DISTRICTNUMBER", r"([1-9])", records=9, covers=94.9, outside=5.3,
               drawn_from="the City of Albuquerque's own map of its council districts"),
    cwm.Source("3563460",  # Rio Rancho: covers 100.0%, 0.0% outside
               "https://services2.arcgis.com/KQGAxSQd2SGmmuxN/arcgis/rest/services/"
               "E1_Districts_for_Lookup/FeatureServer/1",
               "DISTRICT", r"([1-6])", records=6, covers=95.0, outside=5.0,
               drawn_from="the City of Rio Rancho's own map of its council districts"),
    cwm.Source("3570500",  # Santa Fe: covers 99.9%, 0.4% outside
               "https://gis.santafenm.gov/server/rest/services/Who_is_My_Councilor_MIL1/MapServer/7",
               "CouncilDis", r"([1-4])(?:\.0)?", records=4, covers=94.9, outside=5.4,
               drawn_from="the City of Santa Fe's own map of its council districts"),
    cwm.Source("3564930",  # Roswell: covers 99.6%, 0.5% outside
               "https://services6.arcgis.com/I7MpuerrA39ZTFsX/arcgis/rest/services/"
               "City_of_Roswell_Political_Boundaries/FeatureServer/3",
               "WARD_NO", r"([1-5])", records=5, covers=94.6, outside=5.5,
               drawn_from="the City of Roswell's own map of its wards"),
    cwm.Source("3532520",  # Hobbs: covers 99.9%, 3.1% outside
               "https://services2.arcgis.com/cs2FQW0DKPgoFXGy/arcgis/rest/services/"
               "City_Commission_Districts_gdb/FeatureServer/0",
               "DistNum", r"([1-6])", records=6, covers=94.9, outside=8.1,
               drawn_from="the City of Hobbs' own map of its commission districts"),
    cwm.Source("3516420",  # Clovis: covers 99.8%, 0.4% outside
               "https://services1.arcgis.com/CZidbxjza1rSdynU/arcgis/rest/services/"
               "City_Commission_Zones/FeatureServer/0",
               "DISTRICT", r"([1-4])", records=4, covers=94.8, outside=5.4,
               drawn_from="the City of Clovis' own map of its commission districts"),
    cwm.Source("3512150",  # Carlsbad: covers 99.8%, 0.3% outside
               "https://services1.arcgis.com/4ii5mmz1d3LIlzwY/arcgis/rest/services/Council_Wards/FeatureServer/0",
               "ID", r"([1-4])", records=4, covers=94.8, outside=5.3,
               drawn_from="the council district map the City of Carlsbad's own page links to"),
    cwm.Source("3501780",  # Alamogordo: covers 99.2%, 1.0% outside
               "https://services1.arcgis.com/tZhkGVr1gXGPSz0S/arcgis/rest/services/"
               "Administrative_base/FeatureServer/5",
               "DISTRICTNUM", r"([1-6])", records=6, covers=94.2, outside=6.0,
               drawn_from="the City of Alamogordo's own map of its commission districts"),
)

SPEC = cwm.Spec(
    tag="nm",
    label="build_nm_city_wards",
    user_agent="districtry/1.0 (+https://districtry.com/nm/)",
    seats_file="nm-city-council-seats.json",
    out_file="nm-city-wards.json",
    sources=SOURCES,
    undrawn=councils.SPEC.undrawn,
    card_claims=(
        "the map its city publishes",
    ),
    # Each more than 300 metres from every district edge on its map and inside
    # the Census's outline of the city; the district given is the one the
    # map's own layer answered when asked about the point on 2026-11-28.
    inside=(
        (-106.71228, 35.12620, "3502000-1", "a point in Albuquerque"),
        (-106.69890, 35.30323, "3563460-2", "a point in Rio Rancho"),
        (-106.06461, 35.62171, "3570500-3", "a point in Santa Fe"),
        (-104.53993, 33.36756, "3564930-4", "a point in Roswell"),
        (-103.21242, 32.75937, "3532520-5", "a point in Hobbs"),
        (-103.16534, 34.51934, "3516420-1", "a point in Clovis"),
        (-104.26821, 32.43319, "3512150-2", "a point in Carlsbad"),
        (-105.92616, 32.89764, "3501780-3", "a point in Alamogordo"),
    ),
    # The Census's internal point of each place (TIGERweb, read 2026-11-28).
    outside=(
        (-106.78970, 32.32644, "a point in Las Cruces, whose districts are not drawn"),
        (-108.18053, 36.75383, "a point in Farmington, whose districts are not drawn"),
        (-106.68222, 35.00862, "a point in South Valley, which no city governs"),
    ),
)

if __name__ == "__main__":
    cwm.main(SPEC, __doc__)
