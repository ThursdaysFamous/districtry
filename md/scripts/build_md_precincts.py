#!/usr/bin/env python3
"""
Build md/data/app/md-precincts.json: Maryland's election precincts, from the
one statewide layer the Maryland Department of Planning builds from the
precinct maps the State Board of Elections collects from each county.

    python3 md/scripts/build_md_precincts.py            # fetch, check, write
    python3 md/scripts/build_md_precincts.py --check    # offline
    python3 md/scripts/build_md_precincts.py --watch    # has the layer changed?

The work is scripts/statewide_precincts.py, shared with the fleet's other
statewide precinct layers; this file says only where Maryland's layer is, how
to read one record and what to expect.

THE SOURCE. "Maryland Precincts 2026", layer 2 of the Department of
Planning's MD_ElectionBoundaries service on MD iMAP. The layer's own
description says the State Board of Elections collected the precinct data in
2026 and the Department of Planning put it into one layer, standardised the
precinct numbers and otherwise drew each precinct as the county sent it; it
was last updated 13 July 2026. Its copyright line names MD iMAP, the
Department and the counties, and sends questions to each county's local board
of elections. Measured 2026-11-29: 2,040 precincts in the 23 counties and
Baltimore City, no robots.txt on mdgeodata.md.gov (HTTP 404), and 1,000
records a request.

THE KEY. A precinct's LABEL is unique inside its county and not across
counties (the layer's description says so), and the five-digit county code
COUNTY is the Census's, so the key is the county code and the label. VTD,
the Census-style identifier, is blank for the 17 precincts whose label the
Department could not put in that form (13 in Garrett County and 4 in Kent,
each labelled with one number), so it is not the key.

THE ELECTION DISTRICT. In the counties a label is mostly the election
district and the precinct's number in it ("01-003"), and the card names the
district where the label has that form; 13 of Garrett's 19 and 4 of Kent's
10 are one number and give none. Measured 2026-11-29 against the Census's
election districts (TIGERweb Places_CouSub_ConCity_SubMCD layer 1, the source of the
Election District layer): at an interior point of each such precinct, 1,715
of 1,719 lie in the Census district of that number, and the other four
(Carroll 09-003, Prince George's 13-027 and 16-098, Worcester 01-001) in
another. Baltimore City's labels also begin with a number, 1 to 28, but the
Census draws the city as one subdivision with no election districts, so the
card gives no district there and prints the label as the city writes it.

THE DATE. SRC_DATE is the date the Department of Planning received the
county's map, one per county (measured 2026-11-29: 2025-05-23 for five
counties and Baltimore City, Howard 2026-07-08 the newest); the card prints
it. The layer's description allows a date whose month or day is 0000 when
unknown, and the build stops on one so a person decides what the card says.

TWO PRECINCTS CAN CLAIM ONE PLACE. Each county draws its own side of a
county line and the two drawings disagree: measured 2026-11-29, 211 pairs of
precincts in different counties overlap by a square metre or more, 12.42 km2
in all, 6.86 km2 of it between Allegany and Garrett (the largest single
overlap 1.45 km2, Allegany's 18-000 and Garrett's 9), and 371 pairs inside
one county overlap by 0.30 km2 in all (113 of them in Baltimore City). The
shared resolve step (statewide_precincts.resolve_overlaps, Virginia's) gives
ground across a county line to the precinct whose county the Census draws
there and ground inside a county to the precinct whose key comes first, and
the build stops if the layer holds another number of overlaps. Two counties
drawing one line differently is evidence for the state-publishing ask.

THE COUNTY FILE CARRIES WATER THE PRECINCTS DO NOT. Eleven counties on the
Chesapeake Bay and its rivers, and Baltimore City on the harbour, keep their
own floor for the share of points inside the county that land in one of its
precincts, each five points below what the build measured, because the
Census Bureau's county includes open water the precincts leave undrawn (SPEC
below gives each county's share and its water share). St. Mary's and
Worcester draw their precincts over their water and keep the general floor.

PACING. The service answers 1,000 records a request and the build waits a
second between requests.
"""

import datetime
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts"))

import statewide_precincts as sp  # noqa: E402

CROSS_OVERLAPS = 211   # pairs of precincts in two counties overlapping by 1 m2 or more
SAME_OVERLAPS = 371    # pairs in one county

LAYER = ("https://mdgeodata.md.gov/imap/rest/services/Boundaries/"
         "MD_ElectionBoundaries/FeatureServer/2")


def read(props):
    county = (props.get("COUNTY") or "").strip()
    label = (props.get("LABEL") or "").strip()
    if not re.match(r"^24\d{3}$", county) or not label:
        sp.fail(SPEC, "a record without a Maryland county code or a label: %r" % (props,))
    out = {"key": "%s:%s" % (county, label), "name": label, "countyFips": county}
    m = re.match(r"^(\d{2})-\d{3}$", label)
    if m and county != "24510":  # Baltimore City has no election districts
        out["district"] = str(int(m.group(1)))
    received = (props.get("SRC_DATE") or "").strip()
    try:
        out["received"] = datetime.datetime.strptime(received, "%Y%m%d").strftime("%Y-%m-%d")
    except ValueError:
        sp.fail(SPEC, "SRC_DATE %r is not a whole date: %r" % (received, props))
    return out


SPEC = sp.Spec(
    tag="md",
    label="build_md_precincts",
    layer=LAYER,
    user_agent="districtry/1.0 (+https://districtry.com/md/)",
    out_fields="COUNTY,LABEL,SRC_DATE",
    expect=2040,
    expect_counties=24,
    state_bbox={"minLng": -79.49, "minLat": 37.88, "maxLng": -75.04, "maxLat": 39.73},
    read=read,
    out_file="md-precincts.json",
    pace=1.0,
    page=1000,
    measure_field="Shape__Area",
    interval="4",  # 4 m: 7.6 MB, 1.92 MB gzipped, 2026-11-29
    required=("key", "name", "countyFips", "received"),
    resolve=lambda feats, counties: sp.resolve_overlaps(
        SPEC, feats, counties, CROSS_OVERLAPS, SAME_OVERLAPS),
    # The county file carries each county's water, which the precincts mostly
    # leave undrawn. Each floor is five points below the share of that
    # county's sample the build measured on 2026-11-29 (in brackets), beside
    # the share of the county the Census Bureau counts as water (TIGERweb
    # State_County layer 1, AREAWATER of AREALAND plus AREAWATER, that day).
    tiling_floor_by_county={
        "24003": 0.75,  # Anne Arundel County (0.805): water 29.4%
        "24005": 0.82,  # Baltimore County (0.870): 12.2%
        "24009": 0.58,  # Calvert County (0.635): 38.2%
        "24015": 0.77,  # Cecil County (0.825): 17.1%
        "24017": 0.70,  # Charles County (0.750): 28.8%
        "24019": 0.52,  # Dorchester County (0.570): 45.0%
        "24025": 0.79,  # Harford County (0.840): 17.0%
        "24029": 0.64,  # Kent County (0.695): 33.0%
        "24035": 0.63,  # Queen Anne's County (0.680): 27.2%
        "24039": 0.48,  # Somerset County (0.530): 47.6%
        "24041": 0.48,  # Talbot County (0.530): 43.7%
        "24510": 0.79,  # Baltimore city (0.840): 12.1%
    },
)

if __name__ == "__main__":
    sp.main(SPEC, __doc__)
