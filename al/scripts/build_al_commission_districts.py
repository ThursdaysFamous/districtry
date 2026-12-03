#!/usr/bin/env python3
"""
Build al/data/app/al-commission-districts.json: the districts county
commissioners are elected from, in the six Alabama counties whose district
maps this project has found and checked, each read from a map published for
the county.

    python3 al/scripts/build_al_commission_districts.py            # fetch, check, write
    python3 al/scripts/build_al_commission_districts.py --check    # offline
    python3 al/scripts/build_al_commission_districts.py --watch    # has any map changed?

The work is scripts/city_ward_maps.py, which draws Alabama's city council
districts the same way; this file says where each county's map is, how to read
it, and what the county outlines and census populations must show. WHICH
counties are drawn is read from the seats file the County card is built from
(al/data/source/al-county-commission-seats.json): every county with a seat its
own district's voters elect, less the ones al/scripts/build_al_county_
commissioners.py declares undrawn, which is every such county this file has no
map for. No state office publishes Alabama's commission districts; each
county's board of registrars keeps its own.

THE MAPS, read on 2026-12-03 (robots.txt first; the ArcGIS Online hosts answer
robots.txt with HTTP 403, which RFC 9309 reads as no policy):
  * Jefferson (01073): County_Commission_Districts layer 0 on the county's own
    map server (jccgis.jccal.org), five records with a CommissionID. Its
    description: "updated and are based on the new population Census 2020
    data. Data was created by and is maintained by the Jefferson County Board
    of Registrars. The updated district boundaries were effective as of:
    11-04-2021". Its representative names match the County card's.
  * Mobile (01097): "Mobile County Commission District", layer 8 of
    Political_Boundaries_of_Mobile_County in the Mobile County Commission's
    organisation, which the item calls the "Authoritative source for all data
    related to elections. For public use."; three records with a DISTRICT,
    edited 2025-01-30, each with the plan's own census total (138,197,
    138,378 and 138,234). The county's newer elections service on its own
    server (gis.mobilecountyal.gov) is disallowed by its robots.txt.
  * Madison (01089): Commission_2024 layer 0 in the organisation "Madison
    County Public Works", six records "D1" to "D6" with the plan's own census
    totals (62,230 to 67,379), edited 2025-03-12. The chairman is elected by
    the whole county.
  * Lee (01081): ElectionDistricts2022, layer 1 of ElectionDistricts_Public in
    the organisation "Lee County Commission - GIS", the five records whose
    electedoffice is "County Commissioner", "CC001" to "CC005"; its
    representative names match the County card's. The probate judge, elected
    by the whole county, chairs the commission.
  * Elmore (01051): CommissionDistricts2022, layer 1 of Elmore_County_
    Commission_District_Map_2022_WFL1 in the organisation "Elmore County GIS",
    five records with a DISTRICT and the plan's own census totals (16,805 to
    18,140 against an ideal of 17,595), edited 2022-09-14.
  * Dale (01045): AL26_CountyCommission, layer 2 of AL26_VAM_Layers_gdb in the
    organisation of Keet Consulting Services, the private firm that keeps the
    county's voter address files (its precincts are drawn from the same
    service by al/scripts/build_al_precincts.py), four records "CC001" to
    "CC004", edited 2022-12-20. No county office publishes a map of Dale's
    districts, and Adam chose on 2026-11-29 to use a contractor's copy where no
    government copy exists, so its card names the firm. The chairman is
    elected by the whole county.
None names a licence or a condition on copying.

THE CENSUS CHECK, on every build. A county's commission districts are redrawn
after each census to hold nearly equal numbers of people, so a map that is
current holds nearly equal numbers of the 2020 census's people, and a map
from before 2021 does not. Every populated 2020 census block
(data/app/population, one point per block) is placed in the district holding
it, and the build stops if a county's largest and smallest districts differ by
more than MAX_RANGE of the even share, or if any person is in no district or
in two. Measured 2026-12-03: Mobile 0.13%, Lee 1.62%, Jefferson 1.72%, Dale
4.07%, Elmore 7.66%, Madison 9.42% (the plan's own totals give Madison 7.96%;
a block of 472 people sits on the D1-D4 line), and in every county nobody in
no district or two.

MAPS FOUND AND NOT DRAWN (2026-12-03), each recorded for a letter:
  * Shelby: the county's own "Commission District" layer
    (Voter_Redistricting_Verification layer 5, Shelby County's organisation)
    describes itself as "2012 Commission Districts", and its 2020 census
    populations differ by 28.14% across the nine districts.
  * Russell and Houston: Keet Consulting Services' copies (AL57 and AL38)
    differ by 64.17% and 16.46%, so they are not the districts in force.
  * Lauderdale: Keet's copy (AL41) holds two of its four districts.
  * Coffee: Keet's copy is from October 2019, before the 2020 census.
  * Tuscaloosa: Tuscaloosa County Public Works' layer of its 2021 districts
    says "Any further distribution of this data requires the permission of
    Tuscaloosa County".
  * Montgomery: the county's map server (gis.mc-ala.org) reset the connection
    for robots.txt on 2026-11-29 (build_al_precincts.py), which reads as
    disallow.
  * Limestone: the county's server holds four layers named "District 1
    Polygon" to "District 4 Polygon" (edited 2026-09-30) that do not say what
    they are districts of.
An ArcGIS Online search of 2026-12-03 for every Alabama county by name with
"commission district" found nothing for the other by-district counties.

THE CARD. The County Commission District layer is the engine's
registerCityWardLayer, given the County card's roster: the district, the
commissioner its voters elect, the seats the whole county elects, how the
seats are elected and where the names come from, then whose map the line is
drawn from, to within 4 metres. Each county's districts are measured against
the Census Bureau's outline of the county in data/app/state-counties.json.
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts"))
sys.path.insert(0, HERE)

import city_ward_maps as cwm  # noqa: E402
import build_al_county_commissioners as commissioners  # noqa: E402

APP = os.path.join(HERE, "..", "data", "app")
AGO = "https://services%s.arcgis.com/%s/arcgis/rest/services/%s"
# the most a county's largest and smallest districts may differ, as a share of
# the even share of its 2020 census population (THE CENSUS CHECK above)
MAX_RANGE = 10.0
KEET = ("a copy of the county's commission districts that Keet Consulting Services, "
        "a private firm that keeps the county's voter address files, publishes; no county "
        "office publishes a map of them")

SOURCES = (
    cwm.Source("01073",  # Jefferson: covers 100.0%, 0.0% outside
               "https://jccgis.jccal.org/server/rest/services/Basemap/"
               "County_Commission_Districts/MapServer/0",
               "CommissionID", r"([1-5])", records=5, covers=95.0, outside=5.0,
               drawn_from="Jefferson County's own map of its commission districts, kept by "
                          "its board of registrars"),
    cwm.Source("01097",  # Mobile: covers 100.0%, 0.0% outside
               AGO % ("2", "dJHAcAx6kccDBtM6",
                      "Political_Boundaries_of_Mobile_County/FeatureServer/8"),
               "DISTRICT", r"([1-3])", records=3, covers=95.0, outside=5.0,
               drawn_from="the Mobile County Commission's own map of its districts"),
    cwm.Source("01089",  # Madison: covers 100.0%, 0.0% outside
               AGO % ("3", "x30BNDiAn8ea61Vv", "Commission_2024/FeatureServer/0"),
               "district", r"D([1-6])", records=6, covers=95.0, outside=5.0,
               drawn_from="Madison County's own map of its commission districts"),
    cwm.Source("01081",  # Lee: covers 100.0%, 0.0% outside
               AGO % ("5", "swomwLs3iGyK80EW", "ElectionDistricts_Public/FeatureServer/1"),
               "districtid", r"CC00([1-5])", records=5, covers=95.0, outside=5.0,
               where="electedoffice='County Commissioner'",
               drawn_from="the Lee County Commission's own map of its districts"),
    cwm.Source("01051",  # Elmore: covers 100.0%, 0.0% outside
               AGO % ("9", "F8Xig6Pjld0x0gpn",
                      "Elmore_County_Commission_District_Map_2022_WFL1/FeatureServer/1"),
               "DISTRICT", r"([1-5])", records=5, covers=95.0, outside=5.0,
               drawn_from="Elmore County's own map of its commission districts"),
    cwm.Source("01045",  # Dale: covers 100.0%, 0.0% outside
               AGO % ("1", "zy9BjwmbzZfnd8kx", "AL26_VAM_Layers_gdb/FeatureServer/2"),
               "CountyComm_Dist", r"CC00([1-4])", records=4, covers=95.0, outside=5.0,
               drawn_from=KEET),
)
DRAWN = {s.geoid for s in SOURCES}


def county_outlines(spec):
    """The Census Bureau's outline of each drawn county, from the County
    layer's own file, so the test needs no fetch."""
    from shapely.geometry import shape  # noqa: PLC0415  (build-time only)
    with open(os.path.join(APP, "state-counties.json"), encoding="utf-8") as fh:
        feats = json.load(fh)["features"]
    out = {}
    for f in feats:
        p = f["properties"]
        if p["GEOID"] in DRAWN:
            if p["NAME"] != spec.cities[p["GEOID"]]["name"]:
                cwm.fail(spec, "the county file names %s %r and the seats file %r"
                         % (p["GEOID"], p["NAME"], spec.cities[p["GEOID"]]["name"]))
            out[p["GEOID"]] = shape(f["geometry"]).buffer(0)
    missing = sorted(DRAWN - set(out))
    if missing:
        cwm.fail(spec, "the county file has no outline for %s" % ", ".join(missing))
    return out


