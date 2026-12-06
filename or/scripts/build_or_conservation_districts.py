#!/usr/bin/env python3
"""
Build or/data/app/or-conservation-districts.json: the zones of Oregon's 45
soil and water conservation districts, from the Department of Agriculture's
map of them.

    python3 or/scripts/build_or_conservation_districts.py            # fetch, check, write
    python3 or/scripts/build_or_conservation_districts.py --check    # offline
    python3 or/scripts/build_or_conservation_districts.py --watch    # has the layer changed?

The work is scripts/published_district_layers.py, which other builders share;
this file says where the layer is, how to read one record and what to expect.
Each district's directors come from a separate file with a separate source,
built by or/scripts/build_or_conservation_directors.py from the department's
SWCD Directory, and that builder reads this file to know which districts and
zones are drawn.

WHAT A DISTRICT IS. A soil and water conservation district under ORS chapter
568, governed by five or seven directors: two at large and one for each zone
the department draws in the district. A zone director must live in the zone,
and every elector in the district votes for every zone's director (ORS
568.560, read 2026-12-06 at oregon.public.law, which reproduces the Oregon
Revised Statutes). It is the "special districts the state's own law creates"
level of the fleet's done standard (docs/DONE_STANDARD.md, entry 12).

THE SOURCE. "Soil Water Conservation District Zones ODA_WM", layer 0 of the
department's Framework map service ODA_AdminBounds_SoilWaterConservationDistrict_Zones
on maps.oda.oregon.gov. Read 2026-12-06: 188 records, each one zone of one
district (fields SWCD_Name and Zone), 45 districts. The service answered 500
(an ArcGIS "Application Error" page) to every read from 03:30 to 21:06 UTC on
2026-11-30 and answered again on 2026-12-06. Its Directors field holds names
and is never read: the card's names come from the directory.

WHAT IS SKIPPED AND WHAT IS JOINED. Two records are "Linn SWCD - Exculsion
Area" and "Marion SWCD - Exculsion Area" (the map's spelling), zone 0: 200
points sampled inside each fall in no zone of any district, so they mark land
the map leaves out of every district, and they are skipped (the points in
`outside` hold one each). Clatsop's zone 2 is two records, joined as one zone.

TWO NAMES ARE MISSPELLED ON THE MAP (RENAMED): "Clastop SWCD" is Clatsop, and
"Fork Rock/Silver Lake SWCD" is the directory's "Ft. Rock/Silver Lake SWCD",
Fort Rock. The card names each district in full, "Soil and Water Conservation
District" for the map's "SWCD".

WHO IS IN NO DISTRICT, measured with the app's own 2020 census block points
(or/data/app/population, one point per populated block) on the 2026-12-06
fetch and again on the drawn file, which agree: 4,214,908 of Oregon's
4,237,256 people (99.47%) are in a zone and nobody is in two. In no zone:
14,777 in Marion County and 4,139 in Linn County, nearly all in the two
excluded areas; 3,356 in Multnomah County, in parts of Portland and
Gresham where the map draws neither the East nor the West Multnomah district
(Portland and Gresham as TIGERweb's incorporated places named the two points
in `outside` on 2026-12-06); and 18 in Clatsop, 19 in
Columbia, 36 in Malheur and 3 in Wasco, at the map's edges. The State
Capitol is in Marion's zone 3, Portland City Hall in West Multnomah's zone 5
and the centre of Eugene in Upper Willamette's zone 2 (the points in
`inside`, Salem, Portland and Eugene as TIGERweb named them).

THE TERMS. Both items for the layer on ArcGIS Online (4f42c3f97964416f9c5b25116678ac9d,
owner Oregon_ODA, and 98678f18c77a44e187343ccfd3427088, owner OR_FRAMEWORK)
state the licence "Public" or say the product is for informational purposes,
and add: "This is a cartographic representation of the SWCD zones. It is not
the legal description of the zones." The card says so.
"""
import os
import re
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts"))
import json  # noqa: E402
import published_district_layers as psb  # noqa: E402
import statewide_precincts as sp  # noqa: E402

LAYER = ("https://maps.oda.oregon.gov/arcgis/rest/services/Framework/"
         "ODA_AdminBounds_SoilWaterConservationDistrict_Zones/MapServer/0")
COUNTIES_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..",
                             "data", "app", "state-counties.json")
