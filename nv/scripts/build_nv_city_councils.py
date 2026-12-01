#!/usr/bin/env python3
"""
Build nv/data/app/nv-city-councils.json: the mayor and city council of each
of Nevada's six cities of 25,000 people or more, Carson City's mayor and
Board of Supervisors among them, written down from each city's own pages and
proved against them on every build.

    python3 nv/scripts/build_nv_city_councils.py            # read every page, prove every name, write
    python3 nv/scripts/build_nv_city_councils.py --check    # offline
    python3 nv/scripts/build_nv_city_councils.py --watch    # is every name still on its page?

The work is scripts/city_councils.py, which says what the proof is and what it
cannot prove. This file says which places, how many seats each has, and which
pages were read by hand. The seats are in nv/data/source/nv-city-council-seats.json,
kept by hand.

WHICH PLACES. The six the done standard counts (docs/expected-governments.json,
Census 2020 population of 25,000 or more): Las Vegas (641,903), Henderson
(317,610), Reno (264,165), North Las Vegas (262,527), Sparks (108,445) and
Carson City (58,639), a city and county in one government. Nevada's other
cities name nobody on the City or Town card, and gap nv-municipal-officeholders
says so.

WHERE THE NAMES COME FROM, read on 2026-11-28:
  * Las Vegas: the Mayor & City Council page, with the districtry token. It
    names the mayor and the six ward members and prints no member's contact.
  * Henderson: the Mayor and Council page, whose "Bios & More Info" box names
    the mayor and the four ward members. The city's site answers this
    project's reader, and the browser identity UA_HINTS_CHROME_126 as well,
    with an Akamai "Access Denied" (HTTP 403, robots.txt included), so the page
    was read once by hand in Adam's Chrome and is kept as an excerpt
    (nv/data/source/councils/).
  * Reno: the City Council page fills its list of members in from the site's
    directory feed, which is read the way the page reads it, with the
    districtry token (nv/scripts/reno_council_feed.py). The feed prints a
    number beside the mayor and three members, each beside that one record
    alone.
  * North Las Vegas: the City Council page, refused the same way as
    Henderson's and read once by hand in Adam's Chrome (an excerpt). It prints
    no member's contact.
  * Sparks: the City Council and Mayor page, with the districtry token, which
    lists all six with an e-mail address each and prints 775-353-2311 beside
    all six, so that number is the council office's.
  * Carson City: the Clerk-Recorder's table of the city's elected officials,
    refused the same way and read once by hand in Adam's Chrome (an excerpt),
    because the Board of Supervisors page names no one. It prints no member's
    contact.

HOW EACH CITY ELECTS, each from the city's charter as the Legislative Counsel
Bureau publishes it, read on 2026-11-28 with the districtry token:
  * Las Vegas: section 5.010, council candidates are "nominated and voted for
    separately according to the respective wards"; section 5.020(6), every
    other office is voted on by the city at large.
  * Henderson: sections 5.010(4) and 5.020(8), a council member "must be voted
    upon only by the registered voters of the ward"; the mayor at large.
  * Reno: section 5.010(6), a council member "must be elected only by the
    registered voters of the ward"; the mayor at large. Section 3.010(2): each
    November the council elects one of its members vice mayor.
  * North Las Vegas: section 5.010(5), the same as Reno's; the mayor at large.
  * Sparks: section 5.010(5), a council member "must be voted upon only by the
    registered voters of the ward"; the mayor at large.
  * Carson City: section 2.010(4), "All Supervisors, including the Mayor, must
    be voted upon by the registered voters of Carson City at large"; each
    supervisor must live in the ward the seat is for.

WARDS. Las Vegas', Henderson's, Reno's, North Las Vegas' and Sparks' wards are
drawn by the City Council District layer (nv/scripts/build_nv_city_wards.py),
whose --check holds every drawn ward to a seat here. Carson City elects every
seat at large and is not drawn.

RE-READ. Each of the six held an election on 3 November 2026 (Las Vegas' even
wards, section 5.020(2) of its charter; Carson City's Wards 1 and 3, the
Clerk-Recorder's table), and a seat filled then may change hands when the new
term begins: read every page again after the first council meeting of
January 2027. Reno's council chooses its vice mayor each November.
.github/workflows/watch-city-council-pages.yml re-reads every page weekly
except the three read by hand, which nv/WATCH.md re-reads by hand.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "scripts"))
sys.path.insert(0, HERE)

import city_councils as cc  # noqa: E402
import reno_council_feed  # noqa: E402

# Seats per place, the mayor included, as each city's own pages give them on
# 2026-11-28. A charter or ordinance change moves these legitimately: read the
# page, then change the number deliberately.
SEATS = {
    "3240000": 7,  # Las Vegas: mayor and 6 ward members
    "3231900": 5,  # Henderson: mayor and 4 ward members
    "3260600": 7,  # Reno: mayor and 6 ward members
    "3251800": 5,  # North Las Vegas: mayor and 4 ward members
    "3268400": 6,  # Sparks: mayor and 5 ward members
    "3209700": 5,  # Carson City: mayor and 4 supervisors, all at large
}

SPEC = cc.Spec(
    tag="nv",
    label="build_nv_city_councils",
    user_agent="districtry/1.0 (+https://districtry.com/nv/)",
    seats_file="nv-city-council-seats.json",
    out_file="nv-city-councils.json",
    seats=SEATS,
    # 6 e-mail addresses and 4 numbers were written down on 2026-11-28; these
    # floors are about two thirds of each.
    min_emails=4,
    min_phones=3,
    wards_file="nv-city-wards.json",
    readers={"https://www.reno.gov/_includes_/published/catalogue.json": reno_council_feed.text},
    excerpts={
        "https://www.cityofhenderson.com/government/departments/mayor-and-council":
            "councils/henderson-2026-11-28.txt",
        "https://www.cityofnorthlasvegas.com/our-city/city-council":
            "councils/north-las-vegas-2026-11-28.txt",
        "https://www.carsoncity.gov/government/departments-a-f/clerk-recorder/elections-department/"
        "carson-city-elected-officials":
            "councils/carson-city-2026-11-28.txt",
    },
)

if __name__ == "__main__":
    # the feed reader's offline asserts, so every --check exercises it
    reno_council_feed._selftest()
    cc.main(SPEC, __doc__)
