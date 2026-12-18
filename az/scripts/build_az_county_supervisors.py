#!/usr/bin/env python3
"""
Build az/data/app/az-county-supervisors.json: each of Arizona's 15 counties'
board of supervisors, seat by seat, written down by hand from the county's own
website and proved against it on every build.

    python3 az/scripts/build_az_county_supervisors.py            # read every page, prove every name, write
    python3 az/scripts/build_az_county_supervisors.py --check    # offline
    python3 az/scripts/build_az_county_supervisors.py --watch    # is every name still on its page?

The work is scripts/city_councils.py, the same module the City card's
councils and Nevada's and Utah's county commissions use, which says what the
proof is and what it cannot prove. This file says which counties, how many
seats each has, and why. The seats are in
az/data/source/az-county-supervisor-seats.json, kept by hand.

WHO GOVERNS AN ARIZONA COUNTY. A board of supervisors, one elected from each
supervisorial district by that district's voters (Arizona Revised Statutes
11-213), five members in a county of 175,000 people or more and three in a
smaller one unless its voters chose five (11-211, read on the Legislature's
site, azleg.gov, 2026-11-28). Every supervisor is elected at the general
election at which the President is elected, takes office on 1 January after
it and serves four years (11-211(A)), so the boards elected in November 2024
serve until 1 January 2029. A vacancy is filled by the other supervisors and
the clerk of the board, who appoint a resident of the district (11-213(B)).
No Arizona county has a charter government. So every seat says `by: "ward"`,
from the statute, wherever the county's page says which district a member
holds.

WHERE THE NAMES COME FROM. Each county's own website, which names each
supervisor beside their district, read on 2026-11-28 (and Greenlee's on
2026-12-06). No state office lists Arizona's supervisors; the County
Supervisors Association of Arizona is an association of the counties, so it
is not a source of names. Pima's home page names the supervisors in the data
its own page script draws them from, which the page text includes.

SEVEN PAGES WERE READ ONCE BY HAND IN ADAM'S CHROME (Adam, 2026-11-25: one-off
reads of a public page that refuses automated readers): Apache, Coconino,
Graham, Navajo, Pinal, Santa Cruz and Yuma answered this project's reader with
HTTP 403 on 2026-11-28. Each read is kept as a dated excerpt in
az/data/source/supervisors/, which the build proves the names against in place
of the page, and the card says the page was read by hand. Never a weekly
source.

TWO COUNTIES ARE NOT SEAT BY SEAT:
  * Greenlee's page (https://www.greenlee.az.gov/board-of-supervisors/, read
    2026-12-06 with the districtry token: the site's certificate had expired
    on 2026-11-28 and was renewed by then) names its three supervisors with
    their board roles and no district, so each seat says `by: "unknown"` and
    the county's `how` says the page does not say which district each holds.
  * La Paz names nobody. The address its website used, lapazcountyaz.org,
    serves a domain parking page (2026-11-28, with this reader and in Adam's
    Chrome), and no other website of the county's was found. Its three seats
    are 11-211's number for a county under 175,000 people (La Paz had 16,557
    in 2020) unless its voters chose five, which no page read says; the card
    shows no number for a board it names nobody on. The parking page is the
    page cited, so --watch notices when the address serves something else.
  Both are on the letters list.

WHAT IS NOT CARRIED. Contacts and board roles (the board chooses its chair).
The county's other elected officers are not named (gap az-county-officials).

THE DISTRICTS each seat names are drawn where a county publishes a map of them
(az/scripts/build_az_supervisor_districts.py, held to these seats by
`wards_file`); `UNDRAWN` says why the others are not.

RE-READ. The weekly job (.github/workflows/watch-city-council-pages.yml)
re-reads every page with --watch; the hand-read pages are re-read by hand
monthly (az/WATCH.md). The next election is November 2028.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "scripts"))

import city_councils as cc  # noqa: E402

COUNTIES = {
    "04001": "Apache County", "04003": "Cochise County", "04005": "Coconino County",
    "04007": "Gila County", "04009": "Graham County", "04011": "Greenlee County",
    "04012": "La Paz County", "04013": "Maricopa County", "04015": "Mohave County",
    "04017": "Navajo County", "04019": "Pima County", "04021": "Pinal County",
    "04023": "Santa Cruz County", "04025": "Yavapai County", "04027": "Yuma County",
}

# Seats per board as each county's page gives them (La Paz: 11-211's number,
# see the docstring): read the page, then change the number deliberately.
SEATS = {g: 3 for g in COUNTIES}
SEATS.update({"04005": 5, "04013": 5, "04015": 5, "04017": 5, "04019": 5,
              "04021": 5, "04025": 5, "04027": 5})

# Pages read once by hand in Adam's Chrome, each kept as a dated excerpt.
EXCERPTS = {
    "https://www.apachecountyaz.gov/": "supervisors/apache-2026-11-28.txt",
    "https://www.coconino.az.gov/104/Board-of-Supervisors": "supervisors/coconino-2026-11-28.txt",
    "https://www.graham.az.gov/191/Board-of-Supervisors": "supervisors/graham-2026-11-28.txt",
    "https://www.navajocountyaz.gov/493/Leadership": "supervisors/navajo-2026-11-28.txt",
    "https://www.pinal.gov/374/Board-of-Supervisors": "supervisors/pinal-2026-11-28.txt",
    "https://www.santacruzcountyaz.gov/": "supervisors/santa-cruz-2026-11-28.txt",
    "https://www.yumacountyaz.gov/government/board-of-supervisors/board-members":
        "supervisors/yuma-2026-11-28.txt",
}

# Counties whose districts elect seats and are not drawn, and why (measured
# 2026-12-06; az/scripts/build_az_supervisor_districts.py's docstring has the
# addresses).
UNDRAWN = {
    "04001": "no map of Apache County's supervisor districts published by the county was found",
    "04007": "Gila County's published election map layer holds no districts",
    "04009": "Graham County's map licence sells the extraction of its data",
    "04023": "Santa Cruz County's published map draws five districts and its page names "
             "three supervisors",
}

SPEC = cc.Spec(
    tag="az",
    label="build_az_county_supervisors",
    user_agent="districtry/1.0 (+https://districtry.com/az/)",
    seats_file="az-county-supervisor-seats.json",
    out_file="az-county-supervisors.json",
    wards_file="az-supervisor-districts.json",
    seats=SEATS,
    units=COUNTIES,
    unknown_by=True,
    excerpts=EXCERPTS,
    undrawn=UNDRAWN,
)

if __name__ == "__main__":
    cc.main(SPEC, __doc__)
