# WATCH.md — redistricting watch calendar (California, San Francisco in depth)

The one place the dates live. `docs/REDISTRICTING_RUNBOOK.md` (master in the Chicago repo;
pointer stub here) is *what to do* when a boundary changes; this file is *when to look*.
Keep it at repo root so it's the first thing seen. Update the "Last done" column each time
you complete a row — a checkpoint with a stale date is a checkpoint that didn't happen.

Rule of thumb: **detection runs itself monthly; you run the SFUSD drill yearly; you open
the runbook per-layer whenever a map is enacted.** Everything below is just those three
habits pinned to dates so a trigger never catches you cold.

---

## Standing (already automated — verify, don't perform)

| Cadence | What | Where | You do |
|---|---|---|---|
| **On any change** to this state's U.S. House, Senate or House boundary file (a redistricting, a court order, a new TIGER vintage), or to `ca/data/app/supervisor-districts.json` | The district-name search index: one point, extent and name per district of those layers, which answers "State Senate District 12" here and "California Senate District 12" in every other state's app | `ca/data/app/district-search.json` | Run `python3 scripts/build_district_search.py --national ca` in the same change as the boundary rebuild; if a chamber's district count changed, change the `district-search.json` entry in `ca/metro-worksheet.json` too. CI's `--check` fails until it is done. |
| **2031**, when TIGERweb publishes 2030 census blocks | The Census 2020 block populations the compare screen counts people with, the one dataset here that cannot change until then | `ca/data/app/population/` | Point `scripts/build_block_population.py` at the 2030 block and tract layers, set this app's `INSTANCES` row's `total` to its 2030 count and rebuild with `--instance ca`. `--check` forces it: the first legislative map drawn on 2030 blocks fails against 2020 people until this row is done. |
| Weekly (Thu 13:00 UTC) | The board of supervisors of each of the 57 counties outside San Francisco (`ca/data/app/ca-county-officials.json`), from the County Officials Directory of the Secretary of State's California Roster | `.github/workflows/ca-update-county-officials.yml` → PR on change | Review + merge the PR. The Roster is published once a year, so most weeks change nothing and open no PR; the job exists to catch the next edition, or a corrected file, the week the Secretary of State links it. A red run means the file stopped reading the way it was measured on 2026-11-16 (58 county entries, one "Board of Supervisors" heading in each, districts 1 to 5), or a name arrived in a shape the builder refuses; read the file before changing the builder. |
| **January 2027**, and each January after a November election | Supervisors elected the year before take office around the start of the year, on a date that varies with a county's charter, and the Roster keeps naming their predecessors until its next edition (the 2026 file is dated 29 June 2026) | `ca/data/app/ca-county-officials.json`; the County card states the file's date | Nothing to rebuild until the Secretary of State publishes the next edition, which the weekly job picks up. If a reader reports a name that has left office, that is this row and not a parser fault. If the next edition has not appeared by the end of July, ask the Secretary of State's California Roster desk when it will, through the Letters thread. |
| Monthly (1st, 14:00 UTC) | Source-freshness + redistricting-watch scan | `.github/workflows/validate-sources.yml` → single tracking issue on WARN/FAIL | Glance at the issue when it updates. A WARN = a trigger below may have fired. |

---

## Yearly — the SFUSD drill (the load-bearing habit)

| When | What | Runbook steps | Last done |
|---|---|---|---|
| Late summer, when SFUSD's new school-year attendance-area dataset posts | The attendance areas are republished each school year under a **brand-new dataset id** (in use: `e6tr-sxwg`, "…(2024-2025)"); `validate_sources.py`'s year-search WARNs when a newer edition appears. Execute the response procedure against the rotated dataset as a live rehearsal. | Steps 2–6, 10–11 | _(never — first cycle is summer 2026)_ |

This is the only time the machinery gets exercised before it matters. If the drill is
painful, fix the runbook **that year**, not during the 2031 census scramble.

---

## Per-election — voting center & drop-box refresh

