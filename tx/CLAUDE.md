# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

districtry Texas: a single-file, dependency-light web app. Click a point in Texas
(or search an address) and it reports every civic district containing that point and who
represents you there. It serves at **districtry.com/tx/** as a folder of the consolidated
districtry repo, following the Missouri shape (`docs/EXPANSION_GUIDE.md` Part 2). It is the
first state of batch 2 of the state-level launch Adam asked for on 2026-11-10 (Texas, Florida,
Ohio, California, Washington), in his chosen order: built dark, with the deploy excluding
`tx/**`, and opened with the rest of its batch in one go-live change on Adam's own "merge",
which narrowed that exclude, added its `metros.json` entry and gave it a `layer-concepts.json`
column.

**The layers** draw their shapes from the Census Bureau and name people from a national roster
or each chamber's own pages: **County** (`county`, all 254, Census TIGERweb, the state outline
the coverage wash covers), **U.S. House** (38 districts, TIGERweb geometry joined to the
public-domain unitedstates/congress-legislators roster), **Texas Senate** and **Texas House**
(31 and 150 districts, TIGERweb's 2026 state legislative districts joined to each chamber's own
member list), the TIGERweb fabric drawn from mirrored tile archives — **City, Town or Village**
(`municipality`, 1,230 incorporated places, its card naming the mayor and council of the 119 of
25,000 people or more), the three **School District** tilings and **ZIP
Code** — three nearest-N layers from the USGS National Map (**Police Station**, **Fire &
EMS Station**, **Post Office**), **Tribal Government** (`tribal-government`, the Census's
tribal land, joined to the Bureau of Indian Affairs' list and to each nation's own council page)
and **City Council District** (`city-ward`, 267 districts in 45 of the 119 cities, each from a
map the city or its county publishes, joined to the City card's roster), **County Commissioner
Precinct** (`county-commissioner`, 120 precincts in 30 counties, each from the county's own map or a
city's or council of governments' map of its county, joined to the County card's commissioners) and **Voting Precinct**
(`voting-precinct`, all 9,614 precincts in 254 counties, from the Texas Legislative Council's
statewide file for the 2026 primary election, drawn from a tile archive).

**COVERAGE IS ONE TIER, THE WHOLE STATE.** Every county is answered by every layer, so
`metro-outline.json` is the state outline and the wash has no lighter band (`coverage_key` with
`outside` and `edge` only).

**THE CONGRESSIONAL MAP IS THE ONE THE SITTING MEMBERS WERE ELECTED FROM: SINCE 3 JANUARY 2027,
TIGERweb LAYER 0 (THE 120TH CONGRESS).** The Legislature drew a new map in August 2025, the
November 2026 election used it ("120th Congressional Districts"), and the members elected from
it took office that day. Until then the app drew layer 4, the 119th Congress's map, which the
members then sitting were elected from in 2024. Measured 2026-11-11: 37 of the 38 districts
differ between the two, the lowest intersection-over-union 0.0024, so they are not
interchangeable, and the State Capitol, the smoke test's point, moved from District 37 to
District 10. The Census Bureau's block file for the 120th Congress gives 449,083 of Texas's 449,085 populated 2020 blocks the district the
shipped file gives (measured 2026-11-16 by `scripts/check_congress_block_file.py`).
`tx/scripts/build_legislative_boundaries.py` refuses to build the layer on or after
3 January 2029, when the members elected in November 2028 take office, until a person has
re-read which map that election used (`tx/WATCH.md`).

**THE TX-23 SEAT IS VACANT, AND THE CARD SAYS SO FROM THE HOUSE CLERK'S OWN PAGE.** The
congress-legislators roster carries 37 Texas members; the Clerk's vacancy list
(clerk.house.gov/Members/ViewVacancies) says the 23rd District's member resigned on April 14,
2026. `tx/scripts/build_congress_roster.py` fills a missing district only with a vacancy the Clerk
lists, and refuses any other gap; the record keeps the date it was first read across weekly runs.

**THE TWO CHAMBERS ARE TIGERweb's 2026 STATE LEGISLATIVE DISTRICTS (layers 1 and 2).** Measured
2026-11-11 against the 2024 vintage (layers 5 and 6): 30 of 31 Senate districts identical and one
different by a sliver (District 12, IoU 0.99996), 145 of 150 House districts identical and five
different by slivers (the lowest District 65, IoU 0.99964), the Census Bureau's own correction
between vintages. There is no nesting rule between the chambers (150 against 31 is not a ratio),
so each map is simplified on its own, Douglas-Peucker at 5 m under an 8 m ceiling.

**THE LEGISLATORS COME FROM EACH CHAMBER'S OWN PAGES** (`senate.texas.gov`, `house.texas.gov`,
`tx/scripts/build_tx_legislature_roster.py`). The Senate's member list and each senator's page give
the name, the party and the Capitol office and telephone; four senators print a physical room
above their mailing address, and the room is the one carried. The House's member list (a JSON
block in the page) and each member's page give the name and the Capitol room and telephone; the
House prints no party and no e-mail address for anyone, so its cards name none. A seat the list
names no one for, or marks vacant, ships as vacant with that reason (measured 2026-11-11: Senate 22
and House 1 and 93). Fax lines, office hours and district offices are never read. robots.txt read
2026-11-11 for both hosts with the crawling client; neither states a Crawl-delay, and the Senate
is paced at one request a second and the House at three, because the House timed out under a
faster pace.

**MOST OF TEXAS IS IN NO CITY, TOWN OR VILLAGE.** The **City, Town or Village** layer is TIGERweb's
incorporated places (layer 4): 978 cities, 230 towns and 22 villages, about 4.5% of the state's
land. Three towns are inactive governments (FUNCSTAT I), and their card says the county governs
there. An empty card says the point is outside every incorporated place and that the county is
the local government there.

**THE SCHOOL LAYER IS THREE TILINGS, AND ONE PLACE NEEDS TWO OF THEM.** TIGER holds 1,016 unified
districts for Texas, which cover all its land but Vysehrad in Lavaca County, where Vysehrad
Independent School District runs pre-kindergarten to grade 8 (layer 2, elementary) and
Hallettsville Independent School District grades 9 to 12 (layer 1, secondary). The unified layer
answers HTTP 500 to a whole-state request, so the mirror and the app's own fallback page it 250 at
a time. No trustee is named yet (gap `tx-school-board-members`).

**THE COUNTY CARD NAMES EACH COUNTY'S JUDGE, AND THE FOUR COMMISSIONERS IN THE LARGEST COUNTIES**
(the judges since 2026-11-16, `tx/scripts/build_tx_county_officials.py`, `tx-county-officials.json`;
the commissioners since 2026-11-17, `tx/scripts/build_tx_county_commissioners.py`,
`tx-county-commissioners.json`). A Texas county is governed
by a commissioners court: the county judge, elected countywide, and four commissioners, one per
precinct. The judges come from the by-county listing in the Texas Office of Court Administration's
judicial directory (a PDF whose address changes with each revision, so the builder reads the
directory's page and follows its one link), which names the county judge in 253 of 254 counties;
Uvalde's entry has no county court row, and its card says the directory names no one. The file read
on 2026-11-16 is dated 20 May 2026, and every county judge's term ends on 31 December 2026, so from
1 January 2027 the card names the outgoing judge wherever the seat changed hands until the office
reissues the file; the card prints the file's date and says so. The address, town and telephone the
directory prints beside each judge are not kept. **NO STATE OFFICE LISTS THE 1,016 COMMISSIONERS**
(measured 2026-11-16: the Secretary of State's election results site answers with a managed
challenge, which is not worked around, and the Texas Association of Counties is an association, not
a government), so on Adam's choice of 2026-11-17 they are read from each county's own website,
largest county first. Two hundred and forty-six counties are named so far, 99.4% of Texans, and
two hundred and thirty-eight of them are read weekly: seventeen
of the twenty largest (all but Bexar, which answers with a managed challenge, and Montgomery and Bell,
whose robots.txt disallows every path), nineteen of the 21st to 40th (all but Brazos, which answers
with a browser check; Smith since 2026-11-25, when its precinct pages began printing a contact block), nineteen of the 41st to 60th (all but
Maverick, whose new site names a county judge the state's courts directory does not, so it is not
taken as current), nineteen of the 61st to 80th
(all but Erath, whose site answers this project with Cloudflare's block page), nineteen of the
81st to 100th (all but Hale, whose robots.txt disallows every path; Gillespie since 2026-12-13), fifty-four of the 101st to 160th (all but Aransas, whose site
answers with a bot check, Gaines, whose pages name no commissioner, Calhoun, whose precinct 1 page
does not say the person is a commissioner, Gonzales, which prints one name with mismatched
quotation marks, Comanche, which spells one name two ways, and Reeves, which prints its four seats
three different ways), fifty-seven of the 161st to 220th (all but Jack and Delta, whose sites answer with a challenge and are read
once instead, and Martin, which has no county website this project can find; Childress, Dimmit and
Mills since 2026-12-13) and all thirty-four of the 221st to 254th (Kent, Stonewall and McMullen since
2026-12-13; the builder's docstring says how each is read, Dimmit's first-numbered label among them). **SEVEN
OF THEM ARE READ WITH A BROWSER IDENTITY**, on Adam's yes of 2026-11-17: Williamson, Hays and McLennan
answer this project's own client with Cloudflare's block page and Brazoria, Galveston, Johnson and
Nueces with Akamai's, on both HTTP stacks and at robots.txt alike, and each serves its page and a
robots.txt permitting it to the fleet's Chrome client with its client hints on the standard-library
stack, measured at the exact page and recorded in `user-agent-measurements.json`. They are read by
`tx/scripts/tx_commissioners_browser_rung.py`, a file of their own, so that no other county site
counts as reached by a browser string. Reeves refuses and serves the same way but is not read, for
its layout rather than its block. **EIGHT ARE READ ONCE, BY HAND**, on Adam's yes of 2026-11-25:
Bexar, Brazos, Erath and Aransas (a challenge, a browser check, a block page and a bot check for this
project's reader) and Montgomery and Bell (robots.txt disallows every path, which Adam allowed reading
once) were read that day in Adam's own Chrome, and Jack and Delta (Cloudflare's managed challenge for
this project's reader) on 2026-12-13, where none showed a check page, and ship from
`tx/data/source/tx-county-commissioners-read-once.json` as that file gives them. The weekly job
never fetches them; the card and the county page say the names were read once on that date and are
not re-read every week, so a seat that changes hands on 1 January 2027 shows the old name until
someone reads the page again the same way and edits the entry. The builder's docstring records each
page's shape and why each of the other eight counties is not named (Hale disallows every path in
robots.txt, Reeves prints its four seats three different ways, Gaines names nobody, Calhoun's
precinct 1 page does not say commissioner, Gonzales and Comanche print a name the builder will not
correct or choose between, Maverick's site names a county judge the state's directory does not, and
Martin's site answers nothing). Walker's robots.txt asks for 300 seconds between requests, as Lubbock's does,
so the weekly job's time limit is an hour. Each
record's date is the day its four names were first read, so a week with no change writes the same
bytes; a county whose page cannot be read keeps its last record, and the weekly job's last step
fails so the miss is seen. A seat the county's page lists as vacant ships as `vacant: true` with no
name and the card reads "Vacant" under it (Jeff Davis County's precinct 4, read 2026-11-17, on Adam's
rule of 2026-11-16 that a seat a government source shows vacant is shown); the builder refuses a page
naming fewer than two of the four. **The County Commissioner Precinct layer** (`county-commissioner`,
since 2026-12-06) draws the precincts of 30 counties (Harris, Dallas, Tarrant, Bexar, Travis, Fort
Bend, Williamson, Cameron, Hays; since 2026-12-07 also Smith, Johnson, Ector, Comal, Rockwall,
Bastrop, Taylor, Gregg; since 2026-12-08 also Angelina, Nacogdoches, Hood, Waller, Kerr, Kendall,
San Jacinto, Shelby, Newton, Red River, Blanco, Runnels, Sabine) from each county's own map or a
city's or council of governments' map of the county's precincts (the builder's docstring names
each; Fort Bend's is the map its court adopted in October 2025, in effect since 1 January 2026),
through
`tx/scripts/build_tx_commissioner_precincts.py`, and names the precinct's own commissioner from this
file; in those counties the County card says the layer names the point's commissioner, and elsewhere
it names all four and says it cannot say which represents the point. The builder takes its counties
from this file and names every other county in it with the reason it is not drawn (Galveston's 2026
map was not used for the 2026 election, In re Rose; Hidalgo's, Bell's, Brazos's, Collin's
and Randall's published maps predate the 2021 redistricting, and Guadalupe's is described as its 2012
map; Bowie's and Liberty's differ by more than 10% on the 2020 census; Montgomery's map may be subject
to restrictions on redistribution, and Tom Green's only map (the City of San Angelo's) may not be
reproduced without the city's permission; Denton's gives the precinct only beside its commissioners'
details; Grayson's map server reset the connection; Parker and Hunt publish theirs only as a PDF;
fifteen more counties' maps differ by more than 10%, and Orange's, Colorado's and Wharton's fail on
date or overlap; for the rest no map from the county or a council of governments was found, measured
2026-12-08 for all 193 then unread). A map's own date and population columns are read as well as the census
check, because a pre-2021 map can pass it (Hidalgo's did). No other county officer is named yet, and the
cards say so. Recorded as gap `tx-county-officials`. **Each county whose commissioners are read has a page of its own
since 2026-11-17** (Adam's "merge" of that day): `tx/county-commissioner/<county>.html`, 246 pages
from `scripts/build_county_pages.py`, naming the county judge as a section above the four
precincts. A county whose commissioners are not read has no page, because a page naming one member
of a five-member court answers nobody searching for that court; its County card still names the
judge. Uvalde's page says the courts office's directory names no judge there. Both weekly jobs
regenerate the pages.

**THE CITY CARD NAMES THE MAYOR AND COUNCIL OF THE 119 CITIES AND TOWNS OF 25,000 PEOPLE OR MORE,
AND THE CITY COUNCIL DISTRICT LAYER DRAWS THE DISTRICTS OF 45** (since 2026-11-29). No state office
lists any city's officials, so each city's own pages are written down in
`tx/data/source/tx-city-council-seats.json` and proved against those pages on every build by
`tx/scripts/build_tx_city_councils.py` through `scripts/city_councils.py`: 864 seats, shipped
network-first as `tx-city-councils.json`. Every seat says whether its district's voters or the whole
city elect it, from the city's own page or its charter (charters on library.municode.com were read
once by hand and the words relied on are kept in `tx/data/source/councils/charters/`). Sixty-three
cities elect members by district; Plano, Richardson and others tie each seat to a place or district
that the whole city elects, so their districts are not drawn; the rest elect at large. The sites of
Beaumont, Brownsville, Carrollton, Cedar Park, Cleburne, Del Rio, Denton, Euless, Hurst, Hutto,
Keller, Laredo, League City, Leander, Lewisville, Lubbock, McKinney, New Braunfels, North Richland
Hills, Pearland, Richardson, Rockwall, Wichita Falls and Wylie refuse this project's reader, so their
pages were read once by hand in Adam's Chrome and are kept as dated excerpts in
`tx/data/source/councils/`; Plano's and Pflugerville's pages are read through the CivicPlus feed each
fills itself in from. The printed addresses of San Angelo's Harry Thomas, Weslaco's Josh Pedraza and Pete
Garcia Jr., Lancaster's Betty Gooden-Davis, Irving's District 4 and Socorro's Districts 2 to 4 are
left off because a mail link beside each sends somewhere else or nowhere (the builder's docstring
says how for each). `tx/scripts/build_tx_city_wards.py` through `scripts/city_ward_maps.py`
builds `tx-city-wards.json` (267 districts in 45 cities, Victoria's two super districts among them),
each from the city's own map or its county's (Dallas County's for Duncanville, Farmers Branch, Irving
and Lancaster, Bell County's for Temple), checked against the Census outline of the city and the
2020 blocks (the builder's docstring records each map's spread; Greenville's 45.8%, La Porte's,
Seguin's and Balch Springs's above 15%). Eighteen cities elect by district and publish no map this
project can read, so they are not drawn (`UNDRAWN` in the council builder) and their cards say so.
`watch-city-council-pages.yml` re-reads the pages weekly; `WATCH.md` carries the hand-read pages,
the cities whose 2026 winners take office in December 2026 or January 2027, and the district maps.
The rest of Texas's cities, towns and villages stay in gap `tx-municipal-officeholders`.

**THE CENSUS COUNTY DIVISION LAYER DRAWS ALL 862 OF TEXAS'S COUNTY SUBDIVISIONS, AND THE CARD SAYS
THEY GOVERN NOBODY** (`county-subdivision`, since 2026-11-27, under the County layer, the done
standard's level 14). Every one is a census county division (LSADC 22, FUNCSTAT S, measured that
day): an area the Census Bureau draws to report its counts. The layer is Oklahoma's, drawn from a
tile archive mirrored from TIGERweb's layer 1. The card names the division without TIGER's "CCD",
names its county, and says no one is elected from it and that Texas has no township governments, so
outside a city, town or village the county governs.

**THE COURT LAYER DRAWS TEXAS'S 15 COURTS OF APPEALS DISTRICTS AND NAMES EVERY COURT'S JUSTICES**
(`tx-court-of-appeals`, since 2026-11-28). Texas Government Code 22.201 sets each district's
counties and 22.216 each court's number of justices; `scripts/build_state_courts.py` reads both from
the Legislature's statutes file and dissolves `state-counties.json`. THE DISTRICTS OVERLAP: the 1st
and 14th have the same ten counties, Hunt is in the 5th and 6th, and Gregg, Rusk, Upshur and Wood in
the 6th and 12th, so each piece drawn is the counties the same courts share, named by those courts
(`tx_tiling`, units such as `6-12`), and the card names each court's justices. The 15th's district
is the whole state, so it is drawn nowhere and every card names its justices. Justices come from
each court's justices page on txcourts.gov (`tx_justices`); 82 on 2026-11-28; the fetch stops if a
court's page names more than 22.216 sets, fewer than 85% of them, or not exactly one chief justice.
They are kept as a dated excerpt in `data/source/courts/tx-courts.txt` and shipped network-first as
`tx-district-judges.json`, keyed by court. Justices are elected for six-year terms (Texas
Constitution, Article 5, section 6). District, county-court-at-law and justice of the peace judges
are not drawn or named. No job refreshes the names; the monthly re-read is a row in `WATCH.md`.

**THE ZIP LAYER HIDES OUTSIDE TEXAS.** A ZCTA carries no state field, so over the line the live
service answers with a neighbouring state's ZIP. The coverage test reads the shipped outline, and
the smoke test asserts both halves.

**NO LAYER SENDS A READER'S POINT TO A SERVER.** The TIGERweb fabric layers answer from
same-origin tile archives (`scripts/mirror_tiger_tiles.py`, refreshed by `update-tiger-tiles.yml`);
their point query runs only when an archive cannot be read.

**THE STATEWIDE OFFICIALS LINE** names the nine officers Texas elects statewide outside the courts
(the governor, lieutenant governor, attorney general, comptroller, land commissioner, agriculture
commissioner and three railroad commissioners) and both U.S. senators, from
`tx/data/source/statewide-officials.source.json` through `scripts/build_statewide_officials.py`.
The comptroller, Don Huffines, was appointed and sworn in on 1 August 2026, as the office's own
biography page says. The Supreme Court and the Court of Criminal Appeals, also elected statewide,
are not listed yet.

**TRIBAL GOVERNMENT DRAWS THE LAND OF TEXAS'S THREE FEDERALLY RECOGNIZED NATIONS AND NAMES ALL
THREE COUNCILS** (`tribal-areas.json`, `tribal-councils.json`, since 2026-11-12). The Census keeps
six pieces: the Alabama-Coushatta Reservation and trust land in Polk County (18.52 and 18.31 km²),
the Kickapoo (TX) Reservation and trust land in Maverick County (1.56 and 0.13 km²) and Ysleta del
Sur Pueblo and its trust land in El Paso County (0.30 and 12.76 km²). Each council is read weekly
from the nation's own page by `scripts/tribal_council_scraper.py`: the Alabama-Coushatta's
seven-member Tribal Council (the page also names the tribe's Principal Chief and Second Chief,
who are not on the council and are not carried), the Kickapoo Traditional Tribe's five, written
with the traditional name the page prints after each, and Ysleta del Sur Pueblo's nine, among them
the Cacique, the War Captain and the Alguacil. The Bureau of Indian Affairs lists no website for
Ysleta del Sur Pueblo, so that card has no "(official)" link. The Census draws no tribal district
on any of this land, so no council seat belongs to a piece and every card says so.

**There is no build step, no framework, and no server-side code.** The app — styles, engine,
and layer modules — lives inline in `index.html`. `sw.js` is the service worker;
`data/app/*.json` are runtime-fetched data files; `data/state/` carries the bootstrap state
config (`build_congress_roster.py` reads its FIPS/USPS/seat count — it ships in the repo and is
excluded from the Pages deploy). `sources.html` carries the generated per-layer provenance
matrix and `faq.html` the common questions; both compose from the same shared engine blocks as
every other instance via `scripts/compose_app.py`.

<!-- ==== GENERATED:BEGIN metro-facts ==== -->
**Metro facts** (generated from `metro-worksheet.json` — edit the worksheet and run
`python3 scripts/generate_metro_files.py`; hand-edits here fail CI):

- Metro: Texas (`texas`) — https://districtry.com/tx/
- Geocoders: address Photon (Texas-bounded type-ahead); unbounded Photon (whole-coverage, sibling-instance lookup); POI Nominatim (office-address pin lookup, Texas-bounded, serial >=1s queue)
- Ground truth: 30.27467,-97.74035 (Texas State Capitol, 1100 Congress Avenue, Austin, Travis County) → county Travis County; us-house 10; tx-senate 14; tx-house 49; tx-court-of-appeals 3rd Court of Appeals District. Negative point 28.50000,-101.50000 (The Coahuila desert in Mexico, about 60 km south of the Rio Grande opposite Del Rio — outside Texas and outside every other instance in the fleet, and inside permalink_gate so the app answers the click and every shipped layer correctly returns nothing. Measured 2026-11-11: TIGERweb's state layer places it in no state (controls: the State Capitol returns Texas, and a point in Chihuahua returns no state), none of the state's shipped boundary files contains it, and no outline in fleet-outlines.json does. IT IS IN ANOTHER COUNTRY, SO NO NEIGHBOUR'S GO-LIVE MOVES IT.).
- Layers: 18 registered (political 7, safety 2, schools 3, geography 6); `registerLayer(` floor 10. Debug namespace `window.TexasExplorer`.
- Scheduled workflows: `update-tx-congress-roster.yml` (Mon 20:33 UTC); `update-tx-legislature-roster.yml` (Tue 20:33 UTC); `update-tx-county-officials.yml` (Wed 20:33 UTC); `update-tx-county-commissioners.yml` (Thu 20:33 UTC); `tx-validate-sources.yml` (1st of month 22:23 UTC).
- Source registry: `tx/scripts/validate_sources.py` (machine-checked monthly)
<!-- ==== GENERATED:END metro-facts ==== -->

## Running & testing

```bash
# From the REPO ROOT — one server, every instance:
python3 -m http.server 8000    # then open http://localhost:8000/tx/

# Behaviour gate (real Chromium boot via Playwright) — the main test:
npm install playwright@1.56.1 && npx playwright install --with-deps chromium
BASE_URL=http://localhost:8000/tx/ node tx/scripts/smoke_test.mjs

# Static gate (run after any data/app regeneration or app edit):
python3 tx/scripts/validate_index.py tx/index.html

# Coverage-wash gate (anchors + envelopes, offline against the shipped file):
python3 tx/scripts/build_metro_outline.py --check

# Generated-region gate: per-instance facts live ONCE in tx/metro-worksheet.json;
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
which vendors Leaflet into `tx/scripts/vendor/leaflet/` (gitignored);
`tx/scripts/smoke_test.mjs` serves it same-origin. Production reaches the CDN directly; CI runs the
same script.

## Architecture: stable core + pluggable layer modules

The metro-agnostic engine inside `index.html` is fenced with
`/* ==== ENGINE:BEGIN <name> ==== */ … ENGINE:END` markers and is **composed from the single
copy under the repo root's `engine/`** by `scripts/compose_app.py` — there is no release
channel and no per-instance copy to drift. **Never edit inside an ENGINE fence in this file** —
edit the block under `engine/` (when the change is right for every instance) and recompose.
Everything Texas-specific lives in the `METRO:BEGIN config` block (worksheet-generated)
and this instance's own module code, between the `chamber-factory` and `hover-explorer` fences.

A layer module is registered via `registerLayer({ id, group, label, overlay, query, render })`;
the three chamber layers use the fenced factory helper `registerIlgaChamber` (which renders a
vacancy record as a vacant seat with its reason and source), the County and municipality cards
are bespoke `registerLayer` blocks, the City Council District layer the engine's
`registerCityWardLayer`, the school layer `registerPolygonLayer`, and the three
nearest-N layers `registerNearestPointLayer`. Two invariants pervade the code: the
**stale-async guard** (`if (seq !== state.sequence) return;` after every await) and **per-layer
failure isolation** (a layer's failure shows a Retry inside its own card, never breaks the
others).

**Honesty rules (non-negotiable):** officeholder data is never guessed — where no verifiable
roster source exists, cards say who is not named instead of inventing a name. The chamber cards
degrade to the district number + the chamber's own member list on a roster miss, and a vacant
seat says it is vacant; the County card names the county judge, names the four commissioners
where the county's own website is read and says they are not named elsewhere, and the school
district card carries no roster, nor does the municipality card outside the 119 cities and towns of
25,000 or more, and each **says so on the card**. External strings always render through `sanitize()`/`textContent`.
Roster refreshes always land as PRs for review — never as direct commits to main.

## Data pipeline

Pre-built layers ship as same-origin `data/app/` files, all rebuilt from a live fetch by an
operator script: `metro-outline.json` (the whole-state outline for the coverage wash,
`tx/scripts/build_metro_outline.py` — one INSIDE anchor per county plus OUTSIDE anchors in the
four neighbouring states and Mexico), `state-counties.json` (`tx/scripts/build_state_counties.py`),
and `congress-districts.json`, `tx-senate-districts.json`, `tx-house-districts.json`
(`tx/scripts/build_legislative_boundaries.py` — Douglas-Peucker at 5 m, refused unless the
2,000-random-point agreement gate and the 8 m fidelity ceiling pass). The TIGERweb fabric layers
draw from tile archives under `data/app/tiles/`, mirrored by `scripts/mirror_tiger_tiles.py`. The
compare screen counts people from Census 2020 blocks under `data/app/population/`
(`scripts/build_block_population.py --instance tx`; 29,145,505 people in 254 county files). The ZIP
search reads `zip-index.json` (`scripts/build_zip_index.mjs`). Rosters: `congress-roster.json`
(`tx/scripts/build_congress_roster.py`, from unitedstates/congress-legislators and the House
Clerk's vacancy list) and `tx-{senate,house}-members.json`
(`tx/scripts/build_tx_legislature_roster.py`) and `tx-county-officials.json`
(`tx/scripts/build_tx_county_officials.py`, from the courts office's judicial directory) and
`tx-county-commissioners.json` (`tx/scripts/build_tx_county_commissioners.py`, from each listed
county's own website) —
count-guarded, refreshed weekly by CI as reviewed PRs. `scripts/validate_chamber_rosters.py` holds both chamber files to one record per seat.
`tx-city-councils.json` (`tx/scripts/build_tx_city_councils.py`) is kept by hand from each city's
own pages and proved against them on every build; the weekly job re-reads the pages and reports a
change rather than rebuilding. `tx-city-wards.json` (`tx/scripts/build_tx_city_wards.py`) is
re-read quarterly by hand (`WATCH.md`), and so is `tx-commissioner-precincts.json`
(`tx/scripts/build_tx_commissioner_precincts.py`, since 2026-12-06), whose card reads its names
from `tx-county-commissioners.json` through an adapter in `index.html` (`txCourtsAsCouncils`, given
to the engine's council card by its `load` option).
`tx-precincts.json` (`tx/scripts/build_tx_precincts.py`, since 2026-12-03) holds all 9,614 voting
precincts from the Texas Legislative Council's statewide file for the 2026 primary election
(Creative Commons Attribution; the card credits the Council). The builder stops when the dataset page
lists a newer edition or the file's pinned SHA-256 changes, so a new file is read by a person before it
ships. It is drawn to within 16 metres and still 4.7 MB gzipped, so the map and card read it from
`data/app/tiles/voting-precinct.pmtiles`; rebuild the archive after every rebuild of the file
(`python3 scripts/build_vector_tiles.py --only tx:voting-precinct --out DIR`).

robots.txt is read before the first fetch through `scripts/robots_policy.py`, with the same client
the fetches send, and a stated Crawl-delay is honoured.

## Growing this instance

A new layer or county-level concept follows the repo's `docs/EXPANSION_GUIDE.md`. The working
order it teaches: prove the source first (a live fetch you performed), ship the boundary and its
officeholder sourcing in the same change, floor every scraped count, and record what a publisher
does NOT publish rather than guessing. When a layer ships, its row in `tx/metro-worksheet.json`
(`layers[]`, with a `source` block) is what puts it on the sources page and in every gate — a
layer cannot ship without a provenance row. Extend `LAYER_SIDEBAR_RANK` and `WATCH.md` in the
same change.
