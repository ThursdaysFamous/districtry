#!/usr/bin/env python3
"""
Build wy/data/app/wy-city-councils.json: the mayor and city council of each of
Wyoming's four cities of 25,000 people or more, written down from each city's
own pages and proved against them on every build.

    python3 wy/scripts/build_wy_city_councils.py            # read every page, prove every name, write
    python3 wy/scripts/build_wy_city_councils.py --check    # offline
    python3 wy/scripts/build_wy_city_councils.py --watch    # is every name still on its page?

The work is scripts/city_councils.py, which says what the proof is and what it
cannot prove. This file says which places, how many seats each has, and why
two cities' wards are not drawn. The seats are in
wy/data/source/wy-city-council-seats.json, kept by hand.

WHICH PLACES. The four the done standard counts (docs/expected-governments.json,
Census 2020 population of 25,000 or more): Cheyenne (65,132), Casper (59,038),
Gillette (33,403) and Laramie (31,407). Wyoming's other cities and towns name
nobody on the City or Town card, and gap wy-municipal-officeholders says so.

WHERE THE NAMES COME FROM, read on 2026-11-28 with the districtry token:
  * Cheyenne: the page the city keeps for each council member and for the
    mayor. 307-637-6357, printed on seven of the nine members' pages, is the
    council office's; the mayor's page prints the mayor's office line and
    mailbox (307-637-6300, mayor@), which are the office's too.
  * Casper: the Mayor and City Council page on the city's new site
    (www.casperwy.gov/government/city_council/index.php; the old
    casperwy.gov/government/city_council_and_manager pages answer 404), which
    lists the nine councilors by ward, each with an e-mail address and a
    number.
  * Gillette: the page the city keeps for each council member and for the
    mayor, each printing that person's number; the only e-mail address the
    pages print is the city's own (gillette@).
  * Laramie: the City Council Members page, which lists the nine members by
    ward, each with an e-mail address and, for eight, a number. The page also
    carries a stray link to another person's address just before the vice
    mayor's own; it is not shipped.

HOW EACH CITY ELECTS, each read on 2026-11-28:
  * Cheyenne: the City Council page: nine members, three elected from each of
    the three wards for staggered four-year terms; "the Mayor, who is elected
    at-large for a four-year term".
  * Casper: the City Council page: "The nine members of the City Council are
    elected from three different wards to 4-year terms"; its member list marks
    one councilor of Ward III as mayor and one of Ward II as vice mayor.
  * Gillette: the 2026 election page offers "a Mayoral seat, and three (3)
    full-term Council seats", one in each ward, and each member's page says
    which ward elected the member.
  * Laramie: the City Council Members page: nine members "elected from three
    wards, with three members from each ward"; "The mayor and the vice-mayor
    are selected by the City Council every two years".

WARDS. Casper's and Cheyenne's wards are drawn by the City Council District
layer (wy/scripts/build_wy_city_wards.py), whose --check holds every drawn ward
to a seat here. Gillette's and Laramie's are not (`NOT_DRAWN` below).

RE-READ. Wyoming's cities elected councilors on 3 November 2026, and the
winners take office in January 2027 (Casper's and Laramie's pages give terms
ending in January 2027; Cheyenne's give terms ending in 2026; Gillette's
election page offered the mayor's seat and one seat in each ward). Read every
city again after the first council meeting of January 2027.
.github/workflows/watch-city-council-pages.yml re-reads every page weekly.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "scripts"))

import city_councils as cc  # noqa: E402

# Seats per place, the mayor included, as each city's own pages give them on
# 2026-11-28. A charter or ordinance change moves these legitimately: read the
# page, then change the number deliberately.
SEATS = {
    "5613900": 10,  # Cheyenne: mayor and 9 ward members
    "5613150": 9,   # Casper: 9 ward councilors, one the mayor
    "5631855": 7,   # Gillette: mayor and 6 ward members
    "5645050": 9,   # Laramie: 9 ward members, one the mayor
}

# Cities whose wards elect seats and are not drawn, each with why (the card
# says this app does not draw its wards yet).
NOT_DRAWN = {
    "5631855": "its ward map is on the city's own map server, which reset every "
               "connection this project made on 2026-11-28 before answering",
    "5645050": "it publishes its ward map only as a picture (a PDF drawn in March "
               "2022), not as lines this app can draw",
}

SPEC = cc.Spec(
    tag="wy",
    label="build_wy_city_councils",
    user_agent="districtry/1.0 (+https://districtry.com/wy/)",
    seats_file="wy-city-council-seats.json",
    out_file="wy-city-councils.json",
    seats=SEATS,
    # 27 members' e-mail addresses and 25 numbers were written down on
    # 2026-11-28; these floors are about two thirds of each.
    min_emails=18,
    min_phones=16,
    wards_file="wy-city-wards.json",
    undrawn=NOT_DRAWN,
)

if __name__ == "__main__":
    cc.main(SPEC, __doc__)