| When | What | Last done |
|---|---|---|
| ~1 month before each election, when sf.gov posts the election's drop-box / voting-center locations | Refresh `data/app/early-voting-sites.json` (hand-transcribe the official list from sf.gov/return-your-ballot + the Voter Information Pamphlet, geocode, verify pins against the Department's own locations map), update the election name in the `early-voting` layer's `intro` in `index.html`, update the `source_url` in `scripts/validate_sources.py` PROVENANCE if the page moved, and bump `sw.cache_name` in `metro-worksheet.json` + regenerate | 2026-07 (initial — June 2026 primary list; the Department describes the 37 drop boxes in recurring terms) |

The layer's honesty depends on this row: the card **intro** names the election the shipped
list was published for, so a stale file is visibly stale rather than silently wrong — but
refresh it anyway (each feature also carries an `election` property for provenance; it is
not rendered). The transcription is manual (no open point dataset exists on DataSF —
re-check the catalog each cycle in case that changes).

---

## Per-file re-checks — the boundary files no job rewrites

`docs/EAM_STATUS.md` measures whether every data file the app reads is under a
stated plan, and on 2026-10-01 **seven of San Francisco's fourteen were under
none.** Six are boundary geometry and one is the gap record; not one of them
names a person, so no officeholder was going stale. Geometry is exactly the
case a weekly job cannot serve — a scraper run every Tuesday against a city
boundary that has not moved since 1856 is a guaranteed no-op — and the honest
alternative is a stated cadence here.

Each row names its own files so the instrument can see them. The checkpoint
rows below state the same triggers in prose and name no file, which is why
these exist beside them rather than instead of them.

