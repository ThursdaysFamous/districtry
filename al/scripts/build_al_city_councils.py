#!/usr/bin/env python3
"""
Build al/data/app/al-city-councils.json: the mayor and council of each of
Alabama's twenty-four cities of 25,000 people or more, written down from each
city's own pages and proved against them on every build.

    python3 al/scripts/build_al_city_councils.py            # read every page, prove every name, write
    python3 al/scripts/build_al_city_councils.py --check    # offline
    python3 al/scripts/build_al_city_councils.py --watch    # is every name still on its page?

The work is scripts/city_councils.py, which says what the proof is and what it
cannot prove. This file says which places, how many seats each has, and which
pages were read by hand. The seats are in al/data/source/al-city-council-seats.json,
kept by hand.

WHICH PLACES. The twenty-four the done standard counts (docs/expected-governments.json,
Census 2020 population of 25,000 or more): Huntsville (215,006), Birmingham
(200,733), Montgomery (200,603), Mobile (187,041), Tuscaloosa (99,600), Hoover
(92,606), Auburn (76,143), Dothan (71,072), Decatur (57,938), Madison
(56,933), Florence (40,184), Vestavia Hills (39,102), Phenix City (38,816),
Prattville (37,781), Gadsden (33,945), Alabaster (33,284), Northport
(31,125), Opelika (30,995), Enterprise (28,711), Daphne (27,462), Homewood
(26,414), Trussville (26,123), Bessemer (26,019) and Athens (25,406).
Alabama's other cities and towns name nobody on the City card, and gap
al-municipal-officeholders says so.

WHERE THE NAMES COME FROM, read on 2026-11-28 with the districtry token except
where it says otherwise:
  * Huntsville: the council's About page, with an e-mail address beside each
    member, and the Mayor's Office page; 256-427-5011 and HsvCityCouncil@ are
    the council office's.
  * Birmingham: the council's members page, with an e-mail address beside
    each member, and the Mayor's Office page; 205-254-2294 is the council's.
  * Montgomery: the City Council page, with an e-mail address and a number
    beside eight of the nine members, and the mayor's page. The city's site
    answers this project's reader with HTTP 403 (Server AkamaiGHost),
    robots.txt included, so both were read once by hand in Adam's Chrome and
    are kept as excerpts (al/data/source/councils/). 334-625-2096 is the
    council office's.
  * Mobile: the City Council page and the mayor's page.
  * Tuscaloosa: the City Council page, which prints District 5 as vacant
    (and a notice "In Memory of Councilor Kip Tyner"); each district's page,
    with the member's e-mail address (District 5's page prints mayor@, the
    office's); and the mayor's page.
  * Hoover: the City Council page and the mayor's page.
  * Auburn: the Council Members page, with an e-mail address and a number
    beside each member and the mayor's e-mail address. The page also prints
    members' street addresses, which are never read into anything here. It
    prints two different numbers for the mayor on the council's two pages, so
    neither is shipped; (334) 501-7260 and webocm@ are the council office's,
    and a bare kgriswold@ link with no name beside it is not shipped.
  * Dothan: the city's website (www.dothan.gov) did not answer: robots.txt
    through this project's network gave "Tunnel connection failed: 502 Bad
    Gateway" three times on 2026-11-28, and Adam's Chrome showed a browser
    error page the same day. The six commissioners' names are read from the
    city's own map of its commission districts, layer 0 of
    DistrictsCommissioners in the City of Dothan's ArcGIS Online organisation
    ("Commission Districts December 2021. Used in CRM do not delete."), whose
    PolitName field names one commissioner per district and was last edited
    on 1 December 2025, after the city's 2025 election. The mayor is not on
    that map and is not named.
  * Decatur: the City Council page fills itself in from the city's published
    catalogue (category 28), which is what is read, with an e-mail address
    and a number beside each member; and the mayor's page.
  * Madison: the City Council page and the Mayor's Office page;
    (256) 772-5610, citycouncil@ and cityclerk@ are the city's.
  * Florence: the administration page, with an e-mail address and a number
    beside each member. The number beside the mayor, 256-760-6400, is
    printed again as the page's contact number, so it is the office's.
  * Vestavia Hills: the City Leadership page, with an e-mail address and a
    number beside the mayor and each member.
  * Phenix City: the City Council page (read at phenixcityal.gov: the www.
    name sends a certificate for another name); 334-448-2701 and cityclerk@
    are the clerk's.
  * Prattville: the City Council page, with an e-mail address and a number
    beside each member, and the mayor's page; mayor@ and 334.595.0100 are the
    city's.
  * Gadsden: the City Council page and the Mayor's Office page.
  * Alabaster: the City Council page and the mayor's entry in the city's
    staff directory.
  * Northport: the Mayor and City Council page, with an e-mail address
    beside the mayor and each member and a number beside the mayor that is
    not the city hall's (205-339-7000).
  * Opelika: the City Council page and the Mayor's Office page.
  * Enterprise: the City Council page and the mayor's page.
  * Daphne: the Meet Your City Council page, with each district's own
    mailbox and a number beside each member, and the Office of the Mayor
    page; 251-620-1100, 251-620-1000 and cityclerk@ are the city's.
  * Homewood: the Mayor and Council page, with an e-mail address beside the
    mayor and each member. Its Ward 1 councilor's number is only in a link's
    address, not printed, so it is not shipped.
  * Trussville: the City Council page, with an e-mail address and a number
    beside each member, and the Mayor's Office page.
  * Bessemer: the City Council page and the Mayor's Office page.
  * Athens: the City Council page and the mayor's page.

HOW EACH CITY ELECTS, from each city's own pages:
  * Huntsville: the council's About page, "five members, representing five
    distinct geographic districts".
  * Birmingham: the council's page, "The nine council members are elected",
    and its members page names one member per district.
  * Montgomery: the council page, the mayor and council "elected by the
    people to a four-year term. The current term is from 2023-2027."
  * Auburn: the city's notice of the 25 August 2026 election, "elect
    Auburn's mayor and one councilperson for each of the City's eight wards".
  * Hoover: the Elections page, "Council Members - currently 7 at-large
    members".
  * Vestavia Hills: the municipal elections page, "all Councilors are elected
    'at large' meaning candidates are elected citywide".
  * Phenix City: the council page, "A five-member City Council, comprised of
    the mayor and four council members", one of them "Member At-Large".
  * Northport: the council page, "five council districts, with each district
    electing one resident"; the next election is in 2029.
  * Opelika: the council page, "divided into five districts, with a council
    member elected to represent each district".
  * Daphne: the council page, "seven (7) City Council members elected by
    Council District".
  * Homewood: the council page, "Each ward elects one councilor", and the
    mayor "presides over the five-member City Council".
  * Trussville: the elections page, "Mayor and for five City Council
    positions ... non-partisan, at-large elections".
  * Bessemer: the council page, "seven members from each of the city's seven
    City Council districts".
  * Mobile, Tuscaloosa, Decatur, Madison, Florence, Prattville, Gadsden,
    Alabaster, Enterprise and Athens: each council page names one member per
    numbered district or ward, and the city's own map draws those districts
    where one is published (al/scripts/build_al_city_wards.py).
  * Dothan: the city's map of its commission districts names one
    commissioner per district.

WARDS. Fourteen cities' districts are drawn (al/scripts/build_al_city_wards.py,
whose --check holds every drawn district to a seat here). The other seven
cities whose districts elect members are not drawn, each for the reason
UNDRAWN gives; their cards say the member is elected by district without a
map to find which.

RE-READ. Most of Alabama's cities elected on 26 August 2025 and the winners
took office that November; Auburn and Gadsden elected on 25 August 2026;
Tuscaloosa elected on 4 March 2025 and has a District 5 special election in
December 2026; Montgomery's term runs to 2027. Read Tuscaloosa again after
its special election, and every page after the August 2029 elections.
.github/workflows/watch-city-council-pages.yml re-reads every page weekly
except the two read by hand, which al/WATCH.md re-reads by hand, along with
Dothan's website.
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
    "0137000": 6,   # Huntsville: mayor and 5 district members
    "0107000": 10,  # Birmingham: mayor and 9 district members
    "0151000": 10,  # Montgomery: mayor and 9 district members
    "0150000": 8,   # Mobile: mayor and 7 district members
    "0177256": 8,   # Tuscaloosa: mayor and 7 district members, District 5 vacant
    "0135896": 8,   # Hoover: mayor and 7 at-large places
    "0103076": 9,   # Auburn: mayor and 8 ward members
    "0121184": 7,   # Dothan: mayor (not named) and 6 district commissioners
    "0120104": 6,   # Decatur: mayor and 5 district members
    "0145784": 8,   # Madison: mayor and 7 district members
    "0126896": 7,   # Florence: mayor and 6 district members
    "0178552": 5,   # Vestavia Hills: mayor and 4 at-large places
    "0159472": 5,   # Phenix City: mayor, 1 at large and 3 district members
    "0162328": 8,   # Prattville: mayor and 7 district members
    "0128696": 8,   # Gadsden: mayor and 7 district members
    "0100820": 8,   # Alabaster: mayor and 7 ward members
    "0155200": 6,   # Northport: mayor and 5 district members
    "0157048": 6,   # Opelika: mayor and 5 ward members
    "0124184": 6,   # Enterprise: mayor and 5 district members
    "0119648": 8,   # Daphne: mayor and 7 district members
    "0135800": 5,   # Homewood: mayor and 4 ward members
    "0176944": 6,   # Trussville: mayor and 5 at-large members
    "0105980": 8,   # Bessemer: mayor and 7 district members
    "0102956": 6,   # Athens: mayor and 5 district members
}

# Each city whose districts elect members and whose districts are not drawn,
# with what was found on 2026-11-28.
UNDRAWN = {
    "0137000": "Huntsville's council district map (maps.huntsvilleal.gov) reads its districts from a map "
               "server whose robots.txt disallows every address with a query string",
    "0120104": "Decatur publishes its council districts as PDF maps only",
    "0126896": "Florence publishes its council districts as PDF maps only",
    "0159472": "no published map of Phenix City's council districts was found",
    "0128696": "Gadsden's council district layer on the city's map server was last updated in 2016, "
               "before the 2020 census",
    "0124184": "no published map of Enterprise's council districts was found",
    "0102956": "the only map of Athens's council districts found is an ArcGIS Online layer whose owner "
               "could not be tied to the city and whose names date from 2021",
}

SPEC = cc.Spec(
    tag="al",
    label="build_al_city_councils",
    user_agent="districtry/1.0 (+https://districtry.com/al/)",
    seats_file="al-city-council-seats.json",
    out_file="al-city-councils.json",
    seats=SEATS,
    # 85 e-mail addresses and 52 numbers were written down on 2026-11-28; these
    # floors are about two thirds of each.
    min_emails=57,
    min_phones=35,
    wards_file="al-city-wards.json",
    undrawn=UNDRAWN,
    excerpts={
        "https://www.montgomeryal.gov/government/city-government/city-council":
            "councils/montgomery-council-2026-11-28.txt",
        "https://www.montgomeryal.gov/government/city-government/mayor-s-office/mayor-steven-reed":
            "councils/montgomery-mayor-2026-11-28.txt",
    },
)

if __name__ == "__main__":
    cc.main(SPEC, __doc__)
