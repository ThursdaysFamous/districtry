#!/usr/bin/env python3
"""
Build pa/data/app/pa-council-districts.json: the council districts of the
Pennsylvania home rule counties whose councils elect members by district, from
each county's (for Philadelphia, the city's) own map.

    python3 pa/scripts/build_pa_council_districts.py            # fetch, check, write
    python3 pa/scripts/build_pa_council_districts.py --check    # offline
    python3 pa/scripts/build_pa_council_districts.py --watch    # has a map changed?

The work is scripts/city_ward_maps.py, which draws Florida's, Maryland's,
Ohio's and Texas's county districts with the same county outline and census
checks; this file says where each county's map is and how to read it. WHICH
districts are drawn is read from the County card's roster
(pa/data/app/pa-county-commissioners.json, built by
pa/scripts/build_pa_county_commissioners.py, which proves each member's
district label beside the name on the council's own page): every home rule
county whose council members carry a "District N" seat, unless UNDRAWN names
it with the reason. The sixty commissioner counties elect all three
commissioners countywide (Pennsylvania Constitution, Article IX, section 4),
and Delaware's council is elected at large, so there is nothing to draw there.

THE MAPS, read on 2026-12-14 with the districtry token, robots.txt first
(services*.arcgis.com answer robots.txt with HTTP 403, which reads as no
policy). Only each layer's district field and geometry are read; Allegheny's
and Erie's layers also carry each member's name, which is never read. Each
item's licence was read first:
  * Allegheny (42003): Allegheny County GIS's "Allegheny County Council
    Districts" (item d1e98be0, the county's ArcGIS Online organisation, the
    copy its open data portal and the Western Pennsylvania Regional Data
    Center harvest), 13 records in District. Its use constraints disclaim
    accuracy and liability and set no condition on use. Its description dates
    the lines to the reapportionment of September 2002; the census check below
    is what says they are the map in force.
  * Erie (42049): the Erie County election office's "ElectionGeography_public"
    (item 2334f8e0), layer 2, "Electoral Districts", the 7 records whose
    electedoffice is County Council, in districtid. It is the layer the
    county's "Who's My Elected Representative?" map reads, and the council's
    own districts page (eriecountycouncilpa.gov) links that map. The item
    states no licence.
  * Philadelphia (42101): the City of Philadelphia's "Council_Districts_2024"
    (item 1ba5a5d6, the city's maps.phl.data organisation, OpenDataPhilly), 10
    records in district. Its licence disclaims accuracy and liability and sets
    no condition on use.

NOT DRAWN (measured 2026-12-14; UNDRAWN below, which the County card reads):
  * Lehigh (42077): its board of commissioners elects five members by
    district, but the county's page names the nine without saying which
    member holds which district, and the county's map server answered this
    project with a bot check on 2026-11-29 (the precinct layer's record).
  * Northampton (42095): its council's names are withheld while its page
    advertises a vacancy (pa/WATCH.md), so there is no roster to join a
    district to.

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
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts"))
import city_ward_maps as cwm  # noqa: E402

ROSTER = os.path.join(os.path.dirname(HERE), "data", "app", "pa-county-commissioners.json")

# the most a county's largest and smallest districts may differ, as a share of
# the even share of its 2020 census population (THE CENSUS CHECK above)
MAX_RANGE = 10.0
# county -> the 2020 census people the map leaves in no district, each a
# measured count at the county's edge
NOWHERE_MAX = {
    # two census blocks 8.7 and 27.3 m outside the map's lines (measured
    # 2026-12-14)
    "42003": 22,
    # three census blocks on the shore of Presque Isle Bay, 278 m, 1.2 km and
    # 2.9 km outside the map's lines: the same 34 people the county's precinct
    # map leaves out (pa/CLAUDE.md, Voting Precinct), because the county's
    # election geography draws the shore the same way (measured 2026-12-14)
    "42049": 34,
    # one census block 2.7 m outside the map's lines (measured 2026-12-14)
    "42101": 19,
}
# county -> why its districts are not drawn; the County card says so
UNDRAWN = {
    "42077": "Lehigh County's page names its nine commissioners without saying which "
             "member holds which of its five districts",
    "42095": "Northampton County's council is not named here while its page advertises "
             "a vacancy",
}
DISTRICT = re.compile(r"^District (\d+)$")


class CharterSpec(cwm.Spec):
    """The counties come from the County card's roster: every home rule county
    whose council members carry District 1 to N, each district once."""

    def _ward_cities(self):
        with open(ROSTER, encoding="utf-8") as fh:
            roster = json.load(fh)
        out = {}
        for geoid, rec in sorted(roster.items()):
            if rec.get("kind") != "charter" or geoid in self.undrawn:
                continue
            nums = [DISTRICT.match(m.get("seat") or "").group(1)
                    for m in rec.get("members") or [] if DISTRICT.match(m.get("seat") or "")]
            if not nums:
                continue
            if sorted(nums, key=int) != [str(n) for n in range(1, rec["districtSeats"] + 1)]:
                cwm.fail(self, "%s's district members are %s, not District 1 to %d once each"
                         % (rec["county"], nums, rec["districtSeats"]))
            out[geoid] = {"name": rec["county"], "census": None, "word": "District",
                          "wards": sorted(nums, key=int)}
        drawn = {s.geoid for s in self.sources.values()}
        if set(out) != drawn:
            cwm.fail(self, "the roster elects by district in %s, and there are sources for %s"
                     % (", ".join(sorted(out)) or "none", ", ".join(sorted(drawn)) or "none"))
        return out


SOURCES = (
    cwm.Source("42003", "https://services1.arcgis.com/vdNDkVykv9vEWFX4/arcgis/rest/services/"
               "Council_Districts/FeatureServer/0",
               "District", r"^0*([1-9]|1[0-3])$", records=13, covers=95.0, outside=5.0,
               drawn_from="Allegheny County's own map of its council districts"),
    cwm.Source("42049", "https://services8.arcgis.com/15sffEBrvVwNdaNA/arcgis/rest/services/"
               "ElectionGeography_public_38611594b4cf42ab8961883f0b8d1282/FeatureServer/2",
               "districtid", r"^0*([1-7])$", records=7, covers=40.0, outside=5.0,
               where="electedoffice = 'County Council'",
               drawn_from="Erie County's own map of its council districts"),
    cwm.Source("42101", "https://services.arcgis.com/fLeGjb7u4uXqeF9q/arcgis/rest/services/"
               "Council_Districts_2024/FeatureServer/0",
               "district", r"^0*([1-9]|10)$", records=10, covers=95.0, outside=5.0,
               drawn_from="the City of Philadelphia's map of its 2024 council districts"),
)

SPEC = CharterSpec(
    tag="pa",
    label="build_pa_council_districts",
    user_agent="districtry/1.0 (+https://districtry.com/pa/)",
    seats_file="pa-county-commissioner-seats.json",
    out_file="pa-council-districts.json",
    sources=SOURCES,
    undrawn=UNDRAWN,
    outlines=cwm.county_outlines,
    outlines_from="pa/data/app/state-counties.json (the Census Bureau's county outlines)",
    nouns=("county", "counties"),
    card_noun="council district card",
    extra_check=cwm.census_check(MAX_RANGE, NOWHERE_MAX),
    # each county's District 1's shapely representative point on the drawn
    # file, measured 2026-12-14, each inside its county on the County layer's
    # file
    inside=((-80.23738, 40.50055, "42003-1", "a point in Allegheny County"),
            (-80.14854, 42.07169, "42049-1", "a point in Erie County"),
            (-75.14976, 39.95020, "42101-1", "a point in Philadelphia")),
    # each county's shapely representative point on the County layer's file,
    # measured 2026-12-14; no council district is drawn in either
    outside=((-75.58121, 40.60016, "a point in Lehigh County"),
             (-75.37796, 39.93399, "a point in Delaware County")),
)

if __name__ == "__main__":
    cwm.main(SPEC, __doc__)
