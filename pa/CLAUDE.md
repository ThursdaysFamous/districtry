# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

districtry Pennsylvania: a single-file, dependency-light web app. Click a point in Pennsylvania
(or search an address) and it reports every civic district containing that point and who
represents you there. It serves at **districtry.com/pa/** as a folder of the consolidated
districtry repo, following the Missouri shape (`docs/EXPANSION_GUIDE.md` Part 2). It is the
first state of batch 1 of the state-level launch Adam asked for on 2026-11-10 (Pennsylvania,
Nevada, Arizona, New Jersey, New Hampshire): built dark, with the deploy excluding `pa/**`, and
opened with the rest of its batch in one go-live change on Adam's own "merge", which narrowed
that exclude, added its `metros.json` entry and gave it a `layer-concepts.json` column.
Its `metro_center`, which only biases the address search toward a point, moved at go-live from
41.12,-77.6 to 40.26,-76.88 (the State Capitol), because the old point sits inside New York's fleet
box and `validate_index.py` refuses a sibling's box that holds an instance's centre.

**The layers** draw their shapes from the Census Bureau and name people from a national roster
or the General Assembly's own pages: **County** (`county`, 67, Census TIGERweb, the state
outline the coverage wash covers), **U.S. House** (17 districts, TIGERweb geometry joined to the
public-domain unitedstates/congress-legislators roster), **Pennsylvania Senate** and **House**
(50 and 203 districts, TIGERweb's 2026 state legislative districts joined to each chamber's own
member pages), the TIGERweb fabric drawn from mirrored tile archives — **City, Borough or
Township** (`municipality`, 2,568 county subdivisions), **School District**
(`school-district-unified`, 500) and **ZIP Code** — and three nearest-N layers from the USGS
National Map (**Police Station**, **Fire & EMS Station**, **Post Office**) and **Voting Precinct**
(`voting-precinct`, 5,939 precincts in 22 of the 67 counties, from each county's own map).

**COVERAGE IS ONE TIER, THE WHOLE STATE.** Every county is answered by every layer but Voting
Precinct, which draws 22 of the 67, so
`metro-outline.json` is the state outline and the wash has no lighter band (`coverage_key` with
`outside` and `edge` only).

**THE CONGRESSIONAL MAP IS THE 2022 MAP, FROM TIGERweb LAYER 0 (THE 120TH CONGRESS).** The
Supreme Court of Pennsylvania drew the 17 districts in February 2022. Measured 2026-11-10, layer 0
and layer 4 (the 119th Congress's) carry the same 17 districts, every intersection-over-union 1.0,
so layer 0 is right before and after 3 January 2027. `pa/scripts/build_legislative_boundaries.py`
refuses if the two stop matching before that date, and refuses on or after 3 January 2029 so a
person reads which map the 2028 election used before anything is drawn.

**THE TWO CHAMBERS ARE TIGERweb's 2026 STATE LEGISLATIVE DISTRICTS (layers 1 and 2)**, the plan
the Legislative Reapportionment Commission adopted in 2022. Measured 2026-11-10 against the 2024
vintage: 49 of 50 Senate districts identical (District 22 IoU 0.99986) and 199 of 203 House
districts identical (lowest District 118, 0.99960). Each map is simplified on its own
(Douglas-Peucker at 5 m under an 8 m ceiling), which is safe because 203 House districts do not
nest in 50 Senate districts.

**THE LEGISLATORS COME FROM THE GENERAL ASSEMBLY'S OWN PAGES** (`www.palegis.us`,
`pa/scripts/build_pa_legislature_roster.py`): each chamber's member list gives the name, party and
district, and each member's page the Capitol office, its mailing box and its telephone. 36 of the
50 senators carry the e-mail address the Senate list writes into the page; the other 14 and every
House member link a contact form instead, which is not carried. District offices are printed and
never read, because the builder cannot tell one from a member's home, and every Capitol office
must name a Harrisburg Capitol ZIP code (171xx) or the build refuses it. The fax line is never
read. robots.txt read 2026-11-10: its one group names an accessibility scanner, so nothing binds
these fetches; the host is paced at one request a second regardless.

**EVERY PART OF PENNSYLVANIA'S LAND IS IN ONE MUNICIPALITY**, and the Census files each as a
county subdivision, so the City, Borough or Township layer is TIGERweb's county subdivisions
(Places_CouSub_ConCity_SubMCD layer 1), not its incorporated places. Measured 2026-11-10 across the
2,568 records: 1,544 townships, 960 borough pieces, 56 city pieces, 6 home rule municipalities and
the town of Bloomsburg. A city or borough crossing a county line is one record per county, so the
card names the county of the part the point is in. One record is not a municipality:
Pennsylvania's part of Lake Erie, filed as "County subdivisions not defined" (LSADC 00), which
the card answers as the lake. One township, Cold Spring in Lebanon County, is recorded as an
inactive government, and its card says so.

**THE SCHOOL LAYER IS ONE TILING.** TIGER holds 500 unified districts for Pennsylvania and no
elementary or secondary ones. Its 501st record is not a district: the Census files Pennsylvania's
part of Lake Erie as "School District Not Defined" (GEOID 4299997, no land, 1,950.9 km2 of water,
measured 2026-11-10), and the card answers it as the lake, the way the municipality card answers
the lake's own placeholder. No board member is named yet (gap `pa-school-board-members`).

**THE COUNTY CARD NAMES EACH COUNTY'S GOVERNMENT SINCE 2026-11-28, FROM THE COUNTY'S OWN
WEBSITE.** No state office lists them, so `pa/data/source/pa-county-commissioner-seats.json`
writes each county's names down by hand from its own page, and
`pa/scripts/build_pa_county_commissioners.py` re-reads every page and refuses to write unless every
name is on it (the proof `scripts/city_councils.py` uses). The County Commissioners Association of
Pennsylvania's directory was used only to find the websites. Sixty counties elect three
commissioners, all together by the whole county every four years in an odd-numbered year
(Pennsylvania Constitution, Article IX, section 4, read on palegis.us): last in 2023, next in
November 2027, so nothing changes in January 2027. Westmoreland and Clinton answer this project's
reader with HTTP 403 and Schuylkill's and Somerset's robots.txt disallow every reader, so those four
were read once by hand in Adam's Chrome and are proved against the dated excerpts in
`pa/data/source/commissioners/`; their cards say so. Huntingdon and Mifflin send their certificate
without its intermediate, read with the pinned `godaddy-tls-dv-r1v1` in `scripts/aia_bundle.py`, and
Lehigh with `godaddy-g2`. Franklin's commissioners page names nobody, so its names are proved on the
county's own release of its 2027 budget. Jefferson names commissioners only by surname, so its card
names nobody and says why; Columbia's page prints full names since its re-read of 2026-12-13. The seven home rule counties (Allegheny, Delaware, Erie,
Lehigh, Luzerne, Northampton, Philadelphia) are governed by councils: the card names the elected
executive (Philadelphia's mayor) and every council member, with each member's seat where the council
prints one for everyone, and since 2026-12-14 the County Council District layer (`county-commissioner`,
`pa/scripts/build_pa_council_districts.py`) draws Allegheny's 13, Erie's 7 and Philadelphia's 10
council districts from each government's own map; Lehigh's are not drawn, because its page does not
say which commissioner holds which district. Northampton's council is
withheld while its page advertises a District 3 vacancy (`WATCH.md`). `build_county_pages.py` reads
the file for the status report and writes no Pennsylvania county pages yet (`HELD_INSTANCES`). Row
officers are still not named (gap `pa-county-officials`).

**THE CITY, BOROUGH OR TOWNSHIP CARD NAMES EVERY MUNICIPALITY'S MAYOR AND GOVERNING BODY SINCE
2026-11-28, FROM THE STATE'S LIST OF LOCAL OFFICIALS.** The Department of Community and Economic
Development's Municipal Statistics keeps a list each municipality updates itself;
`pa/scripts/build_pa_municipal_officials.py` reads its whole-state CSV export (one 11 MB request)
weekly (`update-pa-municipal-officials.yml`) and keeps official codes 01 to 19 (mayor, president or
chair, and members) of every municipality, names and titles only. The export also carries home
addresses, telephone numbers, e-mail addresses, party and sex, which are never read. A row whose term
ended on the first Monday of a past January, or whose name is one word, is left out and counted on
the card; a title or role typed around a name is taken off; a name typed in capitals stays so. Titles
are the state's by class (a home rule municipality may use others, and the card says so). Each report
municipality is matched to its county subdivision by county, name and kind; the other pieces of a
borough across a county line take its officials; Sandy Township, which the Census still draws, takes
the City of DuBois's (they consolidated on 5 January 2026), and Cold Spring, inactive, takes none.
2,554 municipalities and 12,683 officials on 2026-11-28. The list has no ward field, so which member
represents a point where a municipality elects by ward is not known and no ward is drawn (gap
`pa-municipal-officeholders`).

**THE COURT LAYER DRAWS PENNSYLVANIA'S 60 JUDICIAL DISTRICTS AND NAMES THEIR JUDGES**
(`pa-judicial-district`, since 2026-11-27). Each district is one county or two (seven districts of
two counties), dissolved from `state-counties.json` by `scripts/build_state_courts.py` from the
Unified Judicial System's Judicial Districts page. Judges come from the feed the Common Pleas Judges
page fills its table from (`/api/judgeView`, judge type 1, fifteen at a time); a judge is placed by
the feed's county, senior judges are not kept, a record printed "(Vacant) <name>" is an open seat,
and Philadelphia Municipal Court's President Judge, whom the feed carries, is left out by
`PA_OTHER_COURT` (checked against courts.phila.gov). 449 judges on 2026-11-27. 42 Pa.C.S. section
911 (read as the General Assembly's PDF) sets each district's number of judges, 470 in all, and the
fetch stops if a district lists more; it lists fewer in seven, and an open-seat record beside a
district already full (Chester, Columbia-Montour on 2026-11-27) is not shown. They are kept as a
dated excerpt in `data/source/courts/pa-courts.txt` and shipped network-first as
`pa-district-judges.json`. Judges are elected in odd-numbered years for ten-year terms, then
retained by yes or no votes (How Judges Are Elected page). No job refreshes the names; the monthly
re-read is a row in `WATCH.md`.

**THE VOTING PRECINCT LAYER DRAWS 22 OF THE 67 COUNTIES, EACH FROM THE COUNTY'S OWN MAP**
(`voting-precinct`, since 2026-11-29, on Adam's "Every county" of that day). Each county board of
elections keeps the county's precincts (the state calls them election districts) and no state office
publishes one map of them, so `pa/scripts/build_pa_precincts.py` reads the layer each county (for
Philadelphia, the city) publishes through the fleet module `scripts/statewide_precincts.py` and its
`CountyLayers` fetcher: Philadelphia (1,703 divisions), Allegheny (1,327), Montgomery (431), Delaware
(383), Bucks (304), Chester (230), Berks (205), Washington (180), York (161), Dauphin (158), Erie
(149), Cambria (125), Schuylkill (125), Cumberland (119), Centre (87), Franklin (73), McKean (42),
Bedford (40), Wyoming (28), Union (27), Snyder (25, from Union County's layer) and Pike (17), 5,939 in
all, where 63.3% of Pennsylvanians lived in 2020. The card prints each name or number as the county
writes it. Where a county's own numbers repeat (Berks, Delaware) or are missing (Dauphin's
Susquehanna Township), the name is the key. The counties' maps reach past their lines (Berks's by 5
km2), so each precinct is cut to its county's Census outline (`clip_to_county`), the 623 overlaps
inside a county are resolved and the drawn lines are trimmed (`trim_drawn`); Erie has a cover floor
of its own because its county file carries its share of Lake Erie. Douglas-Peucker at 4 m (7.7 MB,
1.65 MB gzipped). Census 2020 blocks put 309 people in no precinct: 95 in small gaps between
Washington County's precincts, 34 on Erie's shore of Presque Isle Bay, and 180 in narrow strips along
county edges. THREE COUNTIES' TERMS SHAPE THE CARD: Berks's require the sentence "Information is
based on geospatial data from the County of Berks" on any product using its data, Chester's licence
is CC BY-NC-SA (the card names it and says this copy is shared under it), and Bucks's say not for
commercial use or resale. Not drawn: Lancaster's terms forbid reproducing or altering its map without
the commissioners' written permission, Lehigh's map server answers with a bot check, Crawford's layer
would not send its shapes through this project's network on 2026-11-29, Clinton's server failed TLS on
robots.txt, and no map was found from the other 41 counties (gap `pa-precincts`).

**THE ZIP LAYER HIDES OUTSIDE PENNSYLVANIA.** A ZCTA carries no state field, so over the line the
live service answers with a neighbouring state's ZIP. The coverage test reads the shipped outline,
and the smoke test asserts both halves.

**NO LAYER SENDS A READER'S POINT TO A SERVER.** The three TIGERweb fabric layers answer from
same-origin tile archives (`scripts/mirror_tiger_tiles.py`, refreshed by `update-tiger-tiles.yml`);
their point query runs only when an archive cannot be read. Voting Precinct answers from the
same-origin `pa-precincts.json`.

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

- Metro: Pennsylvania (`pennsylvania`) — https://districtry.com/pa/
- Geocoders: address Photon (Pennsylvania-bounded type-ahead); unbounded Photon (whole-coverage, sibling-instance lookup); POI Nominatim (office-address pin lookup, Pennsylvania-bounded, serial >=1s queue)
- Ground truth: 40.26450,-76.88330 (Pennsylvania State Capitol, 501 North 3rd Street, Harrisburg, Dauphin County) → county Dauphin County; us-house 10; pa-senate 15; pa-house 103; pa-judicial-district 12th Judicial District; voting-precinct Precinct HARRISBURG WD 04. Negative point 42.62000,-79.85000 (Lake Erie on the Canadian side of the international line, north of Erie — outside Pennsylvania and outside every other instance in the fleet, and inside permalink_gate so the app answers the click and every shipped layer correctly returns nothing. Measured 2026-11-10: TIGERweb's state layer places it in no state (controls: the State Capitol returns Pennsylvania, and a point in the open Atlantic returns no state), none of the state's shipped boundary files contains it, and no outline in fleet-outlines.json does. IT IS WATER, SO NO NEIGHBOUR'S GO-LIVE MOVES IT.).
- Layers: 13 registered (political 5, safety 2, schools 1, geography 5); `registerLayer(` floor 9. Debug namespace `window.PennsylvaniaExplorer`.
- Scheduled workflows: `update-pa-municipal-officials.yml` (Thu 20:07 UTC); `update-pa-congress-roster.yml` (Mon 20:07 UTC); `update-pa-legislature-roster.yml` (Tue 20:07 UTC); `pa-validate-sources.yml` (1st of month 21:57 UTC).
- Source registry: `pa/scripts/validate_sources.py` (machine-checked monthly)
<!-- ==== GENERATED:END metro-facts ==== -->

## Running & testing

```bash
# From the REPO ROOT — one server, every instance:
python3 -m http.server 8000    # then open http://localhost:8000/pa/

# Behaviour gate (real Chromium boot via Playwright) — the main test:
npm install playwright@1.56.1 && npx playwright install --with-deps chromium
BASE_URL=http://localhost:8000/pa/ node pa/scripts/smoke_test.mjs

# Static gate (run after any data/app regeneration or app edit):
python3 pa/scripts/validate_index.py pa/index.html

# Coverage-wash gate (anchors + envelopes, offline against the shipped file):
python3 pa/scripts/build_metro_outline.py --check

# Generated-region gate: per-instance facts live ONCE in pa/metro-worksheet.json;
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
which vendors Leaflet into `pa/scripts/vendor/leaflet/` (gitignored);
`pa/scripts/smoke_test.mjs` serves it same-origin. Production reaches the CDN directly; CI runs the
same script.

## Architecture: stable core + pluggable layer modules

The metro-agnostic engine inside `index.html` is fenced with
`/* ==== ENGINE:BEGIN <name> ==== */ … ENGINE:END` markers and is **composed from the single
copy under the repo root's `engine/`** by `scripts/compose_app.py` — there is no release
channel and no per-instance copy to drift. **Never edit inside an ENGINE fence in this file** —
edit the block under `engine/` (when the change is right for every instance) and recompose.
Everything Pennsylvania-specific lives in the `METRO:BEGIN config` block (worksheet-generated)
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
seat says it is vacant; the municipality card names only what the state's list carries and
says when a municipality has no entry, and the school district card carries no roster and
**says so on the card**. External strings always render through `sanitize()`/`textContent`.
Roster refreshes always land as PRs for review — never as direct commits to main.

## Data pipeline

Pre-built layers ship as same-origin `data/app/` files, all rebuilt from a live fetch by an
operator script: `metro-outline.json` (the whole-state outline for the coverage wash,
`pa/scripts/build_metro_outline.py` — one INSIDE anchor per county plus 21 OUTSIDE anchors in the
six neighbouring states and on Lake Erie), `state-counties.json`
(`pa/scripts/build_state_counties.py`), and `congress-districts.json`, `pa-senate-districts.json`,
`pa-house-districts.json` (`pa/scripts/build_legislative_boundaries.py` — Douglas-Peucker at 5 m,
refused unless BOTH the 2,000-random-point agreement gate and the 8 m fidelity ceiling pass). The
three TIGERweb fabric layers draw from tile archives under `data/app/tiles/`, mirrored by
`scripts/mirror_tiger_tiles.py`. The compare screen counts people from Census 2020 blocks under
`data/app/population/` (`scripts/build_block_population.py --instance pa`; 13,002,700 people in
275,023 blocks, and all three district maps partition them exactly). Rosters:
`congress-roster.json` (`pa/scripts/build_congress_roster.py`, from unitedstates/congress-legislators)
and `pa-{senate,house}-members.json` (`pa/scripts/build_pa_legislature_roster.py`) — count-guarded,
refreshed weekly by CI as reviewed PRs. `scripts/validate_chamber_rosters.py` holds both chamber
files to one record per seat.

robots.txt is read before the first fetch through `scripts/robots_policy.py`, with the same client
the fetches send, and a stated Crawl-delay is honoured.

## Growing this instance

A new layer or county-level concept follows the repo's `docs/EXPANSION_GUIDE.md`. The working
order it teaches: prove the source first (a live fetch you performed), ship the boundary and its
officeholder sourcing in the same change, floor every scraped count, and record what a publisher
does NOT publish rather than guessing. When a layer ships, its row in `pa/metro-worksheet.json`
(`layers[]`, with a `source` block) is what puts it on the sources page and in every gate — a
layer cannot ship without a provenance row. Extend `LAYER_SIDEBAR_RANK` and `WATCH.md` in the
same change.
