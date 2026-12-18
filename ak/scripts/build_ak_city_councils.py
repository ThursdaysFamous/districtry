#!/usr/bin/env python3
"""
Build ak/data/app/ak-city-councils.json: the mayor and assembly or council of
each of Alaska's 3 cities of 25,000 people or more, written down from each
city's own pages and proved against them on every build.

    python3 ak/scripts/build_ak_city_councils.py            # read every page, prove every name, write
    python3 ak/scripts/build_ak_city_councils.py --check    # offline
    python3 ak/scripts/build_ak_city_councils.py --watch    # is every name still on its page?

The work is scripts/city_councils.py, which says what the proof is and what it
cannot prove. This file says which places, how many seats each has, and how
each elects. The seats are in ak/data/source/ak-city-council-seats.json, kept
by hand.

WHICH PLACES. The 3 the done standard counts (docs/expected-governments.json,
Census 2020 population of 25,000 or more): the Municipality of Anchorage, the
City of Fairbanks and the City and Borough of Juneau, all read on 2026-11-28
by this project's own reader. Anchorage and Juneau are each a city and a
borough in one government, so their assemblies are named on the Borough card
too (ak/scripts/build_ak_borough_officials.py, from the same pages). Alaska's
other cities name nobody on the City card, and gap ak-municipal-officeholders
says so.

WHERE THE NAMES COME FROM, read on 2026-11-28:
  * Anchorage: the assembly's members page fills itself in from the site's
    own feed, _includes_/published/catalogue.json, which the build reads
    instead (the read-the-page-first rule in CLAUDE.md). The feed prints each
    member's district, term, e-mail address at anchorageak.gov and, for 11 of
    the 12, a number with its own label ("Phone", "Office", "Cell", "Text").
    Anna Brawley's address is printed with a zero-width space inside its
    domain (read 2026-11-28), so the address the page gives is not the one it
    appears to be; a misprint is never corrected, and hers does not ship.
    The mayor from the mayor's office page. The page the card links is the
    members page, which is never read.
  * Juneau: the assembly's members page, which prints each member's seat and
    term (Mila Cosgrove, Joyce Niven and Paul Kelly began terms in October
    2026, so the page is up to date with the October 2026 election), an
    e-mail address at juneau.gov behind Cloudflare's e-mail protection, which
    the build decodes, and a cell number for six members. The mayor's number
    is the City and Borough's main line, which the page's footer prints, so it
    is the office's and does not ship.
  * Fairbanks: the city council page and the mayor's office page. The council
    page prints each member's own number. It gives e-mail addresses only to
    its own script, as base64 in a button, which scripts/city_councils.py does
    not read, so none ships. The mayor's number is printed for her executive
    assistant as well, so it is the office's and does not ship.

HOW EACH CITY ELECTS:
  * Anchorage: the Municipal Charter, section 4.01 (ecode360.com/48977252,
    read 2026-11-28): "There shall be six election districts; each shall have
    two assembly members". That a district's own voters elect its members was
    measured: in the official results of the election of 7 April 2026 (the
    Municipal Clerk's "2026 Regular Election Results", a scan, read as an
    image), the Assembly District 4, Seat G contest drew 10,826 ballots of
    39,935 registered voters, and the School Board Seat C contest, which the
    whole municipality votes in, 66,848 of 235,398. The mayor is elected by
    the whole municipality.
  * Juneau: the City and Borough's 2026 guide for candidates (juneau.org,
    read 2026-11-28): three members must live in each of two assembly
    districts and two anywhere in the borough, and "All CBJ residents vote for
    all seats regardless of where they live." So every seat is written `by:
    city`, and no district is drawn.
  * Fairbanks: the mayor and six lettered seats. In the city's official
    results of the election of 6 October 2026 (files.aptuitivcdn.com, linked
    from fairbanks.gov/clerks/city-election-history), the contests for Seats E
    and F were on the ballot in all seven city precincts, as a contest the
    whole city votes in is.

WARDS. Anchorage's six assembly districts are drawn by the City Council
District layer (ak/scripts/build_ak_city_wards.py, from the Municipality's own
map), whose --check holds every drawn district to a seat here.

RE-READ. Anchorage elects in April, Juneau and Fairbanks in October;
.github/workflows/watch-city-council-pages.yml re-reads every page weekly.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "scripts"))

import city_councils as cc  # noqa: E402

# Seats per place, the mayor included, as each place's own page gives them on
# 2026-11-28. A redistricting or a charter change moves these legitimately:
# read the place's page, then change the number deliberately.
SEATS = {
    "0203000": 13,  # Anchorage: mayor, 2 members from each of 6 districts
    "0224230": 7,   # Fairbanks: mayor, 6 lettered seats
    "0236400": 9,   # Juneau: mayor, 2 areawide, 3 living in each of 2 districts
}

SPEC = cc.Spec(
    tag="ak",
    label="build_ak_city_councils",
    user_agent="districtry/1.0 (+https://districtry.com/ak/)",
    seats_file="ak-city-council-seats.json",
    out_file="ak-city-councils.json",
    seats=SEATS,
    # 20 members' e-mail addresses (Anchorage 11, Juneau 9) and 23 members'
    # numbers (Anchorage 11, Juneau 6, Fairbanks 6) were written down on
    # 2026-11-28; these floors are about two thirds of each.
    min_emails=14,
    min_phones=15,
    wards_file="ak-city-wards.json",
)

if __name__ == "__main__":
    cc.main(SPEC, __doc__)
