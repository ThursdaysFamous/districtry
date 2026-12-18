#!/usr/bin/env python3
"""
Build ut/data/app/ut-county-commissioners.json: the commission or council that
governs each of Utah's 29 counties, written down from each county's own page
and proved against it on every build.

    python3 ut/scripts/build_ut_county_commissioners.py            # read every page, prove every name, write
    python3 ut/scripts/build_ut_county_commissioners.py --check    # offline
    python3 ut/scripts/build_ut_county_commissioners.py --watch    # is every name still on its page?

The work is scripts/city_councils.py, the same module the City card's
councils and Nevada's county commissions use, which says what the proof is and
what it cannot prove. This file says which counties, how many seats each has,
and why. The seats are in ut/data/source/ut-county-commission-seats.json, kept
by hand.

WHICH BODY. The county's governing body as its own page names it: a
three-member commission in 22 counties, a council in Cache, Morgan, Salt Lake,
Summit, Tooele and Wasatch, and a seven-member commission in Grand. Salt Lake
County's mayor and Cache County's executive are elected officers outside the
council and are not seats here (gap ut-county-officials).

WHERE THE NAMES COME FROM, read on 2026-12-01 with the districtry token: each
county's commission or council page in the seats file.
Sevier's and Utah County's pages name each commissioner on a page of their
own, so each seat cites its own page. Cache County's site moved from
www.cachecounty.org (connection reset on robots.txt from this reader, and no
page in Adam's Chrome either, 2026-12-01) to www.cachecounty.gov, and Juab's
from www.co.juab.ut.us (the proxy's HTTP 503, upstream connection timeout, and
no page in Adam's Chrome) to juabcounty.gov; the new addresses were found
through a web search and read with the token.

HOW EACH COUNTY ELECTS, from the county's own page where it says:
  * Salt Lake: three members at large and six each by one district's voters.
    Grand: each member's voting district, five districts and two "All".
    Both district maps are drawn from the county's own map
    (ut/scripts/build_ut_commission_districts.py, held to these seats by
    `wards_file`).
  * Daggett, Summit, Uintah and Weber: every member by the whole county.
    Summit's page says a 2025 state law (H.B. 356) moves its council to
    districts.
  * Morgan (three districts and two at large) and Wasatch (five geographic
    regions and two at large): the at-large seats by the whole county; for the
    others the page does not say whether the whole county or a district's own
    voters elect them, so they say `by: "unknown"`.
  * The other 21: the page does not say, so every seat says `by: "unknown"`
    and the card says the page does not say, never "the whole county".

SEATS NAMED "Commissioner". Where a page gives no district or seat beside each
member, the seat is "Commissioner" (Summit's "Council member"). Chair titles
are left off: the board chooses its chair, and the card shows the seat.

RE-READ. Members elected on 3 November 2026 take office in January 2027:
read every page again after the first Monday of January.
.github/workflows/watch-city-council-pages.yml re-reads every page weekly.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "scripts"))

import city_councils as cc  # noqa: E402

COUNTIES = {
    "49001": "Beaver County", "49003": "Box Elder County", "49005": "Cache County",
    "49007": "Carbon County", "49009": "Daggett County", "49011": "Davis County",
    "49013": "Duchesne County", "49015": "Emery County", "49017": "Garfield County",
    "49019": "Grand County", "49021": "Iron County", "49023": "Juab County",
    "49025": "Kane County", "49027": "Millard County", "49029": "Morgan County",
    "49031": "Piute County", "49033": "Rich County", "49035": "Salt Lake County",
    "49037": "San Juan County", "49039": "Sanpete County", "49041": "Sevier County",
    "49043": "Summit County", "49045": "Tooele County", "49047": "Uintah County",
    "49049": "Utah County", "49051": "Wasatch County", "49053": "Washington County",
    "49055": "Wayne County", "49057": "Weber County",
}

# Seats per body as each county's page gives them on 2026-12-01: read the
# page, then change the number deliberately.
SEATS = {g: 3 for g in COUNTIES}
SEATS.update({"49005": 7, "49019": 7, "49029": 5, "49035": 9, "49043": 5,
              "49045": 5, "49051": 7})

SPEC = cc.Spec(
    tag="ut",
    label="build_ut_county_commissioners",
    user_agent="districtry/1.0 (+https://districtry.com/ut/)",
    seats_file="ut-county-commission-seats.json",
    out_file="ut-county-commissioners.json",
    wards_file="ut-commission-districts.json",
    seats=SEATS,
    units=COUNTIES,
    unknown_by=True,
    # 54 e-mail addresses and 39 numbers were written down on 2026-12-01;
    # these floors are about two thirds of each.
    min_emails=36,
    min_phones=26,
    # Salt Lake's and Grand's districts are drawn
    # (ut/scripts/build_ut_commission_districts.py)
    undrawn={},
)

if __name__ == "__main__":
    cc.main(SPEC, __doc__)
