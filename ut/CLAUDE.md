# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

districtry Utah: a single-file, dependency-light web app. Click a point in Utah
(or search an address) and it reports every civic district containing that point and who
represents you there. It serves at **districtry.com/ut/** as a folder of the consolidated
districtry repo, following the Missouri shape (`docs/EXPANSION_GUIDE.md` Part 2). It is the
seventh state of batch 3 of the state-level launch Adam asked for on 2026-11-10 (Massachusetts, Colorado, Maryland, Alabama, Oregon, Connecticut, Utah, Kansas),
in his chosen order: built dark, with the deploy excluding `ut/**`, and opened with the rest of its
batch in one go-live change on Adam's own "merge", which narrowed that exclude, added its
`metros.json` entry and gave it a `layer-concepts.json` column.

**The layers** draw their shapes from the Census Bureau and name people from a national roster
or the Legislature's own data: **County** (`county`, all 29, Census TIGERweb, the state outline the coverage wash covers), **U.S. House** (4 districts, TIGERweb geometry joined to the public-domain unitedstates/congress-legislators roster), **Utah Senate** and **Utah House** (29 and 75 districts, TIGERweb's 2026 state legislative districts joined to the Legislature's own member file), the TIGERweb fabric drawn from mirrored tile archives — **City or Town** (`municipality`, 255 incorporated places, its card naming the mayor and council of the 38 of 25,000 people or more), **School District** (41) and **ZIP Code** — three nearest-N layers from the USGS National Map (**Police Station**, **Fire & EMS Station**, **Post Office**), **Voting Precinct** (`voting-precinct`, 3,331 ballot areas from the state's voter database), **City Council District** (`city-ward`, 80 districts in 17 of the 38 cities and metro townships of 25,000 or more, from each one's own map, joined to the City card's roster) and **Tribal Government** (`tribal-government`, the Census's tribal land, joined to the government that holds it).

**COVERAGE IS ONE TIER, THE WHOLE STATE.** Every county is answered by every layer, so
`metro-outline.json` is the state outline and the wash has no lighter band (`coverage_key` with
`outside` and `edge` only). `ut/scripts/build_metro_outline.py --check` holds it to 29
INSIDE anchors, one per county, and 14 OUTSIDE anchors over the state line and offshore.

**THE CONGRESSIONAL MAP IS THE ONE THE SITTING MEMBERS WERE ELECTED FROM: SINCE 3 JANUARY 2027,
TIGERweb LAYER 0 (THE 120TH CONGRESS).** Utah's map changed for the November 2026 election, and the
members elected from the new one took office that day. Until then the app drew layer 4, the
119th Congress's map, which the members then sitting were elected from in 2024. All 4
districts differ between the two (District 2 at an intersection-over-union of 0.008, District 1
at 0.010, District 4 at 0.148 and District 3 at 0.553; measured 2026-11-12), so the two are not
interchangeable. The Census Bureau's block file for the 120th Congress gives all 46,792 of Utah's populated 2020 blocks the district the
shipped file gives (measured 2026-11-16 by `scripts/check_congress_block_file.py`).
`ut/scripts/build_legislative_boundaries.py` refuses to build the layer on or after
3 January 2029, when the members elected in November 2028 take office, until a person has
re-read which map that election used (`ut/WATCH.md`).

**THE TWO CHAMBERS ARE TIGERweb's 2026 STATE LEGISLATIVE DISTRICTS (layers 1 and 2).**
Measured 2026-11-12 against the 2024 vintage (layers 5 and 6): 27 of the 29 Senate districts identical and two different by slivers (District 8 at an intersection-over-union of 0.9974 and District 10 at 0.9987), and 73 of the 75 House districts identical while two differ (District 20 at 0.9889 and District 21 at 0.9981). The newer vintage is drawn. The builder refuses if a layer's name changes, since TIGERweb renumbers its
layers when a vintage rolls, and there is no nesting rule between the chambers (a House district's largest share inside one Senate district is as low as 0.38 of its area), so each map is simplified on its own, Douglas-Peucker at 5 m under an 8 m ceiling.

**THE LEGISLATORS COME FROM THE LEGISLATURE'S OWN MEMBER FILE** (`le.utah.gov/data/legislators.json`,
the file the Senate's and House's own member pages read, `ut/scripts/build_ut_legislature_roster.py`):
each member's name, party, e-mail address at le.utah.gov, page, and up to three telephones the file
prints beside them (cell, work and home), which ship with their labels under the fleet's rule of
2026-10-17; one number printed under several labels ships once with every label. Measured
2026-11-12: all 29 senators and 74 of the 75 House seats; House District 16 had no record, so its
card says no member is listed and gives the date. The party letter F is the Forward Party, which the
Senate's own page prints for the one senator carrying it. **EACH RECORD ALSO CARRIES AN `address`,
WHICH IS THE MEMBER'S HOME OR POST-OFFICE BOX, AND IT IS NEVER READ.** robots.txt read 2026-11-12:
its `*` group disallows `/ASP/`, `/asp/`, `/JSP/`, `/RSS/`, `/includes/`, `/templates/` and three
`/lfa/` paths and states a Crawl-delay of 10, which the shared `HostPacer` honours; `/data/` is
allowed. No path under the disallowed ones is ever fetched.

**MOST OF UTAH IS IN NO CITY OR TOWN.** The **City or Town** layer is TIGERweb's incorporated
places (layer 4): 255 records, 152 cities and 103 towns, every one an active government, about 3%
of the state's land (measured 2026-11-12). An empty card says the point is outside every city and
town and that the county is the local government there.

**THE SCHOOL LAYER IS ONE TILING.** TIGER holds 41 unified districts for Utah (county districts
and city districts) and nothing on its elementary or secondary layers (measured 2026-11-12), so
those two layers are not drawn. No school board member is named yet (gap `ut-school-board-members`).

**THE COUNTY CARD NAMES EVERY COUNTY'S COMMISSION OR COUNCIL SINCE 2026-12-01** (29 counties, 111
seats: a three-member commission in 22, Grand's commission of seven, and councils in Cache, Morgan, Salt
Lake, Summit, Tooele and Wasatch). `data/source/ut-county-commission-seats.json` writes them down by hand
from each county's own page, and `ut/scripts/build_ut_county_commissioners.py`, through the fleet module
(`scripts/city_councils.py`, with its `units` and `unknown_by` options, as Nevada's), re-reads every page on
each build and refuses to write unless every name is on its page. Cache's and Juab's sites moved
(cachecounty.gov, juabcounty.gov; the builder's docstring). **WHO ELECTS EACH SEAT**: Grand's and Salt
Lake's district members by one district's voters, drawn (below); the
at-large members and every member in Daggett, Summit, Uintah and Weber by the whole county, as their pages
say; elsewhere the page does not say, the seat carries `by: "unknown"`, and the card says so rather than
"the whole county". No Utah statute was read for this. The winners of 3 November 2026 take office in
January 2027 (a `WATCH.md` row), and the card says names change then. Salt Lake County's mayor, Cache
County's executive and the counties' other elected officers are not named (gap `ut-county-officials`).
Per-county pages: `county-government/`, with `county-government.html`.

**THE COUNTY COMMISSION DISTRICT LAYER DRAWS SALT LAKE COUNTY'S SIX COUNCIL DISTRICTS AND GRAND COUNTY'S
FIVE COMMISSION DISTRICTS** (`county-commissioner`, since 2026-12-03), from the Salt Lake County Clerk's
layer and Grand County's own 2022 voting districts layer, both on ArcGIS Online with no licence text (the
other Salt Lake council layers carry members' names and e-mail and are not read), built by
`ut/scripts/build_ut_commission_districts.py` through `scripts/city_ward_maps.py` with the county outline
and 2020 census checks Nevada's and Colorado's use (Salt Lake 1.02% apart, Grand 5.95%; Douglas-Peucker at
4 m), cache-first as `ut-commission-districts.json` (11 districts). Grand's server copy of the same map
(`gis.grandcountyutah.net:6443`) reset the connection on robots.txt, so the hosted copy is read, and the
county's 2022 precinct layer merged by district matches it exactly. Morgan, Tooele, Wasatch and Cache name
districts or regions, but their pages do not say whether a district's own voters elect its member, so
they are not drawn. The quarterly re-read is a row in `WATCH.md`.

**THE CITY CARD NAMES THE MAYOR AND COUNCIL OF THE 38 CITIES AND METRO TOWNSHIPS OF 25,000 PEOPLE OR
MORE, AND THE CITY COUNCIL DISTRICT LAYER DRAWS THE DISTRICTS OF SEVENTEEN** (since 2026-11-28). No
state office lists any city's officials, so each city's own pages are written down in
`ut/data/source/ut-city-council-seats.json` and proved against those pages on every build by
`ut/scripts/build_ut_city_councils.py` through `scripts/city_councils.py`: 237 seats, shipped
network-first as `ut-city-councils.json`. Every seat says whether its district's voters or the whole
city elect it, and the builder's docstring quotes what shows it for each city, beside Utah Code
10-3-205.5 (officers at large unless an ordinance elects council members by district). Kearns and
Magna are metro townships in the Census's 2020 list; Magna's page names no mayor, so its card names
the five council members. Cottonwood Heights' and Taylorsville's sites refuse every client this
project has (HTTP 403), so their pages were read once by hand in Adam's Chrome and are kept as dated
excerpts in `ut/data/source/councils/`; Provo's are read with the pinned Chrome headers, the one
client its host serves (`user-agent-measurements.json`); Sandy's fill themselves in and are read
through their own feed (`ut/scripts/sandy_council_feed.py`, with the key the page gives every
visitor, never written down). `ut/scripts/build_ut_city_wards.py` through
`scripts/city_ward_maps.py` builds `ut-city-wards.json` (80 districts) from seventeen cities' own
layers, Kearns's and Magna's from the Greater Salt Lake Municipal Services District, each held to the
Census outline of its city. West Valley City elects by district and is not drawn (`UNDRAWN` in the
councils builder says why); the other twenty elect every member by the whole city.
`watch-city-council-pages.yml` re-reads the pages weekly; `WATCH.md` carries the hand-read pages,
Kaysville's mayor after 1 January 2027 and the district maps. The rest of Utah's cities and towns stay
in gap `ut-municipal-officeholders`.

**TRIBAL GOVERNMENT DRAWS THE LAND OF SEVEN NATIONS AND NAMES TWO NATIONS' COUNCILS** (`tribal-areas.json`,
since 2026-11-13). The Census keeps seven reservations in Utah (the largest the Uintah and Ouray
Reservation, about 17,671 km2) and two off-reservation trust lands, measured 2026-11-12 with
`scripts/tribal_areas.py --report Utah`, and all nine pieces are drawn, each joined in
`data/tribal-government-join.json` to the government the Bureau of Indian Affairs lists for it.
Three reservations cross the state line and are drawn whole: the Navajo Nation's (8.9% of it in
Utah, about 5,189 km2), seated in Window Rock, Arizona, whose card names the nine tribal
subdivisions the Census draws on its Utah ground; the Goshute (42% in Utah); and the Ute Mountain
(1.3% in Utah), seated in Towaoc, Colorado. The Bureau lists no office town for the Confederated
Tribes of the Goshute Reservation, so its card gives the one the tribe's own site gives, Ibapah,
says where it came from, and links that site, as Nevada's card for the same land does
(`seatFromNation`). Drawn whole, the Navajo Nation made the file 2.17 MB, so the land goes through
one Douglas-Peucker run at 3 m, Arizona's setting, and is 915 KB (240 KB gzipped), the worst stray
3.3 m against a 25 m ceiling (`SIMPLIFY` in `scripts/build_tribal_areas.py`). The Goshute tribes' and the Navajo Nation's cards name their councils, read 2026-11-13 for their
Nevada and Arizona land; the other nations are not carried yet (`ROSTER_NOT_SOUGHT`), recorded in
gap `ut-tribal-government`.

**THE CENSUS COUNTY DIVISION LAYER DRAWS ALL 93 OF UTAH'S COUNTY SUBDIVISIONS, AND THE CARD SAYS
THEY GOVERN NOBODY** (`county-subdivision`, since 2026-11-27, under the County layer, the done
standard's level 14). Every one is a census county division (LSADC 22, FUNCSTAT S, measured that
day): an area the Census Bureau draws to report its counts. The layer is Oklahoma's, drawn from a
tile archive mirrored from TIGERweb's layer 1. The card names the division without TIGER's "CCD",
names its county, and says no one is elected from it and that Utah has no township governments, so
outside a city or town the county governs.

**THE VOTING PRECINCT LAYER DRAWS THE 3,331 BALLOT AREAS IN THE STATE'S VOTER DATABASE**
(`voting-precinct`, since 2026-11-29). The Lieutenant Governor's Office of Elections loads every
county's precinct and subprecinct map into VISTA, the statewide voter database, and the Utah
Geospatial Resource Center publishes it as one layer, VistaBallotAreas (3,341 records in all 29
counties, measured 2026-11-29). Where a district line crosses a precinct the county splits it into
subprecincts, one per ballot, so the layer holds 3,331 ballot areas in 2,783 precincts, and the card
names the precinct, the ballot area and the date the county's map took effect in VISTA. Ten records
are further pieces of an area already read (six areas in Wasatch County, one in Weber) and are
joined. The layer overlaps itself: Summit County's 22DVS:30 and Wasatch County's 26-330 and 26-331
overlap by 1.13 km2 along the county line, and six pairs inside one county by 17 m2, so the shared
`statewide_precincts.resolve_overlaps` (Virginia's) gives each overlap to one area and the build
stops if the counts change. Pre-built by `ut/scripts/build_ut_precincts.py` through the fleet module
`scripts/statewide_precincts.py` at Douglas-Peucker 4 m (7.7 MB, 1.88 MB gzipped), so a click is
answered from the file; the card links the state's where-to-vote lookup. The quarterly re-check is
in `WATCH.md`.

**THE COURT LAYER DRAWS UTAH'S 8 JUDICIAL DISTRICTS AND NAMES THEIR JUDGES**
(`ut-judicial-district`, since 2026-11-27). Each district is whole counties, dissolved from
`state-counties.json` by `scripts/build_state_courts.py` from the courts' map of judicial districts;
the courts' page of district court judges names them (80, read 2026-11-27), kept as a dated excerpt
in `data/source/courts/ut-courts.txt` and shipped network-first as `ut-district-judges.json`. The
page prints every name in capitals: the builder re-cases them and stops on a part no rule re-cases
(Mc, Van and the like) unless `UT_SPELLED` holds the name as a government page spells it. Court
commissioners are on the same page and are not kept. The Governor appoints, the Senate approves, and
the district's voters retain each judge every six years (Utah Constitution, Article VIII, sections 8
and 9). No job refreshes the names; the monthly re-read is a row in `WATCH.md`.

**THE ZIP LAYER HIDES OUTSIDE UTAH.** A ZCTA carries no state field, so over the line the
live service answers with a neighbouring state's ZIP. The coverage test reads the shipped outline,
and the smoke test asserts both halves.

**NO LAYER SENDS A READER'S POINT TO A SERVER.** The precinct layer answers from its pre-built
file, and the three TIGERweb fabric layers from
same-origin tile archives (`scripts/mirror_tiger_tiles.py`, refreshed by `update-tiger-tiles.yml`);
their point query runs only when an archive cannot be read.

**THE STATEWIDE OFFICIALS LINE** names the five officers Utah elects statewide (the governor,
lieutenant governor, attorney general, state auditor and state treasurer) and both U.S. senators,
from `ut/data/source/statewide-officials.source.json` through `scripts/build_statewide_officials.py`.
Utah has no secretary of state; the lieutenant governor oversees its elections.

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

- Metro: Utah (`utah`) — https://districtry.com/ut/
- Geocoders: address Photon (Utah-bounded type-ahead); unbounded Photon (whole-coverage, sibling-instance lookup); POI Nominatim (office-address pin lookup, Utah-bounded, serial >=1s queue)
- Ground truth: 40.77749,-111.88800 (Utah State Capitol, 350 State Street, Salt Lake City, Salt Lake County) → county Salt Lake County; us-house 1; ut-senate 8; ut-house 22; ut-judicial-district 3rd Judicial District; voting-precinct Precinct SLC008. Negative point 41.45000,-110.90000 (Uinta County, Wyoming, north of Evanston and about 12 km east of the Utah line — outside Utah and inside permalink_gate, so the app answers a selection there and every shipped layer correctly returns nothing. Measured 2026-11-12: TIGERweb's state layer names Wyoming here (control: the State Capitol returns Utah), and none of the state's shipped boundary files contains it. WYOMING'S OUTLINE HAS COVERED THIS POINT SINCE THE CHANGE THAT PUBLISHED WYOMING (batch 4 of the state-level launch, written 2026-11-12), which found it inside Wyoming's outline in fleet-outlines.json and no other, AND THE POINT STAYS: measured that day on a 0.05-degree grid, no ground in this app's gate lies more than 2 km from every outline in fleet-outlines.json, so there is nowhere left to move it to. It is still outside Utah and outside every shipped boundary file, which is all the checks that boot on it or select it ask, and a selection the app makes itself never leaves; the click that had to stay here became a Wyoming routing case in the same change, and the click-stays-here check went with it, the way Kentucky's and Tennessee's points stayed put once every neighbour was served.).
- Layers: 16 registered (political 7, safety 2, schools 1, geography 6); `registerLayer(` floor 10. Debug namespace `window.UtahExplorer`.
- Scheduled workflows: `update-ut-congress-roster.yml` (Mon 23:19 UTC); `update-ut-legislature-roster.yml` (Tue 23:19 UTC); `ut-validate-sources.yml` (1st of month 23:49 UTC).
- Source registry: `ut/scripts/validate_sources.py` (machine-checked monthly)
<!-- ==== GENERATED:END metro-facts ==== -->

## Running & testing

```bash
# From the REPO ROOT — one server, every instance:
python3 -m http.server 8000    # then open http://localhost:8000/ut/

# Behaviour gate (real Chromium boot via Playwright) — the main test:
npm install playwright@1.56.1 && npx playwright install --with-deps chromium
BASE_URL=http://localhost:8000/ut/ node ut/scripts/smoke_test.mjs

# Static gate (run after any data/app regeneration or app edit):
python3 ut/scripts/validate_index.py ut/index.html

# Coverage-wash gate (anchors + envelopes, offline against the shipped file):
python3 ut/scripts/build_metro_outline.py --check

# Generated-region gate: per-instance facts live ONCE in ut/metro-worksheet.json;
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
which vendors Leaflet into `ut/scripts/vendor/leaflet/` (gitignored);
`ut/scripts/smoke_test.mjs` serves it same-origin. Production reaches the CDN directly; CI runs the
same script.

## Architecture: stable core + pluggable layer modules

The metro-agnostic engine inside `index.html` is fenced with
`/* ==== ENGINE:BEGIN <name> ==== */ … ENGINE:END` markers and is **composed from the single
copy under the repo root's `engine/`** by `scripts/compose_app.py` — there is no release
channel and no per-instance copy to drift. **Never edit inside an ENGINE fence in this file** —
edit the block under `engine/` (when the change is right for every instance) and recompose.
Everything Utah-specific lives in the `METRO:BEGIN config` block (worksheet-generated)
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
does the municipality card outside the 38 cities and metro townships of 25,000 or more, and each
**says so on the card**. External strings always render through
`sanitize()`/`textContent`. Roster refreshes always land as PRs for review — never as direct commits
to main.

## Data pipeline

Pre-built layers ship as same-origin `data/app/` files, all rebuilt from a live fetch by an
operator script: `metro-outline.json` (the whole-state outline for the coverage wash,
`ut/scripts/build_metro_outline.py`), `state-counties.json` (`ut/scripts/build_state_counties.py`),
and `congress-districts.json`, `ut-senate-districts.json` and `ut-house-districts.json`
(`ut/scripts/build_legislative_boundaries.py` — Douglas-Peucker at 5 m, each map on its own, refused unless the 2,000-random-point agreement gate and the 8 m fidelity ceiling both pass). The
TIGERweb fabric layers draw from tile archives under `data/app/tiles/`, mirrored by
`scripts/mirror_tiger_tiles.py`. The compare screen counts people from Census 2020 blocks under
`data/app/population/` (`scripts/build_block_population.py --instance ut`; 46,792 populated
blocks holding all 3,271,616 people the 2020 census counted in Utah). All three maps are held to that count; the congressional map sits within 0.001% of its ideal, and the worst legislative districts are -1.880% (Senate) and -4.637% (House). The ZIP
search reads `zip-index.json` (`scripts/build_zip_index.mjs`, 299 ZIP codes). Rosters:
`congress-roster.json` (`ut/scripts/build_congress_roster.py`, from unitedstates/congress-legislators),
`ut-senate-members.json` and `ut-house-members.json` (`ut/scripts/build_ut_legislature_roster.py`) — count-guarded,
refreshed weekly by CI as reviewed PRs — and `statewide-officials.json`
(`scripts/build_statewide_officials.py`, from `ut/data/source/statewide-officials.source.json`).
`scripts/validate_chamber_rosters.py` holds both chamber files to one record per seat.

robots.txt is read before the first fetch through `scripts/robots_policy.py`, with the same client
the fetches send, and a stated Crawl-delay is honoured.

## Growing this instance

A new layer or county-level concept follows the repo's `docs/EXPANSION_GUIDE.md`. The working
order it teaches: prove the source first (a live fetch you performed), ship the boundary and its
officeholder sourcing in the same change, floor every scraped count, and record what a publisher
does NOT publish rather than guessing. When a layer ships, its row in `ut/metro-worksheet.json`
(`layers[]`, with a `source` block) is what puts it on the sources page and in every gate — a
layer cannot ship without a provenance row. Extend `LAYER_SIDEBAR_RANK` and `WATCH.md` in the
same change.
