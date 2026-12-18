#!/usr/bin/env python3
"""
Build me/data/app/me-city-wards.json: the five council districts of Portland
and the seven wards of Lewiston, the two Maine cities of 25,000 people or more
whose districts or wards elect councilors of their own, each read from the map
the city publishes.

    python3 me/scripts/build_me_city_wards.py            # fetch, check, write
    python3 me/scripts/build_me_city_wards.py --check    # offline
    python3 me/scripts/build_me_city_wards.py --watch    # has either city's map changed?

The work is scripts/city_ward_maps.py; this file says where each city's map
is and how to read it. WHICH cities are drawn is read from the seats file the
council roster is built from (me/data/source/me-city-council-seats.json):
every city with a seat its own ward's or district's voters elect. Bangor
elects every councilor at large, and South Portland's charter has the whole
city elect each district's councilor (me/scripts/build_me_city_councils.py),
so neither is drawn.

THE MAPS, read on 2026-11-28:
  * Portland: "Council Districts", layer 112 of Political/Council_Districts
    on the City of Portland's own map server (gis.portlandmaine.gov), five
    records named "1" to "5". The city's printed maps of its five voting
    districts (a 5-page PDF on its website, made 3 October 2024) say
    "Effective June 2022", and the city says "Your district is the same as
    your ward".
  * Lewiston: "Wards - City Council", layer 0 of Public/Wards_council on the
    City of Lewiston's own map server (maps2.lewistonmaine.gov), seven records
    with a WARD number and the ward's councilor, whose names are the seven the
    city's pages name now. The city's printed "Ward Districts City Council
    Map", "Effective January 1, 2024", linked as the Lewiston Ward Map from
    its Elected Officials page, draws the same seven shapes (compared by eye,
    2026-11-28).
The builder asks each layer for its district field and nothing else.

IS EACH THE MAP IN FORCE. Both were redrawn after the 2020 census, and their
2020 populations show it, measured 2026-11-28 against the Census Bureau's
2020 blocks (each populated block's internal point inside the Census outline
of the city): Portland's districts hold 13,497 to 13,816 people, 2.3% apart
around an equal share, and Lewiston's wards 5,128 to 5,496, 6.9% apart. The
Census's own 2020 voting districts for the two cities are the older lines:
against them Portland's districts 4 and 5 agree to an intersection-over-union
of 0.99 and districts 1 to 3 do not, and of Lewiston's wards only Ward 6
agrees.

EACH IS A MAP OF ITS CITY, measured 2026-11-28 against the Census outline of
the place: Lewiston's wards cover 100.0% of it and none lies outside it;
Portland's districts cover 63.7% of it, because District 1 takes in the city's
islands and Casco Bay out to its line, and 18.6% of the districts lies outside
it, in the bay. Every populated block's internal point is in a district or
ward. The floors and ceilings below are five points from those shares.

PUBLISHING GAPS, recorded as evidence for the state-publishing ask (gap
me-municipal-officeholders): no state office publishes a map of any Maine
city's wards or districts.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts"))
sys.path.insert(0, HERE)

import city_ward_maps as cwm  # noqa: E402

SOURCES = (
    cwm.Source("2360545",  # Portland: covers 63.7%, 18.6% outside (Casco Bay)
               "https://gis.portlandmaine.gov/maps/rest/services/Political/Council_Districts/"
               "FeatureServer/112",
               "NAME", r"([1-5])", records=5, covers=58.7, outside=23.6,
               drawn_from="the City of Portland's own map of its council districts"),
    cwm.Source("2338740",  # Lewiston: covers 100.0%, 0.0% outside
               "https://maps2.lewistonmaine.gov/arcgis/rest/services/Public/Wards_council/"
               "MapServer/0",
               "WARD", r"([1-7])", records=7, covers=95.0, outside=5.0,
               drawn_from="the City of Lewiston's own map of its wards"),
)

SPEC = cwm.Spec(
    tag="me",
    label="build_me_city_wards",
    user_agent="districtry/1.0 (+https://districtry.com/me/)",
    seats_file="me-city-council-seats.json",
    out_file="me-city-wards.json",
    sources=SOURCES,
    undrawn={},
    card_claims=(
        "the map its city publishes",
    ),
    # Each 1,300 metres or more inside its ward or district on the city's map,
    # which the map's own layer answered when asked about the point on
    # 2026-11-28.
    inside=(
        (-70.27127, 43.68828, ["2360545-4"], "a point in Portland"),
        (-70.17712, 44.12481, ["2338740-2"], "a point in Lewiston"),
    ),
    # The Maine State House, the instance's ground-truth point.
    outside=(
        (-69.78167, 44.30710, "the State House in Augusta, a city of fewer than 25,000"),
    ),
)

if __name__ == "__main__":
    cwm.main(SPEC, __doc__)
