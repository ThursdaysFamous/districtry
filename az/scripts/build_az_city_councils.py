#!/usr/bin/env python3
"""
Build az/data/app/az-city-councils.json: the mayor and council of each of
Arizona's thirty-one cities and towns of 25,000 people or more, written down
from each one's own pages and proved against them on every build.

    python3 az/scripts/build_az_city_councils.py            # read every page, prove every name, write
    python3 az/scripts/build_az_city_councils.py --check    # offline
    python3 az/scripts/build_az_city_councils.py --watch    # is every name still on its page?

The work is scripts/city_councils.py, which says what the proof is and what it
cannot prove. This file says which cities, how many seats each has, which
pages are read with a browser's client and why, and which pages were read by
hand. The seats are in az/data/source/az-city-council-seats.json, kept by
hand.

WHICH CITIES. The thirty-one the done standard counts
(docs/expected-governments.json, Census 2020 population of 25,000 or more):
Phoenix, Tucson, Mesa, Chandler, Gilbert, Glendale, Scottsdale, Peoria,
Tempe, Surprise, Yuma, Avondale, Goodyear, Flagstaff, Buckeye, Lake Havasu City, Casa Grande,
Maricopa, Marana, Queen Creek, Prescott Valley, Oro Valley, Prescott, Sierra
Vista, Bullhead City, Apache Junction, El Mirage, San Luis, Kingman, Sahuarita
and Florence. Arizona's other cities and towns name nobody on the City card,
and gap az-municipal-officeholders says so. The League of Arizona Cities and
Towns' directory was used only to find each city's website, and no name comes
from it.

WHERE THE NAMES COME FROM, read on 2026-11-28 with the districtry token except
where it says otherwise:
  * Avondale and Prescott: each site answers the token with HTTP 403 and
    serves the pinned Chrome client (user-agent-measurements.json), so their
    pages are read with that client (BROWSER below).
  * Gilbert, Peoria, Tempe, Yuma, Goodyear, Buckeye, Queen Creek, Sierra Vista
    and Kingman: each site answers this project's reader with HTTP 403 to its
    own token and to the pinned Chrome client, robots.txt included, so the
    pages were read once by hand in Adam's Chrome and are kept as excerpts
    (az/data/source/councils/, EXCERPTS below). Kingman's mayor and vice mayor
    each have a page of their own, and all three pages are in one excerpt.
  * Florence: www.florenceaz.gov sends its certificate without the
    intermediate that signed it (scripts/probe_incomplete_tls_chains.py,
    2026-11-28), so the page is read with that intermediate pinned in
    scripts/aia_bundle.py ("sectigo-dv-r36", INTERMEDIATES below).
  * Surprise: the council page's text is filled in by a script from
    CivicPlus's content service; the names are in the page's own navigation
    ("District 1 - Nick Haney"), which the build proves against. Its
    redistricting page was read through that service on 2026-11-28, with the
    key the page gives every visitor (never written down), for the `how` text.
  * Sahuarita's page prints its seventh member's first name and no surname in
    its text, so that seat ships unnamed with the reason.
  * Office values are kept apart from members' own: the lines and mailboxes
    a page gives the council's or mayor's office are written as officeLines
    and officeMailboxes in the seats file and never shown as a member's. A
    number every member shares (Yuma's, Gilbert's) is the office's.

HOW EACH CITY ELECTS ITS SEATS (the `how` text in the seats file). A.R.S.
9-232.04 (towns) and 9-273 (cities): a council is elected at large, and
districts are an alternative the voters choose.
  * Elected by district (by=ward): Phoenix (Districts 1 to 8), Mesa (1 to 6),
    Glendale (six named districts), Peoria (six named districts, numbered as
    Maricopa County Elections numbers them), Surprise (1 to 6) and Buckeye
    (1 to 6); each mayor at large. Each from the city's own pages, Surprise's
    from its redistricting page and Maricopa County's map.
  * Tied to a ward and elected citywide (by=city, with the ward): Tucson,
    whose clerk's elections page says each ward nominates its member in the
    primary and the whole city elects in the general election. Its wards are
    not drawn.
  * At large: the other twenty-four, from each page's own words or, where it
    names its members without districts, under A.R.S. 9-232.04 and 9-273.

WARDS. The six cities' districts are drawn from Maricopa County Elections'
map (az/scripts/build_az_city_wards.py, whose --check holds every drawn
district to a seat here).

RE-READ. Members elected on 3 November 2026 take office in December 2026 or
January 2027 in several cities; az/WATCH.md lists each city and date.
.github/workflows/watch-city-council-pages.yml re-reads every page weekly
except the nine cities read by hand, which az/WATCH.md re-reads by hand.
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
# included (HTTP 403), and served the pinned Chrome client; measured with
# scripts/probe_user_agents.py.
BROWSER_PAGES = (
    "https://avondaleaz.gov/government/mayor-council/",
    "https://prescott-az.gov/prescott-city-clerk/city-council/",
)

# The seats each city has, mayor included (see city_councils.Spec).
SEATS = {
    "0402830": 7,  # Apache Junction
    "0404720": 7,  # Avondale
    "0407940": 7,  # Buckeye
    "0408220": 7,  # Bullhead City
    "0410530": 7,  # Casa Grande
    "0412000": 7,  # Chandler
    "0422220": 7,  # El Mirage
    "0423620": 7,  # Flagstaff
    "0423760": 7,  # Florence
    "0427400": 7,  # Gilbert
    "0427820": 7,  # Glendale
    "0428380": 7,  # Goodyear
    "0437620": 7,  # Kingman
    "0439370": 7,  # Lake Havasu City
    "0444270": 7,  # Marana
    "0444410": 7,  # Maricopa
    "0446000": 7,  # Mesa
    "0451600": 7,  # Oro Valley
    "0454050": 7,  # Peoria
    "0455000": 9,  # Phoenix
    "0457380": 7,  # Prescott
    "0457450": 7,  # Prescott Valley
    "0458150": 7,  # Queen Creek
    "0462140": 7,  # Sahuarita
    "0463470": 7,  # San Luis
    "0465000": 7,  # Scottsdale
    "0466820": 7,  # Sierra Vista
    "0471510": 7,  # Surprise
    "0473000": 7,  # Tempe
    "0477000": 7,  # Tucson
    "0485540": 7,  # Yuma
}

# Pages whose sites refuse this project's reader with every client
# (user-agent-measurements.json), each read once by hand in Adam's Chrome and
# kept as a dated excerpt; the build reads the excerpt in place of the page.
EXCERPTS = {
    "https://www.gilbertaz.gov/departments/town-hall/mayor-town-council":
        "councils/gilbert-council-2026-11-28.txt",
    "https://www.peoriaaz.gov/government/mayor-and-city-council": "councils/peoria-council-2026-11-28.txt",
    "https://www.tempe.gov/government/mayor-and-city-council": "councils/tempe-council-2026-11-28.txt",
    "https://www.yumaaz.gov/government/mayor-and-council": "councils/yuma-council-2026-11-28.txt",
    "https://www.goodyearaz.gov/government/mayor-and-council": "councils/goodyear-council-2026-11-28.txt",
    "https://www.buckeyeaz.gov/government/city-clerk/mayor-and-council":
        "councils/buckeye-council-2026-11-28.txt",
    "https://www.queencreekaz.gov/government/town-council": "councils/queen-creek-council-2026-11-28.txt",
    "https://www.sierravistaaz.gov/government/city-council": "councils/sierra-vista-council-2026-11-28.txt",
    "https://www.cityofkingman.gov/government/city-administration/city-council":
        "councils/kingman-council-2026-11-28.txt",
    "https://www.cityofkingman.gov/government/city-administration/mayor":
        "councils/kingman-council-2026-11-28.txt",
    "https://www.cityofkingman.gov/government/city-administration/vice-mayor":
        "councils/kingman-council-2026-11-28.txt",
}

# A host that sends its certificate without the intermediate that signed it,
# and the pinned intermediate (scripts/aia_bundle.py) that completes the chain.
INTERMEDIATES = {"www.florenceaz.gov": "sectigo-dv-r36"}

SPEC = cc.Spec(
    tag="az",
    label="build_az_city_councils",
    user_agent="districtry/1.0 (+https://districtry.com/az/)",
    seats_file="az-city-council-seats.json",
    out_file="az-city-councils.json",
    seats=SEATS,
    min_emails=61,  # two thirds of the 91 members the seats file gives an address (2026-11-28)
    min_phones=31,  # two thirds of the 46 given a number
    browser={url: UA_HINTS_CHROME_126 for url in BROWSER_PAGES},
    excerpts=EXCERPTS,
    intermediates=INTERMEDIATES,
)

if __name__ == "__main__":
    cc.main(SPEC, __doc__)
