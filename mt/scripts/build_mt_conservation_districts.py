#!/usr/bin/env python3
"""
Build mt/data/app/mt-conservation-districts.json: Montana's 58 conservation
districts, from the Department of Natural Resources and Conservation's map of
them.

    python3 mt/scripts/build_mt_conservation_districts.py            # fetch, check, write
    python3 mt/scripts/build_mt_conservation_districts.py --check    # offline
    python3 mt/scripts/build_mt_conservation_districts.py --watch    # has the layer changed?

The work is scripts/published_district_layers.py, which other builders share;
this file says where the layer is, how to read one record and what to expect.
Each district's board comes from a separate file with a separate source, built
by mt/scripts/build_mt_conservation_boards.py from the department's
Conservation District Directory, and that builder reads this file to know which
districts are drawn.

WHAT A CONSERVATION DISTRICT IS. A unit of local government under the
Conservation Districts Act, Title 76, chapter 15 of the Montana Code
Annotated. Its governing body is five supervisors elected at the general
election for four-year terms, and where an incorporated city or town lies
wholly inside the district, two more supervisors appointed by the governing
bodies of those cities and towns ("urban supervisors"); a district may
instead be reorganized to seven elected supervisors (MCA 76-15-311, 76-15-305
and 76-15-312, read 2026-11-30 from the Legislature's copy of the 2025 code).
A vacancy in an elected seat is filled by the other supervisors until the
next election. It is the "special districts the state's own law creates"
level of the fleet's done standard (docs/DONE_STANDARD.md, entry 12).

THE SOURCE. "Conservation District Boundaries", layer 2 of the department's
CARDD_Administrative map service (its Conservation and Resource Development
Division). 59 records when read on 2026-11-30: the 58 districts and one more
for Yellowstone National Park, which is in no district and is skipped here.
Every district is one record.

THE NAMES ON THE MAP ARE OLDER THAN THE DIRECTORY'S, and the card uses the
directory's (RENAMED). Two districts carry names the department's 2026
directory does not use:
  * "Cascade Conservation District" is the directory's High Plains
    Conservation District: its office is in Great Falls, the seat of Cascade
    County, and its staff's e-mail addresses are at cascadecd.com, and the
    directory lists no other district there.
  * "Deer Lodge County Conservation District" is the directory's Deer Lodge
    Valley Conservation District: the map's district contains both Anaconda
    (Deer Lodge County's seat) and the city of Deer Lodge, where the
    directory puts the Deer Lodge Valley district's office, and the directory
    lists no other district for either place (point checks on 2026-11-30).
  The other names differ from the directory's only in "County" or "&"
  ("Lake County" against "Lake", "Lewis and Clark" against "Lewis & Clark"),
  and the board builder matches them by that.

THE DISTRICTS DO NOT COVER THE STATE, measured on the 2026-11-30 fetch with
200 points sampled inside each county (covers_part_of_the_state, which holds
the measurement) and 60 inside each incorporated place on the Census
Bureau's TIGERweb map: 99.15% of the county points land in a district, none
in two; about a third of Custer County is in none (68.5% covered, a spread of
land the county's own election-district map, on the State Library's
service, also leaves out), and Yellowstone National Park, the map's 59th
record, is in none. 39 of the 126 cities and towns are less than 90% inside
a district, nine of them wholly outside (Glasgow and Colstrip among them),
and the centres of Billings, Missoula, Great Falls, Helena, Bozeman and
Kalispell are in no district (the points in `outside`). The act allows a
city to lie only partly inside a district (MCA 76-15-311(3)), so the map is
drawn as published and the card's empty note names these places.

THE TERMS. The layer and its service state no licence, no access terms and no
copyright line (read 2026-11-30); the URL field of every record points at the
department's own directory page. An unstated licence is silence, not a grant,
and the layer is the department's own publication of the districts it
oversees.
"""
import os
import random
import re
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts"))
import json  # noqa: E402
import published_district_layers as psb  # noqa: E402
import statewide_precincts as sp  # noqa: E402

LAYER = ("https://gis.dnrc.mt.gov/arcgis/rest/services/CARDD/"
         "CARDD_Administrative/MapServer/2")
COUNTIES_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..",
                             "data", "app", "state-counties.json")
