#!/usr/bin/env python3
"""
Build vt/data/app/vt-voting-districts.json: Vermont's municipal voting
districts, every town and city, and the wards of the six that have them, from
the Vermont Center for Geographic Information's statewide layer.

    python3 vt/scripts/build_vt_voting_districts.py            # fetch, check, write
    python3 vt/scripts/build_vt_voting_districts.py --check    # offline
    python3 vt/scripts/build_vt_voting_districts.py --watch    # has the layer changed?

The work is scripts/published_district_layers.py, which other builders share;
this file says where the layer is, how to read one record and what to expect.

WHY THIS IS VERMONT'S PRECINCT LAYER (Adam, 2026-11-30, "Draw split towns'
wards"): nearly every Vermont town votes as one district, so the town is the
answer, and the places that vote by ward are the work. This layer holds both:
one record for each town or city with no wards, and one for each ward of a
place that has them.

THE SOURCE. "VT Data - Vermont Municipal Voting Districts" (ArcGIS item
fae5aad934a74108812dbe8ecd6232d4, owner Services_VCGI), layer 0 of
FS_VCGI_VT_Municipal_Voting_Districts_SP_v1. Its description, read 2026-11-30:
a "Statewide layer of municipal (local) election voting districts (wards) in
Vermont", compiled by VCGI "using best available information from Vermont
Municipalities and the Vermont Secretary of State", "Current as of June 2023".
The layer's data was last edited 2023-06-28. 268 records for 247 towns and
cities when read: HASWARDS is "Yes" on the 27 wards of Burlington (8, drawn
2023), Saint Albans City (6, 2022), Rutland City (4, 2022), Montpelier (3,
2013), Barre City (3, 2017) and Brattleboro (3 districts numbered 7 to 9,
2022), "No" on 239 towns, and "Single" on Barre Town and Vergennes, which the
NOTES field says have "only one town-wide ward per correspondence with Town
Clerk, October 2022" and are read as one district. The description says nine
unincorporated places were left out (Somerset, Glastenbury, Buels Gore, Warren
Gore, Warner's Grant, Averill, Avery's Gore, Ferdinand and Lewis), whose
residents vote in nearby towns, so a point there gets no district and the
card says so.

THE TERMS. The item's licence field is a disclaimer ("VCGI and the State of
Vermont make no representations of any kind ... with respect to the data") and
names no restriction; its credit line is "Vermont Municipalities". The card
credits VCGI and the municipalities.

COVERAGE, MEASURED 2026-11-30 (covers_the_state): 200 points sampled inside
each of the 14 counties land in a district everywhere except Essex (79.0%:
Lewis, Ferdinand, Averill and the gores), Bennington (93.0%: Glastenbury) and
Windham (97.0%: Somerset), and none lands in two.
"""

import json
import os
import random
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts"))
import published_district_layers as psb  # noqa: E402
import statewide_precincts as sp  # noqa: E402

LAYER = ("https://services1.arcgis.com/BkFxaEFNwHqX3tAw/arcgis/rest/services/"
         "FS_VCGI_VT_Municipal_Voting_Districts_SP_v1/FeatureServer/0")
COUNTIES_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..",
                             "data", "app", "state-counties.json")

# the places that vote by ward when read, and how many wards each has; a
# change here is a redistricting or a new ward map, and is read before it is
# written down
WARDS = {"Burlington": 8, "Saint Albans City": 6, "Rutland City": 4,
         "Montpelier": 3, "Barre City": 3, "Brattleboro": 3}

COVER_SAMPLES = 200
COVER_MIN_ALL = 96.0
COVER_MIN_COUNTY = 99.0
# counties holding the unincorporated places the layer leaves out, and the
# share each must still reach: five points under the 2026-11-30 measurement
COVER_EXCEPTIONS = {
    "Essex County": 74.0,        # 79.0 measured: Lewis, Ferdinand, Averill and the gores
    "Bennington County": 88.0,   # 93.0: Glastenbury
    "Windham County": 92.0,      # 97.0: Somerset
}


