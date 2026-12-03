#!/usr/bin/env python3
"""
Build tx/data/app/tx-precincts.json: Texas's 9,614 voting precincts, from the
statewide precinct file the Texas Legislative Council publishes for the 2026
primary election.

    python3 tx/scripts/build_tx_precincts.py            # fetch, check, write
    python3 tx/scripts/build_tx_precincts.py --check    # offline
    python3 tx/scripts/build_tx_precincts.py --watch    # has the file changed?

The work is scripts/statewide_precincts.py, shared with the other states'
precinct builders; this file says where Texas's file is, how to read one
record and what to expect.

THE SOURCE IS A FILE, NOT A LAYER. The Council's Capitol Data Portal lists its
precinct shapefiles on one dataset page (data.capitol.texas.gov/dataset/precincts,
licence Creative Commons Attribution), one zip per election: 22G, 24P, 24G
and 26P on 2026-12-03. The page says Council staff collect each county's
precinct changes for every statewide primary and general election. The
builder reads the page and stops unless the newest edition listed is the one
named here, so a 2026 general election file (26G) is read by a person before
it ships, never picked up because it appeared. robots.txt is read first with
this builder's own client; it permits the dataset page and the download, and
disallows /api/, which nothing here reads.

THE DOWNLOAD BROKE FOR WEEKS. GET of precincts26p.zip with this client stopped
part way with an HTTP/2 INTERNAL_ERROR on every try from 2026-11-28 to
2026-12-01 (261,139 and 322,395 of 45,497,861 bytes), and Adam's own browser
download failed the same way (2026-11-30). On 2026-12-03 it completed: 200,
45,497,861 bytes, SHA-256 70a67743d55a..., the files inside dated 15 July
2026. The builder pins that SHA-256, so the file replaced in place stops a
build.

THE COUNTY. Each record's CNTY is the county's own three-digit Census code
(odd numbers 1 to 507), so the five-digit code is 48 and CNTY; PCTKEY is CNTY
and the precinct's own code (PREC) run together, which the build holds every
record to. The precinct's code is printed as the Council writes it, four
characters with leading zeros ("0402", "001A"), because the same digits name
a different precinct in every county and some counties' own lists keep the
zeros.

THE FINGERPRINT'S MEASURE IS AREA. Shape_area is in square metres of the
file's own Lambert projection; the fetch rounds it to whole square metres.

SIXTEEN METRES, AND TILES. The shared rule draws at the smallest of 4, 8 and
12 metres that brings the gzipped file to 2.5 MB or under, and at 16 where
none does. Measured 2026-12-03: 5.43 MB gzipped at 12 m and 4.66 MB at 16 m
(18.0 MB raw), so Texas's precincts are drawn to within 16 metres, and the map
and the card read them from a vector-tile archive built from this file
(scripts/build_vector_tiles.py), so a reader downloads only the tiles on
screen; the whole file is read only by the comparison tools and where the
browser cannot draw tiles.

NAD83, REPROJECTED. The file is in a Lambert conformal conic projection on
NAD83; mapshaper's -proj wgs84 reprojects it, and NAD83 and WGS84 differ by
about a metre in Texas, far inside the interval the lines are drawn to.
"""

import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts"))

import statewide_precincts as sp  # noqa: E402

EDITION = "26p"
LISTING = "https://data.capitol.texas.gov/dataset/precincts"
LAYER = ("https://data.capitol.texas.gov/dataset/d04c72b9-16c4-4ab2-8c6d-c666d41e04b7/"
         "resource/33ec5b30-ee4d-424f-9769-57b87cb5e311/download/precincts26p.zip")
SOURCE_SHA256 = "70a67743d55a218ba5ce6057816563376f61cf0bc531a77d1edc98644c310107"
LISTED_RE = re.compile(r"precincts(\d{2})([pg])\.zip", re.I)

_read_zip = sp.ShapefileZip()


def _rank(edition):
    # a year's general election (g) comes after its primary (p)
    return (edition[:2], edition[2:] == "g")


def fetch(spec, geometry=True):
    import requests  # noqa: PLC0415  (fleet scraper dependency)
    import robots_policy  # noqa: PLC0415

    session = requests.Session()
    session.headers["User-Agent"] = spec.user_agent
    ok, why = robots_policy.RobotsGate(session, spec.user_agent).allows(LISTING)
    if not ok:
        sp.fail(spec, "robots.txt refuses the dataset page: %s" % why)
    page = session.get(LISTING, timeout=120)
    page.raise_for_status()
    listed = sorted({(y + k).lower() for y, k in LISTED_RE.findall(page.text)}, key=_rank)
    if not listed or listed[-1] != EDITION:
        sp.fail(spec, "the dataset page's newest precinct file is %r, not %r: read it, then "
                "point the builder at it deliberately" % (listed[-1:] or None, EDITION))
    print("listing: the Council's newest precinct file is %s (listed: %s)"
          % (EDITION, ", ".join(listed)), file=sys.stderr)
    records, meta = _read_zip(spec, geometry)
    if meta.get("source_sha256") != SOURCE_SHA256:
        sp.fail(spec, "the file's bytes changed (SHA-256 %s, pinned %s): the Council replaced "
                "it in place; read it before building"
                % (str(meta.get("source_sha256"))[:12], SOURCE_SHA256[:12]))
    for rec in records:
        p = rec["properties"]
        p["AREA_M2"] = int(round(float(p["Shape_area"])))
    return records, meta


def read(props):
    cnty = props.get("CNTY")
    prec = str(props.get("PREC") or "").strip()
    if not isinstance(cnty, int) or not (1 <= cnty <= 507 and cnty % 2) or not prec \
            or str(props.get("PCTKEY") or "").strip() != "%d%s" % (cnty, prec):
        sp.fail(SPEC, "record is not a county code and its precinct: %r" % (props,))
    fips = "48%03d" % cnty
    return {
        "key": "%s-%s" % (fips, prec),
        "name": prec,
        "code": prec,
        "countyFips": fips,
    }


SPEC = sp.Spec(
    tag="tx",
    label="build_tx_precincts",
    layer=LAYER,
    user_agent="districtry/1.0 (+https://districtry.com/tx/)",
    out_fields="",
    expect=9614,
    expect_counties=254,
    state_bbox={"minLng": -106.65, "minLat": 25.83, "maxLng": -93.5, "maxLat": 36.5},
    read=read,
    out_file="tx-precincts.json",
    measure_field="AREA_M2",
    interval="16",
    fetcher=fetch,
    card_claims=("its file for the 2026 primary election",),
    required=("key", "name", "code", "countyFips"),
)

if __name__ == "__main__":
    sp.main(SPEC, __doc__)
