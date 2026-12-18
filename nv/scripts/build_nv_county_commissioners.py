#!/usr/bin/env python3
"""
Build nv/data/app/nv-county-commissioners.json: the board of county
commissioners of each of Nevada's 16 counties other than Carson City, written
down from each county's own page and proved against it on every build.

    python3 nv/scripts/build_nv_county_commissioners.py            # read every page, prove every name, write
    python3 nv/scripts/build_nv_county_commissioners.py --check    # offline
    python3 nv/scripts/build_nv_county_commissioners.py --watch    # is every name still on its page?

The work is scripts/city_councils.py, the same module the City card's
councils use, which says what the proof is and what it cannot prove. This file
says which counties, how many seats each has, and which page was read by hand.
The seats are in nv/data/source/nv-county-commission-seats.json, kept by hand.

WHICH COUNTIES. Nevada's 17 counties less Carson City, a consolidated
municipality whose mayor and Board of Supervisors are the City card's
(nv/scripts/build_nv_city_councils.py); its County card points there.

WHY THE COUNTIES' OWN PAGES. The Secretary of State's results site
(silverstateelection.nv.gov) and www.nvsos.gov both answer this project's
reader with an Incapsula challenge (measured 2026-11-30), which is an access
control and is not worked around, so no statewide list of winners was read.
Each county's own commissioners page names its sitting members, which is
also what a reader needs until January.

WHERE THE NAMES COME FROM, read on 2026-11-30 with the districtry token:
each county's commissioners page in the seats file, except Esmeralda's.
accessesmeralda.com's robots.txt disallows every path to every client, so its
page was read once by hand in Adam's Chrome and is kept as an excerpt
(nv/data/source/councils/). Eureka's bare host answered the token with HTTP
403 and its www host with 200; the seats file cites the www page. Lander's
board page names nobody, so each seat cites its own district page.

HOW EACH COUNTY ELECTS, from the county's own page where it says, and Nevada
law (Chapter 244 of the Nevada Revised Statutes as the Legislative Counsel
Bureau publishes it, read on 2026-11-30 with the districtry token):
  * Clark (NRS 244.016, a county of 700,000 or more) and Washoe (NRS 244.014,
    100,000 to 700,000): each commissioner is elected by one district's
    voters, which Washoe's page also says. Clark's page says only "elected
    from geographic districts", the words Lyon's page uses for seats it then
    says the whole county elects, so Clark's card cites the statute alone.
    Clark's districts are drawn from the county's own map
    (nv/scripts/build_nv_commission_districts.py, held to these seats by
    `wards_file`); Washoe's map is licensed for internal use only, so it is
    not drawn (gap nv-commission-district-maps).
  * Douglas, Lyon and Storey: the county's page says every commissioner is
    elected by the whole county and lives in the district the seat is for.
    Eureka's says its members are elected at large.
  * The other ten: the page does not say. NRS 244.050 lets a county of fewer
    than 100,000 people elect by district or at large, so the seat says
    `by: "unknown"` and the card says the page does not say, never "the whole
    county".

SEATS NAMED "Commissioner". Eureka, Pershing, Storey and White Pine's pages
give no district or seat beside each member, so each seat is "Commissioner".
Chair titles are left off: the board chooses its chair, and the card shows
the seat.

RE-READ. Commissioners elected on 3 November 2026 take office on the first
Monday of January (NRS 244.030), 4 January 2027: read every page again after
that day. .github/workflows/watch-city-council-pages.yml re-reads every page
weekly except Esmeralda's, which nv/WATCH.md re-reads by hand.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "scripts"))

import city_councils as cc  # noqa: E402

# Nevada's counties by Census id, less Carson City (32510)
COUNTIES = {
    "32001": "Churchill County", "32003": "Clark County", "32005": "Douglas County",
    "32007": "Elko County", "32009": "Esmeralda County", "32011": "Eureka County",
    "32013": "Humboldt County", "32015": "Lander County", "32017": "Lincoln County",
    "32019": "Lyon County", "32021": "Mineral County", "32023": "Nye County",
    "32027": "Pershing County", "32029": "Storey County", "32031": "Washoe County",
    "32033": "White Pine County",
}

# Seats per board as each county's page gives them on 2026-11-30 (NRS 244.011
# lets a smaller county go from three to five by ordinance): read the page,
# then change the number deliberately.
SEATS = {
    "32001": 3, "32003": 7, "32005": 5, "32007": 5, "32009": 3, "32011": 3,
    "32013": 5, "32015": 5, "32017": 5, "32019": 5, "32021": 3, "32023": 5,
    "32027": 3, "32029": 3, "32031": 5, "32033": 5,
}

SPEC = cc.Spec(
    tag="nv",
    label="build_nv_county_commissioners",
    user_agent="districtry/1.0 (+https://districtry.com/nv/)",
    seats_file="nv-county-commission-seats.json",
    out_file="nv-county-commissioners.json",
    wards_file="nv-commission-districts.json",
    seats=SEATS,
    units=COUNTIES,
    unknown_by=True,
    # 35 e-mail addresses and 37 numbers were written down on 2026-11-30;
    # these floors are about two thirds of each.
    min_emails=23,
    min_phones=25,
    # Clark's districts are drawn (nv/scripts/build_nv_commission_districts.py);
    # Washoe's map is licensed for internal use only
    undrawn={
        "32031": "Washoe County's commission districts are not drawn (gap nv-commission-district-maps)",
    },
    excerpts={
        "https://www.accessesmeralda.com/county_offices/commissioners/index.php":
            "councils/esmeralda-2026-11-30.txt",
    },
)

if __name__ == "__main__":
    cc.main(SPEC, __doc__)
