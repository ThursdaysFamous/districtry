#!/usr/bin/env python3
"""
Build wa/data/app/wa-precincts.json: Washington's election precincts, from
the statewide precinct file the Secretary of State publishes for each
election.

    python3 wa/scripts/build_wa_precincts.py            # fetch, check, write
    python3 wa/scripts/build_wa_precincts.py --check    # offline
    python3 wa/scripts/build_wa_precincts.py --watch    # has the file changed?

The work is scripts/statewide_precincts.py, shared with the fleet's other
statewide precinct layers; this file says only where Washington's file is,
how to read one record and what to expect.

THE SOURCE. The Secretary of State's Precinct Shapefiles page lists one
zipped shapefile of precincts and one of splits for each election since
2014, each in the site's upload folder for the month it went up. The newest
is Statewide_Precincts_2026General.zip, in the 2026-10 folder (Last-Modified
2026-10-19). Its metadata says it was dissolved on 2026-10-15 from VoteWA's
precinct splits, VoteWA being the state's voter registration system, by
county, state code, precinct number and name, congressional and legislative
district. Measured 2026-11-29: 8,119 records for 8,118 precincts in all 39
counties (8,117 drawn, one has no shape), robots.txt (2,044 bytes) allowing
the page and the file. The
listing is read on every fetch, and the build stops if a newer edition than
the one named here is listed, so a new election's file is read by a person
before it ships. The card names the edition (card_claims).

THE KEY AND THE NAME. St_Code (a two-letter county code and the precinct
number) is unique but for one precinct: Whatcom's 239 is two records, one
with legislative district 42 and one with none, because the dissolve kept
the legislative district, and the two are joined (multipart_records). The
card prints PrecinctName and, where it differs, PrecinctNumber.

ONE PRECINCT HAS NO SHAPE. Pierce County's 31-924 is in the file with an
empty MultiPolygon (measured 2026-11-29), so it has no ground a reader could
click and is left out; the build stops if any other record has no shape or
this one gains one, so either is read by a person first.

TWO PRECINCTS CAN CLAIM ONE PLACE. Each county draws its own side of a
county line and the two drawings disagree: measured 2026-11-29, 520 pairs of
precincts in different counties overlap by a square metre or more, 42.39 km2
in all (King and Pierce 40 pairs, 2.89 km2; Clark and Cowlitz 2.47 km2; the
largest single overlap 1.28 km2, between a Chelan and a King precinct), and
814 pairs inside one county by 0.99 km2 in all (166 of them in Chelan,
0.65 km2). The shared resolve step (statewide_precincts.resolve_overlaps,
Virginia's) gives ground across a county line to the precinct whose county
the Census draws there and ground inside a county to the precinct whose key
comes first, and the build stops if the file holds another number of
overlaps. Resolving cuts a precinct along its neighbour's line and adds
points the neighbour's edge lacks, so the two edges are simplified apart
and overlap again in thin strips; trim_drawn gives each strip back to the
precinct whose undrawn shape holds it (measured 2026-11-29 at 8 m: 2,018
strips, 0.35 km2 in all; left after rounding to six decimals, 154 pairs of
1 m2 or more, 860 m2 in all and at most 56 m2). Two counties drawing
one line differently is evidence for the state-publishing ask.

THE COUNTY FILE CARRIES WATER THE PRECINCTS DO NOT. Seven counties on Puget
Sound, the Strait of Juan de Fuca and the San Juan Islands keep their own
floor for the share of points inside the county that land in one of its
precincts, each five points below what the build measured, because the
Census Bureau's county includes open water the precincts leave undrawn (SPEC
below gives each county's share and its water share).

THE INTERVAL. 8 m by the fleet's rule (the figures are in SPEC): at 4 m the
gzipped file is 2.90 MB, over the 2.5 MB the rule allows.

PACING. One file, read whole.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts"))

import statewide_precincts as sp  # noqa: E402

CROSS_OVERLAPS = 520  # pairs of precincts in two counties overlapping by 1 m2 or more
SAME_OVERLAPS = 814   # pairs in one county

LISTING = ("https://www.sos.wa.gov/elections/data-research/election-data-and-maps/"
           "reports-data-and-statistics/precinct-shapefiles")
FILE = ("https://www.sos.wa.gov/sites/default/files/2026-10/"
        "Statewide_Precincts_2026General_0.zip")
# an edition is the upload folder of a statewide precincts file, primary or general
EDITION_RE = r"/(?P<y>\d{4})-(?P<m>\d{2})/Statewide_Precincts_\d{4}(?:General|Primary)"


EMPTY = {"PI00031924"}  # records the file carries with no shape, left out
_read_zip = sp.ShapefileZip(listing=LISTING, edition_re=EDITION_RE)


def fetch(spec, geometry=True):
    records, meta = _read_zip(spec, geometry)
    if not geometry:
        # --watch reads no shapes, so it leaves out the records the build found empty
        return [r for r in records if str(r["properties"].get("St_Code") or "").strip()
                not in EMPTY], meta
    kept, empty = [], set()
    for rec in records:
        if (rec.get("geometry") or {}).get("coordinates"):
            kept.append(rec)
        else:
            empty.add(str(rec["properties"].get("St_Code") or "").strip())
    if empty != EMPTY:
        sp.fail(spec, "records with no shape: %s, expected %s — read the file"
                % (sorted(empty), sorted(EMPTY)))
    print("left out %d record(s) with no shape: %s" % (len(empty), ", ".join(sorted(empty))),
          file=sys.stderr)
    return kept, meta


def read(props):
    county = str(props.get("County") or "").strip()
    code = str(props.get("St_Code") or "").strip()
    name = str(props.get("PrecinctNa") or props.get("PrecinctName") or "").strip()
    number = props.get("PrecinctNu", props.get("PrecinctNumber"))
    if not county.startswith("53") or len(county) != 5 or not code or not name:
        sp.fail(SPEC, "a record without Washington's county code, a state code or a name: %r"
                % (props,))
    out = {"key": code, "name": name, "countyFips": county}
    if number not in (None, ""):
        out["number"] = str(int(float(number)))
    return out


SPEC = sp.Spec(
    tag="wa",
    label="build_wa_precincts",
    layer=FILE,
    user_agent="districtry/1.0 (+https://districtry.com/wa/)",
    out_fields="County,St_Code,PrecinctNa,PrecinctNu",
    expect=8117,
    expect_counties=39,
    state_bbox={"minLng": -124.85, "minLat": 45.54, "maxLng": -116.91, "maxLat": 49.0},
    read=read,
    out_file="wa-precincts.json",
    interval="8",  # 8 m: 10.6 MB, 2.35 MB gzipped (4 m: 2.90 MB), 2026-11-29
    multipart_records=1,
    card_claims=("precinct file for the 2026 general election",),
    fetcher=fetch,
    resolve=lambda feats, counties: sp.resolve_overlaps(
        SPEC, feats, counties, CROSS_OVERLAPS, SAME_OVERLAPS),
    trim_drawn=True,
    # The county file carries Puget Sound, the Strait of Juan de Fuca and the
    # San Juan Islands' water, which these counties' precincts leave undrawn.
    # Each floor is five points below the share of that county's sample the
    # build measured on 2026-11-29 (in brackets), beside the share of the
    # county the Census Bureau counts as water (TIGERweb State_County layer 1,
    # that day).
    tiling_floor_by_county={
        "53031": 0.76,  # Jefferson County (0.810): water 17.6%
        "53033": 0.89,  # King County (0.940): 8.3%
        "53035": 0.63,  # Kitsap County (0.680): 30.2%
        "53053": 0.89,  # Pierce County (0.940): 7.6%
        "53055": 0.20,  # San Juan County (0.255): 72.0%
        "53061": 0.91,  # Snohomish County (0.960): 5.0%
        "53073": 0.85,  # Whatcom County (0.900): 15.8%
    },
)

if __name__ == "__main__":
    sp.main(SPEC, __doc__)
