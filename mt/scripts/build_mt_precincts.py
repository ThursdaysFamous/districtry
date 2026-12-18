#!/usr/bin/env python3
"""
Build mt/data/app/mt-precincts.json: Montana's election precincts, from the
one statewide layer the Montana State Library keeps from each county's
precinct map.

    python3 mt/scripts/build_mt_precincts.py            # fetch, check, write
    python3 mt/scripts/build_mt_precincts.py --check    # offline
    python3 mt/scripts/build_mt_precincts.py --watch    # has the layer changed?

The work is scripts/statewide_precincts.py, shared with the fleet's other
statewide precinct layers; this file says only where Montana's layer is, how
to read one record and what to expect.

THE SOURCE. Voting Precincts, layer 10 of the Montana Spatial Data
Infrastructure's administrative boundaries map service on gisservice.mt.gov.
The layer's own description says the Department of Commerce first collected
the precincts from the county offices under a 2019 Montana Land Information
Act grant, that 34 of the 56 counties were updated after the 2023 legislative
districts, and that the lines are aligned to the state's administrative
boundaries, the public land survey and parcels. It cites MCA 13-3-101 and
13-3-102: each county's governing body sets its precincts. Its copyright line
names the Census Bureau, the county offices, the State Library and the
Department of Commerce. Measured 2026-11-29: 728 precincts in all 56
counties, robots.txt (84 bytes) allowing the path, 2,000 records a request.

THE KEY AND THE NAME. NUMBER is unique inside a county (measured
2026-11-29: 728 distinct county and NUMBER pairs), so the key is the
county's Census code and the number. The card prints SOSPRECINCT, the
precinct's name in the Secretary of State's records, as the county wrote it
("PRECINCT #15", "77A", "TROY SOUTH 8"); NAME differs from it on 16 records,
where NAME is a shortened form.

THE DATE. LAST_UPDATE is the date the state's copy of each precinct was last
edited, and it varies inside a county (Fergus: 12 records 2023-03-16, two
2025-03-14, two 2025-11-24). Measured 2026-11-29, the oldest is 2012-07-31,
on 20 records in nine counties, and 25 records give a source marked "NOT
REDISTRICTED". The card prints each precinct's own date, so a reader sees
how old the state's copy of their precinct is. That a statewide layer holds
lines no county has confirmed since 2012 is evidence for the
state-publishing ask.

THE LAYER OVERLAPS ITSELF A LITTLE. Measured 2026-11-29: 87 pairs of
precincts in different counties overlap by a square metre or more, 6,775 m2
in all (the largest 3,370 m2, between Big Horn's precinct 15 and Yellowstone's
15), and 166 pairs inside one county by 16,458 m2 in all (the largest
10,391 m2, Park County's 58F and 58L). The shared resolve step
(statewide_precincts.resolve_overlaps, Virginia's) gives ground across a
county line to the precinct whose county the Census draws there and ground
inside a county to the precinct whose key comes first, and the build stops if
the layer holds another number of overlaps.

THE COUNTY FILE CARRIES FLATHEAD LAKE. Lake County keeps its own floor for
the share of points inside the county that land in one of its precincts,
five points below what the build measured, because the Census Bureau's
county includes the lake and the precincts leave it undrawn.

PACING. The service answers 2,000 records a request, so the layer is one
request.
"""

import datetime
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts"))

import statewide_precincts as sp  # noqa: E402

CROSS_OVERLAPS = 87   # pairs of precincts in two counties overlapping by 1 m2 or more
SAME_OVERLAPS = 166   # pairs in one county

LAYER = ("https://gisservice.mt.gov/ArcGIS/rest/services/"
         "msdi_administrative_boundaries_map_v1/MapServer/10")


def read(props):
    state = (props.get("STATEFP20") or "").strip()
    county = (props.get("COUNTYFP20") or "").strip()
    number = (props.get("NUMBER") or "").strip()
    name = (props.get("SOSPRECINCT") or "").strip()
    if state != "30" or len(county) != 3 or not number or not name:
        sp.fail(SPEC, "a record without Montana's county code, a number or a name: %r" % (props,))
    out = {"key": "30%s:%s" % (county, number), "name": name, "countyFips": "30" + county}
    updated = props.get("LAST_UPDATE")
    if updated is not None:
        out["updated"] = datetime.datetime.fromtimestamp(
            updated / 1000.0, datetime.timezone.utc).strftime("%Y-%m-%d")
    return out


SPEC = sp.Spec(
    tag="mt",
    label="build_mt_precincts",
    layer=LAYER,
    user_agent="districtry/1.0 (+https://districtry.com/mt/)",
    out_fields="STATEFP20,COUNTYFP20,NUMBER,SOSPRECINCT,LAST_UPDATE",
    expect=728,
    expect_counties=56,
    state_bbox={"minLng": -116.06, "minLat": 44.35, "maxLng": -104.04, "maxLat": 49.01},
    read=read,
    out_file="mt-precincts.json",
    pace=1.0,
    measure_field="Shape_Area",
    interval="4",  # 4 m: 5.5 MB, 1.48 MB gzipped, 2026-11-29
    required=("key", "name", "countyFips", "updated"),
    resolve=lambda feats, counties: sp.resolve_overlaps(
        SPEC, feats, counties, CROSS_OVERLAPS, SAME_OVERLAPS),
    # The county file carries Flathead Lake, which Lake County's precincts
    # leave undrawn: five points below the share the build measured on
    # 2026-11-29 (in brackets), beside the share of the county the Census
    # Bureau counts as water (TIGERweb State_County layer 1, that day).
    tiling_floor_by_county={
        "30047": 0.88,  # Lake County (0.935): water 9.9%
    },
)

if __name__ == "__main__":
    sp.main(SPEC, __doc__)
