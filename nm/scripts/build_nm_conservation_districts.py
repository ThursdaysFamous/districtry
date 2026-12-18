#!/usr/bin/env python3
"""
Build nm/data/app/nm-conservation-districts.json: New Mexico's 47 soil and
water conservation districts, from the Secretary of State's map of special
districts.

    python3 nm/scripts/build_nm_conservation_districts.py            # fetch, check, write
    python3 nm/scripts/build_nm_conservation_districts.py --check    # offline
    python3 nm/scripts/build_nm_conservation_districts.py --watch    # has the layer changed?

The work is scripts/published_district_layers.py, which other builders share;
this file says where the layer is, how to read one record and what to expect.
Each district's elected supervisors come from a separate file with a separate
source, built by nm/scripts/build_nm_conservation_supervisors.py from the
Secretary of State's election results, and that builder reads this file to
know which districts are drawn.

WHAT A SOIL AND WATER CONSERVATION DISTRICT IS. An independent subdivision of
state government under the Soil and Water Conservation District Act
(73-20-25 to 73-20-48 NMSA 1978), in the words of the Department of
Agriculture's page on the districts. The Department's Supervisor Handbook
(2020, read 2026-11-30) says each board has five elected supervisors
(positions 1 to 4 must live and own land in the district, position 5 need only
live there), elected for four-year terms, and two more appointed by the Soil
and Water Conservation Commission for one-year terms (positions 6 and 7). It
is the "special districts the state's own law creates" level of the fleet's
done standard (docs/DONE_STANDARD.md, entry 12).

THE SOURCE. Layer 20, "Soil & Water Conservation Districts", of the
NMSOS_Special map service the Earth Data Analysis Center at the University of
New Mexico runs for the Secretary of State; the Secretary's Political
Subdivisions web map (item 9790b79e1c1646729b370b9b3de70747) draws its
"Special Districts" from this service (read 2026-11-30). The layer's own
description says the boundaries "were digitized from legal desciptions based
on Public Land Survey System descriptions by New Mexico State University,
Spatial Applications Research Center under contract with New Mexico
Department of Agriculture", and that the file holds forty-seven districts.
47 records when read on 2026-11-30, one per district, every one edited
2018-07-12 except Guadalupe (2021-09-15). The layer carries a field naming
staff; it is never requested (out_fields is NAME alone).

TWO DISTRICTS' RINGS ARE NESTED WRONGLY IN THE EXPORT, SO THEY ARE REBUILT
(repair=True). Read on 2026-11-30: Carrizozo comes as a four-point shell with no
area holding two "holes" that are in fact its two pieces of ground (4,254 km2
and 37 km2, neither inside the other), and Upper Hondo's main ring intersects
itself at (-105.3605, 33.3056), with the same area (4,023.6 km2) before and
after the rebuild. The app reads rings even-odd, so it
answers both correctly as published, but mapshaper reads the nesting literally:
the first build drew Carrizozo agreeing with the source at 48.5% of points.
Each district is now rebuilt from its own rings as valid polygons before
simplifying, and the shared builder holds the rebuilt shape to answering 400
sampled points exactly as the app answers the raw rings; the drawn file then
agrees with the source at 99.99% of points (lowest district 99.75%).

EDGEWOOD IS NOW CENTRAL TRI-COUNTY (RENAMED). The Soil and Water Conservation
Commission's approved minutes of 18 June 2024, item 6, record the Edgewood
district's resolution to change its name to Central Tri-County Soil and
Water Conservation District, "not their boundaries", approved by the
commissioners present. The map still says Edgewood; the card uses the new
name, and the 2025 election results use it too.

THE DISTRICTS DO NOT COVER THE STATE, and two lines overlap in places,
measured on the 2026-11-30 fetch (covers_most_of_the_state holds the
measurement): 200 points sampled inside each of the 33 counties land in a
district 94.85% of the time. Of 20,000 points sampled over the state, 1,362
lie in no district, 647 of them on tribal land as this app draws it (the
Department's page says the districts "encompass the majority of New
Mexico's land area"); most of the rest are in Otero, Sierra and Socorro
counties. The lines were digitized district by district, so neighbouring
districts overlap in slivers: 38.7 km2 in all across 51 pairs, the largest
11.5 km2 between Cuba and San Juan (shapely, on an equal-area projection).
A point in an overlap gets both districts on its card, which says so.
TOWNS: 60 points sampled inside each of the state's 105 Census places
(TIGERweb, 2026-11-30) put 23 of them less than 90% inside a district and two
wholly outside (House and Vaughn); most of Alamogordo, Santa Fe (the Capitol
among it), Tucumcari and Santa Rosa is in no district on the map. Nothing read
says whether those holes are where the districts' lines run, so the map is
drawn as published and the empty card names these places.

THE TERMS. The layer and its service state no licence, no access terms and no
copyright line (read 2026-11-30). An unstated licence is silence, not a
grant, and the layer is the Secretary of State's own publication.
"""

