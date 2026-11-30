#!/usr/bin/env python3
"""
Build nv/data/app/nv-precincts.json: Nevada's election precincts in all 17
counties, from the Nevada Secretary of State's map of the precincts for 2026.

    python3 nv/scripts/build_nv_precincts.py            # fetch, check, write
    python3 nv/scripts/build_nv_precincts.py --check    # offline
    python3 nv/scripts/build_nv_precincts.py --watch    # has the layer changed?

The work is scripts/statewide_precincts.py, shared with the fleet's other
statewide precinct layers; this file says only where Nevada's layer is, how
to read one record and what to expect.

THE SOURCE. Layer 0, "NVSOS Precincts 2026", of the NVSOS feature service,
item "NVSOS 2026 Precincts" owned by NVSOSGIS in the ArcGIS Online
organisation named "Nevada Secretary of State" (portal nvsos). Found
2026-11-29 by searching ArcGIS Online for the account after it turned up on a
search for White Pine County's precincts; the research file of that morning
had recorded Nevada as having no statewide precinct map, and was wrong. The
layer carries no description and no copyright line; its edit date was
2026-04-24. Measured 2026-11-29: 2,033 records in all 17 counties, the
services3.arcgis.com robots.txt answering 403 (no policy, RFC 9309).

THE SECRETARY'S MAP IS NEWER THAN THE COUNTIES' OWN. Before this layer was
found, the map was being drawn county by county, and the five counties that
publish a precinct layer were compared with it at one point inside each of
the Secretary's precincts (2026-11-29). Washoe's (472) and Carson City's (24)
numbers agree. Nye's own layer is its 2022 precincts (34) and the Secretary's
draws 42, Nye's Gabbs, Ione, Manhattan and Smoky Valley precincts now
numbered 35.01 to 35.05. Douglas County's own layer is its 41 precincts of
2022, and the Secretary's carries the new three-digit numbers the county
clerk's page "Changes to Douglas County Voting Precinct Structure" describes
(first digit the commission district, second the school board district,
third the fire district; read 2026-11-29). So the Secretary's map is the one
in use, and no county's own layer is read.

THE KEY. Each county numbers its precincts its own way, and the Secretary's
layer keeps it: Clark's and Washoe's are four digits ("1328"), Carson City's
and Douglas's carry a part after a point ("101.1", "141.1"), and the rest
write two digits and a part ("12.01"; Lyon's "05A.00"). LABEL is printed as
written, and the key is the county and LABEL. PPartName is LABEL with the
county's own extras (Lander's "PRECINCT 01.00", Clark's "1328.1", Washoe's
"132800.1"), so it is not read.

SOME PRECINCTS ARE IN SEVERAL RECORDS. 2,033 records hold 1,855 county and
LABEL pairs: Douglas's 164 records hold 88, Lyon's 95 hold 56, Lincoln's 50
hold 11, Churchill's 40 hold 21, and Humboldt and Pershing have a few more.
Each further record is a separate piece of the same precinct, joined into it
(multipart_records), and the join stops if two pieces say different things.

THE LAYER BARELY OVERLAPS ITSELF. Measured on the build of 2026-11-29: one
pair of precincts in two counties overlaps by a square metre or more (Washoe's
9251 and Carson City's 105.1, under 0.01 km2) and four pairs inside counties
(123 m2 in all, Elko's, Lyon's, Carson City's and Nye's); the shared resolve
step gives each overlap to one precinct, and simplifying to 4 metres left 6
small overlaps (35 m2) for trim_drawn to remove. The shipped file is 3,470,464
bytes, 834,129 gzipped.

NO AREA IN THE FINGERPRINT. The layer is published in degrees, so its
recorded areas (0.76 for a large Churchill precinct) round to nothing; the
--watch fingerprint holds each precinct's key and county, and --watch also
reports a moved edit date.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts"))

import statewide_precincts as sp  # noqa: E402

CROSS_OVERLAPS = 1   # pairs of precincts in two counties overlapping by 1 m2 or more
SAME_OVERLAPS = 4    # pairs in one county

LAYER = "https://services3.arcgis.com/iA234nnoeyVpVK86/arcgis/rest/services/NVSOS/FeatureServer/0"

# What the card says the map is; build and --check refuse when it no longer does.
SOURCE = "From the Nevada Secretary of State's map of the precincts for 2026."

COUNTIES = {}  # Countyid -> County, as the layer writes them; one name per id


def read(props):
    county = (props.get("Countyid") or "").strip()
    name = (props.get("County") or "").strip()
    label = (props.get("LABEL") or "").strip()
    if len(county) != 5 or not county.startswith("32") or not name or not label:
        sp.fail(SPEC, "a record with no county or no LABEL: %r" % (props,))
    if COUNTIES.setdefault(county, name) != name:
        sp.fail(SPEC, "county %s is written both %r and %r" % (county, COUNTIES[county], name))
    return {"key": "%s:%s" % (county, label), "name": label, "countyFips": county}


SPEC = sp.Spec(
    tag="nv",
    label="build_nv_precincts",
    layer=LAYER,
    user_agent="districtry/1.0 (+https://districtry.com/nv/)",
    out_fields="Countyid,County,LABEL",
    expect=1855,
    expect_counties=17,
    state_bbox={"minLng": -120.01, "minLat": 35.0, "maxLng": -114.03, "maxLat": 42.01},
    read=read,
    out_file="nv-precincts.json",
    pace=1.0,
    multipart_records=178,
    # Douglas's Census outline carries its part of Lake Tahoe, which no
    # precinct draws: 49.1 of its 1,913 km2 (2.6%) is undrawn, 48.0 km2 of it
    # one piece whose inside point is 39.026,-119.982, in the lake. Measured
    # 2026-11-29; every other county leaves under 0.4% undrawn.
    tiling_floor_by_county={"32005": 0.95},
    card_claims=(SOURCE,),
    trim_drawn=True,
    resolve=lambda feats, counties: sp.resolve_overlaps(
        SPEC, feats, counties, CROSS_OVERLAPS, SAME_OVERLAPS),
)

if __name__ == "__main__":
    sp.main(SPEC, __doc__)
