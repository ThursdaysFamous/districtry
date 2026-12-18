#!/usr/bin/env python3
"""
Build mt/data/app/mt-city-councils.json: the mayor and city council or
commission of each of Montana's six cities of 25,000 people or more, and
Butte-Silver Bow's chief executive and Council of Commissioners, written down
from each city's own pages and proved against them on every build.

    python3 mt/scripts/build_mt_city_councils.py            # read every page, prove every name, write
    python3 mt/scripts/build_mt_city_councils.py --check    # offline
    python3 mt/scripts/build_mt_city_councils.py --watch    # is every name still on its page?

The work is scripts/city_councils.py, which says what the proof is and what it
cannot prove. This file says which places, how many seats each has, and which
page was read by hand. The seats are in mt/data/source/mt-city-council-seats.json,
kept by hand.

WHICH PLACES. The six the done standard counts (docs/expected-governments.json,
Census 2020 population of 25,000 or more): Billings (117,116), Missoula
(73,489), Great Falls (60,442), Bozeman (53,293), Butte-Silver Bow (the part
of the consolidated city and county outside the town of Walkerville, 34,494)
and Helena (32,091). Montana's other cities and towns name nobody on the City
or Town card, and gap mt-municipal-officeholders says so.

WHERE THE NAMES COME FROM, read on 2026-11-28 with the districtry token:
  * Billings: the City Council page of the city's staff directory, which lists
    the mayor and the ten council members by ward, each with an e-mail address
    and a number. 406.657.8433 is the council office's.
  * Missoula: the City Council page of the city's staff directory, which lists
    the twelve members by ward, each with an e-mail address and a number, and
    the mayor's own page in the same directory. The mayor's page prints the
    Mayor's Office's mailbox and line, which the directory prints for four of
    the office's staff as well, so neither ships as the mayor's own.
  * Great Falls: the journal of the City Commission's meeting of 4 November
    2026 on the city's Agenda Center, because the City Commission page and its
    directory name no one. It lists the four commissioners present and the
    mayor, excused. No page of the city's prints a member's own contact.
  * Bozeman: the City Commission page, which answers this project's reader
    with HTTP 403, so it was read once by hand in Adam's Chrome on 2026-11-28
    and is kept as an excerpt (mt/data/source/councils/). It prints no
    member's contact.
  * Butte-Silver Bow: the Council of Commissioners page of the city and
    county's staff directory, which lists the twelve commissioners by
    district, each with an e-mail address and a number, and the Chief
    Executive's Office page, which lists the chief executive with an e-mail
    address and a number that the page prints for one of the office's staff
    as well, so the number is the office's.
  * Helena: the Mayor and Commissioners page, which lists all five, each with
    an e-mail address; it prints 406-447-8410 beside all five, so that number
    is the commission office's.

HOW EACH CITY ELECTS, each read on 2026-11-28:
  * Billings: the city's charter (Montana State University's Local Government
    Center keeps the copy read), section 3.03: "Two (2) Councilmembers shall
    be elected from each ward"; section 3.04: the mayor "shall be elected at
    large".
  * Missoula: the City Council page: "divided into six wards. Each ward has
    two representatives"; the mayor's page: "Missoula voters elected Andrea
    Davis as mayor".
  * Great Falls: the City Commission page: "The Mayor and Commissioners are
    elected at-large".
  * Bozeman: the City Commission page: four members "elected by the voters of
    the city at large", and a mayor elected at large for four years who serves
    the first two as deputy mayor.
  * Butte-Silver Bow: no page of the city and county's says. Its official
    precinct results of the 7 June 2022 primary (filed with a legislative
    committee in 2024) list the chief executive's race in all 31 precincts and
    each commissioner district's race in only two to eight of them.
  * Helena: the city's charter (the Local Government Center's copy), section
    2.01: "Members of the commission shall be nominated and elected at large",
    the mayor among the five.

WARDS. Billings', Missoula's and Butte-Silver Bow's wards or districts are
drawn by the City Council District layer (mt/scripts/build_mt_city_wards.py),
whose --check holds every drawn ward to a seat here. The other three elect
every seat at large.

RE-READ. Butte-Silver Bow elects in even-numbered years (its June 2022
primary results list the chief executive's race and six districts' races), and
a seat it filled in November 2026 changes hands in January 2027: read its pages
again after the first council meeting of January 2027. Great Falls holds its
city elections in odd-numbered years (its City Commission page), Bozeman's
terms on its page began in January 2024 or 2026, and the Billings mayor's term
on the city's page ends in December 2029. Bozeman and Butte-Silver Bow each had
a study commission review its form of government in 2026 (the Local Government
Center's voter review pages list both); re-read either when a change it
adopted takes effect. .github/workflows/watch-city-council-pages.yml re-reads
every page weekly except Bozeman's, which mt/WATCH.md re-reads by hand.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "scripts"))

import city_councils as cc  # noqa: E402

# Seats per place, the mayor or chief executive included, as each city's own
# pages give them on 2026-11-28. A charter or ordinance change moves these
# legitimately: read the page, then change the number deliberately.
SEATS = {
    "3006550": 11,  # Billings: mayor and 10 ward members
    "3050200": 13,  # Missoula: mayor and 12 ward members
    "3032800": 5,   # Great Falls: mayor and 4 commissioners, all at large
    "3008950": 5,   # Bozeman: mayor, deputy mayor and 3 commissioners, all at large
    "3011397": 13,  # Butte-Silver Bow: chief executive and 12 district commissioners
    "3035600": 5,   # Helena: mayor and 4 commissioners, all at large
}

SPEC = cc.Spec(
    tag="mt",
    label="build_mt_city_councils",
    user_agent="districtry/1.0 (+https://districtry.com/mt/)",
    seats_file="mt-city-council-seats.json",
    out_file="mt-city-councils.json",
    seats=SEATS,
    # 41 e-mail addresses and 35 numbers were written down on 2026-11-28;
    # these floors are about two thirds of each.
    min_emails=27,
    min_phones=23,
    wards_file="mt-city-wards.json",
    excerpts={
        "https://www.bozemanmt.gov/departments/city-commission":
            "councils/bozeman-2026-11-28.txt",
    },
)

if __name__ == "__main__":
    cc.main(SPEC, __doc__)