def census_check(spec, feats):
    """THE CENSUS CHECK: each county's 2020 census people, district by district."""
    from shapely.geometry import Point, shape  # noqa: PLC0415  (build-time only)
    from shapely.prepared import prep  # noqa: PLC0415
    problems = []
    for geoid in sorted(DRAWN):
        mine = [f for f in feats if f["properties"]["geoid"] == geoid]
        shapes = [(f["properties"]["label"], prep(shape(f["geometry"]).buffer(0)))
                  for f in mine]
        with open(os.path.join(APP, "population", geoid + ".json"), encoding="utf-8") as fh:
            pop = json.load(fh)
        people = {label: 0 for label, _ in shapes}
        nowhere = twice = 0
        for x, y, n in pop["points"]:
            pt = Point(x, y)
            hits = [label for label, g in shapes if g.covers(pt)]
            if not hits:
                nowhere += n
            else:
                twice += n if len(hits) > 1 else 0
                people[hits[0]] += n
        even = float(pop["population"]) / len(shapes)
        spread = 100.0 * (max(people.values()) - min(people.values())) / even
        name = spec.cities[geoid]["name"]
        print("  %-20s 2020 census people per district differ by %.2f%% (%s)"
              % (name, spread, ", ".join("%s %d" % (k, people[k]) for k in sorted(people))))
        if spread > MAX_RANGE:
            problems.append("%s's districts hold from %d to %d of the 2020 census's people, "
                            "%.2f%% of the even share apart, and the builder allows %.1f%%: "
                            "is this the map in force?" % (name, min(people.values()),
                                                           max(people.values()), spread,
                                                           MAX_RANGE))
        if nowhere or twice:
            problems.append("%s: %d of the 2020 census's people are in no district and %d in "
                            "two" % (name, nowhere, twice))
    return problems


