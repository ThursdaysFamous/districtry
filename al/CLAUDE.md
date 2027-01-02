# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

districtry Alabama: a single-file, dependency-light web app. Click a point in Alabama
(or search an address) and it reports every civic district containing that point and who
represents you there. It serves at **districtry.com/al/** as a folder of the consolidated
districtry repo, following the Missouri shape (`docs/EXPANSION_GUIDE.md` Part 2). It is the
fourth state of batch 3 of the state-level launch Adam asked for on 2026-11-10 (Massachusetts, Colorado, Maryland, Alabama, Oregon, Connecticut, Utah, Kansas),
in his chosen order: built dark, with the deploy excluding `al/**`, and opened with the rest of its
batch in one go-live change on Adam's own "merge", which narrowed that exclude, added its
`metros.json` entry and gave it a `layer-concepts.json` column.

**The layers** draw their shapes from the Census Bureau and name people from a national roster
or the Legislature's own data: **County** (`county`, all 67, Census TIGERweb, the state outline the coverage wash covers), **U.S. House** (7 districts, TIGERweb geometry joined to the public-domain unitedstates/congress-legislators roster), **Alabama Senate** and **Alabama House** (35 and 105 districts, TIGERweb's 2026 state legislative districts joined to the Legislature's own member data), **County Commission District** (`county-commissioner`, 28 districts in the six counties whose maps were found and pass the 2020 census check), the TIGERweb fabric drawn from mirrored tile archives — **City or Town** (`municipality`, 465 incorporated places, naming the mayor and council of the 24 cities of 25,000 people or more from each city's own pages), **City Council District** (`city-ward`, the council districts and wards of fourteen of those cities), **School District** (141) and **ZIP Code** — three nearest-N layers from the USGS National Map (**Police Station**, **Fire & EMS Station**, **Post Office**), **Tribal Government** (`tribal-government`, the Census's tribal land, joined to the government that holds it) and **Voting Precinct** (`voting-precinct`, 442 precincts in 11 of the 67 counties).

**COVERAGE IS ONE TIER, THE WHOLE STATE.** Every county is answered by every layer but Voting
Precinct, which draws 11 of the 67, so
`metro-outline.json` is the state outline and the wash has no lighter band (`coverage_key` with
`outside` and `edge` only). `al/scripts/build_metro_outline.py --check` holds it to 67
INSIDE anchors, one per county, and 14 OUTSIDE anchors over the state line and offshore.

**THE CONGRESSIONAL MAP IS THE ONE THE SITTING MEMBERS WERE ELECTED FROM: SINCE 3 JANUARY 2027,
TIGERweb LAYER 0 (THE 120TH CONGRESS).** Alabama's map changed for the November 2026 election, and the
members elected from the new one took office that day. Until then the app drew layer 4, the
119th Congress's map, which the members then sitting were elected from in 2024. 4 of the 7
districts differ between the two (the lowest intersection-over-union District 2 at 0.416, then
District 1 at 0.583, District 7 at 0.703 and District 6 at 0.933; measured 2026-11-12), so the
two are not interchangeable. The Census Bureau's block file for the 120th Congress gives all 128,366 of Alabama's populated 2020 blocks the district the
shipped file gives (measured 2026-11-16 by `scripts/check_congress_block_file.py`).
`al/scripts/build_legislative_boundaries.py` refuses to build the layer on or after
3 January 2029, when the members elected in November 2028 take office, until a person has
re-read which map that election used (`al/WATCH.md`).

**THE TWO CHAMBERS ARE TIGERweb's 2026 STATE LEGISLATIVE DISTRICTS (layers 1 and 2).**
Measured 2026-11-12 against the 2024 vintage (layers 5 and 6): the 35 Senate districts are the same map (the lowest intersection-over-union 0.99995), and 103 of the 105 House districts are identical while two differ by slivers (District 20 at 0.9982 and District 22 at 0.99975). The newer vintage is drawn. The builder refuses if a layer's name changes, since TIGERweb renumbers its
layers when a vintage rolls, and there is no nesting rule between the chambers (a House district's largest share inside one Senate district is as low as 0.43 of its area), so each map is simplified on its own, Douglas-Peucker at 5 m under an 8 m ceiling.

**THE LEGISLATORS COME FROM THE LEGISLATURE'S OWN MEMBER DATA** (ALISON, the Legislature's
information system, `al/scripts/build_al_legislature_roster.py`). The site draws its member lists
from a GraphQL service on the same host and filters it to sitting members with `active: { eq: true }`;
the builder asks the site's own question, one chamber at a time, for each member's name, party,
district, telephone, e-mail address and State House address. Measured 2026-11-12: every one of the
35 Senate and 105 House districts once, plus three records with no district (the Lieutenant
Governor, the Secretary of the Senate and the Clerk of the House), which are not seats and are not
carried. Every member's address that day was the State House at 11 South Union Street in
Montgomery, with the suite on the second line; an address that is not that building is not carried,
so no home address can ship. The e-mail address is the one the Legislature prints beside the member:
28 of 35 senators' and 48 of 105 representatives' were at alsenate.gov or alhouse.gov and the rest
the member's own, all carried under the fleet's rule of 2026-10-17 except one printed beside two
members, which belongs to neither. robots.txt: the host serves no robots.txt (the path answers with
the site's HTML page), which RFC 9309 reads as no restriction.

**MOST OF ALABAMA IS IN NO CITY OR TOWN.** The **City or Town** layer is TIGERweb's incorporated
places (layer 4): 465 records, 278 towns and 187 cities, every one an active government, about 10%
of the state's land (measured 2026-11-12). An empty card says the point is outside every city and
town and that the county is the local government there.

**THE SCHOOL LAYER IS ONE TILING.** TIGER holds 141 unified districts for Alabama (county systems
and city systems) and nothing on its elementary or secondary layers (measured 2026-11-12), so those
two layers are not drawn. No school board member is named yet (gap `al-school-board-members`).

**THE COUNTY CARD NAMES ALL 67 COUNTY COMMISSIONS SINCE 2026-12-01** (354 seats, Adam's
"County sites, checked by results"): `data/source/al-county-commission-seats.json` writes them down
by hand from each county's own page where one could be read (39 with the token, 4 once by hand in
Adam's Chrome), and from the Secretary of State's precinct results, kept as text in
`data/source/councils/al-results-<year>-general.txt`, in the 24 counties with no readable page and
for every seat a 3 November 2026 race replaced. `scripts/build_al_county_commissioners.py` proves
every name against its source on every build; its docstring says which counties and why. Who elects
each seat was measured from the results (six counties' districts are drawn, below; the other 50 by-district counties are gap `al-commission-district-maps`);
in 13 counties the probate judge chairs. **Alabama's commissioners take office on the second
Wednesday after the general election** (11 November 2026), so the card never says January. The
other county officers, such as the sheriff, are not named (gap `al-county-officials`).

**THE COUNTY COMMISSION DISTRICT LAYER DRAWS SIX COUNTIES** (`county-commissioner`, since
2026-12-03): Jefferson, Mobile, Madison, Lee and Elmore from each county office's own published layer,
and Dale from the copy published by Keet Consulting Services, the firm that keeps its voter address
files (no county office publishes one; Adam's 2026-11-29 rule on contractor copies, and the card names
the firm). Built by `al/scripts/build_al_commission_districts.py` through `scripts/city_ward_maps.py`
with the county outlines in place of city outlines (Douglas-Peucker at 4 m), cache-first as
`al-commission-districts.json` (28 districts). **EVERY BUILD RUNS A CENSUS CHECK**: each populated
2020 census block is placed in its district, and a county whose largest and smallest districts differ
by more than 10% of the even share is refused, because a map that old is not the one in force
(Shelby's 2012 layer, 28%; Keet's Russell and Houston copies, 64% and 16%). The card is the engine's
`registerCityWardLayer` given the County card's roster; it hides in the 61 counties not drawn, and
in the other 50 that elect by district the County card says the district is not drawn. The builder's
docstring lists every map found and not drawn, and why. The quarterly re-read is a row in `WATCH.md`.

**THE 24 CITIES OF 25,000 PEOPLE OR MORE NAME THEIR MAYOR AND COUNCIL SINCE 2026-11-28**:
Huntsville, Birmingham, Montgomery, Mobile, Tuscaloosa, Hoover, Auburn, Dothan, Decatur, Madison,
Florence, Vestavia Hills, Phenix City, Prattville, Gadsden, Alabaster, Northport, Opelika,
Enterprise, Daphne, Homewood, Trussville, Bessemer and Athens (172 seats).
`data/source/al-city-council-seats.json` writes them down by hand from each city's own pages, and
`al/scripts/build_al_city_councils.py`, through the fleet module `scripts/city_councils.py`, re-reads
every page it cites on each build and refuses to write unless every name is on its page; the
builder's docstring says how each city elects and what shows it. **MONTGOMERY'S SITE REFUSES THIS
PROJECT'S READER** (HTTP 403), so its council and mayor pages were read once by hand in Adam's
Chrome (`data/source/councils/`); the card says so, and the weekly job does not re-read them.
**DOTHAN'S WEBSITE DID NOT ANSWER ON 2026-11-28**, so its six commissioners are named from the city's
own map of its commission districts (last edited 1 December 2025) and its mayor is not named; the
card says why. **TUSCALOOSA'S DISTRICT 5 IS VACANT** on the city's own page until its December 2026
special election. A member's own e-mail address and number ship where the city's page prints them
beside that member alone; an office line or office mailbox does not. The card ships network-first
as `al-city-councils.json`, and the weekly re-read is
`.github/workflows/watch-city-council-pages.yml`. Every other city and town names nobody (gap
`al-municipal-officeholders`).

**THE CITY COUNCIL DISTRICT LAYER DRAWS FOURTEEN CITIES** (`city-ward`, since 2026-11-28):
Birmingham, Montgomery, Mobile, Auburn, Tuscaloosa, Dothan, Madison, Prattville, Alabaster,
Northport, Opelika, Daphne, Homewood and Bessemer, each from the city's own published layer, built by
`al/scripts/build_al_city_wards.py` through `scripts/city_ward_maps.py` (Douglas-Peucker at 4 m),
cache-first as `al-city-wards.json` (95 districts). Seven more cities elect by district and are not
drawn (`UNDRAWN` in the council builder says why for each; their cards say the district is not
drawn); Hoover, Vestavia Hills and Trussville elect at large. The quarterly re-read is a row in
`WATCH.md`.

**TRIBAL GOVERNMENT DRAWS THREE PIECES OF LAND HELD BY TWO TRIBES AND NAMES ONE COUNCIL**
(`tribal-areas.json` since 2026-11-13, `tribal-councils.json` since 2026-11-25). The Census keeps the Poarch Creek Reservation (about 1.1
km2) and the Poarch Creek Off-Reservation Trust Land (about 0.5 km2, 98.6% of it in Alabama and the
rest in Florida, whose app draws it too) in Alabama, and the MOWA Choctaw state reservation (about
2.7 km2), measured 2026-11-12 with `scripts/tribal_areas.py --report Alabama`. All three are drawn,
each joined in `data/tribal-government-join.json`: the Poarch Band of Creek Indians, seated in
Atmore, from the Bureau of Indian Affairs' list; and the MOWA Band of Choctaw Indians, which the
United States does not recognize, from the Alabama Indian Affairs Commission's list of tribes the
State of Alabama recognizes (revised June 2026), so its card says the state recognizes the band,
links that list and gives the office town the list gives, Mount Vernon. The Poarch Band's own site
answers this project's reader with an automated challenge page (measured 2026-11-12), so its
council of nine was read once by hand in a web browser on 2026-11-25 (Adam's go-ahead of that day)
into `data/tribal-council-browser-reads.json`; it is not re-read each week, and the card says so.
It ships in this app's own network-first `tribal-councils.json`, which the loader merges onto the
land, so if that file fails to load the card still names the band and names nobody. The MOWA
Band's council is not carried yet (`ROSTER_NOT_SOUGHT` in `scripts/build_tribal_areas.py`). Recorded in gap `al-tribal-government`.

**THE CENSUS COUNTY DIVISION LAYER DRAWS ALL 390 OF ALABAMA'S COUNTY SUBDIVISIONS, AND THE CARD SAYS
THEY GOVERN NOBODY** (`county-subdivision`, since 2026-11-27, under the County layer, the done
standard's level 14). Every one is a census county division (LSADC 22, FUNCSTAT S, measured that
day): an area the Census Bureau draws to report its counts. The layer is Oklahoma's, drawn from a
tile archive mirrored from TIGERweb's layer 1. The card names the division without TIGER's "CCD",
names its county, and says no one is elected from it and that Alabama has no township governments,
so outside a city or town the county governs.

**THE COURT LAYER DRAWS ALABAMA'S 41 JUDICIAL CIRCUITS AND NAMES THEIR JUDGES**
(`al-judicial-circuit`, since 2026-11-27). Each circuit is whole counties, dissolved from
`state-counties.json` by `scripts/build_state_courts.py` from Code of Alabama 12-11-2; 12-17-20 sets
each circuit's judges (one unless it says more, 154 in all). Both are read through
`https://alison.legislature.state.al.us/graphql`, the address the Legislature's code page posts to
(the page itself is a script that fills itself in). Judges come from each county's court site
`<county>.alacourt.gov` (the circuit map SVG on alacourt.gov links all 67), from its circuit judge
page, whichever of /circuit-judges/, /circuit-court-judges/, /circuit-judge/, /circuit-court/,
/judges/, /judiciary-directory/ or /phone-directory/ it links first and that names a circuit judge;
Jefferson's site lists judges by division. `al_judges` keeps a name the page gives a circuit judge's
title, or prints as Honorable under a Circuit Judges heading, and drops district, probate, juvenile
and retired judges. 149 judges on 2026-11-27; the fetch stops if a circuit names more than 12-17-20
sets, and five circuits name fewer. A presiding judge is marked only where no county site names
another (the 20th and 25th Circuits' counties disagree). They are kept as a dated excerpt in
`data/source/courts/al-courts.txt` and shipped network-first as `al-district-judges.json`. Judges
are elected for six-year terms (Constitution of Alabama, sections 152 and 154). No job refreshes the
names; the monthly re-read is a row in `WATCH.md`.

**THE ZIP LAYER HIDES OUTSIDE ALABAMA.** A ZCTA carries no state field, so over the line the
live service answers with a neighbouring state's ZIP. The coverage test reads the shipped outline,
and the smoke test asserts both halves.

**THE VOTING PRECINCT LAYER DRAWS 11 OF THE 67 COUNTIES** (`voting-precinct`, since 2026-11-29, on
Adam's "Every county" of that day). Each county's board of registrars keeps the county's precincts
and no state office publishes one map of them, so `al/scripts/build_al_precincts.py` reads each
county's published layer through the fleet module `scripts/statewide_precincts.py` and its
`CountyLayers` fetcher. Six come from a government office: Mobile (80 voting districts, the County
Commission's), Madison (79, the City of Madison's layer of the whole county's 2026 precincts),
Shelby (38), Lee (25, the County Commission's), Elmore (29) and Pike (34, the county's 911
communications district). Five come from the copies Keet Consulting Services publishes: Baldwin
(63), Houston (27), Lauderdale (32), Russell (17) and Dale (18). Keet is the private firm that keeps
those counties' voter address files; no county office publishes their precincts (Baldwin
County's own layer is its Census 2020 voting districts, 49), and Adam chose on 2026-11-29 to use a
contractor's copy where no government copy exists. Their cards name the firm and say "This copy was
last edited on", the engine's `editedBy: "copy"`, because the date is the firm's, not the
county's. 442 precincts, where 37.1% of Alabamians lived in 2020; Census 2020 blocks put nobody in
the drawn counties outside a precinct. Each precinct is cut to its county's Census outline
(`clip_to_county`), the 175 overlaps inside a county are resolved (Madison's 121 the most) and the
drawn lines are trimmed (`trim_drawn`); Baldwin keeps a cover floor of its own because the county
file carries its bays (17.3% of it). Douglas-Peucker at 4 m (2.6 MB, 0.68 MB gzipped). Tuscaloosa
County's layer is left out: its terms say any further distribution needs the county's permission.
No map was found, or none could be read, for the other 56 counties (gap `al-precincts`).

**NO LAYER SENDS A READER'S POINT TO A SERVER.** The three TIGERweb fabric layers answer from
same-origin tile archives (`scripts/mirror_tiger_tiles.py`, refreshed by `update-tiger-tiles.yml`);
their point query runs only when an archive cannot be read. Voting Precinct answers from the
same-origin `al-precincts.json`.

**THE STATEWIDE OFFICIALS LINE** names the ten officers Alabama elects statewide (the governor,
lieutenant governor, attorney general, secretary of state, state treasurer, state auditor,
commissioner of agriculture and industries, and the president and two members of the Public Service
Commission) and both U.S. senators, from `al/data/source/statewide-officials.source.json` through
`scripts/build_statewide_officials.py`. The justices of the Supreme Court and the judges of the
Court of Civil Appeals and the Court of Criminal Appeals are elected statewide too and are not
listed yet.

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

- Metro: Alabama (`alabama`) — https://districtry.com/al/
- Geocoders: address Photon (Alabama-bounded type-ahead); unbounded Photon (whole-coverage, sibling-instance lookup); POI Nominatim (office-address pin lookup, Alabama-bounded, serial >=1s queue)
- Ground truth: 32.37771,-86.30091 (Alabama State Capitol, 600 Dexter Avenue, Montgomery, Montgomery County) → county Montgomery County; us-house 2; al-senate 26; al-house 77; al-judicial-circuit 15th Judicial Circuit. Negative point 29.95000,-88.00000 (The Gulf about 25 km south of Dauphin Island — outside Alabama and outside every other instance in the fleet, and inside permalink_gate so the app answers the click and every shipped layer correctly returns nothing. Measured 2026-11-12: TIGERweb's state layer names no state here (control: the State Capitol returns Alabama), none of the state's shipped boundary files contains it, and no outline in fleet-outlines.json does, nor any of the other batch-3 states' outlines. IT IS OPEN WATER, SO NO NEIGHBOUR'S GO-LIVE MOVES IT.).
- Layers: 16 registered (political 7, safety 2, schools 1, geography 6); `registerLayer(` floor 10. Debug namespace `window.AlabamaExplorer`.
- Scheduled workflows: `update-al-congress-roster.yml` (Mon 22:43 UTC); `update-al-legislature-roster.yml` (Tue 22:43 UTC); `al-validate-sources.yml` (1st of month 23:31 UTC).
- Source registry: `al/scripts/validate_sources.py` (machine-checked monthly)
<!-- ==== GENERATED:END metro-facts ==== -->

## Running & testing

```bash
# From the REPO ROOT — one server, every instance:
python3 -m http.server 8000    # then open http://localhost:8000/al/

# Behaviour gate (real Chromium boot via Playwright) — the main test:
npm install playwright@1.56.1 && npx playwright install --with-deps chromium
BASE_URL=http://localhost:8000/al/ node al/scripts/smoke_test.mjs

# Static gate (run after any data/app regeneration or app edit):
python3 al/scripts/validate_index.py al/index.html

# Coverage-wash gate (anchors + envelopes, offline against the shipped file):
python3 al/scripts/build_metro_outline.py --check

# Generated-region gate: per-instance facts live ONCE in al/metro-worksheet.json;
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
which vendors Leaflet into `al/scripts/vendor/leaflet/` (gitignored);
`al/scripts/smoke_test.mjs` serves it same-origin. Production reaches the CDN directly; CI runs the
same script.

## Architecture: stable core + pluggable layer modules

The metro-agnostic engine inside `index.html` is fenced with
`/* ==== ENGINE:BEGIN <name> ==== */ … ENGINE:END` markers and is **composed from the single
copy under the repo root's `engine/`** by `scripts/compose_app.py` — there is no release
channel and no per-instance copy to drift. **Never edit inside an ENGINE fence in this file** —
edit the block under `engine/` (when the change is right for every instance) and recompose.
Everything Alabama-specific lives in the `METRO:BEGIN config` block (worksheet-generated)
and this instance's own module code, between the `chamber-factory` and `hover-explorer` fences.

A layer module is registered via `registerLayer({ id, group, label, overlay, query, render })`;
the three chamber layers use the fenced factory helper `registerIlgaChamber` (which renders a vacancy record as a vacant seat with its reason and source), the County and municipality cards are bespoke `registerLayer` blocks, the school layer `registerPolygonLayer`, and the three nearest-N layers `registerNearestPointLayer`. Two invariants pervade the
code: the **stale-async guard** (`if (seq !== state.sequence) return;` after every await) and
**per-layer failure isolation** (a layer's failure shows a Retry inside its own card, never breaks
the others).

**Honesty rules (non-negotiable):** officeholder data is never guessed — where no verifiable
roster source exists, cards say who is not named instead of inventing a name. The chamber cards
degrade to the district + the chamber's own member list on a roster miss, and a vacant or unlisted
seat says so with the day it was read; the County and school district cards carry no roster and
**say so on the card**, and the City or Town card names the mayor and council of the 24 cities of
25,000 people or more and says so on the card for every other city and town. External strings always render through
`sanitize()`/`textContent`. Roster refreshes always land as PRs for review — never as direct commits
to main.

## Data pipeline

Pre-built layers ship as same-origin `data/app/` files, all rebuilt from a live fetch by an
operator script: `metro-outline.json` (the whole-state outline for the coverage wash,
`al/scripts/build_metro_outline.py`), `state-counties.json` (`al/scripts/build_state_counties.py`),
and `congress-districts.json`, `al-senate-districts.json` and `al-house-districts.json`
(`al/scripts/build_legislative_boundaries.py` — Douglas-Peucker at 5 m, each map on its own, refused unless the 2,000-random-point agreement gate and the 8 m fidelity ceiling both pass). The
TIGERweb fabric layers draw from tile archives under `data/app/tiles/`, mirrored by
`scripts/mirror_tiger_tiles.py`. The compare screen counts people from Census 2020 blocks under
`data/app/population/` (`scripts/build_block_population.py --instance al`; 128,366 populated
blocks holding all 5,024,279 people the 2020 census counted in Alabama). All three maps are held to that count; the congressional map sits within 0.001% of its ideal and both legislative plans run to the 5% range the Legislature adopted (+4.986% and -4.983% at their worst). The ZIP
search reads `zip-index.json` (`scripts/build_zip_index.mjs`, 653 ZIP codes). Rosters:
`congress-roster.json` (`al/scripts/build_congress_roster.py`, from unitedstates/congress-legislators),
`al-senate-members.json` and `al-house-members.json` (`al/scripts/build_al_legislature_roster.py`) — count-guarded,
refreshed weekly by CI as reviewed PRs — and `statewide-officials.json`
(`scripts/build_statewide_officials.py`, from `al/data/source/statewide-officials.source.json`).
`scripts/validate_chamber_rosters.py` holds both chamber files to one record per seat.

robots.txt is read before the first fetch through `scripts/robots_policy.py`, with the same client
the fetches send, and a stated Crawl-delay is honoured.

## Growing this instance

A new layer or county-level concept follows the repo's `docs/EXPANSION_GUIDE.md`. The working
order it teaches: prove the source first (a live fetch you performed), ship the boundary and its
officeholder sourcing in the same change, floor every scraped count, and record what a publisher
does NOT publish rather than guessing. When a layer ships, its row in `al/metro-worksheet.json`
(`layers[]`, with a `source` block) is what puts it on the sources page and in every gate — a
layer cannot ship without a provenance row. Extend `LAYER_SIDEBAR_RANK` and `WATCH.md` in the
same change.
