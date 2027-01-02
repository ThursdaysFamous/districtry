# Redistricting Runbook — Surviving Boundary Changes

Status: active, written while hypothetical, executable later. Owner: CHI, applies to every metro.
Cross-refs: docs/MECHANIZATION_PLAYBOOK.md (Conversions 2 & 3), docs/ENGINE_SYNC.md,
docs/METRO_EXPANSION_PLAYBOOK.md, docs/OPTIMIZATION_PLAYBOOK.md, scripts/validate_sources.py,
scripts/build_embedded_boundaries.py, scripts/smoke_test.mjs.

## Purpose + activation triggers

Boundaries change. The app's core promise — "click any point and see who represents you" —
silently rots the day a map changes and our geometry does not. This runbook exists because
redistricting is a **scheduled earthquake**: the 2030 census invalidates anchor geometry,
ground-truth points, smoke assertions, LAYER_AREA_RANK ordering, cached service-worker geometry,
and possibly roster join keys in EVERY metro near-simultaneously. It is also a series of off-cycle
tremors that are already happening.

### Decennial timeline (2030 cycle)

| Date | Event | Consequence for us |
|---|---|---|
| April 1, 2030 | Census Day | Counts begin; nothing changes yet. |
| Dec 31, 2030 | Apportionment counts delivered to the President | House seat counts per state known. |
| By April 1, 2031 (statutory) | P.L. 94-171 redistricting data delivered to states | State map-drawing can begin; start state-layer watch. |
| 2031–2032 | States redraw congressional + state-legislative maps, effective for 2032 elections | Congress + state Senate/House layers change in every metro. |
| 2032–2033 | Municipal remaps (wards, council, commissioner, ERSB) | City-level layers change. |
| Rolling, post-enactment | Census TIGERweb publishes new CD vintage | TIGERweb layer index + field names roll. **OBSERVED 2026-09-03: CD119 → CD120** (not CD121 as this table long guessed), layer renamed "120th Congressional Districts; January 1, 2026 vintage". The old field is REMOVED and its query returns an HTTP-200 error envelope. |

The 2030 statutory deadline is April 1, 2031 (13 U.S.C. 141(c): delivery "no later than April 1,
2031"), but the 2020 cycle slipped to Aug/Sep 2021 due to COVID. Do not assume the deadline holds.

### Off-cycle triggers (this is NOT hypothetical)

- **Court-ordered redraws** — extremely common 2022–2024: NY, AL, LA, GA congressional maps all
  redrawn off-cycle. In 2006 the Supreme Court (LULAC v. Perry) held neither the Constitution nor
  federal law bars mid-decade redistricting, so this door stays open.
- **Mid-decade partisan redraws** — the 2025–2026 wave. As of February 2026, six states —
  California, Missouri, North Carolina, Ohio, Texas, and Utah — had adopted new congressional maps
  ahead of the 2026 elections; before 2025 only two states had voluntarily redistricted mid-decade
  since 1970. California's Prop 50 (approved Nov 4, 2025) explicitly set new maps for 2026/2028/2030
  with the independent commission resuming in 2031. Treat "decennial-only" as false.
  **WHAT THE FLEET DID ABOUT IT, 3 JANUARY 2027.** Nine of the states this fleet draws seated
  members elected from a new congressional map that day: Alabama, California, Florida, Louisiana,
  North Carolina, Ohio, Tennessee, Texas and Utah. Each app drew TIGERweb's layer 4 (the 119th
  Congress) until then and draws layer 0 (the 120th) since, switched in one change. Missouri is in
  the list above and not in the nine: the U.S. Supreme Court's order of 25 September 2026 kept its
  November 2026 election on the 2022 map (`mo/WATCH.md`). Which map an election used is read from
  the Census Bureau's Block Equivalency File for that Congress, never from a layer's name;
  `scripts/check_congress_block_file.py` holds each shipped file to it, block by block (measured
  2026-11-16: 14 of the nine states' 1,912,169 populated 2020 blocks differ, each a block whose
  internal point lies within 35 m of a drawn district line). Each of the nine builders refuses to
  build the layer on or after 3 January 2029, when the next Congress sits and the question has to
  be asked again.
- **Administrative safety-layer reorgs** — per the NYC Mayor's Office (Dec 18, 2024), the "nearly
  $105 million 116th Precinct Station House" in Rosedale is "the first, entirely new NYPD command
  established in over 10 years with the last one opening in 2013," and "the southern portion of the
  105th Precinct and parts of the 113th Precinct have been incorporated into the new precinct."
  Police/fire districts change without any census.
- **Annual school-zone rotation** — CPS attendance boundaries get a new Socrata dataset id every
  school year (elementary/middle/high, SYxxyy). This is already a live annual mini-redistricting and
  is our rehearsal.

---

## Per-layer blast-radius inventory

Classify every layer by redistricting exposure. What breaks for any changed layer: anchor geometry
(data/app files), ground-truth points + smoke assertions, LAYER_AREA_RANK ordering, roster join
keys (district numbers can be renumbered, not just redrawn), TIGERweb layer index + field names
(the field is Congress-numbered and rolled `CD119` → `CD120` on 2026-09-03; note it is a BARE
`CD119`/`CD120`, never the `CD119FP` alias this runbook used to name — the app field lists that
said `cd119fp` never matched anything and silently used the NAME regex fallback), Socrata dataset ids (new
id per vintage), and service-worker cached geometry (needs CACHE_NAME bump). **Permalinks
survive:** they encode lat/lng, not district ids, so a point permalink still resolves — it simply
resolves to the NEW district after geometry updates, which is correct behavior. This is confirmed
against the architecture: permalinks are lat/lng-based, so no permalink migration is needed.

**THREE LIVE INSTANCES HAVE NO SECTION HERE, AND MICHIGAN HAS NO QUICK TABLE.** Measured
2026-10-01: this document names CHI, NYC, SF, WI and MI below and mentions Iowa, Kentucky and
Minnesota nowhere at all, while all eight are live and serving readers. Until 2026-10-01 nothing in
the file said so, which is the same silent-absence shape this project keeps finding: an app whose
boundary exposure is unwritten reads exactly like an app with none. The stubs below and in the
appendix exist to be SEEN in the heading list rather than to say anything — a missing section a
reader can find is the whole point, and inventing one would be worse than leaving it empty, because
these entries name which authority redraws each layer, where the next map publishes and when the
current one took effect, and none of that can be inferred from a sibling state. Each is its own
state thread's to fill: `ia/WATCH.md`, `ky/WATCH.md` and `mn/WATCH.md` are where that work is
tracked.

**SIX MORE INSTANCES HAVE GONE LIVE SINCE THAT MEASUREMENT** — Indiana, North Carolina, Oklahoma,
South Carolina, Tennessee and Arkansas. On 2026-10-15 Kentucky's stub and new stubs for Oklahoma,
South Carolina, Tennessee and Arkansas gained one row each, for the township layer that change
added, because those facts were measured in that change; every other layer in those five is still
unwritten. A second change the same day added each state's election precincts to Kentucky,
Indiana, North Carolina, South Carolina, Tennessee and Arkansas, so four of those stubs gained a
precinct row and Indiana and North Carolina gained a stub each, holding that one row. In Indiana
and North Carolina, as in those five, every other layer is still unwritten here. A third change,
on 2026-10-16, drew court districts in Indiana, Oklahoma, South Carolina, Tennessee and Arkansas,
and each of those stubs gained a row for them (Arkansas two). A fourth, the same day, drew school
board districts in Indiana, South Carolina, Tennessee and Arkansas, and each of those stubs gained a
row for them. A fifth drew Indiana's conservancy districts, and the stub for that state gained a row for them.
A sixth drew Oklahoma's conservation districts, and the stub for that state gained a row for them.
A seventh drew Arkansas's fire districts, and the stub for that state gained a row for them.
An eighth drew the council wards of Arkansas's twelve cities above 25,000 people that elect by ward,
and the stub for that state gained a row for them.
A ninth drew the council districts and wards of South Carolina's twelve cities and towns above
25,000 people that elect by district, and the stub for that state gained a row for them.
A tenth drew the council districts and wards of nine of Tennessee's thirteen cities above 25,000
people that elect by district, and the stub for that state gained a row for them.
An eleventh drew the council districts and wards of North Carolina's seventeen cities and towns
above 25,000 people that elect by district or ward, and the stub for that state gained a row for
them.
A twelfth drew the council wards and districts of nine of Oklahoma's eleven cities above 25,000
people that elect by ward or district, and the stub for that state gained a row for them.
A thirteenth, on 2026-10-17, drew the election districts of the 38 North Carolina school boards
that elect members by district, from the State Board of Elections' precinct-level results, and the
stub for that state gained a row for them.
A fourteenth, on 2026-10-20, drew North Carolina's 73 superior court and 47 district court
districts from the text of G.S. 7A-41 and G.S. 7A-133, and the stub for that state gained a row
for each.

### CHI (37 layers)

