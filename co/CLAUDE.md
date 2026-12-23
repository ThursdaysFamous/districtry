# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

districtry Colorado: a single-file, dependency-light web app. Click a point in Colorado
(or search an address) and it reports every civic district containing that point and who
represents you there. It serves at **districtry.com/co/** as a folder of the consolidated
districtry repo, following the Missouri shape (`docs/EXPANSION_GUIDE.md` Part 2). It is the
second state of batch 3 of the state-level launch Adam asked for on 2026-11-10 (Massachusetts, Colorado, Maryland, Alabama, Oregon, Connecticut, Utah, Kansas),
in his chosen order: built dark, with the deploy excluding `co/**`, and opened with the rest of its
batch in one go-live change on Adam's own "merge", which narrowed that exclude, added its
`metros.json` entry and gave it a `layer-concepts.json` column.

**The layers** draw their shapes from the Census Bureau and name people from a national roster
or the General Assembly's own data: **County** (`county`, all 64, Census TIGERweb, the state outline the coverage wash covers), **U.S. House** (8 districts, TIGERweb geometry joined to the public-domain unitedstates/congress-legislators roster), **Colorado Senate** and **Colorado House** (35 and 65 districts, TIGERweb's 2026 state legislative districts joined to the General Assembly's own legislator list), **County Commission District** (`county-commissioner`, 13 districts in El Paso, Arapahoe and Weld, the three counties that elect commissioners by district), the TIGERweb fabric drawn from mirrored tile archives — **City or Town** (`municipality`, 272 incorporated places and one inactive town, its card naming the mayor and council of the 28 of 25,000 people or more), **School District** (178) and **ZIP Code** — three nearest-N layers from the USGS National Map (**Police Station**, **Fire & EMS Station**, **Post Office**), **City Council District** (`city-ward`, 90 districts and wards in 19 of the 28 cities and towns of 25,000 or more, from each one's own map, joined to the City card's roster), **Tribal Government** (`tribal-government`, the Census's tribal land, joined to the government that holds it) and **Voting Precinct** (`voting-precinct`, 2,222 precincts in 19 of the 64 counties, from each county's own map).

**COVERAGE IS ONE TIER, THE WHOLE STATE.** Every county is answered by every layer but Voting Precinct, which draws 19 of the 64, so
`metro-outline.json` is the state outline and the wash has no lighter band (`coverage_key` with
`outside` and `edge` only). `co/scripts/build_metro_outline.py --check` holds it to 64
INSIDE anchors, one per county, and 16 OUTSIDE anchors over the state line and offshore.

**THE CONGRESSIONAL MAP COMES FROM TIGERweb LAYER 0 (THE 120TH CONGRESS), WHICH IN COLORADO IS
THE SAME MAP AS LAYER 4.** Measured 2026-11-12, layer 0 and layer 4 (the 119th Congress's) carry the
same 8 districts, every intersection-over-union 1.0, so layer 0 is right before and after
3 January 2027. `co/scripts/build_legislative_boundaries.py` refuses if the two stop matching before
that date, and refuses on or after 3 January 2029 so a person reads which map the 2028 election used
before anything is drawn.

**THE TWO CHAMBERS ARE TIGERweb's 2026 STATE LEGISLATIVE DISTRICTS (layers 1 and 2).**
Measured 2026-11-12 against the 2024 vintage (layers 5 and 6): every district in both chambers identical (intersection-over-union 1.0). The builder refuses if a layer's name changes, since TIGERweb renumbers its
layers when a vintage rolls, and there is no nesting rule between the chambers (a House district's largest share inside one Senate district is as low as 0.41 of its area), so each map is simplified on its own, Douglas-Peucker at 5 m under an 8 m ceiling.

**THE LEGISLATORS COME FROM THE GENERAL ASSEMBLY'S OWN LEGISLATOR LIST** (`leg.colorado.gov/legislators`,
`co/scripts/build_co_legislature_roster.py`): one table, a row per member, giving the name, district,
party, Capitol telephone, e-mail address and page. Measured 2026-11-12 it held 102 rows for 100
seats, because two members who resigned stay listed with a note under the name beside the members
appointed to their seats; a row whose note says the member resigned is not read, and any other note
stops the build for a person to read. The page's footer prints the Capitol's address, which every
member's own page prints too, so it is carried above the member's Capitol telephone. The e-mail
address is the one the General Assembly prints: 100 of the 102 were at coleg.gov, and the other two
(one at gmail.com, one at senate.co.com) are carried as printed under the fleet's rule of
2026-10-17. robots.txt read 2026-11-12: its `*` group disallows admin and file-download paths and
the calendars and journals, `/legislators` is allowed, and no Crawl-delay is stated.

**MOST OF COLORADO IS IN NO CITY OR TOWN.** The **City or Town** layer is TIGERweb's
incorporated places (layer 4): 273 records, 197 towns, 75 cities and the town of Bonanza, which the
Census records as an inactive government, about 2% of the state's land (measured 2026-11-12). An
empty card says the point is outside every city and town and that the county is the local
government there. **DENVER AND BROOMFIELD ARE EACH A CITY AND A COUNTY IN ONE GOVERNMENT**, run by
an elected mayor and city council, and both their County and City cards say so; the City card names them.

**THE SCHOOL LAYER IS ONE TILING.** TIGER holds 178 unified districts for Colorado and nothing on
its elementary or secondary layers (measured 2026-11-12), so those two layers are not drawn. No
school board member is named yet (gap `co-school-board-members`).

**THE COUNTY CARD NAMES EVERY COUNTY'S BOARD OF COMMISSIONERS** (since 2026-12-01, on Adam's
"County boards, names now" of 2026-11-30): 196 seats in the 62 counties outside Denver and Broomfield,
each written down from the county's own page and proved against it by
`co/scripts/build_co_county_commissioners.py` through the shared council module
(`co/data/app/co-county-commissioners.json`). Twenty-six pages refuse this project's reader (twenty
on the state's `<county>.colorado.gov` platform with HTTP 403, Arapahoe's robots.txt disallowing
every client, four more with HTTP 403 and Ouray's resetting the connection), so they were read once by
hand in Adam's Chrome and are kept as excerpts in `co/data/source/councils/`. Cheyenne County has no
website that was found, so its names come from the Secretary of State's 2024 Biennial Abstract (June
2025); that directory was not used elsewhere because 7 of its seats in the first 29 counties checked
had changed hands. Where a county's page says the whole county elects its commissioners (25 counties,
and two of Weld's five) the seat says so; in 33 more the state's audit files show it (below); only San
Juan's card says the page does not say (gap `co-commission-district-maps`). Denver and Broomfield have no board; the City card names their
councils. The winners of 3 November 2026 take office in January 2027, which the card says. The other
county officers, such as the clerk and recorder and the sheriff, are not named (gap
`co-county-officials`).

**ONLY EL PASO, ARAPAHOE AND WELD ELECT COMMISSIONERS BY DISTRICT, AND THE COUNTY COMMISSION DISTRICT
LAYER DRAWS THEM** (`county-commissioner`, since 2026-12-03). The Secretary of State's risk-limiting
audit files of the 3 November 2026 general carry every county commissioner race with its votes (kept as
`co/data/source/councils/co-2026-general-commissioner-races.txt`): in those three counties each district
race drew 15% to 25% as many votes as the U.S. Senate race, and in every other county with a 2026 race
the commissioner race was on exactly as many ballot cards as the race for sheriff, which every voter had
(60% or more of the Senate votes; an uncontested race draws fewer), so the whole county votes, which the
card now says in the 33 counties whose own page does not (only San Juan had no race). Each county's own map is
drawn, built by `co/scripts/build_co_commission_districts.py` through `scripts/city_ward_maps.py` with
the county outlines and the census check Alabama's uses (Douglas-Peucker at 4 m), cache-first as
`co-commission-districts.json` (13 districts). **EL PASO'S MAP IS READ FROM ITS WEB MAP ON ARCGIS
ONLINE, ONE LAYER PER DISTRICT**, because the copy on the county's own server forbids reproduction;
Weld's two at-large seats are elected by the whole county. Whether to draw the districts that a whole
county votes for is Adam's choice, pending on 2026-12-03. The quarterly re-read is a row in `WATCH.md`.

**THE CITY CARD NAMES THE MAYOR AND COUNCIL OF THE 28 CITIES AND TOWNS OF 25,000 PEOPLE OR MORE, AND
THE CITY COUNCIL DISTRICT LAYER DRAWS THE DISTRICTS AND WARDS OF NINETEEN** (since 2026-11-28). No
state office lists any city's officials, so each city's or town's own pages are written down in
`co/data/source/co-city-council-seats.json` and proved against those pages on every build by
`co/scripts/build_co_city_councils.py` through `scripts/city_councils.py`: 235 seats, Denver's and
Broomfield's among them, shipped network-first as `co-city-councils.json`. Every seat says whether its
ward's or district's voters or the whole city elect it, and the builder's docstring quotes what shows
it for each city. Loveland's and Englewood's pages refuse every client this project has (HTTP 403),
and Fountain's robots.txt disallows every path when served to a browser's headers, so each was read
once by hand in Adam's Chrome and is kept as a dated excerpt in `co/data/source/councils/`; Arvada's,
Castle Rock's, Windsor's and Wheat Ridge's are read with the pinned Chrome headers, the one client
their hosts serve (`user-agent-measurements.json`). `co/scripts/build_co_city_wards.py` through
`scripts/city_ward_maps.py` builds `co-city-wards.json` (90 districts and wards) from nineteen cities'
and towns' own layers, Fort Collins's and Pueblo's merged from their precincts, each held to the
Census outline of its city. Commerce City, Northglenn, Englewood and Windsor elect by ward or district
and are not drawn (`UNDRAWN` in the councils builder says why); Westminster, Boulder, Grand Junction,
Parker and Lafayette elect every member by the whole city. `watch-city-council-pages.yml` re-reads the
pages weekly; `WATCH.md` carries the hand-read pages, the re-reads owed in December and the ward maps.
The rest of Colorado's cities and towns stay in gap `co-municipal-officeholders`.

**TRIBAL GOVERNMENT DRAWS THE LAND OF THE TWO UTE TRIBES AND NAMES NO COUNCIL YET**
(`tribal-areas.json`, since 2026-11-13). The Census keeps two reservations in Colorado, the Southern
Ute Reservation (about 2,759 km2) and the Ute Mountain Reservation, 80.5% of which (about 1,854 km2)
is in Colorado and the rest in New Mexico and Utah, measured 2026-11-12 with
`scripts/tribal_areas.py --report Colorado`. Both are drawn, the Ute Mountain whole across the state
line, each joined in `data/tribal-government-join.json` to the government the Bureau of Indian
Affairs lists for it, seated in Ignacio and Towaoc. The Bureau lists no website for either tribe, so
neither card links one, and each says so. No council is carried yet (`ROSTER_NOT_SOUGHT` in
`scripts/build_tribal_areas.py`), recorded in gap `co-tribal-government`.

**THE CENSUS COUNTY DIVISION LAYER DRAWS ALL 209 OF COLORADO'S COUNTY SUBDIVISIONS, AND THE CARD
SAYS THEY GOVERN NOBODY** (`county-subdivision`, since 2026-11-27, under the County layer, the done
standard's level 14). Every one is a census county division (LSADC 22, FUNCSTAT S, measured that
day): an area the Census Bureau draws to report its counts. The layer is Oklahoma's, drawn from a
tile archive mirrored from TIGERweb's layer 1. The card names the division without TIGER's "CCD",
names its county, and says no one is elected from it and that Colorado has no township governments,
so outside a city or town the county governs.

**THE COURT LAYER DRAWS COLORADO'S 23 JUDICIAL DISTRICTS AND NAMES THEIR JUDGES**
(`co-judicial-district`, since 2026-11-27). Each district is whole counties, dissolved from
`state-counties.json` by `scripts/build_state_courts.py` from the Judicial Branch's list of trial
courts by district; the Judges and Staff page of every county's court names the district judges
(208, read 2026-11-27), kept as a dated excerpt in `data/source/courts/co-courts.txt` and shipped
network-first as `co-district-judges.json`. The pages are accordion sections over contact cards, and
the section decides who is kept, because some cards print no title. Denver's juvenile and probate
judges are kept in the 2nd district; county court judges, magistrates and Denver County Court (whose
judges the mayor appoints) are not. The Governor appoints, and the district's voters retain each
judge for six-year terms (the Judicial Branch's nominating commissions page). No job refreshes the
names; the monthly re-read is a row in `WATCH.md`.

**THE VOTING PRECINCT LAYER DRAWS 19 OF THE 64 COUNTIES, EACH FROM THE COUNTY'S OWN MAP**
(`voting-precinct`, since 2026-11-29, on Adam's "Every county" of that day). Each county clerk and
recorder sets the county's precincts and no state office publishes one map of them, so
`co/scripts/build_co_precincts.py` reads the layer each county publishes through the fleet module
`scripts/statewide_precincts.py` and its `CountyLayers` fetcher: El Paso (339), Denver (301),
Jefferson (298 precincts in 302 records), Adams (283), Douglas (216), Weld (198), Boulder (193),
Pueblo (152), Mesa (67), Broomfield (58), Garfield (27), Summit (20), Routt (19), Teller (13), Pitkin
(12), Archuleta (8), Saguache (7, from the San Luis Valley GIS/GPS Authority), Gilpin (6) and Ouray
(5), 2,222 in all, where 71.9% of Coloradans lived in 2020. Jefferson, Boulder, Weld and Broomfield
number their precincts with the state's ten-digit precinct number, and the card prints each number as
the county writes it. Broomfield's three records numbered 0000000000, with no one living in them, are
not read. The counties' maps reach past their lines (Pitkin's by 22 km2), so each precinct is cut to
its county's Census outline (`clip_to_county`), the 237 overlaps inside a county are resolved and the
drawn lines are trimmed (`trim_drawn`). Douglas-Peucker at 4 m (4.4 MB, 0.99 MB gzipped). Census 2020
blocks put 110 people in narrow strips along the edges of Jefferson (77), Gilpin (12), Boulder (11)
and Teller (10), where the county's map stops short of the Census line, in no precinct. The card
prints whose map it is and the date the county last edited its layer where the layer gives one, and
links the Secretary of State's where-and-how-to-vote page. Not drawn: Arapahoe's and Larimer's maps
sit on servers whose robots.txt disallows this project's reader, Elbert's terms forbid copying its
map, San Miguel's and Lake's layers predate the 2021 redrawing, and no map was found from the other
counties (gap `co-precincts`); a point there gets the empty card, which says which counties the map
draws. The quarterly re-check is in `WATCH.md`.

**THE ZIP LAYER HIDES OUTSIDE COLORADO.** A ZCTA carries no state field, so over the line the
live service answers with a neighbouring state's ZIP. The coverage test reads the shipped outline,
and the smoke test asserts both halves.

**NO LAYER SENDS A READER'S POINT TO A SERVER.** The precinct layer answers from its pre-built file,
and the three TIGERweb fabric layers from same-origin tile archives (`scripts/mirror_tiger_tiles.py`, refreshed by `update-tiger-tiles.yml`);
their point query runs only when an archive cannot be read.

**THE STATEWIDE OFFICIALS LINE** names the five officers Colorado elects statewide (the governor,
lieutenant governor, attorney general, secretary of state and state treasurer) and both U.S.
senators, from `co/data/source/statewide-officials.source.json` through
`scripts/build_statewide_officials.py`. Several officers' own sites answered this project's token
with HTTP 403 and served the browser client, which the seed records host by host. The attorney
general's site answered its robots.txt request with HTTP 202, an access control rather than a
document, so it is linked and never read; the state's home page, which lists every statewide
officer, is read instead. The at-large members of the University of Colorado's Board of Regents and
of the State Board of Education are elected statewide too and are not listed yet.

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

- Metro: Colorado (`colorado`) — https://districtry.com/co/
- Geocoders: address Photon (Colorado-bounded type-ahead); unbounded Photon (whole-coverage, sibling-instance lookup); POI Nominatim (office-address pin lookup, Colorado-bounded, serial >=1s queue)
- Ground truth: 39.73924,-104.98480 (Colorado State Capitol, 200 East Colfax Avenue, Denver) → county Denver County; us-house 1; co-senate 31; co-house 6; co-judicial-district 2nd Judicial District; voting-precinct Precinct 604. Negative point 41.15000,-105.90000 (Albany County, Wyoming, about 17 km north of the Colorado line west of Laramie — outside Colorado and inside permalink_gate, so the app answers a selection there and every shipped layer correctly returns nothing. Measured 2026-11-12: TIGERweb's state layer names Wyoming here (control: the State Capitol returns Colorado), and none of the state's shipped boundary files contains it. WYOMING'S OUTLINE HAS COVERED THIS POINT SINCE THE CHANGE THAT PUBLISHED WYOMING (batch 4 of the state-level launch, written 2026-11-12), which found it inside Wyoming's outline in fleet-outlines.json and no other, AND THE POINT STAYS: measured that day on a 0.05-degree grid, no ground in this app's gate lies more than 2 km from every outline in fleet-outlines.json, so there is nowhere left to move it to. It is still outside Colorado and outside every shipped boundary file, which is all the checks that boot on it or select it ask, and a selection the app makes itself never leaves; the click that had to stay here became a Wyoming routing case in the same change, and the click-stays-here check went with it, the way Kentucky's and Tennessee's points stayed put once every neighbour was served.).
- Layers: 16 registered (political 7, safety 2, schools 1, geography 6); `registerLayer(` floor 10. Debug namespace `window.ColoradoExplorer`.
- Scheduled workflows: `update-co-congress-roster.yml` (Mon 22:19 UTC); `update-co-legislature-roster.yml` (Tue 22:19 UTC); `co-validate-sources.yml` (1st of month 23:19 UTC).
- Source registry: `co/scripts/validate_sources.py` (machine-checked monthly)
<!-- ==== GENERATED:END metro-facts ==== -->

## Running & testing

```bash
# From the REPO ROOT — one server, every instance:
python3 -m http.server 8000    # then open http://localhost:8000/co/

# Behaviour gate (real Chromium boot via Playwright) — the main test:
npm install playwright@1.56.1 && npx playwright install --with-deps chromium
BASE_URL=http://localhost:8000/co/ node co/scripts/smoke_test.mjs

# Static gate (run after any data/app regeneration or app edit):
python3 co/scripts/validate_index.py co/index.html

# Coverage-wash gate (anchors + envelopes, offline against the shipped file):
python3 co/scripts/build_metro_outline.py --check

# Generated-region gate: per-instance facts live ONCE in co/metro-worksheet.json;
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
which vendors Leaflet into `co/scripts/vendor/leaflet/` (gitignored);
`co/scripts/smoke_test.mjs` serves it same-origin. Production reaches the CDN directly; CI runs the
same script.

## Architecture: stable core + pluggable layer modules

The metro-agnostic engine inside `index.html` is fenced with
`/* ==== ENGINE:BEGIN <name> ==== */ … ENGINE:END` markers and is **composed from the single
copy under the repo root's `engine/`** by `scripts/compose_app.py` — there is no release
channel and no per-instance copy to drift. **Never edit inside an ENGINE fence in this file** —
edit the block under `engine/` (when the change is right for every instance) and recompose.
Everything Colorado-specific lives in the `METRO:BEGIN config` block (worksheet-generated)
and this instance's own module code, between the `chamber-factory` and `hover-explorer` fences.

A layer module is registered via `registerLayer({ id, group, label, overlay, query, render })`;
the three chamber layers use the fenced factory helper `registerIlgaChamber` (which renders a vacancy record as a vacant seat with its reason and source), the County and municipality cards are bespoke `registerLayer` blocks, the school layer `registerPolygonLayer`, and the three nearest-N layers `registerNearestPointLayer`. Two invariants pervade the
code: the **stale-async guard** (`if (seq !== state.sequence) return;` after every await) and
**per-layer failure isolation** (a layer's failure shows a Retry inside its own card, never breaks
the others).

**Honesty rules (non-negotiable):** officeholder data is never guessed — where no verifiable
roster source exists, cards say who is not named instead of inventing a name. The chamber cards
degrade to the district + the chamber's own member list on a roster miss, and a vacant or unlisted
seat says so with the day it was read; the County and school district cards carry no roster, nor
does the municipality card outside the 28 cities and towns of 25,000 or more, and each **says so on
the card**. External strings always render through
`sanitize()`/`textContent`. Roster refreshes always land as PRs for review — never as direct commits
to main.

## Data pipeline

Pre-built layers ship as same-origin `data/app/` files, all rebuilt from a live fetch by an
operator script: `metro-outline.json` (the whole-state outline for the coverage wash,
`co/scripts/build_metro_outline.py`), `state-counties.json` (`co/scripts/build_state_counties.py`),
and `congress-districts.json`, `co-senate-districts.json` and `co-house-districts.json`
(`co/scripts/build_legislative_boundaries.py` — Douglas-Peucker at 5 m, each map on its own, refused unless the 2,000-random-point agreement gate and the 8 m fidelity ceiling both pass). The
TIGERweb fabric layers draw from tile archives under `data/app/tiles/`, mirrored by
`scripts/mirror_tiger_tiles.py`. The compare screen counts people from Census 2020 blocks under
`data/app/population/` (`scripts/build_block_population.py --instance co`; 99,899 populated
blocks holding all 5,773,714 people the 2020 census counted in Colorado). All three maps are held to that count; the worst districts are +0.011% (congress), +4.568% (Senate) and +3.234% (House) of the raw-census ideal. The ZIP
search reads `zip-index.json` (`scripts/build_zip_index.mjs`, 525 ZIP codes). Rosters:
`congress-roster.json` (`co/scripts/build_congress_roster.py`, from unitedstates/congress-legislators),
`co-senate-members.json` and `co-house-members.json` (`co/scripts/build_co_legislature_roster.py`) — count-guarded,
refreshed weekly by CI as reviewed PRs — and `statewide-officials.json`
(`scripts/build_statewide_officials.py`, from `co/data/source/statewide-officials.source.json`).
`scripts/validate_chamber_rosters.py` holds both chamber files to one record per seat.

robots.txt is read before the first fetch through `scripts/robots_policy.py`, with the same client
the fetches send, and a stated Crawl-delay is honoured.

## Growing this instance

A new layer or county-level concept follows the repo's `docs/EXPANSION_GUIDE.md`. The working
order it teaches: prove the source first (a live fetch you performed), ship the boundary and its
officeholder sourcing in the same change, floor every scraped count, and record what a publisher
does NOT publish rather than guessing. When a layer ships, its row in `co/metro-worksheet.json`
(`layers[]`, with a `source` block) is what puts it on the sources page and in every gate — a
layer cannot ship without a provenance row. Extend `LAYER_SIDEBAR_RANK` and `WATCH.md` in the
same change.
