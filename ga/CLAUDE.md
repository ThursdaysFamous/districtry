# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

districtry Georgia: a single-file, dependency-light web app. Click a point in Georgia (or search
an address) and it reports every civic district containing that point and who represents you
there. It serves at **districtry.com/ga/** as a folder of the consolidated districtry repo —
following the Wisconsin/Iowa shape (`docs/EXPANSION_GUIDE.md` Part 2), not the Illinois
root-scripts shape. **IT IS PUBLISHED**, on Adam's word of 2026-11-10 to launch now rather than on
the 1 January 2027 the launch plan (his answers of 2026-10-22) first set; his reason was hosting, the
tile archives and block populations having moved to Cloudflare that day. It arrived dark on
2026-10-29 (no `metros.json` entry, `ga/**` blanket-excluded from the Pages deploy) and the go-live
change narrowed that exclude to the build inputs the siblings exclude, registered the instance,
generated `congress.html`, `state-legislature.html` and a county commission page per county, and
regenerated every surface that counts the fleet. `docs/GA_EXPANSION_PLAN.md` is the record of the
launch, and `ga/WATCH.md` keeps the go-live row. **THAT CHANGE ALSO MOVED SOUTH CAROLINA'S NEGATIVE
POINT**, which sat in Wilkes County, Georgia, out to the Atlantic, and gave Tennessee's and North
Carolina's routing checks a Georgia case each.

**The layers** draw their shapes from the General Assembly or a national publisher, and name people
from the General Assembly's own member data or a national roster: **County** (`county`, 159, Census
TIGERweb, the coverage ring), **U.S. House** (14 districts), **Georgia Senate** and **Georgia House**
(56 and 180 districts) — all three the General Assembly's own maps of its December 2023 plans, the
House members from the public-domain unitedstates/congress-legislators roster and the legislators
from the General Assembly's own member data — the TIGERweb fabric, drawn and answered from tile
archives mirrored from the Census since go-live (`scripts/mirror_tiger_tiles.py`, recorded in
`tiger-mirror.json`), so a click on them sends the point nowhere — **Census County Division**
(`county-subdivision`, 586), **City or Town** (`municipality`, 538), **School District**
(`school-district-unified`, 181) and **ZIP Code**, whose search shows a typed ZIP code whole
(`data/app/zip-index.json`) — three nearest-N layers from the USGS National
Map (**Police Station**, **Fire & EMS Station**, **Post Office**), and the county maps the General
Assembly's Reapportionment Office publishes, drawn only where the county's own district elections
confirm them: **County Commission District** (`county-commissioner`, 110 counties) and **School
Board District** (`school-board-district`, 105 counties), each naming its district's member from the
Secretary of State's election results, and the office's 2024 statewide precinct map: **Voting
Precinct** (`voting-precinct`, 2,724). **Judicial Circuit** (`ga-superior-court`, 51) is drawn from
whole counties and names each circuit's superior court judges and district attorney from the same
election results. **Tribal Government** (`tribal-government`) draws the Tama state
reservation.

**THE THREE DISTRICT MAPS ARE THE GENERAL ASSEMBLY'S OWN FILES, NOT TIGERweb's, AND THAT IS A
MEASUREMENT.** The Legislative and Congressional Reapportionment Office lists each enacted 2023 plan
with a shapefile (House Bill 1EX and Senate Bill 1EX, passed 5 December 2023; Senate Bill 3EX,
7 December 2023). Measured 2026-10-29 against TIGERweb's copies, in an equal-area projection, the
plans keep 99.9944% (Congress), 99.9959% (Senate) and 99.9925% (House) of their area in the same
district. The difference is not drafting: the largest piece, about 3.9 km² near 34.7323, -83.9354,
is land the plans put in Lumpkin County's districts and TIGERweb in Union County's, because the
Census Bureau's current county line there is not its 2020 one, and the acts define a district
naming a county as that county "as shown on the census maps for the United States decennial census
of 2020" (House Bill 1EX, section 3(b)(2)). The county layer is TIGERweb's current edition, so on
that piece of ground the County card says Union and the district cards say Lumpkin's districts,
each right about its own map. The zips are pinned by SHA-256 in
`ga/scripts/build_legislative_boundaries.py`, whose `--check-listing` confirms each is still listed
under the plan it was chosen as. Each map is simplified on its own (Douglas-Peucker at 5 m under an
8 m ceiling), which is safe because Georgia has no rule nesting House districts in Senate districts.

**THE CONGRESSIONAL MAP IS THE 2023 MAP FOR THE 120TH CONGRESS TOO.** Governor Kemp called a special
session for 17 June 2026 to redraw for 2028 and its leaders declined to take up any map, so the
3 November 2026 election uses the 2023 map, and TIGERweb's layers 0 (120th Congress) and 4 (119th)
carry the same 14 districts for Georgia, measured 2026-10-29. Unlike Louisiana's and Tennessee's,
nothing about `congress-districts.json` changes on 3 January 2027. The builder refuses on or after
3 January 2029 until a person has read which map the 121st Congress was elected from.

**THE LEGISLATORS COME FROM THE GENERAL ASSEMBLY'S OWN MEMBER DATA, READ THROUGH THE TOKEN ITS PAGE
HANDS EVERY VISITOR.** `www.legis.ga.gov` is one page whose script reads its members from the
assembly's data service at `/api/`, which answers 401 until a visitor presents a token the script
obtains for everyone, from a key it computes out of a fixed string in the same script and the
current time. Under Adam's rule of 2026-10-06 a key a page hands every anonymous visitor is page
configuration, so `ga/scripts/build_ga_legislature_roster.py` reads the key's ingredients out of the
page's own script on every run, never from a copy, and stops if the script changes shape. On
2026-10-29 every one of the 56 senators and 180 representatives was named, each with party, Capitol
office and telephone, and every one but Senate 38 and 53 with an e-mail address. **TWO FIELDS THE
FEED CARRIES DO NOT SHIP.** Some members' records carry a home or cell telephone, which the page's
script never displays (neither field name occurs in any of its scripts), so the General Assembly
does not print them beside the member and the fleet's rule on an official's own number does not
reach them; and the district address, which the page does show, was a post office box for 96 of 236
members and plainly a home for others, so none ships as an office the card would pin on the map.

**THE COUNTY CARD NAMES THE COMMISSIONERS THE ELECTION RESULTS NAME.** Every Georgia county is
governed by an elected board of commissioners or, in seven, a sole commissioner, and no state office
publishes who they are (the Department of Community Affairs' directory of local officials sits
behind a sign-in, which stays shut). So they are named from the Secretary of State's election
results (`results.sos.ga.gov`, whose robots.txt answers 404), described under Data pipeline below,
and the commission and school board districts are drawn from the Reapportionment Office's county
maps where a check against the precincts each contest was counted in passed. Measured from the
shipped file on 2026-11-10: 443 of 783 commission seats and 233 of 645 school board seats are
named, because the results site carries county contests only from November 2024 on (gaps
`ga-county-commission-members` and `ga-school-board-members`). **EACH COUNTY'S COMMISSION HAS A PAGE
OF ITS OWN** under `ga/county-commissioner/`, generated with its index `ga/county-commissioner.html`
by `scripts/build_county_pages.py` from the same file, which the weekly county officials job
regenerates; seven counties whose commission the site names nobody for get no page and are
recorded in that script's `NAMES_NOBODY` with the reason the card prints.

**ONE SCHOOL LAYER, AND FORT BENNING IS THE GROUND IT DOES NOT COVER.** TIGER holds 181 unified
districts for Georgia (the 159 county systems, 21 city systems and the Fort Stewart schools). The one
ground they leave is Fort Benning, where the Census maps the post's own schools as an elementary
district (kindergarten to grade 8, 682 km²) and splits the high school grades between the
Chattahoochee and Muscogee county systems; unified plus that one elementary district sum to exactly
the 159 counties' land. So the layer is the unified tiling alone, and its empty card says that on
Fort Benning the post's own schools answer and this app does not draw them, rather than putting two
more toggles on every reader's list for one post.

**THE CENSUS COUNTY DIVISION CARD SAYS NOBODY GOVERNS IT.** Georgia has no township governments: all
586 county subdivisions are census county divisions (FUNCSTAT S), areas the Census Bureau draws to
report its counts, and the card says so rather than presenting one as a government.

**THE CITY CARD SAYS WHEN A CITY AND ITS COUNTY ARE ONE GOVERNMENT.** Georgia has eight such
governments; seven are filed by the Census as consolidated places (Athens-Clarke, Augusta-Richmond,
Macon-Bibb, Cusseta-Chattahoochee, Georgetown-Quitman, Webster County and Echols County) and
Columbus, one government with Muscogee County, as a city. The card reads `GA_CONSOLIDATED`, keyed by
GEOID, and for the two that share their county with other cities (Athens-Clarke and Augusta-Richmond)
it says the balance of the county is the consolidated government.

**TRIBAL GOVERNMENT DRAWS THE TAMA STATE RESERVATION AND NAMES NO COUNCIL YET**
(`tribal-areas.json`, since 2026-11-13). The Census keeps one reservation in Georgia, the Tama state
reservation in Grady County (about 0.37 km2, 14 people at the 2020 census), and its card names the
Lower Muscogee Creek Tribe, which the United States does not recognize and Georgia does: House Bill
43, signed in 2024, amends Code Section 44-12-300 to recognize the Lower Muscogee Creek Tribe, Tama
Reservation, Whigham, Georgia, so the card links the bill as the Governor's office publishes it and
gives Whigham as the seat (the join in `data/tribal-government-join.json`). The Georgia Tribe of
Eastern Cherokee's state-designated tribal statistical area (about 87.8 km2) is a Census statistical
area and is not drawn, by Adam's rule that only Oklahoma's are. No council is carried yet
(`ROSTER_NOT_SOUGHT` in `scripts/build_tribal_areas.py`), recorded in gap `ga-tribal-government`.

**THE ZIP LAYER HIDES OUTSIDE GEORGIA.** A ZCTA carries no state field, so over the line the live
service answers with a neighbouring state's ZIP. The coverage test reads the shipped outline, and
the smoke test asserts both halves.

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

- Metro: Georgia (`georgia`) — https://districtry.com/ga/
- Geocoders: address Photon (Georgia-bounded type-ahead); unbounded Photon (whole-coverage, sibling-instance lookup); POI Nominatim (office-address pin lookup, Georgia-bounded, serial >=1s queue)
- Ground truth: 33.74900,-84.38900 (Georgia State Capitol grounds, 206 Washington Street SW, Atlanta, Fulton County — the west side of the grounds, chosen 123 m from the line between House Districts 58 and 59, which runs east of the Capitol (the Capitol's own address point sits 51 m from it), measured 2026-10-29 against the shipped files) → county Fulton County; us-house 5; ga-senate 36; ga-house 58. Negative point 31.40000,-80.90000 (In the Atlantic Ocean, about 22 km from the nearest point of Georgia's shipped outline — outside Georgia and outside every other instance in the fleet, and inside permalink_gate so the app answers the click and every shipped layer correctly returns nothing. Measured 2026-11-11: TIGERweb's state layer names no state here (controls: the State Capitol returns Georgia, and Tallahassee, the old point, returns Florida), and no outline in fleet-outlines.json contains it, the nearest being Georgia's. THIS POINT WAS IN TALLAHASSEE, FLORIDA (30.4383, -84.2807) until the change that published Florida (batch 2 of the state-level launch, written 2026-11-11), which put it inside Florida's outline. THE OCEAN RATHER THAN ALABAMA, which this note used to name as the next place: Alabama is in batch 3, so a point there would move again within weeks, while no instance will ever serve the ocean. South Carolina's point moved to the Atlantic for the same reason when Georgia went live.).
- Layers: 16 registered (political 6, safety 2, schools 2, geography 6); `registerLayer(` floor 10. Debug namespace `window.GeorgiaExplorer`.
- Scheduled workflows: `update-ga-congress-roster.yml` (Mon 19:23 UTC); `update-ga-legislature-roster.yml` (Tue 19:23 UTC); `update-ga-county-officials.yml` (Wed 19:41 UTC); `ga-validate-sources.yml` (1st of month 21:43 UTC).
- Source registry: `ga/scripts/validate_sources.py` (machine-checked monthly)
<!-- ==== GENERATED:END metro-facts ==== -->

## Running & testing

```bash
# From the REPO ROOT — one server, every instance:
python3 -m http.server 8000    # then open http://localhost:8000/ga/

# Behaviour gate (real Chromium boot via Playwright) — the main test:
npm install playwright@1.56.1 && npx playwright install --with-deps chromium
BASE_URL=http://localhost:8000/ga/ node ga/scripts/smoke_test.mjs

# Static gate (run after any data/app regeneration or app edit):
python3 ga/scripts/validate_index.py ga/index.html

# Coverage-wash gate (anchors + envelopes, offline against the shipped file):
python3 ga/scripts/build_metro_outline.py --check

# The three plans' shapefiles are still listed where they were chosen:
python3 ga/scripts/build_legislative_boundaries.py --check-listing

# The county map check's record: every map's verdict follows from its districts,
# every district's from its contests (offline, the record alone):
python3 ga/scripts/check_ga_county_maps.py --check

# The drawn county districts are exactly the maps that record passes:
python3 ga/scripts/build_ga_board_districts.py --check

# The precinct layer matches its record, every county is covered by its own
# precincts, and each precinct's note matches the county map check's record:
python3 ga/scripts/build_ga_precincts.py --check

# Generated-region gate: per-instance facts live ONCE in ga/metro-worksheet.json;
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
which vendors Leaflet into `ga/scripts/vendor/leaflet/` (gitignored);
`ga/scripts/smoke_test.mjs` serves it same-origin. Production reaches the CDN directly; CI runs the
same script.

## Architecture: stable core + pluggable layer modules

The metro-agnostic engine inside `index.html` is fenced with
`/* ==== ENGINE:BEGIN <name> ==== */ … ENGINE:END` markers and is **composed from the single
copy under the repo root's `engine/`** by `scripts/compose_app.py` — there is no release
channel and no per-instance copy to drift. **Never edit inside an ENGINE fence in this file** —
edit the block under `engine/` (when the change is right for every instance) and recompose.
Everything Georgia-specific lives in the `METRO:BEGIN config` block (worksheet-generated) and
this instance's own module code, between the `chamber-factory` and `hover-explorer` fences.

A layer module is registered via `registerLayer({ id, group, label, overlay, query, render })`;
this instance's three chamber layers use the fenced factory helper `registerIlgaChamber` (the
generic chamber factory both state chambers and the U.S. House card use, which renders a
vacancy record as a vacant seat with its reason and source), the four TIGERweb layers
`registerPolygonLayer` or a bespoke block, and the three nearest-N layers
`registerNearestPointLayer`. The County card is a bespoke `registerLayer` block, and the two county
district layers share `registerGaBoardDistricts`, which answers every district a point is in (a
super district and the regular one under it both answer) and joins the roster by the seats the map
check saw elected from each district. Two invariants
pervade the code: the **stale-async guard** (`if (seq !== state.sequence) return;` after every
await) and **per-layer failure isolation** (a layer's failure shows a Retry inside its own card,
never breaks the others).

**Honesty rules (non-negotiable):** officeholder data is never guessed — where no verifiable
roster source exists, cards link to the official body instead of inventing a name. Both chamber
cards degrade to the district number + the chamber's own member list on a roster miss, and a
vacant seat says it is vacant; the census-county-division and municipality cards carry no roster
at all and **say so on the card**, and the county, school-district and two county district cards say
which seats the election results cannot name and why. External strings always
render through `sanitize()`/`textContent`. Roster refreshes always land as PRs for review — never
as direct commits to main.

## Data pipeline

Pre-built layers ship as same-origin `data/app/` files, all rebuilt from a live fetch by an
operator script: `metro-outline.json` (the whole-state outline for the coverage wash,
`ga/scripts/build_metro_outline.py` — one INSIDE anchor per county plus OUTSIDE anchors in the
five neighbouring states), `state-counties.json` (`ga/scripts/build_state_counties.py`), and
`congress-districts.json`, `ga-senate-districts.json`, `ga-house-districts.json`
(`ga/scripts/build_legislative_boundaries.py` — the General Assembly's own 2023 plan shapefiles,
pinned by SHA-256, Douglas-Peucker at 5 m, refused unless BOTH the 2,000-random-point agreement
gate and the 8 m fidelity ceiling pass). Rosters: `congress-roster.json`
(`ga/scripts/build_congress_roster.py`, from unitedstates/congress-legislators) and
`ga-{senate,house}-members.json` (`ga/scripts/build_ga_legislature_roster.py`, from the General
Assembly's own member data) — both count-guarded, both refreshed weekly by CI as reviewed PRs.
`scripts/validate_chamber_rosters.py` holds both chamber files to one record per seat.

**County commissioners and county school board members are named from the Secretary of State's
official election results** (`ga-county-officials.json`, `ga/scripts/build_ga_county_officials.py`,
refreshed weekly by `update-ga-county-officials.yml`), because no state office publishes who sits
on them: the Department of Community Affairs' directory sits behind a sign-in, which stays shut.
The County card reads a county's `commission` and the School District card its `schoolBoard`; a
city school system's board is not named, and the card says so. Each seat is named for the winner of
its newest contest on `results.sos.ga.gov` whose winner has taken office (a regular winner on
1 January after the election, a special election's on election day), and a winner not yet in
office is shown as elected with the month they take office. **THE SITE CARRIES COUNTY CONTESTS ONLY
FROM 5 NOVEMBER 2024 ON**, so a seat not on a ballot since then is not listed and one whose sitting
member was elected earlier is listed with no one in it, and it shows nobody appointed to a vacancy;
the card's "Where the names come from" says all three. A primary names nobody, a contest nobody won
outright waits for its runoff, a city's board on a county ballot is set aside by its name
(`city_board`, every run printing what it set aside), and a contest naming its seat in words the
builder has not seen stops the build until a person records it in `SEAT_NAMES` with the reason.
Its `--check` (offline, in CI) re-derives every name's rule from the shipped file.

**The county commission and school board maps are drawn only where the precinct check passed**
(`ga-commission-districts.json`, `ga-school-board-districts.json` and `ga-board-district-counties.json`,
`ga/scripts/build_ga_board_districts.py`, step 3b of the launch plan, 2026-10-30). The check, step 2,
`ga/scripts/check_ga_county_maps.py`, tested each of the map office's 296 county maps against the
precincts that voted in each district contest of November 2024 and May and June 2026, read
against the office's 2024 statewide precinct map, and wrote `ga/data/source/county-map-check.json`:
which maps pass, fail, conflict with a 2026 contest, or no contest tested. The builder draws only
maps it says pass, from the very files it tested (each pinned by SHA-256 in the record), cuts each
to the Census Bureau's county line and, for a school board, takes out any city school system's
ground; it drops a detached part lying wholly within the 8 m fidelity ceiling of the line it was
cut along, and prints each one. The counties file tells the card, per district, which seats the
check saw elected from it, whether the whole county voted for them, and whether a contest of its own
confirmed its line. Every map not drawn is in gap `ga-county-commission-district-lines` or
`ga-school-board-district-lines`. Both scripts are operator steps, run again after each election
with county contests; `--check` on each runs offline in CI.

**TWO NEWTON PRECINCTS ARE UNDER EACH OTHER'S NAMES ON THE OFFICE'S 2024 PRECINCT MAP, AND BOTH
SCRIPTS CORRECT THE PAIR** (`PRECINCT_SWAPS` in `ga/scripts/check_ga_county_maps.py`, 2026-11-09).
Newton's commission and school board map failed the check on 2026-10-30, and the county's own GIS
department, asked for its current map, sent on 2026-11-09 a file whose districts lie within a
tenth of a millimetre of the office's. So the map was right and the precinct map was not: it puts
02TOWN's name on the shape of 20-STANSELLS and the other way round. The control is the State
Senate plan, which neither county file touches: on the November 2024 ballot 02-Town cast 3,574
votes for Senate District 42 and 20-Stansells 3,209 for District 43, while the shape named 02TOWN
lies in District 43 and the one named 20-STANSELLS in District 42. With the pair corrected Newton
passes on both boards and no other county's verdict moves. The table is written into the record
(`sources.precinct_map.swapped`), `build_ga_precincts.py` reads it from there and swaps the two
precincts' names when it fetches the map, and its `--check` holds each corrected precinct to the
Senate district its ballots name, offline. A pair is added only with a control of this kind.

**THE MAP WAS THEN SWEPT FOR MORE WRONG NAMES, AND IT FOUND A WRONG PAIRING IN THOMAS AND NO
OTHER SWAP** (the sweep 2026-11-10, the fix `PRECINCT_PAIRS` in `ga/scripts/check_ga_county_maps.py`
2026-11-11). Each of the 2,689 November 2024 ballot precincts the check pairs with the map was held
to the 2023 State Senate, State House and U.S. House plans, and a precinct whose votes in a chamber
fell mostly in districts its shape does not touch was flagged. Six were flagged. Newton's two are
the swap above. Thomas's two are both named PAVO/PATTEN on the map, so the ballot's "Pavo" scored
the same against both shapes and the check took the first, leaving "Patten" on the other with a
weak score. Three controls put them the other way round: the shape coded 275116 lies wholly in
State House District 173 and 275117 in District 172, and Patten cast 313 votes for District 173
and none for 172 while Pavo cast 382 for 172 (and 80 for 173, which neither shape explains); the
Census Bureau's outline of the City of Pavo lies half in 275117 and half in Brooks County, and
none of it in 275116, where Boston, Coolidge and Ochlocknee, as controls, each lie wholly in the
precinct named for them; and Patten's 430 registered voters are 71% of 275116's 603 people and
Pavo's 706 are 66% of 275117's 1,074, where the other pairing would give Pavo more voters than
people. The check now pairs the two by hand, writes the pairs into the record
(`sources.precinct_map.paired`) and stops if the map stops giving both shapes one name. Thomas's
school board District 5, whose May 2026 contest had been untestable on the weak pair, now passes,
and no other verdict moves. The precinct layer still labels both shapes PAVO/PATTEN, as the map
does. The other two flags are not wrong names: Dawson's West cast 1,921 votes for State House
District 7 and 2,526 for District 9 while its shape lies wholly in District 7, and Dawson's board
maps were voted county-wide, so no verdict depends on it; Fulton's SS11C was paired with 11C4 at a
weak score of 0.53, and a weak pair can pass a contest and cannot fail one. The sweep cannot see a
swap between two precincts that share all three districts, which is every precinct in some
counties (all 12 of Pickens's, for one).

**The precincts are the office's 2024 statewide map, and each card says what the ballots since say
about its county** (`ga-precincts.json`, `ga/scripts/build_ga_precincts.py` on the shared
`scripts/statewide_precincts.py`, 2026-10-30). The file is the one the map check read (the same
address and SHA-256, which the builder holds to the record), and the builder stops if the office's
page lists a year after 2024. The map is a year older than the 2026 ballots: in 48 counties those
ballots carry precincts that are new, lost ones, or kept names whose registered voters changed by
more than a fifth against the county's, and in 5 the November 2024 ballot named precincts the check
could not match with the map. **THE CARD STATES THIS PER COUNTY, NOT PER PRECINCT**, because the
check pairs a ballot's precinct with one on the map by name and cannot say which line moved; every
precinct carries its county's counts (`since`, `unmatched`) and `--check` holds each to the record,
so rebuilding the record without rebuilding the precincts fails CI. The counties are in gap
`ga-precinct-lines-since-2024`. 692 precincts carry only a code for a name (462 of Fulton's 480),
and the card titles them "Precinct <code>". The card links no polling-place lookup: the Secretary of
State's voter page answered this app's reader with a challenge on 2026-10-30.

**The judicial circuits are drawn from whole counties, and both the counties and the people come
from the ballots** (`ga-judicial-circuits.json` and `ga-circuit-officials.json`,
`ga/scripts/build_ga_superior_courts.py` on the shared `scripts/whole_county_courts.py`,
2026-10-30). Every county votes for its own circuit's judges and district attorney, so the newest
official ballot carrying a court contest in a county decides its circuit: the May 2026 primary places
119 counties in 43 circuits and the November 2024 general election the other 40 in eight, which
makes 51, each county in one (`--draw` draws them; the weekly run STOPS rather than redraws if a
newer ballot moves a county, because the file is cache-first). **NOT THE COUNCIL'S TABLE OF
COUNTIES**, which disagrees with the ballots about 18 counties. Judges are named from the two newest
May elections, each seat for its ballot's winner once they take office on 1 January, and the
ballot's "(I)" judge until then; a district attorney from the circuit's newest general, runoff or
special election, a primary naming nobody. **THE ADMINISTRATIVE OFFICE OF THE COURTS' DIRECTORY IS
A CHECK AND NEVER A SOURCE**: read through the Knack api id its page hands every visitor, it places
the 2024 Coweta judgeships in Coweta or West Georgia, which the ballot cannot, and holds back a
person it lists in another office in the same circuit (a district attorney now a judge, a judge now
a senior judge), the card saying why; its other disagreements print every run and change nothing,
because it carries no dates. Names match by surname and an in-order fit of the given names
(`same_person`), so a shared initial alone is not a match. A governor's appointment is on no ballot,
so a card names the seat's last winner with that election's date and says so. `pacga.org` is not
read: its robots.txt permits it, and every page says it is restricted to official state business.

robots.txt is read before the first fetch through `scripts/robots_policy.py`, with the same client
the fetches send, and a stated Crawl-delay is honoured; the legislature builder paces every host at
one second even where none is stated.

## Growing this instance

A new layer or county-level concept follows the repo's `docs/EXPANSION_GUIDE.md`. The working
order it teaches: prove the source first (a live fetch you performed), ship the boundary and its
officeholder sourcing in the same change, floor every scraped count, and record what a publisher
does NOT publish rather than guessing. When a layer ships, its row in `ga/metro-worksheet.json`
(`layers[]`, with a `source` block) is what puts it on the sources page and in every gate — a
layer cannot ship without a provenance row. Extend `LAYER_SIDEBAR_RANK` and `WATCH.md` in the
same change.