| Layer | Exposure class | Enacting authority | What breaks |
|---|---|---|---|
| US Congress (IL) | Decennial + court/mid-decade | IL General Assembly | geometry, TIGERweb CD field, roster join |
| IL Senate / House | Decennial | IL General Assembly | geometry, roster join |
| IL Supreme Court districts | Almost-never | IL General Assembly | geometry (see note), roster join — the same five districts seat the Appellate Court, so a redraw moves BOTH benches' cards and `build_il_court_justices.py`'s county gate is what notices |
| Cook County Board of Review | Almost-never | statute | geometry |
| Wards (50) | Decennial-municipal | Chicago City Council | geometry, roster join, anchor if used |
| County board districts (consolidated: Cook 17 / Will 11 / DuPage 6 / Lake 19 / Kane 24 / McHenry 9 / Kendall 2) | Decennial-municipal | each county's board | per-county geometry + roster joins inside the one `county-board` layer (Lake's and Kane's rosters ride on their boundary GIS; Kendall's and McHenry's are weekly-scraped from each county's own directory — McHenry incl. its countywide-elected Chairman; Kendall's post-2020 reapportionment kept the line, so its County_Board_2010 service is the current map — re-verify at the next reapportionment) |
| ERSB school-board districts | New + volatile | IL statute (SB15) | geometry, numbering, roster join |
| Chicago police districts (22) | Administrative-rare | CPD | geometry, anchor, roster join |
| Community areas (77) | Never (frozen) | geography | none expected |
| CPS attendance boundaries | Annual | CPS | dataset id every year |
| ZIP codes | USPS-driven, not census | USPS | occasional |
| Cook / Will / DuPage / Lake / Kane / McHenry judicial subcircuits (Cook 20 + 12th / 18th / 19th / 16th / 22nd Cir.) | Statutory, rare | IL General Assembly | geometry (Kane and McHenry are pre-built — rebuild via build_embedded_boundaries.py on redraw) |
| Will / DuPage / Lake / Kane / McHenry / Kendall fire / library / precinct + Will / DuPage / Lake / Kane / Kendall park (+ DuPage special-police; + Cook fire/park/library tilings; + suburban Cook precincts; + Cook TIF tiling and the MWRD boundary) | Administrative / per-election | districts + county clerks | geometry (precincts redraw with county maps; DuPage's current map is the 2024 consolidation; Kendall's precinct layer is vintage-filtered `status='A'` — a new county map lands as new rows, re-check the filter; suburban Cook serves `precinctHistorical` L0 and Cook TIF serves `clerkTaxDistricts` L18 — both refreshed in place by the Clerk, vintages get their own layers; MWRD's boundary is essentially static) |
| County / township / municipality (statewide) | Annexation-driven, rolling | local referenda; TIGERweb vintages | TIGERweb vintage rolls |
| Statewide school districts (3 TIGERweb layers) | Consolidation-driven | ISBE / referenda | TIGERweb vintage rolls |

IL Supreme Court note: Public Act 102-0011 changed the judicial district boundaries "for the first
time since they were established in 1964." This layer redistricts almost never — do not assume it
changes in 2031. That asymmetry is the whole point of the inventory: some layers change every
decade, some almost never, some every year. The same act is 705 ILCS 23, the Judicial Districts Act
of 2021, and `scripts/build_il_court_justices.py` holds a transcription of its county lists: the
weekly roster run refuses to write unless the counties the court's own district pages name still
match it, so a redraw surfaces as a failing refresh rather than as silence.

### NYC (40 layers)

| Layer | Exposure class | Enacting authority | What breaks |
|---|---|---|---|
| US Congress (NY) | Decennial + court (very volatile) | Legislature / IRC / courts | geometry, TIGERweb CD field, roster join |
| NY Senate / Assembly | Decennial + court | Legislature / IRC | geometry, roster join |
| City Council (51) | Decennial-municipal | NYC Districting Commission | geometry, roster join |
| Community districts | Rarely (charter) | NYC charter | none expected |
| NYPD precincts (78) | Administrative-rare | NYPD | geometry, anchor, roster join |
| Borough | Never (geography) | geography | none |
| County legislature (Tompkins 16) | Decennial-county | the county's own reapportionment | geometry, the block-population identity the builder gates on (it moves to the 2030 census), roster join by district number |
| School districts/zones | Annual | DOE | dataset rotation |
| Election districts | Frequent (BOE) | NYC BOE | geometry |
| Election results | Every election, and the election districts under them | NYC BOE | the join on `ElectDist`: `ny/scripts/build_nyc_election_results.py` fails when an election district the Board counts votes in is not on the Election District layer |
| Judicial districts (13) | Statute (rare) | Judiciary Law §140 | the county-to-district lookup the layer dissolves on |
| Statewide civil boundaries (county, city/town, village) | Incorporation and annexation (occasional) | NYS GIS Program Office | geometry only; there is no roster to rejoin |
| Statewide school districts | Annual | NYSED via NYS ITS | geometry refresh |
| Central high school districts (3) | Statute — a reorganisation, not a redistricting (very rare) | NYSED / the component districts' own voters | geometry refresh, AND the containment split: `ny/scripts/build_ny_school_districts.py` derives the tier by containment and REFUSES to write unless the upper tier comes out at `EXPECTED_UPPER_TIER` (3), so a fourth district, a merger or a dissolution fails the build rather than re-partitioning silently. Nothing the state publishes marks the tier, so there is no column to re-read instead — rebuild both files together and run the builder's `--check` |
| Poll sites (early voting and Election Day) | Every election | State and county Boards of Elections | locations, which is what the layer is; the card never claims one is yours |
| ZIP (MODZCTA in the city, ZCTA statewide) | Rarely / USPS-driven | NYC DOHMH / U.S. Census Bureau | geometry only; the two are different tilings and each is gated to where it answers |
| Tribal government (11 areas, all outside the city) | **NOT A REDISTRICTING AT ALL** — federal land enters the map when the United States takes it into trust, published by no calendar; the two state reservations change only by state law | the United States, on a nation's trust application, and for Poospatuck and Shinnecock New York State; drawn by the Census Bureau's AIANNHA service | geometry (`scripts/build_tribal_areas.py --state "New York" --tag ny` re-run against the live service). `--check` is OFFLINE and proves the join, never that the Census has not added or removed an area. A new area needs a join row first. Poospatuck's join entry cites N.Y. Indian Law, Article 10, and the validator fails if the Bureau of Indian Affairs ever lists the nation |

NY congressional is the cautionary example: three maps in three years — the 2022 legislature map
was struck in Harkenrider v. Hochul and replaced by special-master (Cervas) lines for 2022, then
Hoffmann v. NYIRC forced a redraw and the legislature's new congressional map was signed Feb 28,
2024. Redistricting is emphatically not only decennial.

### CA (23 layers; San Francisco only until 2026-11-11)

| Layer | Exposure class | Enacting authority | What breaks |
|---|---|---|---|
| US Congress (CA) | Decennial + mid-decade (Proposition 50, adopted November 2025) | CA Citizens Redistricting Commission; the voters for Proposition 50's map | geometry (pre-built statewide rebuild, `ca/scripts/build_legislative_boundaries.py`, then `scripts/build_vector_tiles.py --only ca:congress` for the tile archive, which is built from the shipped file), roster join. The app draws TIGERweb layer 0 (Proposition 50's map, the 120th Congress's) since 3 January 2027 and drew layer 4 (the 119th Congress's) before it; the builder refuses on or after 3 January 2029: a dated `ca/WATCH.md` row |
| CA Senate / Assembly | Decennial | CA Citizens Redistricting Commission | geometry (statewide rebuild), roster join |
| Counties, cities and towns, school districts | Rare (a city incorporating or annexing, a district unifying) | the county, LAFCO, the voters | nothing to edit: the weekly `update-tiger-tiles.yml` pull request carries a new Census vintage |
| Supervisor districts (11) | Decennial-municipal | SF Redistricting Task Force (charter) | geometry, anchor, roster join |
| Election precincts | Same cycle as supervisors | SF Dept. of Elections | new Socrata dataset id ("Defined <year>" title) |
| Election results | Every election, and the precincts under them | SF Dept. of Elections | the join on `prec_2022`: `ca/scripts/build_sf_election_results.py` fails when a precinct on the Statement of the Vote is not on the Election Precinct layer, and when a district contest is not in its `DISTRICT_BEYOND` table |
| BART Director districts (9) | Decennial (own cycle) | BART Board | geometry (BART ArcGIS), roster re-verify |
| SFPD districts (10) | Administrative-rare | SFPD | geometry, anchor |
| SFUSD attendance areas | Annual | SFUSD | dataset id every school year |
| Neighborhood / ZIP | Rarely / USPS-driven | DataSF / USPS | occasional |
| Tribal government (CA, 150 areas) | **NOT A REDISTRICTING AT ALL** — land enters the map when the United States takes it into trust on a nation's application, published by no calendar | the United States, on a nation's trust application; drawn by the Census Bureau's AIANNHA service | geometry (`scripts/build_tribal_areas.py --state California --tag ca` re-run against the live service). `--check` is OFFLINE and proves the join, never that the Census has not added or removed an area. A NEW AREA ALSO NEEDS A JOIN ROW, and the builder refuses to write without one. No council is carried yet (`ROSTER_NOT_SOUGHT`) |

California's per-date calendar lives in `ca/WATCH.md`; this master runbook holds the
response procedure.

### WI (13 layers)

| Layer | Exposure class | Enacting authority | What breaks |
|---|---|---|---|
| US Congress (WI) | Decennial | WI Legislature (court history: 2022 maps litigated) | geometry (pre-built statewide rebuild), roster join |
| WI Senate / Assembly | Decennial + PROVEN mid-decade (2024 remap after Clarke v. WEC) | WI Legislature / WI Supreme Court | geometry (wi/scripts/build_legislative_boundaries.py rebuild + agreement gate), roster join, both smoke anchors |
| County board districts | **SEMIANNUAL — the fleet's fastest-moving boundary** | each county board; filed with LTSB under Wis. Stat. 5.15(4)(br)1 on 15 Jan / 15 Jul | geometry (`wi/scripts/build_wi_supervisory_districts.py` rebuild), the county-board smoke anchor, and `county-board-directory.json`'s seat counts, which are read back from the geometry. Unlike every other row here this one has a KNOWN NEXT DATE rather than a trigger to watch for, and a county may change its board's size at any filing — the builder's 1,589-feature guard is meant to fail on that and be re-read, not raised reflexively |
| Court of Appeals (WI) | Statutory — a 752.11 amendment (text unchanged since 1977) | WI Legislature | geometry (`wi/scripts/build_wi_court_of_appeals.py` re-run) + roster keys; the weekly scrape asserts the county lists AND the 4/4/3/5 seat split, so the tripwire is a failed scheduled run |
| Circuit courts (WI) | Statutory — a 753.06 amendment (last real movement is historical; the three two-county circuits have held) | WI Legislature | geometry (`wi/scripts/build_wi_circuit_courts.py` re-run) + the roster join keys; the weekly roster scrape ASSERTS the composition against wicourts, so the tripwire is a failed scheduled run, not a silent drift |
| Municipal wards (WI) | **SEMIANNUAL** — the same 15 Jan / 15 Jul filings as the county-board row | each municipality via its county's LTSB filing, Wis. Stat. 5.15(4)(br) | nothing to rebuild — the layer is LIVE against LTSB's Current service, so a filing lands in the app the day LTSB republishes; the monthly source report's returnCountOnly row is where a count change surfaces, and the supervisory builder's ward-reconciliation gate re-witnesses the ward↔district pairing on its own semiannual re-run |
| Aldermanic districts (WI, 838) | **SEMIANNUAL** — the districts are unions of the wards above, so every filing window can move them | each city or village council, carried as ward `ALDERID` coding in its county's LTSB filing | re-run `wi/scripts/build_wi_aldermanic_districts.py` per its WATCH.md row (pre-built — the dissolve, its pinned exclusion list, the BAS witness and the point-agreement gate all re-run); bump the sw cache with the file |
| County / CouSub / Municipality | TIGER-rolling | Census Bureau vintage | pre-built `state-counties.json` on rebuild; live layers self-update |
| School districts (3 tilings) | Annual-ish TIGER updates | WI DPI consolidations → TIGER | pre-built unified file; live layers self-update; a consolidation moves the unified/paired seam |
| Tribal government (WI, 21 areas) | **NOT A REDISTRICTING AT ALL** — land enters the map when the United States takes it into trust on a nation's application, published by no calendar | the United States, on a nation's trust application; drawn by the Census Bureau's AIANNHA service | geometry (`scripts/build_tribal_areas.py --state Wisconsin` re-run against the live service). `--check` is OFFLINE: it re-derives the shipped file from `data/tribal-government-join.json` and the BIA directory, so it proves the join and NEVER that the Census has not added or removed an area — only a rebuild sees that. A NEW AREA ALSO NEEDS A JOIN ROW, and the builder refuses to write without one rather than shipping a nation it cannot name. The council side moves on its own clock and is recorded per nation in `ROSTER_BLOCKED` / `ROSTER_NOT_READ` |
| ZIP codes | USPS-driven, not census | USPS | occasional |
| Post offices | Facility churn | USPS → USGS structures | occasional |

