#!/usr/bin/env python3
"""
Build nm/data/app/nm-city-councils.json: the mayor and governing body of each
of New Mexico's ten cities of 25,000 people or more, written down from each
city's own pages and proved against them on every build.

    python3 nm/scripts/build_nm_city_councils.py            # read every page, prove every name, write
    python3 nm/scripts/build_nm_city_councils.py --check    # offline
    python3 nm/scripts/build_nm_city_councils.py --watch    # is every name still on its page?

The work is scripts/city_councils.py, which says what the proof is and what it
cannot prove. This file says which places, how many seats each has, and which
page was read by hand. The seats are in nm/data/source/nm-city-council-seats.json,
kept by hand.

WHICH PLACES. The ten the done standard counts (docs/expected-governments.json,
Census 2020 population of 25,000 or more): Albuquerque (564,559), Las Cruces
(111,385), Rio Rancho (104,046), Santa Fe (87,505), Roswell (48,422),
Farmington (46,624), Hobbs (40,508), Clovis (38,567), Carlsbad (32,238) and
Alamogordo (30,898). New Mexico's other cities, towns and villages name nobody
on the City, Town or Village card, and gap nm-municipal-officeholders says so.

WHERE THE NAMES COME FROM, read on 2026-11-28 with the districtry token except
where it says otherwise:
  * Albuquerque: each councilor's district page, which prints the councilor's
    e-mail address (behind Cloudflare's e-mail protection), and the mayor's
    page. The numbers on the district pages are each councilor's policy
    analyst's, so none ships.
  * Las Cruces: the City Council page. The city's site answers this project's
    reader with HTTP 403, robots.txt included, so the page was read once by
    hand in Adam's Chrome and is kept as an excerpt
    (nm/data/source/councils/). It prints no member's contact.
  * Rio Rancho: the Governing Body page (the mayor's e-mail address) and each
    councilor's district page, which prints the councilor's e-mail address
    and mobile number beside 505-891-5004, the governing body's office line.
    District 2's page says its councilor resigned effective 19 November 2026;
    the seat prints as vacant until the mayor's appointee is named.
  * Santa Fe: the Elected Officials page, which prints a number and an e-mail
    address beside each councilor and a number beside the mayor; the mayor's
    address there is the office's mailbox, mayor@santafenm.gov.
  * Roswell: the City Council section of the city's staff directory, which
    prints each member's e-mail address and number. The City Council page's
    own list agrees with it; that page's side menu still names a former Ward 2
    member, so the directory is the page cited.
  * Farmington: the Meet Your City Council page, with an e-mail address and a
    number beside each councilor.
  * Hobbs: the City Commission page, with an e-mail address and a number
    beside each member. District 1's number is an extension of a city line
    and District 4's number is printed with a doubled hyphen; neither ships.
  * Clovis: each member's page in the city's staff directory, with an e-mail
    address and a number each. The mayor's page prints 575-763-9653 as City
    Hall, which is the office's.
  * Carlsbad: the Elected Officials page, with an e-mail address beside each
    council member; the mayor's number and address there are the city's main
    line and the mayor's office mailbox.
  * Alamogordo: each member's page, with an e-mail address and a number each.

HOW EACH CITY ELECTS:
  * Albuquerque: the council's history page says each of the nine districts
    elects one councilor; the charter, Article V, section 1, that "the Mayor
    shall be elected by the registered qualified electors of the city" (read
    once by hand in Adam's Chrome on American Legal's code library, which
    refuses this project's reader).
  * Las Cruces: the charter, section 2.01(a) and (d), each councilor "shall be
    elected by the resident, qualified voters of that district only" and the
    mayor at large (the city's own PDF, read once by hand in Adam's Chrome).
  * Rio Rancho: the charter, section 2.02(A), one councilor "shall be elected
    by the qualified electors in each of six City Council districts" and the
    mayor at large (eCode360, read once by hand in Adam's Chrome).
  * Santa Fe: the charter, section 6.03, four dual-member districts; section
    6.05, one councilor elected from each district at each regular election;
    section 5.01(A), the mayor "elected at large by the voters of the city"
    (the city's own PDF, with the districtry token).
  * Roswell: the City Council page, "two city councilors represent one of the
    city's five wards" and the mayor is elected at large.
  * Farmington: the Meet Your City Council page lists one councilor for each
    district beside its voting districts map and does not say more; the
    card's `how` says only that.
  * Hobbs: the charter, sections 4-1 and 4-2, a commissioner is "elected by,
    the registered qualified electors of that district" and "the mayor shall
    be voted on at-large" (the city's own PDF, a scanned document read as
    images).
  * Clovis: the charter, sections 4-2 and 4-3, two commissioners from each of
    four districts, each "elected by, the registered qualified electors of
    that district", and the mayor at large (Municode, read once by hand in
    Adam's Chrome).
  * Carlsbad: the Elected Officials page lists two council members for each
    district beside a council district map and does not say more; the card's
    `how` says only that.
  * Alamogordo: the charter, Article VII, section 2, six commissioners
    "elected by the qualified voters of each of the six (6) single-member
    districts" and the mayor at large (Municode, read once by hand in Adam's
    Chrome).

WARDS. The districts of Albuquerque, Rio Rancho, Santa Fe, Hobbs, Clovis,
Carlsbad and Alamogordo and the wards of Roswell are drawn by the City Council
District layer (nm/scripts/build_nm_city_wards.py), whose --check holds every
drawn district to a seat here. Las Cruces' and Farmington's are not drawn
(SPEC.undrawn says why).

RE-READ. New Mexico's cities elect in odd-numbered years (the Regular Local
Election, next in November 2027; Hobbs' charter still names March of
even-numbered years). Rio Rancho's District 2 is to be filled by appointment:
read its page again in December 2026. .github/workflows/watch-city-council-pages.yml
re-reads every page weekly except the one read by hand, which nm/WATCH.md
re-reads by hand.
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
    "3502000": 10,  # Albuquerque: mayor and 9 district councilors
    "3539380": 7,   # Las Cruces: mayor and 6 district councilors
    "3563460": 7,   # Rio Rancho: mayor and 6 district councilors
    "3570500": 9,   # Santa Fe: mayor and 2 councilors from each of 4 districts
    "3564930": 11,  # Roswell: mayor and 2 councilors from each of 5 wards
    "3525800": 5,   # Farmington: mayor and 4 district councilors
    "3532520": 7,   # Hobbs: mayor and 6 district commissioners
    "3516420": 9,   # Clovis: mayor and 2 commissioners from each of 4 districts
    "3512150": 9,   # Carlsbad: mayor and 2 council members from each of 4 districts
    "3501780": 7,   # Alamogordo: mayor and 6 district commissioners
}

NOT_DRAWN = {
    "3539380": "it publishes its council districts only on the city's own map server, "
               "whose robots.txt disallows this project's reader",
    "3525800": "the only map of its council districts this project found is a 2012 web map "
               "with no layer it can read, and the city's own map server does not answer",
}

SPEC = cc.Spec(
    tag="nm",
    label="build_nm_city_councils",
    user_agent="districtry/1.0 (+https://districtry.com/nm/)",
    seats_file="nm-city-council-seats.json",
    out_file="nm-city-councils.json",
    seats=SEATS,
    # 67 e-mail addresses and 49 numbers were written down on 2026-11-28; these
    # floors are about two thirds of each.
    min_emails=45,
    min_phones=33,
    wards_file="nm-city-wards.json",
    undrawn=NOT_DRAWN,
    excerpts={
        "https://www.lascruces.gov/government/city-council/": "councils/las-cruces-2026-11-28.txt",
    },
)

if __name__ == "__main__":
    cc.main(SPEC, __doc__)
