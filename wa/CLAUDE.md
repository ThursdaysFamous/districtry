# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

districtry Washington: a single-file, dependency-light web app. Click a point in Washington (or
search an address) and it reports every civic district containing that point and who represents
you there. It serves at **districtry.com/wa/** as a folder of the consolidated districtry repo,
following the Missouri shape (`docs/EXPANSION_GUIDE.md` Part 2). It is the fifth state of batch
2 of the state-level launch Adam asked for on 2026-11-10 (Texas, Florida, Ohio, California,
Washington), in his chosen order: built dark, with the deploy excluding `wa/**`, and opened with
the rest of its batch in one go-live change on Adam's own "merge", which narrowed that exclude,
added its `metros.json` entry and gave it a `layer-concepts.json` column.

**The layers** draw their shapes from the Census Bureau and name people from a national roster
or the Legislature's own pages: **County** (`county`, all 39, Census TIGERweb, the state outline
the coverage wash covers), **U.S. House** (10 districts, TIGERweb geometry joined to the
public-domain unitedstates/congress-legislators roster), **Washington Senate District** and
**Washington House District** (`wa-senate`, `wa-house`, the same 49 districts, joined to the
Legislature's member pages), the TIGERweb fabric drawn from mirrored tile archives — **City or
Town** (`municipality`, 281 incorporated places, its card naming the mayor and council of the 45 of
25,000 people or more), **School District** (295 unified districts) and **ZIP Code** — **Voting
Precinct** (`voting-precinct`, 8,117 precincts from the Secretary of State's statewide file), three
nearest-N layers from the USGS National Map (**Police Station**, **Fire & EMS Station**, **Post
Office**), **City Council District** (`city-ward`, 39 districts in 8 of the 45 cities of 25,000 or
more, from each one's own map or its county's, joined to the City card's roster) and **Tribal
Government** (`tribal-government`, the Census's tribal land, joined to the Bureau of Indian Affairs'
list).

**COVERAGE IS ONE TIER, THE WHOLE STATE.** Every county is answered by every layer, so
`metro-outline.json` is the state outline (one ring, 39 counties inside and 15 outside anchors,
measured by its `--check`) and the wash has no lighter band (`coverage_key` with `outside` and
`edge` only).

**NEITHER OF WASHINGTON'S NEIGHBOURS HAS AN APP**, so no live app chose a test point inside
Washington for want of coverage, and the go-live change's audit found none (2026-11-11, every
coordinate in every app's smoke test, worksheet and outline builder). Washington's own negative
point is in Victoria, British Columbia, across the Strait of Juan de Fuca, and never moves.

**THE CONGRESSIONAL MAP IS THE 2022 MAP, FROM TIGERweb LAYER 0 (THE 120TH CONGRESS).** Measured
2026-11-11, layer 0 and layer 4 (the 119th Congress's) carry the same 10 districts, so layer 0 is
right before and after 3 January 2027. `wa/scripts/build_legislative_boundaries.py` refuses if the
two stop matching before that date, and refuses on or after 3 January 2029 so a person reads which
map the 2028 election used before anything is drawn.

**ONE MAP SERVES BOTH CHAMBERS.** Washington elects one senator and two representatives (Position 1
and Position 2) from each of the same 49 legislative districts. TIGERweb carries the plan twice, as
layer 1 (upper) and layer 2 (lower); the builder measures them against each other on every build
and refuses unless they are the same 49 districts, then writes layer 1 ONCE as
`wa-legislative-districts.json`, which both the Senate and House layers read, so the two layers'
lines cannot part. Douglas-Peucker at 5 m under an 8 m ceiling.

**A HOUSE DISTRICT ELECTS TWO REPRESENTATIVES, AND THE CARD NAMES BOTH**, through the
`{seats: 2, members: [...]}` roster shape Arizona's House brought to the engine's chamber factory
(`seatMembers` in `engine/index.html/chamber-factory.txt`). A district the Legislature lists fewer
members for ships those listed, dated, and the card says how many are missing: on 2026-11-11 the
member list gave House District 16 one representative, so 97 of the 98 House seats are named.
`scripts/validate_chamber_rosters.py` holds the shape.

**THE LEGISLATORS COME FROM THE LEGISLATURE'S OWN PAGES** (`https://leg.wa.gov/legislators/` and
each member's page under `/legislators/member/`, `wa/scripts/build_wa_legislature_roster.py`). The
member list gives each sitting member's chamber, district and party, and each member's page the
name, the district and position, and the Olympia office and telephone. No page prints an e-mail
address: each links a contact form on `app.leg.wa.gov`, whose robots.txt says `Disallow: /` to
every client and which is never read. District offices and photographs are never read.
leg.wa.gov serves no robots.txt (404 on 2026-11-11, allow-all under RFC 9309), read through
`scripts/robots_policy.py` with the crawling client, and the host is paced at one request a
second. The members elected on 3 November 2026 take office in January 2027, and the weekly
refresh carries them when the Legislature posts them.

**MOST OF WASHINGTON IS IN NO CITY OR TOWN.** The **City or Town** layer is TIGERweb's
incorporated places (layer 4): 212 cities and 69 towns, every one recorded as an active
government, about 2.6% of the state's land (measured 2026-11-11). An empty card says the point is
outside every city and town, that the county is the local government there, and that on a tribal
nation's land the nation's own government governs as well. The card still handles the Census's
inactive status, which no Washington place carries today.

**THE SCHOOL LAYER IS ONE TILING.** TIGER holds 295 unified districts for Washington and nothing
on its elementary or secondary layers (measured 2026-11-11), so those two layers are not drawn.
No school board member is named yet (gap `wa-school-board-members`).

**NO COUNTY OFFICIAL IS NAMED YET**, and the card says so rather than leave a reader to assume
the office is empty. Recorded as gap `wa-county-officials`; the county commissioners and councils
elected on 3 November 2026 take office in January 2027, so the boards wait until then.

**THE CITY CARD NAMES THE MAYOR AND COUNCIL OF THE 45 CITIES OF 25,000 PEOPLE OR MORE, AND THE CITY
COUNCIL DISTRICT LAYER DRAWS THE DISTRICTS OF EIGHT** (since 2026-11-28). No state office lists any
city's officials, so each city's own pages are written down in
`wa/data/source/wa-city-council-seats.json` and proved against those pages on every build by
`wa/scripts/build_wa_city_councils.py` through `scripts/city_councils.py`: 339 seats, shipped
network-first as `wa-city-councils.json`. Every seat says whether its district's voters or the whole
city elect it, and the builder's docstring says what shows it for each city: RCW 35A.12.040 (a code
city's council is elected at large unless it provides for wards), RCW 35.18.020 (in a first-class
city with wards the ward nominates and the whole city elects unless the city limited that before
1994), and where a page does not say, the Secretary of State's precinct results. Kennewick, Mount
Vernon, Camas, Bellingham and Walla Walla tie seats to wards that the whole city elects. Kent's,
Richland's, Shoreline's, Wenatchee's, Walla Walla's, Tumwater's and Spokane's sites refuse every client
this project has, so their pages were read once by hand in Adam's Chrome and are kept as dated
excerpts in `wa/data/source/councils/`; Everett's and Issaquah's are read with the pinned Chrome
client, the one their hosts serve (`user-agent-measurements.json`). `wa/scripts/build_wa_city_wards.py`
through `scripts/city_ward_maps.py` builds `wa-city-wards.json` (39 districts) from eight maps, Everett's
from Snohomish County and Bremerton's from Kitsap County, each held to the Census outline of its city.
Yakima and Wenatchee elect by district and are not drawn (`UNDRAWN` in the councils builder says why).
`watch-city-council-pages.yml` re-reads the pages weekly; `WATCH.md` carries the hand-read pages,
Bellevue's vacant seat, Redmond's two seats that fall vacant in January 2027 and the district maps.
The rest of Washington's cities and towns stay in gap `wa-municipal-officeholders`.

**TRIBAL GOVERNMENT DRAWS THE LAND OF 29 NATIONS AND NAMES THE COUNCILS OF 25** (`tribal-areas.json`,
since 2026-11-12). The Census keeps 28 reservations and 22 off-reservation trust lands in
Washington, and all 50 pieces are drawn, each joined in `data/tribal-government-join.json` to the
government the Bureau of Indian Affairs lists for it, with its seat and, where the Bureau gives
one, its website. The Bureau lists no website for the Upper Skagit Indian Tribe, so its card links
nothing. One piece belongs to a nation seated outside the state: 71% of the Umatilla
Off-Reservation Trust Land lies in Washington, and its card names the Confederated Tribes of the
Umatilla Indian Reservation, seated in Pendleton, Oregon. The Samish Indian Nation is federally
recognized and the Census draws no land for it, so no card names it. The Tulalip Reservation's card
lists the 19 tribal districts the Census draws on it. Since 2026-11-13 the cards name the council of 25 of the 29 nations, read nation by nation from
each nation's own page into `tribal-councils.json` (a separate file the loader merges onto the land,
so a failed read leaves the card naming the nation and nobody on its council) and re-read weekly by
`update-tribal-councils.yml`. Where a nation's site turns this project's reader away, its council page was read once by hand in a web browser on 2026-11-25 (Adam's go-ahead of that day), kept in `data/tribal-council-browser-reads.json` and not re-read each week; the card says so. Five were (Hoh, Kalispel, Puyallup, Squaxin Island and
Swinomish). Every other card says why it names nobody, in words measured on that
day and kept in `ROSTER_BLOCKED` in `scripts/build_tribal_areas.py`: a site that refused this
project or showed a check only a person can pass, a page naming only part of the council or
none of it, or no site of the nation's own. A council is carried only where its page names or lists as vacant all of its seats, or
all but one (Adam, 2026-11-13), and then the card's note says which seat the page leaves out. No Washington council is missing a seat.
Recorded in gap
`wa-tribal-government`.

**THE CENSUS COUNTY DIVISION LAYER DRAWS ALL 242 OF WASHINGTON'S COUNTY SUBDIVISIONS, AND THE CARD
SAYS THEY GOVERN NOBODY** (`county-subdivision`, since 2026-11-27, under the County layer, the done
standard's level 14). Every one is a census county division (LSADC 22, FUNCSTAT S, measured that
day): an area the Census Bureau draws to report its counts. The layer is Oklahoma's, drawn from a
tile archive mirrored from TIGERweb's layer 1. The card names the division without TIGER's "CCD",
names its county, and says no one is elected from it and that Washington has no township
governments, so outside a city or town the county governs.

**THE COURT LAYER DRAWS WASHINGTON'S 32 SUPERIOR COURTS AND NAMES THEIR JUDGES**
(`wa-superior-court`, since 2026-11-27). Each court is one county or a few that share it (Asotin,
Columbia and Garfield; Benton and Franklin; Ferry, Pend Oreille and Stevens; Klickitat and Skamania;
Pacific and Wahkiakum), dissolved from `state-counties.json` by `scripts/build_state_courts.py` from
the Court Directory's Judicial Districts Reference List; the district key is the court's name, not a
number, as in North Dakota. Each county's directory page names its superior court judges "<name>,
Judge" in its Superior Court section (King's also lists its Kent courthouse and juvenile court
there); 205 judges on 2026-11-27. Counties that share a court must list the same judges. RCW
2.08.061 to 2.08.065 (read from lawfilesext.leg.wa.gov; app.leg.wa.gov's robots.txt disallows
everything) set each court's number of judges, and the fetch stops if the directory lists more; it
lists fewer in five courts (Chelan, King, Pierce, Skagit, Spokane; 205 of 211 on 2026-11-27), and no
seat is called vacant, since the directory cannot say whether a seat is open or unfunded. They are
kept as a dated excerpt in `data/source/courts/wa-courts.txt` and shipped network-first as
`wa-district-judges.json`. The county's voters elect its judges for four-year terms (Washington
Constitution, Article IV, section 5). No job refreshes the names; the monthly re-read is a row in
`WATCH.md`.

**THE VOTING PRECINCT LAYER DRAWS 8,117 PRECINCTS FROM THE SECRETARY OF STATE'S FILE FOR THE 2026
GENERAL ELECTION** (`voting-precinct`, since 2026-11-29). The Secretary of State's Precinct Shapefiles page
lists one statewide file per election, dissolved from VoteWA's precinct splits; the builder reads the listing
on every fetch and stops if a newer edition than the one it names is listed, and the card names the edition.
Pierce County's 31-924 has no shape and is left out; Whatcom's 239 is two records, joined. Each county draws
its own side of a county line, so 520 pairs of precincts in different counties overlap (42.39 km2) and 814
inside one county (0.99 km2); the shared `statewide_precincts.resolve_overlaps` gives each to one precinct,
`trim_drawn` gives back the thin strips simplifying leaves, and the build stops if the counts change. Seven
counties on Puget Sound and the San Juan Islands keep lower cover floors for the water the precincts leave
undrawn. Pre-built by `wa/scripts/build_wa_precincts.py` through `scripts/statewide_precincts.py` at
Douglas-Peucker 8 m, because 4 m measured 2.90 MB gzipped (10.6 MB, 2.35 MB gzipped), so a click is answered
from the file; the card links VoteWA's where-to-vote page. The quarterly re-check is in `WATCH.md`.

**THE ZIP LAYER HIDES OUTSIDE WASHINGTON.** A ZCTA carries no state field, so over the line the
live service answers with a neighbouring state's ZIP. The coverage test reads the shipped outline,
and the smoke test asserts both halves. The archive keeps 606 of the 740 ZCTAs in the app's box,
and the ZIP search lists 602 of them (measured 2026-11-11).

**NO LAYER SENDS A READER'S POINT TO A SERVER.** The precinct layer answers from its pre-built
file, and the TIGERweb fabric layers from
same-origin tile archives (`scripts/mirror_tiger_tiles.py`, refreshed by `update-tiger-tiles.yml`);
their point query runs only when an archive cannot be read.

**THE STATEWIDE OFFICIALS LINE** names the nine officers Washington elects statewide (the
governor, lieutenant governor, secretary of state, treasurer, auditor, attorney general,
commissioner of public lands, superintendent of public instruction and insurance commissioner)
and both U.S. senators, from `wa/data/source/statewide-officials.source.json` through
`scripts/build_statewide_officials.py`. Washington's voters also elect the Supreme Court
statewide, and its justices are not listed yet.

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

- Metro: Washington (`washington`) — https://districtry.com/wa/
- Geocoders: address Photon (Washington-bounded type-ahead); unbounded Photon (whole-coverage, sibling-instance lookup); POI Nominatim (office-address pin lookup, Washington-bounded, serial >=1s queue)
- Ground truth: 47.03579,-122.90494 (The Legislative Building, Olympia, Thurston County. Measured 2026-11-11 against the shipped files: 3,815 m inside its legislative district and 13,515 m inside its congressional district and county.) → county Thurston County; us-house 10; wa-senate 22; wa-house 22; wa-superior-court Thurston County Superior Court; voting-precinct Precinct OLYMPIA 10. Negative point 48.42840,-123.36560 (Victoria, British Columbia, across the Strait of Juan de Fuca — outside Washington and outside every other instance in the fleet, and inside permalink_gate so the app answers the click and every shipped layer correctly returns nothing. Measured 2026-11-11: TIGERweb's state layer places it in no state (control: the Legislative Building in Olympia returns Washington), none of the state's shipped boundary files contains it, and none of the outlines in fleet-outlines.json does. IT IS IN CANADA, SO NO NEIGHBOUR'S GO-LIVE MOVES IT.).
- Layers: 15 registered (political 6, safety 2, schools 1, geography 6); `registerLayer(` floor 8. Debug namespace `window.WashingtonExplorer`.
- Scheduled workflows: `update-wa-congress-roster.yml` (Tue 21:23 UTC); `update-wa-legislature-roster.yml` (Thu 21:23 UTC); `wa-validate-sources.yml` (1st of month 23:37 UTC).
- Source registry: `wa/scripts/validate_sources.py` (machine-checked monthly)
<!-- ==== GENERATED:END metro-facts ==== -->

## Running & testing

```bash
# From the REPO ROOT — one server, every instance:
python3 -m http.server 8000    # then open http://localhost:8000/wa/

# Behaviour gate (real Chromium boot via Playwright) — the main test:
npm install playwright@1.56.1 && npx playwright install --with-deps chromium
BASE_URL=http://localhost:8000/wa/ node wa/scripts/smoke_test.mjs

# Static gate (run after any data/app regeneration or app edit):
python3 wa/scripts/validate_index.py wa/index.html

# Coverage-wash gate (anchors + envelopes, offline against the shipped file):
python3 wa/scripts/build_metro_outline.py --check

# Generated-region gate: per-instance facts live ONCE in wa/metro-worksheet.json;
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
which vendors Leaflet into `wa/scripts/vendor/leaflet/` (gitignored);
`wa/scripts/smoke_test.mjs` serves it same-origin. Production reaches the CDN directly; CI runs the
same script.

## Architecture: stable core + pluggable layer modules

The metro-agnostic engine inside `index.html` is fenced with
`/* ==== ENGINE:BEGIN <name> ==== */ … ENGINE:END` markers and is **composed from the single
copy under the repo root's `engine/`** by `scripts/compose_app.py` — there is no release
channel and no per-instance copy to drift. **Never edit inside an ENGINE fence in this file** —
edit the block under `engine/` (when the change is right for every instance) and recompose.
Everything Washington-specific lives in the `METRO:BEGIN config` block (worksheet-generated)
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
seat says it is vacant; the County and school district cards carry no roster, nor does the
municipality card outside the 45 cities of 25,000 or more, and each **says so on the card**. External strings always render through `sanitize()`/`textContent`.
Roster refreshes always land as PRs for review — never as direct commits to main.

## Data pipeline

Pre-built layers ship as same-origin `data/app/` files, all rebuilt from a live fetch by an
operator script: `metro-outline.json` (the whole-state outline for the coverage wash,
`wa/scripts/build_metro_outline.py` — one INSIDE anchor per county plus 15 OUTSIDE anchors in
Oregon, Idaho and British Columbia), `state-counties.json`
(`wa/scripts/build_state_counties.py`), and `congress-districts.json` and
`wa-legislative-districts.json` (`wa/scripts/build_legislative_boundaries.py` — Douglas-Peucker
at 5 m, refused unless the twin check, the 2,000-random-point agreement gate and the 8 m fidelity
ceiling pass). The TIGERweb fabric layers draw from tile archives under `data/app/tiles/`,
mirrored by `scripts/mirror_tiger_tiles.py`. The compare screen counts people from Census 2020
blocks under `data/app/population/` (`scripts/build_block_population.py --instance wa`;
7,705,281 people in 39 county files). The ZIP search reads `zip-index.json`
(`scripts/build_zip_index.mjs`). Rosters: `congress-roster.json`
(`wa/scripts/build_congress_roster.py`, from unitedstates/congress-legislators and the House
Clerk's vacancy list) and `wa-{senate,house}-members.json`
(`wa/scripts/build_wa_legislature_roster.py`) — count-guarded, refreshed weekly by CI as reviewed
PRs. `scripts/validate_chamber_rosters.py` holds both chamber files to their shapes.

robots.txt is read before the first fetch through `scripts/robots_policy.py`, with the same client
the fetches send, and a stated Crawl-delay is honoured.

## Growing this instance

A new layer or county-level concept follows the repo's `docs/EXPANSION_GUIDE.md`. The working
order it teaches: prove the source first (a live fetch you performed), ship the boundary and its
officeholder sourcing in the same change, floor every scraped count, and record what a publisher
does NOT publish rather than guessing. When a layer ships, its row in `wa/metro-worksheet.json`
(`layers[]`, with a `source` block) is what puts it on the sources page and in every gate — a
layer cannot ship without a provenance row. Extend `LAYER_SIDEBAR_RANK` and `WATCH.md` in the
same change.
