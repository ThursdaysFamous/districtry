# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

districtry Florida: a single-file, dependency-light web app. Click a point in Florida
(or search an address) and it reports every civic district containing that point and who
represents you there. It serves at **districtry.com/fl/** as a folder of the consolidated
districtry repo, following the Missouri shape (`docs/EXPANSION_GUIDE.md` Part 2). It is the
second state of batch 2 of the state-level launch Adam asked for on 2026-11-10 (Texas, Florida,
Ohio, California, Washington), in his chosen order: built dark, with the deploy excluding
`fl/**`, and opened with the rest of its batch in one go-live change on Adam's own "merge",
which narrowed that exclude, added its `metros.json` entry and gave it a `layer-concepts.json`
column.

**The layers** draw their shapes from the Census Bureau and name people from a national roster
or each chamber's own pages: **County** (`county`, all 67, Census TIGERweb, the state outline
the coverage wash covers), **U.S. House** (28 districts, TIGERweb geometry joined to the
public-domain unitedstates/congress-legislators roster), **Florida Senate** and **Florida House**
(40 and 120 districts, TIGERweb's 2026 state legislative districts joined to each chamber's own
member pages), the TIGERweb fabric drawn from mirrored tile archives — **City, Town or Village**
(`municipality`, 411 incorporated places, its card naming the mayor and council of the 103 of
25,000 people or more), **School District** (67, one per county) and **ZIP Code** — three
nearest-N layers from the USGS National Map (**Police Station**, **Fire & EMS Station**, **Post
Office**), **Tribal Government** (`tribal-government`, the Census's tribal land, joined to the
Bureau of Indian Affairs' list and to each nation's own council page), **City Council
District** (`city-ward`, 122 districts in 25 of the 103 cities, each from a map the city or its
county publishes, joined to the City card's roster), **County Commission District**
(`county-commissioner`, 46 districts in 8 of the 67 counties, each from the county's own map, joined
to the County card's roster) and **Voting Precinct** (`voting-precinct`, 3,653 precincts and
precinct parts in 15 of the 67 counties, from each county's own map).

**COVERAGE IS ONE TIER, THE WHOLE STATE.** Every county is answered by every layer but Voting Precinct, which draws 15 of the 67, so
`metro-outline.json` is the state outline (two rings, 67 counties inside, measured by its
`--check`) and the wash has no lighter band (`coverage_key` with `outside` and `edge` only).

**THE CONGRESSIONAL MAP IS THE ONE THE SITTING MEMBERS WERE ELECTED FROM: SINCE 3 JANUARY 2027,
TIGERweb LAYER 0 (THE 120TH CONGRESS).** Florida has a new map, which the November 2026 election
used ("120th Congressional Districts"), and the members elected from it took office that day.
Until then the app drew layer 4, the 119th Congress's map, which the members then sitting were
elected from in 2024. Measured 2026-11-11: 21 of the 28 districts differ between the two (the
lowest intersection-over-union District 23 at 0.0), so they are not interchangeable. The Census Bureau's block file for the 120th Congress gives all 289,652 of Florida's populated 2020 blocks the district the
shipped file gives (measured 2026-11-16 by `scripts/check_congress_block_file.py`).
`fl/scripts/build_legislative_boundaries.py` refuses to build the layer on or after
3 January 2029, when the members elected in November 2028 take office, until a person has
re-read which map that election used (`fl/WATCH.md`).

**THE FL-20 SEAT IS VACANT, AND THE CARD SAYS SO FROM THE HOUSE CLERK'S OWN PAGE.** The
congress-legislators roster carries 27 Florida members; the Clerk's vacancy list
(clerk.house.gov/Members/ViewVacancies) says the 20th District's member resigned on April 21,
2026. `fl/scripts/build_congress_roster.py` fills a missing district only with a vacancy the Clerk
lists, and refuses any other gap; the record keeps the date it was first read across weekly runs.

**THE TWO CHAMBERS ARE TIGERweb's 2026 STATE LEGISLATIVE DISTRICTS (layers 1 and 2).** Measured
2026-11-11 against the 2024 vintage (layers 5 and 6): 32 of the 40 Senate districts identical and
eight different by slivers (the lowest District 20, IoU 0.99955), 103 of the 120 House districts
identical and 17 different (the lowest District 71, IoU 0.986), the Census Bureau's own correction
between vintages. There is no nesting rule between the chambers, so each map is simplified on its
own, Douglas-Peucker at 5 m under an 8 m ceiling.

**THE LEGISLATORS COME FROM EACH CHAMBER'S OWN PAGES** (`www.flsenate.gov`, `www.flhouse.gov`,
`fl/scripts/build_fl_legislature_roster.py`). The Senate's member list gives each seat's senator
and party, and each senator's page the name, the senator's own e-mail address and the Tallahassee
office and telephone; 31 of the 39 named senators print an e-mail address, and the other eight
offer only the Senate's e-mail form (measured 2026-11-11). District 39 is listed as vacant. The
House's member list gives each seat's member and party, and each member's contact page the name
and the Capitol office and telephone; the House prints no e-mail address for anyone. 43 of the
120 members' contact pages print no Capitol office yet, the members elected on 3 November 2026
whose offices are not posted, so the office floor is 0.6 until they are (`fl/WATCH.md`). Fax lines
and district offices are never read. robots.txt is read before the first fetch of each host with
the crawling client; the Senate is paced at one request a second and the House at one every two.

**MOST OF FLORIDA IS IN NO CITY, TOWN OR VILLAGE.** The **City, Town or Village** layer is
TIGERweb's incorporated places (layer 4): 267 cities, 123 towns and 21 villages, every one an
active government, about 10.3% of the state's land (measured 2026-11-11). Jacksonville's
government is consolidated with Duval County's, and the Census records it as a city like any
other. An empty card says the point is outside every incorporated place and that the county is
the local government there.

**THE SCHOOL LAYER IS ONE TILING.** Florida's constitution makes each county one school district,
and TIGER holds 67 unified districts for Florida and nothing on its elementary or secondary layers
(measured 2026-11-11), so those two layers are not drawn. No school board member is named yet
(gap `fl-school-board-members`).

**THE COUNTY CARD NAMES EACH COUNTY'S GOVERNMENT SINCE 2026-11-28, SEAT BY SEAT SINCE 2026-12-06,
FROM THE COUNTY'S OWN WEBSITE.** No state office lists them, so `fl/data/source/fl-county-commissioner-seats.json`
writes each county's seats down by hand from its own page (66 counties, 359 seats), and
`fl/scripts/build_fl_county_commissioners.py` re-reads every page and refuses to write unless every
name is on it (the proof `scripts/city_councils.py` uses). A seat says whether its district's own
voters or the whole county elect it only where a page read says so, in a sentence kept in
`fl/data/source/fl-county-commissioner-proofs.json` and proved on every build; elsewhere it says
"unknown". The Florida Association of Counties' directory was used only to find the websites. A
board has five or seven commissioners on staggered four-year terms (Florida Constitution, Article
VIII, section 1(e)); half are elected every two years, and a term begins the second Tuesday after
the general election (Florida Statutes 100.041) unless a charter sets a later date. Miami-Dade has
13 commissioners and an elected mayor, and Volusia a seven-member County Council whose chair is
elected countywide; each card says so with a sentence proved on the county's own page. Duval is
consolidated with Jacksonville, so its County card reads Jacksonville's mayor and council from the
City card's roster (`FL_CITY_COUNTIES` in `index.html`, `CITY_COUNTIES` in the builder) and they are
written down once. Orange names the board sworn in on 8 December 2026 (re-read 2026-12-09; its
page names no one for District 3), and Volusia's council is sworn in each January (`WATCH.md`). Brevard's and Seminole's own servers
refuse this project's reader, so their names come from the county Supervisor of Elections' list of
officials, and the card says so; Broward's answers 403 and Union's prints no names, so theirs come
from their Supervisors of Elections too (Broward's names five of nine). Clay, Gadsden, Lake, Lee,
Marion, Miami-Dade, Okeechobee, Sarasota and St. Lucie answer with HTTP 403 and Glades's robots.txt
disallows every reader, so those ten were read once by hand in Adam's Chrome and are proved against
the dated excerpts in `fl/data/source/commissioners/`; their cards say so. A seat whose page names
nobody, or still prints a term ending in 2026, says so (DeSoto, Holmes, Madison, Walton, Levy,
Taylor, Broward). Baker (a "verify you are human" box) and Dixie (a certificate for another address)
name nobody, and their cards say why. **THE COUNTY COMMISSION DISTRICT LAYER** (`county-commissioner`)
draws the districts whose own voters elect a seat, in the eight counties that publish a map this
project may use: Brevard, Escambia, Hillsborough (Districts 1 to 4), Leon, Miami-Dade, Pinellas
(Districts 4 to 7), Sarasota and Volusia, through `fl/scripts/build_fl_commission_districts.py` and
`scripts/city_ward_maps.py`, each held to the 2020 census blocks (largest and smallest within 10% of
the even share). Manatee's and Palm Beach's licences and six counties with no published map leave
eight more undrawn (`UNDRAWN` in the commissioners builder); counties the whole electorate elects
are not drawn. `build_county_pages.py` reads the file for the status report and writes no Florida
county pages yet (`HELD_INSTANCES`). The county's other elected officers are still not named (gap
`fl-county-officials`).

**THE CITY CARD NAMES THE MAYOR AND COUNCIL OF THE 103 CITIES, TOWNS AND VILLAGES OF 25,000 PEOPLE OR
MORE, AND THE CITY COUNCIL DISTRICT LAYER DRAWS THE DISTRICTS OF 25** (since 2026-11-29; Jacksonville since 2026-12-06). No state
office lists any city's officials, so each city's own pages are written down in
`fl/data/source/fl-city-council-seats.json` and proved against those pages on every build by
`fl/scripts/build_fl_city_councils.py` through `scripts/city_councils.py`: 598 seats, shipped
network-first as `fl-city-councils.json`. Every seat says whether its district's voters or the whole
city elect it, from the city's own page or its charter (Florida leaves it to each charter; the
charters were read once by hand and the words relied on are kept in `fl/data/source/councils/charters/`).
Thirty-one cities elect members by district; St. Petersburg, Port St. Lucie, Lakeland and others tie
each seat to a district that the whole city elects, so their districts are not drawn; the rest
elect at large. Davie's, Delray Beach's, Lauderhill's, North Lauderdale's, Ocala's, Palm Bay's,
Plantation's, Sunrise's, Venice's, Wellington's and Weston's sites refuse this project's reader, so
their pages were read once by hand in Adam's Chrome and are kept as dated excerpts in
`fl/data/source/councils/`; Dania Beach's page is read through the CivicPlus feed it fills itself in
from, and Estero's with the intermediate certificate its server leaves out pinned in
`scripts/aia_bundle.py`. Three printed addresses (Aventura's mayor and Seat 6, Doral's Peter Espinosa)
are left off because each mail link sends somewhere else. `fl/scripts/build_fl_city_wards.py`
through `scripts/city_ward_maps.py` builds `fl-city-wards.json` (122 districts in 25 cities), each
from the city's own map or its county's, checked against the Census outline of the city and the
2020 blocks (the builder's docstring records each map's spread). Jacksonville's 14 council
districts are drawn from the city's own map and stand for Duval County too. Tampa, Pensacola,
Tamarac, North Lauderdale, Winter Garden and Bonita Springs elect by district and publish no map
this project can read, so they are not drawn (`UNDRAWN` in the council builder) and their cards say
so. `watch-city-council-pages.yml` re-reads the pages weekly; `WATCH.md` carries the hand-read pages,
the cities whose 2026 winners take office in December 2026 or January 2027, and the district maps.
The rest of Florida's cities, towns and villages stay in gap `fl-municipal-officeholders`.

**THE CENSUS COUNTY DIVISION LAYER DRAWS ALL 316 OF FLORIDA'S COUNTY SUBDIVISIONS, AND THE CARD SAYS
THEY GOVERN NOBODY** (`county-subdivision`, since 2026-11-27, under the County layer, the done
standard's level 14). Every one is a census county division (LSADC 22, FUNCSTAT S, measured that
day): an area the Census Bureau draws to report its counts. The layer is Oklahoma's, drawn from a
tile archive mirrored from TIGERweb's layer 1. The card names the division without TIGER's "CCD",
names its county, and says no one is elected from it and that Florida has no township governments,
so outside a city, town or village the county governs.

**THE COURT LAYER DRAWS FLORIDA'S 20 JUDICIAL CIRCUITS AND NAMES THE CIRCUIT JUDGES OF SIXTEEN**
(`fl-judicial-circuit`, since 2026-11-27). Each circuit is whole counties, dissolved from
`state-counties.json` by `scripts/build_state_courts.py` from Florida Statutes 26.021; 26.031 sets
each circuit's judges (630 in all). Judges come from each circuit's own website, each read the way
it prints them (`FL_PAGES` and the `fl_*` readers; the First's through the data file its judges page
loads, one per judge, which says whether the judge is a circuit or county judge). 491 judges on
2026-11-27; the fetch stops if a circuit names more than 26.031 sets or fewer than 85% of them. The
Third's site refuses this client's connection, and the Twelfth's, Thirteenth's and Seventeenth's
lists do not say which court each judge sits on, so those four circuits name nobody and their cards
say why (`FL_UNNAMED`; gap `fl-circuit-judges`). They are kept as a dated excerpt in
`data/source/courts/fl-courts.txt` and shipped network-first as `fl-district-judges.json`. Judges
are elected for six-year terms (Florida Constitution, Article V, section 10). No job refreshes the
names; the monthly re-read is a row in `WATCH.md`.

**THE VOTING PRECINCT LAYER DRAWS 15 OF THE 67 COUNTIES, EACH FROM THE COUNTY'S OWN MAP**
(`voting-precinct`, since 2026-11-29, on Adam's "Every county" of that day). Each Supervisor of
Elections keeps the county's precincts and no state office publishes one map of them, so
`fl/scripts/build_fl_precincts.py` reads the layer each county or its Supervisor publishes through the
fleet module `scripts/statewide_precincts.py` and its `CountyLayers` fetcher: Palm Beach (812),
Miami-Dade (757, numbered without names), Hillsborough (446), Broward (346), Pinellas (288), Orange
(263), Volusia (156 precincts in 220 lettered parts, each part drawn), Osceola (141), Leon (137),
Alachua (63), St. Johns (55), Highlands (37), Putnam (37), Sumter (33) and Nassau (18), 3,653 in all,
where 56.5% of Floridians lived in 2020. Palm Beach's layer has an 813th record numbered NP, the
county's ground outside its 812 numbered precincts (the Everglades, Lake Okeechobee, the sea), which
is not read as a precinct. The counties' maps reach past their lines (Miami-Dade's by 123 km2 over the
Atlantic), so each precinct is cut to its county's Census outline (`clip_to_county`); Leon's precinct
9000 lies wholly inside its precinct 5207, whose outline has no hole for it, so the builder's own
`resolve` cuts it out of 5207 before the 635 overlaps inside a county are resolved, and the drawn lines
are trimmed (`trim_drawn`). Douglas-Peucker at 4 m (5.4 MB, 1.16 MB gzipped). The maps leave water and
the Everglades of Broward and Palm Beach out of every precinct, so seven counties have cover floors of
their own, and Census 2020 blocks put 1,481 people in Palm Beach, 603 in Broward (526 of them in a
0.14 km2 piece of North Lauderdale the layer leaves out) and 18 in Hillsborough in no precinct. The card
prints each precinct as its county numbers it, whose map it is and the date the county last edited it
(Leon's map service dates each precinct), and links the Division of Elections' page of each
Supervisor's precinct lookup. No precinct map was found from the other 52 counties, Duval, Lee, Polk,
Brevard and Pasco the largest (gap `fl-precincts`), and a point there gets the empty card, which says
which counties the map draws. The quarterly re-check is in `WATCH.md`.

**THE ZIP LAYER HIDES OUTSIDE FLORIDA.** A ZCTA carries no state field, so over the line the live
service answers with a neighbouring state's ZIP. The coverage test reads the shipped outline, and
the smoke test asserts both halves. The archive keeps 1,013 of the 1,102 ZCTAs in the app's box
(measured 2026-11-11).

**NO LAYER SENDS A READER'S POINT TO A SERVER.** The precinct layer answers from its pre-built file,
and the TIGERweb fabric layers from same-origin tile archives (`scripts/mirror_tiger_tiles.py`, refreshed by `update-tiger-tiles.yml`);
their point query runs only when an archive cannot be read.

**THE STATEWIDE OFFICIALS LINE** names the five officers Florida elects statewide (the governor,
lieutenant governor, attorney general, chief financial officer and commissioner of agriculture)
and both U.S. senators, from `fl/data/source/statewide-officials.source.json` through
`scripts/build_statewide_officials.py`. The Commissioner of Agriculture is listed without a name:
the department's robots.txt refuses this project's client, and the one other government page that
names him (the Governor and Cabinet's site) prints it only inside its script data, which the
builder does not read. The Attorney General's site refuses our token and serves the browser
client, which the seed records. Supreme Court justices are retained by statewide vote but
appointed, so they are not listed.

**TRIBAL GOVERNMENT DRAWS THE LAND OF FLORIDA'S TRIBAL NATIONS AND NAMES THE SEMINOLE TRIBE'S
AND THE POARCH BAND'S COUNCILS** (`tribal-areas.json`, `tribal-councils.json`, since 2026-11-12). The Census keeps eleven
pieces: the Miccosukee Reservation (310.17 km², almost all of it in Broward County) and the
Miccosukee's trust land (20.34 km²), six Seminole reservations (Big Cypress, Brighton, Immokalee,
Hollywood, Fort Pierce and Tampa) and two pieces of Seminole trust land, and 0.007 km² of the
Poarch Band of Creek Indians' trust land in Escambia County, 1.37% of a parcel whose rest is in
Alabama, where the Band is seated. The Seminole Tribe of Florida has one Tribal Council for all its
land, read weekly from its own page (www.semtribe.com) by `scripts/tribal_council_scraper.py`: the
Chairman, the President and Vice-Chairwoman, and the representatives of Hollywood, Big Cypress and
Brighton, whose reservation the card prints beside their name. Both other tribes' sites answered
this project's reader with a Cloudflare challenge page on 2026-11-12, so on 2026-11-25 each was read
once by hand in a web browser (Adam's go-ahead of that day): the Poarch Band's council page names
its council of nine, carried in `data/tribal-council-browser-reads.json`, not re-read each week, and
the card says so. **THE MICCOSUKEE CARD NAMES NOBODY**: the tribe's site is its casino and resort
site and gives nothing of its government (`ROSTER_BLOCKED` in `scripts/build_tribal_areas.py`, gap
`fl-tribal-government`). The card's "(official)" link is the
Bureau of Indian Affairs' listing, as in every instance, except the Miccosukee's: the Bureau lists
tribe.miccosukee.com, which had no DNS record on 2026-11-12 or 2026-11-25, so on Adam's ruling of
2026-11-25 ("withdraw") that card links no site (`websiteWithdrawn`). The Seminole's
listing (www.seminoletribe.com) failed TLS from this project's sandbox (`fl/WATCH.md`).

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

- Metro: Florida (`florida`) — https://districtry.com/fl/
- Geocoders: address Photon (Florida-bounded type-ahead); unbounded Photon (whole-coverage, sibling-instance lookup); POI Nominatim (office-address pin lookup, Florida-bounded, serial >=1s queue)
- Ground truth: 30.43817,-84.28164 (Florida State Capitol, 400 South Monroe Street, Tallahassee, Leon County) → county Leon County; us-house 2; fl-senate 3; fl-house 9; fl-judicial-circuit 2nd Judicial Circuit; voting-precinct Precinct 5103. Negative point 27.00000,-85.50000 (Open water in the Gulf, about 200 km west of Sarasota — outside Florida and outside every other instance in the fleet, and inside permalink_gate so the app answers the click and every shipped layer correctly returns nothing. Measured 2026-11-11: TIGERweb's state layer places it in no state and its ZCTA layer in no ZIP code (controls: the State Capitol returns Florida and ZIP code 32399, and a point in Havana returns no state), none of the state's shipped boundary files contains it, and none of the 25 outlines in fleet-outlines.json does. IT IS FAR OUT TO SEA, SO NO NEIGHBOUR'S GO-LIVE MOVES IT.).
- Layers: 16 registered (political 7, safety 2, schools 1, geography 6); `registerLayer(` floor 8. Debug namespace `window.FloridaExplorer`.
- Scheduled workflows: `update-fl-congress-roster.yml` (Mon 20:47 UTC); `update-fl-legislature-roster.yml` (Wed 20:47 UTC); `fl-validate-sources.yml` (1st of month 22:53 UTC).
- Source registry: `fl/scripts/validate_sources.py` (machine-checked monthly)
<!-- ==== GENERATED:END metro-facts ==== -->

## Running & testing

```bash
# From the REPO ROOT — one server, every instance:
python3 -m http.server 8000    # then open http://localhost:8000/fl/

# Behaviour gate (real Chromium boot via Playwright) — the main test:
npm install playwright@1.56.1 && npx playwright install --with-deps chromium
BASE_URL=http://localhost:8000/fl/ node fl/scripts/smoke_test.mjs

# Static gate (run after any data/app regeneration or app edit):
python3 fl/scripts/validate_index.py fl/index.html

# Coverage-wash gate (anchors + envelopes, offline against the shipped file):
python3 fl/scripts/build_metro_outline.py --check

# Generated-region gate: per-instance facts live ONCE in fl/metro-worksheet.json;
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
which vendors Leaflet into `fl/scripts/vendor/leaflet/` (gitignored);
`fl/scripts/smoke_test.mjs` serves it same-origin. Production reaches the CDN directly; CI runs the
same script.

## Architecture: stable core + pluggable layer modules

The metro-agnostic engine inside `index.html` is fenced with
`/* ==== ENGINE:BEGIN <name> ==== */ … ENGINE:END` markers and is **composed from the single
copy under the repo root's `engine/`** by `scripts/compose_app.py` — there is no release
channel and no per-instance copy to drift. **Never edit inside an ENGINE fence in this file** —
edit the block under `engine/` (when the change is right for every instance) and recompose.
Everything Florida-specific lives in the `METRO:BEGIN config` block (worksheet-generated)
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
seat says it is vacant; the school district card carries no roster, nor does the municipality
card outside the 103 cities, towns and villages of 25,000 or more, and each **says so on the card**. External strings always render through `sanitize()`/`textContent`.
Roster refreshes always land as PRs for review — never as direct commits to main.

## Data pipeline

Pre-built layers ship as same-origin `data/app/` files, all rebuilt from a live fetch by an
operator script: `metro-outline.json` (the whole-state outline for the coverage wash,
`fl/scripts/build_metro_outline.py` — one INSIDE anchor per county plus OUTSIDE anchors in
Alabama, Georgia and the sea), `state-counties.json` (`fl/scripts/build_state_counties.py`),
and `congress-districts.json`, `fl-senate-districts.json`, `fl-house-districts.json`
(`fl/scripts/build_legislative_boundaries.py` — Douglas-Peucker at 5 m, refused unless the
2,000-random-point agreement gate and the 8 m fidelity ceiling pass). The TIGERweb fabric layers
draw from tile archives under `data/app/tiles/`, mirrored by `scripts/mirror_tiger_tiles.py`. The
compare screen counts people from Census 2020 blocks under `data/app/population/`
(`scripts/build_block_population.py --instance fl`; 21,538,187 people in 67 county files). The ZIP
search reads `zip-index.json` (`scripts/build_zip_index.mjs`). Rosters: `congress-roster.json`
(`fl/scripts/build_congress_roster.py`, from unitedstates/congress-legislators and the House
Clerk's vacancy list) and `fl-{senate,house}-members.json`
(`fl/scripts/build_fl_legislature_roster.py`) — count-guarded, refreshed weekly by CI as reviewed
PRs. `scripts/validate_chamber_rosters.py` holds both chamber files to one record per seat.

robots.txt is read before the first fetch through `scripts/robots_policy.py`, with the same client
the fetches send, and a stated Crawl-delay is honoured.

## Growing this instance

A new layer or county-level concept follows the repo's `docs/EXPANSION_GUIDE.md`. The working
order it teaches: prove the source first (a live fetch you performed), ship the boundary and its
officeholder sourcing in the same change, floor every scraped count, and record what a publisher
does NOT publish rather than guessing. When a layer ships, its row in `fl/metro-worksheet.json`
(`layers[]`, with a `source` block) is what puts it on the sources page and in every gate — a
layer cannot ship without a provenance row. Extend `LAYER_SIDEBAR_RANK` and `WATCH.md` in the
same change.
