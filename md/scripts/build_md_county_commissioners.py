#!/usr/bin/env python3
"""
Build md/data/app/md-county-commissioners.json: the county council or board
of county commissioners of each of Maryland's 23 counties, written down from
each county's own page where one could be read and from the Maryland State
Archives everywhere else, and proved against them on every build.

    python3 md/scripts/build_md_county_commissioners.py            # read every page, prove every name, write
    python3 md/scripts/build_md_county_commissioners.py --check    # offline
    python3 md/scripts/build_md_county_commissioners.py --watch    # is every name still on its page?

The work is scripts/city_councils.py, the same module the City card's
councils and Nevada's, Utah's, Wyoming's, Colorado's and Alabama's county
boards use, which says what the proof is and what it cannot prove. This file
says which counties, how many seats each has, and where each county's names
come from. The seats are in md/data/source/md-county-commission-seats.json,
kept by hand. Baltimore City is no county's and is not here: the City, Town
or Village card names its mayor and council (md-city-councils.json).

WHEN THE BOARDS ELECTED ON 3 NOVEMBER 2026 TAKE OFFICE, read 2026-12-08 on
the counties' own pages where a page says: Howard's council page says new
members "take office on the first Monday in December" (7 December 2026);
Calvert's commissioners page quotes the law that its commissioners "take
office the third Tuesday of December" (15 December 2026); its card named the
board that sat until then and said so, and names the new board since a
re-read of 2026-12-16. No date was read for the other counties. Fourteen
counties' pages already named every member the 3 November 2026 races chose
on 2026-12-08; the pages of Cecil, Frederick, Harford, Howard and Queen
Anne's had caught up by 2026-12-16, so their seats cite them again.

WHERE THE NAMES COME FROM, read 2026-12-08 with the districtry token (robots
read first on every host, as scripts/robots_policy.py does):
  * Each county's own page, in 19 counties. Where a county's page still names
    someone a 3 November 2026 race replaced, the seat names the winner from
    the Maryland State Archives' results of that election instead
    (msa.maryland.gov/msa/mdmanual/36loc/<county>/elect/general/<county>2026.html,
    one page per county, robots.txt answers 404), and the county's note says
    which seats: on 2026-12-08 Cecil Districts 2 and 4; Frederick Districts
    1, 2 and 3 and one at-large seat; Harford District E; Howard Districts 1,
    2, 4 and 5; Queen Anne's District 3. All five pages named those members
    when re-read on 2026-12-16, so the seats cite the pages again. Dorchester's page names its five members twice,
    and the second list still names William V. Nichols for District 2; the
    first list names Yvonne D. Penn, whom the 2026 results name, and the
    seats follow it. Garrett's and Queen Anne's pages give no district beside
    their members, so their seats take the districts from the 2026 results.
  * Baltimore County (www.baltimorecountymd.gov/countycouncil/index.html) and
    Charles County (www.charlescountymd.gov/government/clerk-to-the-commissioners)
    answered the token with HTTP 403 on 2026-12-08. The State Archives'
    Maryland Manual lists both boards with terms that expire in 2030
    (msa.maryland.gov/msa/mdmanual/36loc/<county>/html/<county>l.html), and
    their seats cite it. The Manual prints Baltimore County's District 4
    member as "Karson B. Kamanetz"; the State Archives' 2026 results print
    "Karson B. Kamenetz", and that seat cites the results.
  * Kent County (www.kentcounty.com/commissioners/) answered the token with
    HTTP 403, and Somerset County's robots.txt (www.somersetmd.us) says
    "Disallow: /" to every client. Neither county's Manual page lists the
    board elected in 2026 (each still says the terms expire in 2026), so
    every seat in both names the winner in the State Archives' 2026 results,
    and the card says a seat filled by appointment since would not show.
    Adam's Chrome was not connected on 2026-12-08, so neither page was read
    by hand.
The Maryland State Archives asks that "proper citation and credit must be
attributed to the Maryland State Archives" (the Manual's footer); every note
that cites the Archives names them.

COUNTY EXECUTIVES. A county executive, where a county elects one (the 2026
results list the race in Anne Arundel, Baltimore, Frederick, Harford, Howard,
Montgomery, Prince George's and Wicomico), is not a member of the council and
is left out, as Utah's county mayors are. The card says the county's other
elected officers are not named.

HOW EACH SEAT IS ELECTED, never assumed from the seat's name:
  * One race for every seat on the county's 2026 ballot, in the State
    Archives' results, is a board the whole county elects: Allegany, Caroline,
    Kent, Talbot and Washington.
  * The county's own page says so: Calvert (the law it quotes: "five County
    Commissioners shall be elected by countywide vote", three living in and
    representing an election district and two at large), Cecil ("elected at
    large by the Cecil County voters"), St. Mary's ("All five members are
    elected at large"), Frederick ("five members elected by district and two
    elected at-large") and Harford ("All council members are now elected in
    district", and "The council president will still be elected
    county-wide").
  * Measured in the State Archives' 2026 results, where each candidate's
    votes are printed: a district's race that drew a fraction of the votes in
    a countywide race (sheriff, or Charles's president) is elected by the
    district's own voters (Anne Arundel, Baltimore, Charles, Frederick,
    Howard, Montgomery, Prince George's, Somerset, Wicomico, Worcester); an
    at-large race that drew about as many votes per seat as the sheriff's
    race is elected by the whole county (Montgomery, Prince George's).
  * Carroll, Dorchester, Garrett and Queen Anne's Archives pages print no
    votes, so these four were measured in the State Board of Elections'
    official results, one page per county
    (elections.maryland.gov/elections/2026/general_results/
    gen_results_2026_by_county_<n>.html, n = 7, 10, 12 and 18, read with the
    token on 2026-12-08), which print each race's votes and how many election
    day precincts counted it. Carroll's district races drew 11,322 to 15,558
    votes against 72,339 for sheriff, each in 7 to 16 of the county's 49
    precincts, and Dorchester's 1,404 to 3,061 against 12,915, in 2 to 18 of
    44: elected in district. Garrett's three district races were each counted
    in all 19 of its precincts (9,221 to 10,787 votes; sheriff 9,625) and
    Queen Anne's four district races and its at-large race in all 11 of its
    precincts (17,843 to 24,347; sheriff 19,916): elected by the whole county.
A seat its district's own voters elect says `by: "ward"`, with the district
as its `ward`, and the County Council or Commission District layer draws the
13 counties' districts (md/scripts/build_md_commission_districts.py: three
counties' own maps, and for the other ten the State Board of Elections' 2026
list of each precinct's district); --check holds every drawn district to a
seat its voters elect and every such seat to a drawn district.

SEAT NAMES. A seat the voters elect by title says so ("President" in Charles
and St. Mary's, "Council President" in Harford). A board's own choice of
president or chair is left off, since the board chooses it each year.
Boards elected all at large name every seat "Commissioner" or "Council
member".

CONTACTS LEFT OFF where a page's link contradicts what it prints (the
module's rule): Washington's Randal A. Leatherman (the address printed beside
his name and the one his link sends to differ) and Daniel N. Young (his
printed number's tel: link dials another). St. Mary's members' numbers are
the county's main line with an extension each, which is the office's.

RE-READ. Re-read 2026-12-16: Calvert's new board, and every county page
that had not caught up with the 2026 election now has. Baltimore County's
District 4 still cites the results, because the Maryland Manual still prints
Kamanetz. .github/workflows/watch-city-council-pages.yml re-reads every page
weekly.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "scripts"))

import city_councils as cc  # noqa: E402

COUNTIES = {
    "24001": "Allegany County", "24003": "Anne Arundel County", "24005": "Baltimore County",
    "24009": "Calvert County", "24011": "Caroline County", "24013": "Carroll County",
    "24015": "Cecil County", "24017": "Charles County", "24019": "Dorchester County",
    "24021": "Frederick County", "24023": "Garrett County", "24025": "Harford County",
    "24027": "Howard County", "24029": "Kent County", "24031": "Montgomery County",
    "24033": "Prince George's County", "24035": "Queen Anne's County",
    "24037": "St. Mary's County", "24039": "Somerset County", "24041": "Talbot County",
    "24043": "Washington County", "24045": "Wicomico County", "24047": "Worcester County",
}

# Seats per board as written down on 2026-12-08 (county executives left out):
# read the page or the results, then change the number deliberately.
SEATS = {g: 5 for g in COUNTIES}
SEATS.update({g: 3 for g in ("24001", "24011", "24023", "24029")})
SEATS.update({g: 7 for g in ("24003", "24021", "24025", "24045", "24047")})
SEATS.update({g: 9 for g in ("24005",)})
SEATS.update({g: 11 for g in ("24031", "24033")})

SPEC = cc.Spec(
    tag="md",
    label="build_md_county_commissioners",
    user_agent="districtry/1.0 (+https://districtry.com/md/)",
    seats_file="md-county-commission-seats.json",
    out_file="md-county-commissioners.json",
    seats=SEATS,
    units=COUNTIES,
    wards_file="md-commission-districts.json",
    # 36 e-mail addresses and 12 numbers were written down on 2026-12-08;
    # these floors are about two thirds of each.
    min_emails=24,
    min_phones=8,
)

if __name__ == "__main__":
    cc.main(SPEC, __doc__)
