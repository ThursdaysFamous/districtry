#!/usr/bin/env python3
"""
Build md/data/app/md-city-councils.json: the mayor and council of each of
Maryland's ten cities of 25,000 people or more, written down from each city's
own pages and proved against them on every build.

    python3 md/scripts/build_md_city_councils.py            # read every page, prove every name, write
    python3 md/scripts/build_md_city_councils.py --check    # offline
    python3 md/scripts/build_md_city_councils.py --watch    # is every name still on its page?

The work is scripts/city_councils.py, which says what the proof is and what it
cannot prove. This file says which places, how many seats each has, and which
page was read by hand. The seats are in md/data/source/md-city-council-seats.json,
kept by hand.

WHICH PLACES. The ten the done standard counts (docs/expected-governments.json,
Census 2020 population of 25,000 or more): Baltimore (585,708), Frederick
(78,171), Gaithersburg (69,657), Rockville (67,117), Bowie (58,329),
Hagerstown (43,527), Annapolis (40,812), College Park (34,740), Salisbury
(33,050) and Laurel (30,060). Maryland's other 147 cities, towns and villages
name nobody on the City, Town or Village card, and gap md-municipal-officeholders
says so.

WHY EACH CITY'S OWN PAGES AND NOT THE MARYLAND MANUAL. The Maryland Manual's
page for each municipality lists its officials, and it is the one statewide
list. Read on 2026-11-28 it was behind each city's own page in five of these
ten: it names Gaithersburg's former mayor, a former Salisbury District 2
member and a former Frederick District 4 member, and does not name Bowie's
mayor elected in April 2026. So each city's own pages are the source, and the
Manual is cited only for what a city's pages do not say.

WHERE THE NAMES COME FROM, read on 2026-11-28 with the districtry token except
where it says otherwise:
  * Baltimore: the City Council Members page, each member's own page (which
    prints the member's e-mail address and number; Districts 2 and 4 have no
    page and print neither) and the mayor's page.
  * Frederick: the City Council page, with an e-mail address beside each
    member, and the Office of the Mayor page, whose mayor@ address is the
    office's mailbox.
  * Gaithersburg: the Mayor and City Council biographies page. The city's
    site answers this project's reader with HTTP 403 (Akamai, "Access
    Denied"), robots.txt included, so the page was read once by hand in Adam's
    Chrome and is kept as an excerpt (md/data/source/councils/).
  * Rockville: the Mayor and Council page and each member's page, which prints
    the member's e-mail address and number. mayorcouncil@ is the body's
    mailbox.
  * Bowie: the City Council page and each member's page, with an e-mail
    address each. Every page prints 301-809-3029, which is the council's
    office line.
  * Hagerstown: the Meet the Mayor and Meet the City Council pages, with an
    e-mail address each; (301) 766-4175 and mayorandcouncil@ are the office's.
  * Annapolis: the City Council page, with an e-mail address and a number
    beside each alderman and alderwoman and the mayor's office line
    410-263-7997.
  * College Park: the Mayor and Council page, with an e-mail address and a
    number beside the mayor and every councilmember.
  * Salisbury: the City Council page, with an e-mail address and a number
    beside each member, and the Mayor's Office page; 410-548-3140,
    410-548-3100 and allcitycouncilmembers@ are the offices'.
  * Laurel: the Office of the City Council page, with an e-mail address beside
    each councilmember, and the Office of the Mayor page; laurelmayor@ is the
    page's "Email the Office of the Mayor" address, and clerk@ and
    301-725-5300 are the office's.

HOW EACH CITY ELECTS, each from the city's own charter as the Department of
Legislative Services publishes it (Maryland municipal charters, 2022 and 2024
editions) unless it says otherwise:
  * Baltimore: the council's How the Council Works page, fourteen members by
    district and the Council President by the whole city; the Maryland Manual,
    the mayor by the city's voters.
  * Frederick: the City Council page, two members at large and one from each
    of five districts; the charter, section 9, the mayor by the city's
    registered voters. (The 2024 edition of the charter still describes the
    Board of Aldermen elected at large before the districts, so the council
    page is cited for the districts.)
  * Gaithersburg: section 31, the mayor and every council member by the whole
    city.
  * Rockville: article III, section 4, the mayor and six councilmembers by the
    whole city.
  * Bowie: sections 29 and 30, one councilmember from each of four districts
    and the mayor and two councilmembers at large.
  * Hagerstown: section 504, the mayor and five councilmembers by the whole
    city.
  * Annapolis: article II, sections 1 and 2, one alderman from each of eight
    wards and the mayor by the city's voters.
  * College Park: sections C2-2 and C3-5, two councilmembers from each of four
    districts and the mayor by the whole city.
  * Salisbury: sections SC1-20 and SC6-9, one councilmember from each of five
    districts and the mayor by the whole city.
  * Laurel: section 605, two councilmembers from each of two wards, one at
    large, and the mayor by the whole city.

WARDS. The districts of Baltimore, Bowie, College Park and Salisbury and the
wards of Annapolis and Laurel are drawn by the City Council District layer
(md/scripts/build_md_city_wards.py), whose --check holds every drawn district
to a seat here. Frederick's are not drawn (NOT_DRAWN says why). Gaithersburg,
Rockville and Hagerstown elect every member at large.

RE-READ. Each Maryland city elects on the calendar its own charter sets, and
no one list of them was read; read a city's pages again after its next
election. .github/workflows/watch-city-council-pages.yml re-reads every page
weekly except the one read by hand, which md/WATCH.md re-reads by hand.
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
    "2404000": 16,  # Baltimore: mayor, Council President and 14 district members
    "2430325": 8,   # Frederick: mayor, 2 at large and 5 district members
    "2431175": 6,   # Gaithersburg: mayor and 5 members at large
    "2467675": 7,   # Rockville: mayor and 6 councilmembers at large
    "2408775": 7,   # Bowie: mayor, 2 at large and 4 district councilmembers
    "2436075": 6,   # Hagerstown: mayor and 5 councilmembers at large
    "2401600": 9,   # Annapolis: mayor and 8 ward aldermen
    "2418750": 9,   # College Park: mayor and 2 councilmembers from each of 4 districts
    "2469925": 6,   # Salisbury: mayor and 5 district councilmembers
    "2445900": 6,   # Laurel: mayor, 1 at large and 2 councilmembers from each of 2 wards
}

NOT_DRAWN = {
    "2430325": "the map of its council districts its council page links to draws no districts, "
               "and the layer behind it is no longer on the city's map server",
}

SPEC = cc.Spec(
    tag="md",
    label="build_md_city_councils",
    user_agent="districtry/1.0 (+https://districtry.com/md/)",
    seats_file="md-city-council-seats.json",
    out_file="md-city-councils.json",
    seats=SEATS,
    # 73 e-mail addresses and 42 numbers were written down on 2026-11-28; these
    # floors are about two thirds of each.
    min_emails=48,
    min_phones=28,
    wards_file="md-city-wards.json",
    undrawn=NOT_DRAWN,
    excerpts={
        "https://www.gaithersburgmd.gov/government/mayor-city-council/mayor-city-council-biographies":
            "councils/gaithersburg-2026-11-28.txt",
    },
)

if __name__ == "__main__":
    cc.main(SPEC, __doc__)
