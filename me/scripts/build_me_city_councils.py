#!/usr/bin/env python3
"""
Build me/data/app/me-city-councils.json: the mayor and City Council of each of
Maine's four cities of 25,000 people or more, written down from each city's
own pages and proved against them on every build.

    python3 me/scripts/build_me_city_councils.py            # read every page, prove every name, write
    python3 me/scripts/build_me_city_councils.py --check    # offline
    python3 me/scripts/build_me_city_councils.py --watch    # is every name still on its page?

The work is scripts/city_councils.py, which says what the proof is and what it
cannot prove. This file says which places, how many seats each has, and how
each elects. The seats are in me/data/source/me-city-council-seats.json, kept
by hand.

WHICH PLACES. The four the done standard counts (docs/expected-governments.json,
Census 2020 population of 25,000 or more): Portland (68,408), Lewiston
(37,121), Bangor (31,753) and South Portland (26,498). Maine's other towns and
cities name nobody on the Town or City card, and gap me-municipal-officeholders
says so.

WHERE THE NAMES COME FROM, read on 2026-11-28:
  * Portland: the Council Bios page (www.portlandmaine.gov/council-bios). Its
    text is not in the page: the page lists nine staff records by id and its
    script fetches each from CivicPlus's content service with a read-only key
    the page gives every visitor, so the page is read through that feed, the
    way the page reads it (me/scripts/portland_council_feed.py), and each
    record gives the councilor's name, seat, e-mail address and number. The
    records give a year each term ends, and two of them (At large, Pious Ali;
    District 3, Regina Phillips) still say 2025; the City Council page's own
    list of members, edited on the content service on 21 July 2026, names the
    same nine people in the same seats, so the two are named. www.portlandmaine.gov
    sends its certificate without the intermediate that signed it (Network
    Solutions RSA OV SSL CA 3, measured 2026-11-28 with openssl s_client:
    "unable to verify the first certificate"), so it is read with the pinned
    "netsol-rsa-ov-ca3" in scripts/aia_bundle.py added to the roots, never with
    verification off. The council's office line is 207-874-8300.
  * Lewiston: the page the city keeps for each official, which prints the
    official's e-mail address and a number; 207-513-3121, printed on five of
    the eight pages, is the office's.
  * Bangor: the city's staff directory for the City Council, which lists the
    nine councilors and their e-mail addresses. The council's Committee
    Assignments for 2026-2027, dated 16 November 2026, name the same nine.
  * South Portland: the city's staff directory for the City Council, which
    lists the seven councilors with their seats, e-mail addresses and, for
    five, a number.

HOW EACH CITY ELECTS, each read on 2026-11-28:
  * Portland: five district councilors and three at large, each for three
    years, and the mayor. In the city's results of the 3 November 2026
    election (unofficial, published on the content service that day), the
    District 4 contest drew votes only in precincts 4-1 and 4-2, District 5
    only in 5-1 and 5-2, and the at-large contest in all eleven precincts.
  * Lewiston: the official results of 7 November 2023 list each council
    contest as "EligibleWards-Precincts: Only Ward N" and the mayor's as "All".
  * Bangor: the City Council page: nine councilors "elected at-large", three
    each November for three-year terms; "Immediately following election in
    November, the Council selects one of its members to serve as Council Chair
    for the year. The Council Chair serves as Mayor."
  * South Portland: the city charter, section 207: seven councilors, "each of
    whom shall be elected by the registered voters of the entire city", two at
    large and one from each of the five voting districts; section 211: the
    council elects one of its members as chairman, who "shall also be
    designated as mayor". So no South Portland seat is elected by a district's
    own voters, and its districts are not drawn.

WARDS. Portland's five districts and Lewiston's seven wards are drawn by the
City Ward layer (me/scripts/build_me_city_wards.py, from each city's own
map), whose --check holds every drawn ward to a seat here.

RE-READ. Portland and South Portland seat the councilors elected on
3 November 2026 at their inaugurations on 7 December 2026; Portland's
District 5 and one at-large seat change hands then (its results above). Read
both again after that day. Lewiston's mayor and three of its councilors serve
until 4 January 2027. .github/workflows/watch-city-council-pages.yml re-reads
every page weekly.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "scripts"))
sys.path.insert(0, HERE)

import city_councils as cc  # noqa: E402
import portland_council_feed  # noqa: E402

# Seats, the mayor included, as each city's own pages give them on 2026-11-28.
# A charter change moves this legitimately: read the page, then change the
# number deliberately.
SEATS = {
    "2360545": 9,  # Portland: mayor, 5 district and 3 at-large councilors
    "2338740": 8,  # Lewiston: mayor and 7 ward councilors
    "2302795": 9,  # Bangor: 9 councilors, one the Council Chair who serves as mayor
    "2371990": 7,  # South Portland: 7 councilors, one the chairman designated mayor
}

SPEC = cc.Spec(
    tag="me",
    label="build_me_city_councils",
    user_agent="districtry/1.0 (+https://districtry.com/me/)",
    seats_file="me-city-council-seats.json",
    out_file="me-city-councils.json",
    seats=SEATS,
    # 33 councilors' e-mail addresses and 17 numbers were written down on
    # 2026-11-28; these floors are about two thirds of each.
    min_emails=22,
    min_phones=11,
    wards_file="me-city-wards.json",
    readers={"https://www.portlandmaine.gov/council-bios": portland_council_feed.text},
    intermediates={"www.portlandmaine.gov": "netsol-rsa-ov-ca3"},
)

if __name__ == "__main__":
    # the feed reader's offline asserts, so every --check exercises it
    portland_council_feed._selftest()
    cc.main(SPEC, __doc__)
