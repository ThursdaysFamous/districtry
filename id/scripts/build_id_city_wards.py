#!/usr/bin/env python3
"""
Build id/data/app/id-city-wards.json: the council districts of Boise, Meridian
and Nampa (six each), each read from a map its city publishes.

    python3 id/scripts/build_id_city_wards.py            # fetch, check, write
    python3 id/scripts/build_id_city_wards.py --check    # offline
    python3 id/scripts/build_id_city_wards.py --watch    # has any map changed?

The work is scripts/city_ward_maps.py; this file says where each map is and
how to read it. WHICH cities are drawn is read from the seats file the council
roster is built from (id/data/source/id-city-council-seats.json): every city
with a seat its own district's voters elect. Idaho Code section 50-707A
requires the three cities of 100,000 people or more to elect by district;
Idaho's other ten cities of 25,000 or more elect every member at large.

THE MAPS, read on 2026-11-28:
  * Boise: layer 0 of BoiseCityCouncilDistricts in the City of Boise's own
    ArcGIS Online organisation (Boise_GIS), six records with a DistrictID;
    last edited 7 November 2026. It is the layer the city's City Council
    District Lookup reads, which its City Council Election Districts page
    embeds.
  * Meridian: layer 2 of Council_Districts on the City of Meridian's own map
    server (gis.meridiancity.org), "Council Districts in City", six records
    with a District_no: the districts the council approved on 28 June 2022,
    clipped to the city's limits. The lookup map the city's City Council page
    links to reads this service. Its layer 3 carries the same districts
    unclipped, out to the city's area of impact, where no one votes for the
    council.
  * Nampa: layer 37 of Public/NampaOpenData, "City Council District", on the
    City of Nampa's own map server, read through the ArcGIS Online address
    its Council District Lookup uses (utility.arcgis.com, the NampaGIS
    organisation's), six records with a District; its description says the
    boundaries are those adopted by ordinance 4703.

IS EACH THE MAP IN FORCE. Measured 2026-11-28 against the Census Bureau's
2020 blocks (each populated block's internal point inside the Census outline
of the city): Boise's districts hold 38,166 to 40,153 people, 5.0% apart;
Meridian's 18,788 to 20,828, 10.4%; Nampa's 16,357 to 17,099, 4.4%. Each was
drawn on the 2020 census (Boise's for the 2023 election, Meridian's in 2022,
Nampa's for its first district election in November 2023).

EACH IS A MAP OF ITS CITY, measured the same day against the Census outline of
the place: Boise's covers 99.7% of the city and has 0.3% of its area outside
the outline; Meridian's 99.4% and 2.8%; Nampa's 99.6% and 5.5% (land annexed
since 2020, by the outlines' shapes). The maps leave 70 people in no district
in Boise, 290 in Meridian and 166 in Nampa. The floors and ceilings below are
five points from those shares.

PUBLISHING GAPS, recorded as evidence for the state-publishing ask (gap
id-municipal-officeholders): no state office publishes a map of any Idaho
city's council districts.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts"))
sys.path.insert(0, HERE)

import build_id_city_councils as councils  # noqa: E402
import city_ward_maps as cwm  # noqa: E402

SOURCES = (
    cwm.Source("1608830",  # Boise: covers 99.7%, 0.3% outside
               "https://services1.arcgis.com/WHM6qC35aMtyAAlN/arcgis/rest/services/"
               "BoiseCityCouncilDistricts/FeatureServer/0",
               "DistrictID", r"([1-6])", records=6, covers=94.7, outside=5.3,
               drawn_from="the City of Boise's own map of its council districts"),
    cwm.Source("1652120",  # Meridian: covers 99.4%, 2.8% outside
               "https://gis.meridiancity.org/server/rest/services/Council_Districts/FeatureServer/2",
               "District_no", r"([1-6])(?:\.0)?", records=6, covers=94.4, outside=7.8,
               drawn_from="the City of Meridian's own map of its council districts"),
    cwm.Source("1656260",  # Nampa: covers 99.6%, 5.5% outside
               "https://utility.arcgis.com/usrsvcs/servers/7e9c2a6445204830b20688576be88344/"
               "rest/services/Public/NampaOpenData/MapServer/37",
               "District", r"([1-6])", records=6, covers=94.6, outside=10.5,
               drawn_from="the City of Nampa's own map of its council districts"),
)

SPEC = cwm.Spec(
    tag="id",
    label="build_id_city_wards",
    user_agent="districtry/1.0 (+https://districtry.com/id/)",
    seats_file="id-city-council-seats.json",
    out_file="id-city-wards.json",
    sources=SOURCES,
    undrawn=councils.SPEC.undrawn,
    card_claims=(
        "the map its city publishes",
    ),
    # Each more than 300 metres from every district edge on its map and inside
    # the Census's outline of the city; the district given is the one the
    # map's own layer answered when asked about the point on 2026-11-28.
    inside=(
        (-116.26219, 43.59699, "1608830-3", "a point in Boise"),
        (-116.35795, 43.61523, "1652120-4", "a point in Meridian"),
        (-116.50383, 43.60681, "1656260-2", "a point in Nampa"),
    ),
    # The Census's internal point of each place (TIGERweb, read 2026-11-28).
    outside=(
        (-112.03534, 43.48962, "a point in Idaho Falls, which elects its council at large"),
        (-112.45787, 43.01455, "a point in Fort Hall, which no city governs"),
    ),
)

if __name__ == "__main__":
    cwm.main(SPEC, __doc__)
