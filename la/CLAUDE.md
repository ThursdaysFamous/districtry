# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

districtry Louisiana: a single-file, dependency-light web app. Click a point in Louisiana (or
search an address) and it reports every civic district containing that point and who represents
you there. It serves at **districtry.com/la/** as a folder of the consolidated districtry repo —
following the Wisconsin/Iowa shape (`docs/EXPANSION_GUIDE.md` Part 2), not the Illinois
root-scripts shape. **IT IS PUBLISHED** since Adam's word of 2026-10-21. It arrived dark on
2026-10-20 (no `metros.json` entry, `la/**` blanket-excluded from the Pages deploy) and took four
hidden changes before the publish: the app with the parish governing bodies and the 6 confirmed
parish maps (#1661), the tribal land (#1668), the town officials and school boards (#1671), and
the three census layers moved onto tile files (#1675). The go-live change narrowed that exclude to
the build inputs the siblings exclude, registered the instance and regenerated every surface that
counts the fleet. `la/WATCH.md` keeps the go-live row with its date, and
`docs/LA_EXPANSION_PLAN.md` is the record of the launch.

**The national tier** draws its shapes from a national publisher and names people from a national
roster or the Louisiana Legislature: **Parish** (`county`, 64, Census TIGERweb, the coverage ring,
and the card that names the parish's governing body), **U.S. House** (6 districts, TIGERweb geometry
joined to the public-domain unitedstates/congress-legislators roster), **Louisiana Senate** and
**Louisiana House** (39 and 105 districts, TIGERweb geometry joined to each chamber's own member
list and member pages), the TIGERweb fabric — **City, Town or Village** (`municipality`, 305),
**School District** (69) and **ZIP Code**, drawn and answered since 2026-10-21 from tile files this
site serves (`data/app/tiles/`, copied from TIGERweb by the fleet's weekly census mirror job), so
no layer sends a reader's selected point to any server — and three nearest-N layers from the USGS National Map
(**Police Station**, **Fire & EMS Station**, **Post Office**). Beside it, **Police Jury or Council
District** (`parish-district`) draws the districts of each of the 8 parishes whose current lines
are confirmed (6 from the Census's lines, and Orleans and East Baton Rouge from each parish
government's own map), and is hidden in the other 56. **City Council District** (`city-ward`,
since 2026-10-21) draws the 22 council districts of Lafayette, Bossier City, Central and Slidell,
each from the city's own map. **Voting Precinct** (`voting-precinct`, since
2026-10-21) draws all 3,569 precincts in the 64 parishes from the Legislature's statewide precinct
file. **Supreme Court District**, **Court of Appeal District** and **Judicial District**
(`la-supreme-court`, `la-court-of-appeal`, `la-district-court`, since 2026-10-21) draw the three
courts whose judges are elected by district and name every justice and judge the Secretary of
State's list names. **Tribal Government** (`tribal-government`) draws the
6 pieces of tribal land the Census draws in the state — the Chitimacha, Coushatta, Jena Band of
Choctaw and Tunica-Biloxi reservations, and the Coushatta's and Tunica-Biloxi's off-reservation trust
land — and names the councils of the three nations whose own pages name them.

**THE CONGRESSIONAL MAP IS TIGERweb LAYER 0 (THE 120TH CONGRESS) SINCE 3 JANUARY 2027.** Louisiana
redrew its congressional map in the 2026 regular session (Act 2 of 2026), the November 2026
election used it, and the six members elected from it took office at noon that day. Until then
the app drew layer 4, the map of Act 2 of the 2024 First Extraordinary Session, which the members
then sitting were elected from in 2024; all 6 districts differ between the two. Measured
2026-10-20 against the legislature's own shapefile of that 2024 plan: layer 4 matched every
district at IoU 0.99999 or better, while layer 0 keeps only 76.66% of the plan's area in the
same-numbered district. The Census Bureau's block file for the 120th Congress gives all 92,180 of
Louisiana's populated 2020 blocks the district the shipped file gives (measured 2026-11-16 by
`scripts/check_congress_block_file.py`). The builder refuses a build on or after 3 January 2029,
when the members elected in November 2028 take office, and refuses if layer 0 stops being the
120th's map; the monthly source check warns from 1 December 2028; `la/WATCH.md` has the day's
steps.

**THE TWO CHAMBERS ARE THE 2022 PLANS, AND ONE 2026 LAW IS NOT IN THEM YET.** TIGERweb's 2026
legislative layers carry the House and Senate plans of the 2022 First Extraordinary Session, which
the sitting members were elected from in 2023. Act 955 of 2026 (SB25) moves precincts between
Senate Districts 33, 34 and 35 in Lincoln, Morehouse, Ouachita, Rapides and Winn parishes, and its
Section 4 keeps every sitting senator's term, so the 2027 election is the first held on the new
lines. The Senate layer's "not defined" feature (GEOID 22ZZZ, the open water of Lake Pontchartrain)
is left out, so a point on the lake answers no Senate district, as the Census's own map does.

**THE LEGISLATORS COME FROM EACH CHAMBER'S OWN PAGES.** The House publishes one card per seat at
`house.louisiana.gov/H_Reps/H_Reps_FullInfo` and the Senate at `senate.la.gov/Senators_FullInfo`;
each card prints the name surname first, the district, the party, the district office's address and
telephone and the member's e-mail address. On 2026-10-20 the House held 103 members and two seats
printed vacant (77 and 92), and the Senate 38 members and one (14). **THE NAME IS THE MEMBER PAGE'S,
NOT THE LIST'S**, because the list drops part of some names when it turns them round ("Morris, John
C. "Jay"" against "John C. "Jay" Morris III"), so every member's page is read and must agree with the
list about the district and the surname. A vacant seat's card still prints the office of the member
who left, and that office does not ship. The pages also name a legislative assistant and a fax
number, which are never read.

**THE PARISH'S GOVERNING BODY COMES FROM THE SECRETARY OF STATE'S LIST OF ELECTED OFFICIALS.** Every
parish elects its governing body by district: 38 police juries, 25 councils (each beside an elected
parish president, mayor-president or mayor) and Caddo's commission. Seven councils also elect some
members at large. The Secretary of State's voter portal (`voterportal.sos.la.gov`) lists every
elected official by office and exports each office as a CSV; three are read, and on 2026-10-20 they
named 573 members (559 by district, 14 at large) and 25 executives across all 64 parishes. **THE
ROWS ALSO PRINT A MAILING ADDRESS, THE OFFICIAL'S RACE AND GENDER**: the race and gender are never
read, and an address ships only as a body's office, where at least three of its members print the
same one (13 parishes), because three people do not share a home — and never when an official
outside the body prints the same street line, which is how Tensas's police jurors came to print
Rapides's street address and why neither parish carries one, and why Ascension Parish's council
carries no office: ten of its members print the post office box that all five members of the City
of Gonzales's council print too. A telephone printed for one official alone
ships on that official's row (the fleet rule of 2026-10-17); one printed for three or more members
is the body's office telephone (St. Landry); one printed for two is carried nowhere. **A police
jury elects its own president, and the list does not say who**, so no card names one. Where a
parish's numbered or lettered districts skip one (Avoyelles's District 4 and LaSalle's District 5
that day), the card says the list names no one for that seat rather than calling it vacant, which
the list does not say. **`www.sos.la.gov` AND `electionstatistics.sos.la.gov` REFUSE EVERY CLIENT**
by a `User-agent: *` / `Disallow: /` robots.txt, and neither is ever read; the voter portal permits
every path under `/ElectedOfficials/`.

**A PARISH'S DISTRICTS ARE DRAWN ONLY WHEN TWO MEASUREMENTS AGREE, AND SIX PASS** (Adam's ruling of
2026-10-20, "Confirmed only", the rule Mississippi's supervisor districts follow;
`la/scripts/build_la_parish_districts.py`, its `--check` in CI). The Census carries the districts as
county subdivisions — every one outside Orleans is nonfunctioning (FUNCSTAT N), which is how the
Census files a governing-body district, and Orleans has a single subdivision because the New
Orleans City Council's districts are not filed with the Census at all. A parish is drawn when its
2026 lines MOVE residents from the Census's own 2020 edition (evidence that the parish sent new
lines) AND its districts hold nearly equal numbers of people on the 2020 census's own blocks,
within 10% of an equal share. Measured 2026-10-20: 52 of the 63 parishes outside Orleans carry
lines that move nobody, and all 52 are more than 10% apart; of the 11 that moved, six pass —
Assumption, Caddo, Lafourche, St. Charles, Tangipahoa and Terrebonne, at 6.03% to 9.16% — and
**three come close and are NOT drawn**: St. Tammany (10.48%), Ascension (11.26%) and St. James
(11.86%), with Vermilion (20.71%) and LaSalle (88.84%) further off. The near three are a question
for each parish's own map, never a reason to lower the ceiling for every parish. `--survey`
re-takes both measurements for every parish and marks one that newly passes, which a person adds
to `CENSUS_PARISHES` after looking. The name on a drawn district comes from the Secretary of State's
list and the line from the Census, joined by the district's number or letter, and the build refuses
unless the list has a seat for exactly the districts the Census draws. **THE LAYER'S COVERAGE TEST
READS A LIST, NOT THE LAYER'S FILE** (`la-parish-district-parishes.json`, under 1 KB), because it
runs on a reader's first selection even with the layer off.

**TWO PARISHES ARE DRAWN FROM THEIR OWN MAPS INSTEAD** (`OWN_MAP_PARISHES` in the same builder,
2026-10-21). In Orleans the Census files no council districts at all, and East Baton Rouge's 2026
Census lines are older than the 2020 census, so each is drawn from its government's own map layer:
New Orleans's City Council Districts, whose own description says "effective January 12, 2026" and
"based upon the 2020 decennial United States Census", and the City-Parish's Council District, whose
twelve districts each hold within 51 people of the figures it published for Plan 4B, the plan the
Metropolitan Council adopted on August 10, 2022. Only the district field is asked for (both layers
also carry the members' names), each district is cut at the parish line on the Census Bureau's map
so this layer and the Parish card agree about which parish a point is in, and each district's 2020
people are pinned, so a line that moves stops the build. The ground in no district is water and
riverbank (395.95 km² in Orleans, 7.93 km² in East Baton Rouge) and no 2020 resident lived on it.
The monthly source check re-reads both maps (`la/scripts/validate_sources.py`, check 6). In these
two parishes this layer is also the city's council: the Secretary of State's list names New Orleans's
and Baton Rouge's councils as the parishes', so the City, Town or Village card has no record for
either and the Parish card names them.

**FOUR CITIES' COUNCIL DISTRICTS ARE DRAWN, EACH FROM THE CITY'S OWN MAP** (`la-city-wards.json`,
`la/scripts/build_la_city_wards.py`, its `--check` in CI). All 13 of Louisiana's cities of 25,000
people or more elect council members by district. Lafayette, Bossier City, Central and Slidell are
drawn: each city's own pages name the layer as its current districts, and each layer is lines drawn
on the 2020 census, which is MEASURED rather than taken from a date — counted on both censuses'
blocks, the four are 6.5% to 10.7% apart on the 2020 census and 16.2% to 26.1% on the 2010 census,
because people move in the ten years between. The lines between districts are the city's own, never
redrawn, and the outer edge is the Census Bureau's map of the city, which the City card reads, so
the two cards never put a point in different cities. Every district's 2020 people are pinned, and a
city's own population figures are held to them where it publishes them, two differences recorded
with their reasons (`OWN_POPULATION`: one Bossier City block of 600 people, outside the city on the
2020 census's map and inside it on today's, and 29 people Central's own figures place in another
district). New Orleans,
Baton Rouge and Houma are their parish's council and are drawn by the layer above. The other six
are not drawn, each for a reason recorded in `NOT_DRAWN`: Monroe's only layer predates the
council's 2022 ordinance, Kenner's balances on the 2010 census and not the 2020 census, which plan
is in force in Alexandria is not established, New Iberia's only layer is its 2012 plan, Lake
Charles publishes its plan as a PDF only, and Shreveport's one layer may not be copied without a
written agreement with the regional GIS that publishes it (Adam's decision whether to ask;
`la/WATCH.md`). The card names every district at a point, because three cities' maps draw
neighbouring districts over each other in a few slivers, and names the member from the City card's
roster by the city and the seat. The monthly source check re-reads all four layers
(`la/scripts/validate_sources.py`, check 7).

**THE PRECINCTS ARE A FILE THE LEGISLATURE POSTS, EDITION BY EDITION, NOT A MAP SERVICE**
(`la-precincts.json`, `la/scripts/build_la_precincts.py`, its `--check` in CI). The redistricting
office lists its precinct shapefiles at `redist.legis.la.gov/default_ShapeFiles2020`; the newest on
2026-10-21 is "2026 Precinct Shapefiles (01-27-2026)", one zip of every precinct, whose 2020
population column sums to the state's 2020 count. The shared builder
(`scripts/statewide_precincts.py`) reads it through its `ShapefileZip` fetcher, which stops when the
page lists a newer edition than the one named. The file also has five records named "Voting
Districts Not Defined" (code ZZZZZZ), one per Lake Pontchartrain parish, with no population; they
are left out, so those five parishes each carry a lower cover floor of their own, set five points
under what the build measured. Drawn at 12 m, the smallest of the fleet's three intervals that keeps
the file at or under 2.5 MB gzipped (2.31 MB). The card says a precinct elects no one, names the
edition and links the Secretary of State's voter portal for the polling place.

**THE THREE COURTS ELECTED BY DISTRICT ARE DRAWN FROM THE LAWS THAT SET THEM, AND NAMED FROM THE
SECRETARY OF STATE'S LIST** (`la/scripts/build_la_court_districts.py` and
`la/scripts/build_la_judges.py`, both `--check` in CI). The Supreme Court's seven districts are
Act 7 of 2024 (La. R.S. 13:101.2), drawn from the Legislature's own shapefile on its page for the
act, held to the SHA-256 it was read with, and simplified with Douglas-Peucker at 5 m under an 8 m
ceiling. They follow precincts, so twelve parishes are split between two or three districts, and
the card tells a reader near a line to ask the parish's registrar of voters. The courts of appeal
(La. R.S. 13:312, 15 districts drawn as 16 features, because the Mississippi River divides St. John
the Baptist Parish between the Fifth Circuit's second and third districts) and the judicial
districts (13:477, numbered 1 to 40 and 42, and Orleans Parish, whose civil and criminal district
courts are its own) are whole parishes, dissolved from the shipped parish file by
`scripts/whole_county_courts.py`; both laws' text is kept in `la/data/source/courts/`, whose README
says how it is read again. The judges come from three offices of the Secretary of State's list
(150_1, 155_1 and 210_1), read in the weekly parish run from the exports the parish builder saves
and through that builder's own readers, so the contact rules are the parish cards': a telephone
printed for one official alone ships on that official's row, and an address only as a court's
office, where at least three of its judges print it and no official outside the court does. **THE
LIST PRINTS EVERY JUSTICE AS ASSOCIATE JUSTICE**, so no card names the Chief Justice, and **La.
R.S. 13:101.3 keeps a sitting justice in the same-numbered district until the term ends**, so the
Supreme Court card says a sitting justice may have been elected inside different lines. **THE
ELECTION SECTIONS ARE NOT DRAWN** (gap `la-court-election-sections`): each judge's seat names the
section, and the court of appeal card says which section a point is in only where 13:312 puts the
point's whole parish in one section. Every card says how many judges the list names, never how
many seats a court has. The Third Circuit's own site answered this project's client with a
Cloudflare challenge on 2026-10-21, so its cards link the list instead.

**THE SOIL AND WATER CONSERVATION DISTRICTS ARE ON THE PARISH CARD, LISTED AND NOT DRAWN, AND THE
CARD NAMES NO SUPERVISOR** (`la-conservation-districts.json`,
`la/scripts/build_la_conservation_districts.py`, `--check` in CI). Louisiana's 44 districts are
governmental subdivisions of the state (La. R.S. 3:1208), each governed by five supervisors, three
elected and two appointed by the Soil and Water Conservation Commission (3:1205 to 3:1207). The
Department of Agriculture and Forestry publishes one PDF of them: page 1 a map of the 44, page 2 a
list of their 50 offices, each with its town, telephone and extension. **THE MAP IS A VECTOR
DRAWING, AND ITS OBJECTS ARE WHAT IS READ, NEVER ITS PIXELS**:
`la/scripts/measure_la_conservation_parishes.py` reads each filled path by its own fill rule, fits
the shipped parishes to the map's grey parish strokes, and says which districts cover each parish;
its answer is copied into the builder's `PARISHES` by hand, and the builder stops when the drawing
changes (`MAP_FINGERPRINT`). 57 parishes lie in one district and seven in two (Ascension, Caldwell,
Iberville, Jefferson, Ouachita, Richland and St. James), and those cards list both, the one covering
more of the parish first, because no line traced from a PDF is drawn. **IN JEFFERSON THE PICTURE
AND THE OBJECTS DISAGREE**: the map strokes the coast 6 pt wide over Grand Isle, which is narrower
than that on the page, so the printed map shows the island black while its fill is the
Lafourche-Terrebonne district's, which the card says. Neither the Department's list nor the
Secretary of State's names a supervisor, so the card names none (gap
`la-conservation-district-supervisors`; the Department was asked on 2026-10-21). The card's two
fixed sentences, how the board is chosen and why it names no one, are held by the builder's
`--check` to its own copy, and `la/scripts/validate_sources.py` (check 8) warns monthly when the
Department's page links a different file or the PDF changes.

**ONE SCHOOL LAYER, LABELLED WITHOUT A QUALIFIER.** TIGER's unified tiling holds 69 districts for
Louisiana and its elementary and secondary tilings hold none — so the layer is "School District",
and its id stays `school-district-unified` because a layer id is a public address. **ITS CARD NAMES
EVERY MEMBER OF THE BOARD AND SAYS IT CANNOT TELL WHICH ONE IS YOURS** (`la-school-board-members.json`,
`la/scripts/build_la_local_officials.py`, its `--check` in CI). The Secretary of State's list names
each board's members by seat under its School Board Member office, 639 on 2026-10-20, and the builder
refuses unless every one of the 69 districts has a board and every row a district: the 64 parish
systems and the five city and community systems, which the list writes into the seat ("District 1,
City of Monroe", "Dist. 3, Central Comm."; `CITY_SYSTEMS`). 637 members hold a district or ward seat
and Iberville's and West Baton Rouge's boards each elect one member at large besides, and the Census
draws no school board election district, so the card says the member elected from this point's
district represents it and that the map does not draw the board's districts (gap
`la-school-board-district-lines`). **610 OF THE 639 TERMS END ON 31 DECEMBER 2026**, and
`la/WATCH.md` says when to look.

**MOST OF LOUISIANA IS OUTSIDE ANY CITY, TOWN OR VILLAGE.** Incorporated places hold 4,826 of the
state's 111,943 km² of land (4.3%), so the municipality card's empty state says the parish is the
general-purpose local government there. Baton Rouge and Lafayette are recorded by the Census as
partly consolidated with their parish governments (FUNCSTAT B), and Houma as a place with no
government of its own operating (FUNCSTAT N); the card says each in the Census's own terms and
claims nothing about the form of government.

**THE TOWN CARD NAMES THE MAYOR, THE COUNCIL AND THE CHIEF OF POLICE FROM THE SAME LIST, IN ITS OWN
WORDS** (`la-municipal-officials.json`, built by `la/scripts/build_la_local_officials.py` in the same
weekly run as the parish file). Four offices are read — Mayor, Alderman / City Council Member,
Alderman / City Council at Large and Chief of Police / Marshal — and on 2026-10-20 they named 298
mayors, 1,308 members and 191 chiefs of police, marshals and one city prosecutor in 302
municipalities. Each municipality is joined to exactly one Census place by its name, letters only,
and the build stops when one matches none or two. The three places with no record are New Orleans
and Baton Rouge, whose governments are their parishes' and are on the Parish card, and Houma. **THE
LIST'S STYLE IS NOT ALWAYS THE CENSUS'S**: eight places the Census calls a village or a town the
list calls something else, and the card says what the list calls the place where they differ. **THE
MEMBERS' WORD IS THE LIST'S**: aldermen in 197 towns, council members in 102, selectmen in Homer and
Plaquemine and trustees in Jackson. **A MEMBER WITH NO SEAT IS NEVER CALLED ELECTED AT LARGE**: 202
towns' rows name no seat for any member and nothing in them says how the members are elected, so the
card says the list names them without a ward or district. 99 towns name a seat for each member and 47
elect some members at large, and the Census draws no municipal ward or council district, so where
the seats are all wards or all districts the card says the member elected from this point's ward or
district represents it and that the map does not draw them (in Lafayette, Bossier City, Central and
Slidell, that the City Council District layer draws them and names the member), and otherwise that the list names a seat
but not the ground it covers (gap `la-municipal-ward-lines`). A numbered or lettered run of seats that
skips one names the skipped seat (Bernice's District 3), as on the Parish card. Lafayette's council is
named here and its Mayor-President on the Parish card, as Lafayette Parish's executive. A telephone,
an address and the race and gender columns follow the parish rule above, with a town's mayor, council
and police as its officials: 81 towns carry an office address and 48 an office telephone. A name is
the list's first name, last name and suffix with any quoted nickname, except that a nickname with a
digit in it is left off (one, the City of Baker's mayor, on 2026-10-20), because the fleet's name
gate reads a digit in a name as a misread row; both builders ask that gate's own test.

**THE ZIP LAYER HIDES OUTSIDE LOUISIANA.** A ZCTA carries no state field, so over the line the live
service answers with a neighbouring state's ZIP (77630 at Orange, Texas and 39183 at Vicksburg,
Mississippi, measured 2026-10-20). The coverage test reads the shipped outline, and the smoke test
asserts both halves.

**THREE OF THE FOUR TRIBAL COUNCILS ARE NAMED, EACH FROM THE NATION'S OWN PAGE.** The Chitimacha's
five (chitimacha.gov, whose robots.txt asks for 10 seconds between requests, which the scraper's
pacer honours), the Jena Band of Choctaw's Tribal Chief and four council members (jenachoctaw.org)
and the Tunica-Biloxi's seven (tunicabiloxi.org) were read on 2026-10-20 by
`scripts/tribal_council_scraper.py`. The Coushatta Tribe's own site (coushatta.org) names its
chairman and says the council has five members without naming the other four, and a council is
carried only where its page names or lists as vacant all of its seats, or all but one (Adam,
2026-11-13), so that card names nobody and says why (`ROSTER_BLOCKED` in
`scripts/build_tribal_areas.py`). **THE CARD'S "(official)" LINK IS THE BUREAU OF INDIAN AFFAIRS'
LISTING, AS IN EVERY INSTANCE, EXCEPT THE TUNICA-BILOXI'S**: the Bureau lists www.tunica.org, which
answered 404 over http and a certificate for another name over https on 2026-10-20 and again on
2026-11-25, so on Adam's ruling of 2026-11-25 ("withdraw") the card links the tribe's own site,
www.tunicabiloxi.org, instead (`websiteWithdrawn` in `data/tribal-government-join.json`). For the Coushatta the Bureau lists koasatiheritage.org, which answered the scraper's client
with a Cloudflare 403 (what it shows a browser was not measured), and the tribe's government page is on
coushatta.org; that address was not measured dead, so the Coushatta card still links it. Two Tunica-Biloxi
council members are written both with and without "Sr." on their own page; the card prints the
name as the page sets it in bold and notes the form the paragraph below gives.

**There is no build step, no framework, and no server-side code.** The app — styles, engine,
and layer modules — lives inline in `index.html`. `sw.js` is the service worker;
`data/app/*.json` are runtime-fetched data files; `data/state/` carries the bootstrap state
config (`build_congress_roster.py` reads its FIPS/USPS/seat count — it ships in the repo and is
excluded from the Pages deploy). `sources.html` carries the generated per-layer provenance
matrix and `faq.html` the common questions; `congress.html` and `state-legislature.html` are
generated by `scripts/build_legislator_pages.py` with their tables from
`scripts/build_officeholder_tables.py`, and `parish-government.html` with its per-parish pages by
`scripts/build_county_pages.py`. All of them compose from the same shared engine blocks as every
other instance via `scripts/compose_app.py`.

**EACH PARISH HAS A GOVERNING BODY PAGE**, `la/parish-government/<parish>.html`, indexed from
`la/parish-government.html` and generated by `scripts/build_county_pages.py` (adapter
`la_parish_bodies`) from the same file the Parish card reads: the police jury's or council's
members as the Secretary of State's list of elected officials prints them, the parish president
or mayor-president where the parish elects one (a police jury chooses its own president, whom the
list does not name, and the page says so), the body's office only where at least three of its
officials print the same address and no other parish's officials print that street line, and the
list's page as the source. A seat the list names nobody for prints "Not named" with the reason,
that the list does not say the seat is vacant (Avoyelles's District 4 and LaSalle's District 5 on
2026-10-20), and each page says whether the map draws that parish's districts. The three state
legislative seats vacant on 2026-10-21 (Senate 14, House 77 and 92) are listed as vacant on
`state-legislature.html`.

<!-- ==== GENERATED:BEGIN metro-facts ==== -->
**Metro facts** (generated from `metro-worksheet.json` — edit the worksheet and run
`python3 scripts/generate_metro_files.py`; hand-edits here fail CI):

- Metro: Louisiana (`louisiana`) — https://districtry.com/la/
- Geocoders: address Photon (Louisiana-bounded type-ahead); unbounded Photon (whole-coverage, sibling-instance lookup); POI Nominatim (office-address pin lookup, Louisiana-bounded, serial >=1s queue)
- Ground truth: 29.95240,-90.07670 (New Orleans City Hall, 1300 Perdido Street, Orleans Parish) → county Orleans Parish; us-house 2; la-senate 5; la-house 93; voting-precinct Precinct 3-1; la-supreme-court 7; la-court-of-appeal Fourth Circuit, District 1; la-district-court Civil District Court and Criminal District Court. Negative point 28.60000,-90.50000 (open water about 50 km south of the Louisiana coast, past the state's offshore line — outside Louisiana and outside every other instance in the fleet, and inside permalink_gate so the app answers the click and every shipped layer correctly returns nothing. Measured 2026-10-20: TIGERweb's state and county layers name no state or parish here, its legislative layers no district, and its ZIP layer no ZIP code (control: New Orleans City Hall returns Louisiana, Orleans Parish and 70112). OPEN WATER BECAUSE A POINT ON A NEIGHBOUR'S LAND WOULD HAVE TO MOVE: Arkansas and Mississippi are live already, and the fleet is meant to reach every state, Texas included.).
- Layers: 17 registered (political 9, safety 2, schools 1, geography 5); `registerLayer(` floor 14. Debug namespace `window.LouisianaExplorer`.
- Scheduled workflows: `update-la-congress-roster.yml` (Mon 19:23 UTC); `update-la-legislature-roster.yml` (Tue 19:23 UTC); `update-la-parish-officials.yml` (Wed 19:23 UTC); `la-validate-sources.yml` (1st of month 20:47 UTC).
- Source registry: `la/scripts/validate_sources.py` (machine-checked monthly)
<!-- ==== GENERATED:END metro-facts ==== -->

## Running & testing

```bash
# From the REPO ROOT — one server, every instance:
python3 -m http.server 8000    # then open http://localhost:8000/la/

# Behaviour gate (real Chromium boot via Playwright) — the main test:
npm install playwright@1.56.1 && npx playwright install --with-deps chromium
BASE_URL=http://localhost:8000/la/ node la/scripts/smoke_test.mjs

# Static gate (run after any data/app regeneration or app edit):
python3 la/scripts/validate_index.py la/index.html

# Coverage-wash gate (anchors + envelopes, offline against the shipped file):
python3 la/scripts/build_metro_outline.py --check

# Parish officials and parish districts (offline: the shipped roster's shape,
# and the districts against their build record, the list's seats, the Census
# edition the card names, and the Parish layer at 4,000 points):
python3 la/scripts/build_la_parish_officials.py --check
python3 la/scripts/build_la_parish_districts.py --check

# Precincts (offline: the shipped file against its record, every parish
# covered by its own precincts, and the card's sentences):
python3 la/scripts/build_la_precincts.py --check

# Courts (offline: the two whole-parish maps against the parish lists in the
# kept laws, the Supreme Court map against its record, and the judges list's
# shape, floors and districts):
python3 la/scripts/build_la_court_districts.py --check
python3 la/scripts/build_la_judges.py --check

# Soil and water conservation districts (offline: the shipped file against
# its record of the PDF read, and the Parish card's two fixed sentences):
python3 la/scripts/build_la_conservation_districts.py --check

# Generated-region gate: per-instance facts live ONCE in la/metro-worksheet.json;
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
which vendors Leaflet into `la/scripts/vendor/leaflet/` (gitignored);
`la/scripts/smoke_test.mjs` serves it same-origin. Production reaches the CDN directly; CI runs the
same script.

## Architecture: stable core + pluggable layer modules

The metro-agnostic engine inside `index.html` is fenced with
`/* ==== ENGINE:BEGIN <name> ==== */ … ENGINE:END` markers and is **composed from the single
copy under the repo root's `engine/`** by `scripts/compose_app.py` — there is no release
channel and no per-instance copy to drift. **Never edit inside an ENGINE fence in this file** —
edit the block under `engine/` (when the change is right for every instance) and recompose.
Everything Louisiana-specific lives in the `METRO:BEGIN config` block (worksheet-generated) and
this instance's own module code, between the `chamber-factory` and `hover-explorer` fences.

A layer module is registered via `registerLayer({ id, group, label, overlay, query, render })`;
this instance's three chamber layers use the fenced factory helper `registerIlgaChamber` (the
generic chamber factory both state chambers and the U.S. House card use, which renders a
vacancy record as a vacant seat with its reason and source), and the three nearest-N layers use
`registerNearestPointLayer`. The Parish and Police Jury or Council District cards are bespoke
`registerLayer` blocks that read the same roster. Two invariants pervade the code: the
**stale-async guard** (`if (seq !== state.sequence) return;` after every await) and **per-layer
failure isolation** (a layer's failure shows a Retry inside its own card, never breaks the others).

**Honesty rules (non-negotiable):** officeholder data is never guessed — where no verifiable
roster source exists, cards link to the official body instead of inventing a name. Both chamber
cards degrade to the district number + the chamber's own member list on a roster miss, and
a vacant seat says it is vacant; a seat the Secretary of State's list leaves out is said to be left
out, never called vacant; a town member the list names with no seat is never called elected at
large; and where the map does not draw a body's wards or districts, the card names the whole body
and **says it cannot tell which member represents the point**. External strings always render through `sanitize()`/`textContent`.
Roster refreshes always land as PRs for review — never as direct commits to main.

## Data pipeline

Pre-built layers ship as same-origin `data/app/` files, all rebuilt from a live fetch by an
operator script: `metro-outline.json` (the whole-state outline for the coverage wash,
`la/scripts/build_metro_outline.py` — one INSIDE anchor per parish plus OUTSIDE anchors in
Texas, Arkansas and Mississippi), `state-counties.json` (`la/scripts/build_state_counties.py`,
Douglas-Peucker at 5 m, refused unless the 8 m fidelity ceiling passes),
`la-parish-districts.json` and `la-parish-district-parishes.json`
(`la/scripts/build_la_parish_districts.py`, the 8 confirmed parishes, one mapshaper run so a shared
line is simplified once), `la-city-wards.json` (`la/scripts/build_la_city_wards.py`, the four drawn
cities' council districts in one shared topology, Douglas-Peucker at 3 m, refused unless every
populated 2020 block keeps its district and the true line strays no more than 4 m), `la-precincts.json` (`la/scripts/build_la_precincts.py`, the
Legislature's statewide precinct file, Douglas-Peucker at 12 m, refused unless the exact count, the
6,000-point agreement gate and the per-parish cover check pass), the three court maps
`la-supreme-court-districts.json`, `la-court-of-appeal-districts.json` and
`la-district-court-districts.json` (`la/scripts/build_la_court_districts.py`, from Act 7's
shapefile and the parish lists in La. R.S. 13:312 and 13:477), and `congress-districts.json`, `la-senate-districts.json`,
`la-house-districts.json` (`la/scripts/build_legislative_boundaries.py` — statewide TIGERweb,
mapshaper-simplified with Douglas-Peucker, refused unless BOTH the 2,000-random-point agreement gate
and the 8 m fidelity ceiling pass). Rosters: `congress-roster.json`
(`la/scripts/build_congress_roster.py`, from unitedstates/congress-legislators),
`la-{senate,house}-members.json` (`la/scripts/build_la_legislature_roster.py`, from each chamber's
own pages), `la-parish-officials.json` (`la/scripts/build_la_parish_officials.py`, from the
Secretary of State's list) and `la-municipal-officials.json` and `la-school-board-members.json`
(`la/scripts/build_la_local_officials.py`, from the exports the parish builder fetched in the same
run) and `la-judges.json` (`la/scripts/build_la_judges.py`, from the same run's exports) — all
count-guarded, all refreshed weekly by CI as reviewed PRs.
`la-conservation-districts.json` (`la/scripts/build_la_conservation_districts.py`, from the
Department of Agriculture and Forestry's map and list of district offices) is rebuilt by hand when
the monthly source check warns, because a changed map reaches the builder only after a person has
read the measurement (`la/WATCH.md`).
The tribal land is `tribal-areas.json` and its names `tribal-councils.json`, both written by the
fleet's shared `scripts/build_tribal_areas.py` through the one land-to-government join every
instance uses (`data/tribal-government-join.json`); the councils are re-read weekly from each
nation's own page by `scripts/tribal_council_scraper.py` in the fleet's
`update-tribal-councils.yml`, and the land is rebuilt only when the Census redraws it.
`scripts/validate_chamber_rosters.py` holds both chamber files to one record per seat, and
`scripts/office_address_test.mjs` holds every district office to the address its map pin is
looked up by.

robots.txt is read before the first fetch through `scraper_common.require_robots_once`, with the
same client the fetches send.

## Growing this instance

A new layer or parish-level concept follows the repo's `docs/EXPANSION_GUIDE.md`. The working
order it teaches: prove the source first (a live fetch you performed), ship the boundary and its
officeholder sourcing in the same change, floor every scraped count, and record what a publisher
does NOT publish rather than guessing. When a layer ships, its row in `la/metro-worksheet.json`
(`layers[]`, with a `source` block) is what puts it on the sources page and in every gate — a
layer cannot ship without a provenance row. Extend `LAYER_SIDEBAR_RANK` and `WATCH.md` in the
same change.
