# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

districtry Nevada: a single-file, dependency-light web app. Click a point in Nevada
(or search an address) and it reports every civic district containing that point and who
represents you there. It serves at **districtry.com/nv/** as a folder of the consolidated
districtry repo, following the Missouri shape (`docs/EXPANSION_GUIDE.md` Part 2). It is the
second state of batch 1 of the state-level launch Adam asked for on 2026-11-10 (Pennsylvania,
Nevada, Arizona, New Jersey, New Hampshire): built dark, with the deploy excluding `nv/**`, and
opened with the rest of its batch in one go-live change on Adam's own "merge", which narrowed
that exclude, added its `metros.json` entry and gave it a `layer-concepts.json` column.

**The layers** draw their shapes from the Census Bureau and name people from a national roster
or the Legislature's own pages: **County** (`county`, the 16 counties and Carson City, Census
TIGERweb, the state outline the coverage wash covers), **U.S. House** (4 districts, TIGERweb
geometry joined to the public-domain unitedstates/congress-legislators roster), **Nevada Senate**
and **Assembly** (21 and 42 districts, TIGERweb's 2026 state legislative districts joined to each
chamber's own member list), the TIGERweb fabric drawn from mirrored tile archives — **City**
(`municipality`, 19 incorporated places, naming the mayor and council of the six cities of 25,000 people
or more from each city's own pages), **City Council District** (`city-ward`, the wards of Las Vegas,
Henderson, Reno, North Las Vegas and Sparks), **School District** (`school-district-unified`, 17) and
**ZIP Code** — **Voting Precinct** (`voting-precinct`, 1,855 precincts from the Secretary of State's
statewide map), and three nearest-N layers from the USGS National Map (**Police Station**,
**Fire & EMS Station**, **Post Office**).

**COVERAGE IS ONE TIER, THE WHOLE STATE.** Every county is answered by every layer, so
`metro-outline.json` is the state outline and the wash has no lighter band (`coverage_key` with
`outside` and `edge` only).

**THE CONGRESSIONAL MAP IS THE 2021 MAP, FROM TIGERweb LAYER 0 (THE 120TH CONGRESS).** The
Legislature enacted the 4 districts in November 2021. Measured 2026-11-10, layer 0 and layer 4
(the 119th Congress's) carry the same 4 districts, every intersection-over-union 1.0, so layer 0
is right before and after 3 January 2027. `nv/scripts/build_legislative_boundaries.py` refuses if
the two stop matching before that date, and refuses on or after 3 January 2029 so a person reads
which map the 2028 election used before anything is drawn.

**THE TWO CHAMBERS ARE TIGERweb's 2026 STATE LEGISLATIVE DISTRICTS (layers 1 and 2)**, the plan
the Legislature enacted in November 2021. Measured 2026-11-10 against the 2024 vintage (layers 5
and 6): every district identical, IoU 1.0. **EVERY SENATE DISTRICT IS EXACTLY TWO ASSEMBLY
DISTRICTS**, but not by number: Senate 16, which holds the Capitol, is Assembly 26 and 40, and
the measured pairing is `NESTING` in the builder. So the builder simplifies both chambers in ONE
mapshaper topology (`combine-files`, Douglas-Peucker at 5 m under an 8 m ceiling), the lesson of
Illinois's 2026-09-25 fix; it refuses a fetch whose pairing has moved, and `--check` proves offline
that every Senate vertex is a vertex of its two Assembly districts.

**THE LEGISLATORS COME FROM THE LEGISLATURE'S OWN PAGES** (`www.leg.state.nv.us`,
`nv/scripts/build_nv_legislature_roster.py`): each chamber's member list gives the party, the
district, the member's Carson City room and telephone, an e-mail address and, for some, a work
telephone; each member's own page gives the name in reading order, from its title. The list's
head gives the chamber's mailing address for the session, which every card carries. Measured
2026-11-10, a week after the election: 20 of 21 senators and 30 of 42 Assembly members print an
e-mail address and a Carson City room, and the floors sit under that. The e-mail addresses are
hidden with Cloudflare's e-mail protection, which the builder decodes exactly as a visitor's
browser does. An address or work telephone printed for two or more members is an office's and
ships on nobody. A fax the list prints beside a member ships as the member's `fax` (Adam, 2026-12-29),
under the same rule. The Las Vegas room (no building named), the term and the counties are never read. robots.txt read 2026-11-10: its `*` group disallows report, exhibit, fiscal-note,
lobbyist and opinion paths and nothing under `/App/Legislator/`, and states no Crawl-delay; the
host is paced at one request a second regardless.

**MOST OF NEVADA IS IN NO CITY**, so the **City** layer is TIGERweb's incorporated places (layer
4): 18 cities and Carson City, about 1% of the state's land. The Las Vegas Strip is outside every
city, and an empty card says the point is outside every city and that the county is the local
government there. Census-designated places are statistical areas with no government and are not
drawn; the county subdivisions are drawn by the Census County Division layer, whose card says
they govern nobody.

**CARSON CITY IS A CITY AND A COUNTY IN ONE GOVERNMENT** (county FIPS 32510, place 3209700), run
by an elected mayor and board of supervisors, and both its County and City cards say so; the City card
names them.

**THE SCHOOL LAYER IS ONE TILING.** TIGER holds 17 unified districts for Nevada, as many as its 16
counties and Carson City, and no elementary or secondary ones. No trustee is named yet (gap
`nv-school-board-members`).

**THE COUNTY CARD NAMES EVERY COUNTY'S COMMISSIONERS SINCE 2026-11-30** (16 counties, 70 seats; Carson
City's board is the City card's). `data/source/nv-county-commission-seats.json` writes them down by hand
from each county's own page, and `nv/scripts/build_nv_county_commissioners.py`, through the same fleet
module (`scripts/city_councils.py`, with its `units` and `unknown_by` options), re-reads every page on each
build and refuses to write unless every name is on its page. The Secretary of State's results sites answer
this project's reader with an Incapsula challenge, so no statewide list was read. **WHO ELECTS EACH SEAT**:
Clark's and Washoe's commissioners by one district's voters (NRS 244.016, 244.014), Clark's districts drawn
(below) and Washoe's not (gap `nv-commission-district-maps`); Douglas's, Eureka's, Lyon's and Storey's by the whole county, as their pages
say; in the other ten counties the page does not say (NRS 244.050 lets them choose), the seat carries
`by: "unknown"`, and the card says the page does not say rather than "the whole county". **ESMERALDA'S SITE
DISALLOWS EVERY PATH** in its robots.txt, so its page was read once by hand in Adam's Chrome
(`data/source/councils/`). The winners of 3 November 2026 take office on 4 January 2027 (a `WATCH.md` row),
and the card says names change then. The counties' other elected officers are not named (gap
`nv-county-officials`). Per-county pages: `county-commissioner/`, with `county-commissioner.html`.

**THE COUNTY COMMISSION DISTRICT LAYER DRAWS CLARK COUNTY'S SEVEN DISTRICTS** (`county-commissioner`,
since 2026-12-03), from the county's own map server (`AdminServ/CommissionerDistrict_p`, free GIS data under
a disclaimer only; its name field is not read), built by `nv/scripts/build_nv_commission_districts.py`
through `scripts/city_ward_maps.py` with the county outline and 2020 census checks Colorado's and Alabama's
use (3.99% apart; Douglas-Peucker at 4 m), cache-first as `nv-commission-districts.json` (7 districts).
**WASHOE'S MAP IS NOT DRAWN**: its layer is issued under Washoe County's GIS data licence, which permits
internal use and restricts mass distribution, so it is left out and recorded for a letter. The quarterly
re-read is a row in `WATCH.md`.

**THE SIX CITIES OF 25,000 PEOPLE OR MORE NAME THEIR MAYOR AND COUNCIL SINCE 2026-11-28**: Las Vegas,
Henderson, Reno, North Las Vegas, Sparks and Carson City (35 seats). `data/source/nv-city-council-seats.json`
writes them down by hand from each city's own pages, and `nv/scripts/build_nv_city_councils.py`, through
the fleet module `scripts/city_councils.py`, re-reads every page it cites on each build and refuses to
write unless every name is on its page; the builder's docstring says how each city elects, from each
city's charter. **WHO ELECTS EACH SEAT**: the council members of the first five cities are elected by
their ward's own voters (Las Vegas 6, Henderson 4, Reno 6, North Las Vegas 4, Sparks 5) and each mayor by
the whole city; Reno's council chooses one of its members as vice mayor each November. Carson City's
mayor and four supervisors are all elected by the whole city, each supervisor living in the ward the seat
is for. **RENO'S PAGE FILLS ITSELF IN** from the site's directory feed, read the way the page reads it
(`nv/scripts/reno_council_feed.py`). **HENDERSON'S, NORTH LAS VEGAS'S AND CARSON CITY'S SITES REFUSE THIS
PROJECT'S READER** and a browser identity alike (Akamai "Access Denied"), so each page was read once by
hand in Adam's Chrome (`data/source/councils/`); the card says so, and the weekly job does not re-read
them. A member's own e-mail address and number ship where the city's page prints them beside that member
alone; Sparks' council office line does not. The card ships network-first as `nv-city-councils.json`, and
the weekly re-read is `.github/workflows/watch-city-council-pages.yml`. Every other city names nobody (gap
`nv-municipal-officeholders`).

**THE CITY COUNCIL DISTRICT LAYER DRAWS THE WARDS OF LAS VEGAS, HENDERSON, RENO, NORTH LAS VEGAS AND
SPARKS** (`city-ward`, since 2026-11-28), from each city's own published layer and, for North Las Vegas,
which publishes none this project could read, from Clark County's ward layer; built by
`nv/scripts/build_nv_city_wards.py` through `scripts/city_ward_maps.py` (Douglas-Peucker at 4 m),
cache-first as `nv-city-wards.json`. Every map but Henderson's holds 2020 populations within 5% of each
other; Henderson's hold 71,616 to 90,148, 23.3% apart, and are the map the city publishes, which Clark
County's layer draws the same. The quarterly re-read is a row in `WATCH.md`.

**TRIBAL GOVERNMENT DRAWS THE LAND OF 20 NATIONS AND NAMES THE COUNCILS OF 12** (`tribal-areas.json`,
since 2026-11-12). The Census keeps 27 reservations and 8 off-reservation trust lands in Nevada,
and all 35 pieces are drawn, each joined in `data/tribal-government-join.json` to the government
the Bureau of Indian Affairs lists for it. Six pieces cross the state line and are drawn whole: the
Duck Valley (49.7% in Nevada), Fort McDermitt (48.0%), Goshute (58.4%), Timbi-Sha Shoshone (78.1%)
and Fort Mojave (11.5%) reservations and the Washoe Ranches Trust Land (99.7%). Three nations are
seated outside the state: the Fort Mojave Indian Tribe in Needles and the Timbisha Shoshone Tribe in
Bishop, California, and the Confederated Tribes of the Goshute Reservation in Ibapah, Utah. **THE
BUREAU LISTS NEITHER A CITY NOR A STATE FOR EIGHT OF THESE NATIONS**, and Adam chose on 2026-11-12
to take the town from each nation's own site, reading robots.txt first and working around no
challenge, and where a nation has no such site to draw its land and say so. Seven have one
(Duck Valley in Owyhee, Duckwater, Goshute in Ibapah, Lovelock, Moapa, Pyramid Lake in Nixon and
Walker River in Schurz), each recorded with its page and date as `seatFromNation`, and all seven
agree with Nevada's Department of Native American Affairs' list of tribal chairs, updated
2026-01-30. Their cards give the town with a line saying it came from the nation's own site. The
Winnemucca Indian Colony has no site, so its card gives Reno, the town of the address the state's
list gives for its chair, with a line saying so (`seatFromState`), on Adam's yes of the same day;
only the town is carried, never the street. Two of the Bureau's site addresses no longer reach the nation
(the Goshute's serves an unrelated finance site and the Duck Valley's a page-not-found page), so
those cards link the nation's own site, recorded as `bureauWebsiteWithdrawn`. The Bureau lists no
website for nine of the 20 nations, and the address it lists for the Yomba
Shoshone Tribe now forwards to a roofing company's site, so on Adam's ruling of 2026-11-13 that card
links no site (`websiteWithdrawn`). The Census draws no tribal district on any of this land, and the
file is 345 KB at the Census's own detail, so it is not simplified. Since 2026-11-13 the cards name the council of 12 of the 20 nations, read nation by nation from
each nation's own page into `tribal-councils.json` (a separate file the loader merges onto the land,
so a failed read leaves the card naming the nation and nobody on its council) and re-read weekly by
`update-tribal-councils.yml`. Where a nation's site turns this project's reader away, its council page was read once by hand in a web browser on 2026-11-25 (Adam's go-ahead of that day), kept in `data/tribal-council-browser-reads.json` and not re-read each week; the card says so. One was (Summit Lake). Every other card says why it names nobody, in words measured on that
day and kept in `ROSTER_BLOCKED` in `scripts/build_tribal_areas.py`: a site that refused this
project or showed a check only a person can pass, a page naming only part of the council or
none of it, or no site of the nation's own. A council is carried only where its page names or lists as vacant all of its seats, or
all but one (Adam, 2026-11-13), and then the card's note says which seat the page leaves out. Two are: Duckwater's page lists two seats as
vacant, and the Washoe Tribe's names one of its two Off-Reservation representatives. Recorded in gap
`nv-tribal-government`.

**THE CENSUS COUNTY DIVISION LAYER DRAWS ALL 71 OF NEVADA'S COUNTY SUBDIVISIONS, AND THE CARD SAYS
THEY GOVERN NOBODY** (`county-subdivision`, since 2026-11-27, under the County layer, the done
standard's level 14). Every one is a census county division (LSADC 22, FUNCSTAT S, measured that
day): an area the Census Bureau draws to report its counts. The layer is Oklahoma's, drawn from a
tile archive mirrored from TIGERweb's layer 1. The card names the division without TIGER's "CCD",
names its county, and says no one is elected from it and that Nevada has no township governments, so
outside a city the county governs.

**THE COURT LAYER DRAWS NEVADA'S 11 JUDICIAL DISTRICTS AND NAMES THEIR JUDGES**
(`nv-judicial-district`, since 2026-11-27). Each district is whole counties, dissolved from
`state-counties.json` by `scripts/build_state_courts.py` from NRS 3.010; NRS 3.011 to 3.0197 set
each district's judges (90). The Eighth District's are read from its two division pages on
clarkcountycourts.us and the Second's from washoecourts.com. **THE OTHER NINE DISTRICTS' JUDGES WERE
READ ONCE BY HAND** in Adam's Chrome from the Nevada Judiciary's list of judges' terms of office,
because nvcourts.gov answers this project's reader with HTTP 403; the list is kept as
`data/source/courts/nv-term-of-office.txt` and those districts' cards say it was read by hand. 90
judges on 2026-11-27, every district's seats filled exactly. The fetch stops from 4 January 2027,
when every term on that list ends and the November 2026 winners take office, until the list is read
again by hand. The names are kept as a dated excerpt in `data/source/courts/nv-courts.txt` and
shipped network-first as `nv-district-judges.json`. Judges are elected for six-year terms (Nevada
Constitution, Article 6, section 5). No job refreshes the names; the monthly re-read is a row in
`WATCH.md`.

**THE VOTING PRECINCT LAYER DRAWS ALL 1,855 PRECINCTS FROM THE SECRETARY OF STATE'S MAP FOR 2026**
(`voting-precinct`, since 2026-11-29). The Nevada Secretary of State keeps one layer of every county's
precincts, "NVSOS Precincts 2026", in the Secretary's ArcGIS Online organisation (edited 2026-04-24 when
read): 2,033 records for 1,855 precincts, the further records being separate pieces of a precinct, joined.
Each county numbers its precincts its own way and the card prints the number as that map writes it
("1328" in Clark, "141.1" in Douglas, "12.01" in the small counties). It is newer than the counties' own
layers: compared on 2026-11-29, it agrees with Washoe's and Carson City's, draws Nye's precincts as renumbered
since Nye's 2022 layer, and carries the three-digit numbers Douglas County adopted for 2026, which the county
clerk's page describes. One pair of precincts overlaps across a county line and four inside counties, so the
shared `statewide_precincts.resolve_overlaps` gives each to one precinct and the build stops if the counts
change; Douglas County keeps a cover floor of its own because the Census's county carries its part of Lake
Tahoe. Pre-built by `nv/scripts/build_nv_precincts.py` through `scripts/statewide_precincts.py` at
Douglas-Peucker 4 m (3.5 MB, 0.83 MB gzipped), so a click is answered from the file. The card's footer links
the Secretary's 2026 polling places page; nvsos.gov refuses this project's reader, so the page was opened once
by hand in Adam's Chrome to confirm it. The quarterly re-check is in `WATCH.md`.

**THE ZIP LAYER HIDES OUTSIDE NEVADA.** A ZCTA carries no state field, so over the line the live
service answers with a neighbouring state's ZIP. The coverage test reads the shipped outline, and
the smoke test asserts both halves.

**NO LAYER SENDS A READER'S POINT TO A SERVER.** The precinct layer answers from its pre-built file,
and the three TIGERweb fabric layers from
same-origin tile archives (`scripts/mirror_tiger_tiles.py`, refreshed by `update-tiger-tiles.yml`);
their point query runs only when an archive cannot be read.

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

- Metro: Nevada (`nevada`) — https://districtry.com/nv/
- Geocoders: address Photon (Nevada-bounded type-ahead); unbounded Photon (whole-coverage, sibling-instance lookup); POI Nominatim (office-address pin lookup, Nevada-bounded, serial >=1s queue)
- Ground truth: 39.16384,-119.76637 (Nevada State Capitol, 101 North Carson Street, Carson City) → county Carson City; us-house 2; nv-senate 16; nv-assembly 40; nv-judicial-district 1st Judicial District; voting-precinct Precinct 401.1. Negative point 42.15000,-115.50000 (Owyhee County, Idaho, about 17 km north of the Nevada line and 40 km east of the Duck Valley Reservation — outside Nevada and inside permalink_gate, so the app answers a selection there and every shipped layer correctly returns nothing. MOVED 2026-11-12 FROM 42.15, -116.0, 41 km west, when the Tribal Government layer shipped: that layer draws the whole Duck Valley Reservation, its Idaho half included, and the old point lay about 0.9 km inside the reservation's northern edge, so validate_index.py found it inside data/app/tribal-areas.json. Measured that day from the shipped files: the Idaho app's own county outlines (id/data/app/state-counties.json, from TIGERweb) put the new point in Owyhee County, it is inside Idaho's outline in fleet-outlines.json and no other, and none of this app's shipped boundary files contains it. The old point had been measured 2026-11-10, when TIGERweb's state layer named Idaho there (controls: the State Capitol returns Nevada, and a point in the open Pacific returns no state). Every neighbour of Nevada is a live app since Idaho's go-live (batch 4 of the state-level launch, 2026-11-12), and measured that day on a 0.05-degree grid no ground in this app's gate lies more than 2 km from every outline in fleet-outlines.json, so the point is inside Idaho's outline wherever it goes. That is all right: the checks that use it boot on it or select it, which asks only that it be outside Nevada and outside every shipped boundary file, and a selection the app makes itself never leaves; the click that had to stay here became an Idaho routing case in the change that published Idaho, and the click-stays-here check went with it, the way Kentucky's and Tennessee's points stayed put once every neighbour was served.).
- Layers: 16 registered (political 7, safety 2, schools 1, geography 6); `registerLayer(` floor 10. Debug namespace `window.NevadaExplorer`.
- Scheduled workflows: `update-nv-congress-roster.yml` (Mon 20:21 UTC); `update-nv-legislature-roster.yml` (Tue 20:21 UTC); `nv-validate-sources.yml` (1st of month 22:11 UTC).
- Source registry: `nv/scripts/validate_sources.py` (machine-checked monthly)
<!-- ==== GENERATED:END metro-facts ==== -->

## Running & testing

```bash
# From the REPO ROOT — one server, every instance:
python3 -m http.server 8000    # then open http://localhost:8000/nv/

# Behaviour gate (real Chromium boot via Playwright) — the main test:
npm install playwright@1.56.1 && npx playwright install --with-deps chromium
BASE_URL=http://localhost:8000/nv/ node nv/scripts/smoke_test.mjs

# Static gate (run after any data/app regeneration or app edit):
python3 nv/scripts/validate_index.py nv/index.html

# Coverage-wash gate (anchors + envelopes, offline against the shipped file):
python3 nv/scripts/build_metro_outline.py --check

# Generated-region gate: per-instance facts live ONCE in nv/metro-worksheet.json;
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
which vendors Leaflet into `nv/scripts/vendor/leaflet/` (gitignored);
`nv/scripts/smoke_test.mjs` serves it same-origin. Production reaches the CDN directly; CI runs the
same script.

## Architecture: stable core + pluggable layer modules

The metro-agnostic engine inside `index.html` is fenced with
`/* ==== ENGINE:BEGIN <name> ==== */ … ENGINE:END` markers and is **composed from the single
copy under the repo root's `engine/`** by `scripts/compose_app.py` — there is no release
channel and no per-instance copy to drift. **Never edit inside an ENGINE fence in this file** —
edit the block under `engine/` (when the change is right for every instance) and recompose.
Everything Nevada-specific lives in the `METRO:BEGIN config` block (worksheet-generated)
and this instance's own module code, between the `chamber-factory` and `hover-explorer` fences.

A layer module is registered via `registerLayer({ id, group, label, overlay, query, render })`;
the three chamber layers use the fenced factory helper `registerIlgaChamber` (which renders a
vacancy record as a vacant seat with its reason and source), the County and municipality cards
are bespoke `registerLayer` blocks, the school layer `registerPolygonLayer`, and the three
nearest-N layers `registerNearestPointLayer`. Two invariants pervade the code: the
**stale-async guard** (`if (seq !== state.sequence) return;` after every await) and **per-layer
failure isolation** (a layer's failure shows a Retry inside its own card, never breaks the
others).

**Honesty rules (non-negotiable):** officeholder data is never guessed — where no verifiable
roster source exists, cards say who is not named instead of inventing a name. The chamber cards
degrade to the district number + the chamber's own member list on a roster miss, and a vacant
seat says it is vacant; the County and school district cards carry no roster and **say so on the
card**, and the City card names the mayor and council of the six cities of 25,000 people or more and
says so on the card for every other city. External strings always render through `sanitize()`/`textContent`.
Roster refreshes always land as PRs for review — never as direct commits to main.

## Data pipeline

Pre-built layers ship as same-origin `data/app/` files, all rebuilt from a live fetch by an
operator script: `metro-outline.json` (the whole-state outline for the coverage wash,
`nv/scripts/build_metro_outline.py` — one INSIDE anchor per county and Carson City plus 17 OUTSIDE
anchors in the five neighbouring states), `state-counties.json`
(`nv/scripts/build_state_counties.py`), and `congress-districts.json`, `nv-senate-districts.json`,
`nv-assembly-districts.json` (`nv/scripts/build_legislative_boundaries.py` — Douglas-Peucker at 5 m,
the two chambers in one topology, refused unless the 2,000-random-point agreement gate, the 8 m
fidelity ceiling and the exact nesting check all pass). The three TIGERweb fabric layers draw from
tile archives under `data/app/tiles/`, mirrored by `scripts/mirror_tiger_tiles.py`. The compare
screen counts people from Census 2020 blocks under `data/app/population/`
(`scripts/build_block_population.py --instance nv`; 3,104,614 people in 35,249 blocks, and all
three district maps partition them exactly). The ZIP search reads `zip-index.json`
(`scripts/build_zip_index.mjs`, 180 ZIP codes). Rosters: `congress-roster.json`
(`nv/scripts/build_congress_roster.py`, from unitedstates/congress-legislators) and
`nv-{senate,assembly}-members.json` (`nv/scripts/build_nv_legislature_roster.py`) — count-guarded,
refreshed weekly by CI as reviewed PRs. `scripts/validate_chamber_rosters.py` holds both chamber
files to one record per seat.

robots.txt is read before the first fetch through `scripts/robots_policy.py`, with the same client
the fetches send, and a stated Crawl-delay is honoured.

## Growing this instance

A new layer or county-level concept follows the repo's `docs/EXPANSION_GUIDE.md`. The working
order it teaches: prove the source first (a live fetch you performed), ship the boundary and its
officeholder sourcing in the same change, floor every scraped count, and record what a publisher
does NOT publish rather than guessing. When a layer ships, its row in `nv/metro-worksheet.json`
(`layers[]`, with a `source` block) is what puts it on the sources page and in every gate — a
layer cannot ship without a provenance row. Extend `LAYER_SIDEBAR_RANK` and `WATCH.md` in the
same change.
