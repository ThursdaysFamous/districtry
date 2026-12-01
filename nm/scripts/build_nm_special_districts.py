#!/usr/bin/env python3
"""
Build nm/data/app/nm-special-districts.json: New Mexico's elected special
districts other than its soil and water conservation districts (those are
build_nm_conservation_districts.py's), from the Secretary of State's map of
special districts.

    python3 nm/scripts/build_nm_special_districts.py            # fetch, check, write
    python3 nm/scripts/build_nm_special_districts.py --check    # offline
    python3 nm/scripts/build_nm_special_districts.py --watch    # have the layers changed?

The work is scripts/published_district_layers.py, which other builders share;
this file says where each layer is, how to read one record and what to expect.
Each district's elected board comes from a separate file with a separate
source, built by nm/scripts/build_nm_special_district_boards.py from the
Secretary of State's election results, and that builder reads this file to
know which districts are drawn.

WHAT IS DRAWN. Every layer of the NMSOS_Special map service the Earth Data
Analysis Center at the University of New Mexico runs for the Secretary of
State that draws a district whose voters elect its board, other than the soil
and water conservation districts: four arroyo flood control districts, two
conservancy districts, six special hospital districts, the Lower Rio Grande
Public Water Works Authority, eleven water and sanitation districts and seven
watershed districts, 31 districts in all, read on 2026-11-30. The service's
other layers are left out: layer 15 (Hospitals_Tax_Districts_2008) answered
every query that day with error 400, and the rest are the conservation
districts, municipal and school districts, and districts whose boards no voter
elects.

FOUR BOARDS ARE ELECTED BY DISTRICT, AND THE MAP DRAWS THOSE DISTRICTS. The
Albuquerque Metropolitan Arroyo Flood Control Authority (5), the Artesia and
Nor-Lea hospital districts (5 each) and the Lower Rio Grande Public Water
Works Authority (7) come as one record per director's or board member's
district, numbered in DIST_NUM; each is drawn as its own district, keyed by
the board and the number, so a card can say which seat the point votes for.
The Middle Rio Grande Conservancy District comes in five records with the
same name and no number, joined into one district here. Every other layer is
one record.

NAMES. A district is named as the Secretary of State's proclamation of the
2025 regular local election names it where it is on that ballot, and
otherwise as the map does, with the map's misspellings corrected (Artesia's
"Disttrict", Pena Blanca and Espanola without their tildes). The
proclamation's names are what the election results the boards come from
call them too.

THE TERMS. The layers and the service state no licence, no access terms and
no copyright line (read 2026-11-30). An unstated licence is silence, not a
grant, and the map is the Secretary of State's own publication.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts"))
import published_district_layers as psb  # noqa: E402
import statewide_precincts as sp  # noqa: E402

SERVICE = "https://edacarcweb.unm.edu/arcgis/rest/services/SOS/NMSOS_Special/MapServer/"

# layer -> (key, kind, name, what one numbered district is called, or None
# for a district drawn whole)
DISTRICTS = {
    1: ("albuquerque-metro-flood", "flood",
        "Albuquerque Metropolitan Arroyo Flood Control Authority", "Director District"),
    2: ("eastern-sandoval-flood", "flood",
        "Eastern Sandoval County Arroyo Flood Control Authority", None),
    3: ("rio-san-jose-flood", "flood", "Rio San Jose Flood Control District", None),
    4: ("southern-sandoval-flood", "flood",
        "Southern Sandoval County Arroyo Flood Control Authority", None),
    6: ("middle-rio-grande-conservancy", "conservancy",
        "Middle Rio Grande Conservancy District", None),
    7: ("pecos-valley-artesian-conservancy", "conservancy",
        "Pecos Valley Artesian Conservancy District", None),
    9: ("artesia-hospital", "hospital", "Artesia Special Hospital District", "Board District"),
    10: ("cibola-general-hospital", "hospital", "Cibola General Hospital District", None),
    11: ("eunice-hospital", "hospital", "Eunice Special Hospital District", None),
    12: ("jal-hospital", "hospital", "Jal Hospital District", None),
    13: ("nor-lea-hospital", "hospital", "Nor-Lea Hospital District", "Board District"),
    14: ("south-central-colfax-hospital", "hospital",
         "South Central Colfax County Special Hospital District", None),
    40: ("lower-rio-grande-water-works", "water-works",
         "Lower Rio Grande Public Water Works Authority", "Director District"),
    17: ("timberon-ws", "water-sanitation", "Timberon Water and Sanitation District", None),
    22: ("valley-ws", "water-sanitation", "Valley Water and Sanitation District", None),
    23: ("alpine-village-ws", "water-sanitation",
         "Alpine Village Water and Sanitation District", None),
    24: ("alto-lakes-ws", "water-sanitation", "Alto Lakes Water and Sanitation District", None),
    25: ("anthony-ws", "water-sanitation", "Anthony Water and Sanitation District", None),
    26: ("bluewater-ws", "water-sanitation", "Bluewater Water and Sanitation District", None),
    27: ("eldorado-ws", "water-sanitation", "Eldorado Area Water and Sanitation District", None),
    28: ("el-prado-ws", "water-sanitation", "El Prado Water and Sanitation District", None),
    29: ("el-valle-ws", "water-sanitation",
         "El Valle de los Ranchos Water and Sanitation District", None),
    30: ("pena-blanca-ws", "water-sanitation",
         "Peña Blanca Water and Sanitation District", None),
    31: ("sun-valley-ws", "water-sanitation", "Sun Valley Water and Sanitation District", None),
    33: ("espanola-rio-chama-watershed", "watershed",
          "Española Rio Chama Watershed District", None),
    34: ("la-union-watershed", "watershed", "La Union Watershed District", None),
    35: ("mcclead-watershed", "watershed", "McClead Watershed District", None),
    36: ("upper-gila-valley-watershed", "watershed",
         "Upper Gila Valley Arroyos Watershed District", None),
    37: ("upper-rio-grande-watershed", "watershed", "Upper Rio Grande Watershed District", None),
    42: ("hackberry-watershed", "watershed", "Hackberry Watershed District", None),
    43: ("cottonwood-walnut-watershed", "watershed",
         "Cottonwood Walnut Creek Watershed District", None),
}
# how many numbered districts each board elected by district must have
SEATS = {1: 5, 9: 5, 13: 5, 40: 7}

LAYERS = {"%02d" % n: {"layer": SERVICE + str(n), "out_fields": "DIST_NAM,DIST_NUM",
                       "measure": "Shape_Area"} for n in DISTRICTS}


def read(props):
    n = int(props["_county"])
    key, kind, name, seat_noun = DISTRICTS[n]
    if not " ".join(str(props.get("DIST_NAM") or "").split()):
        psb.fail(SPEC, "a record of layer %d carries no DIST_NAM; read the layer again" % n)
    out = {"district": key, "kind": kind, "districtName": name, "_measure": props["_area"]}
    num = props.get("DIST_NUM")
    if seat_noun:
        if not isinstance(num, int) or not 1 <= num <= SEATS[n]:
            psb.fail(SPEC, "layer %d: a record numbered %r, outside 1 to %d" % (n, num, SEATS[n]))
        out.update(key="%s-%d" % (key, num), seat=num,
                   label="%s, %s %d" % (name, seat_noun, num), seatName="%s %d" % (seat_noun, num))
    else:
        if num not in (0, None):
            psb.fail(SPEC, "layer %d is drawn whole and a record is numbered %r" % (n, num))
        out.update(key=key, label=name)
    return out


def boards_complete(feats):
    """Every numbered board must come with each of its districts once."""
    for n, want in SEATS.items():
        key = DISTRICTS[n][0]
        got = sorted(f["properties"]["seat"] for f in feats if f["properties"]["district"] == key)
        if got != list(range(1, want + 1)):
            psb.fail(SPEC, "%s: districts %r on the map, expected 1 to %d" % (key, got, want))


SPEC = psb.Spec(
    tag="nm",
    label="build_nm_special_districts",
    layer=SERVICE + "1",
    user_agent="districtry/1.0 (+https://districtry.com/nm/)",
    out_fields="DIST_NAM,DIST_NUM",
    expect=49,
    expect_groups=31,
    read=read,
    out_file="nm-special-districts.json",
    group="district",
    group_nouns=("district", "districts"),
    card_noun="special district card",
    interval="4",
    measure_field="_area",
    multipart_records=4,
    required=("key", "district", "label", "kind", "districtName"),
    extra_check=boards_complete,
    repair=True,
    fetcher=sp.CountyLayers(LAYERS),
    card_claims=(
        "the Secretary of State's map of special districts",
    ),
)

if __name__ == "__main__":
    psb.main(SPEC, __doc__)
