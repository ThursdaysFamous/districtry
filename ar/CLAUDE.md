# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

districtry Arkansas: a single-file, dependency-light web app. Click a point in Arkansas (or
search an address) and it reports every civic district containing that point and who represents
you there. It serves at **districtry.com/ar/** as a folder of the consolidated districtry repo —
following the Wisconsin/Iowa shape (`docs/EXPANSION_GUIDE.md` Part 2), not the Illinois
root-scripts shape. It ships EIGHTEEN layers, and **IT IS PUBLISHED** since Adam's word of
2026-10-15 ("turn on arkansas"). It arrived dark on 2026-10-13 (no `metros.json` entry, `ar/**`
blanket-excluded from the Pages deploy), and the go-live change narrowed that exclude to the build
inputs the siblings exclude, registered the instance and regenerated every surface that counts the
fleet. `ar/WATCH.md` keeps the go-live row with its date, and `docs/AR_EXPANSION_PLAN.md` is the
record of the launch.

**The national tier** — ten of the eighteen layers draw their shapes from a national publisher and
name people from a national roster or the Arkansas State Legislature; six, the quorum court, the
townships, the precincts, the school board zones, the fire districts and the city council wards, below, are drawn from the state's own maps, and the two court layers,
below, group the Census's counties as the state's own lists do. **County** (75, Census TIGERweb, the coverage ring, and the card that names the
county judge and lists the justices of the peace), **U.S. House** (4 districts, TIGERweb geometry joined to the public-domain
unitedstates/congress-legislators roster), **Arkansas Senate** and **Arkansas House** (35 and 100
districts, TIGERweb geometry joined to the legislature's own member list and member pages), the
LIVE TIGERweb fabric — **City or Town** (`municipality`, 501), **School District** (234) and
**ZIP Code** — and three nearest-N layers from the USGS National Map (**Police Station**,
**Fire & EMS Station**, **Post Office**).

**THE CONGRESSIONAL MAP IS TIGERweb LAYER 0, AND THAT WAS MEASURED RATHER THAN ASSUMED.** Layer 0
is the 120th Congress's map, which is wrong for a state that redrew for 2026. Arkansas did not:
its four districts in layer 0 and in layer 4 (the 119th) carry the same GEOIDs and identical land
areas, every one differing by 0.00000% (2026-10-13).

**THE LEGISLATORS COME FROM THE LEGISLATURE, NOT FROM OPEN STATES.** The builder reads the one
member list on `www.arkleg.state.ar.us` (both chambers) and every member's own page
(`ar/scripts/build_ar_legislature_roster.py`). **THE LIST CANNOT TELL A SITTING MEMBER FROM A
FORMER ONE**: measured 2026-10-13 it holds 138 rows for 135 seats, a member who has left keeps
their row, and only the member's own page says why, in bold under the name ("Deceased",
"Resigned"). So every member page is read, a seat whose only row is a departed member ships as a
VACANCY RECORD naming the page that says so, and a seat with two sitting members fails the build.
That day three seats read vacant — Senate 1 and 18 and House 8 — so the cards name 33 of 35
senators and 99 of 100 representatives, each with a party, an e-mail address (the list's) and a
link to the member's own page. **THE SAME PAGES PRINT A MAILING ADDRESS AND A TELEPHONE; THE
TELEPHONE SHIPS AND THE ADDRESS NEVER IS READ**: on a senator's page the bold line under the name
is that address, sometimes a street address that may be a home, and the telephone is not labelled
as to whose line it is. The builder read neither until Adam's fleet-wide ruling of 2026-10-17 ("if
the official government source uses personal phone numbers, we publish those"), so the telephone
now ships on the member's row as printed — 97 of the 132 sitting members on 2026-10-17 — while a
number two or more members share ships on none of their rows (one that day, a state government line
printed for four members), and a value in that row that is not a telephone number stops the build.
A bold line that is neither a known status word nor an address stops the build.

**THE TOWNSHIPS ARE THE STATE'S, NOT THE CENSUS'S, AND THE CARD NAMES NOBODY.** The layer was
left out at arrival: all 1,051 county subdivisions TIGERweb carries for STATE='05' are FUNCSTAT N,
nonfunctioning legal entities (951 townships, 82 "District N" and 18 "Township N", measured
2026-10-13), and no source naming constables had been read. Since 2026-10-15 the done standard's
level 14 (Adam, 2026-10-14) asks every state to draw its subdivision boundaries whether or not
they govern anyone, and **THE CENSUS'S MAP OF ARKANSAS IS OUT OF DATE, SO IT IS NOT THE ONE
DRAWN.** A county court divides its county into townships and changes their lines by order
(Arkansas Code 14-14-401), and the state's mapping office publishes the current lines as one
layer, TOWNSHIP_POLITICAL_DIVISION. Measured 2026-10-15 it holds 820 townships in 75 counties
against TIGERweb's 1,051, the two disagree about how many townships a county has in 27 counties,
and where that was checked the state is right: TIGERweb still draws 38 townships in Washington
County, where a 2013 court order (upheld in Clowers v. Edwards, 2020 Ark. 367) left 3, and nine
numbered districts in Scott County, where constables are elected from named townships that are
among the state's 25. So `county-subdivision` ("Township") draws the state's map from
`ar-townships.json`, and its card says a township has no government of its own, that its voters
elect a constable for a two-year term (article 7, section 47 of the state constitution) whom this
map does not name, and where the lines come from. A justice of the peace district is a different
line. The state's layer has no description, no edit date and no record of changes, so
`ar/scripts/build_ar_townships.py --watch` is the only way to tell that it moved
(`ar/WATCH.md`).

**ELECTION PRECINCTS ARE DRAWN SINCE 2026-10-15, FROM WHAT EACH COUNTY REPORTS TO THE STATE.**
`voting-precinct` draws all 2,920 precincts from the Arkansas GIS Office's statewide layer,
published with the Secretary of State's Elections Division as each county's voter registration
system holds them. It is pre-built by `ar/scripts/build_ar_precincts.py` through the fleet module
`scripts/statewide_precincts.py` at Douglas-Peucker 4 m (9.3 MB, 2.44 MB gzipped), so a click is
answered from the file and no point leaves the browser. **A PRECINCT IN PIECES IS SEVERAL
RECORDS**: the layer has 2,928 records for 2,920 precincts, seven precincts in Washington,
Franklin, Sebastian and Pope counties being published one record per piece, and they are joined
into one precinct each so a reader in any piece gets its card. The card names the precinct and its
county, says a precinct elects no one, gives the date the county's last change was recorded where
the layer has one (on about half the records; a precinct with none says the state's map gives no
date), states the 4 m, and links the state's polling-place lookup. Half the records undated, a layer
description that still says the data was finalized in 2012, and pieces of one precinct dated more
than three years apart are evidence for the state-publishing ask. The layer answers 200 records a
request and the office's open-data host asks for 60 seconds between requests, so a build or a
re-check takes about fifteen minutes. The quarterly re-check is in `ar/WATCH.md`.

**THE COURT OF APPEALS DISTRICTS AND THE 28 JUDICIAL CIRCUITS ARE DRAWN SINCE 2026-10-16, FROM
WHOLE COUNTIES, AND NAME NOBODY YET.** `ar-court-of-appeals` and `ar-circuit-court` dissolve the
county fabric this instance ships, by `ar/scripts/build_ar_court_districts.py` through the fleet
module `scripts/whole_county_courts.py`, from the sources kept in `ar/data/source/courts/`. The
seven Court of Appeals districts follow Act 1812 of 2003 as the Arkansas GIS Office's metadata for
its own Appeals Court Districts layer quotes it, because the official Code is published only by
LexisNexis behind a page that needs a browser's scripts, and the two free copies tried refuse this
project's client; the court's own 2023 district map, an image, agrees by eye. The 28 circuits
follow the Administrative Office of the Courts' circuit judge directory, which lists every judge
under every county the judge serves: the build stops if any judge serves only some of a circuit's
counties, pins the statewide count at 126 judges, and holds both lists county by county to the
state's own court layers, which were drawn on Census 2000 blocks and so disagree with the 2020
counties by slivers (no county is less than 98.57% inside its own unit). **FIVE CIRCUITS ARE
DIVIDED INTO ELECTION SUBDISTRICTS THAT ARE NOT DRAWN**: a 1991 federal court order (Hunt v. State
of Arkansas) created two in each of the 1st, 2nd, 6th, 10th and 11th West, which split fifteen
counties, and which judgeships each subdistrict elects is set by that court and was not read, so
those circuits are drawn whole and their cards say so. The Court of Appeals card says how many of
the court's twelve judges the district elects (two, or one in Districts 5 and 7) and that the
court hears appeals from the whole state; the circuit card gives the circuit's number of judges,
says they are elected in nonpartisan elections for six-year terms, and links the directory. Neither
names a judge (gaps `ar-appeals-judges` and `ar-circuit-judges`): both of the court system's pages
name them, so that is ours to build, as a weekly roster. The 19th West gains an eighth judge on 1
January 2027 (Act 220 of 2025), a dated row in `ar/WATCH.md` beside the annual re-check. The two
rank second and third by area, under the U.S. House: a Court of Appeals district averages 19,683
km2 and a circuit 4,921, just over a Senate district's 3,937. A law setting court districts that
has no free copy anyone can read is evidence for the state-publishing ask.

**SCHOOL BOARD ZONES ARE DRAWN SINCE 2026-10-16, FROM THE SECRETARY OF STATE'S STATEWIDE LAYER.**
`school-board-district` (labelled School Board Zone) draws the 965 zones the boards of 176 school
districts elect members from, from the Arkansas GIS Office's `SCHOOL_BOARD_ZONES` layer, which the
Secretary of State compiles for election administration. It is pre-built by
`ar/scripts/build_ar_school_board_districts.py` through the fleet module
`scripts/published_district_layers.py`. The card names the zone and its school district, and where
a board has resolved to elect every member at large and is changing a seat at a time, says when it
resolved, from the GIS Office's notes of 9 April 2026 read through the Internet Archive because the
page now redirects. A board elected wholly at large has no zones, and the empty card says so. No
statewide list of board members has been found, so the card names nobody (gap
`ar-school-board-members`). The layer states no licence, which is evidence for the publishing ask.
The quarterly re-check is in `ar/WATCH.md`.

**FIRE DISTRICTS ARE DRAWN SINCE 2026-10-16, FROM THE MAP STATE LAW HAS EACH ONE FILE, AND NAME
NOBODY.** `fire-district` draws 971 fire districts from the Arkansas GIS Office's `FIRE_DISTRICTS`
layer, which its own description calls the fire protection districts of the state: A.C.A.
12-10-329, as that description puts it, has every fire district keep a map certified by the mayor,
county judge or county fire coordinator and send it to the GIS Office. It is pre-built by
`ar/scripts/build_ar_fire_districts.py` through `scripts/published_district_layers.py` at
Douglas-Peucker 4 m (6.6 MB, 1.99 MB gzipped). **THE MAP IS NOT A TILING, SO THE CARD LISTS EVERY
DISTRICT AT A POINT**: measured 2026-10-16, 134 pairs of districts overlap on 7.3 square miles, and
0.75% of the state is in no record, in 5,798 pieces, most of them under a tenth of a square mile. Siloam Springs is filed three times, two of
them overlapping, and is joined into one district dated by the latest record (the shared builder's
`part_latest`); four records label ground rather than naming a district ("Unserviced" and three
others), and the card quotes the label and claims nothing more; six names are used twice, in
different counties, so the card and the hover give each district's counties. The card names the
district and its counties, the date the map gives its lines and, for 90 districts, links the record
filed for them, and leaves out the map's type codes, which nothing the GIS Office publishes
defines. The map names nobody who runs a district (gap `ar-fire-district-boards`), states no
licence, and dates 699 of its 973 records the same day, all evidence for the publishing ask. The
quarterly re-check is in `ar/WATCH.md`.

**THE 19 CITIES ABOVE 25,000 PEOPLE NAME THEIR MAYOR AND COUNCIL SINCE 2026-10-16, AND THE TWELVE
THAT ELECT BY WARD DRAW THEIR WARDS.** No state office publishes who holds Arkansas's city offices,
so `ar/data/source/ar-city-council-seats.json` writes each city's mayor and council down by hand
from the city's own pages, and `ar/scripts/build_ar_city_councils.py`, through the fleet module
`scripts/city_councils.py`, re-reads every page it cites on each build and refuses to write unless
every name is on its page. The City or Town card lists them. Whether a city elects its council by
ward or by the whole city is set by its own ordinances and recorded nowhere statewide, so it was
measured from the ballot: seven of the 19 tie every seat to a ward and elect it citywide, and their
wards are not drawn, because a reader in one votes for every seat. `city-ward` (labelled City
Council District) draws the 56 wards of the other twelve from the Arkansas GIS Office's
`MUNICIPAL_WARDS` layer, pre-built by `ar/scripts/build_ar_city_wards.py` through
`scripts/published_district_layers.py` at Douglas-Peucker 4 m, and names the members each ward's
own voters elect; Hot Springs calls its wards districts, and the card does too. Fort Smith's site
refuses this project's own token, so its board page is read with Chrome and its client hints, and
the measurement that allows it is in the builder. The Arkansas Municipal League's directory, the
only statewide list, gives no ward or position and disagreed with five of twelve cities' own pages
when both were read, so it is not used. The 482 smaller cities and towns name nobody (gap
`ar-municipal-officeholders`), and the ward map states no voting rule and no licence and says it is
not the legal boundaries, all evidence for the publishing ask. The quarterly re-checks are in
`ar/WATCH.md`.

**ONE SCHOOL LAYER, LABELLED WITHOUT A QUALIFIER.** TIGER's unified tiling holds 234 districts
for Arkansas and its elementary and secondary tilings hold none, and the unified districts' land
area sums to the 75-county total (134,659 km²) — so the layer is "School District", the North
Carolina shape, and its id stays `school-district-unified` because a layer id is a public
address.

**THE ZIP LAYER HIDES OUTSIDE ARKANSAS.** A ZCTA carries no state field, so over the line the
live service answers with a neighbouring state's ZIP (the Texas negative point gives 75570,
against the Capitol's 72201, measured 2026-10-13). The coverage test reads the shipped outline,
and the smoke test asserts both halves.

**THE FLAGSHIP IS THE QUORUM COURT, AND ITS DISTRICTS AND ITS PEOPLE COME FROM DIFFERENT
PLACES.** Every county elects a county judge, who runs the county, and a quorum court of 9 to 15
justices of the peace, each from a district. The `quorum-court` layer draws all 775 districts from
the state's mapping office (`ar/scripts/build_ar_quorum_court_districts.py`); the county judge
comes from the state courts' directory and the justices from the Association of Arkansas
Counties' county pages, which list each court WITHOUT districts (`ar/scripts/build_ar_county_officials.py`,
scheduled weekly). On Adam's rulings of 2026-10-13 a district's justice comes from TWO places: the county's
own site where it numbers them ("District, else list" — 20 counties, 218 districts, measured by
surveying every county that day), and everywhere else the association's 2024 general election
results for justices of the peace ("Use 2024 list"), a winner being named ONLY while the
association's current list for the county still includes that person, re-checked on every rebuild. **THE
RESULTS ARE A RECORD OF AN ELECTION, NOT OF WHO SITS NOW, AND THE COUNTY'S OWN LIST WINS FOR A
MEASURED REASON**: on the 20 counties that number their own, the rule named 203 districts and 202
agreed with the county; the other was Carroll District 1, whose 2024 winner the county shows
appointed to District 2 since — a move the results cannot show and the surname check cannot catch.
The results live in `ar/data/source/aac-2024-jp-results.json`, read once by `--read-results` with
the PDF's SHA-256, and `--check` re-derives every county's named districts from that file and the
shipped list offline. On 2026-10-13 the cards named 737 of 775 districts; the other 38 are two seats
the county lists vacant, 27 whose winner has left, 5 with no 2024 winner and 4 whose names cannot
be matched with certainty, and each card says which. **THE STATE COURTS' DIRECTORY WAS THE STALE
PUBLISHER, NOT THE ASSOCIATION**: in all five counties where the two named different judges (Boone,
Cleveland, Desha, Jefferson, Sevier) a third source sided with the association, so a government
list is not the authority by being a government's, and each disagreement is recorded in
`JUDGE_DISAGREES` with the source that settled it. **Every one of those seats is on the 3 November
2026 ballot and the new terms start on 1 January 2027**; every county is re-read in January (Adam's
"Now, then January"), when the 2026 results replace the 2024 ones if the association publishes
them the same way. What is still missing is gap `ar-quorum-court`, beside
`ar-municipal-officeholders` and `ar-school-board-members`.

**THE WEEKLY COUNTY-OFFICIALS JOB HAS NEVER COMPLETED, SO THE APP STATES A DATE RATHER THAN A
SCHEDULE.** Its first run (scheduled 2026-10-14, re-run 2026-10-15) failed because `arcounties.org`
answers GitHub's servers with HTTP 403. That is an access control and is not worked around, so
`ar-county-officials.json` stays as read on 2026-10-13, and the county and quorum court cards, the
sources page and every county's page say "read on 2026-10-13" rather than "every week". When the
job does complete, the workflow regenerates the county pages in the same pull request.

**EACH COUNTY HAS A QUORUM COURT PAGE**, `ar/quorum-court/<county>.html`, indexed from
`ar/quorum-court.html` and generated by `scripts/build_county_pages.py` from the same file the card
reads. A district's justice is placed exactly as the card places them (the county's own numbered
list, else the 2024 results while the winner is still on the association's list), and every
justice the association lists that no source places is printed in a section of its own, so each
page names every person on the association's list exactly once: 75 judges and 772 justices on
2026-10-15. The county judge leads the page and is not counted as a member of the court, because
under Amendment 55 of the state constitution the judge presides over the quorum court without a
vote.

**NO TRIBAL LAYER, BECAUSE NO TRIBAL NATION'S LAND LIES IN ARKANSAS.** Measured with
`scripts/tribal_areas.py --report Arkansas` on 2026-10-13: no federal reservation, no
off-reservation trust land and no state reservation. Two Oklahoma Tribal Statistical Areas
(Cherokee and Choctaw) reach across the state line by a sliver, and a statistical area is never
drawn under the fleet's rule, so there is no gap record either — a reader-facing gap would say a
tribal government is missing where none governs.

**THE CHAMBER BOUNDARIES USE DOUGLAS-PEUCKER AT `interval=20`**, inherited from North Carolina's
measurement and re-measured here: worst stray 21.2 / 21.6 / 21.8 m (U.S. House, Senate, House)
against the 25 m ceiling the builder gates, with Arkansas's median source step 23.98 / 23.69 /
23.85 m in the same order, and 0 districts over the ceiling in any chamber. The coverage outline
is ONE ring, 2,197 vertices, read from `build_metro_outline.py --check`.

**There is no build step, no framework, and no server-side code.** The app — styles, engine,
and layer modules — lives inline in `index.html`. `sw.js` is the service worker;
`data/app/*.json` are runtime-fetched data files; `data/state/` carries the bootstrap state
config (`build_congress_roster.py` reads its FIPS/USPS/seat count — it ships in the repo and is
excluded from the Pages deploy). `sources.html` carries the generated per-layer provenance
matrix and `faq.html` the common questions; `congress.html` and `state-legislature.html` are
generated by `scripts/build_legislator_pages.py` with their tables from
`scripts/build_officeholder_tables.py`, and `quorum-court.html` with its per-county pages by
`scripts/build_county_pages.py`. All of them compose from the same shared engine blocks as every
other instance via `scripts/compose_app.py`.

<!-- ==== GENERATED:BEGIN metro-facts ==== -->
**Metro facts** (generated from `metro-worksheet.json` — edit the worksheet and run
`python3 scripts/generate_metro_files.py`; hand-edits here fail CI):

- Metro: Arkansas (`arkansas`) — https://districtry.com/ar/
- Geocoders: address Photon (Arkansas-bounded type-ahead); unbounded Photon (whole-coverage, sibling-instance lookup); POI Nominatim (office-address pin lookup, Arkansas-bounded, serial >=1s queue)
- Ground truth: 34.74650,-92.28960 (the State Capitol, Little Rock, Pulaski County) → county Pulaski County; us-house 2; ar-senate 14; ar-house 74; quorum-court 6; county-subdivision Big Rock Township; voting-precinct Precinct 098; ar-court-of-appeals 6; ar-circuit-court 6th Judicial Circuit; fire-district Little Rock. Negative point 33.40000,-94.40000 (near New Boston, Bowie County, TEXAS, south of the Red River that forms the state line there — outside Arkansas, and inside permalink_gate so the app answers the click and every shipped layer correctly returns nothing. Measured 2026-10-13: TIGERweb's county layer names Bowie County, Texas at this point (control: the Capitol anchor returns Arkansas), and the Census's ZIP layer answers 75570 there, which is the neighbouring-state answer the ZIP layer's coverage test exists to hide. TEXAS'S OUTLINE HAS COVERED THIS POINT SINCE the change that published Texas (batch 2 of the state-level launch, written 2026-11-11), AND THE POINT STAYS: measured that day on a 0.02-degree grid, no ground in this app's gate lies more than 2 km from every outline in fleet-outlines.json, because all six neighbours (Missouri, Tennessee, Mississippi, Louisiana, Texas and Oklahoma) are served. It is still outside Arkansas and outside every shipped boundary file, which is all the checks that boot on it ask, and a selection the app makes itself never leaves, as Illinois's and Indiana's points inside live neighbours already show. The click that must stay here (check 1a2-ii) moved to the Gulf of Mexico, and Texarkana, Texas, which it used to click, became a Texas routing case in 1a2.).
- Layers: 18 registered (political 7, safety 3, schools 2, geography 6); `registerLayer(` floor 16. Debug namespace `window.ArkansasExplorer`.
- Scheduled workflows: `update-ar-congress-roster.yml` (Mon 17:23 UTC); `update-ar-legislature-roster.yml` (Tue 17:23 UTC); `update-ar-county-officials.yml` (Wed 17:23 UTC); `ar-validate-sources.yml` (1st of month 19:43 UTC).
- Source registry: `ar/scripts/validate_sources.py` (machine-checked monthly)
<!-- ==== GENERATED:END metro-facts ==== -->

## Running & testing

```bash
# From the REPO ROOT — one server, every instance:
python3 -m http.server 8000    # then open http://localhost:8000/ar/

# Behaviour gate (real Chromium boot via Playwright) — the main test:
npm install playwright@1.56.1 && npx playwright install --with-deps chromium
BASE_URL=http://localhost:8000/ar/ node ar/scripts/smoke_test.mjs

# Static gate (run after any data/app regeneration or app edit):
python3 ar/scripts/validate_index.py ar/index.html

# Coverage-wash gate (anchors + envelopes, offline against the shipped file):
python3 ar/scripts/build_metro_outline.py --check

# Generated-region gate: per-instance facts live ONCE in ar/metro-worksheet.json;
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
which vendors Leaflet into `ar/scripts/vendor/leaflet/` (gitignored);
`ar/scripts/smoke_test.mjs` serves it same-origin. Production reaches the CDN directly; CI runs the
same script.

## Architecture: stable core + pluggable layer modules

The metro-agnostic engine inside `index.html` is fenced with
`/* ==== ENGINE:BEGIN <name> ==== */ … ENGINE:END` markers and is **composed from the single
copy under the repo root's `engine/`** by `scripts/compose_app.py` — there is no release
channel and no per-instance copy to drift. **Never edit inside an ENGINE fence in this file** —
edit the block under `engine/` (when the change is right for every instance) and recompose.
Everything Arkansas-specific lives in the `METRO:BEGIN config` block (worksheet-generated) and
this instance's own module code, between the `chamber-factory` and `hover-explorer` fences.

A layer module is registered via `registerLayer({ id, group, label, overlay, query, render })`;
this instance's three chamber layers use the fenced factory helper `registerIlgaChamber` (the
generic chamber factory both state chambers and the U.S. House card use, which renders a
vacancy record as a vacant seat with its reason and source), and the three nearest-N layers use
`registerNearestPointLayer`. Two invariants pervade the code: the **stale-async guard**
(`if (seq !== state.sequence) return;` after every await) and **per-layer failure isolation**
(a layer's failure shows a Retry inside its own card, never breaks the others).

**Honesty rules (non-negotiable):** officeholder data is never guessed — where no verifiable
roster source exists, cards link to the official body instead of inventing a name. Both chamber
cards degrade to the district number + the legislature's own member list on a roster miss, and
a vacant seat says it is vacant and why; the school-district card carries no roster at all and
**says so on the card**, and the municipality card names the mayor and council of the 19 cities
above 25,000 people and says so on the card for every other city and town. External strings always render through
`sanitize()`/`textContent`. Roster refreshes always land as PRs for review — never as direct
commits to main.

## Data pipeline

Pre-built layers ship as same-origin `data/app/` files, all rebuilt from a live fetch by an
operator script: `metro-outline.json` (the whole-state outline for the coverage wash,
`ar/scripts/build_metro_outline.py` — one INSIDE anchor per county, all 75 correct, plus eleven
OUTSIDE anchors in Missouri, Tennessee, Mississippi, Louisiana, Texas and Oklahoma; the
Louisiana one is keyed `Monroe (Ouachita Parish, Louisiana)` because Arkansas has a Monroe
COUNTY and the builder's county lookup would read the bare city name as that county),
`state-counties.json` (`ar/scripts/build_state_counties.py`), and `congress-districts.json`,
`ar-senate-districts.json`, `ar-house-districts.json` (`ar/scripts/build_legislative_boundaries.py`
— statewide TIGERweb, mapshaper-simplified with Douglas-Peucker, refused unless BOTH the
2,000-random-point agreement gate and the 25 m fidelity ceiling pass), and
`ar-quorum-court-districts.json` (`ar/scripts/build_ar_quorum_court_districts.py` — the state's
own layer of every county's justice of the peace districts, read four pages at a time at the
state portal's 60 seconds, refused unless there are 775 districts in 75 counties, each county
numbered 1..n at one of the four counts state law allows, the agreement gate and fidelity
ceiling pass, and every county's districts cover that county's own outline; it records a
fingerprint of the layer's attributes so the weekly workflow's `--watch` can say when a county
redraws), and `ar-townships.json` (`ar/scripts/build_ar_townships.py` — the state's own township
layer, read at the portal's 60 seconds, refused unless there are 820 townships in 75 counties,
each name is in one of the four shapes the state writes, the agreement gate and the 25 m fidelity
ceiling pass, and every county's townships cover that county's own outline; it records a
fingerprint of the layer's names and areas, which `--watch` compares with the live layer).
Rosters:
`congress-roster.json` (`ar/scripts/build_congress_roster.py`, from unitedstates/congress-legislators)
and `ar-{senate,house}-members.json` (`ar/scripts/build_ar_legislature_roster.py`, from the
legislature's own pages) and `ar-county-officials.json` (`ar/scripts/build_ar_county_officials.py`
— each county judge from the state courts' directory and each county's justices of the peace
from the Association of Arkansas Counties' page for that county, paced at the association's
20 seconds) — all count-guarded, each scheduled weekly by CI as a reviewed PR (the county-officials
job has not completed yet, above). The
legislature builder writes neither file unless BOTH chambers pass: one record per seat (a member
or a vacancy), no fewer than 30 senators and 90 representatives named, every district inside
the chamber's range, the member page's own title, district and surname agreeing with the list, and at
least 90% of named members carrying an e-mail address. A vacancy keeps the date it was first
recorded across weekly rebuilds. `scripts/validate_chamber_rosters.py` holds both files to one
record per seat.

robots.txt is read before the first fetch through `scraper_common.require_robots_once`, with the
same client the fetches send. `www.arkleg.state.ar.us`'s robots.txt (97 bytes, beginning with a
byte-order mark, read 2026-10-13) is `User-agent: *` / `Allow: /` plus two groups naming
ChatGPT's crawlers, which do not bind this client; it states no Crawl-delay, and the member pages
are paced at two seconds anyway. That host reset the connection on about one request in five on
2026-10-13, so each fetch is retried. The weekly workflow scrapes ONCE and carries the rebuilt
files across its branch cut rather than reading all 139 pages a second time.

## Growing this instance

A new layer or county-level concept follows the repo's `docs/EXPANSION_GUIDE.md`. The working
order it teaches: prove the source first (a live fetch you performed), ship the boundary and its
officeholder sourcing in the same change, floor every scraped count, and record what a publisher
does NOT publish rather than guessing. When a layer ships, its row in `ar/metro-worksheet.json`
(`layers[]`, with a `source` block) is what puts it on the sources page and in every gate — a
layer cannot ship without a provenance row. Extend `LAYER_SIDEBAR_RANK` and `WATCH.md` in the
same change.