SKIPPED = "Yellowstone National Park"
# the map's name -> the name the department's 2026 directory gives the district
RENAMED = {
    "Cascade Conservation District": "High Plains Conservation District",
    "Deer Lodge County Conservation District": "Deer Lodge Valley Conservation District",
}
COVER_SAMPLES = 200
COVER_MIN_ALL = 99.0
COVER_MIN_COUNTY = 94.0
# counties the map leaves partly uncovered, and the share each must still reach
COVER_EXCEPTIONS = {"Custer County": 65.0}


def tidy(text):
    return " ".join(str(text).split()) if text is not None else ""


def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def read(props):
    name = tidy(props.get("DISTRICT_NAME"))
    if name == SKIPPED:
        return None
    if not name.endswith(" Conservation District"):
        psb.fail(SPEC, "the map names a district %r, which is not '<name> Conservation "
                 "District'; read it again" % name)
    label = RENAMED.get(name, name)
    return {"key": slug(label), "label": label}


def covers_part_of_the_state(feats):
    if any(f.get("geometry") is None for f in feats):
        return
    with open(COUNTIES_FILE, encoding="utf-8") as fh:
        counties = json.load(fh)["features"]
    index = psb.Index(feats)
    rng = random.Random(2026)
    total = covered = two = 0
    rows = []
    for c in sorted(counties, key=lambda f: f["properties"]["GEOID"]):
        geom = c["geometry"]
        bb = sp.bbox(geom)
        n = hit = tries = 0
        while n < COVER_SAMPLES and tries < COVER_SAMPLES * 60:
            tries += 1
            pt = (rng.uniform(bb[0], bb[2]), rng.uniform(bb[1], bb[3]))
            if not sp.point_in_geometry(pt, geom):
                continue
            n += 1
            hits = index.at(pt)
            hit += bool(hits)
            two += len(hits) > 1
        pct, name = 100.0 * hit / n, c["properties"]["NAME"]
        rows.append((pct, name))
        need = COVER_EXCEPTIONS.get(name, COVER_MIN_COUNTY)
        if pct < need:
            psb.fail(SPEC, "only %.1f%% of points inside %s land in a conservation district "
                     "(need %.1f%%)" % (pct, name, need))
        total += n
        covered += hit
    pct_all = 100.0 * covered / total
    if pct_all < COVER_MIN_ALL:
        psb.fail(SPEC, "only %.2f%% of points inside the state land in a conservation "
                 "district (need %.1f%%)" % (pct_all, COVER_MIN_ALL))
    if two:
        psb.fail(SPEC, "%d of %d points inside the state land in two districts" % (two, total))
    rows.sort()
    print("coverage: %d of %d points (%.2f%%) in a district, none in two; lowest %s"
          % (covered, total, pct_all, ", ".join("%s %.1f%%" % (nm, p) for p, nm in rows[:4])))


SPEC = psb.Spec(
    tag="mt",
    label="build_mt_conservation_districts",
    layer=LAYER,
    user_agent="districtry/1.0 (+https://districtry.com/mt/)",
    out_fields="DISTRICT_NAME",
    expect=58,
    expect_groups=58,
    read=read,
    out_file="mt-conservation-districts.json",
    group="key",
    group_nouns=("district", "districts"),
    card_noun="conservation district card",
    interval="4",
    measure_field="Shape.STArea()",
    skipped_records=1,
    extra_check=covers_part_of_the_state,
    card_claims=(
        "Department of Natural Resources and Conservation's map of conservation districts",
        "the centres of Billings, Missoula, Great Falls, Helena, Bozeman and Kalispell",
    ),
    inside=(
        # Anaconda and the city of Deer Lodge are both in the map's "Deer Lodge
        # County" district, which the directory calls Deer Lodge Valley
        (-112.9420, 46.1285, "deer-lodge-valley-conservation-district", "Anaconda"),
        (-112.7334, 46.3958, "deer-lodge-valley-conservation-district", "the city of Deer Lodge"),
        (-108.7000, 45.8000, "yellowstone-conservation-district", "west of Billings"),
    ),
    outside=(
        (-108.5007, 45.7833, "the centre of Billings"),
        (-113.9940, 46.8721, "the centre of Missoula"),
        (-111.3008, 47.5053, "the centre of Great Falls"),
        (-112.0185, 46.5857, "the State Capitol in Helena"),
        (-111.0429, 45.6793, "the centre of Bozeman"),
        (-114.3129, 48.1920, "the centre of Kalispell"),
        (-106.6367, 48.1969, "the centre of Glasgow"),
        (-105.7262, 46.7964, "the part of Custer County in no district"),
    ),
)

if __name__ == "__main__":
    psb.main(SPEC, __doc__)
