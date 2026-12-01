#!/usr/bin/env python3
"""
Build wy/data/app/wy-county-commissioners.json: the board of county
commissioners of each of Wyoming's 23 counties, written down from each
county's own page and proved against it on every build.

    python3 wy/scripts/build_wy_county_commissioners.py            # read every page, prove every name, write
    python3 wy/scripts/build_wy_county_commissioners.py --check    # offline
    python3 wy/scripts/build_wy_county_commissioners.py --watch    # is every name still on its page?

The work is scripts/city_councils.py, the same module the City card's
councils and Nevada's and Utah's county boards use, which says what the proof
is and what it cannot prove. This file says which counties, how many seats
each has, and which pages were read by hand. The seats are in
wy/data/source/wy-county-commission-seats.json, kept by hand.

WHY THE COUNTIES' OWN PAGES. The Secretary of State's 2024 results carry
federal, state and legislative races only (read 2026-11-30); county
commissioner races are on the counties' own sites. Each county's own
commissioners page names its sitting members, which is also what a reader
needs until January.

WHERE THE NAMES COME FROM, read on 2026-11-30 and 2026-12-01 with the
districtry token: each county's commissioners page in the seats file, except
two read once by hand in Adam's Chrome on 2026-12-01 and kept as excerpts
(wy/data/source/councils/). www.crookcounty.wy.gov's robots.txt says
"Disallow: /" to every client. www.natronacounty-wy.gov answered the token
with HTTP 403 on its home page (2026-11-30). Sublette's and Sweetwater's
board pages name nobody, so each cites its commissioner profiles page.

HOW EACH COUNTY ELECTS. No county's page says whether the whole county or a
district's own voters elect its commissioners, and no Wyoming statute was
read, so every seat says `by: "unknown"` and the card says the page does not
say, never "the whole county". Fremont's page gives each member a district
number, and the card shows it.

SEATS NAMED "Commissioner". Every page but Fremont's gives no district or
seat beside each member, so each seat is "Commissioner". Chair titles are
left off: the board chooses its chair, and the card shows the seat.

CONTACTS LEFT OFF where a page's link contradicts what it prints (the
module's rule): Big Horn's Dave Neves; Campbell's Bob Jordan, Jerry Means and
Scott Clem; and Sweetwater's Mary E. Thoman. Fremont's Jennifer Wilson's
"Email Me" link sends to an address under another surname, so it is left off
too.

RE-READ. Commissioners elected on 3 November 2026 take office in January
2027 (Sublette's profiles page says 4 January): read every page again after
the first Monday of January. .github/workflows/watch-city-council-pages.yml
re-reads every page weekly except Crook's and Natrona's, which wy/WATCH.md
re-reads by hand.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "scripts"))

import city_councils as cc  # noqa: E402

COUNTIES = {
    "56001": "Albany County", "56003": "Big Horn County", "56005": "Campbell County",
    "56007": "Carbon County", "56009": "Converse County", "56011": "Crook County",
    "56013": "Fremont County", "56015": "Goshen County", "56017": "Hot Springs County",
    "56019": "Johnson County", "56021": "Laramie County", "56023": "Lincoln County",
    "56025": "Natrona County", "56027": "Niobrara County", "56029": "Park County",
    "56031": "Platte County", "56033": "Sheridan County", "56035": "Sublette County",
    "56037": "Sweetwater County", "56039": "Teton County", "56041": "Uinta County",
    "56043": "Washakie County", "56045": "Weston County",
}

# Seats per board as each county's page gives them on 2026-12-01: read the
# page, then change the number deliberately.
SEATS = {g: 3 for g in COUNTIES}
SEATS.update({g: 5 for g in ("56005", "56007", "56009", "56013", "56021", "56025",
                             "56029", "56033", "56035", "56037", "56039", "56045")})

SPEC = cc.Spec(
    tag="wy",
    label="build_wy_county_commissioners",
    user_agent="districtry/1.0 (+https://districtry.com/wy/)",
    seats_file="wy-county-commission-seats.json",
    out_file="wy-county-commissioners.json",
    seats=SEATS,
    units=COUNTIES,
    unknown_by=True,
    # 63 e-mail addresses and 67 numbers were written down on 2026-12-01;
    # these floors are about two thirds of each.
    min_emails=42,
    min_phones=44,
    excerpts={
        "https://www.crookcounty.wy.gov/elected_officials/commissioners/index.php":
            "councils/crook-2026-12-01.txt",
        "https://www.natronacounty-wy.gov/299/Members":
            "councils/natrona-2026-12-01.txt",
    },
)

if __name__ == "__main__":
    cc.main(SPEC, __doc__)
