#!/usr/bin/env python3
"""
Build mo/data/app/mo-city-councils.json: the mayor and council of each of
Missouri's twenty-seven cities of 25,000 people or more, written down from
each city's own pages and proved against them on every build.

    python3 mo/scripts/build_mo_city_councils.py            # read every page, prove every name, write
    python3 mo/scripts/build_mo_city_councils.py --check    # offline
    python3 mo/scripts/build_mo_city_councils.py --watch    # is every name still on its page?

The work is scripts/city_councils.py, which says what the proof is and what it
cannot prove. This file says which places, how many seats each has, which page
is read with a browser's client and why, and which pages were read by hand.
The seats are in mo/data/source/mo-city-council-seats.json, kept by hand.

WHICH PLACES. The twenty-seven the done standard counts
(docs/expected-governments.json, Census 2020 population of 25,000 or more):
Kansas City, St. Louis, Springfield, Columbia, Independence, Lee's Summit,
O'Fallon, St. Joseph, St. Charles, Blue Springs, St. Peters, Florissant,
Joplin, Chesterfield, Wentzville, Jefferson City, Cape Girardeau, Wildwood,
University City, Ballwin, Liberty, Raytown, Kirkwood, Maryland Heights,
Gladstone, Grandview and Hazelwood. Missouri's other cities, towns and
villages name nobody on the City card, and gap mo-municipal-officeholders
says so. St. Louis is an independent city: the City card keeps saying so, and
names its Board of Aldermen as well.

WHERE THE NAMES COME FROM, read on 2026-11-28 with the districtry token except
where it says otherwise:
  * Kansas City: the council members page. The city's site answers this
    project's reader with HTTP 403 (Server AkamaiGHost), robots.txt included,
    to its own token and to a browser's client, so it was read once by hand in
    Adam's Chrome and is kept as an excerpt (mo/data/source/councils/), as is
    the About City Council page, read the same way, which says how the seats
    are elected and names no one.
  * St. Louis: the Board of Aldermen's representation page (2026-2027
    session) and the President's page. Members' e-mail addresses are in link
    addresses only, not printed, so none ships; (314) 622-3287, printed beside
    many members, is the board office's. The President's mailbox
    (boa-president@) is the office's and does not ship. The mayor is named in
    the site's own header.
  * Springfield: the City Council page; how its seats are elected from the
    city's 2027 candidate packet.
  * Columbia: the City Council page.
  * Independence: the council's About page, which names the mayor and six of
    the seven members, and each member's own page for contacts. The council's
    pages name no District 1 member; the city's own map of its council
    districts (Cadastral/City_Council_Districts on gisportal.indepmo.org)
    gives District 1's REPNAME as "Vacant", last edited about 1 November 2026,
    and that is what is read. A former member's page is still on the site and
    no council page links to it; it is not read.
  * Lee's Summit: the City Council page. It prints two numbers for Melanie
    Adkins that differ only in one digit, so neither ships; 816.969.1010 is
    the council office's.
  * O'Fallon: the mayor's page and each ward's page on ofallonmo.gov, the
    domain of the members' e-mail addresses. The older site at ofallon.mo.us
    still answers and lists members whose terms ended in 2025 and 2026; it is
    not read.
  * St. Joseph: the City Council & Mayor page. Members' e-mail addresses are in
    link addresses only, not printed, so none ships.
  * St. Charles: the City Council page and the mayor's page. Members' e-mail
    addresses are in link addresses only.
  * Blue Springs: the Mayor and Council page.
  * St. Peters: the Mayor & Board of Aldermen page, read with a browser's
    client (BROWSER below).
  * Florissant: the City Council page and the mayor's page; the mayor's
    number is printed again beside an assistant, so it is the office's.
  * Joplin: the City Council page (www.joplinmo.org/141/City-Council now sends
    readers here).
  * Chesterfield: the City Council page.
  * Wentzville: the Mayor & Aldermen page.
  * Jefferson City: the council members page and the mayor's page.
  * Cape Girardeau: the mayor's page and each ward's page.
  * Wildwood: the City Council page and the Mayor's Office page.
  * University City: the City Council contact page. The page also prints
    members' street addresses, which are never read into anything here.
    mayor@ is the office's.
  * Ballwin: the Mayor & Board of Aldermen page.
  * Liberty: the City Council page; how its seats are elected from the Your
    Government page. Members' e-mail addresses are in link addresses only.
  * Raytown: the elected officials page and the mayor's page.
  * Kirkwood: the Mayor & City Council page (moved from
    /government/city-council). The city's site answers this project's reader
    with HTTP 403 (Server AkamaiGHost), robots.txt included, to its own token
    and to a browser's client, so it was read once by hand in Adam's Chrome
    and is kept as an excerpt.
  * Maryland Heights: the Mayor and City Council page. Members' e-mail
    addresses are in link addresses only.
  * Gladstone: the City Government page and the mayor's page; the mayor's
    e-mail address is in a link address only.
  * Grandview: the Mayor and Aldermen page. The city's site answers this
    project's reader with HTTP 403 (Server AkamaiGHost), robots.txt included,
    to its own token and to a browser's client, so it was read once by hand in
    Adam's Chrome and is kept as an excerpt.
  * Hazelwood: the City Council page (its address read from the St. Louis
    County election board's ward layer). Its numbers are all city hall's and
    its e-mail addresses are in link addresses only, so no contact ships.

HOW EACH CITY ELECTS, from each city's own pages unless it says otherwise:
  * Kansas City: "The mayor and six City Council members are elected at
    large. The other six members of the City Council are elected from within
    the districts they serve."
  * St. Louis: "City residents elect one alderperson from each ward in the
    City, and a President of the Board", who is "elected city wide".
  * Springfield: the 2027 candidate packet's "Candidates for offices elected
    citywide" (the mayor and the four general seats) against zone petitions
    "signed by at least 100 registered voters of their respective zone".
  * Columbia: "One member, elected citywide, serves as the Mayor", and each of
    the other six represents one of the six wards.
  * Independence: "a Mayor, two At-Large Councilmembers, and four district
    Councilmembers".
  * Lee's Summit: "Each of the four districts are represented by two
    councilmembers".
  * Blue Springs: "six members, two from each of the three districts" and
    "The Mayor is elected at-large".
  * St. Peters: "two aldermen from each of the City's four wards".
  * Florissant: "There are 9 wards, each represented by an elected council
    member."
  * Joplin: the city's Home Rule Charter, section 2.01: "The nine councilmen
    shall be elected by the qualified voters of the city at large. Four of
    the councilmen thus elected shall reside respectively in Zones 1, 2, 3 and
    4". The city's Home Rule Charter page links the charter at Municode, which
    sends this project's reader a Cloudflare security check, so the section
    was read once by hand in Adam's Chrome, where the check cleared by itself,
    and is kept as an excerpt. The council page: "Every two years, the City
    Council selects one member to serve as mayor". The page names five
    general and four zone seats: Mayor Pro Tem Keenan T. Cortez, Sr., whose
    entry gives no zone, holds the fifth general seat, since the four zones
    are each named against another member.
  * Chesterfield: "Each of Chesterfield's four wards is represented by two
    Councilmembers."
  * Wentzville: "six members, two from each of the three wards".
  * Jefferson City: the elections page, "One Councilmember from each of the
    five (5) City Wards (2-year term)" at each election.
  * Cape Girardeau: "Mayor and six City Council Members ... elected from six
    wards".
  * Wildwood: "eight wards (two council members each)", "elected by majority
    vote in their respective ward"; the mayor's page, "The city at-large
    elects the Mayor".
  * University City: "seven members, one of whom serves as mayor. Each of the
    City's three wards has two representatives".
  * Liberty: "mayor is elected at large for a 2-year term and city council
    members are elected to 4-year terms from each of the City's 4 wards".
  * Kirkwood: "The Mayor and six Council members are elected at large".
  * Maryland Heights: "Two councilpersons are elected from each of four
    wards".
  * Gladstone: the city's pages do not say. The Clay County Board of Election
    Commissioners' official results of the 7 April 2026 election
    (app.enhancedvoting.com/results/public/clay-county-mo/elections/gm20260407,
    linked from voteclaycountymo.gov, rendered once by this project's own
    reader) list "CITY OF GLADSTONE FOR COUNCILMEMBER", vote for 2, across
    all ten of its precincts, with no ward, and no contest for mayor; the
    mayor's page says Jean Moore "has served on the Council since 2011, and
    served as Mayor in 2013, 2016, 2020, and 2023".
  * Grandview: "six Aldermen two from each ward (Wards I, II and III)".
  * O'Fallon, St. Joseph, St. Charles, Ballwin, Raytown and Hazelwood: each
    council page names its members against numbered wards or districts (and
    St. Joseph's four at large), and the city's own map draws those wards
    where one is published (mo/scripts/build_mo_city_wards.py).

WARDS. Nineteen cities' wards or districts are drawn
(mo/scripts/build_mo_city_wards.py, whose --check holds every drawn ward to a
seat here). The other five cities whose wards elect members are not drawn,
each for the reason UNDRAWN gives; their cards say the member is elected by
ward without a map to find which. Joplin, Kirkwood and Gladstone elect every
member citywide.

RE-READ. Missouri's cities elect in April; most terms change in April 2027.
Read every page again after the April 2027 elections, and Independence's
District 1 once the council fills it. .github/workflows/watch-city-council-pages.yml
re-reads every page weekly except the three read by hand, which mo/WATCH.md
re-reads by hand.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "scripts"))

import city_councils as cc  # noqa: E402
from scraper_common import UA_HINTS_CHROME_126  # noqa: E402

# BROWSER. Measured 2026-11-28: www.stpetersmo.net answers this project's
# token with a Cloudflare HTTP 403, robots.txt included; the stdlib client
# with the pinned Chrome 126 headers is served robots.txt (2,643 bytes, no
# rule disallows the page) and the page (HTTP 200, 113,440 bytes, no
# challenge). Recorded in user-agent-measurements.json.
ST_PETERS_BOARD = "https://www.stpetersmo.net/290/Mayor-Board-of-Aldermen"

# Seats per place, the mayor included, as each city's own pages give them on
# 2026-11-28. An ordinance moves these legitimately: read the page, then
# change the number deliberately.
SEATS = {
    "2938000": 13,  # Kansas City: mayor, 6 at large, 6 district members
    "2965000": 16,  # St. Louis: mayor, President of the Board, 14 ward members
    "2970000": 9,   # Springfield: mayor, 4 general seats, 4 zone members
    "2915670": 7,   # Columbia: mayor and 6 ward members
    "2935000": 7,   # Independence: mayor, 2 at large, 4 district members (District 1 vacant)
    "2941348": 9,   # Lee's Summit: mayor and 2 members from each of 4 districts
    "2954074": 11,  # O'Fallon: mayor and 2 members from each of 5 wards
    "2964550": 9,   # St. Joseph: mayor, 4 district members, 4 at large
    "2964082": 11,  # St. Charles: mayor and 10 ward members
    "2906652": 7,   # Blue Springs: mayor and 2 members from each of 3 districts
    "2965126": 9,   # St. Peters: mayor and 2 aldermen from each of 4 wards
    "2924778": 10,  # Florissant: mayor and 9 ward members
    "2937592": 9,   # Joplin: 9 members elected citywide, one of them mayor; 1 seat vacant
    "2913600": 9,   # Chesterfield: mayor and 2 members from each of 4 wards
    "2978442": 7,   # Wentzville: mayor and 2 aldermen from each of 3 wards
    "2937000": 11,  # Jefferson City: mayor and 2 members from each of 5 wards
    "2911242": 7,   # Cape Girardeau: mayor and 6 ward members
    "2979820": 17,  # Wildwood: mayor and 2 members from each of 8 wards
    "2975220": 7,   # University City: mayor and 2 members from each of 3 wards
    "2903160": 9,   # Ballwin: mayor and 2 aldermen from each of 4 wards
    "2942032": 9,   # Liberty: mayor and 2 members from each of 4 wards
    "2960788": 11,  # Raytown: mayor and 2 aldermen from each of 5 wards
    "2939044": 7,   # Kirkwood: mayor and 6 at large
    "2946586": 9,   # Maryland Heights: mayor and 2 members from each of 4 wards
    "2927190": 5,   # Gladstone: 5 members elected citywide, one of them mayor
    "2928324": 7,   # Grandview: mayor and 2 aldermen from each of 3 wards
    "2931276": 9,   # Hazelwood: mayor and 8 ward members
}

# Each city whose wards elect members and whose wards are not drawn, with
# what was found on 2026-11-28.
UNDRAWN = {
    "2954074": "no published map of O'Fallon's council wards was found (the ArcGIS Online layers named "
               "O'Fallon council wards are O'Fallon, Illinois's)",
    "2906652": "Blue Springs's map reads its council districts through an ArcGIS proxy that holds the "
               "city's own sign-in, which this project does not use",
    "2965126": "St. Peters's ward map is served from gis.stpetersmo.net, whose robots.txt did not answer "
               "this project's reader (connection reset, three attempts), which reads as disallow",
    "2937000": "the only map of Jefferson City's wards found (JCBaseMap layer 14) was last edited in 2016, "
               "before the 2020 census",
    "2928324": "Grandview's ward map is published only inside an ArcGIS Online web map, as a feature "
               "collection with no layer to query",
}

SPEC = cc.Spec(
    tag="mo",
    label="build_mo_city_councils",
    user_agent="districtry/1.0 (+https://districtry.com/mo/)",
    seats_file="mo-city-council-seats.json",
    out_file="mo-city-councils.json",
    seats=SEATS,
    # 79 e-mail addresses and 106 numbers were written down on 2026-11-28;
    # these floors are about two thirds of each.
    min_emails=53,
    min_phones=71,
    browser={ST_PETERS_BOARD: UA_HINTS_CHROME_126},
    wards_file="mo-city-wards.json",
    undrawn=UNDRAWN,
    excerpts={
        "https://www.kcmo.gov/city-hall/city-officials/city-council-members":
            "councils/kansas-city-members-2026-11-28.txt",
        "https://www.kirkwoodmo.org/government/mayor-city-council":
            "councils/kirkwood-council-2026-11-28.txt",
        "https://www.grandview.org/government/city-government/mayor-and-aldermen":
            "councils/grandview-board-2026-11-28.txt",
    },
)

if __name__ == "__main__":
    cc.main(SPEC, __doc__)
