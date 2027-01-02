# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

districtry Montana: a single-file, dependency-light web app. Click a point in Montana
(or search an address) and it reports every civic district containing that point and who
represents you there. It serves at **districtry.com/mt/** as a folder of the consolidated
districtry repo, following the Missouri shape (`docs/EXPANSION_GUIDE.md` Part 2). It is the
sixth state of batch 4, the last batch of the state-level launch Adam asked for on 2026-11-10
(New Mexico, Nebraska, Idaho, Hawaii, Maine, Montana, Rhode Island, South Dakota, North Dakota, Alaska, Vermont, Wyoming, Delaware), in his chosen order: built dark, with the deploy excluding `mt/**`, and opened with the rest
of its batch in one go-live change on Adam's own "merge", which narrowed that exclude, added its
`metros.json` entry and gave it a `layer-concepts.json` column. That change gave every one of the 50
states an app.

**The layers** draw their shapes from the Census Bureau and name people from a national roster
or Open States' export, because the Legislature's own data cannot yet say who sits today: **County** (`county`, all 56, Census TIGERweb, the state outline the coverage wash covers, naming each board of county commissioners but Butte-Silver Bow's from the Secretary of State's results), **U.S. House** (2 districts, TIGERweb geometry joined to the public-domain unitedstates/congress-legislators roster), **Montana Senate** and **Montana House** (50 and 100 districts, TIGERweb's 2026 state legislative districts joined to Open States' export of current legislators), **County Commissioner District** (`county-commissioner`, 20 districts in the six counties elected by district, from the State Library's map), the TIGERweb fabric drawn from mirrored tile archives — **City or Town** (`municipality`, 127 incorporated places, naming the mayor and council of the six cities of 25,000 people or more from each city's own pages), **City Council District** (`city-ward`, Billings' 5 wards, Missoula's 6 and Butte-Silver Bow's 12 commissioner districts, from each city's own map), **School District (Unified)**, **(Elementary)** and **(Secondary)** and **ZIP Code** — **Voting Precinct** (`voting-precinct`, 728 precincts from the State Library's statewide layer), **Conservation District** (`conservation-district`, 58 districts from the Department of Natural Resources and Conservation's map, naming each board's supervisors from its directory), three nearest-N layers from the USGS National Map (**Police Station**, **Fire & EMS Station**, **Post Office**) and **Tribal Government** (`tribal-government`, the Census's tribal land, joined to the government that holds it).

**COVERAGE IS ONE TIER, THE WHOLE STATE.** Every county is answered by every layer, so
`metro-outline.json` is the state outline and the wash has no lighter band (`coverage_key` with
`outside` and `edge` only). `mt/scripts/build_metro_outline.py --check` holds it to 56
INSIDE anchors, one per county, and 14 OUTSIDE anchors over the state line and offshore.

**THE CONGRESSIONAL MAP COMES FROM TIGERweb LAYER 0 (THE 120TH CONGRESS), WHICH IN MONTANA IS
THE SAME MAP AS LAYER 4.** Measured 2026-11-12, layer 0 and layer 4 (the 119th Congress's) carry the
same 2 districts, every intersection-over-union 1.0, so layer 0 is right before and after
3 January 2027. `mt/scripts/build_legislative_boundaries.py` refuses if the two stop matching before
that date, and refuses on or after 3 January 2029 so a person reads which map the 2028 election used
before anything is drawn.

**THE TWO CHAMBERS ARE TIGERweb's 2026 STATE LEGISLATIVE DISTRICTS (layers 1 and 2)**, 50 Senate and 100 House districts.
Measured 2026-11-12, every district in both chambers is the same as in TIGERweb's 2024 layers (5 and 6), intersection-over-union 1.0. The builder refuses if a layer's name changes, since TIGERweb renumbers its layers when a vintage
rolls. **THE TWO CHAMBERS NEST**: every Senate district is House districts 2N-1 and 2N, so both maps are simplified in one shared topology and every Senate vertex is a House vertex. `check_nesting` asks, with no tolerance,
that every Senate vertex is a House vertex, and `--check` runs it offline on the shipped files in CI; there
is no way to rebuild one chamber alone. Both are simplified with Douglas-Peucker at 5 m under an 8 m ceiling.

**THE LEGISLATURE'S OWN DATA CANNOT SAY WHO SITS TODAY, SO THE MEMBERS COME FROM OPEN STATES** (Adam's
choice of 2026-11-10: the legislature's own site first, Open States as the fall back). Measured
2026-11-12: the member directory at `legislators.legmt.gov` fills itself in from the Legislature's own
member data, and that data already carries the terms beginning in January for members re-elected on 3
November 2026 — 154 records for 150 seats, 58 of them Senate records for 50 seats, with end dates of
2028 and 2030 beside the records of the members they will succeed — so the sitting members cannot be
told from it; the older `leg.mt.gov` roster answered 403 to this project's client.
`mt/scripts/build_mt_legislature_roster.py` reads `data.openstates.org/people/current/mt.csv`, compiled
from the Legislature's own pages: that day it named all 50 senators and all 100 representatives of the
69th Legislature. From each row it carries the name, party, district, the e-mail address at legmt.gov (all
150) and the member's page on legislators.legmt.gov; not the district telephone, which Open States
carries for 54 members, and never the address columns. robots.txt read 2026-11-12: `data.openstates.org`
answered 403, which RFC 9309 §2.3.1.3 reads as no robots.txt.

**MOST OF MONTANA IS IN NO CITY OR TOWN.** The **City or Town** layer is TIGERweb's incorporated places
(layer 4): 127 records, 73 towns, 52 cities and the balances of Butte-Silver Bow and Anaconda-Deer Lodge
County, about 1% of the state's land (4,572.2 of 376,973.5 km2, measured 2026-11-12). An empty card says
the point is outside every city and town and that the county is the local government there. **BUTTE-SILVER
BOW AND ANACONDA-DEER LODGE ARE EACH A CITY AND A COUNTY IN ONE CONSOLIDATED GOVERNMENT**, and both cards
say so.

**THE SIX CITIES OF 25,000 PEOPLE OR MORE NAME THEIR MAYOR AND COUNCIL SINCE 2026-11-28**: Billings,
Missoula, Great Falls, Bozeman, Butte-Silver Bow and Helena (52 seats). `data/source/mt-city-council-seats.json`
writes them down by hand from each city's own pages, and `mt/scripts/build_mt_city_councils.py`, through
the fleet module `scripts/city_councils.py`, re-reads every page it cites on each build and refuses to
write unless every name is on its page; the builder's docstring says how each city elects and what shows
it. **WHO ELECTS EACH SEAT**: Billings' ten council members and Missoula's twelve are elected two by each
ward's voters, and Butte-Silver Bow's twelve commissioners one by each district's; the mayors of Billings
and Missoula and Butte-Silver Bow's **chief executive** (the seat label `Chief Executive`, which
`scripts/city_councils.py` carries as an office like a mayor's) are elected by the whole city. Great Falls,
Bozeman and Helena elect the mayor and every commissioner at large; Bozeman's mayor serves the first two
years of the term as deputy mayor. **BOZEMAN'S PAGE REFUSES THIS PROJECT'S READER** (HTTP 403) and was read
once by hand in Adam's Chrome (`data/source/councils/bozeman-2026-11-28.txt`); the card says so, and the
weekly job does not re-read it. **GREAT FALLS' NAMES COME FROM A MEETING JOURNAL**, because its commission
page names no one. A member's own e-mail address and number ship where the city's page prints them beside
that member alone; a mayor's office line or mailbox does not. The card ships network-first as
`mt-city-councils.json`, and the weekly re-read is `.github/workflows/watch-city-council-pages.yml`. Every
other city and town names nobody (gap `mt-municipal-officeholders`).

**THE CITY COUNCIL DISTRICT LAYER DRAWS BILLINGS' AND MISSOULA'S WARDS AND BUTTE-SILVER BOW'S COMMISSIONER
DISTRICTS** (`city-ward`, since 2026-11-28), from each city's own published layer, built by
`mt/scripts/build_mt_city_wards.py` through `scripts/city_ward_maps.py` (Douglas-Peucker at 4 m),
cache-first as `mt-city-wards.json`. Billings' wards hold 2020 populations within 0.8% of each other and
Butte-Silver Bow's districts carry their own populations of 2,844 to 2,857; Missoula's hold 10,850 to
14,334 of the 2020 census's people inside the city's Census outline, 28.3% apart, and are the map the city
publishes and links. Butte-Silver Bow's District 12 takes in the town of Walkerville, which the Census
draws outside Butte-Silver Bow. The quarterly re-read is a row in `WATCH.md`.

**THREE SCHOOL LAYERS.** Measured 2026-11-12: 65 unified districts and 233 elementary districts, which
between them cover the state's land, and 97 secondary districts, which run the higher grades over the same
ground as the elementary districts, so a reader there is in two districts at once. No school board member
is named yet (gap `mt-school-board-members`).

**THE COUNTY CARD NAMES EACH BOARD OF COUNTY COMMISSIONERS** (`mt-county-commissioners.json`, since
2026-11-30, Adam's "names now"): 167 members in 55 counties, each the winner of the seat's most recent
general election, 2020, 2022 or 2024 (6-year terms, MCA 7-4-2105), or of a 2026 race to finish a term,
on the Secretary of State's results site, read by `mt/scripts/build_mt_county_commissioners.py`
(Treasure County's 2024 races from that year's precinct workbook, because the site's page for it fails).
Butte-Silver Bow's Council of Commissioners stays on the City Council District card. The builder measures
who votes for each seat against the county's largest federal or statewide race: most counties elect every
commissioner countywide (MCA 7-4-2104); Big Horn, Blaine, Anaconda-Deer Lodge, Madison, Roosevelt and
Rosebud elect by district, which the County Commissioner District layer draws, and Chouteau's 2026 seat
answers to one district from January 2027, which is not drawn (gap `mt-commission-district-maps`). Glacier,
Petroleum and Powder River's results name no lasting district, so their seats show as "Commissioner". The
57 seats on the 3 November 2026 ballot for a full term change on 1 January 2027 and are marked; Meagher's
and Roosevelt's 2026 results carry no county race. A winner who has left since, and an appointee, are not
in any result: the card says so. The county's other officers are gap `mt-county-officials`.

**THE COUNTY COMMISSIONER DISTRICT LAYER DRAWS THE SIX COUNTIES ELECTED BY DISTRICT**
(`mt-commission-districts.json`, since 2026-12-03, Adam's "Commission district maps"): Big Horn, Blaine,
Anaconda-Deer Lodge, Madison, Roosevelt and Rosebud, 20 districts, from the Montana State Library's shapefile
of county commissioner districts (177 districts in 55 counties; the other counties' districts are where a
commissioner must live, and the whole county elects them, so they are not drawn). Built by
`mt/scripts/build_mt_commission_districts.py`, which reads the shapefile from ftpgeoinfo.msl.mt.gov (the same
districts on gisservice.mt.gov are disallowed by its robots.txt and never read). The build refuses unless each
county's districts are the seats `mt-county-commissioners.json` names and that file says `byDistrict`, and
unless every district race on the 2024 and 2026 ballots in those counties agrees with the map precinct by
precinct (16 races, 167 precinct readings on 2026-12-03). Chouteau's map does not show the district its 2026
seat answers to, and Roosevelt's line between Districts 1 and 3 has had no race since the county's map was
updated in July 2023 and disagrees with the 2020 and 2022 results in one precinct: both are in gap
`mt-commission-district-maps`. Madison's voters chose a board of five in 2026; the card says so.

**TRIBAL GOVERNMENT DRAWS THE LAND OF EIGHT NATIONS AND NAMES NO COUNCIL YET** (`tribal-areas.json`,
since 2026-11-13). The Census keeps seven reservations and seven trust lands in Montana, measured
2026-11-12 with `scripts/tribal_areas.py --report Montana`: the Crow (9,262.3 km2), Fort Peck
(8,551.9 km2), Blackfeet (6,214.1 km2), Flathead (5,329.7 km2), Fort Belknap, Northern Cheyenne and
Rocky Boy's reservations, their trust lands, and the Montana part of the Turtle Mountain trust land
(232.4 km2, 53.4% of it), whose band is seated at Belcourt, North Dakota. All 14 pieces are drawn,
the two that cross the state line whole, each joined in `data/tribal-government-join.json` to the
government the Bureau of Indian Affairs lists for it, and the cards name the tribal districts the
Census draws on the Flathead, Fort Peck, Northern Cheyenne and Fort Belknap land. As published the
land made 1.47 MB, the Turtle Mountain trust land alone in 256 parts and the Crow trust land in 102,
larger than any state shipped at Census detail, so it goes through one Douglas-Peucker run at 3 m
and is 614 KB (167 KB gzipped), the worst stray 3.7 m against a 25 m ceiling (`SIMPLIFY` in
`scripts/build_tribal_areas.py`). No council is carried yet (`ROSTER_NOT_SOUGHT` in
`scripts/build_tribal_areas.py`), recorded in gap `mt-tribal-government`.

**THE CENSUS COUNTY DIVISION LAYER DRAWS ALL 194 OF MONTANA'S COUNTY SUBDIVISIONS, AND THE CARD SAYS
THEY GOVERN NOBODY** (`county-subdivision`, since 2026-11-27, under the County layer, the done
standard's level 14). Every one is a census county division (LSADC 22, FUNCSTAT S, measured that
day): an area the Census Bureau draws to report its counts. The layer is Oklahoma's, drawn from a
tile archive mirrored from TIGERweb's layer 1. The card names the division without TIGER's "CCD",
names its county, and says no one is elected from it and that Montana has no township governments,
so outside a city or town the county governs.

**THE VOTING PRECINCT LAYER DRAWS ALL 728 PRECINCTS, EACH WITH THE DATE THE STATE'S COPY WAS LAST
UPDATED** (`voting-precinct`, since 2026-11-29). Each county's governing body sets its precincts (MCA
13-3-101), and the Montana State Library keeps them in one layer of the Montana Spatial Data
Infrastructure, Voting Precincts, which says 34 of the 56 counties sent maps redrawn after the 2023
legislative districts. Every record carries its own LAST_UPDATE (the oldest 2012-07-31, on 20 records in
nine counties), and the card prints the precinct's name as the Secretary of State records it, its county
and that date, so a reader sees how old the state's copy of their precinct is. The layer overlaps itself in
87 slivers across county lines (6,775 m2) and 166 inside counties, so the shared
`statewide_precincts.resolve_overlaps` gives each to one precinct and the build stops if the counts change;
Lake County keeps a cover floor of its own because the Census's county carries Flathead Lake. Pre-built by
`mt/scripts/build_mt_precincts.py` through `scripts/statewide_precincts.py` at Douglas-Peucker 4 m (5.5 MB,
1.48 MB gzipped), so a click is answered from the file; the card links the Secretary of State's where-to-vote
page. The quarterly re-check is in `WATCH.md`.

**THE CONSERVATION DISTRICT LAYER DRAWS ALL 58 DISTRICTS AND NAMES EACH BOARD'S SUPERVISORS**
(`conservation-district`, since 2026-11-30; Montana's answer to the done standard's special-district
level). The lines are the Department of Natural Resources and Conservation's CARDD_Administrative
layer 2, pre-built by `mt/scripts/build_mt_conservation_districts.py` through
`scripts/published_district_layers.py` at Douglas-Peucker 4 m (2.2 MB, 670 KB gzipped; Yellowstone
National Park, the 59th record, is left out). The map still carries two former names, Cascade County
(now High Plains) and Deer Lodge County (now Deer Lodge Valley); the builder renames both to the
directory's names and fails if either changes. The map leaves about a third of Custer County and all
or part of many cities in no district, among them the centres of Billings, Missoula, Great Falls,
Helena, Bozeman and Kalispell; MCA 76-15-311(3) allows a city to lie only partly inside a district,
the builder's coverage check holds Custer to its own floor, and the empty card names those places
(gap `mt-conservation-district-map-holes`). The supervisors come from the department's Conservation
District Directory, a PDF read with `pdftotext -layout` by `mt/scripts/build_mt_conservation_boards.py`
into `mt-conservation-boards.json` (58 boards, 374 seats, one vacant, from the directory created
2026-02-27): each supervisor's name, officer role and whether the seat is an urban supervisor's.
The directory also prints addresses, telephones and e-mail addresses, and the module refuses any of
them; associate supervisors, whom a board appoints to advise it, are left out. The other elected
special districts (fire, hospital, library, park, water and sewer, irrigation, drainage, resort) are
gap `mt-special-district-boards`. The re-checks are in `WATCH.md`.

**THE COURT LAYER DRAWS MONTANA'S 22 JUDICIAL DISTRICTS AND NAMES THEIR JUDGES**
(`mt-judicial-district`, since 2026-11-27). Each district is whole counties, dissolved from
`state-counties.json` by `scripts/build_state_courts.py` from the county menu on the Judicial
Branch's District Courts page, which sends each county to its district's Court Locator page. Each of
those pages names the district judges "Hon. <name>" (the Fifth's in capitals, re-cased) above its
clerks; the Eighth prints its judges twice, once for its calendar, and the fetch keeps each once. 53
judges named on 2026-11-27, and the fetch stops unless that matches the District Courts page's own
count of district court judges. They are kept as a dated excerpt in
`data/source/courts/mt-courts.txt` and shipped network-first as `mt-district-judges.json`. The
district's voters elect its judges for six-year terms, and the Governor fills a vacancy from
nominees, with Senate confirmation (Montana Constitution, Article VII, sections 7 and 8). No job
refreshes the names; the monthly re-read is a row in `WATCH.md`.

**THE ZIP LAYER HIDES OUTSIDE MONTANA.** A ZCTA carries no state field, so over the line the
live service answers with a neighbouring state's ZIP. The coverage test reads the shipped outline,
and the smoke test asserts both halves.

**NO LAYER SENDS A READER'S POINT TO A SERVER.** The precinct layer answers from its pre-built file,
and the five TIGERweb fabric layers from
same-origin tile archives (`scripts/mirror_tiger_tiles.py`, refreshed by `update-tiger-tiles.yml`);
their point query runs only when an archive cannot be read.

**THE STATEWIDE OFFICIALS LINE** names the six officers Montana elects statewide (the governor,
lieutenant governor, attorney general, secretary of state, state auditor and superintendent of public
instruction) and both U.S. senators, from `mt/data/source/statewide-officials.source.json` through
`scripts/build_statewide_officials.py`. The clerk of the Supreme Court and the Supreme Court's justices
are elected statewide too, and the Public Service Commission by district; none is listed.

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

- Metro: Montana (`montana`) — https://districtry.com/mt/
- Geocoders: address Photon (Montana-bounded type-ahead); unbounded Photon (whole-coverage, sibling-instance lookup); POI Nominatim (office-address pin lookup, Montana-bounded, serial >=1s queue)
- Ground truth: 46.58566,-112.01822 (Montana State Capitol, 1301 East 6th Avenue, Helena, Lewis and Clark County) → county Lewis and Clark County; us-house 2; mt-senate 41; mt-house 82; mt-judicial-district 1st Judicial District; voting-precinct PRECINCT 13. Negative point 49.15000,-107.00000 (Saskatchewan, Canada, north of the Montana line — outside Montana and outside every other instance in the fleet, and inside permalink_gate so the app answers the click and every shipped layer correctly returns nothing. Measured 2026-11-12: TIGERweb's state layer names no state here, because it is in Canada (control: the Montana State Capitol returns Montana), none of the state's shipped boundary files contains it, and no outline in fleet-outlines.json does, nor any outline in the change that opens the last thirteen states. IT IS IN CANADA, SO NO NEIGHBOUR'S GO-LIVE MOVES IT.).
- Layers: 19 registered (political 7, safety 2, schools 3, geography 7); `registerLayer(` floor 12. Debug namespace `window.MontanaExplorer`.
- Scheduled workflows: `update-mt-congress-roster.yml` (Wed 22:45 UTC); `update-mt-legislature-roster.yml` (Thu 22:45 UTC); `mt-validate-sources.yml` (2nd of month 22:45 UTC).
- Source registry: `mt/scripts/validate_sources.py` (machine-checked monthly)
<!-- ==== GENERATED:END metro-facts ==== -->

## Running & testing

```bash
# From the REPO ROOT — one server, every instance:
python3 -m http.server 8000    # then open http://localhost:8000/mt/

# Behaviour gate (real Chromium boot via Playwright) — the main test:
npm install playwright@1.56.1 && npx playwright install --with-deps chromium
BASE_URL=http://localhost:8000/mt/ node mt/scripts/smoke_test.mjs

# Static gate (run after any data/app regeneration or app edit):
python3 mt/scripts/validate_index.py mt/index.html

# Coverage-wash gate (anchors + envelopes, offline against the shipped file):
python3 mt/scripts/build_metro_outline.py --check

# Nesting gate (every Senate vertex is a vertex of its House districts, offline):
python3 mt/scripts/build_legislative_boundaries.py --check

# Generated-region gate: per-instance facts live ONCE in mt/metro-worksheet.json;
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
which vendors Leaflet into `mt/scripts/vendor/leaflet/` (gitignored);
`mt/scripts/smoke_test.mjs` serves it same-origin. Production reaches the CDN directly; CI runs the
same script.

## Architecture: stable core + pluggable layer modules

The metro-agnostic engine inside `index.html` is fenced with
`/* ==== ENGINE:BEGIN <name> ==== */ … ENGINE:END` markers and is **composed from the single
copy under the repo root's `engine/`** by `scripts/compose_app.py` — there is no release
channel and no per-instance copy to drift. **Never edit inside an ENGINE fence in this file** —
edit the block under `engine/` (when the change is right for every instance) and recompose.
Everything Montana-specific lives in the `METRO:BEGIN config` block (worksheet-generated)
and this instance's own module code, between the `chamber-factory` and `hover-explorer` fences.

A layer module is registered via `registerLayer({ id, group, label, overlay, query, render })`;
the U.S. House and chamber layers use the fenced factory helper `registerIlgaChamber` (which renders a vacancy record as a vacant seat with its reason and source), the County, municipality and school cards are bespoke `registerLayer` blocks, the ZIP layer `registerPolygonLayer`, and the three nearest-N layers `registerNearestPointLayer`. Two invariants pervade the
code: the **stale-async guard** (`if (seq !== state.sequence) return;` after every await) and
**per-layer failure isolation** (a layer's failure shows a Retry inside its own card, never breaks
the others).

**Honesty rules (non-negotiable):** officeholder data is never guessed — where no verifiable
roster source exists, cards say who is not named instead of inventing a name. The chamber cards
degrade to the district + the chamber's own member list on a roster miss, and a vacant or unlisted
seat says so with the day it was read; the County and school district cards carry no roster and **say so
on the card**, and the City or Town card names the mayor and council of the six cities of 25,000 people or
more and says so on the card for every other place. External strings always render through
`sanitize()`/`textContent`. Roster refreshes always land as PRs for review — never as direct commits
to main.

## Data pipeline

Pre-built layers ship as same-origin `data/app/` files, all rebuilt from a live fetch by an
operator script: `metro-outline.json` (the whole-state outline for the coverage wash,
`mt/scripts/build_metro_outline.py`), `state-counties.json` (the counties, `mt/scripts/build_state_counties.py`),
and `congress-districts.json`, `mt-senate-districts.json` and `mt-house-districts.json`
(`mt/scripts/build_legislative_boundaries.py` — Douglas-Peucker at 5 m under an 8 m ceiling, the two chambers in one topology, refused unless the 2,000-random-point agreement gate, the 8 m fidelity ceiling and the exact nesting check all pass). The
TIGERweb fabric layers draw from tile archives under `data/app/tiles/`, mirrored by
`scripts/mirror_tiger_tiles.py`. The compare screen counts people from Census 2020 blocks under
`data/app/population/` (`scripts/build_block_population.py --instance mt`; 43,717 populated blocks holding all 1,084,225 people the 2020 census counted in Montana). All three maps are held to that count; the worst districts are +0.000% (congress), +7.293% (Senate District 38) and +13.749% (House District 76) of the raw-census ideal, and why the plan sits there is not on record. The ZIP
search reads `zip-index.json` (`scripts/build_zip_index.mjs`, 368 ZIP codes). Rosters:
`congress-roster.json` (`mt/scripts/build_congress_roster.py`, from unitedstates/congress-legislators),
`mt-senate-members.json` and `mt-house-members.json` (`mt/scripts/build_mt_legislature_roster.py`) — count-guarded, refreshed weekly by CI as reviewed PRs — and
`statewide-officials.json` (`scripts/build_statewide_officials.py`, from
`mt/data/source/statewide-officials.source.json`). `scripts/validate_chamber_rosters.py` holds
both chamber files to one record per seat.

robots.txt is read before the first fetch through `scripts/robots_policy.py`, with the same client
the fetches send, and a stated Crawl-delay is honoured.

## Growing this instance

A new layer or county-level concept follows the repo's `docs/EXPANSION_GUIDE.md`. The working
order it teaches: prove the source first (a live fetch you performed), ship the boundary and its
officeholder sourcing in the same change, floor every scraped count, and record what a publisher
does NOT publish rather than guessing. When a layer ships, its row in `mt/metro-worksheet.json`
(`layers[]`, with a `source` block) is what puts it on the sources page and in every gate — a
layer cannot ship without a provenance row. Extend `LAYER_SIDEBAR_RANK` and `WATCH.md` in the
same change.
