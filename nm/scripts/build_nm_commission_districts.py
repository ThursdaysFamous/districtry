#!/usr/bin/env python3
"""
Build nm/data/app/nm-commission-districts.json: the districts New Mexico's
county commissioners are elected from, from the Secretary of State's map of
political districts.

    python3 nm/scripts/build_nm_commission_districts.py            # fetch, check, write
    python3 nm/scripts/build_nm_commission_districts.py --check    # offline
    python3 nm/scripts/build_nm_commission_districts.py --watch    # has the layer changed?

The work is scripts/published_district_layers.py, which other builders share;
this file says where the layer is, how to read one record and what to expect.

WHAT IS DRAWN. Layer 4, "County Commission District (CCD)", of the
NMSOS_Political map service the Earth Data Analysis Center at the University
of New Mexico runs for the Secretary of State: 110 records on 2026-11-30, for
26 of the state's 33 counties, each record naming its county (COUNTY) and its
district (DIST_NUM), with the office that supplied it (SOURCE) and the date it
was last edited (DATE_EDIT, July 2021 to March 2024). Catron, Colfax, Harding,
Hidalgo, Mora, San Miguel and Sierra counties are not on the map.

SIX RECORDS ARE SKIPPED. Los Alamos and Union counties each come as one record
numbered 0 whose SOURCE reads "No County Commission District Boundaries.
Council Members operate \"at large\"." A district numbered 0 would be the
whole county, which the County layer already draws. De Baca County comes as
four districts, but its board has three seats: the 2022 general filled
Districts 1 and 2 and the 2024 general one seat at large (Secretary of State's
Election Statistics Data Hub, read 2026-11-30), so the map does not describe
the board that sits and its four records are left out until the two agree.

McKINLEY COMES TWICE. Its three districts are each published as two records
with the same number and the same area, so each pair is joined into one
district (three further parts).

THE TERMS. The layer and the service state no licence, no access terms and no
copyright line (read 2026-11-30). An unstated licence is silence, not a
grant, and the map is the Secretary of State's own publication.
"""

import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts"))
import published_district_layers as psb  # noqa: E402

LAYER = "https://edacarcweb.unm.edu/arcgis/rest/services/SOS/NMSOS_Political/MapServer/4"

# the map's spelling -> the county's name
NAMES = {"Dona Ana": "Doña Ana"}
# districts per county on the map, read 2026-11-30
DISTRICTS = {
    "Bernalillo": 5, "Chaves": 5, "Cibola": 5, "Curry": 5, "Dona Ana": 5,
    "Eddy": 5, "Grant": 5, "Guadalupe": 3, "Lea": 5, "Lincoln": 5, "Luna": 3, "McKinley": 3,
    "Otero": 3, "Quay": 3, "Rio Arriba": 3, "Roosevelt": 5, "San Juan": 5, "Sandoval": 5,
    "Santa Fe": 5, "Socorro": 5, "Taos": 5, "Torrance": 3, "Valencia": 5,
}
AT_LARGE = ("Los Alamos", "Union")
# on the map, but not the board that sits (see SIX RECORDS ARE SKIPPED)
NOT_THE_BOARD = {"De Baca": 4}


def tidy(text):
    return " ".join(str(text).split()) if text is not None else ""


def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def read(props):
    county, num = tidy(props.get("COUNTY")), props.get("DIST_NUM")
    if num == 0 and county in AT_LARGE:
        return None
    if county in NOT_THE_BOARD and num in range(1, NOT_THE_BOARD[county] + 1):
        return None
    if county not in DISTRICTS:
        psb.fail(SPEC, "a record names county %r, which the map did not carry on 2026-11-30; "
                 "read the layer and add it to DISTRICTS" % county)
    if not isinstance(num, int) or not 1 <= num <= DISTRICTS[county]:
        psb.fail(SPEC, "%s: a record numbered %r, outside 1 to %d" % (county, num, DISTRICTS[county]))
    name = NAMES.get(county, county) + " County"
    return {"key": "%s-%d" % (slug(county), num), "county": name, "seat": num,
            "label": "%s Commission District %d" % (name, num)}


def every_district_once(feats):
    for county, want in DISTRICTS.items():
        name = NAMES.get(county, county) + " County"
        got = sorted(f["properties"]["seat"] for f in feats if f["properties"]["county"] == name)
        if got != list(range(1, want + 1)):
            psb.fail(SPEC, "%s: districts %r on the map, expected 1 to %d" % (name, got, want))


SPEC = psb.Spec(
    tag="nm",
    label="build_nm_commission_districts",
    layer=LAYER,
    user_agent="districtry/1.0 (+https://districtry.com/nm/)",
    out_fields="COUNTY,DIST_NUM",
    expect=sum(DISTRICTS.values()),
    expect_groups=len(DISTRICTS),
    read=read,
    out_file="nm-commission-districts.json",
    group="county",
    group_nouns=("county", "counties"),
    card_noun="county commission district card",
    interval="4",
    measure_field="Shape_Area",
    skipped_records=len(AT_LARGE) + sum(NOT_THE_BOARD.values()),
    multipart_records=3,
    required=("key", "county", "seat", "label"),
    extra_check=every_district_once,
    repair=True,
    card_claims=(
        "the Secretary of State's map of county commission districts",
    ),
)

if __name__ == "__main__":
    psb.main(SPEC, __doc__)
