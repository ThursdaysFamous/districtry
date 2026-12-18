#!/usr/bin/env python3
"""
Build wa/data/app/wa-city-councils.json: the mayor and council of each of
Washington's forty-five cities of 25,000 people or more, written down from
each city's own pages and proved against them on every build.

    python3 wa/scripts/build_wa_city_councils.py            # read every page, prove every name, write
    python3 wa/scripts/build_wa_city_councils.py --check    # offline
    python3 wa/scripts/build_wa_city_councils.py --watch    # is every name still on its page?

The work is scripts/city_councils.py, which says what the proof is and what it
cannot prove. This file says which cities, how many seats each has, which
pages are read with a browser's client and why, and which pages were read by
hand. The seats are in wa/data/source/wa-city-council-seats.json, kept by
hand.

WHICH CITIES. The forty-five the done standard counts
(docs/expected-governments.json, Census 2020 population of 25,000 or more):
Seattle, Spokane, Tacoma, Vancouver, Bellevue, Kent, Everett, Renton, Spokane
Valley, Federal Way, Yakima, Kirkland, Bellingham, Auburn, Kennewick, Pasco,
Marysville, Redmond, Sammamish, Lakewood, Richland, Shoreline, Olympia,
Lacey, Burien, Bothell, Edmonds, Puyallup, Bremerton, Lynnwood, Issaquah,
Longview, Lake Stevens, Wenatchee, Mount Vernon, University Place, Walla
Walla, Pullman, Des Moines, Maple Valley, SeaTac, Camas, Mercer Island, Moses
Lake and Tumwater. Washington's other cities and towns name nobody on the
City card, and gap wa-municipal-officeholders says so. The Association of
Washington Cities' member list was used only to find each city's website, and
no name comes from it. MRSC was not read: its robots.txt disallows every path
in its * group, which binds this project's reader.

WHERE THE NAMES COME FROM, read on 2026-11-28 with the districtry token except
where it says otherwise:
  * Everett and Issaquah: each site answers the token with HTTP 403 and serves
    the pinned Chrome client (user-agent-measurements.json), so their pages
    are read with that client (BROWSER below).
  * Kent, Richland, Shoreline, Wenatchee, Walla Walla, Tumwater and Spokane:
    each site answers this project's reader with HTTP 403 to its own token,
    and to the pinned Chrome client with HTTP 403 (Spokane: a "Checking Your
    Browser" page), so the pages were read once by hand in Adam's Chrome and
    are kept as excerpts (wa/data/source/councils/, EXCERPTS below).
    Spokane's check cleared by itself in that browser.
  * Kirkland: the mail links of Positions 1 and 5 send to addresses other
    than the ones they print, so neither address ships (read 2026-11-28).
  * Wenatchee's members' "Email" links open the city's web form and print no
    address, so no Wenatchee address ships.
  * Office values are kept apart from members' own: the lines and mailboxes
    a page gives the council's or mayor's office are written as officeLines
    and officeMailboxes in the seats file and never shown as a member's.

HOW EACH CITY ELECTS ITS SEATS (the `how` text in the seats file). RCW
35A.12.040 (read from lawfilesext.leg.wa.gov; app.leg.wa.gov's robots.txt
disallows everything): a code city's council positions are elected at large
unless the city provides for wards, and RCW 35A.13.020 applies that to
council-manager cities. RCW 35.18.020: in a first-class city with wards, the
ward's voters nominate in the primary and the whole city votes in the general
election unless the city limited that before 1994. So a seat tied to a ward
is not always elected by that ward, and where a page does not say, the
Secretary of State's precinct results (results.vote.wa.gov, the general
elections of 4 November 2025 and 7 November 2023, one row for each contest in
each precinct) settle it: a ward contest on the ballot in only that ward's
precincts is elected by the ward, and one on the ballot in every precinct
the at-large contests reach is elected citywide. King County reports only
totals there and Whitman leaves out uncontested contests, so neither
county's cities can be settled that way.
  * Elected by district (by=ward): Seattle (Districts 1 to 7; Positions 8
    and 9 citywide), Tacoma (Districts 1 to 5), Everett (Districts 1 to 5),
    Pasco (Districts 1 to 6), Yakima (Districts 1 to 7; its filing page,
    www.yakimawa.gov/council/filing-for-a-city-council-position/,
    says only a district's registered voters vote for its position, in the
    primary and the general election), Puyallup (Districts 1 to 3),
    Bremerton (Districts 1 to 7), Wenatchee (Districts 1 to 5), Spokane
    (two members for each of Districts 1 to 3; the council president
    citywide) and Pullman (two members for each of Wards 1 to 3; Pullman City
    Code 1.76.020, read once by hand at
    pullman.municipal.codes/Code/1.76, which refuses this
    project's reader: each councilmember except the one at large is
    nominated and elected by the voters of the ward).
  * Tied to a ward and elected citywide (by=city, with the ward): Kennewick,
    Mount Vernon, Camas, Bellingham and Walla Walla, each from the precinct
    results.
  * At large: the other thirty, from each page's own words or, where it
    names its members without districts, under RCW 35A.12.040.

WARDS. Eight cities' districts are drawn (wa/scripts/build_wa_city_wards.py,
whose --check holds every drawn district to a seat here). Yakima and
Wenatchee elect by district and are not drawn, for the reasons UNDRAWN
gives; their cards say the member is elected by district without a map to
find which.

RE-READ. Bellevue's Position 1 is vacant (the city's home page says the
member resigned; the council appoints). Redmond's page says Positions 3 and
5 are vacant from 1 and 5 January 2027. .github/workflows/
watch-city-council-pages.yml re-reads every page weekly except the seven
cities read by hand, which wa/WATCH.md re-reads by hand.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "scripts"))
sys.path.insert(0, HERE)

import city_councils as cc  # noqa: E402
from scraper_common import UA_HINTS_CHROME_126  # noqa: E402

# BROWSER. Hosts that refused this project's token on 2026-11-28, robots.txt
# included (HTTP 403); measured with scripts/probe_user_agents.py.
BROWSER_PAGES = (
    "https://www.everettwa.gov/citycouncil",
    "https://www.everettwa.gov/1132/About-Mayor-Franklin",
    "https://www.everettwa.gov/3053/Erica-Weir---District-1",
    "https://www.everettwa.gov/2944/Paula-Rhyne---District-2",
    "https://www.everettwa.gov/3057/Don-Schwab---District-3",
    "https://www.everettwa.gov/3058/Luis-Burbano---District-4",
    "https://www.everettwa.gov/3059/Ben-Zarlingo---District-5",
    "https://www.everettwa.gov/3060/Scott-Bader---At-Large",
    "https://www.everettwa.gov/3020/Judy-Tuohy---At-Large",
    "https://www.issaquahwa.gov/527/Members",
)


# The seats each city has, mayor included (see city_councils.Spec).
SEATS = {
    "5363000": 10,  # Seattle
    "5374060": 7,  # Vancouver
    "5335940": 7,  # Kirkland
    "5357745": 8,  # Renton
    "5323515": 8,  # Federal Way
    "5303180": 8,  # Auburn
    "5361115": 7,  # Sammamish
    "5338038": 7,  # Lakewood
    "5351300": 7,  # Olympia
    "5336745": 7,  # Lacey
    "5308850": 7,  # Burien
    "5307380": 7,  # Bothell
    "5320750": 8,  # Edmonds
    "5340840": 8,  # Lynnwood
    "5340245": 7,  # Longview
    "5373465": 7,  # University Place
    "5356625": 8,  # Pullman
    "5317635": 7,  # Des Moines
    "5345005": 7,  # Mercer Island
    "5357535": 8,  # Redmond
    "5343955": 8,  # Marysville
    "5347245": 7,  # Moses Lake
    "5370000": 9,  # Tacoma
    "5305210": 7,  # Bellevue
    "5322640": 8,  # Everett
    "5333805": 8,  # Issaquah
    "5353545": 7,  # Pasco
    "5380010": 7,  # Yakima
    "5356695": 7,  # Puyallup
    "5335275": 7,  # Kennewick
    "5347560": 8,  # Mount Vernon
    "5309480": 8,  # Camas
    "5305280": 8,  # Bellingham
    "5307695": 8,  # Bremerton
    "5343150": 7,  # Maple Valley
    "5362288": 7,  # SeaTac
    "5367167": 7,  # Spokane Valley
    "5337900": 8,  # Lake Stevens
    "5335415": 8,  # Kent
    "5358235": 7,  # Richland
    "5363960": 7,  # Shoreline
    "5377105": 8,  # Wenatchee
    "5375775": 7,  # Walla Walla
    "5372905": 8,  # Tumwater
    "5367000": 8,  # Spokane
}

# Pages whose sites refuse this project's reader with every client
# (user-agent-measurements.json), each read once by hand in Adam's Chrome and
# kept as a dated excerpt; the build reads the excerpt in place of the page.
EXCERPTS = {
    "https://www.kentwa.gov/government/kent-city-council": "councils/kent-council-2026-11-28.txt",
    "https://www.kentwa.gov/government/kent-mayor": "councils/kent-council-2026-11-28.txt",
    "https://www.richlandwa.gov/government/city-leadership/city-council":
        "councils/richland-council-2026-11-28.txt",
    "https://www.shorelinewa.gov/government/elected-and-appointed-officials/shoreline-city-council":
        "councils/shoreline-council-2026-11-28.txt",
    "https://www.wenatcheewa.gov/government/wenatchee-city-council/meet-the-council-members":
        "councils/wenatchee-council-2026-11-28.txt",
    "https://www.wenatcheewa.gov/government/mayor-s-office/meet-the-mayor":
        "councils/wenatchee-council-2026-11-28.txt",
    "https://www.wallawallawa.gov/government/city-council": "councils/walla-walla-council-2026-11-28.txt",
    "https://www.ci.tumwater.wa.us/government/mayor-city-council": "councils/tumwater-council-2026-11-28.txt",
    "https://my.spokanecity.org/citycouncil/members/": "councils/spokane-council-2026-11-28.txt",
    "https://my.spokanecity.org/mayor/": "councils/spokane-council-2026-11-28.txt",
}

UNDRAWN = {
    "5380010": "Yakima's map of its council districts is served only from gis.yakimawa.gov, whose "
               "robots.txt disallows every path for every reader (read 2026-11-28), and no copy on "
               "ArcGIS Online by the city or Yakima County was found",
    "5377105": "Wenatchee publishes no map of its council districts that this project found: none on "
               "ArcGIS Online by the city or Chelan County (searched 2026-11-28), and the city's site "
               "refuses this project's reader",
}

SPEC = cc.Spec(
    tag="wa",
    label="build_wa_city_councils",
    user_agent="districtry/1.0 (+https://districtry.com/wa/)",
    seats_file="wa-city-council-seats.json",
    out_file="wa-city-councils.json",
    seats=SEATS,
    min_emails=96,  # two thirds of the 144 members the seats file gives an address (2026-11-28)
    min_phones=70,  # two thirds of the 105 given a number
    browser={url: UA_HINTS_CHROME_126 for url in BROWSER_PAGES},
    undrawn=UNDRAWN,
    excerpts=EXCERPTS,
)

if __name__ == "__main__":
    cc.main(SPEC, __doc__)
