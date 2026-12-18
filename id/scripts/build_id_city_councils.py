#!/usr/bin/env python3
"""
Build id/data/app/id-city-councils.json: the mayor and council of each of
Idaho's thirteen cities of 25,000 people or more, written down from each
city's own pages and proved against them on every build.

    python3 id/scripts/build_id_city_councils.py            # read every page, prove every name, write
    python3 id/scripts/build_id_city_councils.py --check    # offline
    python3 id/scripts/build_id_city_councils.py --watch    # is every name still on its page?

The work is scripts/city_councils.py, which says what the proof is and what it
cannot prove. This file says which places, how many seats each has, and which
pages were read by hand. The seats are in id/data/source/id-city-council-seats.json,
kept by hand.

WHICH PLACES. The thirteen the done standard counts (docs/expected-governments.json,
Census 2020 population of 25,000 or more): Boise (235,684), Meridian
(117,635), Nampa (100,200), Idaho Falls (64,818), Caldwell (59,996),
Pocatello (56,320), Coeur d'Alene (54,628), Twin Falls (51,807), Rexburg
(39,409), Post Falls (38,485), Lewiston (34,203), Eagle (30,346) and Moscow
(25,435). Idaho's other 186 cities name nobody on the City card, and gap
id-municipal-officeholders says so.

WHERE THE NAMES COME FROM, read on 2026-11-28 with the districtry token except
where it says otherwise:
  * Boise: the City Council page and the mayor's page; the members' own pages
    print no address or number of their own.
  * Meridian: the City Council page, with an e-mail address beside each
    member, and the Meet the Mayor page, with the mayor's e-mail address and
    number in its Contact the Mayor box. The city's site answers this
    project's reader with HTTP 403 on its pages (its robots.txt is not
    found), so both were read once by hand in Adam's Chrome and are kept as
    excerpts (id/data/source/councils/).
  * Nampa: the City Council page, whose photo caption names each member's
    district and the mayor. The city's site answers this project's reader
    with HTTP 403, robots.txt included, so it was read once by hand in Adam's
    Chrome and is kept as an excerpt. (nampa.gov and nampaidaho.gov, the
    other names the city's .gov listing gives, did not answer a robots.txt
    read through this project's network that day.)
  * Idaho Falls: the directory of the Mayor and City Council, with a number
    beside the mayor and each member; (208) 612-8100 is the city's.
  * Caldwell: the City Council page, with an e-mail address and a number
    beside each member, and the About the Mayor page; mayorsoffice@,
    comments@ and 208-455-3000 are the city's.
  * Pocatello: the City Council page, with an e-mail address beside each
    member; mayor@ and 208-234-6163 are the mayor's office.
  * Coeur d'Alene: the Council Members page and the mayor's page. The
    Council Members page still prints term dates that ended in January 2024
    and January 2026; the council's minutes of 3 November 2026 list the same
    six councilors and the mayor present, so the names are current.
  * Twin Falls: the City Council page, with an e-mail address beside each
    member. It also links two addresses with no name beside them, which are
    not shipped.
  * Rexburg: the City Council Biographies page, which fills itself in from
    data it carries inline (scripts/city_councils.py reads that data).
  * Post Falls: the City Council page, with an e-mail address beside each
    member, and the Mayor page.
  * Lewiston: the Mayor and City Council page and each member's page, which
    prints the member's e-mail address and number. The mayor's page prints
    the city's main number with an extension, which is not shipped.
  * Eagle: the City Council page and the Mayor's Office page, which prints
    the mayor's e-mail address; electedofficials@ and 208-939-6813 are the
    city's.
  * Moscow: the City Council page and the mayor's page; their e-mail links
    are contact forms, and council@ is the council's.

HOW EACH CITY ELECTS. Idaho Code section 50-707A requires a city of 100,000
people or more to elect its council by district and lets a smaller city do so
by ordinance; section 50-402 sets the general city election at which "all
mayors and councilmen" are chosen by the city's qualified electors.
  * Boise, Meridian and Nampa: one member from each of six districts, under
    section 50-707A; Meridian's and Nampa's council pages say elections by
    district began in November 2023.
  * Idaho Falls: the city code, Title 1, chapter 6 (section 1-6-9), numbers
    the six seats and draws no districts (the city's own PDF).
  * Caldwell: the city's Elections page, "All City Council positions are
    'at-large'".
  * Pocatello, Lewiston and Moscow: each council page says its members are
    elected at large.
  * Coeur d'Alene: the Mayor and Council page, "elected by the citizens of
    Coeur d'Alene".
  * Twin Falls: Twin Falls County's abstract canvass of the 4 November 2025
    election, in which Seats 1 and 5 were each reported from all 24 precincts
    with the same 2,649 ballots cast; the city code, sections 1-2-1 and 1-2-2,
    has the council choose the mayor from its members and the mayor appoint
    a vice mayor (American Legal's code library, read once by hand in Adam's
    Chrome).
  * Rexburg: the city's 2025 election page offered "3 City Council Seats" with
    no numbers or districts, and the council chapter of its code (2.2, read
    once by hand in Adam's Chrome on the city's code site) has no district
    section.
  * Post Falls: the city code, sections 2.04.020 and 2.04.040, numbers six
    seats under section 50-707 and draws no districts (Municode, read once by
    hand in Adam's Chrome).
  * Eagle: the city code, sections 1-9-2 and 1-9-6, where more than one seat
    is filled the candidates with the most votes win (American Legal's code
    library, read once by hand in Adam's Chrome).

WARDS. The districts of Boise, Meridian and Nampa are drawn by the City
Council District layer (id/scripts/build_id_city_wards.py), whose --check
holds every drawn district to a seat here. The other ten cities elect every
member at large.

RE-READ. Idaho's cities elect in November of odd-numbered years and new
members take office in January; read the pages again after the November 2027
election. .github/workflows/watch-city-council-pages.yml re-reads every page
weekly except the three read by hand, which id/WATCH.md re-reads by hand.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "scripts"))

import city_councils as cc  # noqa: E402

# Seats per place, the mayor included, as each city's own pages give them on
# 2026-11-28. An ordinance moves these legitimately: read the page, then
# change the number deliberately.
SEATS = {
    "1608830": 7,  # Boise: mayor and 6 district members
    "1652120": 7,  # Meridian: mayor and 6 district members
    "1656260": 7,  # Nampa: mayor and 6 district members
    "1639700": 7,  # Idaho Falls: mayor and 6 numbered seats
    "1612250": 7,  # Caldwell: mayor and 6 numbered seats
    "1664090": 7,  # Pocatello: mayor and 6 numbered seats
    "1616750": 7,  # Coeur d'Alene: mayor and 6 numbered seats
    "1682810": 7,  # Twin Falls: 7 members, the mayor and vice mayor among them
    "1667420": 7,  # Rexburg: mayor and 6 members
    "1664810": 7,  # Post Falls: mayor and 6 numbered seats
    "1646540": 7,  # Lewiston: mayor and 6 members
    "1623410": 5,  # Eagle: mayor and 4 members
    "1654550": 7,  # Moscow: mayor and 6 members
}

SPEC = cc.Spec(
    tag="id",
    label="build_id_city_councils",
    user_agent="districtry/1.0 (+https://districtry.com/id/)",
    seats_file="id-city-council-seats.json",
    out_file="id-city-councils.json",
    seats=SEATS,
    # 40 e-mail addresses and 20 numbers were written down on 2026-11-28; these
    # floors are about two thirds of each.
    min_emails=27,
    min_phones=13,
    wards_file="id-city-wards.json",
    excerpts={
        "https://meridiancity.org/city-council/": "councils/meridian-council-2026-11-28.txt",
        "https://meridiancity.org/mayors-office/meet-mayor/": "councils/meridian-mayor-2026-11-28.txt",
        "https://www.cityofnampa.us/108/City-Council": "councils/nampa-council-2026-11-28.txt",
    },
)

if __name__ == "__main__":
    cc.main(SPEC, __doc__)
