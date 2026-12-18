#!/usr/bin/env python3
"""
Build al/data/app/al-county-commissioners.json: the county commission of each
of Alabama's 67 counties, written down from each county's own page where one
could be read and from the Secretary of State's precinct results everywhere
else, and proved against them on every build.

    python3 al/scripts/build_al_county_commissioners.py            # read every page, prove every name, write
    python3 al/scripts/build_al_county_commissioners.py --check    # offline
    python3 al/scripts/build_al_county_commissioners.py --watch    # is every name still on its page?

The work is scripts/city_councils.py, the same module the City card's
councils and Nevada's, Utah's, Wyoming's and Colorado's county boards use,
which says what the proof is and what it cannot prove. This file says which
counties, how many seats each has, and which pages are kept as excerpts. The
seats are in al/data/source/al-county-commission-seats.json, kept by hand.

WHEN ALABAMA'S COMMISSIONERS TAKE OFFICE. A commissioner's term begins at
12:00 a.m. on the second Wednesday after the general election (the
Legislative Services Agency's Handbook for Alabama County Commissioners, 14th
edition, citing Ala. Code 11-3-1(d); the statute itself was not read). The
winners of 3 November 2026 took office on 11 November 2026, so the card never
says that new commissioners take office in January, as Colorado's does.

WHERE THE NAMES COME FROM (Adam's choice of 2026-12-01, "County sites, checked
by results"):
  * Each county's own page, read on 2026-12-01 with the districtry token, in
    38 counties (Macon's from its four district pages, Butler's from its
    commissioner bios page); four more (Jefferson, Madison, Montgomery, Perry)
    answered the token with HTTP 403 and were read once by hand in Adam's
    Chrome the same day (excerpts in
    al/data/source/councils/<county>-county-2026-12-01.txt, each first line
    saying why).
  * Where a county's page still names someone a 3 November 2026 race
    replaced, the seat names the winner from the Secretary of State's 2026
    precinct results instead, and the county's note says which seats (nine
    seats in Geneva, Houston, Macon, Marengo, Morgan, Perry and St. Clair).
    Greene's commission directory (greenecountycommission.com/directory/)
    still names the commission elected in 2022, and all five of its seats
    were on the 2026 ballot, so every Greene seat cites the results.
  * In 24 counties no page of the county's own that names its commissioners
    could be read, so every seat names the winner of its last general
    election in the Secretary of State's precinct results (2022, 2024 or
    2026), and the card says that a seat filled by appointment since would
    not show. Measured 2026-12-01:
      - No county website found by a web search: Barbour, Choctaw, Cleburne,
        Coosa, Crenshaw, Lowndes, Marion, Pickens, Sumter, Washington, Wilcox
        and Winston.
      - The address the state's ATLAS county pages (atlasalabama.gov) give,
        or the one a search found, is not the county's: Bullock (the city of
        Union Springs's site), Clay and Monroe (chambers of commerce, found
        by search), Conecuh (a chamber of commerce; conecuhcounty.us/commissioners
        answered 404 and Adam's Chrome showed its Wix site disconnected),
        Dallas and Lawrence (chambers of commerce), Russell (rcala.com, now
        a casino advertising site: never fetch it again).
      - Refused or failed: Escambia (www.co.escambia.al.us, HTTP 403 to the
        token; an error page in Adam's Chrome), Fayette
        (www.fayettecountyal.com does not resolve), Lamar
        (www.lamarcountyal.gov, no page to the token and an error page in
        Adam's Chrome), Lauderdale (lauderdalecountyonline.com, HTTP 403 on
        robots.txt and the page; in Adam's Chrome a Cloudflare check that
        did not clear, so it was stopped, not worked around) and Walker
        (www.walkercounty.com, HTTP 403 to the token; a parked domain in
        Adam's Chrome).
    Gap al-county-commission-sites records them.

THE RESULTS EXCERPTS. The Secretary of State publishes each general's results
as a zip of one spreadsheet per county
(www.sos.alabama.gov/alabama-votes/voter/election-data; robots.txt allows
it). They were downloaded once on 2026-12-01 with the districtry token, and
every county commission and probate judge contest in them was extracted into
al/data/source/councils/al-results-<year>-general.txt: one line per contest
with each candidate's votes, the votes in the county's Governor or President
race, and how many precincts each carried votes on. Keeping the lines rather
than the zips needs no spreadsheet reader in CI and no weekly download of
files that do not change.

HOW EACH SEAT IS ELECTED was measured, never read from a page: a contest that
carried votes on every precinct of the county, with about as many votes as
the county's top race, is elected by the whole county; one that carried votes
on only some precincts, by its district's voters. (Winston's 2026 District 2
race carried votes on 19 of 20 precincts and drew as many votes as District
1's race on all 20, so it is counted countywide.) Districts elected by the
whole county: Baldwin, Bullock, Cherokee, Covington, Cullman, Franklin,
Jackson, Morgan, St. Clair and Winston; Chilton elects all seven in one race.
Madison's page says the same as the measurement and is cited for it.

PROBATE JUDGES WHO CHAIR. The Handbook (p. 77, note) says the probate judge
chairs the commission in Cherokee, Choctaw, Cleburne, Dallas, Fayette,
Franklin, Geneva, Hale, Henry, Lamar, Lee, Monroe and Tuscaloosa. Each was
elected in November 2024 countywide (the 2024 results).

APPOINTEES. Maine's county commissions showed 4 of 60 seats held by someone
other than the election winner. A web search of the Governor's appointment
notices (governor.alabama.gov, read with the token 2026-12-01) found five
county commission appointments since June 2025, all in counties whose own
pages already name the appointee: Franklin District 1 (Grayson Murray, June
2025, since replaced by the 2026 winner), Marshall's chairman twice (David
Reed, then John Young, August 2025), Limestone District 1 (David E. Ruf,
January 2026) and Madison's chairman (Ronald "Rex" Vaughn II, March 2026,
after Mac McCutcheon, the 2024 winner, retired). The results-only counties
carry that risk, and their cards say so.

BUTLER'S commission page prints each member as "Joey Peavy-District 1", which
the proof reads as one word; its seats cite the commissioner bios page the
commission page links to, which names each member apart.

EACH SEAT WAS CHECKED against its last race in the results on 2026-12-01
(the winner's surname and how the seat is elected). Three differ, each
explained: Madison's chairman (appointed, above), Etowah's District 6 (on the
3 November 2026 ballot with only write-ins, and no winner named; the
county's page still names Craig Inzer, Jr., and the card says so) and Pike's
District 1 (write-ins only in 2024; the county's page names Lawanda Green
Bell).

CONTACTS LEFT OFF where a page's link contradicts what it prints (the
module's rule): Clarke's Barry Chancey ("mailto:mailto:"), Hale's Charles
Patrick, Macon's Jan Fountain (address and link disagree), Henry's Ashley
Clements and Randy Ketchum (each printed number's tel: link dials another),
Tuscaloosa's chairman (likewise), Limestone's David Ruf (an address printed
with a space in it) and Johnny Turner (his link sends to another address),
Butler's Rebecca Butts (a space in the address) and Allin Whittle (his link
sends to another address). Macon's
district1@ mailbox is the district's, not Miles Robinson's own. Numbers
printed without a label on a member's address lines (Autauga, Chilton) go
with the address and stay off; Marshall's shop numbers are left off.

RE-READ. .github/workflows/watch-city-council-pages.yml re-reads every page
weekly except the excerpts, which al/WATCH.md re-reads by hand.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "scripts"))

import city_councils as cc  # noqa: E402

COUNTIES = {
    "01001": "Autauga County", "01003": "Baldwin County", "01005": "Barbour County",
    "01007": "Bibb County", "01009": "Blount County", "01011": "Bullock County",
    "01013": "Butler County", "01015": "Calhoun County", "01017": "Chambers County",
    "01019": "Cherokee County", "01021": "Chilton County", "01023": "Choctaw County",
    "01025": "Clarke County", "01027": "Clay County", "01029": "Cleburne County",
    "01031": "Coffee County", "01033": "Colbert County", "01035": "Conecuh County",
    "01037": "Coosa County", "01039": "Covington County", "01041": "Crenshaw County",
    "01043": "Cullman County", "01045": "Dale County", "01047": "Dallas County",
    "01049": "DeKalb County", "01051": "Elmore County", "01053": "Escambia County",
    "01055": "Etowah County", "01057": "Fayette County", "01059": "Franklin County",
    "01061": "Geneva County", "01063": "Greene County", "01065": "Hale County",
    "01067": "Henry County", "01069": "Houston County", "01071": "Jackson County",
    "01073": "Jefferson County", "01075": "Lamar County", "01077": "Lauderdale County",
    "01079": "Lawrence County", "01081": "Lee County", "01083": "Limestone County",
    "01085": "Lowndes County", "01087": "Macon County", "01089": "Madison County",
    "01091": "Marengo County", "01093": "Marion County", "01095": "Marshall County",
    "01097": "Mobile County", "01099": "Monroe County", "01101": "Montgomery County",
    "01103": "Morgan County", "01105": "Perry County", "01107": "Pickens County",
    "01109": "Pike County", "01111": "Randolph County", "01113": "Russell County",
    "01115": "St. Clair County", "01117": "Shelby County", "01119": "Sumter County",
    "01121": "Talladega County", "01123": "Tallapoosa County", "01125": "Tuscaloosa County",
    "01127": "Walker County", "01129": "Washington County", "01131": "Wilcox County",
    "01133": "Winston County",
}

# Seats per commission as written down on 2026-12-01: read the page or the
# results, then change the number deliberately.
SEATS = {g: 5 for g in COUNTIES}
SEATS.update({g: 3 for g in ("01097", "01133")})
SEATS.update({g: 4 for g in ("01003",)})
SEATS.update({g: 6 for g in ("01017", "01033", "01055", "01067", "01081", "01109", "01131",
                             "01119")})
SEATS.update({g: 7 for g in ("01005", "01021", "01031", "01057", "01089", "01113")})
SEATS.update({g: 9 for g in ("01117",)})

# The pages read once by hand, each with its excerpt.
HAND_READ = {
    "jefferson": "https://www.jccal.org/27/Government",
    "madison": "https://www.madisoncountyal.gov/government/about-madison-county",
    "montgomery": "https://www.montgomerycountyal.gov/government/county-commission",
    "perry": "https://www.perrycountyal.gov/county-commission/county-commission",
}
# The Secretary of State's precinct results, each kept as the lines that matter.
RESULTS = {
    "2022": "https://www.sos.alabama.gov/sites/default/files/election-data/2022-11/2022%20General%20Precinct%20Level%20Results.zip",
    "2024": "https://www.sos.alabama.gov/sites/default/files/election-data/2024-12/2024-General%20Precinct%20Level%20Results.zip",
    "2026": "https://www.sos.alabama.gov/sites/default/files/election-data/2026-11/2026GeneralElectionPrecinctResults.zip",
}
EXCERPTS = {url: "councils/%s-county-2026-12-01.txt" % k for k, url in HAND_READ.items()}
EXCERPTS.update({url: "councils/al-results-%s-general.txt" % y for y, url in RESULTS.items()})


def undrawn(drawn=None):
    """Every county with a seat its district's voters elect whose districts
    the County Commission District layer does not draw (gap
    al-commission-district-maps). `drawn` is the counties
    al/scripts/build_al_commission_districts.py reads a map for; called with
    none, they are the counties its shipped file draws."""
    if drawn is None:
        import build_al_commission_districts as districts  # noqa: PLC0415  (a cycle at import)
        drawn = districts.DRAWN
    seats = cc.load_seats(SPEC)
    return {g: "%s's commission districts are not drawn (gap al-commission-district-maps)"
            % c["name"] for g, c in seats.items()
            if any(s.get("by") == "ward" for s in c.get("seats") or []) and g not in drawn}


SPEC = cc.Spec(
    tag="al",
    label="build_al_county_commissioners",
    user_agent="districtry/1.0 (+https://districtry.com/al/)",
    seats_file="al-county-commission-seats.json",
    out_file="al-county-commissioners.json",
    wards_file="al-commission-districts.json",
    seats=SEATS,
    units=COUNTIES,
    # 65 e-mail addresses and 39 numbers were written down on 2026-12-01;
    # these floors are about two thirds of each.
    min_emails=43,
    min_phones=26,
    excerpts=EXCERPTS,
)

if __name__ == "__main__":
    SPEC.undrawn = undrawn()
    cc.main(SPEC, __doc__)
