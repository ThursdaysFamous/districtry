#!/usr/bin/env python3
"""
Build ut/data/app/ut-precincts.json: Utah's voting precincts, as the ballot
areas the state's voter database (VISTA) holds, from the one statewide layer
the Utah Geospatial Resource Center keeps with the Lieutenant Governor's
Office of Elections.

    python3 ut/scripts/build_ut_precincts.py            # fetch, check, write
    python3 ut/scripts/build_ut_precincts.py --check    # offline
    python3 ut/scripts/build_ut_precincts.py --watch    # has the layer changed?

The work is scripts/statewide_precincts.py, shared with the fleet's other
statewide precinct layers; this file says only where Utah's layer is, how to
read one record and what to expect.

THE SOURCE. VistaBallotAreas, layer 0 of UGRC's hosted service. The layer's
own description says the Office of Elections built VISTA, the statewide voter
database, under the Help America Vote Act, and that since 2011 each county's
precinct and subprecinct map is loaded into it, because those are what
decide which ballot a voter gets. Its copyright line names UGRC, the counties
and the Lieutenant Governor's Elections Office. Measured 2026-11-29: 3,341
records in all 29 counties, last edited 2026-11-19.

A RECORD IS A BALLOT AREA, NOT ALWAYS A WHOLE PRECINCT. Where a district line
crosses a precinct, the county splits it into subprecincts, one for each
ballot, and VISTA holds each as its own area with its own VistaID (the county
number, the precinct code and, after a colon, the subprecinct). The map draws
the ballot areas, so a reader learns both the precinct and the part of it
whose ballot they get; 2,783 precinct codes, 3,331 ballot areas. Each county
writes its codes its own way (some put the county number in front, some do
not), and the card prints them as the county wrote them.

A BALLOT AREA IN PIECES IS SEVERAL RECORDS. Ten records are further pieces of
an area already read (measured 2026-11-29): six areas in Wasatch County are
published in two or three pieces each and one in Weber County in two, each
piece with the same VistaID and the same effective date. They are joined into
one area each, so a reader in any piece gets that area's card.

THE DATE. EffectiveDate is the date the county's current map took effect in
VISTA, on every record (measured 2026-11-29: Salt Lake County's 1,008 areas
2025-12-17, Utah County's 533 2025-12-18, the newest 2026-09-03). The card
prints it. VersionNbr is blank on 2,753 records and free text on the rest, and
AliasName is blank, a space or the code repeated on most; neither is used,
except that an AliasName that is a real name is printed beside the code.

THE LAYER OVERLAPS ITSELF, SO EACH OVERLAP IS GIVEN TO ONE AREA. Measured
2026-11-29: Summit County's ballot area 22DVS:30 overlaps Wasatch County's
26-330 and 26-331 by 1.13 km2 along the county line, and six pairs of areas
inside one county overlap by 17 m2 in all. The shared resolve step
(statewide_precincts.resolve_overlaps, Virginia's) gives ground across a
county line to the area whose county the Census draws there and ground
inside a county to the area whose key comes first, and the build stops if
the layer holds another number of overlaps. Two counties drawing one line
differently is evidence for the state-publishing ask.

THE COUNTY. CountyID is Utah's own county number, 1 to 29 in alphabetical
order, and each county's Census code is that number doubled less one
(Beaver 1 is 49001, Salt Lake 18 is 49035, Weber 29 is 49057); the build
stops on a number outside 1 to 29, and the county file holds every county to
its own precincts.

PACING. services1.arcgis.com refuses robots.txt to this client with HTTP 403,
which reads as no policy; the layer answers 2,000 records a request and the
build waits a second between requests.
"""

import datetime
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts"))

import statewide_precincts as sp  # noqa: E402

CROSS_OVERLAPS = 2   # pairs of ballot areas in two counties overlapping by 1 m2 or more
SAME_OVERLAPS = 6    # pairs in one county

LAYER = ("https://services1.arcgis.com/99lidPhWCzftIe9K/ArcGIS/rest/services/"
         "VistaBallotAreas/FeatureServer/0")


def _blank(value):
    return value is None or str(value).strip() == ""


def read(props):
    county = props.get("CountyID")
    if not isinstance(county, int) or not 1 <= county <= 29:
        sp.fail(SPEC, "CountyID %r is not Utah's county number 1 to 29: %r" % (county, props))
    key = (props.get("VistaID") or "").strip()
    code = (props.get("PrecinctID") or "").strip()
    sub = "" if _blank(props.get("SubPrecinctID")) else str(props["SubPrecinctID"]).strip()
    alias = "" if _blank(props.get("AliasName")) else re.sub(r"\s+", " ", props["AliasName"].strip())
    out = {
        "key": key,
        "name": code,
        "countyFips": "49%03d" % (2 * county - 1),
    }
    if sub:
        out["sub"] = sub
    # a real name only: not the code or the VistaID repeated
    if alias and alias.upper() not in (key.upper(), code.upper()):
        out["alias"] = alias
    effective = props.get("EffectiveDate")
    if effective is not None:
        out["effective"] = datetime.datetime.fromtimestamp(
            effective / 1000.0, datetime.timezone.utc).strftime("%Y-%m-%d")
    return out


SPEC = sp.Spec(
    tag="ut",
    label="build_ut_precincts",
    layer=LAYER,
    user_agent="districtry/1.0 (+https://districtry.com/ut/)",
    out_fields="CountyID,VistaID,PrecinctID,SubPrecinctID,AliasName,EffectiveDate",
    expect=3331,
    expect_counties=29,
    state_bbox={"minLng": -114.06, "minLat": 36.99, "maxLng": -109.04, "maxLat": 42.01},
    read=read,
    out_file="ut-precincts.json",
    pace=1.0,
    measure_field="Shape__Area",
    interval="4",  # 4 m: 7.7 MB, 1.88 MB gzipped (8 m: 5.9 MB, 1.38 MB), 2026-11-29
    multipart_records=10,
    required=("key", "name", "countyFips"),
    resolve=lambda feats, counties: sp.resolve_overlaps(
        SPEC, feats, counties, CROSS_OVERLAPS, SAME_OVERLAPS),
)

if __name__ == "__main__":
    sp.main(SPEC, __doc__)