EXCLUDED = " - Exculsion Area"
# the map's spelling -> the district's name
RENAMED = {
    "Clastop SWCD": "Clatsop SWCD",
    "Fork Rock/Silver Lake SWCD": "Fort Rock/Silver Lake SWCD",
}
POPULATION_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..",
                              "data", "app", "population")
# county -> the most 2020 census people the map may leave in no zone: what the
# 2026-12-06 fetch and the drawn file both measure (see the docstring); every
# other county must have nobody outside a zone
NOWHERE_MAX = {"41007": 18, "41009": 19, "41043": 4139, "41045": 36, "41047": 14777,
               "41051": 3356, "41065": 3}


def tidy(text):
    return " ".join(str(text).split()) if text is not None else ""


def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def read(props):
    name = tidy(props.get("SWCD_Name"))
    if name.endswith(EXCLUDED):
        return None
    name = RENAMED.get(name, name)
    if not name.endswith(" SWCD"):
        psb.fail(SPEC, "the map names a district %r, which is not '<name> SWCD'; read it "
                 "again" % name)
    zone = props.get("Zone")
    if str(zone) not in ("1", "2", "3", "4", "5"):
        psb.fail(SPEC, "%s has a zone %r; the act's boards have at most five zones" % (name, zone))
    full = name[:-len(" SWCD")] + " Soil and Water Conservation District"
    district = slug(name[:-len(" SWCD")])
    return {"key": "%s-%s" % (district, zone), "district": district, "districtName": full,
            "zone": int(zone), "label": "%s, zone %s" % (full, zone)}


def covers_the_state(feats):
    """Every populated 2020 census block (one point per block, the app's own
    population files) placed in the zone holding it: nobody may be in two
    zones, and nobody outside a zone beyond NOWHERE_MAX."""
    if any(f.get("geometry") is None for f in feats):
        return
    index = psb.Index(feats)
    total = nowhere = 0
    rows = []
    for name in sorted(os.listdir(POPULATION_DIR)):
        if not re.match(r"^41\d{3}\.json$", name):
            continue
        with open(os.path.join(POPULATION_DIR, name), encoding="utf-8") as fh:
            pop = json.load(fh)
        out = two = 0
        for x, y, n in pop["points"]:
            hits = index.at((x, y))
            out += 0 if hits else n
            two += n if len(hits) > 1 else 0
        if two:
            psb.fail(SPEC, "%d of %s's 2020 census people fall in two zones" % (two, pop["name"]))
        if out > NOWHERE_MAX.get(pop["county"], 0):
            psb.fail(SPEC, "%d of %s's 2020 census people fall in no zone; the builder allows "
                     "%d" % (out, pop["name"], NOWHERE_MAX.get(pop["county"], 0)))
        if out:
            rows.append("%s %d" % (pop["name"], out))
        total += pop["population"]
        nowhere += out
    print("coverage: %d of %d people (%.2f%%) in a zone, none in two; in no zone: %s"
          % (total - nowhere, total, 100.0 * (total - nowhere) / total, ", ".join(rows)))


SPEC = psb.Spec(
    tag="or",
    label="build_or_conservation_districts",
    layer=LAYER,
    user_agent="districtry/1.0 (+https://districtry.com/or/)",
    out_fields="SWCD_Name,Zone",
    expect=185,
    expect_groups=45,
    read=read,
    out_file="or-conservation-districts.json",
    group="district",
    group_nouns=("district", "districts"),
    card_noun="conservation district card",
    interval="4",
    measure_field="Shape.STArea()",
    skipped_records=2,
    multipart_records=1,
    extra_check=covers_the_state,
    card_claims=(
        "Oregon Department of Agriculture's map of districts and zones",
        "not their legal description",
    ),
    inside=(
        (-123.0302, 44.9386, "marion-3", "the State Capitol in Salem"),
        (-122.6790, 45.5150, "west-multnomah-5", "Portland City Hall"),
        (-123.0868, 44.0521, "upper-willamette-2", "the centre of Eugene"),
    ),
    outside=(
        (-122.7648, 45.1863, "the area the map excludes from the Marion district"),
        (-122.5069, 44.4144, "the area the map excludes from the Linn district"),
        (-122.6837, 45.6143, "a part of Portland"),
        (-122.4700, 45.5600, "a part of Gresham"),
    ),
)

if __name__ == "__main__":
    psb.main(SPEC, __doc__)
