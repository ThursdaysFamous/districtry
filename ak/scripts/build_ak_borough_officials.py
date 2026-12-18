#!/usr/bin/env python3
"""
Build ak/data/app/ak-borough-officials.json: the mayor and assembly of 17 of
Alaska's 19 organized boroughs, seat by seat, written down by hand from the
borough's own website and proved against it on every build. Anchorage and
Juneau, each a city and a borough in one government, are on the City card's
roster (ak/scripts/build_ak_city_councils.py, from the same pages), which the
Borough card reads for them.

    python3 ak/scripts/build_ak_borough_officials.py            # read every page, prove every name, write
    python3 ak/scripts/build_ak_borough_officials.py --check    # offline
    python3 ak/scripts/build_ak_borough_officials.py --watch    # is every name still on its page?

The work is scripts/city_councils.py, the same module the City card's
councils and Arizona's, Nevada's and Utah's county boards use, which says
what the proof is and what it cannot prove. This file says which boroughs,
how many seats each has, and why. The seats are in
ak/data/source/ak-borough-assembly-seats.json, kept by hand.

WHO GOVERNS AN ALASKA BOROUGH. An elected assembly and an elected mayor; six
of the 19 (Anchorage, Juneau, Sitka, Skagway, Wrangell and Yakutat) are a city
and a borough in one government. The 11 census areas the Census Bureau draws
over the Unorganized Borough have no borough government, so they have no
entry here and the card says so (ak/index.html, AK_COUNTY_NOTES). Each
borough's own charter or code says how its seats are elected, so each seat
says `by` only where a page read says so, and "unknown" elsewhere:
  * by district ("ward"): Kenai Peninsula (the borough's 2025 voter pamphlet, published
    by the borough and read on 2026-12-06 from the City of Homer's copy: a
    voter qualifies as a resident of "the borough and the precinct,
    Assembly/Board of Education district and/or service area in which
    voting") and Matanuska-Susitna (its assembly page: "seven members elected
    from districts").
  * by the whole borough ("city"): Denali (its charter, section 2.02, read on
    ecode360.com/48105203 on 2026-12-06: "representation by district and
    at-large voting", so each seat names its district and every voter votes
    for it), Fairbanks North Star, Ketchikan Gateway, Kodiak Island and
    Skagway, each from its own page.
  * "unknown": every other seat, where the borough's page names no rule.

WHERE THE NAMES COME FROM. Each borough's own website, read on 2026-11-28 and
re-read for seats on 2026-12-06, and in Bristol Bay its official results of
the October 2026 election for the mayor and one member. The state's list of
borough officials (maps.commerce.alaska.gov, Govt_Related/Govt_Elected_Officials,
layers 2 and 7) was read on 2026-11-28 and is not used: its newest record is
dated before the October 2026 elections. The Alaska Municipal League is an
association of the municipalities and was used only to find the Denali and
Yakutat website addresses.

THE OCTOBER 2026 ELECTIONS. Most boroughs elect in October and some pages had
not caught up by 28 November 2026. A seat names nobody, with the reason on the
card, where the borough's own page or results show that its term ended at the
October or November 2026 election and the page has not been brought up to date
since: the Aleutians East, Kenai Peninsula and North Slope mayors, Yakutat's
mayor and three members, Denali's Seats A and E, Lake and Peninsula's Seats A
and D, and five North Slope seats. A page that prints no terms is taken as it
stands on the read date. Kodiak Island's page shows one vacant seat.

THREE SITES WERE READ BY HAND IN ADAM'S CHROME (Adam, 2026-11-25: one-off
reads of a public page that refuses automated readers): Haines, Skagway and
Yakutat answer this project's reader with HTTP 403. Each read is kept as a
dated excerpt in ak/data/source/boroughs/, which the build proves the names
against in place of the page, and the card says the page was read by hand.
Never a weekly source.

WHAT IS NOT CARRIED. Contacts and board roles.

THE DISTRICTS of the two boroughs here whose districts elect seats, Kenai
Peninsula and Matanuska-Susitna, are drawn by
ak/scripts/build_ak_assembly_districts.py, held to these seats by
`wards_file`. Anchorage's are drawn by the Anchorage Assembly District layer
(ak/scripts/build_ak_city_wards.py).

RE-READ. The weekly job (.github/workflows/watch-city-council-pages.yml)
re-reads every page with --watch; the hand-read pages are re-read by hand
monthly (ak/WATCH.md).
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "scripts"))

import city_councils as cc  # noqa: E402

BOROUGHS = {
    "02013": "Aleutians East Borough", "02060": "Bristol Bay Borough",
    "02068": "Denali Borough", "02090": "Fairbanks North Star Borough",
    "02100": "Haines Borough", "02122": "Kenai Peninsula Borough",
    "02130": "Ketchikan Gateway Borough", "02150": "Kodiak Island Borough",
    "02164": "Lake and Peninsula Borough", "02170": "Matanuska-Susitna Borough",
    "02185": "North Slope Borough", "02188": "Northwest Arctic Borough",
    "02195": "Petersburg Borough", "02220": "Sitka City and Borough",
    "02230": "Skagway Municipality", "02275": "Wrangell City and Borough",
    "02282": "Yakutat City and Borough",
}

# Seats per borough, the mayor included, as each borough's page gives them:
# read the page, then change the number deliberately.
SEATS = {
    "02013": 8, "02060": 6, "02068": 8, "02090": 10, "02100": 7, "02122": 10, "02130": 8, "02150": 8, "02164": 7, "02170": 8,
    "02185": 12, "02188": 12, "02195": 7, "02220": 7, "02230": 7, "02275": 7,
    "02282": 7,
}

# Pages read once by hand in Adam's Chrome, each kept as a dated excerpt.
EXCERPTS = {
    "https://www.hainesalaska.gov/boroughassembly/page/borough-assembly-contact-info":
        "boroughs/haines-2026-11-28.txt",
    "https://www.hainesalaska.gov/boroughassembly/page/mayor": "boroughs/haines-2026-11-28.txt",
    "https://www.skagway.org/bc-ba": "boroughs/skagway-2026-11-28.txt",
    "https://www.yakutatak.us/borough-assembly": "boroughs/yakutat-2026-11-28.txt",
}

SPEC = cc.Spec(
    tag="ak",
    label="build_ak_borough_officials",
    user_agent="districtry/1.0 (+https://districtry.com/ak/)",
    seats_file="ak-borough-assembly-seats.json",
    out_file="ak-borough-officials.json",
    wards_file="ak-assembly-districts.json",
    seats=SEATS,
    units=BOROUGHS,
    unknown_by=True,
    excerpts=EXCERPTS,
)

if __name__ == "__main__":
    cc.main(SPEC, __doc__)
