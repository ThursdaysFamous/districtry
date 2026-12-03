#!/usr/bin/env python3
"""
Build co/data/app/co-county-commissioners.json: the board of county
commissioners of each of Colorado's 62 counties outside Denver and
Broomfield, written down from each county's own page and proved against it on
every build.

    python3 co/scripts/build_co_county_commissioners.py            # read every page, prove every name, write
    python3 co/scripts/build_co_county_commissioners.py --check    # offline
    python3 co/scripts/build_co_county_commissioners.py --watch    # is every name still on its page?

The work is scripts/city_councils.py, the same module the City card's
councils and Nevada's, Utah's and Wyoming's county boards use, which says what
the proof is and what it cannot prove. This file says which counties, how many
seats each has, and which pages were read by hand. The seats are in
co/data/source/co-county-commission-seats.json, kept by hand.

DENVER AND BROOMFIELD are cities and counties at once: each has a city
council and no board of county commissioners, and the City card names both
councils. The County card says so for those two (CO_COUNTY_NOTES).

WHY THE COUNTIES' OWN PAGES. The Secretary of State's 2024 Biennial Abstract
(June 2025) lists every county's commissioners, but checked against the 29
county pages first read on 2026-11-30, 7 of its seats in 6 counties had
changed hands. Each county's own page names its sitting members, which is
also what a reader needs until January. Cheyenne County is the one exception:
no county website was found (searched 2026-12-01), so its names come from that
abstract, and its numbers stay off because the abstract prints each on the
line of a post office box.

WHERE THE NAMES COME FROM, read on 2026-11-30 and 2026-12-01 with the
districtry token: each county's page in the seats file, except 26 read once by
hand in Adam's Chrome on 2026-12-01 and kept as excerpts
(co/data/source/councils/<county>-county-2026-12-01.txt). Each excerpt's first
line says why: 20 sit on the state's county platform (<county>.colorado.gov),
which answered the districtry reader with HTTP 403 on robots.txt and on the
page; arapahoeco.gov's robots.txt says "Disallow: /" to every client;
chaffeecounty.org, www.costillacounty.gov, larimer.gov and
www.mineralcountycolorado.com answered HTTP 403; ouraycountyco.gov reset the connection on the page. Conejos's
commissioners page names nobody, so it cites the county's contacts page.
Pueblo's board page names its members by surname only, so each seat cites
that member's own page.

HOW EACH COUNTY ELECTS. Where a county's page says its commissioners are
elected at large, countywide or by the whole county's voters, the seat says
`by: "city"` (25 counties). No Colorado statute was read. Weld's page says
two of its five are elected at large and does not say how the other three
are. Every other county's seats were settled by the audit files below, except
San Juan's, which had no race in 2026 and whose seats say `by: "unknown"`: the
card says the page does not say, never "the whole county".

EL PASO, ARAPAHOE AND WELD ELECT BY DISTRICT (measured 2026-12-03). The
Secretary of State's risk-limiting audit files for the 3 November 2026 general
(tabulateCountyPlurality.csv and round1/contest.csv, kept as
co/data/source/councils/co-2026-general-commissioner-races.txt) carry every
county commissioner race with its votes. In El Paso (Districts 1 and 5),
Arapahoe (Districts 2 and 4) and Weld (District 2) each district race drew 15%
to 25% as many votes as the county's U.S. Senate race, and was on 9% to 40% of
the county's ballot cards, so each district's own voters elect its
commissioner: their district seats say `by: "ward"`, and the County
Commission District layer draws them (co/scripts/build_co_commission_districts.py,
held to these seats by `wards_file`). In every other county with a 2026 race
the commissioner race was on exactly as many ballot cards as the county's race
for sheriff (the record's last column, 1.000 in all 58), which every voter in
the county had, and drew 60% or more of the Senate race's votes (an uncontested
race draws fewer), so the whole county votes. In the 33 of those counties whose
page does not say, the seats say `by: "city"` on that measurement, and the card
says how it was measured. Only one or two seats per county were on the 2026
ballot; the others are taken to be elected the same way as the county's
measured seat, the same reading as El Paso's, Arapahoe's and Weld's.

CONTACTS LEFT OFF where a page's link contradicts what it prints (the
module's rule): Pitkin's Ted Mahon (his "Email" link sends to a staff
member), Rio Blanco's Jennifer O'Hearon (her address sits in a tel: link) and
Mineral's Ramona Weber (one link on her address has a comma for its dot).
Office lines printed beside two or more members are the office's.

RE-READ. Commissioners elected on 3 November 2026 take office in January 2027
(Phillips's page says the second Tuesday in January): read every page again
after that. .github/workflows/watch-city-council-pages.yml re-reads every
page weekly except the 26 excerpts, which co/WATCH.md re-reads by hand.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "scripts"))

import city_councils as cc  # noqa: E402

COUNTIES = {
    "08001": "Adams County", "08003": "Alamosa County", "08005": "Arapahoe County",
    "08007": "Archuleta County", "08009": "Baca County", "08011": "Bent County",
    "08013": "Boulder County", "08015": "Chaffee County", "08017": "Cheyenne County",
    "08019": "Clear Creek County", "08021": "Conejos County", "08023": "Costilla County",
    "08025": "Crowley County", "08027": "Custer County", "08029": "Delta County",
    "08033": "Dolores County", "08035": "Douglas County", "08037": "Eagle County",
    "08039": "Elbert County", "08041": "El Paso County", "08043": "Fremont County",
    "08045": "Garfield County", "08047": "Gilpin County", "08049": "Grand County",
    "08051": "Gunnison County", "08053": "Hinsdale County", "08055": "Huerfano County",
    "08057": "Jackson County", "08059": "Jefferson County", "08061": "Kiowa County",
    "08063": "Kit Carson County", "08065": "Lake County", "08067": "La Plata County",
    "08069": "Larimer County", "08071": "Las Animas County", "08073": "Lincoln County",
    "08075": "Logan County", "08077": "Mesa County", "08079": "Mineral County",
    "08081": "Moffat County", "08083": "Montezuma County", "08085": "Montrose County",
    "08087": "Morgan County", "08089": "Otero County", "08091": "Ouray County",
    "08093": "Park County", "08095": "Phillips County", "08097": "Pitkin County",
    "08099": "Prowers County", "08101": "Pueblo County", "08103": "Rio Blanco County",
    "08105": "Rio Grande County", "08107": "Routt County", "08109": "Saguache County",
    "08111": "San Juan County", "08113": "San Miguel County", "08115": "Sedgwick County",
    "08117": "Summit County", "08119": "Teller County", "08121": "Washington County",
    "08123": "Weld County", "08125": "Yuma County",
}

# Seats per board as each county's page gives them on 2026-12-01: read the
# page, then change the number deliberately.
SEATS = {g: 3 for g in COUNTIES}
SEATS.update({g: 5 for g in ("08001", "08005", "08041", "08097", "08123")})

# The pages read once by hand, each with its excerpt.
HAND_READ = {
    "arapahoe": "https://www.arapahoeco.gov/your_county/board_of_county_commissioners/index.php",
    "bent": "https://bentcounty.colorado.gov/government/commissioners",
    "chaffee": "https://chaffeecounty.org/government/county_commissioners.php",
    "conejos": "https://conejoscounty.colorado.gov/contacts",
    "costilla": "https://www.costillacounty.gov/board-commissioners",
    "crowley": "https://crowleycounty.colorado.gov/government-offices/administration",
    "dolores": "https://dolocnty.colorado.gov/commissioners",
    "gilpin": "https://gilpincounty.colorado.gov/elected-officials/board-of-county-commissioners",
    "hinsdale": "https://hinsdalecounty.colorado.gov/county-commissioners-3",
    "jackson": "https://jacksoncounty.colorado.gov/commissioners",
    "kiowa": "https://kiowacounty.colorado.gov/government/elected-officials/kiowa-county-commissioners",
    "kit-carson": "https://kitcarsoncounty.colorado.gov/kcc-commissioners/county-commissioners",
    "larimer": "https://www.larimer.gov/bocc",
    "las-animas": "https://lasanimascounty.colorado.gov/commissioners",
    "lincoln": "https://lincolncounty.colorado.gov/county-commissioners",
    "mineral": "https://www.mineralcountycolorado.com/commissioners",
    "moffat": "https://moffatcounty.colorado.gov/government/elected-officials/county-commissioners",
    "morgan": "https://morgancounty.colorado.gov/commissioners",
    "otero": "https://oterocounty.colorado.gov/commissioners",
    "ouray": "https://ouraycountyco.gov/122/Board-of-County-Commissioners",
    "phillips": "https://phillipscounty.colorado.gov/biographies",
    "rio-grande": "https://riograndecounty.colorado.gov/elected-officials/commissioners",
    "saguache": "https://saguachecounty.colorado.gov/commissioners",
    "san-juan": "https://sanjuancounty.colorado.gov/county-government",
    "sedgwick": "https://sedgwickcounty.colorado.gov/elected-officials/commissioners",
    "washington": "https://washingtoncounty.colorado.gov/washington-county-commissioners",
}

SPEC = cc.Spec(
    tag="co",
    label="build_co_county_commissioners",
    user_agent="districtry/1.0 (+https://districtry.com/co/)",
    seats_file="co-county-commission-seats.json",
    out_file="co-county-commissioners.json",
    wards_file="co-commission-districts.json",
    seats=SEATS,
    units=COUNTIES,
    unknown_by=True,
    # 91 e-mail addresses and 72 numbers were written down on 2026-12-01;
    # these floors are about two thirds of each.
    min_emails=60,
    min_phones=48,
    excerpts={url: "councils/%s-county-2026-12-01.txt" % k for k, url in HAND_READ.items()},
)

if __name__ == "__main__":
    cc.main(SPEC, __doc__)