def tidy(text):
    return " ".join(str(text).split()) if text is not None else ""


def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def read(props):
    town = tidy(props.get("TOWNREG"))
    has = tidy(props.get("HASWARDS"))
    ward = tidy(props.get("WARD"))
    if not town:
        psb.fail(SPEC, "a record carries no TOWNREG; read the layer again")
    if has not in ("Yes", "No", "Single"):
        psb.fail(SPEC, "%s: HASWARDS is %r, not Yes, No or Single" % (town, has))
    if (has == "Yes") != (town in WARDS):
        psb.fail(SPEC, "%s: HASWARDS is %r, and the builder expects %s; read the layer's "
                 "NOTES and the town's own pages before changing WARDS"
                 % (town, has, "wards" if town in WARDS else "none"))
    if has == "Yes":
        if not ward:
            psb.fail(SPEC, "%s: a ward record carries no WARD" % town)
        return {"key": slug(town + " " + ward), "label": town + " " + ward,
                "town": town, "ward": ward, "wards": WARDS[town]}
    return {"key": slug(town), "label": town, "town": town}


def covers_the_state(feats):
    if any(f.get("geometry") is None for f in feats):
        return
    per_town = {}
    for f in feats:
        p = f["properties"]
        if "ward" in p:
            per_town[p["town"]] = per_town.get(p["town"], 0) + 1
    if per_town != WARDS:
        psb.fail(SPEC, "the wards per place read %r, and the builder expects %r"
                 % (per_town, WARDS))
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
            psb.fail(SPEC, "only %.1f%% of points inside %s land in a voting district "
                     "(need %.1f%%)" % (pct, name, need))
        total += n
        covered += hit
    pct_all = 100.0 * covered / total
    if pct_all < COVER_MIN_ALL:
        psb.fail(SPEC, "only %.2f%% of points inside the state land in a voting district "
                 "(need %.1f%%)" % (pct_all, COVER_MIN_ALL))
    if two:
        psb.fail(SPEC, "%d of %d points inside the state land in two voting districts"
                 % (two, total))
    rows.sort()
    print("coverage: %d of %d points (%.2f%%) in a district, none in two; lowest %s"
          % (covered, total, pct_all, ", ".join("%s %.1f%%" % (nm, p) for p, nm in rows[:4])))


SPEC = psb.Spec(
    tag="vt",
    label="build_vt_voting_districts",
    layer=LAYER,
    user_agent="districtry/1.0 (+https://districtry.com/vt/)",
    out_fields="TOWNREG,HASWARDS,WARD",
    expect=268,
    expect_groups=247,
    read=read,
    out_file="vt-voting-districts.json",
    group="town",
    group_nouns=("town or city", "towns and cities"),
    card_noun="voting district card",
    interval="4",
    measure_field="Shape__Area",
    extra_check=covers_the_state,
    card_claims=(
        "the Vermont Center for Geographic Information",
        "votes as one district",
    ),
    inside=(
        (-73.2121, 44.4759, "burlington-ward-3", "Burlington City Hall"),
        (-72.5809, 44.2623, "montpelier-ward-1", "the State House in Montpelier"),
        (-72.5579, 42.8509, "brattleboro-district-8", "downtown Brattleboro"),
        (-72.9726, 43.6106, "rutland-city-ward-3", "downtown Rutland"),
        (-72.6874, 44.4654, "stowe", "Stowe village, a town with no wards"),
    ),
    # each named by TIGERweb's county subdivisions on 2026-11-30
    outside=(
        (-73.03208, 42.98008, "Glastenbury, an unincorporated town"),
        (-71.74672, 44.81264, "Lewis, an unincorporated town"),
        (-72.94589, 44.20428, "Buels Gore"),
    ),
)

if __name__ == "__main__":
    psb.main(SPEC, __doc__)
