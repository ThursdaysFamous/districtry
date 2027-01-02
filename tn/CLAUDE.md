# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

districtry Tennessee: a single-file, dependency-light web app. Click a point in Tennessee (or
search an address) and it reports every civic district containing that point and who
represents you there. It serves at **districtry.com/tn/** as a folder of the consolidated
districtry repo, following the statewide shape (`docs/EXPANSION_GUIDE.md` Part 2), not the
Illinois root-scripts shape. It ships NINETEEN layers, and **IT IS PUBLISHED** since Adam's word
of 2026-10-13. It arrived dark on 2026-10-10 (no `metros.json` entry, `tn/**` blanket-excluded
from the Pages deploy) and the go-live change narrowed that exclude to the build inputs the
siblings exclude, registered the instance and regenerated every surface that counts the fleet,
including this instance's `congress.html` and `state-legislature.html`. `tn/WATCH.md` keeps the
go-live row with its date, and `docs/TN_EXPANSION_PLAN.md` is the record of the launch. **THAT
CHANGE ALSO MOVED KENTUCKY'S NEGATIVE POINT**, which sat in Sumner County, Tennessee, to Adams
County, Ohio; it was the one fixed point in the fleet inside this instance's outline.

**The national tier, plus the Legislature's own names.** County (95, Census TIGERweb, the
coverage ring and a card that names the county), **U.S. House**
(9 districts, TIGERweb geometry joined to the public-domain unitedstates/congress-legislators
roster), **Tennessee Senate** and **Tennessee House** (33 and 99 districts, TIGERweb geometry),
the LIVE TIGERweb fabric (**Civil District**, **City or Town**, **School District (Unified)** 127,
**School District (Elementary)** 15, **School District (Secondary)** 15, **ZIP Code**) and three
nearest-N layers from the USGS National Map (**Police Station**, **Fire & EMS Station**,
**Post Office**).

**THE CONGRESSIONAL MAP IS THE 120TH SINCE 3 JANUARY 2027.** Tennessee redrew its
congressional districts in 2026, the November 2026 election used the new map (TIGERweb's
Legislative layer 0, field CD120), and the members elected from it took office that day. Until
then the app drew the old lines (layer 4, field CD119), which the members then sitting were
elected from; 7 of the 9 districts differ between the two. The Census Bureau's block file for
the 120th Congress gives 133,843 of Tennessee's 133,846 populated 2020 blocks the district the
shipped file gives (measured 2026-11-16 by `scripts/check_congress_block_file.py`). The builder
REFUSES to run on layer 0 on or after 2029-01-03, when the members elected in November 2028
take office, until a person has re-read which map that election used, so a later switch cannot
be forgotten into a wrong answer. Eight other states' maps changed on the same day; the lesson
is the fleet's.

**WHO HOLDS EACH LEGISLATIVE SEAT COMES FROM THE LEGISLATURE'S OWN MAP, NOT FROM A THIRD
PARTY.** The Legislature publishes its district map on the state's TNMap service, and every
record names the member ("Senator …", "Representative …") or says "Representative Vacant".
`tn/scripts/build_tn_legislature_roster.py` takes the names and vacancies from there, and adds
party, e-mail and the member's own page from Open States only where Open States' member for
that district has the same surname. On 2026-10-10 the two agreed on every named seat; the state
listed House 31 and House 84 as vacant, and Open States still gave House 31 to Ron Travis. The
state's word ships, as a vacancy record the card prints with its date. `capitol.tn.gov` and
`wapp.capitol.tn.gov` both answer robots.txt with `User-agent: *` / `Disallow: /`, so this
project fetches neither: the member pages are LINKED from the card and never read, and the link
checker records the host in `ROBOTS_DECLINED` rather than probing it. Open States carries no
capitol address or telephone for any Tennessee legislator (0 of 131 rows), so the cards carry
no office.

**THREE SCHOOL LAYERS, BECAUSE TENNESSEE USES ALL THREE OF TIGER'S TILINGS.** Most of the state
is in a unified district (127), but fifteen cities and special school districts run their own
elementary schools while the county system runs the high schools, so a reader there is in one
elementary (15) and one secondary (15) district at once. Each empty note points at the other
layers. The card states the grades the Census records ("Pre-kindergarten to grade 8").

**THREE CONSOLIDATED GOVERNMENTS ARE NEITHER A CITY NOR A COUNTY.** TIGERweb carries 345 places
for STATE='47': 182 cities (LSADC 25), 160 towns (LSADC 43), and three metropolitan
governments, where the city and the county are one government with one elected body:
Nashville-Davidson (TIGER names the place "Nashville-Davidson metropolitan government
(balance)", LSADC 00, FUNCSTAT F), Hartsville/Trousdale County (LSADC 00) and Lynchburg, Moore
County (LSADC MG). Both the municipality card and the county card say so. No place is FUNCSTAT I
(inactive), measured 2026-10-10.

**THE CIVIL DISTRICTS ARE DRAWN, AND THE CARD SAYS WHAT THEY ARE NOT.** All 855 county
subdivisions TIGERweb carries for STATE='47' are civil districts ("District N", LSADC 28,
FUNCSTAT N, measured 2026-10-15). The Census codes FUNCSTAT N as a legal area with no
functioning government: nobody is elected to run one. They were left out at arrival for that
reason and for a second one that still stands: their numbers look like county commission district
numbers, and nothing in the Census record says the lines are the same. Since 2026-10-15 the done
standard's level 14 (Adam, 2026-10-14) asks every state to draw its subdivision boundaries
whether or not they govern anyone, so `county-subdivision` draws them live from TIGERweb, North
Carolina's layer, and the card answers the misreading in words: it is labelled "Civil District",
titles each unit "Civil District N" rather than TIGER's bare "District N", says no one is elected
to run it, and says the number belongs to the civil district and not to a commission district,
pointing at that layer. It says nothing about constables, whom Tennessee elects from districts
each county commission sets; which counties still use the civil districts for that is not
measured. The statewide set is 28.9 MB, uncompressed, and downloads only when the layer is
switched on; a click asks TIGERweb about the point alone.

**ELECTION PRECINCTS ARE DRAWN SINCE 2026-10-15, FROM THE COMPTROLLER'S STATEWIDE LAYER.**
`voting-precinct` draws all 1,870 precincts from "Voting Precincts New", the layer behind the
Comptroller of the Treasury's Voter District Lookup; the Comptroller does the counties'
redistricting map work and each county election commission sets its precincts. It is pre-built by
`tn/scripts/build_tn_precincts.py` through the fleet module `scripts/statewide_precincts.py` at
Douglas-Peucker 8 m (9.4 MB, 2.45 MB gzipped), so a click is answered from the file and no point
leaves the browser. Three things in the layer are read around, each measured: the county is a
number written two ways ("3" and "003"); Overton County's nine precincts each appear twice with
identical geometry, dropped to one each only because the builder declares nine; and Davidson
County has eight small pieces named "Precinct Created by Split CCD & Senate Districts" rather than
a precinct, whose card says the state's map does not name their precinct rather than calling the
ground part of no precinct. "CCD" is spelled out nowhere in the service; it most likely means a
county commission district, which is inferred from the service's layer list. The card names the
precinct and its county, says a precinct elects no one, says a precinct name that includes a
polling place may not be where a reader votes now, states the 8 m, and links the Secretary of
State's voter registration lookup. The service states no licence and no description, and the
Comptroller's site does not link the layer; both are evidence for the state-publishing ask. The
quarterly re-check is in `tn/WATCH.md`.

**THE 32 JUDICIAL DISTRICTS ARE DRAWN SINCE 2026-10-16, FROM WHOLE COUNTIES, AND NAME THEIR JUDGES SINCE 2026-11-25.**
`tn-judicial-district` dissolves the county fabric this instance ships, following the District
Attorneys General Conference's "Find your District Attorney" county list, by
`tn/scripts/build_tn_judicial_districts.py` through the fleet module `scripts/whole_county_courts.py`.
The build holds that list to 31 of the 32 district pages (District 2's page leads to its district
attorney's own site, whose robots.txt answered HTTP 521, so it is declared unread) and to the
Comptroller's FY2019 judicial map, which agrees everywhere except the 21st, since split into the
21st and 32nd. The Tennessee Code itself was not read: its public copy is published by
LexisNexis, the General Assembly's site admits only named search engines and archives in
robots.txt, and the courts' site answers with a managed challenge. So which counties make up each
court district came from a prosecutors' association's site and a Comptroller map drawn for fiscal
year 2019, which is evidence for the state-publishing ask. The card says the district's voters
elect its circuit judges, chancellors and district attorney general, each for eight years, and
links the district attorney's own page. **THE JUDGES COME FROM ONE HAND READ OF THE COURTS'
DIRECTORY, CORRECTED, AND NOTHING REFRESHES THEM.** On 2026-11-25, on Adam's yes of that day, the
state courts' judge directory and their news notices were read once in his own Chrome (no check
page appeared) and kept in `tn/data/source/courts/`. The directory lags the courts' own notices:
it still listed four retired judges, the prior holders of two seats the courts had declared vacant
and a senior judge, so `tn/scripts/build_tn_trial_judges.py` takes those seven out, each citing its
notice, prints the two seats as vacant, and writes `tn-trial-judges.json`. **AN APPOINTMENT NOTICE
TAKES A NAME OUT AND NEVER PUTS ONE IN**: three 2025 appointees are missing from the directory, and
Nashville's own trial courts' page, read the same day with this project's reader, lacks two of
them too and names the people the directory has instead, because an appointee stands at the next
August election. The build requires the 20th District to equal that page. The district attorneys
are still unnamed (gap `tn-judicial-district-officers`).
It ranks second by area, under the U.S. House, because its mean area (3,409 km2) is just over a
Senate district's (3,306 km2). The annual re-check is in `tn/WATCH.md`.

**SCHOOL BOARD DISTRICTS ARE DRAWN FOR EIGHTEEN COUNTIES SINCE 2026-10-16.** Tennessee's county
boards of education are elected from districts under state law, and `school-board-district` draws
the 114 districts the Comptroller of the Treasury's Office of Local Government maps for eighteen of
them (layer 5 of its Redistricting_Address_Lookup service, the districts drawn after the 2020
Census). It is pre-built by `tn/scripts/build_tn_school_board_districts.py` through the fleet
module `scripts/published_district_layers.py`. In Shelby County the districts leave out the six
towns that run their own school districts. The map does not say how many members a district
elects, so the card says a district may elect more than one. The other 77 counties' districts are
not drawn (gap `tn-school-board-districts`), and no statewide list of board members has been read,
so the card names nobody (gap `tn-school-board-members`). The layer states no licence. The
quarterly re-check is in `tn/WATCH.md`.

**THE 28 CITIES AND TOWNS ABOVE 25,000 PEOPLE NAME THEIR MAYOR AND COUNCIL SINCE 2026-10-16, AND
NINE OF THE THIRTEEN THAT ELECT BY DISTRICT DRAW THEIR DISTRICTS.** No state office publishes who
holds Tennessee's city offices, so `tn/data/source/tn-city-council-seats.json` writes each city's
mayor and council down by hand from the city's own pages (211 seats, the names and nothing
else: Franklin's board page also prints its members' e-mail addresses, and Knoxville's its
members' e-mail addresses and telephone numbers), and
`tn/scripts/build_tn_city_councils.py`, through the fleet module `scripts/city_councils.py`,
re-reads every page it cites on each build and refuses to write unless every name is on its page.
The University of Tennessee's Municipal Technical Advisory Service publishes a page per city, and
it is not used: it gives no seat, ward or date, says it is unverified, and on 2026-10-16 disagreed
with five cities' own pages. Some names come from a second page, and the builder lists them:
Nashville's mayor and vice mayor and Clarksville's and Knoxville's mayors from their own pages,
Memphis's members each from their own page, Lebanon's council
and mayor from the city's staff directory, and Johnson City's commissioners from the city's page
about a board vote, because the board's own list is on a site whose robots.txt shuts this project
out; the last two cards say so. **NASHVILLE'S ENTRY NAMES ITS MAYOR AND VICE MAYOR ONLY**: the
Metropolitan Council's 35 district members and 5 elected countywide are already named on the
County Commission District card, because the council is Davidson County's legislative body. Which
seats a city elects by district is set by its charter or ordinances and recorded nowhere
statewide, so it was read from each city's charter or code, its own pages, or a county election
commission's results, and the builder says which for each city. Twelve cities elect every seat by
the whole city, and Spring Hill and Bristol tie seats to districts or wards and elect them by the
whole city too, so a reader votes for every seat wherever they live and nothing is drawn for any
of them. Knoxville did the same until 2025: in Knox County's official results for November 2025
each district's contest was on that district's precincts alone, so its districts elect their own
members now, and District 5's member, elected citywide in 2023, is named as that district's with
the city's sentence saying so. `city-ward` (labelled City Council District) draws the 72
districts and wards of Memphis, Clarksville, Chattanooga, Franklin, Jackson, Hendersonville,
Cleveland, Gallatin, Columbia, Mount Juliet and Morristown, each from the city's own map or, for
Chattanooga and Hendersonville, a published copy of it, pre-built by
`tn/scripts/build_tn_city_wards.py` through `scripts/city_ward_maps.py`. **MEMPHIS ELECTS BY TWO
KINDS OF DISTRICT**, seven districts and two super districts of three positions each, and its map
server publishes each kind as a layer of its own, so both are drawn, a point in Memphis lies in
one of each, and the card names the members of both while the map lights the district. The
district layer's name field names another district for six of the seven, so the builder reads
the number fields alone, and four of the city's own PDF district maps of January 2024 agree with the layers on
98.96% to 99.87% of their district pixels. Only Memphis's, Jackson's and Morristown's maps say
which plan they are; that the other six are plans drawn after the 2020 census is inferred from how
closely each balances the 2020 count, and the builder records it as an inference. Mount Juliet's districts
reach annexed land beyond the Census's outline of the city, so a point there answers its district
while the City or Town card does not yet show the city. Franklin's ward layer carries contact
fields and Mount Juliet's district field packs each commissioner's name beside the number, so the
builder asks Franklin for the ward number alone and reads Mount Juliet's number from a separate
field. **CHATTANOOGA AND HENDERSONVILLE ARE DRAWN FROM COPIES, AND WERE RECORDED UNREADABLE
UNTIL A SEARCH FOR EVERY PUBLISHED COPY FOUND THEM** (2026-10-17): Hamilton County's map server
lists Chattanooga's districts with their shapes withheld and the city's own map server's
robots.txt shuts this project out, while the city publishes a copy of the same districts on
ArcGIS Online; and Hendersonville's map server answers a request for its robots.txt with HTTP 500,
while Sumner County's property-search service carries a copy of its wards. Each copy was measured
against the 2020 census before it was drawn (Chattanooga's within 4.6% of an equal share where the
city's two 2024 copies run to 13.1%; Hendersonville's population fields summing to the city's 2020
count), the builder says what each copy cannot show, and the card says whose copy it is.
**KNOXVILLE AND LEBANON ARE NOT DRAWN**: the only copy of Knoxville's districts published as data,
from Knoxville and Knox County's mapping agency (KGIS), reserves all rights and allows no copy
without its written permission, which is the operator's to ask for or not; and Lebanon publishes
its wards only as PDF files. Their cards name the members and say why there is no map, and
`scripts/build_eam_status.py` counts Tennessee's cities as 26 of 28 answered. Murfreesboro's,
Franklin's, Bristol's, Knoxville's, Collierville's and Germantown's sites refuse this project's own
token (Cloudflare's block page at Murfreesboro, Bristol and Knoxville, Akamai's at the other three),
so those six cities' pages are read with Chrome and its client hints, and the measurement that
allows it is in the builder. The 317 smaller places name nobody
(gap `tn-municipal-officeholders`), and no state office publishes a city ward, all evidence for
the publishing ask. The quarterly re-checks are in `tn/WATCH.md`.

**THE ZIP LAYER HIDES OUTSIDE TENNESSEE.** A ZCTA carries no state field, so over the line the
live service answers with a neighbouring state's ZIP (Bowling Green, Kentucky gives 42101; a
point just over the Alabama line 35773; the Capitol 37219). The envelope the app downloads
returns 1,070 ZCTAs, 638 of them with their interior point in Tennessee (measured 2026-10-10).
The coverage test reads the shipped outline, and the smoke test asserts both halves.

**THE FLAGSHIP IS THE COUNTY COMMISSION, AND ITS DISTRICTS SHIPPED 2026-10-11; ITS MEMBERS ARE
NAMED COUNTY BY COUNTY, STARTING THE SAME DAY.** Every Tennessee county elects its legislative body from districts, the three
consolidated governments included (Nashville-Davidson's 35 are its Metropolitan Council
districts), and the Comptroller of the Treasury publishes all of them in one statewide layer.
`tn/scripts/build_tn_commission_districts.py` builds **County Commission District** from it: 859
districts in 95 counties, each county numbered 1..N. **THE COUNTY CODE ARRIVES IN TWO SPELLINGS**
("005" and "5"), which read naively is 118 counties, so the builder normalises it and refuses
unless the result is exactly the 95 counties in `state-counties.json`, and a witness then checks
that every district answers to its own county at points inside it. **A DISTRICT IS NOT A SEAT**:
many counties elect two or three members from one district, and the layer carries no seat count,
so the card never says how many people hold a district. **NO STATE OFFICE PUBLISHES THE NAMES** —
the Division of Elections' results of the 6 August 2026 election carry 219 offices and no county
race — so they come county by county from each county's own pages. Recorded as gap
`tn-county-commissioners`, beside `tn-municipal-officeholders` and `tn-school-board-members`;
the gap names every county still unnamed.

**THE NAMES ARE ONE PARSER PER COUNTY, AND A COUNTY JOINS BY HAVING ONE.**
`tn/scripts/tn_commission_parsers/` holds a module per county (its FIPS, the pages it reads, the
seats each district elects, how many sit at large, and a `parse()` over those pages);
`tn/scripts/tn_commissioner_scraper.py` discovers the package, reads robots.txt at every
redirect hop with the client that crawls, and leaves a managed challenge alone;
`tn/scripts/build_tn_commissioner_roster.py` writes `tn/data/app/tn-commissioners.json` and
refuses a county whose districts are not exactly 1..N for the district count the shipped
geometry draws, whose seats per district differ from its module, or that carries a field not on
its whitelist. The first tranche (2026-10-11) is 13 counties: 277 seats, 276 named and one vacant (Blount
District 4, Seat C, which the county's own pages list as vacant although the August results
give it a winner; neither says why, so the card says what the county says). Each of the 13 was
checked against that county's results of 6 August 2026 before it joined, and what each was
checked against is in its module's docstring. The survey of the other counties, and why Shelby
is not in the first tranche, is in `tn/WATCH.md`. **A SECOND TRANCHE OF 20 JOINED THE SAME DAY,
AND NOT ALL OF IT ON RESULTS**: 33 counties, 635 seats, 633 named, the second vacancy Anderson
District 8, whose August winner declined the seat by letter (the county's 21 September agenda).
Fourteen were checked against their own August results. Six could not be, because the results
sit behind a robots.txt refusal on a county's file host (Bedford, Tipton), say "available soon"
(Franklin), or are not published on any county host (Giles, Lincoln, Hawkins), and the state's
results site answers this project 403; those six joined on county documents dated after
1 September 2026 instead, and **two of them, Lincoln and Hawkins, carry a district pairing that
no government document read here confirms**: their September documents name who sits and not
where, and the district each sits in was compared only with a news outlet's copy of the results
or the ballot. Each module's docstring says exactly which. Five more were held back rather than
shipped on weaker evidence: Hamblen (no record readable here gives its districts), Carter (its
results and minutes are behind the same kind of robots.txt refusal and its page carries no
date), Dyer (it letters its districts A to J and the state's map numbers them 1 to 10, with
nothing published that pairs the two), Greene (its page lists District 5 as open while the
county's own September committee list seats the man elected there) and Cumberland (its site
answered every request with HTTP 429). **A THIRD TRANCHE OF 16 JOINED THE SAME DAY, OUT OF 36
TRIED**: 49 counties, 867 seats, 864 named, the third vacancy Polk District 2, which the county's
page states. Twelve were checked against their own August results (Benton, Cannon, Cheatham,
Chester, Cocke, Crockett, DeKalb, Hickman, Marion, Obion, Stewart, Unicoi — Crockett's list is its
election commission's own page, as the county government publishes none), and four on county
documents from after the election that name members by district (Claiborne's "term ends August
2030" on every member plus the outgoing body's roll call for the twelve who continue, Fentress's
21 September resolution signed by all ten by district, Polk's September commissioner list,
Scott's election commission list of officeholders by district). Twenty were held: fourteen with
nothing that confirms the page is current or which district each member sits for, and six whose
page cannot be used as it stands — four disagree with the county's own results or later documents
(Hancock, Johnson, Overton, Sequatchie), Smith leaves three districts' write-in seats unnamed
without calling them vacant, and Houston's layout separates two members from any district
heading. **A FOURTH TRANCHE OF 2 JOINED THE SAME DAY, OUT OF THE 16 NOT TRIED BEFORE**: 51 counties, 901 seats, 898 named. Sullivan is read from its ELECTION COMMISSION's list of elected officials by district, not from the county's commission page, which still lists the 2022 board: **A STALE COUNTY PAGE IS NOT THE END OF THE SEARCH**, because a county's other government hosts can carry the current list (Scott's was the precedent). Clay is read from its own page and checked against its scanned August results. Fourteen were held: Gibson (its page names a District 12 member where the results say no candidate qualified), eight whose only list is the 2022 board, Grundy and Moore (no list published), Pickett (its listed county website is the chamber of commerce's), and Morgan and Rhea (unreadable that day); Cumberland answered 429 again. **A RESULTS FILE IS EVIDENCE AND NEVER A SOURCE**: the weekly reader parses HTML, and a county whose only by-district list is its results is held rather than read from them. **A FIFTH TRANCHE OF 3 JOINED THE SAME DAY, OUT OF 18 HELD COUNTIES RE-EXAMINED**: 54 counties, 950 seats, 946 named. **A COUNTY THAT LETTERS ITS DISTRICTS IS PAIRED BY MEASUREMENT, NEVER BY ORDER**: Dyer's A to J were matched to the state's 1 to 10 through the Comptroller's own lettered precinct layer, its lettered map placed by its own coordinates, and the county's precinct results; the answer happens to be alphabetical and is written out in the module so a change has to be measured again. A module's `DISTRICT_LABELS` carries the county's own name for each district, and the card ("The county's name for it") and the county's page print it BESIDE the state's number, never in place of it, because the number is what the map, the hover name and the page anchor use. Henry's District 2 third seat is recorded vacant on the county's own count of 14, its August tie going back to the voters on 3 November; Hamblen's districts are confirmed by the county GIS office's own elected-representatives layer, with no August results published anywhere to compare. Macon now has two county pages that disagree in five districts and is held until the county says which is current. **A SIXTH PASS RE-EXAMINED SEVEN HELD COUNTIES AND NAMED NONE**, and corrected one reason: Johnson's "later document" is its election commission's list of the 2022 commission under a revision date that is the footer on every page of that site, so Johnson's page is unconfirmed rather than contradicted. **A DATE ON A PAGE IS NOT A DATE ON ITS CONTENT.** Smith's six unnamed seats are on the 3 November ballot as unexpired terms. **A SEVENTH TRANCHE OF 2 JOINED ON 2026-10-13**: 56 counties, 988 seats, 984 named. Morgan came from a retry of the four held for a server or network fault: its page answered and matches its election commission's scanned August results in all 18 seats. Trousdale came from re-reading the stale pages: its page had been rewritten for the new term, with "Beginning Term: September 1, 2026" on every new member's card and the same 20 names as the commission's 28 September agenda, and with no August results published its new members' districts rest on the page, as Claiborne's do. **A STALE PAGE IS RE-READ, NOT WRITTEN OFF**: it was rewritten two days after the survey found it stale. Cumberland's page answered too and is held because nothing can check it (its election commission, damaged by fire in March, posts no August results), Rhea still presents a certificate for another name, and Union's election commission answered its robots.txt with HTTP 500. **A SERVER ERROR IS THAT DAY'S ANSWER, NOT THE COUNTY'S**: Morgan was surveyed as failing on every path and served its page two days later. **AN EIGHTH TRANCHE OF 1 JOINED ON 2026-10-15**: 57 counties, 1,004 seats, 1,000 named. Union's election commission, which had answered HTTP 500 twice, served its site, and its election-night summary report of the August election gives exactly the sixteen members on the county's page, district by district. The same pass re-read 27 held counties: Bledsoe's page now names three new members and is still held, because no government record of its August results was found to check them against. One letter, sent 2026-10-11 on Adam's choice (Ask tn-ctas-commissioner-districts in `docs/ASK_DRAFTS.md`), asks the University of Tennessee's County Technical Assistance Service to add each commissioner's district to the directory that already lists every commissioner, which would cover every county at once. **A CHAIR NAMED ON A PAGE IS NOT RECORDED UNLESS SOMETHING SHOWS THE NEW
COMMISSION ELECTED THEM**: the chairs are chosen in September, and Cocke's and Claiborne's pages
both print one that nothing confirms for the new term. **A PARSER'S `TITLE` IS A CARD'S WORD AND NOTHING ELSE**:
three of the twenty kept a compiled pattern under that name, which the scraper would have
shipped as the seat title, so it now refuses a non-text `TITLE` or `BODY` at load. A county that cannot be read keeps its
last good record for 45 days, dated to the day it was read, and past that the weekly run
(`update-tn-commissioner-roster.yml`, Wednesday) fails, **EXCEPT A COUNTY WHOSE ROBOTS.TXT REFUSES
THIS PROJECT, WHICH IS CARRIED WITH NO LIMIT** (Adam, 2026-12-18, for Clay, refusing since
2026-10-26): the refusal is the county's standing rule, not a fault a later week clears. **A SEAT
THE COUNTY COUNTS AS FILLED WITHOUT NAMING ITS HOLDER IS `unnamed`**, printed "Not listed" and
never "Vacant" (Adam, 2026-12-18, for Henry's District 2 seat decided on 3 November 2026). **PRIVACY IS A WHITELIST, NOT A
FILTER**: county pages print home addresses, personal mobile numbers and personal e-mail beside
the official ones, so a member record can carry only a name, a seat, a role, an e-mail on the
county's own domain, telephone numbers and a link to the member's page on the county's site, and
never an address. **SINCE 2026-10-17 A MEMBER'S OWN NUMBERS SHIP**, on Adam's ruling for every
state ("if the official government source uses personal phone numbers, we publish those"): a
number the county prints beside a member is kept as printed, with the page's own label ("cell",
"home"), the first in `phone` and any others in `phonesExtra`. Until that day only Davidson's
numbers, the Council's own office lines, were kept, under a `PHONES` flag that is now retired
and that the scraper refuses if a module still sets it. A number printed for two or more members,
or equal to one of a module's `OFFICE_LINES`, stays the office's; a fax ships as the member's `fax`
on the same test (Adam, 2026-12-29), and a number whose tel: link dials something other than the
number printed stays out; a number printed without an area
code ships without one (Warren, gap `warren-commission-phone-area-code`); and the builder refuses
anything in a phone field that is not one telephone number, with a floor on how many members
carry one. Six counties print the numbers on each member's own page (Coffee, Lawrence, Maury,
Montgomery, Washington, Wilson), which the scraper reads only where the roster page links it
(`member_pages`). **NASHVILLE IS A METROPOLITAN COUNCIL, NOT A COMMISSION**, with 35
district members and 5 elected countywide, so its record carries its own body name and member
title, and its generated page is titled "Davidson County Metro Council". The per-county pages
under `tn/county-commissioner/` and their index on `tn/county-commissioner.html` are generated
by `scripts/build_county_pages.py` from the same roster.
The Comptroller's layer reports the date of its last data edit, and the monthly source check
warns when it moves past the edit the shipped file was built from (2026-09-10).

**TRIBAL GOVERNMENT SHIPPED 2026-10-15**, built by the fleet-wide tribal-government thread with
the same reader every instance uses (`scripts/build_tribal_areas.py --state "Tennessee" --tag tn`).
Measured with `scripts/tribal_areas.py` the Census draws no reservation in Tennessee and one
piece of off-reservation trust land: 0.695 km2 of the Mississippi Band of Choctaw Indians'
trust land, near Henning in Lauderdale County (4.1% of that trust land's area; the rest is in
Mississippi). The nation is seated in Choctaw, Mississippi, so the card names that seat, and
the population line says the 2020 count covers the whole trust land. The card names the Tribal
Chief and the 17-member Tribal Council from the nation's own page at
`www.choctaw.org/about-us/tribal-government/`, read weekly by `scripts/tribal_council_scraper.py`;
each member is elected from one of the nation's eight communities in Mississippi, named beside
them, and none from this land. Like every cross-state parcel in the fleet, the shipped file
carries the whole trust land, so a click on its Mississippi part answers too.

**THE CHAMBER AND COMMISSION BOUNDARIES USE DOUGLAS-PEUCKER AT `interval=20`**, inherited from
North Carolina's measurement and re-measured here: worst stray 23.2 / 21.4 / 21.5 / 21.4 m (U.S.
House, Senate, House, county commission) against the 25 m ceiling the builders gate, with
Tennessee's median source step 27.67 / 25.41 / 23.63 / 21.34 m. At `interval=30` the commission
layer strays 31.2 m and 846 of its 859 districts exceed the ceiling, so 20 is a measured choice here and not a default. The coverage outline is ONE ring, 2,288 vertices, read from
`build_metro_outline.py --check`.

**`tncourts.gov` serves this project's reader a browser challenge**, which the fleet's robots
reader recognises as challenge-fronted, so no script or weekly job reads it. Its judge directory
was read once by hand in Adam's own browser on 2026-11-25 (above); the judicial districts
themselves are drawn from other publishers.

**There is no build step, no framework, and no server-side code.** The app (styles, engine,
and layer modules) lives inline in `index.html`. `sw.js` is the service worker;
`data/app/*.json` are runtime-fetched data files; `data/state/` carries the bootstrap state
config (`build_congress_roster.py` reads its FIPS/USPS/seat count; it ships in the repo and is
excluded from the Pages deploy). `sources.html` carries the generated per-layer provenance
matrix and `faq.html` the common questions; `congress.html` and `state-legislature.html` are
generated by `scripts/build_legislator_pages.py` with their tables from
`scripts/build_officeholder_tables.py`, and `county-commissioner.html` with its per-county pages
by `scripts/build_county_pages.py`. All of them compose from the same shared engine blocks as
every other instance via `scripts/compose_app.py`.

<!-- ==== GENERATED:BEGIN metro-facts ==== -->
**Metro facts** (generated from `metro-worksheet.json` — edit the worksheet and run
`python3 scripts/generate_metro_files.py`; hand-edits here fail CI):

- Metro: Tennessee (`tennessee`) — https://districtry.com/tn/
- Geocoders: address Photon (Tennessee-bounded type-ahead); unbounded Photon (whole-coverage, sibling-instance lookup); POI Nominatim (office-address pin lookup, Tennessee-bounded, serial >=1s queue)
- Ground truth: 36.16590,-86.78440 (the State Capitol, Nashville, Davidson County) → county Davidson County; us-house 7; tn-senate 21; tn-house 51; county-commissioner 19; voting-precinct Precinct 19-4; tn-judicial-district 20. Negative point 34.90000,-86.60000 (near Hazel Green, Madison County, ALABAMA, about 11 km south of the state line — outside Tennessee, and inside permalink_gate (minLat 34.80) so the app answers the click and every shipped layer correctly returns nothing. Measured 2026-10-10: TIGERweb's state layer names Alabama at this point (control: the Capitol anchor returns Tennessee). ALABAMA'S OUTLINE HAS COVERED THIS POINT SINCE THE CHANGE THAT PUBLISHED ALABAMA (batch 3 of the state-level launch, written 2026-11-12), AND THE POINT STAYS: measured that day on a 0.05-degree grid, no ground in this app's gate lies more than 2 km from every outline in fleet-outlines.json, because all eight of Tennessee's neighbours are served. It is still outside Tennessee and outside every shipped boundary file, which is all the checks that boot on it or select it ask, and a selection the app makes itself never leaves; the click that had to stay here (Huntsville) became an Alabama routing case in the same change, as Kentucky's did once Ohio was live. ALABAMA WAS CHOSEN on 2026-10-10 because no instance served it and none was planned next: Arkansas and Mississippi, both on the next-states list then, were passed over so this point would not have to move when either went live.).
- Layers: 19 registered (political 7, safety 2, schools 4, geography 6); `registerLayer(` floor 16. Debug namespace `window.TennesseeExplorer`.
- Scheduled workflows: `update-tn-congress-roster.yml` (Mon 17:15 UTC); `update-tn-legislature-roster.yml` (Tue 17:15 UTC); `update-tn-commissioner-roster.yml` (Wed 17:15 UTC); `tn-validate-sources.yml` (1st of month 19:30 UTC).
- Source registry: `tn/scripts/validate_sources.py` (machine-checked monthly)
<!-- ==== GENERATED:END metro-facts ==== -->
## Running & testing

```bash
# From the REPO ROOT — one server, every instance:
python3 -m http.server 8000    # then open http://localhost:8000/tn/

# Behaviour gate (real Chromium boot via Playwright) — the main test:
npm install playwright@1.56.1 && npx playwright install --with-deps chromium
BASE_URL=http://localhost:8000/tn/ node tn/scripts/smoke_test.mjs

# Static gate (run after any data/app regeneration or app edit):
python3 tn/scripts/validate_index.py tn/index.html

# Coverage-wash gate (anchors + envelopes, offline against the shipped file):
python3 tn/scripts/build_metro_outline.py --check

# Generated-region gate: per-instance facts live ONCE in tn/metro-worksheet.json;
# GENERATED regions are emitted from it. NEVER hand-edit a GENERATED region:
pip install -c scripts/requirements.txt jsonschema
python3 scripts/generate_metro_files.py            # regenerate in place (all instances)
python3 scripts/generate_metro_files.py --check    # the CI drift gate

# Engine parity: the ENGINE fences are composed from the repo-root engine/ —
# edit a block THERE and recompose, never inside an instance file:
python3 scripts/compose_app.py            # splice engine/ into every instance
python3 scripts/compose_app.py --check    # the CI drift gate
```

Run the full battery through `.claude/skills/steward/SKILL.md`, never through a command list you
extract yourself — the repo root's CLAUDE.md records four different sessions getting that wrong
four different ways, one of which hung for five hours.

**Sandboxed environments (Claude Code web):** the headless browser cannot reach the Leaflet
CDN. The repo root's `.claude/settings.json` SessionStart hook runs `scripts/vendor_leaflet.sh`,
which vendors Leaflet into `tn/scripts/vendor/leaflet/` (gitignored);
`tn/scripts/smoke_test.mjs` serves it same-origin. Production reaches the CDN directly; CI runs the
same script.

## Architecture: stable core + pluggable layer modules

The metro-agnostic engine inside `index.html` is fenced with
`/* ==== ENGINE:BEGIN <name> ==== */ … ENGINE:END` markers and is **composed from the single
copy under the repo root's `engine/`** by `scripts/compose_app.py` — there is no release
channel and no per-instance copy to drift. **Never edit inside an ENGINE fence in this file** —
edit the block under `engine/` (when the change is right for every instance) and recompose.
Everything Tennessee-specific lives in the `METRO:BEGIN config` block
(worksheet-generated) and this instance's own module code, between the `chamber-factory` and
`hover-explorer` fences.

A layer module is registered via `registerLayer({ id, group, label, overlay, query, render })`;
this instance's three chamber layers use the fenced factory helper `registerIlgaChamber` (the
generic chamber factory both state chambers and the U.S. House card use), and the three
nearest-N layers use `registerNearestPointLayer`. Two invariants pervade the code: the
**stale-async guard** (`if (seq !== state.sequence) return;` after every await) and **per-layer
failure isolation** (a layer's failure shows a Retry inside its own card, never breaks the
others).

**Honesty rules (non-negotiable):** officeholder data is never guessed — where no verifiable
roster source exists, cards link to the official body instead of inventing a name. Both chamber
cards degrade to the district number + the chamber's own directory on a roster miss; the county
and school-district cards carry no roster at all and **say so on the card**, and the municipality
card names the mayor and council of the 28 cities and towns above 25,000 people and says so on the
card for every other city and town. External strings always render through `sanitize()`/`textContent`. Roster refreshes
always land as PRs for human review — never as direct commits to main.

## Data pipeline

Pre-built layers ship as same-origin `data/app/` files, all rebuilt from a live fetch by an
operator script: `metro-outline.json` (the whole-state outline for the coverage wash,
`tn/scripts/build_metro_outline.py`: one INSIDE anchor per county, each verified interior
against that county's own rings, all 95 correct, plus eight OUTSIDE anchors, one in each
neighbouring state), `state-counties.json` (`tn/scripts/build_state_counties.py`), and
`congress-districts.json`, `tn-senate-districts.json`, `tn-house-districts.json`
(`tn/scripts/build_legislative_boundaries.py`: statewide TIGERweb, congress from layer 0,
mapshaper-simplified with Douglas-Peucker, refused unless BOTH the 2,000-random-point agreement
gate and the 25 m fidelity ceiling pass). Rosters: `congress-roster.json`
(`tn/scripts/build_congress_roster.py`, from unitedstates/congress-legislators) and
`tn-{senate,house}-members.json` (`tn/scripts/build_tn_legislature_roster.py`, names and
vacancies from the Legislature's map on TNMap, party, e-mail and page from Open States `tn.csv`):
all count-guarded, all refreshed weekly by CI as reviewed PRs. The legislature builder refuses to
write when fewer than 30 Senate or 92 House seats are named, when Open States matches fewer than
90% of the named seats, when the state map answers an error, or when a district falls outside
the chamber's range or appears twice. A vacancy record cites the map query that answers for that
seat, because the service's HTML directory is switched off and a bare layer URL opens an error
page. The city councils (`tn-city-councils.json`) and their districts (`tn-city-wards.json`) are
not refreshed by a weekly job: they are re-read each quarter through each builder's `--watch`,
which says whether every name is still on its page and whether any city's map has changed
(`tn/WATCH.md`).

robots.txt is read before the first fetch through `scraper_common.require_robots_once`.
`data.openstates.org` answers its robots.txt with HTTP 403, which RFC 9309 files with a 404:
no policy, allow all. `tnmap.tn.gov` serves a 155-byte policy with no rule matching the
legislative map's path.

## Growing this instance

A new layer or county-level concept follows the repo's `docs/EXPANSION_GUIDE.md`. The working
order it teaches: prove the source first (a live fetch you performed), ship the boundary and its
officeholder sourcing in the same change, floor every scraped count, and record what a publisher
does NOT publish rather than guessing. When a layer ships, its row in `tn/metro-worksheet.json`
(`layers[]`, with a `source` block) is what puts it on the sources page and in every gate — a
layer cannot ship without a provenance row. Extend `LAYER_SIDEBAR_RANK` and `WATCH.md` in the
same change.
