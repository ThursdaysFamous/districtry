#!/usr/bin/env python3
"""
Build ak/data/app/ak-precincts.json: Alaska's election precincts, from the
precinct file the Division of Elections publishes with its district maps.

    python3 ak/scripts/build_ak_precincts.py            # fetch, check, write
    python3 ak/scripts/build_ak_precincts.py --check    # offline
    python3 ak/scripts/build_ak_precincts.py --watch    # has the file changed?

The work is scripts/statewide_precincts.py, shared with the fleet's other
statewide precinct layers; this file says only where Alaska's file is, how to
read one record and what to expect.

THE SOURCE. The Division of Elections' District and Precinct Maps page links
"2023 Final Proclamation Plan Precinct Shapefiles", one zipped shapefile of
every precinct under the House and Senate plan the Redistricting Board
proclaimed in May 2023, beside a PDF map of each House district's precincts.
Measured 2026-11-29: 402 precincts in all 40 House districts, the file's
Last-Modified 2026-08-06, robots.txt (181 bytes) allowing the page and the
file. The listing is read on every fetch, and the build stops if it links a
newer plan's file than the one named here. The card names the plan
(card_claims).

PRECINCTS NEST IN HOUSE DISTRICTS, NOT BOROUGHS. An Alaska precinct is
numbered within its House district ("08-035 Bear Creek" is precinct 35 of
District 8) and crosses borough lines freely, so this builder groups
precincts by the House district file the app already ships
(counties_file), and the tiling check asks whether points inside each House
district land in one of that district's precincts. The key is the number,
"08-035"; the card prints the name after it. The build stops on a precinct
whose number does not begin with its own House district.

EIGHT PRECINCTS ARE WOUND BACKWARDS. Measured 2026-11-29, eight records
(among them JBER #1 and #2 and St. Michael) have their outer rings drawn
counter-clockwise, which a shapefile reserves for holes, and a plain read
drops them. The zip is read through mapshaper's -clean with rewind (and
allow-overlaps and allow-empty, so it changes nothing else): every
precinct's area is the same after it as before, to the square metre.

SIX PAIRS OVERLAP A LITTLE. Measured 2026-11-29, six pairs of precincts
overlap by a square metre or more, 2,640 m2 in all (the largest 883 m2,
Snowshoe and Fairview No. 1 in District 26), three of them across a House
district line. The shared resolve step (statewide_precincts.resolve_overlaps,
Virginia's) gives ground across a district line to the precinct whose House
district is drawn there and ground inside one to the precinct whose number
comes first, and the build stops if the file holds another number of
overlaps; trim_drawn gives back the one strip simplifying left (1,227 m2).

THE INTERVAL. 16 m, the one interval past the fleet's 4, 8 and 12 m, because
the precinct lines follow Alaska's coastline closely: 4.67 MB gzipped at 4 m,
3.56 MB at 8 m and 2.86 MB at 12 m, all over the 2.5 MB the rule allows (the
figures at 16 m are in SPEC).

THE NEAR ISLANDS PAST THE 180TH MERIDIAN ARE LEFT OUT, as in every builder
here (ak/CLAUDE.md): measured 2026-11-29, 11 of the 24 parts of Aleutians
No. 1 (37-704) lie at east longitudes and are dropped whole before anything
is simplified; a part straddling the box, or a precinct with no part left,
stops the build.

THE DATE. Every record's EditDate is 2022-06-17, the day the layer was
loaded rather than the day any line was set, so the card prints the plan,
not a date per precinct.

PACING. One file, read whole.
"""

import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts"))

import statewide_precincts as sp  # noqa: E402

CROSS_OVERLAPS = 3  # pairs of precincts in two House districts overlapping by 1 m2 or more
SAME_OVERLAPS = 3   # pairs in one House district

LISTING = "https://www.elections.alaska.gov/research/district-maps/"
FILE = "https://www.elections.alaska.gov/doc/maps/AK_Election_Precincts_2023Final.zip"
# an edition is the plan year a precinct file is named for
EDITION_RE = r"/AK_Election_Precincts_(?P<y>\d{4})Final"

# the instance's box: the Near Islands past the 180th meridian are left out,
# as in every builder here (ak/CLAUDE.md)
CLIP_BOX = (-180.0, 50.0, -125.0, 72.0)
_read_zip = sp.ShapefileZip(listing=LISTING, edition_re=EDITION_RE,
                            import_args=("-clean", "rewind", "allow-overlaps", "allow-empty"))


def fetch(spec, geometry=True):
    records, meta = _read_zip(spec, geometry)
    if not geometry:
        return records, meta
    dropped = 0
    for rec in records:
        g = rec["geometry"]
        polys = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
        kept = []
        for poly in polys:
            inside = [CLIP_BOX[0] <= x <= CLIP_BOX[2] and CLIP_BOX[1] <= y <= CLIP_BOX[3]
                      for x, y in poly[0]]
            if all(inside):
                kept.append(poly)
            elif any(inside):
                sp.fail(spec, "a part of precinct %s straddles the box %r: read it"
                        % (rec["properties"].get("Precinct_N"), CLIP_BOX))
        if not kept:
            sp.fail(spec, "precinct %s lies wholly past the 180th meridian"
                    % rec["properties"].get("Precinct_N"))
        dropped += len(polys) - len(kept)
        rec["geometry"] = ({"type": "Polygon", "coordinates": kept[0]} if len(kept) == 1
                           else {"type": "MultiPolygon", "coordinates": kept})
    print("left out %d part(s) past the 180th meridian" % dropped, file=sys.stderr)
    return records, meta


def read(props):
    house = str(props.get("HouseDistr") or "").strip()
    label = str(props.get("Precinct_N") or "").strip()
    m = re.match(r"^(\d{2})-(\d{3}) (\S.*)$", label)
    if not m or m.group(1) != house:
        sp.fail(SPEC, "a record whose precinct number does not begin with its House "
                "district: %r" % (props,))
    return {"key": "%s-%s" % (m.group(1), m.group(2)), "name": m.group(3).strip(),
            "countyFips": "02%03d" % int(house)}


SPEC = sp.Spec(
    tag="ak",
    label="build_ak_precincts",
    layer=FILE,
    user_agent="districtry/1.0 (+https://districtry.com/ak/)",
    out_fields="HouseDistr,Precinct_N",
    expect=402,
    expect_counties=40,
    counties_file="ak-house-districts.json",
    state_bbox={"minLng": -180.0, "minLat": 51.17, "maxLng": -129.97, "maxLat": 71.44},
    read=read,
    out_file="ak-precincts.json",
    interval="16",  # 16 m: 8.0 MB, 2.44 MB gzipped, 2026-11-29
    card_claims=("precinct file for the 2023 final redistricting plan",),
    resolve=lambda feats, counties: sp.resolve_overlaps(
        SPEC, feats, counties, CROSS_OVERLAPS, SAME_OVERLAPS),
    trim_drawn=True,
    fetcher=fetch,
)

if __name__ == "__main__":
    sp.main(SPEC, __doc__)
