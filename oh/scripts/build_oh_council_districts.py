#!/usr/bin/env python3
"""
Build oh/data/app/oh-council-districts.json: the county council districts of
Ohio's two charter counties, Cuyahoga and Summit, from each county's own map.

    python3 oh/scripts/build_oh_council_districts.py            # fetch, check, write
    python3 oh/scripts/build_oh_council_districts.py --check    # offline
    python3 oh/scripts/build_oh_council_districts.py --watch    # has a map changed?

The work is scripts/city_ward_maps.py, which draws Florida's, Maryland's and
Texas's county districts with the same county outline and census checks; this
file says where each county's map is and how to read it. WHICH districts are
drawn is read from the County card's roster (oh/data/app/oh-county-commissioners.json,
built by oh/scripts/build_oh_county_commissioners.py, which proves each district
member's label beside the name on the council's own page): every charter county
whose council elects members by district, unless UNDRAWN names it with the
reason. Every other Ohio county elects its
three commissioners countywide (Ohio Revised Code 305.01), so there is nothing
to draw there.

THE MAPS, read on 2026-12-14 with the districtry token, robots.txt first
(services*.arcgis.com answer robots.txt with HTTP 403, which reads as no
policy). Only each layer's district field and geometry are read. Each item's
licence was read first:
  * Cuyahoga (39035): the Cuyahoga County Board of Elections' "County Council
    Districts 2021 effective 2022-2032" (item ce8a257a, ArcGIS Online, credit
    "Cuyahoga County Board of Elections"), 11 records in CCD21. Its licence
    text says the Board provides the data "as a free public service" without
    warranty, and sets no condition on use.

NOT DRAWN (measured 2026-12-14; UNDRAWN below, which the app's card reads too):
  * Summit (39153): its current map is "Summit County Council 2025" (item
    8fbf911c, the Summit County organisation's ArcGIS Online, layer "Plan
    A4", field PA4), the layer the council's own "find your council member"
    map on council.summitoh.net reads. Its districts 6 and 8 overlap in four
    pieces, 0.44 km2 in all, the largest 196 m wide at 41.05844,-81.42712,
    where 16 of the 2020 census's people live, so the map does not say which
    of the two districts holds them. Its districts are otherwise within 6.90%
    of the even share. The organisation's older "Summit County Council
    Districts" (item 5d6fbd27, "as of March 2023", field Dist2013) is not
    used either: its districts hold from 63,425 to 72,148 of the 2020
    census's people, 12.91% of the even share apart.

THE CENSUS CHECK, on every build (census_check in scripts/city_ward_maps.py):
every populated 2020 census block is placed in its district, and the build
stops if the largest and smallest districts differ by more than MAX_RANGE of
the even share, if anyone is in two districts, or if anyone is in none beyond
NOWHERE_MAX.

THE CARD. The County Council District layer is the engine's
registerCityWardLayer, given the County card's roster: the district, the
member its voters elect, the members the whole county elects, where the names
come from, then whose map the line is drawn from, to within 4 metres.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts"))
import city_ward_maps as cwm  # noqa: E402

ROSTER = os.path.join(os.path.dirname(HERE), "data", "app", "oh-county-commissioners.json")

# the most a county's largest and smallest districts may differ, as a share of
# the even share of its 2020 census population (THE CENSUS CHECK above)
MAX_RANGE = 10.0
# county -> the 2020 census people the map leaves in no district, each a
# measured count at the county's edge
# county -> why its districts are not drawn; the County card says so
UNDRAWN = {
    "39153": "Summit County's current map of its council districts draws Districts 6 and "
             "8 over the same ground in four places, so it does not say which district "
             "holds them",
}
NOWHERE_MAX = {
    # one census block 2.8 m outside the map's lines, inside the county
    # (measured 2026-12-14)
    "39035": 21,
}


class CharterSpec(cwm.Spec):
    """The counties come from the County card's roster: every charter county
    whose council has members elected by district, each district once."""

    def _ward_cities(self):
        with open(ROSTER, encoding="utf-8") as fh:
            roster = json.load(fh)
        out = {}
        for geoid, rec in sorted(roster.items()):
            members = rec.get("districtMembers") or []
            if rec.get("kind") != "charter" or not members or geoid in self.undrawn:
                continue
            nums = [m["seat"].replace("District ", "") for m in members]
            if nums != [str(n) for n in range(1, rec["districtSeats"] + 1)]:
                cwm.fail(self, "%s's district members are %s, not District 1 to %d"
                         % (rec["county"], nums, rec["districtSeats"]))
            out[geoid] = {"name": rec["county"], "census": None, "word": "District",
                          "wards": nums}
        drawn = {s.geoid for s in self.sources.values()}
        if set(out) != drawn:
            cwm.fail(self, "the roster elects by district in %s, and there are sources for %s"
                     % (", ".join(sorted(out)) or "none", ", ".join(sorted(drawn)) or "none"))
        return out


SOURCES = (
    cwm.Source("39035", "https://services7.arcgis.com/GXM8JipKyc0m6HBi/arcgis/rest/services/"
               "County_Council_Districts_2021_effective_2022-2032/FeatureServer/0",
               "CCD21", r"^0*([1-9]|1[01])$", records=11, covers=35.0, outside=5.0,
               drawn_from="the Cuyahoga County Board of Elections' map of the council "
               "districts in effect from 2022"),
)

SPEC = CharterSpec(
    tag="oh",
    label="build_oh_council_districts",
    user_agent="districtry/1.0 (+https://districtry.com/oh/)",
    seats_file="oh-county-commissioner-seats.json",
    out_file="oh-council-districts.json",
    sources=SOURCES,
    undrawn=UNDRAWN,
    outlines=cwm.county_outlines,
    outlines_from="oh/data/app/state-counties.json (the Census Bureau's county outlines)",
    nouns=("county", "counties"),
    card_noun="council district card",
    extra_check=cwm.census_check(MAX_RANGE, NOWHERE_MAX),
    # District 1's shapely representative point on the drawn file, measured
    # 2026-12-14, inside Cuyahoga County on the County layer's file
    inside=((-81.90711, 41.44173, "39035-1", "a point in Cuyahoga County"),),
    # each county's shapely representative point on the County layer's file,
    # measured 2026-12-14; no council district is drawn in either
    outside=((-81.53978, 41.12494, "a point in Summit County"),
             (-83.01299, 39.96938, "a point in Franklin County")),
)

if __name__ == "__main__":
    cwm.main(SPEC, __doc__)