import os
import random
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts"))
import json  # noqa: E402
import published_district_layers as psb  # noqa: E402
import statewide_precincts as sp  # noqa: E402

LAYER = "https://edacarcweb.unm.edu/arcgis/rest/services/SOS/NMSOS_Special/MapServer/20"
COUNTIES_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..",
                             "data", "app", "state-counties.json")

# the map's name -> the district's name now (Commission minutes, 18 June 2024)
RENAMED = {"Edgewood": "Central Tri-County"}

COVER_SAMPLES = 200
COVER_MIN_ALL = 94.0
COVER_MIN_COUNTY = 90.0
# counties the map leaves partly uncovered (tribal land, the missile range),
# and the share each must still reach: about five points under the 2026-11-30
# measurement
COVER_EXCEPTIONS = {
    "San Juan County": 55.0,     # 60.0 measured
    "Sierra County": 73.0,       # 78.0
    "Otero County": 80.0,        # 85.5
    "McKinley County": 81.0,     # 86.0
    "Socorro County": 82.0,      # 87.5
    "Los Alamos County": 84.0,   # 89.5
    "Cibola County": 85.0,       # 90.0
    "Lincoln County": 85.0,      # 90.0
    "Luna County": 86.0,         # 91.0
}
# points of the county sample that may land in two districts (1 of 6,600 measured)
MAX_IN_TWO = 5


def tidy(text):
    return " ".join(str(text).split()) if text is not None else ""


def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def read(props):
    name = tidy(props.get("NAME"))
    if not name:
        psb.fail(SPEC, "a record carries no NAME; read the layer again")
    name = RENAMED.get(name, name)
    label = name + " Soil and Water Conservation District"
    return {"key": slug(name), "label": label}


def covers_most_of_the_state(feats):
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
    if two > MAX_IN_TWO:
        psb.fail(SPEC, "%d of %d points inside the state land in two districts (at most %d "
                 "measured as slivers)" % (two, total, MAX_IN_TWO))
    rows.sort()
    print("coverage: %d of %d points (%.2f%%) in a district, %d in two; lowest %s"
          % (covered, total, pct_all, two, ", ".join("%s %.1f%%" % (nm, p) for p, nm in rows[:4])))


SPEC = psb.Spec(
    tag="nm",
    label="build_nm_conservation_districts",
    layer=LAYER,
    user_agent="districtry/1.0 (+https://districtry.com/nm/)",
    out_fields="NAME",
    expect=47,
    expect_groups=47,
    read=read,
    out_file="nm-conservation-districts.json",
    group="key",
    group_nouns=("district", "districts"),
    card_noun="conservation district card",
    interval="4",
    measure_field="Shape_Area",
    extra_check=covers_most_of_the_state,
    repair=True,
    card_claims=(
        "the Secretary of State's map of special districts",
        "most of Alamogordo and Santa Fe",
    ),
    inside=(
        (-105.9234, 35.0418, "central-tri-county", "north-east of Moriarty"),
        (-106.6504, 35.0844, "ciudad", "the centre of Albuquerque"),
        (-106.7800, 32.3200, "dona-ana", "the centre of Las Cruces"),
        (-104.5230, 33.3943, "chaves", "the centre of Roswell"),
        (-108.2187, 36.7281, "san-juan", "the centre of Farmington"),
    ),
    outside=(
        (-105.93964, 35.68226, "the State Capitol in Santa Fe"),
        (-105.9603, 32.8995, "the centre of Alamogordo"),
        (-106.4500, 33.2500, "a part of Sierra County in no district"),
    ),
)

if __name__ == "__main__":
    psb.main(SPEC, __doc__)