def undrawn():
    """Every county with a seat its district's voters elect that no source here draws."""
    return {g: why for g, why in commissioners.undrawn(drawn=DRAWN).items()}


SPEC = cwm.Spec(
    tag="al",
    label="build_al_commission_districts",
    user_agent="districtry/1.0 (+https://districtry.com/al/)",
    seats_file="al-county-commission-seats.json",
    out_file="al-commission-districts.json",
    sources=SOURCES,
    undrawn=undrawn(),
    outlines=county_outlines,
    outlines_from="al/data/app/state-counties.json (the Census Bureau's county outlines)",
    nouns=("county", "counties"),
    card_noun="county commission district card",
    extra_check=census_check,
    # Each the point of District 1 furthest inside its largest part, 3.7 km or
    # more from every district line; the district given is the one the
    # county's own layer answered when asked about the point on 2026-12-03.
    inside=(
        (-86.90324, 33.56628, "01073-1", "a point in Jefferson County"),
        (-88.05959, 31.05599, "01097-1", "a point in Mobile County"),
        (-86.51424, 34.90500, "01089-1", "a point in Madison County"),
        (-85.57678, 32.66337, "01081-1", "a point in Lee County"),
        (-86.34356, 32.68408, "01051-1", "a point in Elmore County"),
        (-85.70853, 31.53746, "01045-1", "a point in Dale County"),
    ),
    # the State Capitol, in Montgomery County, whose map is not drawn
    outside=(
        (-86.30091, 32.37771, "the State Capitol, in Montgomery County, which is not drawn"),
    ),
)

if __name__ == "__main__":
    cwm.main(SPEC, __doc__)