WI's per-date calendar lives in `wi/WATCH.md` — including the standing mid-decade note: Wisconsin's
legislative maps have moved off the census cycle before, so a court-ordered remap is a live trigger
here in a way it is not in most states.


### MI (12 layers)

| Layer | Exposure class | Enacting authority | What breaks |
|---|---|---|---|
| U.S. House (MI) | Decennial + **PROVEN mid-decade elsewhere in this vintage** | MI Independent Citizens Redistricting Commission (2018 Prop 2) | geometry (`mi/scripts/build_legislative_boundaries.py congress` rebuild + agreement gate), roster join. The FIELD is versioned and the old name is REMOVED, not deprecated: `CD120` today, and a query naming a retired `CD119` returns HTTP 200 carrying a JSON 400 envelope, so the builder dies as "no features" — read that as "the vintage rolled" |
| MI Senate / House | Decennial | MI Independent Citizens Redistricting Commission | geometry (same builder, `mi-senate` / `mi-house`) + both roster joins. The SLD layer indices (1/2) roll their NAME in place — 2024 → 2026 observed 2026-09-03 — while `SLDU`/`SLDL` survive, so a vintage roll here needs no rebuild unless the lines actually moved; measure before assuming |
| County commissioner districts | **Decennial, on the census cycle** | each county's apportionment commission, filed under MCL 46.401-46.405 and compiled statewide by the Bureau of Elections | geometry (`mi/scripts/build_mi_commissioner_districts.py` rebuild — 619/83 exact-count guards, per-county 1..N numbering, MCL 46.401(1)'s 5..21 board-size check, and the guard that refuses the file if the source's officeholder columns reappear). The 2021 plans run the 2020-census cycle, so the next apportionment is ~2031. **THE ENDPOINT CANNOT ANNOUNCE A REPUBLISH**: the layer has no `editingInfo`, no `lastEditDate` and no date field at all, so the only machine-readable staleness signal is the AGO item's own `modified` epoch on arcgis.com — a watch that polls only `gisagocss.state.mi.us` can never detect one |
| County | TIGER-rolling | Census Bureau vintage | pre-built `state-counties.json` on rebuild; the coverage ring (`mi/scripts/build_metro_outline.py`) is dissolved from the SAME fabric, so a county rebuild wants an outline rebuild and a `--check` |
| Township or City · City or Village | TIGER-rolling | Census Bureau vintage (the underlying incorporations are state/local, continuous) | **NOTHING TO REBUILD — both are LIVE TIGERweb**, no builder and no committed `data/app` file, so a vintage roll reaches them on its own and no cache bump applies. What a roll CAN break is the type row: both cards derive the civil-division kind from what TIGER's own NAME carries beyond BASENAME, and the `KIND_NOTE` tables in `mi/index.html` cover exactly the suffixes measured 2026-09-04 (township · charter township · city; city · village). An unseen suffix renders NO type row rather than a wrong one, which is the safe failure — but it is silent, so re-measure the suffix distribution after a roll. `mi/scripts/validate_sources.py` watches each endpoint still answering for `STATE='26'` |
| School District (Unified / Elementary) | TIGER-rolling; district consolidations are continuous and local | Census Bureau vintage, over districts created and merged under the Revised School Code (MCL 380) | **NOTHING TO REBUILD — both are LIVE TIGERweb.** The exposure here is the PAIR's completeness, not either layer's geometry: the two tile Michigan only because layer 1 (secondary) is empty and the 27 elementary districts fill exactly the gaps the 514 unified ones leave. A roll that introduces a secondary district, or that moves a district between tiers, would leave a hole no gate catches — the smoke test classifies pre-built anchors only, and both of these are live. Re-run the disjointness probe (each layer's features at the other's `INTPT*` interior points; `CENT*` reports false overlaps) and, if layer 1 stops measuring zero, the recorded drop in `docs/DATA_LAYER_GUIDEBOOK.md` becomes a layer to ship |
| Precinct | **Per election cycle, and the newest map moves HOSTS** | local election officials -> county/local GIS -> Bureau of Elections | geometry (`mi/scripts/build_mi_precincts.py` rebuild — exact 3,895/83 count guard, unique-key guard, the 1,530-key MCD join, a registered-voter sanity band, and an agreement gate that judges overlaps AGAINST THE SOURCE). **THE TRAP IS WHERE YOU LOOK, NOT WHAT YOU READ**: the `OpenData/boundaries` MapServer that carries the commissioner layer publishes a precinct layer per cycle and its newest is 2024, while the 2026 map lives on the state's ArcGIS Online org on a different host — and Michigan consolidated 4,340 precincts into 3,895 between them, so building from the MapServer yields a complete-looking file that is 445 precincts wrong. Run the org query (`arcgis.com/sharing/rest/search?q=owner:michigan_admin AND precinct`) BEFORE any MapServer layer list. Four items serve the 2026 map; the builder pins the curated one and gates on the one the state's own Election District Viewer wires reporting the same count |
| ZIP Code | TIGER-rolling; ZCTAs are redrawn each decennial census | Census Bureau (an areal approximation of USPS delivery routes, not a postal boundary) | **NOTHING TO REBUILD — live TIGERweb**, no builder and no `data/app` file, so a vintage roll reaches it on its own and no cache bump applies. The one thing a roll CAN break silently is the ENVELOPE contract: this layer is fetched by `MI_BBOX_ENVELOPE` (Esri's `{xmin,ymin,xmax,ymax}`) rather than `STATE='26'`, because ZCTAs carry no STATE field, and passing the instance's `{minLng,...}` `METRO_BBOX` instead yields HTTP 200 with a JSON error envelope and zero features rather than an error — `mi/scripts/validate_sources.py` watches the count so that failure surfaces |
| Tribal government (MI, 24 areas) | **NOT A REDISTRICTING AT ALL** — land enters the map when the United States takes it into trust on a nation's application, published by no calendar | the United States, on a nation's trust application; drawn by the Census Bureau's AIANNHA service | geometry (`scripts/build_tribal_areas.py --state Michigan` re-run against the live service). `--check` is OFFLINE: it re-derives the shipped file from `data/tribal-government-join.json` and the BIA directory, so it proves the join and NEVER that the Census has not added or removed an area — only a rebuild sees that. A NEW AREA ALSO NEEDS A JOIN ROW, and the builder refuses to write without one rather than shipping a nation it cannot name. The council side moves on its own clock and is recorded per nation in `ROSTER_BLOCKED` / `ROSTER_NOT_READ` |

MI's per-date calendar lives in `mi/WATCH.md`. Note the roster axis moves on a DIFFERENT clock from
the geometry here: commissioner terms went to FOUR years under PA 121-122 of 2021, so the boards
seated January 2025 run to December 2028 and the live risk is mid-term vacancies rather than an
election.

---

### IA — NOT YET WRITTEN

No blast-radius entries for Iowa. Owned by the Iowa thread.

### KY — NOT YET WRITTEN

No blast-radius entries for Kentucky except the township and precinct layers, both added
2026-10-15, and the school board division layer, added 2026-10-17. Owned by the Kentucky thread.

| Layer | Exposure class | Enacting authority | What breaks |
|---|---|---|---|
| County subdivisions (KY census county divisions) | TIGER-rolling | Census Bureau vintage (statistical areas; no state or county government enacts them) | nothing to rebuild: the layer is LIVE against TIGERweb, so a new vintage reaches the app the day the Census republishes it |
| Election precincts (KY, 3,194) | **At no fixed time**: the county changes its precincts | each county board of elections, by a Precinct Establishment Order filed with the State Board of Elections, which compiles them into one statewide layer | geometry (`ky/scripts/build_ky_precincts.py` rebuild: the exact-count and every-county guards, the 6,000-point agreement gate and the per-county cover check all re-run), the smoke anchor (the precinct at the ground-truth point), the exact count in `ky/scripts/validate_index.py`, and the service-worker cache name, since the file is cache-first. The card also says the layer is current through the November 3, 2026 general election, as the layer itself does, and the builder's `--check` holds the card to that sentence. The quarterly `--watch` row in `ky/WATCH.md` is the tripwire |
| School board divisions (KY, 5 in Jefferson County and 5 in Rowan County, with 3 Jefferson precincts placed in no division) | **At no fixed time**: for Jefferson, an act of the General Assembly amending KRS 160.211, or the county board of elections adding territory to a division under its subsection (2) when it changes a precinct; for every other county, the county board of education changing its divisions under KRS 160.210, no sooner than five years after the last change except after a merger, an annexation or to comply with KRS 117.055(2); subsection (6) has each change kept on record at the county board of education and the county board of elections and published as a newspaper notice under KRS Chapter 424, and no office publishes the lines themselves | the General Assembly for Jefferson (KRS 160.211, written by 2026 Ky. Acts ch. 154); each county board of education for the others (KRS 160.210). Rowan's divisions are read from the State Board of Elections' recap sheets for the 2022 and 2024 general elections, because no map of them is published | geometry (`ky/scripts/build_ky_school_board_divisions.py` rebuild: the statute's list sizes and the act's identical lists, the three unlisted precincts, LOJIC's precinct tags and the two published Jefferson maps as checks, the tests each candidate county must pass and which counties pass, the 10 m fidelity ceiling, the overlap ceiling and the precinct agreement gate all re-run), the card's sentences (its `--check` holds the card to the 8 m interval, the statute's citation and the date of the first election), and the service-worker cache name, since the file is cache-first. Its `--check` fails when a precinct code in either county changes in `ky-precincts.json`, so a precinct rebuild is the tripwire; `ky/WATCH.md` carries the dates |

### MN — ONE LAYER WRITTEN OF 20

Only the city council wards have an entry so far; the other nineteen layers are not yet written
here, and `mn/WATCH.md` carries their dates. Owned by the Minnesota thread.

| Layer | Exposure class | Enacting authority | What breaks |
|---|---|---|---|
| City Council District (22 cities, 101 wards) | **Decennial, after each census**, and whenever a city changes its number of wards | each city council, by ordinance under Minn. Stat. 204B.135 and its charter; the Secretary of State carries the result on every precinct in its statewide precinct layer | geometry (`mn/scripts/build_mn_city_wards.py` rebuild). The builder refuses to write unless each city's wards are exactly its roster's ward seats in `mn-city-councils.json` and every ward's precincts are exactly those that voted in its latest council contest, read in that election's own precinct map. A city that redraws shows up as a ballot mismatch until its first election on the new lines, which is correct: until then its members still represent the old wards. A change in a city's number of wards fails the roster half until `mn/scripts/build_mn_city_councils.py` declares the new seats. Cache-first geometry, so a rebuild bumps `cache_name` |

### IN — NOT YET WRITTEN

No blast-radius entries for Indiana except the precinct layer, added 2026-10-15, and the Court of
Appeals, school board and conservancy district layers, added 2026-10-16. Owned by the Indiana
thread.

| Layer | Exposure class | Enacting authority | What breaks |
|---|---|---|---|
| Election precincts (IN, 5,121) | **At no fixed time**: the county changes its precincts | each county, gathered every year by the General Assembly and the Election Division into one statewide layer that IndianaMap publishes as a new service each year | geometry (`in/scripts/build_in_precincts.py` rebuild: the exact-count and every-county guards, the 6,000-point agreement gate and the per-county cover check all re-run), the smoke anchor (the precinct at the ground-truth point), the exact count in `in/scripts/validate_index.py`, and the service-worker cache name, since the file is cache-first. A new yearly edition sits at a new address with new field names, so it needs the builder's address, edition and field names changed and the card's "Indiana's 2026 precinct map" with them; the builder's `--check` holds the card to the edition it reads. The quarterly `--watch` row in `in/WATCH.md` is the tripwire |
| Court of Appeals districts (IN, 1st to 3rd) | **At no fixed time**: an act of the General Assembly moving a county between districts | the General Assembly, in the Indiana Code; read from the court's own district map, because the Code is served only on a site this project cannot read | geometry (`in/scripts/build_in_appeals_districts.py` rebuild over the shipped county fabric: the pinned 53, 19 and 20 county counts and the one-piece check re-run), the smoke anchor (the 2nd District at the ground-truth point), and the service-worker cache name, since the file is cache-first. The map image's SHA-256 is recorded, and the annual row in `in/WATCH.md` re-hashes it. The 4th and 5th Districts are statewide and not drawn |
| School board districts (IN, Indianapolis Public Schools 1 to 5) | **At no fixed time** as far as this project has read: who redraws them, and when, is set in the Indiana Code, which is served only on a site this project cannot read | state law, for the Indianapolis Public Schools board; the City of Indianapolis and Marion County publish the map | geometry (`in/scripts/build_in_school_board_districts.py` rebuild: the exact count of five, each district's label on the layer, the agreement gate and the card's sentences re-run) and the service-worker cache name, since the file is cache-first. The quarterly `--watch` row in `in/WATCH.md` is the tripwire |
| Conservancy districts (IN, 100 active) | **At no fixed time**: a circuit court sets a district up, changes its land or dissolves it when property owners petition; no census or election calendar moves them | each district's circuit court, under the Indiana Conservancy District Act (IC 14-33); the Department of Natural Resources maps them and publishes each board in a yearly directory | geometry (`in/scripts/build_in_conservancy_districts.py` rebuild: the exact count of 100, the per-court agreement gate, the court-county land check and every correction table re-run, each failing when it stops applying), the boards file (`in/scripts/build_in_conservancy_directors.py`: the id corrections, the name and county agreement tests and the role table), and the service-worker cache name, since the map file is cache-first. The quarterly `--watch` row and the yearly directory row in `in/WATCH.md` are the tripwires |

### NC — NOT YET WRITTEN

No blast-radius entries for North Carolina except the precinct layer, added 2026-10-15, the
city council district layer, added 2026-10-16, the school board district layer, added
2026-10-17, and the superior court and district court district layers, added 2026-10-20. Owned
by the North Carolina thread.

| Layer | Exposure class | Enacting authority | What breaks |
|---|---|---|---|
| Election precincts (NC, 2,625) | **At no fixed time**: the county changes its precincts | each county board of elections; the State Board of Elections posts the statewide file, which NC OneMap serves | geometry (`nc/scripts/build_nc_precincts.py` rebuild: the exact-count and every-county guards, the 6,000-point agreement gate and the per-county cover check all re-run), the smoke anchor (the precinct at the ground-truth point), the exact count in `nc/scripts/validate_index.py`, and the service-worker cache name, since the file is cache-first. The card names the date of the Board's file the copy matches (August 24, 2026), and the builder's `--check` holds the card to it. The quarterly `--watch` row in `nc/WATCH.md` is the tripwire |
| City council districts and wards (NC, 100 in 17 cities) | **At no fixed time**: a city changes its districts by its own ordinance or by a local act of the General Assembly, most often after each decennial census, and an annexation moves a district's edge; Gastonia moved to election by ward under Session Law 2023-118, and Jacksonville's council voted in June 2026 to redraw its wards, so a city's lines can move in any year | each city council, under the city's charter, which is a local act of the General Assembly. Twelve cities publish their own maps and five are published by their county (Guilford for Greensboro and High Point, Onslow for Jacksonville, Iredell for Mooresville and Lee for Sanford); only Charlotte's says it is current and only Rocky Mount's says when it was adopted, so each map is held to the precincts that voted in each district's last contest and to the 2020 count. Raleigh's is drawn from the copy the city published in November 2021 labelled a proposal, because its live layer's robots.txt shuts this project out. Which seats a place elects by district and which by the whole place was read from the precincts each contest was on in the State Board of Elections' results for 2022 to 2025 | geometry (`nc/scripts/build_nc_city_wards.py` rebuild: the exact record and district counts of each map, which cities are drawn as read from `nc/data/source/nc-city-council-seats.json`, each map's share of its city's Census outline, the agreement gate, the card's sentences and the four inside points and three outside points re-run), the service-worker cache name, since the file is cache-first, and `nc/scripts/build_nc_city_councils.py --check`, which holds every drawn district to a seat its voters elect and every such seat to a drawn district. A place that moves its seats from district to whole-place, or the reverse, changes which cities are drawn, so the seats file is edited first; Jacksonville would move that way if House Bill 1038 passes. The quarterly `--watch` rows in `nc/WATCH.md` are the tripwire |
| School board election districts (NC, 214 district seats on 38 boards) | **At no fixed time** as far as this project has read: a board's seats come up in different years, and the results show a seat on different ground from one election to the next on eleven boards (measured 2026-10-17), so a line can move at any election and after any census. Who redraws each board's districts, and when, has not been read here | each board's method of election is set by law, and which law for which board has not been read here. No published map of these districts was found, so each is read off the State Board of Elections' precinct-level results: the precincts whose ballots carried a seat's latest contest, on the State Board's precinct map of that election, cut to the Census school district | geometry (`nc/scripts/build_nc_school_board_districts.py` rebuild: which boards elect by district is re-measured by the disjointness test, every seat is redrawn from its latest contest, and the interior-point, crossing, hole and agreement gates re-run), the service-worker cache name, since the file is cache-first, and the counts in the builder's docstring. A board that moves its seats between district and at-large election changes which boards are drawn with no edit, because the builder measures that from the results. The `--watch` row in `nc/WATCH.md` is the tripwire |
| Superior court districts (NC, 73) | **At no fixed time**: an act of the General Assembly amending G.S. 7A-41, in any session; and **on 1 January 2029**, when the table the General Assembly has already enacted for that day ends Districts 10E and 31D, without saying which district their ground joins | the General Assembly, in G.S. 7A-41, which lists each district's counties and, in the nine counties it divides, the 2010 Census voting districts and blocks of each part; G.S. 7A-41(c1) keeps those 2010 lines where a voting district has moved since | geometry (`nc/scripts/build_nc_court_districts.py` rebuild, which holds the kept statute text in `nc/data/source/statutes/` to the General Assembly's live page and stops on any difference until it is run with `--accept-statutes`; the table and paragraph parses, the pinned counts of districts, judges and sets of districts, the 8-metre ceiling against the 2010 lines and the cards' claims all re-run), the smoke anchor (District 10A at the ground-truth point), the exact count in `nc/scripts/validate_index.py`, and the service-worker cache name, since the file is cache-first. From 1 January 2029 `nc/scripts/validate_sources.py` warns in the monthly issue while the file still draws 10E and 31D. The `nc/WATCH.md` row, after each session, is the tripwire |
| District court districts (NC, 47) | **At no fixed time**: an act of the General Assembly amending G.S. 7A-133, in any session | the General Assembly, in G.S. 7A-133, which lists each district's counties and the 2010 Census voting districts of Wake's six districts and Vance's two | the same builder and the same checks, the smoke anchor (District 10C at the ground-truth point), the exact count in `nc/scripts/validate_index.py`, and the service-worker cache name. The same `nc/WATCH.md` row is the tripwire |

### OK — NOT YET WRITTEN

No blast-radius entries for Oklahoma except the township layer, added 2026-10-15, and the court
district, conservation district and city council ward layers, added 2026-10-16. Owned by the
Oklahoma thread.

| Layer | Exposure class | Enacting authority | What breaks |
|---|---|---|---|
| County subdivisions (OK census county divisions) | TIGER-rolling | Census Bureau vintage (statistical areas; no state or county government enacts them) | nothing to rebuild: the layer is LIVE against TIGERweb, so a new vintage reaches the app the day the Census republishes it |
| District court judicial districts (OK, 26) | **At no fixed time**: an act of the Legislature moving a county between districts or changing which counties elect an office | the Legislature, in the Oklahoma Statutes; read from the State Election Board's roster of officers, because both of the state's publishers of the statutes refuse this project in robots.txt | geometry (`ok/scripts/build_ok_judicial_districts.py` rebuild over the shipped county fabric: the 75-office count, the offices-against-key agreement on every county and the partition check re-run), each office's electorate on the card (Districts 4, 12 and 14 elect some offices from part of the district), the smoke anchor (District 7 at the ground-truth point), and the service-worker cache name, since the file is cache-first. The roster is re-read after each November general election, the row in `ok/WATCH.md` |
| Conservation districts (OK, 84) | **At no fixed time**: the Conservation Commission moves land between districts, divides one or consolidates several when the boards involved ask; no census or election calendar moves them | the Oklahoma Conservation Commission, by administrative order (27A O.S. § 3-2-106, item 18, as the Commission's copy of the act prints it), which also keeps the map | geometry (`ok/scripts/build_ok_conservation_districts.py` rebuild: the exact count of 84, the 22 extra records the spec declares, the per-district agreement gate, the coverage check against the county file and the two inside points and one outside point re-run), the offices file (`ok/scripts/build_ok_conservation_offices.py`: the name join and its two correction tables, each failing when it stops applying, and every drawn district needing exactly one office), and the service-worker cache name, since the map file is cache-first. The quarterly `--watch` and directory rows in `ok/WATCH.md` are the tripwires |
| City council wards and districts (OK, 64 in 10 cities) | **At no fixed time**: a city changes its wards by its own ordinance, most often after each decennial census, and an annexation moves a ward's edge; Norman's map says it was updated on 13 September 2022 by ordinance O-2223-8, and Tulsa's, Shawnee's, Bixby's and Lawton's layers were last edited in 2026, so a city's lines can move in any year | each city council, under the city's charter. All ten cities' maps are their own, and only Norman's says when it was adopted; that nine of them are maps drawn after the 2020 census is inferred from how closely each balances the 2020 count, and Lawton's, which does not balance it, is drawn because the city, asked which map is in force, pointed to it on 2026-10-21. Which seats a city elects by ward and which by the whole city is set by its charter, and was read here from the charter, the city's own pages, a county election board's results or news reports | geometry (`ok/scripts/build_ok_city_wards.py` rebuild: the exact record counts of each city's map, which cities are drawn as read from `ok/data/source/ok-city-council-seats.json`, each map's share of its city's Census outline, the agreement gate, the card's sentences and the five inside points and three outside points re-run), the service-worker cache name, since the file is cache-first, and `ok/scripts/build_ok_city_councils.py --check`, which holds every drawn ward to a seat its voters elect and every such seat to a drawn ward, bar the one city whose map cannot be drawn (Muskogee). A city that moves its seats from ward to whole-city, or the reverse, changes which cities are drawn, so the seats file is edited first. The quarterly `--watch` rows in `ok/WATCH.md` are the tripwire |

### SC — NOT YET WRITTEN

No blast-radius entries for South Carolina except the township and precinct layers, both added
2026-10-15, and the court, school board and city council district layers, added 2026-10-16. Owned by
the South Carolina thread.

| Layer | Exposure class | Enacting authority | What breaks |
|---|---|---|---|
| County subdivisions (SC census county divisions) | TIGER-rolling | Census Bureau vintage (statistical areas; no state or county government enacts them) | nothing to rebuild: the layer is LIVE against TIGERweb, so a new vintage reaches the app the day the Census republishes it |
| Election precincts (SC, 2,315) | **At no fixed time**: an act of the General Assembly, one county at a time | the General Assembly, by act (Title 7, Chapter 7 of the Code), county by county; the Revenue and Fiscal Affairs Office keeps the official maps | geometry (`sc/scripts/build_sc_precincts.py` rebuild: the exact-count and every-county guards, the 6,000-point agreement gate and the per-county cover check all re-run), the smoke anchor (the precinct at the ground-truth point), the exact count in `sc/scripts/validate_index.py`, and the service-worker cache name, since the file is cache-first. A new act changes the card's act and effective-date rows with the lines, which the rebuild carries. The quarterly `--watch` row in `sc/WATCH.md` is the tripwire |
| Judicial circuits (SC, 16) | **At no fixed time**: an act of the General Assembly amending Section 14-5-610 | the General Assembly, in Section 14-5-610 of the Code | geometry (`sc/scripts/build_sc_judicial_circuits.py` rebuild over the shipped county fabric: the 16-circuit, judge-count and at-large checks and the partition check re-run), each circuit's judge count on the card, the smoke anchor (the 5th Circuit at the ground-truth point), and the service-worker cache name, since the file is cache-first. The builder also stops if a sentence of the constitution or of Section 1-7-310 that the card repeats changes. The annual row in `sc/WATCH.md` re-reads them after each session |
| School board districts (SC, 383 on 54 boards) | **At no fixed time**: an act of the General Assembly for one school district's board, most often after each decennial census | the General Assembly, by an act for each board (the 54 read are in the builder's act table); the Revenue and Fiscal Affairs Office keeps the maps | geometry (`sc/scripts/build_sc_school_board_districts.py` rebuild: the exact counts of 383 districts on 54 boards and 18 boards marked At Large, each board's seats adding up to the board its act sets, the agreement gate and the card's sentences re-run), each district's act, seats and who-votes rows on the card, and the service-worker cache name, since the file is cache-first. A board newly drawn, or a district's label changed, stops the rebuild until that board's act is read and its row in the act table changes. The layer's own act and map fields are wrong for several boards (the builder's docstring lists them), so they are never read as the act. The quarterly `--watch` row in `sc/WATCH.md` is the tripwire, and a dated row there covers the five boards whose cards describe the election of 3 November 2026 |
| City council districts and wards (SC, 75 in 12 places) | **At no fixed time**: a place changes its districts by its own ordinance, most often after each decennial census, and an annexation moves a district's edge; the state's copy records effective dates from 2021-08-23 to 2023-09-11 for these places, so a district's lines can move in any year | each city or town council. Nine of the maps are the places' own, Sumter's is the election map on gis.sumter-sc.com, and Florence's and Aiken's are the Revenue and Fiscal Affairs Office's copy, which describes itself as not a legal description. Which seats a place elects by district and which by the whole place is set by the place's own ordinances, and was read here from the ballot | geometry (`sc/scripts/build_sc_city_wards.py` rebuild: the exact record and district counts of each place's map, which places are drawn as read from `sc/data/source/sc-city-council-seats.json`, each map's share of its place's Census outline, the agreement gate, the card's sentences and the three inside points and two outside points re-run), the service-worker cache name, since the file is cache-first, and `sc/scripts/build_sc_city_councils.py --check`, which holds every drawn district to a seat its voters elect and every such seat to a drawn district, bar Anderson's. A place that moves its seats from district to whole-place, or the reverse, changes which places are drawn, so the seats file is edited first. The quarterly `--watch` rows in `sc/WATCH.md` are the tripwire |

### TN — NOT YET WRITTEN

No blast-radius entries for Tennessee except the civil-district and precinct layers, both added
2026-10-15, and the court, school board and city council district layers, added 2026-10-16. Owned by
the Tennessee thread.

| Layer | Exposure class | Enacting authority | What breaks |
|---|---|---|---|
| Civil districts (TN) | TIGER-rolling | Census Bureau vintage, recording each civil district as a legal area with no functioning government (FUNCSTAT N); which body may change a civil district's lines is not measured here | nothing to rebuild: the layer is LIVE against TIGERweb, so a change reaches the app only once the Census carries it into a new vintage. The card's note that a civil district's number is not a commission district's number holds whatever the lines do |
| Election precincts (TN, 1,870) | **At no fixed time**: the county changes its precincts | each county election commission; the Comptroller of the Treasury, who does the counties' redistricting map work, publishes the statewide layer | geometry (`tn/scripts/build_tn_precincts.py` rebuild: the exact-count and every-county guards, the 6,000-point agreement gate and the per-county cover check all re-run), the smoke anchor (the precinct at the ground-truth point), the exact count in `tn/scripts/validate_index.py`, and the service-worker cache name, since the file is cache-first. The builder also expects exactly nine repeated records in Overton County and eight unnamed pieces in Davidson County, so a change to either stops the rebuild until someone reads the layer. The quarterly `--watch` row in `tn/WATCH.md` is the tripwire |
| Judicial districts (TN, 32) | **At no fixed time**: an act of the General Assembly moving a county between districts or creating one (the 21st has been split into the 21st and 32nd since the Comptroller's FY2019 map) | the General Assembly, in the Tennessee Code; read from the District Attorneys General Conference's pages, because the Code's public copy is published by LexisNexis | geometry (`tn/scripts/build_tn_judicial_districts.py` rebuild over the shipped county fabric: the county selector, the district pages and the Comptroller's FY2019 map must agree apart from the recorded split, and the partition check re-runs), the smoke anchor (the 20th District at the ground-truth point), and the service-worker cache name, since the file is cache-first. The annual row in `tn/WATCH.md` re-reads the pages after each session |
| School board districts (TN, 114 on 18 county boards) | **Decennial, after each census**, and whenever a county redraws its board of education's districts | districts of substantially equal population under Tenn. Code Ann. 49-2-201 (as quoted in Bradley County's private act); which body redraws them is not measured here. The Comptroller of the Treasury, who does the counties' redistricting map work, publishes the layer | geometry (`tn/scripts/build_tn_school_board_districts.py` rebuild: each county's district count, the one record with no county, the six Shelby County towns that run their own schools, the agreement gate and the card's county list re-run) and the service-worker cache name, since the file is cache-first. A county newly added to the layer stops the rebuild until the builder's county table and the card's list change together. The quarterly `--watch` row in `tn/WATCH.md` is the tripwire |
| City council districts and wards (TN, 72 in 11 cities) | **At no fixed time**: a city changes its districts by its own ordinance, most often after each decennial census, and an annexation moves a district's edge; Memphis's maps name Ordinance 5870 of 30 June 2023, Jackson's a plan effective May 2023, and Morristown's says it was updated with the city's May 2026 redistricting, so a city's lines can move in any year | each city council, under the city's private-act charter or ordinances. Nine cities' maps are their own, and six of those do not say which plan they are; that those six are plans drawn after the 2020 census is inferred from how closely each balances the 2020 count, and Memphis's two were compared with the city's own district maps. Chattanooga's is a copy the city publishes beside the layer its own map server calls authoritative, which this project may not read, and Hendersonville's is Sumner County's copy, so a city that redraws can update its own map before the copy; each copy was measured against the 2020 count before it was drawn. Which seats a city elects by district and which by the whole city is set by its charter or ordinances, and was read here from the charter, the city's own pages or a county election commission's results | geometry (`tn/scripts/build_tn_city_wards.py` rebuild: the exact record and district counts of each city's map, which cities are drawn as read from `tn/data/source/tn-city-council-seats.json`, each map's share of its city's Census outline, the agreement gate, the card's sentences and the six inside points and three outside points re-run), the service-worker cache name, since the file is cache-first, and `tn/scripts/build_tn_city_councils.py --check`, which holds every drawn district to a seat its voters elect and every such seat to a drawn district, bar the four cities whose maps cannot be drawn (Knoxville, Chattanooga, Hendersonville and Lebanon). A city that moves its seats from district to whole-city, or the reverse, changes which cities are drawn, so the seats file is edited first. The quarterly `--watch` rows in `tn/WATCH.md` are the tripwire |

### AR — NOT YET WRITTEN

No blast-radius entries for Arkansas except the township and precinct layers, both added
2026-10-15, and the two court layers, the school board layer, the fire district layer and the city
council ward layer, added 2026-10-16. Owned by the Arkansas thread.

| Layer | Exposure class | Enacting authority | What breaks |
|---|---|---|---|
| Townships (AR) | **At no fixed time**: a county court changes its townships by order (Arkansas Code 14-14-401) | each county court; drawn by the Arkansas GIS Office's statewide township layer, which this app ships instead of the Census's out-of-date one | geometry (`ar/scripts/build_ar_townships.py` rebuild: the 820-township and 75-county guard, the agreement gate, the 25 m ceiling and the per-county cover check all re-run), the Capitol smoke anchor (Big Rock Township), and the service-worker cache name, since the file is cache-first. The state's layer carries no edit date, so `--watch` (the annual row in `ar/WATCH.md`) is the only tripwire |
| Election precincts (AR, 2,920) | **At no fixed time**: the county changes its precincts | each county, as its voter registration system holds them; the Arkansas GIS Office publishes the statewide layer with the Secretary of State's Elections Division | geometry (`ar/scripts/build_ar_precincts.py` rebuild: the exact-count and every-county guards, the 6,000-point agreement gate and the per-county cover check all re-run), the smoke anchor (the precinct at the ground-truth point), the exact count in `ar/scripts/validate_index.py`, and the service-worker cache name, since the file is cache-first. The builder also expects exactly eight records that are further pieces of seven precincts, so a precinct newly published in pieces stops the rebuild until someone reads the layer. The quarterly `--watch` row in `ar/WATCH.md` is the tripwire |
| Court of Appeals districts (AR, 7) | **At no fixed time**: an act of the General Assembly moving a county between districts (Act 1812 of 2003 sets them now) | the General Assembly, in the Arkansas Code; read from the Arkansas GIS Office's quotation of the act, because the Code's only copy is LexisNexis's | geometry (`ar/scripts/build_ar_court_districts.py` rebuild over the shipped county fabric: the seven districts and twelve positions, the act-against-layer agreement on every county and the partition check re-run), the smoke anchor (District 6 at the Capitol), and the service-worker cache name, since the file is cache-first. The annual row in `ar/WATCH.md` re-reads the sources after each session |
| Judicial circuits (AR, 28) | **At no fixed time**: an act of the General Assembly moving a county between circuits or adding a judgeship (Act 220 of 2025 adds the 19th West's eighth on 1 January 2027, a dated row in `ar/WATCH.md`); the five court-ordered election subdistricts change only by order of the federal court | the General Assembly, in the Arkansas Code, and for the subdistricts the U.S. District Court (Hunt v. State of Arkansas); read from the Administrative Office of the Courts' circuit judge directory | geometry (the same builder: every judge serving every county of the circuit, the pinned 126 judges, the directory-against-layer agreement on every county and the partition check re-run), each circuit's judge count on the card, the smoke anchor (the 6th Circuit at the Capitol), and the service-worker cache name, since the file is cache-first. The subdistricts are not drawn, so a change to them moves no geometry here; the card's subdistrict row rests on the court order's own sentences |
| School board zones (AR, 965 on 176 boards) | **Decennial, after each census**, and whenever a board moves its seats to at large (Act 424 of 2023 let a board do so) | which body redraws a board's zones is not measured here; the Secretary of State compiles the zones and the Arkansas GIS Office publishes the statewide layer | geometry (`ar/scripts/build_ar_school_board_districts.py` rebuild: the exact counts of 965 zones and 176 boards, the eight boards moving to at large seat by seat, the four now wholly at large, the two districts sharing a name, the agreement gate and the card's sentences re-run) and the service-worker cache name, since the file is cache-first. The quarterly `--watch` row in `ar/WATCH.md` is the tripwire; a change to a board moving to at large stops the rebuild until the GIS Office's notes are re-read |
| Fire districts (AR, 971) | **At no fixed time**: the 20 documents the layer links for districts' lines are, by their file names, county ordinances, court orders, resolutions and annexations; no census or election calendar moves them | each district's map is certified by the mayor, county judge or county fire coordinator and sent to the Arkansas GIS Office, which publishes the statewide layer (A.C.A. § 12-10-329, as the layer's own description puts it); which body may create or change a district is not measured here | geometry (`ar/scripts/build_ar_fire_districts.py` rebuild: the exact counts of 971 districts and 135 sets of counties, the two extra Siloam Springs records the spec declares and the latest of their dates, the four records that label ground, every county name, the agreement gate, the per-county coverage check, the card's sentences and the three inside points and one outside point re-run) and the service-worker cache name, since the file is cache-first. The quarterly `--watch` row in `ar/WATCH.md` is the tripwire |
| City council wards (AR, 56 in 12 cities) | **At no fixed time**: a city changes its wards by its own ordinance, and an annexation moves a ward's edge; the state's copy of Little Rock's Ward 6 took effect on 9 September 2026, so a ward's lines can move in any year | each city council; the Arkansas GIS Office publishes the state's copy of every city's wards, which describes itself as not the exact legal boundaries. Which seats a city elects by ward and which by the whole city is set by the city's own ordinances, and was measured here from the ballot | geometry (`ar/scripts/build_ar_city_wards.py` rebuild: the exact counts of 56 wards in 12 cities, which cities are drawn as read from `ar/data/source/ar-city-council-seats.json`, the agreement gate, the card's sentences and the three inside points and one outside point re-run), the service-worker cache name, since the file is cache-first, and `ar/scripts/build_ar_city_councils.py --check`, which holds every drawn ward to a seat its voters elect and every such seat to a drawn ward. A city that moves its seats from ward to citywide, or the reverse, changes which cities are drawn, so the seats file is edited first. The quarterly `--watch` rows in `ar/WATCH.md` are the tripwire |

### LA — NOT YET WRITTEN

No blast-radius entries for Louisiana except the precinct layer, the two parishes whose council
districts are drawn from their own maps and the city council district layer, all added 2026-10-21.
Owned by the Louisiana thread.

| Layer | Exposure class | Enacting authority | What breaks |
|---|---|---|---|
| Election precincts (LA, 3,569) | **At no fixed time**: a parish changes its precincts | which body may change a precinct is not measured here; the Legislature's redistricting office publishes every parish's precincts in one statewide file, edition by edition, and the one drawn is dated 27 January 2026 | geometry (`la/scripts/build_la_precincts.py` rebuild: the exact-count and every-parish guards, the five areas of Lake Pontchartrain the file leaves undefined, the 6,000-point agreement gate and the per-parish cover check with its five declared lake floors all re-run), the smoke anchor (the precinct at the ground-truth point), the exact count in `la/scripts/validate_index.py`, the card's edition sentence, which the builder's `--check` holds, and the service-worker cache name, since the file is cache-first. A newer edition on the Legislature's page stops `--watch` and the build until the builder's `EDITION` is changed. The quarterly `--watch` row in `la/WATCH.md` is the tripwire |
| Parish council districts from the parish's own map (LA, 17: Orleans 5, East Baton Rouge 12) | **Decennial, after each census**, and whenever a court orders new districts: East Baton Rouge's Plan 4B is under a Voting Rights Act suit filed in June 2024 (Dunn v. East Baton Rouge Parish), with no ruling found on 2026-10-21 | the New Orleans City Council and the Metropolitan Council of Baton Rouge and East Baton Rouge Parish, each by its own ordinance or plan; each publishes its districts as a map layer of its own, which is what is drawn | geometry (`la/scripts/build_la_parish_districts.py` rebuild: each district's pinned 2020 people, East Baton Rouge's Plan 4B figures within 60 people, the witness the layer's name and description give, the uncovered-ground ceilings and the agreement gates all re-run), the people pinned in `OWN_MAP_PARISHES`, the source sentences on each district and on the sources page, and the service-worker cache name, since the file is cache-first. `la/scripts/validate_sources.py` check 6 re-reads both layers monthly and warns when a line, a district's people or the parish line moves |
| City council districts (LA, 22 in 4 cities) | **At no fixed time**: a city changes its districts by its own ordinance, most often after each decennial census, and an annexation or a correction to the Census Bureau's map of the city moves an edge (one Bossier City block of 600 people is outside the city on the 2020 census's map and inside it on today's) | each city council, under its charter: Lafayette's council adopted its districts on 21 June 2022, Central's map says it was remapped on the 2020 census for the November 2022 election, and no adoption date was found for Bossier City's or Slidell's, whose being drawn after the 2020 census is measured from how they balance on the 2020 and 2010 censuses | geometry (`la/scripts/build_la_city_wards.py` rebuild: each district's pinned 2020 people, the city's own figures with the two recorded differences, the layer names it reads as a witness, the tiling ceilings, the shared-topology simplification and the every-block agreement all re-run), the roster's seats for each city, the card's empty state, the City card's list of drawn cities and the sources page's sentences (all held by the builder's `--check`), and the service-worker cache name, since the file is cache-first. `la/scripts/validate_sources.py` check 7 re-reads all four layers, the Census Bureau's map of each city and Bossier City's plan figures monthly |

### KS, NE, ND, OH, SD — COURT DISTRICTS ONLY

No other blast-radius entries for these five states. Their court district layers were added
2026-11-27, all built by `scripts/build_state_courts.py` from whole counties dissolved out of each
app's `state-counties.json`. A rebuild is `python3 scripts/build_state_courts.py --fetch <tag>`,
then `python3 scripts/build_state_courts.py <tag>` and a `sw.cache_name` bump (the map is
cache-first; the judge list is not).

| Layer | Exposure class | Enacting authority | What breaks |
|---|---|---|---|
| Judicial districts (KS, 31) | **At no fixed time**: an act of the Legislature moving a county between districts | the Legislature (statute not read here); read from each district's page on kscourts.gov | geometry and the judge list's keys; the builder stops unless all 105 counties fall in exactly one of 31 districts |
| District court districts (NE, 12) | **At no fixed time**: an act of the Legislature | the Legislature (statute not read here); read from the Judicial Branch's district map pages. The county court's districts differ for Otoe and Fillmore, and this layer follows the district court | geometry and the judge list's keys; 93 counties in 12 districts |
| Judicial districts (ND, 8) | **At no fixed time**: the Supreme Court amends Administrative Rule 6 | the Supreme Court of North Dakota; read from Administrative Rule 6 on ndcourts.gov | geometry and the judge list's keys, which are district names, not numbers; 53 counties in 8 districts |
| Court of appeals districts (OH, 12) | **At no fixed time**: an act of the General Assembly | the General Assembly (statute not read here); read from the Supreme Court of Ohio's courts of appeals page | geometry and the judge list's keys; 88 counties in 12 districts |
| Judicial circuits (SD, 7) | **At no fixed time**: a change to the circuits under state law (which body makes it was not read here) | not measured; read from the Unified Judicial System's circuit pages | geometry and the judge list's keys; 66 counties in 7 circuits |


### AL, CO, FL, ID, MD, MO, MT, NM, NV, OR, PA, TX, UT, WA, WV, WY — COURT DISTRICTS ONLY

No other blast-radius entries for these sixteen states. Their court district layers were added
2026-11-27 the same way as the five above: `scripts/build_state_courts.py` dissolves whole counties
out of each app's `state-counties.json`, and a rebuild is `--fetch <tag>`, then `<tag>` and a
`sw.cache_name` bump (the map is cache-first; the judge list is not).

| Layer | Exposure class | Enacting authority | What breaks |
|---|---|---|---|
| Judicial circuits (AL, 41) | **At no fixed time**: an act of the Legislature amending Code of Alabama 12-11-2 (counties) or 12-17-20 (judges) | the Legislature; read from those sections through the code page's own GraphQL address | geometry, the judge list's keys and the seat ceiling the fetch holds the county sites to; 67 counties in 41 circuits |
| Judicial districts (CO, 23) | **At no fixed time**: an act of the General Assembly | the General Assembly (statute not read here); read from the Judicial Branch's trial courts by district page | geometry and the judge list's keys; 64 counties in 23 districts |
| Judicial circuits (FL, 20) | **At no fixed time**: an act of the Legislature amending Florida Statutes 26.021 (counties) or 26.031 (judges) | the Legislature; read from those sections on the Legislature's statutes site, which also set each circuit's judges (630) | geometry, the judge list's keys and the seat ceiling the fetch holds each circuit's site to; 67 counties in 20 circuits. Four circuits (the Third, Twelfth, Thirteenth and Seventeenth) name no judge, and their 'none' lines must stay without judges |
| Judicial districts (ID, 7) | **At no fixed time**: an act of the Legislature amending Idaho Code 1-802 to 1-808 | the Legislature; read from those sections, which also set each district's seats (51) | geometry, the judge list's keys and the seat count the fetch holds the directory to; 44 counties in 7 districts |
| Appellate judicial circuits (MD, 7) | **At no fixed time**: an amendment to Article IV, section 14 of the Maryland Constitution, which names each circuit's counties | the voters, on an amendment the General Assembly proposes; read from section 14 as the Maryland Manual prints it | geometry, the judge list's keys and the count the fetch holds each circuit to (one justice and one Appellate Court judge, and eight at-large judges besides); 23 counties and Baltimore City in 7 circuits. Baltimore City is keyed as the county fabric names it, "Baltimore city" |
| Judicial circuits (MO, 46) | **At no fixed time**: a circuit realignment plan the Judicial Conference submits to the General Assembly (RSMo 478.073, beginning 2020 and every twenty years after), or an act realigning the circuits; the plan may not change the number of circuits | the Judicial Conference and the General Assembly; read from the courts' circuit table (courts.mo.gov file 281) | geometry and the judge list's keys; 114 counties and the city of St. Louis in 46 circuits. The city is keyed as the county fabric names it, "St. Louis city", and the two courthouses whose names carry no county are in `MO_HOUSES` |
| Judicial districts (MT, 22) | **At no fixed time**: an act of the Legislature | the Legislature (statute not read here); read from the county menu on the Judicial Branch's District Courts page | geometry and the judge list's keys, and the statewide count of district judges that page states; 56 counties in 22 districts |
| Judicial districts (NM, 13) | **At no fixed time**: an act of the Legislature | the Legislature (statute not read here); read from the Judicial Branch's Courts by District page | geometry and the judge list's keys; 33 counties in 13 districts. The judges come from a terms list whose file is renamed with each update, found from its page each time |
| Judicial districts (NV, 11) | **At no fixed time**: an act of the Legislature amending NRS 3.010 (counties) or 3.011 to 3.0197 (judges); and **every six years**, when every district judge's term ends together (next on 4 January 2027) | the Legislature; read from those sections, which also set each district's seats (90) | geometry, the judge list's keys and the seat count the fetch holds every district to; 17 counties in 11 districts. Nine districts' judges come from a list read by hand, and the fetch stops from 4 January 2027 until it is read again |
| Judicial districts (OR, 27) | **At no fixed time**: an act of the Legislature amending ORS 3.012 | the Legislature; read from ORS 3.012, which also sets each district's seats (186) | geometry, the judge list's keys and the seat count; 36 counties in 27 districts |
| Judicial districts (PA, 60) | **At no fixed time**: an act of the General Assembly moving a county or changing a district's judges | the General Assembly (the statute that draws the districts was not read here; 42 Pa.C.S. section 911 sets the judges); read from the Unified Judicial System's Judicial Districts page, with each district's judges set by section 911 (470; Act 58 of 2023 added seats, Montgomery's two from January 2028) | geometry, the judge list's keys and the seat ceiling the fetch holds the list to; 67 counties in 60 districts |
| Courts of appeals districts (TX, 15) | **At no fixed time**: an act of the Legislature amending Texas Government Code 22.201 (counties) or 22.216 (justices) | the Legislature; read from those sections in the statutes file the Legislature's site reads | geometry, the judge list's keys and the bounds the fetch holds each court's page to; 254 counties in 15 pieces. The districts overlap (the 1st and 14th share ten counties; Hunt is in the 5th and 6th; Gregg, Rusk, Upshur and Wood in the 6th and 12th), so a piece is the counties the same courts share, and a change to any overlap changes the pieces. Section 22.201 writes "LaSalle", which `TX_FABRIC` maps to the fabric's "La Salle" |
| Judicial districts (UT, 8) | **At no fixed time**: an act of the Legislature | the Legislature (statute not read here); read from the courts' map of judicial districts | geometry and the judge list's keys; 29 counties in 8 districts |
| Superior courts (WA, 32) | **At no fixed time**: an act of the Legislature joining or separating counties' courts, or changing a court's number of judges | the Legislature (RCW 2.08.061 to 2.08.065 set the judges; which statute joins counties was not read here); read from the Court Directory's Judicial Districts Reference List | geometry and the judge list's keys, which are court names ("Benton and Franklin Counties"), not numbers; 39 counties in 32 courts, and the fetch stops if a court lists more judges than the RCW allows |
| Judicial circuits (WV, 30) | **At no fixed time**: an act of the Legislature, which sets each circuit's size and number of judges | the Legislature (statute not read here); read from the Judiciary's circuit court map, a PDF whose file name changes with each posting, found from the Circuit Courts page each time | geometry and the judge list's keys, and the statewide count of circuit judges that page states; 55 counties in 30 circuits |
| Judicial districts (WY, 9) | **At no fixed time**: an act of the Legislature | the Legislature (statute not read here); read from the Judicial Branch's Find a Court list | geometry and the judge list's keys, and the statewide count of district judges the district courts page states; 23 counties in 9 districts |

---

## The detection layer (executable NOW)

Extend `scripts/validate_sources.py`:
- Add a per-source `vintage` field to the manifest and an `expected_successor` watch. For TIGERweb
  CD layers: watch for the appearance of a CD121 layer name on the TIGERweb MapServer (the
  current live layer is the 120th, "120th Congressional Districts; January 1, 2026 vintage," field
  `CD120` — rolled from the 119th on 2026-09-03; a new Congress rolls both the layer name and the
  field, and the 119th is still served at `tigerWMS_ACS2025/MapServer/54` if a vintage diff is ever
  needed). For Socrata: the
  existing newer-edition catalog search already handles year-versioned ids (CPS attendance
  boundaries). For shapefile sources: monitor the per-layer provenance page listed in the manifest.
- Add a "redistricting-watch" section to the monthly tracking issue that validate_sources.py
  already opens/updates on WARN/FAIL. It must NOT edit anything — detection only.
- Monitoring sources (checklist, not a scraper): Census Redistricting Data Program pages; state
  redistricting commission sites; Loyola Law School "All About Redistricting"; Redistricting Data
  Hub; city clerk / districting-commission pages (Chicago Committee on Rules; NYC Districting
  Commission).

Adjacent platform risk to watch: Socrata is now Tyler "Data & Insights," and SODA3 is the new
default. The 2025 SODA iteration moves the query endpoint from `/resource/IDENTIFIER.json` to
`/api/v3/views/IDENTIFIER/query.json` and requires that "query requests must be either
authenticated by a user or marked with a valid application token"; SODA2 endpoints still run in
parallel. Keep SOCRATA_APP_TOKEN populated and add a manifest note per Socrata source so a future
SODA2 deprecation is caught by validate_sources rather than by a broken layer.

---

## The response procedure (numbered drill, per changed layer)

Policy decision, recorded: **show-current-until-effective.** New maps are usually enacted long
before they take effect; the app keeps showing CURRENT districts until the effective date, then
switches. Optionally show a banner "New maps take effect [date]." Rationale: users want to know who
represents them TODAY; showing not-yet-effective districts is a correctness bug, not a feature.

1. **Confirm enactment + effective date.** Cite the enacting instrument (ordinance / public act /
   court order). Record both dates. Do nothing to geometry until you have both.
2. **Acquire authoritative geometry**, in order of preference: (a) official shapefile from the
   enacting body; (b) city portal new dataset id; (c) TIGER/Line vintage. Never scrape a rendered
   map.
3. **Provenance intake.** Save the original into `il/data/source/raw/` with a name encoding layer +
   vintage + enactment citation (e.g. `chi_wards_2033_ordinance-O2033-XXXX.shp`).
4. **Full-precision conversion** into `il/data/` (GeoJSON).
5. **build_embedded_boundaries.py entry.** If the changed layer is an anchor, add/update its LAYERS
   entry (Visvalingam keep-shapes, per-layer simplify % + precision). All anchors must be
   registered — CHI currently registers only 1 of its 3 anchors in build_embedded_boundaries.py;
   this parallel fix must be complete before a redistricting event or the smoke test's offline
   classification is under-protected. Regeneration must still clear the built-in gate: ≥99.5%
   agreement on 2,000 seeded random points against the app's own even-odd point-in-polygon AND zero
   points classified into >1 district (topology break = hard fail), feature count/properties
   unchanged.
   - **Legislative layers are now pre-built too (R2-2, 2026-07).** The U.S. House / IL Senate / IL
     House GEOMETRY no longer queries TIGERweb live — it ships as `data/app/{congress,il-senate,il-house}-districts.json`,
     built by **`scripts/build_legislative_boundaries.py`**. This changes the drill for those layers:
     the builder fetches TIGERweb directly (`STATE='17'`) and simplifies, so steps 2–4 (shapefile
     intake / `data/` conversion) don't apply — the builder *is* the intake. On a redistricting or a
     TIGERweb vintage roll (CD120 → CD121, or a new "State Legislative Districts" layer — both have now
     been seen, and they behaved DIFFERENTLY. The CD roll (2026-09-03) RETIRED its field, so every
     builder naming CD119 broke. The SLD roll to 2026, measured the same day, changed only the layer
     NAME: indices 1/2 still serve upper/lower, SLDU/SLDL survived, and all 12 chambers across the
     fleet measured geometrically identical (~180,000 sampled points, 17 sub-metre disagreements) —
     so it needed no rebuild at all, only the vintage pin in ny/scripts/validate_sources.py. Check
     WHICH KIND a roll is before assuming a rebuild), update the
     `LAYERS` dict in `build_legislative_boundaries.py` (TIGERweb layer index, district field,
     `min_features`), re-run it, and **update the
     `data_files.geometry` feature counts in `metro-worksheet.json`** so `validate_index.py` matches.
     **RE-RUN IT FOR THE WHOLE FAMILY, NEVER ONE CHAMBER** (changed 2026-09-25): all three chambers
     are simplified in ONE mapshaper run, because two IL House districts make up one IL Senate
     district and mapshaper builds topology within one file — simplifying a chamber alone is exactly
     what makes the shared edge diverge, which it did for weeks (55 of 59 pairings with a Senate
     vertex more than 25 m off any House line, worst 210 m, visible as two highlight lines parting at
     zoom 16). The builder now takes no chamber argument for that reason, and
     `build_legislative_boundaries.py --check` is the offline CI gate on the shipped files.
     Three gates run before it writes: the per-layer ≥99.5% / zero-topology-break point sample, the
     cross-layer nesting (exact, no tolerance), and a fidelity ceiling of 25 m on how far the true
     boundary may stray from the line drawn for it.
     **AND THE CACHE-FIRST BUMP IS A WORKSHEET EDIT, NOT A HAND EDIT TO `sw.js`**: `CACHE_NAME` sits
     inside a GENERATED region, so change `cache_name` in `metro-worksheet.json` and re-run
     `generate_metro_files.py`, or `check_cache_version.py` fails the merge and a returning visitor
     keeps the old geometry. Rebuilding this geometry also moves `il/data/app/district-search.json`,
     which stores each district's extent and an interior point — re-run
     `build_district_search.py` in the same change or its `--check` fails on the stale extents.
     Every other state ships the same index for its U.S. House, Senate and House districts
     (`<tag>/data/app/district-search.json`, since 2026-12-03): rebuilding any of those three
     boundary files means `python3 scripts/build_district_search.py --national <tag>` in the same
     change (offline, shapely only), and a changed district count means the worksheet's
     `district-search.json` geometry entry changes with it.
     Because the geometry is now static, a redistricting that once "just worked" via live TIGERweb now
     **requires this manual rebuild** — otherwise the app ships the old maps. (The officeholder rosters
     are unaffected — still weekly.)
6. **Regenerate data/app + bump sw.js CACHE_NAME.** Cached old geometry in users' service workers
   must be invalidated; a CACHE_NAME bump is the only thing that forces refetch. Respect the sw.js
   exactly-one-list invariant.
7. **Update ground-truth points + smoke assertions.** Protocol: re-classify the existing landmark
   points against the NEW geometry and update expected values; ADD a second point that changed
   districts across the remap as a regression sentinel (proves the new geometry is actually
   different, not stale). CHI's anchor triad is school-board district / IL Supreme Court / Board of
   Review at the Loop (41.8825, -87.6285); NYC's is borough=Manhattan at City Hall (40.71274,
   -74.00602) plus the mid-East-River negative point.
8. **LAYER_AREA_RANK re-check** — a remap can change relative area ordering.
9. **Roster join-key audit.** District numbers can be renumbered, not just redrawn — CHI's ERSB
   history already proved numbering schemes change (10 districts + lettered subdistricts, full
   21-member board seated Jan 2027). Verify the scraper/builder join keys still map officials to the
   right districts.
10. **validate_index floors update** — feature counts and roster counts may change (e.g. a new
    precinct raises NYC's 78-precinct count).
11. **Update validate_sources manifest vintage** to the new dataset id / vintage / provenance URL.
12. **Worksheet + regenerated docs.** Update the fork's metro-worksheet.json (layers, anchors,
    ground-truth, data_sources) and run `generate_metro_files.py` (MECHANIZATION_PLAYBOOK Conversion
    2). The `--check` gate fails until worksheet and code agree.
13. **Transition-period question.** Dual-map support (showing current and future maps
    simultaneously) is explicitly **OUT of scope.** Recorded decision: the app shows effective-today
    districts only; candidates/advocates wanting draft maps are pointed elsewhere. Override only on
    explicit user instruction.
14. **Update this runbook's appendix.** Update the appendix row for the changed layer
    (enactment/effective dates, publication venue) in the same PR — a runbook whose own tables go
    stale on first use has failed its purpose. Once MECHANIZATION_PLAYBOOK Conversion 2 is live,
    instead mark the appendix tables as GENERATED regions emitted from each fork's
    metro-worksheet.json (which step 12 already updated), making the worksheet the single source
    and this step automatic — from that point, hand-editing the appendix is a `--check` failure.

Every step lands via PR through the normal gates (validate_index static gate, smoke behavior gate,
engine parity assertion). Officeholder changes remain human-reviewed.

---

## The rehearsal schedule

- **Yearly live-fire:** the already-annual CPS attendance-boundary rotation (new SYxxyy dataset each
  school year — e.g. the SY2526 elementary/middle/high boundary datasets on the Chicago portal)
  exercises steps 2–6 and 10–11 at small scale against real machinery. Treat each SY rollover as the
  mandatory annual drill; if it is painful, the runbook is wrong and gets fixed then, not in 2031.
- **One tabletop drill** of the full 14-step procedure against a hypothetical ward remap before
  2030.
- **Calendar checkpoints:** 2029 Q4 — verify this runbook against current code. 2031 Q2 — P.L.
  94-171 lands; begin state-layer watch. Per-metro municipal watch windows open when each city's
  districting commission convenes.

---

## Roster-side effects

After a remap, incumbents map to new district numbers mid-term or at the next election. Scrapers
keyed on district number attribute correctly ONLY after official sources update their own district
assignments — there is a lag. The weekly-PR human-review pattern is the safety net (never
auto-commit officeholder data; force-push + `gh pr list` guard on a fixed bot branch). Add a
post-remap **roster sanity sweep**: spot-check 3 known officials' districts against news sources
before merging the roster PR that follows a remap.

---

## Appendix — per-metro quick tables

Maintenance rule (step 14): every executed response procedure updates its layer's row here in the
same PR; once Conversion 2 is live these tables become GENERATED regions sourced from each fork's
metro-worksheet.json and hand-edits fail `--check`.

### CHI — layer → authority → next-map source → last enactment/effective

| Layer | Enacting authority | Next map published at | Last enactment / effective |
|---|---|---|---|
| Wards (50) | Chicago City Council | Committee on Rules; city data portal (new dataset id) | Ordinance O2022-1318, approved May 16, 2022 (43–7); effective for the 2023 municipal elections (May 2023) |
| Cook County commissioner (17) | Cook County Board | Cook County GIS / clerk | Redistricting Ordinance approved Sep 23, 2021; commissioners nominated/elected under it in 2022 |
| IL Congress / Senate / House | IL General Assembly | ilga.gov; TIGER/Line | 2021 maps; effective 2022 |
| IL Supreme Court districts | IL General Assembly | ilga.gov | PA 102-0011, effective Jan 1, 2022 — first redraw since 1964; may not change in 2031 |
| Cook County Board of Review | statute | ilga.gov | PA 102-0012 (Board of Review Redistricting) |
| ERSB school board | IL statute (SB15) | ilsenateredistricting.com / city | 10 districts (20 subdistricts) for the 2024 election; full 21-member elected board seated Jan 2027 |
| Chicago police districts (22) | CPD | chicagopolice.org | Administrative; changes rarely, not census-tied |
| CPS attendance boundaries | CPS | Chicago data portal (SYxxyy dataset id) | New dataset every school year (e.g. SY2526) |
| Tribal land (1 — Prairie Band Potawatomi trust land) | the United States, on the nation's application — a trust acquisition, not a redistricting | Census TIGERweb/AIANNHA, whose vintage rolls annually | AIANNH 2980 is ABSENT from the Census 2020 vintage and present in the current one, so the parcel entered the map between 2020 and 2026; no enactment date is published |

### NYC — layer → authority → next-map source → last enactment/effective

| Layer | Enacting authority | Next map published at | Last enactment / effective |
|---|---|---|---|
| City Council (51) | NYC Districting Commission | nyc.gov/site/districting | Commission map sent to Council late 2022; effective Feb 2023 for the 2023 elections; next ~2032–2033 |
| US Congress (NY) | Legislature / IRC / courts | Legislature; TIGER/Line | Enacted Feb 28, 2024 (after the 2022 special-master map); volatile — three maps in three years |
| NY Senate / Assembly | Legislature / IRC | IRC; TIGER/Line | Senate: 2022 special-master map. Assembly: redrawn, signed Apr 24, 2023, effective 2024 |
| NYPD precincts (78) | NYPD | nyc.gov | 116th Precinct opened Dec 18, 2024 (Rosedale, SE Queens), carved from the 105th/113th — first new precinct since 2013 |
| Community districts | NYC charter | nyc.gov | Rarely change |
| School zones | DOE | DOE / open data | Annual |
| Tribal land (11 areas) | the United States, on a nation's application; New York State for the two state reservations | Census TIGERweb/AIANNHA, whose vintage rolls annually | No enactment date is published; Poospatuck's state reservation rests on N.Y. Indian Law, Article 10, read 2026-10-10 |

### SF — layer → authority → next-map source → last enactment/effective

| Layer | Enacting authority | Next map published at | Last enactment / effective |
|---|---|---|---|
| Supervisor districts (11) | SF Redistricting Task Force | DataSF (successor to `hcgx-vtsb`) | April 2022 map; next task force ~2032 |
| Election precincts | SF Dept. of Elections | DataSF (successor to `jg6x-23ig`, "Defined <year>") | 2022 precinct map; redraws with the supervisor cycle |
| CA Congress / Senate / Assembly | CA Citizens Redistricting Commission | wedrawthelines.ca.gov; TIGER/Line | 2021 maps, effective 2022; watch Prop 50-style mid-decade changes |
| BART Director districts (9) | BART Board | bart.gov / BART ArcGIS | 2022 Plan E2; holds "until the next round following the 2030 US Census" |
| SFPD districts (10) | SFPD | DataSF (successor to `d4vc-q76h`) | Last major realignment 2015 |
| SFUSD attendance areas | SFUSD | DataSF (new `…(20xx-20xx)` dataset id) | New dataset every school year |

Cross-reference: when any of these changes, execute the 14-step response procedure above and update
the fork's metro-worksheet.json so MECHANIZATION_PLAYBOOK Conversion 2's `--check` gate and
Conversion 3's fleet-status stay green.

### WI — layer → authority → next-map source → last enactment/effective

| Layer | Enacting authority | Next map published at | Last enactment / effective |
|---|---|---|---|
| US Congress (WI, 8) | WI Legislature | TIGERweb Legislative layer 0 | 2022 map (SCOWIS-selected, Johnson v. WEC), effective 2022 |
| WI Senate (33) / Assembly (99) | WI Legislature (2024 remap signed after Clarke v. WEC) | TIGERweb Legislative layers 1/2 | 2024 maps, effective the 2024 general — a MID-DECADE change; watch for more |
| County subdivisions / places / school districts | Census Bureau (TIGER vintage) | TIGERweb (live layers self-update) | rolling |

### MI — NOT YET WRITTEN

No quick table for Michigan, although it has a blast-radius section above. Owned by the Michigan
thread.

### IA — NOT YET WRITTEN

No quick table for Iowa. Owned by the Iowa thread.

### KY — NOT YET WRITTEN

No quick table for Kentucky. Owned by the Kentucky thread.

### MN — NOT YET WRITTEN

No quick table for Minnesota. Owned by the Minnesota thread.
