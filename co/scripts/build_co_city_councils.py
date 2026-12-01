#!/usr/bin/env python3
"""
Build co/data/app/co-city-councils.json: the mayor and council of each of
Colorado's twenty-eight cities and towns of 25,000 people or more, written
down from each city's own pages and proved against them on every build.

    python3 co/scripts/build_co_city_councils.py            # read every page, prove every name, write
    python3 co/scripts/build_co_city_councils.py --check    # offline
    python3 co/scripts/build_co_city_councils.py --watch    # is every name still on its page?

The work is scripts/city_councils.py, which says what the proof is and what it
cannot prove. This file says which places, how many seats each has, which page
is read with a browser's client and why, and which pages were read by hand.
The seats are in co/data/source/co-city-council-seats.json, kept by hand.

WHICH PLACES. The twenty-eight the done standard counts
(docs/expected-governments.json, Census 2020 population of 25,000 or more):
Denver, Colorado Springs, Aurora, Fort Collins, Lakewood, Thornton, Arvada,
Westminster, Pueblo, Greeley, Centennial, Boulder, Longmont, Loveland,
Broomfield, Castle Rock, Grand Junction, Commerce City, Parker, Littleton,
Brighton, Northglenn, Englewood, Windsor, Wheat Ridge, Lafayette, Erie and
Fountain. Colorado's other cities and towns name nobody on the City card, and
gap co-municipal-officeholders says so. Denver and Broomfield are each a city
and county in one: the City card keeps saying so, and names the council as
well. The Colorado Municipal League's directory was used for the cities'
domains only; no name comes from it. The state's Local Government Information
System asks every reader to accept terms and answer a reCAPTCHA, so it is not
read.

WHERE THE NAMES COME FROM, read on 2026-11-28 with the districtry token except
where it says otherwise:
  * Denver: the council's members page and each member's own page, which
    carries that member's or district office's phone and mailbox; the mayor's
    page. Denver's robots.txt disallows the /Government/Elected-Officials/
    City-Council pages and allows these. Melissa Mejía, elected at large in a
    vacancy election, joins the council on 30 November 2026, and her page
    names no contact yet.
  * Colorado Springs: the council's page and the mayor's page.
  * Arvada, Castle Rock and Windsor: each council page with a browser's
    client (BROWSER below); Wheat Ridge: each district's page, which carries
    the members' numbers, and the mayor's page, the same way.
  * Loveland and Englewood: each city's site answers this project's reader
    with HTTP 403, robots.txt included, to its own token and to a browser's
    client, so the pages were read once by hand in Adam's Chrome and are kept
    as excerpts (co/data/source/councils/). Englewood's members page still
    shows a vacancy notice for District 3; Aaron Martinez's own page says he
    was appointed in October 2026, and the excerpt keeps both.
  * Fountain: the city's robots.txt, as served to a browser's client,
    disallows every path for all readers, and the site answers this project's
    token with HTTP 403, so the council page was read once by hand in Adam's
    Chrome and is kept as an excerpt.
  * Westminster's and Windsor's pages hide members' e-mail addresses behind
    Cloudflare's address protection; city_councils.py decodes them.
  * Boulder's council page names eight of its nine members, so one seat is
    unnamed; (303) 441-3002, the only number, is the council office's.
    Broomfield's (303) 438-6300, printed beside several members, is the
    city's main line. Erie's and Castle Rock's members' e-mail addresses are
    in link addresses only, not printed, so none ships.

HOW EACH CITY ELECTS ITS SEATS (the `how` text in the seats file), from the
same pages except where it says otherwise:
  * Denver: "the elected council member for District N" on each district
    member's page; the at-large members are "elected to serve the entire City
    and County of Denver".
  * Colorado Springs: "one Councilmember from each of the six Council districts
    and three At Large Councilmembers".
  * Aurora: "six are ward council members ... remaining four council members
    are elected at-large, like the mayor".
  * Fort Collins: "six district Councilmembers and a Mayor elected at-large".
  * Lakewood: "the Mayor, who is elected at-large, and 10 City Council members
    ..., two from each of the city's five geographical wards".
  * Thornton: "two elected from each of the city's four wards".
  * Arvada: the elections page, "only residents of that district may vote for
    that seat on City Council".
  * Westminster: the city's canvass of the November 2025 election
    (www.westminsterco.gov/DocumentCenter/View/5738) has one contest for City
    Councillor and one for Mayor, every candidate counted in both the Adams
    and the Jefferson County parts of the city, so every seat is elected
    citywide.
  * Pueblo: the city charter (www.pueblo.us/DocumentCenter/View/21743), section
    3-1: "four to be elected by district and three to be elected from the City
    at large". The mayor is elected separately.
  * Greeley: the council page names one member for each of four wards and one
    at large; the city's news of the 2023 swearing-in says "McDonald was
    elected Councilmember At-Large".
  * Centennial: "the Mayor, who is elected at-large, and eight City Council
    members, two from each of the city's four Districts".
  * Boulder: the council's questions page, "all City Council members are
    elected at-large".
  * Longmont: the wards page, "Voters from each Ward elect one City Council
    member to represent the residents who live in that Ward".
  * Loveland: "two council members elected from each ward ... The Mayor is
    elected at-large".
  * Broomfield: "ten council members elected from five wards, with two
    representatives from each ward, along with a mayor elected at large".
  * Castle Rock: "each of whom is elected from the district in which they
    reside"; the town's Election Districts page (read with a browser's
    client): "Councilmember representatives are nominated and elected by
    voters within their district".
  * Grand Junction: the city's council candidate guidelines
    (www.gjcity.org/DocumentCenter/View/2123): "City voters will elect
    Councilmembers from Districts A, D, and E, and one Councilmember at-large".
    Every seat is elected citywide; a district member must live in the
    district, so the districts are not drawn. The council chooses its
    president, who is the mayor.
  * Commerce City: "one member representing each of the city's four wards,
    and four members at-large".
  * Parker: the town's description of the council
    (www.parkerco.gov/DocumentCenter/View/27737), "elected-at-large, not by
    districts or wards".
  * Littleton: "one member for each of the four legislative districts, two
    at-large members, and the mayor".
  * Brighton, Northglenn: two members from each of four wards, the mayor at
    large.
  * Englewood: the city's election page, one member from each of four
    districts and three at large; "City Council decides which of its members
    will serve as Mayor". The four district seats are each named against
    another member, so Mayor Othoniel Sierra holds the third at-large seat.
  * Windsor: "one from each of six voting districts"; the town's news of its
    April 2026 election: "residents living in Districts 2, 4 and 6 voted for a
    Town Board representative".
  * Wheat Ridge: the city's pages do not say. Jefferson County's Statement of
    Votes Cast for November 2025 (www.jeffco.us/DocumentCenter/View/54798,
    read with this project's token) puts "City of Wheat Ridge Mayor" on the
    ballots of 18 precincts (24,961 registered) and each "Council Member
    District" contest on 5, 6, 4 and 5 of them (5,913, 5,963, 7,127 and 5,958
    registered), each district's set inside the mayor's, so each district's
    own voters elect its members.
  * Lafayette: seven members elected in odd-numbered years, the three with
    the most votes for four years and the fourth for two; "The mayor and mayor
    pro-tem are selected by the City Council".
  * Erie: the town's charter page, "Erie will have 3 districts with 2
    Councillors each ... The Mayor will be elected at large".
  * Fountain: the page says only that ward and at-large members are elected.
    El Paso County's final official results of the November 2025 election
    (epc-assets.elpasoco.com, read with this project's token; its robots.txt
    answers HTTP 403, read as no policy) count the mayor's and the at-large
    contest over 18,496 registered voters, and Ward 1's over 5,331 and Ward
    3's over 5,371, so each ward's own voters elect its member.

WARDS. Nineteen cities' wards or districts are drawn
(co/scripts/build_co_city_wards.py, whose --check holds every drawn ward to a
seat here). The other four cities whose wards elect members are not drawn,
each for the reason UNDRAWN gives; their cards say the member is elected by
ward without a map to find which. Westminster, Boulder, Grand
Junction, Parker and Lafayette elect every member citywide.

RE-READ. Denver after 30 November 2026, when Melissa Mejía is sworn in.
Boulder, Parker and Castle Rock elected members on 3 November 2026 who take
their seats in December; read those three again then. Westminster's page
on a council wards initiative may change how it elects in 2027.
.github/workflows/watch-city-council-pages.yml re-reads every page weekly
except the three read by hand, which co/WATCH.md re-reads by hand.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "scripts"))

import city_councils as cc  # noqa: E402
from scraper_common import UA_HINTS_CHROME_126  # noqa: E402

# BROWSER. Measured 2026-11-28: www.arvadaco.gov, www.crgov.com,
# www.windsorco.gov and www.ci.wheatridge.co.us each answer this project's
# token with HTTP 403, robots.txt included; the stdlib client with the pinned
# Chrome 126 headers is served robots.txt (no rule disallows these pages) and
# each page (HTTP 200, no challenge). Recorded in user-agent-measurements.json.
BROWSER_PAGES = (
    "https://www.arvadaco.gov/157/City-Council",
    "https://www.crgov.com/2270/Meet-Council",
    "https://www.windsorco.gov/149/Town-Board-Members",
    "https://www.ci.wheatridge.co.us/88/Mayor",
    "https://www.ci.wheatridge.co.us/1711/District-I",
    "https://www.ci.wheatridge.co.us/1712/District-II",
    "https://www.ci.wheatridge.co.us/1713/District-III",
    "https://www.ci.wheatridge.co.us/1714/District-IV",
)

# Seats per place, the mayor included, as each city's own pages give them on
# 2026-11-28. An ordinance moves these legitimately: read the page, then
# change the number deliberately.
SEATS = {
    "0820000": 14,  # Denver: mayor, 11 district members, 2 at large
    "0816000": 10,  # Colorado Springs: mayor, 6 district members, 3 at large
    "0804000": 11,  # Aurora: mayor, 6 ward members, 4 at large
    "0827425": 7,   # Fort Collins: mayor and 6 district members
    "0843000": 11,  # Lakewood: mayor and 2 members from each of 5 wards
    "0877290": 9,   # Thornton: mayor and 2 members from each of 4 wards
    "0803455": 7,   # Arvada: mayor, 4 district members, 2 at large
    "0883835": 7,   # Westminster: mayor and 6 councillors, all citywide
    "0862000": 8,   # Pueblo: mayor, 4 district members, 3 at large
    "0832155": 7,   # Greeley: mayor, 4 ward members, 2 at large
    "0812815": 9,   # Centennial: mayor and 2 members from each of 4 districts
    "0807850": 9,   # Boulder: 9 members elected citywide, one of them mayor; 1 unnamed
    "0845970": 7,   # Longmont: mayor, 3 ward members, 3 at large
    "0846465": 9,   # Loveland: mayor and 2 members from each of 4 wards
    "0809280": 11,  # Broomfield: mayor and 2 members from each of 5 wards
    "0812415": 7,   # Castle Rock: mayor and 6 district members
    "0831660": 7,   # Grand Junction: 7 members elected citywide, one of them mayor
    "0816495": 9,   # Commerce City: mayor, 4 ward members, 4 at large
    "0857630": 7,   # Parker: mayor and 6 at large
    "0845255": 7,   # Littleton: mayor, 4 district members, 2 at large
    "0808675": 9,   # Brighton: mayor and 2 members from each of 4 wards
    "0854330": 9,   # Northglenn: mayor and 2 members from each of 4 wards
    "0824785": 7,   # Englewood: 4 district members, 3 at large, one of them mayor
    "0885485": 7,   # Windsor: mayor and 6 district members
    "0884440": 9,   # Wheat Ridge: mayor and 2 members from each of 4 districts
    "0841835": 7,   # Lafayette: 7 members elected citywide, one of them mayor
    "0824950": 7,   # Erie: mayor and 2 members from each of 3 districts
    "0827865": 7,   # Fountain: mayor, 3 ward members, 3 at large
}

# Each city whose wards elect members and whose wards are not drawn, with
# what was found on 2026-11-28.
UNDRAWN = {
    "0816495": "Commerce City's current ward map is served from gisserver.c3gov.com, whose robots.txt did "
               "not answer this project's reader (timed out, three attempts), which reads as disallow; the "
               "city's older copy on ArcGIS Online names the members of 2017 and its wards are 58% apart on "
               "the 2020 census",
    "0854330": "no published map of Northglenn's wards was found: the council's page links none, and none "
               "of the city's ArcGIS Online items is a ward map",
    "0824785": "the only map of Englewood's districts found (the city's CouncilDistricts layer on "
               "agiso.englewoodco.gov) names members who have left the council and is 17.3% apart on the "
               "2020 census, so nothing shows it is the map in force",
    "0885485": "Windsor publishes its six voting districts as PDF maps only (gis.windsorgov.com/MapGallery), "
               "with no layer to read",
}

SPEC = cc.Spec(
    tag="co",
    label="build_co_city_councils",
    user_agent="districtry/1.0 (+https://districtry.com/co/)",
    seats_file="co-city-council-seats.json",
    out_file="co-city-councils.json",
    seats=SEATS,
    # 101 e-mail addresses and 115 numbers were written down on 2026-11-28;
    # these floors are about two thirds of each.
    min_emails=67,
    min_phones=77,
    browser={url: UA_HINTS_CHROME_126 for url in BROWSER_PAGES},
    wards_file="co-city-wards.json",
    undrawn=UNDRAWN,
    excerpts={
        "https://www.lovgov.org/city-government/city-council/council-members":
            "councils/loveland-council-2026-11-28.txt",
        "https://www.englewoodco.gov/government/city-council/city-council-members":
            "councils/englewood-council-2026-11-28.txt",
        "https://www.englewoodco.gov/government/city-council/othoniel-sierra-mayor":
            "councils/englewood-council-2026-11-28.txt",
        "https://www.englewoodco.gov/government/city-council/city-council-members/aaron-martinez-district-3":
            "councils/englewood-council-2026-11-28.txt",
        "https://fountain.colorado.gov/government/city-council":
            "councils/fountain-council-2026-11-28.txt",
    },
)

if __name__ == "__main__":
    cc.main(SPEC, __doc__)