| Cadence | Files | Why this clock | Last done |
|---|---|---|---|
| **3 January 2029**, when the members elected in November 2028 take their seats | `congress-districts.json` | *Mid-decade, dated.* All 52 districts, drawn since 3 January 2027 from TIGERweb layer 0 (CD120), the map California's voters adopted in November 2025 (Proposition 50) and the November 2026 election used; until that day the file was layer 4, the 119th Congress's map, and 44 of the 52 districts differ between the two. The Census Bureau's block file for the 120th Congress gives 377,587 of the state's 377,591 populated 2020 blocks the district the shipped file gives (measured 2026-11-16 by `scripts/check_congress_block_file.py`; the builder's docstring names the four). `ca/scripts/build_legislative_boundaries.py` refuses to run on or after 3 January 2029 (`serving_until`) until a person has re-read which map the November 2028 election used; then rebuild the file and its tile archive (`scripts/build_vector_tiles.py --only ca:congress`), re-run the population check and refresh the roster. The decennial response is the 2031–2032 checkpoint below | 2026-11-16 (rebuilt on CD120, in the change for 3 January 2027) |
| **Annually**, when TIGERweb publishes a new legislative vintage | `ca-senate-districts.json`, `ca-assembly-districts.json` | *Decennial.* Statewide since 2026-11-11, from TIGERweb's 2026 state legislative layers; `check_serving_map` in the builder refuses a layer whose name has moved, which is how a vintage roll shows itself | 2026-11-11 (rebuilt statewide) |
| **Annually**, on the same TIGERweb vintage roll | `ca-state-outline.json`, `state-counties.json` | *Almost-never.* The state line and the 58 county lines move only by a boundary agreement, which TIGER then re-publishes. The outline draws the wash's lighter band and decides where the statewide layers answer, the ZIP layer among them; the county file is the county layer's source. Rebuild with `ca/scripts/build_state_outline.py` and `ca/scripts/build_state_counties.py` | 2026-11-11 (built) |
| **Annually**, on the same TIGERweb vintage roll | `san-francisco-county-outline.json` | *Almost-never.* The city and county boundary is consolidated and has not moved since 1856; TIGER re-publishing it is the only thing that can change these bytes. A year is the shortest cadence that is not a pretence | **_(never)_** |
| **Annually** | `police-districts.json` | *Administrative, rare.* SFPD redraws its districts by departmental decision, last in 2015, so there is no date to anchor to. The monthly source scan probes the DataSF dataset for reachability and a rename; it cannot see the boundary itself move under the same dataset id, which is what this re-read is for | **_(never)_** |
| **Annually** | `sf-neighborhoods.json` | *Administrative, rare.* The city's 41 analysis neighborhoods are maintained by Planning and revised on no schedule. Same gap as the row above: the dataset id is watched, the geometry inside it is not | **_(never)_** |
| **Annually**, when TIGERweb's AIANNHA service moves to a new vintage | `tribal-areas.json` | *Almost-never.* The Census redraws tribal land rarely, and the land is served cache-first. `python3 scripts/build_tribal_areas.py --check` holds the file to the land-to-government join and the Bureau of Indian Affairs' list on every pull request; it never proves the Census has not redrawn. The two seats read from the nations' own sites (Round Valley at Covelo, Yocha Dehe at Brooks) are dated in the join (`seatFromNation`), and `scripts/validate_tribal_join.py --check` fails the day the Bureau lists a state for either. Rebuild with `python3 scripts/build_tribal_areas.py --state California --tag ca` and compare the 150 pieces | 2026-11-12 (built) |
| **Annually** | `coverage-gaps.json` | The one file here with no upstream: its source is the guidebook's own gaps block, and `build_coverage_gaps.py --check` re-emits and compares on every pull request, so file-versus-record drift is already impossible. The cadence is for the RECORD — a gap can go stale in the direction nothing detects, which is a blocker quietly lifting with no one re-reading it | **_(never)_** |

**A `--check` PROVES A FILE MATCHES ITS INPUTS AND NEVER THAT THE INPUTS ARE
CURRENT**, which is why the gap record is in the table rather than excused by
it.

---

## Levels of government the fourth test asks about

`docs/DONE_STANDARD.md` scores each app against thirteen expected levels of
government, and six of those are owed only where the state has the level. Two
were left to this app's own thread to measure, because whether San Francisco
has them at all had never been established. **Both were measured on 2026-10-01
and both are absent, which is the standard's "a state genuinely lacks a level"
case: covered by the fact rather than by an ask.** Neither needs a letter to a
publisher, because nobody is withholding anything — there is no line to draw.

| Question | What was measured | What follows |
|---|---|---|
| **Does San Francisco contain a court whose judges are elected by district? ANSWERED 2026-10-01: no.** | California elects judges at three levels and none of them cuts this city. The **Supreme Court** is elected at large statewide. The **Court of Appeal** is elected by appellate district, and the First Appellate District is twelve whole counties with San Francisco entirely inside it. The **superior court** is elected under Cal. Const. art. VI sec. 16, *"Judges of superior courts shall be elected in their counties"* — and San Francisco is one consolidated city and county, so its superior court election is city-wide. That the current rule is countywide rather than sub-county is confirmed from the other direction by SCA 16 of the 2005–06 session, which **proposed** sub-county judicial election districts for superior court judges; a constitutional amendment would not have been needed had the districts already existed. The constitutional text is cited from knowledge rather than fetched: `leginfo.legislature.ca.gov` publishes `User-agent: *` / `Disallow: /`, which this project obeys, and three other routes tried on the day were dead (`courts.ca.gov/courts/judicial-selection-elections` 404, `sfsuperiorcourt.org/judges` redirects to `sf.courts.ca.gov/judges` which 404s, and `codelibrary.amlegal.com` refuses this client). | Entry 8 does not apply to this app. Both court-district lines that touch San Francisco are the city's own edge, which the app already draws. If a future California instance serves beyond this city the Court of Appeal districts become real work, because they are unions of whole counties and the lines then fall inside the app's ground. |
| **Is any San Francisco school board elected by district? ANSWERED 2026-10-01: no, both are elected at large.** | Two bodies qualify and neither is districted. The **San Francisco Unified School District** Board of Education seats seven commissioners, elected at large to four-year terms, as the district's own page states. **City College of San Francisco**'s Board of Trustees seats seven, elected by all the district's voters — four of the seats were contested in a single at-large race in 2024. | Entry 10 does not apply to this app. The standard's own at-large precedent settles what is owed: where a body elects at large, naming the members is the whole answer and there is no district to draw. Both boards are city-wide, so the ground they cover is the ground the app already covers. **This is the one entry worth re-reading if the city ever changes how it elects either board** — a charter amendment moving SFUSD to districts would make entry 8's neighbour real work overnight. |

**NEITHER OF THESE IS A GAP RECORD AND THAT IS DELIBERATE.** A record in
`data/app/coverage-gaps.json` is reader-facing, and it tells a reader that
something they might expect is missing. Nothing is missing here: a reader
clicking anywhere in San Francisco is told who their judges and their school
board members answer to, because both are elected by the whole city. Writing a
gap record would state a false absence.

---

## Fixed checkpoints (put these on a real calendar)

| Date | Trigger | Action | Done |
|---|---|---|---|
| **2029 Q4** | Pre-cycle dry read | Re-read the redistricting runbook against current code; confirm the per-layer inventory still matches reality. Catches drift while it's calm. | ☐ |
| **2031 Q2** | P.L. 94-171 redistricting data delivered to states (statutory deadline ~Apr 1 2031; the 2020 cycle slipped — don't assume) | Begin active watch on congressional + state-legislative layers. | ☐ |
| **2031–2032** | CA Citizens Redistricting Commission adopts new maps (congressional / senate / assembly), effective 2032 elections | Per-layer response for `congress` / `ca-senate` / `ca-assembly` — all three are **pre-built statewide geometry** (`build_legislative_boundaries.py` from TIGERweb; SF-clipped until 2026-11-11), so the work is a rebuild + anchor re-verify, staged on enactment, shipped at effectiveness. | ☐ |
| **2032** | SF Redistricting Task Force redraws Supervisor districts (charter: within ~9 months of census data; last map April 2022) | `supervisor-district` is an **offline anchor + roster layer**: rebuild `supervisor-districts.json` from the successor DataSF dataset, re-verify the City Hall / Ferry Building ground-truth anchors, confirm the roster builder still joins. The **election-precinct map redraws on the same cycle** — expect a successor to `jg6x-23ig` with a new "Defined <year>" title (`validate_sources`' year-search watches for it). | ☐ |
| **Nov 2026, then every even-year November** | BART Director elections (staggered 4-year terms; SF districts on the ballot: **7 & 8 in 2026**, 9 in 2028) | Re-verify `data/app/bart-directors.json` against bart.gov/about/bod (names, board roles, member URLs); bump `sw.cache_name` + regenerate. | ☐ |
| **2031–2032** | BART redistricting (the 2022 Plan E2 map holds "until the next round following the 2030 US Census") | Rebuild/re-verify the `bart-director` geometry against BART's updated ArcGIS service; re-confirm which districts cover SF. | ☐ |
| Rolling, post-enactment | Census TIGERweb publishes the new CD vintage | **DONE 2026-09-03 — and California actually REDISTRICTED in this roll.** The 119th→120th vintages disagree statewide on 34% of sampled points, whole regions flipping (e.g. Redding: district 1 → 2). The SF clip is NOT affected: its six districts {2,8,11,12,15,16} are identical in both vintages and 18,549 in-window points produced 2 disagreements, both in open water. Rebuilt on CD120. **A future CA instance serving beyond SF must treat this as a real remap, not a rename.** | ☑ |
| Per-body, ad hoc | A commission convenes to redraw any mapped body | Open that layer's watch window; expect an enactment within the session. | ☐ |

---

## Off-cycle triggers (no date — stay alert)

Redistricting is **not** only decennial. Any of these fires the per-layer response
procedure immediately:

- **Court order** — very common 2022–2024 (NY, AL, LA, GA congressional maps).
- **Mid-decade partisan redraw** — the 2025–2026 wave is the live example, and it includes
  **California (Prop 50)**: if the CA congressional map changes mid-decade, `congress`
  rebuilds here on the same staged-enactment rule.
- **Administrative safety reorg** — SFPD redraws district boundaries administratively
  (last major realignment 2015). `police-district` is a **pre-built offline anchor**
  (`d4vc-q76h`): rebuild the file, re-verify the Tenderloin/NORTHERN anchor expectations.
- **Annual school-zone rotation** — the SFUSD drill above is the scheduled instance.

When one fires: confirm enactment + effective date, then work **one layer at a time**
through the runbook. Don't touch layers that didn't change.

---

## Per-metro note

**This file is SF's.** Each sibling fork carries its own `WATCH.md` with its own bodies
and enactment history (Chicago: wards/ERSB/CPS + collar counties; NYC: Districting
Commission, BOE election districts, NYPD precinct reorgs). The decennial and off-cycle
framing is shared; the layer rows are per-city.
