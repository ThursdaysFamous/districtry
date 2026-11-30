#!/usr/bin/env python3
"""
Build ut/data/app/ut-city-councils.json: the mayor and council of each of
Utah's thirty-eight cities and metro townships of 25,000 people or more,
written down from each city's own pages and proved against them on every
build.

    python3 ut/scripts/build_ut_city_councils.py            # read every page, prove every name, write
    python3 ut/scripts/build_ut_city_councils.py --check    # offline
    python3 ut/scripts/build_ut_city_councils.py --watch    # is every name still on its page?

The work is scripts/city_councils.py, which says what the proof is and what it
cannot prove. This file says which places, how many seats each has, which
pages are read with a browser's client or through a feed and why, and which
pages were read by hand. The seats are in
ut/data/source/ut-city-council-seats.json, kept by hand.

WHICH PLACES. The thirty-eight the done standard counts
(docs/expected-governments.json, Census 2020 population of 25,000 or more):
Salt Lake City, West Valley City, West Jordan, Provo, Orem, Sandy,
St. George, Ogden, Layton, South Jordan, Lehi, Millcreek, Taylorsville,
Herriman, Logan, Draper, Murray, Bountiful, Riverton, Eagle Mountain,
Spanish Fork, Roy, Pleasant Grove, Saratoga Springs, Kearns, Midvale,
Tooele, Springville, Cedar City, Cottonwood Heights, American Fork,
Kaysville, Syracuse, Holladay, Clearfield, Magna, Washington and South Salt
Lake. The Census's 2020 list, which the done standard reads, calls Kearns
and Magna "metro townships"; TIGERweb's current places layer names each a
city (read 2026-11-28), and their own sites call each a city and its
governing body a city council. Utah's other cities
and towns name nobody on the City card, and gap ut-municipal-officeholders
says so. The state's Public Notice Website (www.utah.gov/pmn) lists each
city's public bodies and website; it was used for the cities' domains and
for Pleasant Grove's and Syracuse's, whose old domains (pgcity.org,
syracuseut.com) reset the connection. No name comes from it.

WHERE THE NAMES COME FROM, read on 2026-11-28 with the districtry token except
where it says otherwise:
  * Provo: the council's page and the mayor's page with a browser's client
    (BROWSER below).
  * Sandy: the council's page and the mayor's page send their content left
    out and fill it in from CivicPlus's content service with a key the page
    gives every visitor; ut/scripts/sandy_council_feed.py reads them the way
    the page does. Each council member's card links that member's own page,
    whose address says "At-large" for the three members elected at large.
    (801) 568-7141, printed beside three members, is the council office's.
  * Layton: the council's page and the mayor's page fill themselves in from
    two JSON files on the city's site (LC/Content/JSON/CouncilMembers.json
    and Mayor.json), which are read. The mayor's second number,
    (801) 336-3800, is the city's main line.
  * Cottonwood Heights and Taylorsville: each city's site answers this
    project's reader with HTTP 403, robots.txt included, to its own token and
    to a browser's client (user-agent-measurements.json), so the pages were
    read once by hand in Adam's Chrome and are kept as excerpts
    (ut/data/source/councils/).
  * American Fork and Tooele: the city's page gives the mayor's and two
    members' terms (American Fork) and one member's term (Tooele) as ending in
    2025, so those seats are read from the minutes of the council's meetings
    of 27 October and 4 November 2026, which list them present.
  * Salt Lake City, Orem, Clearfield and others hide members' e-mail
    addresses behind Cloudflare's address protection; city_councils.py
    decodes them. Ogden, South Jordan, Lehi, Murray, Saratoga Springs,
    Kearns, Magna and Cedar City put members' e-mail addresses in link
    addresses only, not printed, so none ships.
  * A number in a tel: link that dials another number, or an address in a
    mail link that sends to another, does not ship (Eagle Mountain's Brett
    Wright, Holladay's Natalie Bradley, Riverton's Alexander Johnson and
    Shannon Smith, read 2026-11-28).
  * Office values left off the seats: Salt Lake City's mayor's office line,
    Orem's mayor's appointment line, St. George's and Logan's mayor's office
    lines, Pleasant Grove's (801) 785-5045 (City Hall's) and Holladay's
    (801) 272-9450 (City Hall's), and the role mailboxes mayor@ (Eagle
    Mountain, Pleasant Grove, American Fork). Washington's and Tooele's
    mayors' numbers are printed on City Hall's address lines and do not ship.

HOW EACH CITY ELECTS ITS SEATS (the `how` text in the seats file). Utah Code
10-3-205.5 (le.utah.gov, read 2026-11-28): "(1) Except as provided in
Subsection (2), (3), or (4), the officers of each city shall be elected in an
at-large election ... (2)(a) The governing body of a city may by ordinance
provide for the election of some or all commissioners or council members ...
by district". So a mayor is elected at large, and a council member at large
unless the city's ordinance elects that seat by district. From the cities'
own pages:
  * Salt Lake City: each member "represents one of the city's seven
    districts".
  * West Valley City: "Every West Valley City resident is represented by four
    elected officials: Mayor, two Councilmembers At Large, and a District
    Councilmember."
  * West Jordan: "made up of four district members and three at-large
    members".
  * Provo: "two represent the entire city, and five represent specific
    districts".
  * Orem: "Mayor and six Council members who are all elected at large".
  * Sandy: "four district representatives and three at-large
    representatives".
  * Ogden: "Four Council members represent districts, and three are elected
    at-large by all Ogden voters".
  * Lehi, Draper (its elections page: "Council positions are elected
    at-large"), Eagle Mountain ("Council members are elected at large"), Roy
    ("All members are elected by the residents of the City"), Tooele ("five
    nonpartisan members, elected at large"), Springville, Kaysville (its 2025
    election page: "Candidates run at-large and are elected by all voters
    citywide") and Syracuse ("The Mayor and the five council members are
    elected at large"): at large, as each page says.
  * Herriman: "city council members representing four districts are
    elected, as well as an at-large mayor".
  * Riverton: "five elected members from distinct districts"; its elections
    page: only residents within the council districts up for election vote
    for those seats.
  * Midvale: "five council members representing distinct districts".
  * Holladay: "five council members, elected by districts, and the Mayor,
    elected at large".
  * Cottonwood Heights: its elections page (kept as an excerpt): "Only
    residents within the two council districts up for election will be
    eligible to vote for City Council candidates running in their respective
    districts. Every resident will be eligible to vote for the mayor."
  * South Salt Lake: "five geographic districts" and "two council members
    who represent the entire city as At-Large".
  * South Jordan, Millcreek, Taylorsville, Murray, Kearns and Magna: each
    page names one member for each district and says no more; the seats are
    written as elected by district under the law above. Taylorsville's
    elections page says the council redrew its council districts after the
    2020 Census.
  * St. George, Layton, Logan, Bountiful, Spanish Fork, Pleasant Grove,
    Saratoga Springs, Cedar City, American Fork, Clearfield and Washington:
    each page names its members without districts; the seats are written as
    elected at large under the law above.
  * Magna's page names five district members and no mayor, so Magna has five
    seats here; ut/WATCH.md re-reads it.

WARDS. Seventeen cities' districts are drawn (ut/scripts/build_ut_city_wards.py,
whose --check holds every drawn district to a seat here). West Valley City
elects by district and is not drawn, for the reason UNDRAWN gives; its card
says the member is elected by district without a map to find which.

RE-READ. Kaysville's page says the mayor's office is vacant from 1 January
2027 and that the council appoints a mayor to serve until January 2028; read
it again then. .github/workflows/watch-city-council-pages.yml re-reads every
page weekly except the two cities read by hand, which ut/WATCH.md re-reads
by hand.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "scripts"))
sys.path.insert(0, HERE)

import city_councils as cc  # noqa: E402
import sandy_council_feed  # noqa: E402
from scraper_common import UA_HINTS_CHROME_126  # noqa: E402

# BROWSER. Measured 2026-11-28 (scripts/probe_user_agents.py): www.provo.gov
# answers this project's token with HTTP 403, robots.txt included; the stdlib
# client with the pinned Chrome 126 headers is served each page (HTTP 200, no
# challenge) and robots.txt answers it HTTP 403, which reads as no policy.
# Recorded in user-agent-measurements.json, beside www.cottonwoodheights.utah.gov
# and www.taylorsvilleut.gov, which refuse both clients (EXCERPTS below).
BROWSER_PAGES = (
    "https://www.provo.gov/434/City-Council",
    "https://www.provo.gov/1292/About-Mayor-Judkins",
)

# Seats per place, the mayor included, as each city's own pages give them on
# 2026-11-28. An ordinance moves these legitimately: read the page, then
# change the number deliberately.
SEATS = {
    "4967000": 8,  # Salt Lake City: mayor and 7 district members
    "4983470": 7,  # West Valley City: mayor, 4 district members, 2 at large
    "4982950": 8,  # West Jordan: mayor, 4 district members, 3 at large
    "4962470": 8,  # Provo: mayor, 5 district members, 2 citywide
    "4957300": 7,  # Orem: mayor and 6 at large
    "4967440": 8,  # Sandy: mayor, 4 district members, 3 at large
    "4965330": 6,  # St. George: mayor and 5 at large
    "4955980": 8,  # Ogden: mayor, 4 district members, 3 at large
    "4943660": 6,  # Layton: mayor and 5 at large
    "4970850": 6,  # South Jordan: mayor and 5 district members
    "4944320": 6,  # Lehi: mayor and 5 at large
    "4950150": 5,  # Millcreek: mayor and 4 district members
    "4975360": 6,  # Taylorsville: mayor and 5 district members
    "4934970": 5,  # Herriman: mayor and 4 district members
    "4945860": 6,  # Logan: mayor and 5 at large
    "4920120": 6,  # Draper: mayor and 5 at large
    "4953230": 6,  # Murray: mayor and 5 district members
    "4907690": 6,  # Bountiful: mayor and 5 at large
    "4964340": 6,  # Riverton: mayor and 5 district members
    "4920810": 6,  # Eagle Mountain: mayor and 5 at large
    "4971290": 6,  # Spanish Fork: mayor and 5 at large
    "4965110": 6,  # Roy: mayor and 5 at large
    "4960930": 6,  # Pleasant Grove: mayor and 5 at large
    "4967825": 6,  # Saratoga Springs: mayor and 5 at large
    "4940470": 5,  # Kearns: mayor and 4 district members
    "4947290": 5,  # Magna: 5 district members; the page names no mayor
    "4949710": 6,  # Midvale: mayor and 5 district members
    "4976680": 6,  # Tooele: mayor and 5 at large
    "4972280": 6,  # Springville: mayor and 5 at large
    "4911320": 6,  # Cedar City: mayor and 5 at large
    "4916270": 5,  # Cottonwood Heights: mayor and 4 district members
    "4901310": 6,  # American Fork: mayor and 5 at large
    "4940360": 6,  # Kaysville: mayor and 5 at large
    "4913850": 6,  # Clearfield: mayor and 5 at large
    "4936070": 6,  # Holladay: mayor and 5 district members
    "4974810": 6,  # Syracuse: mayor and 5 at large
    "4981960": 6,  # Washington: mayor and 5 at large
    "4971070": 8,  # South Salt Lake: mayor, 5 district members, 2 at large
}

# Each city whose districts elect members and whose districts are not drawn,
# with what was found on 2026-11-28.
UNDRAWN = {
    "4983470": "West Valley City's map of its council districts is served from gis.wvc-ut.gov, whose "
               "robots.txt did not answer this project's reader (connection reset, three attempts), "
               "which reads as disallow; Salt Lake County's election layers on ArcGIS Online draw two "
               "of its four districts",
}

SPEC = cc.Spec(
    tag="ut",
    label="build_ut_city_councils",
    user_agent="districtry/1.0 (+https://districtry.com/ut/)",
    seats_file="ut-city-council-seats.json",
    out_file="ut-city-councils.json",
    seats=SEATS,
    # 102 e-mail addresses and 110 numbers were written down on 2026-11-28;
    # these floors are about two thirds of each.
    min_emails=68,
    min_phones=73,
    browser={url: UA_HINTS_CHROME_126 for url in BROWSER_PAGES},
    wards_file="ut-city-wards.json",
    undrawn=UNDRAWN,
    # Sandy's two pages, named in the feed reader, which sends only this
    # project's token (this file sends a browser's client to Provo alone)
    readers={url: sandy_council_feed.text for url in sandy_council_feed.PAGES},
    excerpts={
        "https://www.cottonwoodheights.utah.gov/your-government/elected-officials":
            "councils/cottonwood-heights-council-2026-11-28.txt",
        "https://www.taylorsvilleut.gov/government/elected-officials/council":
            "councils/taylorsville-council-2026-11-28.txt",
        "https://www.taylorsvilleut.gov/government/elected-officials/mayor":
            "councils/taylorsville-council-2026-11-28.txt",
    },
)

if __name__ == "__main__":
    # the feed reader's offline asserts, so every --check exercises it
    sandy_council_feed._selftest()
    cc.main(SPEC, __doc__)
