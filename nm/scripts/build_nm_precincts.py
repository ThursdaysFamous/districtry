#!/usr/bin/env python3
"""
Build nm/data/app/nm-precincts.json: New Mexico's election precincts, from
the Voting Precinct layer of the Secretary of State's map of political
subdivisions.

    python3 nm/scripts/build_nm_precincts.py            # fetch, check, write
    python3 nm/scripts/build_nm_precincts.py --check    # offline
    python3 nm/scripts/build_nm_precincts.py --watch    # has the layer changed?

The work is scripts/statewide_precincts.py, shared with the fleet's other
statewide precinct layers; this file says only where New Mexico's layer is,
how to read one record and what to expect.

THE SOURCE. Layer 0, Voting Precinct, of the NMSOS_Political map service the
Earth Data Analysis Center at the University of New Mexico runs for the
Secretary of State. The Secretary's GIS Voting District Data page links
"New Mexico Political Subdivisions Web-Based Interactive Mapping", an ArcGIS
experience maintained by the Center (item 5341868bd5634feebf46f60f94c6e89e,
last modified 2026-07-20), whose web map (9790b79e1c1646729b370b9b3de70747)
draws its Political Subdivisions from this service; that is how the layer
was found, read through the page's own configuration on 2026-11-29. The
layer and the service carry no description, no copyright line and no date,
and the map service's item was last modified 2025-09-09. Measured
2026-11-29: 2,177 records for 2,169 precincts in all 33 counties, no
robots.txt on edacarcweb.unm.edu (HTTP 404), 2,000 records a request.

WHICH PRECINCTS THESE ARE. Each record carries a 2020 census population
(POP), so the layer was built on the 2020 census, and it is not the Census
Bureau's own 2020 voting districts: TIGERweb's Census 2020 layer 58 holds
1,977 for New Mexico against this layer's 2,169. Nothing in the layer says
when each county last changed its precincts, and the card says the state's
copy gives no date. A statewide precinct layer that cannot say how current
it is is evidence for the state-publishing ask.

THE KEY. GEOCODE is the state, county and six-digit precinct number; the
card prints the precinct number without its zeros (VTD_NUM).

SANDOVAL COUNTY WAS LOADED LATER, AND EIGHT OF ITS PRECINCTS ARE IN PIECES.
Measured 2026-11-29: Sandoval's 165 records are the last in the layer (FID
2012 to 2176), and every one has a population of 0 and a recorded area of 0,
where every other county's records carry both, so its map was loaded after
the layer was built and those fields were never filled. They hold 157
precinct numbers: 63, 70, 75, 82, 138 and 156 are in two records each and 80
in three, the pieces of each touching no other piece, so the eight further
records are joined into their precincts (multipart_records). Because
Sandoval's recorded areas are 0, the --watch fingerprint sees a change there
only in its count of records.

THE LAYER OVERLAPS ITSELF IN A FEW PLACES. Measured 2026-11-29: six pairs
of precincts in different counties overlap by a square metre or more,
104,138 m2 in all (five along the Grant-Hidalgo line, the largest 34,707 m2
between Grant's 30 and Hidalgo's 3, and one along the Hidalgo-Luna line), and
two pairs inside Sandoval by 13 m2. The shared resolve step
(statewide_precincts.resolve_overlaps, Virginia's) gives ground across a
county line to the precinct whose county the Census draws there and ground
inside a county to the precinct whose key comes first, and the build stops if
the layer holds another number of overlaps. Every county is otherwise covered
by its own precincts at every sampled point.

PACING. The service answers 2,000 records a request and the build waits a
second between requests.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts"))

import statewide_precincts as sp  # noqa: E402

CROSS_OVERLAPS = 6    # pairs of precincts in two counties overlapping by 1 m2 or more
SAME_OVERLAPS = 2     # pairs in one county

LAYER = "https://edacarcweb.unm.edu/arcgis/rest/services/SOS/NMSOS_Political/MapServer/0"


def read(props):
    geocode = (props.get("GEOCODE") or "").strip()
    county = (props.get("COUNTY_FIP") or "").strip()
    number = props.get("VTD_NUM")
    if (props.get("STATE") != "35" or len(county) != 3 or not isinstance(number, int)
            or geocode != "35%s%06d" % (county, number)):
        sp.fail(SPEC, "a record whose GEOCODE is not its state, county and number: %r" % (props,))
    return {"key": geocode, "name": str(number), "countyFips": "35" + county}


SPEC = sp.Spec(
    tag="nm",
    label="build_nm_precincts",
    layer=LAYER,
    user_agent="districtry/1.0 (+https://districtry.com/nm/)",
    out_fields="GEOCODE,STATE,COUNTY_FIP,VTD_NUM",
    expect=2169,
    expect_counties=33,
    state_bbox={"minLng": -109.06, "minLat": 31.33, "maxLng": -103.0, "maxLat": 37.0},
    read=read,
    out_file="nm-precincts.json",
    pace=1.0,
    measure_field="Shape_Area",
    interval="8",  # 8 m: 2.55 MB gzipped at 4 m was over the 2.5 MB rule, 2026-11-29
    multipart_records=8,
    resolve=lambda feats, counties: sp.resolve_overlaps(
        SPEC, feats, counties, CROSS_OVERLAPS, SAME_OVERLAPS),
)

if __name__ == "__main__":
    sp.main(SPEC, __doc__)
