---
name: steward
description: How to drive a districtry pull request to green — the full local gate battery with its real invocations, in CI's order, and how to read a red or check-less bot roster PR as the data event it usually is. Use it whenever a task names a PR or a CI failure — "the smoke test is red on my branch", "drive #412 to green", "bot PR failed Roster fields still published", "coverage gaps says 60884 vs N bytes", "landing_test fails on //", "the bot PRs show zero checks", "compose_app --check is red after my engine edit", "which gates do I run before pushing" — and before any push to this repo. Not for the first red run of a NEW county's workflow (county-n-plus-1), a source or board-form decision (roster-pipeline), the gap text itself (gap-record), or a question about the data.
---

# Stewarding a districtry PR

This file exists for one job: an agent reacting to CI or review activity on a
districtry pull request. It carries only what the default PR-driving rules and
`CLAUDE.md` do **not** already say. Everything about architecture, the ENGINE
fences, the honesty rules and the layer contract lives in `CLAUDE.md`
(Illinois's, at the repo root) and `ca/CLAUDE.md`, `ny/CLAUDE.md`,
`wi/CLAUDE.md`, `ia/CLAUDE.md`, `mi/CLAUDE.md`, is loaded on every turn, and is deliberately
**not** restated here — two documents stating one convention is how
`ENGINE_SYNC.md` drifted from the fences it described.

## 1. Reproduce CI locally — the whole battery, in CI's own order

The generic advice ("run the repo's lint, format, typecheck and unit tests")
does not apply: this repo has none of those. It has the gates in
`.github/workflows/smoke-test.yml` — Python drift gates, then one static and
one browser run per instance, then the root pages — and **that file is the
source of truth**: if this list and that file disagree, that file wins and
this one is stale. The generating rule is one `validate_index.py` line and
one `smoke_test.mjs` line per top-level directory carrying an `index.html`
and a `<tag>/data/app/`, and one `build_coverage_gaps.py` line per instance
with a key in the guidebook's gaps block.

Two of these are easy to get wrong, and both fail in a way that misleads:

- **Illinois' smoke test lives at the repo root**, `scripts/smoke_test.mjs`,
  not `il/scripts/`. Every other instance has its own under `<tag>/scripts/`.
  Guessing the symmetric path gives `MODULE_NOT_FOUND`, which reads like a
  missing dependency rather than a wrong path.
- **`build_coverage_gaps.py`'s `--metro` and `--out` travel together** —
  either alone fails. `--metro` only chooses which key to emit; without
  `--out` it writes to, or compares against, Illinois' shipped file and fails
  with a byte-count mismatch against that ~60 KB file that looks like real
  drift in the instance you named.

```bash
pip install -c scripts/requirements.txt jsonschema

# --- static gates (stdlib unless noted; fail fast, run these first)
python3 scripts/generate_metro_files.py --check          # GENERATED regions vs worksheets
python3 scripts/build_coverage_gaps.py --check
python3 scripts/build_coverage_gaps.py --check --metro wisconsin --out wi/data/app/coverage-gaps.json
python3 scripts/build_coverage_gaps.py --check --metro iowa      --out ia/data/app/coverage-gaps.json
python3 scripts/build_coverage_gaps.py --check --metro michigan  --out mi/data/app/coverage-gaps.json
python3 scripts/build_coverage_gaps.py --check --metro minnesota --out mn/data/app/coverage-gaps.json
python3 scripts/build_coverage_gaps.py --check --metro indiana   --out in/data/app/coverage-gaps.json
python3 scripts/build_coverage_gaps.py --check --metro northcarolina --out nc/data/app/coverage-gaps.json
python3 scripts/build_coverage_gaps.py --check --metro kentucky  --out ky/data/app/coverage-gaps.json
python3 scripts/build_coverage_gaps.py --check --metro oklahoma  --out ok/data/app/coverage-gaps.json
python3 scripts/build_coverage_gaps.py --check --metro southcarolina --out sc/data/app/coverage-gaps.json
python3 scripts/build_coverage_gaps.py --check --metro tennessee --out tn/data/app/coverage-gaps.json
python3 scripts/build_coverage_gaps.py --check --metro arkansas --out ar/data/app/coverage-gaps.json
python3 scripts/build_coverage_gaps.py --check --metro mississippi --out ms/data/app/coverage-gaps.json
python3 scripts/build_coverage_gaps.py --check --metro louisiana --out la/data/app/coverage-gaps.json
python3 scripts/build_coverage_gaps.py --check --metro missouri --out mo/data/app/coverage-gaps.json
python3 scripts/build_coverage_gaps.py --check --metro georgia --out ga/data/app/coverage-gaps.json
python3 scripts/build_coverage_gaps.py --check --metro virginia --out va/data/app/coverage-gaps.json
python3 scripts/build_coverage_gaps.py --check --metro westvirginia --out wv/data/app/coverage-gaps.json
python3 scripts/build_coverage_gaps.py --check --metro pennsylvania --out pa/data/app/coverage-gaps.json
python3 scripts/build_coverage_gaps.py --check --metro nevada --out nv/data/app/coverage-gaps.json
python3 scripts/build_coverage_gaps.py --check --metro arizona --out az/data/app/coverage-gaps.json
python3 scripts/build_coverage_gaps.py --check --metro newjersey --out nj/data/app/coverage-gaps.json
python3 scripts/build_coverage_gaps.py --check --metro newhampshire --out nh/data/app/coverage-gaps.json
python3 scripts/build_coverage_gaps.py --check --metro texas --out tx/data/app/coverage-gaps.json
python3 scripts/build_coverage_gaps.py --check --metro florida --out fl/data/app/coverage-gaps.json
python3 scripts/build_coverage_gaps.py --check --metro ohio --out oh/data/app/coverage-gaps.json
python3 scripts/build_coverage_gaps.py --check --metro washington --out wa/data/app/coverage-gaps.json
python3 scripts/build_coverage_gaps.py --check --metro massachusetts --out ma/data/app/coverage-gaps.json
python3 scripts/build_coverage_gaps.py --check --metro colorado --out co/data/app/coverage-gaps.json
python3 scripts/build_coverage_gaps.py --check --metro maryland --out md/data/app/coverage-gaps.json
python3 scripts/build_coverage_gaps.py --check --metro alabama --out al/data/app/coverage-gaps.json
python3 scripts/build_coverage_gaps.py --check --metro oregon --out or/data/app/coverage-gaps.json
python3 scripts/build_coverage_gaps.py --check --metro connecticut --out ct/data/app/coverage-gaps.json
python3 scripts/build_coverage_gaps.py --check --metro utah --out ut/data/app/coverage-gaps.json
python3 scripts/build_coverage_gaps.py --check --metro kansas --out ks/data/app/coverage-gaps.json
python3 scripts/build_coverage_gaps.py --check --metro newmexico --out nm/data/app/coverage-gaps.json
python3 scripts/build_coverage_gaps.py --check --metro nebraska --out ne/data/app/coverage-gaps.json
python3 scripts/build_coverage_gaps.py --check --metro idaho --out id/data/app/coverage-gaps.json
python3 scripts/build_coverage_gaps.py --check --metro hawaii --out hi/data/app/coverage-gaps.json
python3 scripts/build_coverage_gaps.py --check --metro maine --out me/data/app/coverage-gaps.json
python3 scripts/build_coverage_gaps.py --check --metro montana --out mt/data/app/coverage-gaps.json
python3 scripts/build_coverage_gaps.py --check --metro rhodeisland --out ri/data/app/coverage-gaps.json
python3 scripts/build_coverage_gaps.py --check --metro southdakota --out sd/data/app/coverage-gaps.json
python3 scripts/build_coverage_gaps.py --check --metro northdakota --out nd/data/app/coverage-gaps.json
python3 scripts/build_coverage_gaps.py --check --metro alaska --out ak/data/app/coverage-gaps.json
python3 scripts/build_coverage_gaps.py --check --metro vermont --out vt/data/app/coverage-gaps.json
python3 scripts/build_coverage_gaps.py --check --metro wyoming --out wy/data/app/coverage-gaps.json
python3 scripts/build_coverage_gaps.py --check --metro delaware --out de/data/app/coverage-gaps.json
python3 scripts/build_coverage_gaps.py --check --metro nyc       --out ny/data/app/coverage-gaps.json
python3 scripts/build_coverage_gaps.py --check --metro sf        --out ca/data/app/coverage-gaps.json
python3 scripts/validate_gap_counts.py --selftest                 # the claim/label split, both directions, offline
python3 scripts/validate_gap_counts.py                            # a number a record STATES vs the file it describes
python3 mi/scripts/probe_mi_county_boards.py --check      # the MI board probe's artifact vs the tree
python3 mi/scripts/build_mi_returns_roster.py --check     # MI certified-returns names all carry their provenance
python3 mi/scripts/summarize_detroit_roster_change.py --selftest  # the Detroit PR summary cannot lie about a roster change
python3 wi/scripts/build_wi_county_board_directory.py --check
python3 wi/scripts/build_wi_county_outlines.py --check
python3 mi/scripts/build_mi_gap_outlines.py --check       # a county tag with no outline makes the gaps panel claim a clean spot
python3 ia/scripts/build_ia_gap_outlines.py --check       # same, derived from the gap records themselves
python3 scripts/tribal_areas.py --selftest                 # a shared boundary is not an overlap; an error envelope is not "no features"
python3 scripts/bia_tribal_governments.py --check          # the Bureau's government list, names only, no personal columns
python3 scripts/validate_tribal_join.py --selftest         # the join gate catches each thing it exists to catch
python3 scripts/validate_tribal_join.py --check            # no entry may name a government the Bureau does not carry
python3 scripts/build_tribal_areas.py --selftest            # the join and population logic on fixtures
python3 scripts/build_tribal_areas.py --check               # shipped tribal boundaries vs the join table, and each councils file vs data/tribal-councils.json, offline
python3 scripts/build_statewide_officials.py --check        # each app's statewide officials roster vs its seed: offices, names, dates, two senators; offline
python3 scripts/tribal_council_scraper.py --selftest        # the council page reader and its name checks, on fixtures
python3 scripts/build_licence_register.py --selftest       # the register's checks catch a missing file, a moved quote, a bad class
python3 scripts/build_licence_register.py --check          # LICENSE-DATA.md's register of source terms vs data/licence-register.json and the tree
python3 scripts/build_downloads.py --selftest                # the zips leave out a show-only file, credit the rest, and give the same bytes twice
python3 scripts/build_downloads.py --check                   # no restricted file in any state's download; data.html's state list vs metros.json
python3 scripts/build_officeholder_search.py --selftest     # the roster reader: one record, a member list, a vacant seat, a seat label
python3 scripts/build_officeholder_search.py --check        # every roster reads; a seat whose layer is in its app's district list is in that list
python3 scripts/build_brand_tokens.py --check
python3 scripts/validate_contrast.py                     # text vs ground, both tiers
python3 scripts/compose_app.py --check                   # engine/ vs every instance's fences
python3 scripts/check_engine_parity.py --fleet            # fences agree across instances; names partial blocks
python3 scripts/build_county_status.py --check
python3 scripts/build_eam_status.py --selftest        # shape_of held to files whose shape is settled
python3 scripts/build_eam_status.py --check           # Examined / Answered / Maintained per state
python3 scripts/backfill_board_seats.py --check
python3 scripts/build_county_board_offices.py --check  # ISBE addresses still agree with the counties' own
python3 scripts/build_dark_map_palette.py --check
python3 scripts/build_landing_page.py --check
python3 scripts/build_coverage_map.py --check            # every instance's outline path resolves
python3 scripts/build_fleet_outlines.py --check          # the hand-off's outlines match each instance's own
python3 scripts/build_privacy_page.py --check
python3 scripts/build_about_page.py --check              # /about.html vs the tree it describes; every number on it is read at build time
python3 scripts/build_feedback_page.py --check           # /feedback.html, the report form every footer links, vs its generator
python3 scripts/build_ai_page.py --check                 # /ai.html vs its generator, and its claims: no AI host served, no AI in workflows or scripts, pushes open PRs
python3 scripts/build_help_page.py --check               # /help.html vs its generator; every control it names still carries that label in the maps
python3 scripts/validate_analytics.py                    # which counter each page loads: GoatCounter on all but the recorded exceptions, GA only where a worksheet declares it
python3 scripts/build_history_page.py --check
python3 scripts/build_manifests.py --check
python3 scripts/build_county_pages.py --check            # the 183 per-county board pages (il 83, wi 72, ia 17, mi 11) vs their rosters, the 60 workflows that rewrite one, and any county roster no adapter reads
python3 scripts/build_results_pages.py --check            # the election results pages and the county pages' results sections vs the results files; also fails when a results job stops rebuilding them
python3 scripts/build_candidates_page.py --check          # il/chicago-candidates.html vs the Board's filed list; also fails when the ward card names another election or the daily job stops rebuilding the page
python3 scripts/build_election_notices.py --selftest      # the three kinds of results-notice wording, the calendars it refuses and the reminder file's shape, on fixtures
python3 scripts/build_election_notices.py --check         # each app's election calendar, its map block and its reminder files vs <tag>/data/source/election-calendar.json; also fails when a job rewriting a list the notice reads stops rebuilding it
python3 scripts/build_il_gis_board_rosters.py --check     # the seven Illinois boards whose members ride the boundary feature; fails on a carded county with no roster and no recorded reason
python3 scripts/build_llms_txt.py --check                 # /llms.txt vs the fleet it describes; its page set comes from sitemap.xml, so it cannot name a page that is not there
python3 scripts/build_endpoint_inventory.py --check       # docs/ENDPOINT_INVENTORY.md vs the tree: runtime hosts, dataset counts, point transmission; also fails once the repo starts recording a term it calls unrecorded
python3 scripts/build_sitemap.py --check                 # sitemap.xml PARSES as XML, and every page's lastmod matches its last commit (regenerate with no flag; a page you have edited but not committed dates today, so the order you run it in no longer matters). A parse FAIL means no crawler can read any of it — that is what a double hyphen in its header comment did on 2026-09-12.
python3 scripts/build_redirect_stubs.py --check           # the 8 root shells, the /android short address and 404.html vs their sources
python3 scripts/build_share_pages.py --check              # the link-preview page per app and layer that a shared map link opens first, vs the worksheets
python3 scripts/build_question_forms.py --check          # every question page's address box vs that page's own .cta
python3 scripts/build_district_search.py --check         # the "33rd ward" index: every district present, its point inside it, live sources unchanged
node scripts/build_zip_index.mjs --check                 # each app's ZIP code index and fleet-zips.json, rebuilt from the committed ZIP archives and outlines (about a minute); a refreshed ZIP archive needs `node scripts/build_zip_index.mjs`
python3 scripts/build_legislator_pages.py --check         # the 12 state-legislature and congress pages vs their rosters and worksheets
python3 scripts/build_concept_pages.py --check           # circuit court, township, school board, judicial subcircuit vs their rosters and il/index.html
python3 scripts/build_officeholder_tables.py --check      # the 20 officeholder tables vs their rosters, and the weekly workflows that rewrite one
python3 scripts/validate_favicon.py
python3 scripts/validate_steward_mirror.py                # this file runs the same battery smoke-test.yml does, compared both ways
python3 scripts/validate_gate_counts.py                   # CLAUDE.md's stated battery size vs smoke-test.yml's own steps and invocations
python3 scripts/validate_structured_data.py               # every ld+json block parses, every @id resolves on its own page, every ItemList counts its own elements
python3 scripts/build_wikidata_draft.py --check           # docs/WIKIDATA.md vs metros.json; --verify re-fetches the 20 ids and is network, not CI
python3 scripts/validate_shell_continuations.py
python3 scripts/validate_workflow_deps.py
python3 scripts/validate_workflow_checkout.py             # a workflow that commits sitemap.xml checks out full history and does not re-shallow it
python3 scripts/undeliverable.py                         # the shipped e-mail domains still resolve MX; the recorded dead ones are still dead
python3 scripts/validate_skills.py                       # every skill's pointers resolve
python3 scripts/validate_python_hygiene.py --selftest     # proves all four checks below catch their defect AND pass its near-miss
python3 scripts/validate_python_hygiene.py                # a name imported nowhere (Logan's missing `import os` filed a robots decline as an outage), a dict key set twice (Python keeps the LAST, as PyYAML does), a shared module shadowing an instance's own copy, and a bare sys.argv[1] opened for writing (a `--help` run wrote a file called `--help`)
python3 scripts/validate_arcgis_format.py                # no app asks ArcGIS for f=geojson
node scripts/esri_rings_test.mjs                          # ring nesting, on fixtures
node scripts/map_link_test.mjs                            # pasted Google/Apple Maps links and coordinates, read by the one shared parser
node --experimental-strip-types --test services/link-lookup/main_test.ts   # the short-link lookup follows only Google and Apple hops
node scripts/office_address_test.mjs                      # the address a legislator's office pin is looked up by: fixtures, then every shipped district office (no phone number in it, its city and ZIP line kept)
node scripts/build_og_image.mjs --check                    # every surface's social card is the one the renderer wrote, labelled with its metros.json tag (provenance, not pixels)
python3 scripts/validate_instance_registration.py         # every instance named in every table
python3 scripts/validate_instance_assets.py               # every same-origin asset a page names exists
python3 scripts/validate_telephones.py                    # every tel: link a page serves dials one number; every shipped telephone holds at most one
python3 scripts/build_metro_outline.py --check           # IL ring + anchor registry
python3 wi/scripts/build_metro_outline.py --check
python3 ia/scripts/build_metro_outline.py --check
python3 mi/scripts/build_metro_outline.py --check
python3 mo/scripts/build_metro_outline.py --check
python3 ga/scripts/build_metro_outline.py --check
python3 va/scripts/build_metro_outline.py --check
python3 wv/scripts/build_metro_outline.py --check
python3 pa/scripts/build_metro_outline.py --check
python3 nv/scripts/build_metro_outline.py --check
python3 az/scripts/build_metro_outline.py --check
python3 nj/scripts/build_metro_outline.py --check
python3 nh/scripts/build_metro_outline.py --check
python3 tx/scripts/build_metro_outline.py --check
python3 fl/scripts/build_metro_outline.py --check
python3 oh/scripts/build_metro_outline.py --check
python3 wa/scripts/build_metro_outline.py --check
python3 ma/scripts/build_metro_outline.py --check
python3 co/scripts/build_metro_outline.py --check
python3 md/scripts/build_metro_outline.py --check
python3 al/scripts/build_metro_outline.py --check
python3 or/scripts/build_metro_outline.py --check
python3 ct/scripts/build_metro_outline.py --check
python3 ut/scripts/build_metro_outline.py --check
python3 ks/scripts/build_metro_outline.py --check
python3 nm/scripts/build_metro_outline.py --check
python3 ne/scripts/build_metro_outline.py --check
python3 id/scripts/build_metro_outline.py --check
python3 hi/scripts/build_metro_outline.py --check
python3 me/scripts/build_metro_outline.py --check
python3 mt/scripts/build_metro_outline.py --check
python3 ri/scripts/build_metro_outline.py --check
python3 sd/scripts/build_metro_outline.py --check
python3 nd/scripts/build_metro_outline.py --check
python3 ak/scripts/build_metro_outline.py --check
python3 vt/scripts/build_metro_outline.py --check
python3 wy/scripts/build_metro_outline.py --check
python3 de/scripts/build_metro_outline.py --check
python3 scripts/build_press_list.py --check                # PRESS_LIST.md vs press-list.json
python3 scripts/validate_doc_counts.py                    # "N layers" in prose vs the worksheets
python3 scripts/validate_doc_counts.py --selftest         # pattern C reads the one real "N for <instance>" count and not the four sentences sharing its shape
python3 scripts/validate_serp_lengths.py                  # every page's title and description fit a search result
python3 scripts/robots_policy.py --selftest                # the one robots.txt reader against three saved files AND this site's own (its Content-Signal must parse: search=yes, ai-input=yes, ai-train=no, use=reference), plus the per-host Crawl-delay pacer: one queue per delay-stating site, `www.` folded, others parallel
python3 scripts/sync_r2_files.py --selftest                # the publish's copy to the R2 files host: signer against AWS's examples, a whole run against a loopback bucket, and the maps' filesUrl (run in Node) asking for each file at its upload key
python3 scripts/election_results_common.py --selftest     # the election results writer: a fixture with a leader, a tie, a withheld count, an empty precinct, a vote-for-more-than-one race and votes counted outside every precinct, read back, plus three inputs it must refuse
python3 scripts/build_il_county_election_results.py --selftest     # the Illinois county fold: clerks' contest titles, ballot lines and precinct names read as its docstring says
python3 scripts/il_clarity_election_results_reader.py --check -o il/data/source/election-results-clarity-raw.json     # the committed Clarity read matches the hand-downloaded reports and record.json
python3 scripts/il_cook_election_results_reader.py --check -o il/data/source/election-results-cook-raw.json     # the committed suburban Cook read matches the hand-downloaded spreadsheets and record.json
python3 scripts/chicago_election_results_scraper.py --selftest     # election night: the reader finds a Chicago election's results page by its date on a copy of the Board's list, and refuses a date two elections share
python3 scripts/check_results_update.py --selftest     # election night: the check that lets a count go live unreviewed publishes a count that only grew, and holds one that went down or lost a race, a candidate or a precinct
python3 scripts/wait_for_pr_checks.py --selftest     # election night: the wait reads a pull request's workflow runs, never the commit-status API, and reads no run at all as absent, never as passed
python3 scripts/build_chicago_election_results.py --selftest     # election night: the runoff builder writes a runoff that covers only part of the city, and refuses a runoff race short of its ward or a turnout that leaves out a precinct with a runoff race
python3 scripts/validate_robots_adoption.py --selftest   # the fetch/robots-read detector against 13 cases, including a docstring that names the seam without reaching it
python3 scripts/probe_robots_verdicts.py --check   # the runner robots record still describes the tree
python3 scripts/validate_robots_adoption.py             # every fetching script reads robots.txt or is in UNWIRED_AT_SWEEP; entries FAIL when orphaned or now wired, so the backlog only shrinks
python3 scripts/workflow_run_evidence.py --selftest        # tells a run from a run GitHub recorded for a workflow file it could not START: no job, nothing scraped, and not evidence about the refresh
python3 scripts/check_roster_workflow_health.py --selftest   # the watchdog's verdicts: a forgiven run concludes success having rebuilt nothing, so the staleness clock reads the run whose rebuild step RAN; and ROBOTS_DECLINED, where a workflow red because its scraper declined a host that refuses us reads ROBOTS-REFUSED — every entry re-audited against the tree, any OTHER step failing still FAILING
python3 scripts/probe_user_agents.py --selftest           # read_robots() over stub responses: the robots-read path --probe depends on
python3 scripts/probe_user_agents.py --check              # user-agent measurements vs the tree; retired brands; unmeasured browser-string files; the figures CLAUDE.md, the guidebook and scraper_common.py quote
python3 wi/scripts/build_wi_circuit_court_roster.py --selftest      # the circuit-court name join: three recoveries, and the collisions it must refuse
python3 wi/scripts/wi_coa_scraper.py --selftest                    # the Court of Appeals scrape forgives ONE failure: 7 shapes forgiven as exit 75, 10 kept red
python3 wi/scripts/wi_coa_staleness.py --selftest                  # and not forever: the 60-day ceiling, the forgiven-run classifier, and the workflow coupling it reads
python3 wi/scripts/mps_school_board_scraper.py --selftest          # the MPS board scrape's eight guards on doctored pages; the parse matching MPS's live HTML is the weekly run's question
python3 wi/scripts/validate_sources.py --selftest        # the LTSB filing watcher: a new filing (the layer is named for its window), a redraw at an unchanged count, a moved count
python3 wi/scripts/wi_county_board_scraper.py --selftest            # the county board scrape's robots decision: a site-wide disallow refuses, an API host's 403 does not, 5xx and 202 refuse, and the Archive rung never routes round a disallow
python3 scripts/isbe_precinct_fabric.py --selftest         # the five Jasper-test reconciliation causes
python3 scripts/il_library_trustees_scraper.py --selftest   # the library board-page reader's six shapes and five refusals
python3 scripts/build_il_library_trustees.py --selftest   # whose a library page's printed telephone or e-mail is: one trustee's entry ships, a shared one ships on nobody
python3 scripts/peoria_county_board_scraper.py --selftest   # both index shapes at once: the CivicPlus editor paragraphs, the retired subhead headings, and the prose the anchor keeps out
python3 ia/scripts/ia_county_minutes_chair_scraper.py --selftest   # the four refusals that stand between a chair card and a wrong name
python3 ia/scripts/build_ia_county_chair.py --selftest              # the carry-forward rules: only `unreachable`, never a refusal, never past 60 days or a January
python3 wi/scripts/build_wi_municipal_executives.py --selftest      # the same, narrower: never a refusal, a dead link, a page that read without witnessing, 60 days, or an April election
python3 ia/scripts/build_ia_county_officers.py --selftest           # display_name strips a salutation and keeps a Jr./Sr. suffix and a published credential; and the party name-join, which ships no party when no ISAC row matches the officer or when two do
python3 ia/scripts/ia_supervisor_district_scraper.py --selftest     # the supervisor scrape's robots gate, both halves: a refused URL never reaches requests.get, and two fetches of a delay-stating host are actually spaced
python3 ia/scripts/ia_city_officials_scraper.py --selftest           # the bound on a council page's LAST member, whom no next member bounds: a footer's city-hall number never becomes their phone, and a real one at the page's own offset survives
python3 ia/scripts/ia_city_council_scraper.py --selftest             # the fourteen 25k-plus cities' five parser shapes: `3rd Ward` is not a street address, a caps line can carry role and name together, and a staff title is dropped with its name printed
python3 ia/scripts/build_ia_city_councils.py --check                 # the shipped city councils: every seat count exact, no home address in any field, and the two cities that name no mayor still naming none
python3 ar/scripts/build_ar_city_councils.py --check                 # the hand-kept council seats: the done standard's cities and seat counts, every name on its recorded page, the shipped file rebuilt exactly, every drawn ward a seat its voters elect
python3 nc/scripts/build_nc_city_councils.py --check                 # the same for North Carolina's 42 places
python3 ok/scripts/build_ok_city_councils.py --check                 # the same for Oklahoma's 16 cities
python3 sc/scripts/build_sc_city_councils.py --check                 # the same for South Carolina's 17 places
python3 tn/scripts/build_tn_city_councils.py --check                 # the same for Tennessee's 28 cities
python3 ks/scripts/build_ks_city_councils.py --check                 # the same for Kansas's 16 cities, the pages read once by hand or rendered once held to their dated excerpts
python3 ne/scripts/build_ne_city_councils.py --check                 # the same for Nebraska's 7 cities
python3 nd/scripts/build_nd_city_councils.py --check                 # the same for North Dakota's 7 cities
python3 sd/scripts/build_sd_city_councils.py --check                 # the same for South Dakota's 3 cities
python3 ak/scripts/build_ak_city_councils.py --check                 # the same for Alaska's 3 cities, Anchorage's read from the feed its members page fills itself in from
python3 vt/scripts/build_vt_city_councils.py --check                 # the same for Burlington, read with the intermediate its server leaves out pinned
python3 me/scripts/build_me_city_councils.py --check                 # the same for Maine's 4 cities, Portland's read from the feed its Council Bios page fills itself in from
python3 wy/scripts/build_wy_city_councils.py --check                 # the same for Wyoming's 4 cities
python3 mt/scripts/build_mt_city_councils.py --check                 # the same for Montana's 6 cities, Bozeman's from a page read once by hand
python3 nv/scripts/build_nv_city_councils.py --check                 # the same for Nevada's 6 cities, Reno's read from the feed its council page fills itself in from
python3 nm/scripts/build_nm_city_councils.py --check                 # the same for New Mexico's 10 cities, Las Cruces' from a page read once by hand
python3 md/scripts/build_md_city_councils.py --check                 # the same for Maryland's 10 cities, Gaithersburg's from a page read once by hand
python3 id/scripts/build_id_city_councils.py --check                 # the same for Idaho's 13 cities, Meridian's and Nampa's from pages read once by hand
python3 al/scripts/build_al_city_councils.py --check                 # the same for Alabama's 24 cities, Montgomery's from pages read once by hand
python3 mo/scripts/build_mo_city_councils.py --check                 # the same for Missouri's 27 cities, Kansas City's, Kirkwood's and Grandview's from pages read once by hand
python3 co/scripts/build_co_city_councils.py --check                 # the same for Colorado's 28 cities and towns, Loveland's, Englewood's and Fountain's from pages read once by hand
python3 ut/scripts/build_ut_city_councils.py --check                 # the same for Utah's 38 cities and metro townships, Cottonwood Heights' and Taylorsville's from pages read once by hand, Sandy's through its feed
python3 wa/scripts/build_wa_city_councils.py --check                 # the same for Washington's 45 cities, seven of them from pages read once by hand, Everett's and Issaquah's with the pinned browser client
python3 az/scripts/build_az_city_councils.py --check                 # the same for Arizona's 31 cities and towns, nine of them from pages read once by hand, Avondale's and Prescott's with the pinned browser client
python3 fl/scripts/build_fl_city_councils.py --check                 # the same for Florida's 103 cities, towns and villages, eleven of them from pages read once by hand, Dania Beach's through its feed
python3 tx/scripts/build_tx_city_councils.py --check                 # the same for Texas's 119 cities and towns, 24 of them from pages read once by hand, Plano's and Pflugerville's through their feed
python3 ky/scripts/build_ky_county_districts.py --selftest           # the precinct-placing rules: ballots first, 2022 only where it agrees, one empty district filled, Army posts left out
python3 ky/scripts/build_ky_county_districts.py --check              # the shipped magisterial and council districts hash to their record and cover each drawn county
python3 ar/scripts/build_ar_townships.py --check                     # Arkansas's townships: hash and per-county counts against their record, every name a township, every county covered by its own
python3 ar/scripts/build_ar_court_districts.py --check               # the newest states' court districts are whole counties: every county in exactly one, every district's area its own counties' area
python3 in/scripts/build_in_appeals_districts.py --check             # the same for Indiana's Court of Appeals districts
python3 ok/scripts/build_ok_judicial_districts.py --check            # the same for Oklahoma's judicial districts
python3 sc/scripts/build_sc_judicial_circuits.py --check             # the same for South Carolina's judicial circuits
python3 tn/scripts/build_tn_judicial_districts.py --check            # the same for Tennessee's judicial districts
python3 scripts/build_state_courts.py --selftest                     # the shared court reader's name and title rules, on fixed cases
python3 scripts/build_state_courts.py --check                        # the same for Kansas, Nebraska, North Dakota, Ohio and South Dakota, and each judge list against its kept excerpt and the drawn districts
python3 nc/scripts/build_nc_court_districts.py --check              # North Carolina's superior and district court districts against the kept text of G.S. 7A-41 and 7A-133: the parse, the judge counts, each district's area from the county file and the 2010 pieces, the interior points, and a county file that has not moved
python3 ar/scripts/build_ar_precincts.py --check                     # a statewide precinct layer: hash and per-county counts against its record, each county covered by its own precincts, the card's stated wording
python3 ak/scripts/build_ak_precincts.py --check                     # the same for Alaska, grouped by House district
python3 al/scripts/build_al_precincts.py --check                     # the same for Alabama, county by county
python3 az/scripts/build_az_precincts.py --check                     # the same for Arizona, county by county
python3 co/scripts/build_co_precincts.py --check                     # the same for Colorado, county by county
python3 fl/scripts/build_fl_precincts.py --check                     # the same for Florida, county by county
python3 ga/scripts/build_ga_precincts.py --check                     # the same for Georgia, and each precinct's note on what the 2026 ballots say about its county matches the county map check's record
python3 id/scripts/build_id_precincts.py --check                     # the same for Idaho
python3 in/scripts/build_in_precincts.py --check                     # the same for Indiana
python3 ky/scripts/build_ky_precincts.py --check                     # the same for Kentucky
python3 la/scripts/build_la_precincts.py --check                     # the same for Louisiana
python3 md/scripts/build_md_precincts.py --check                     # the same for Maryland, with its overlap counts and its water floors
python3 mo/scripts/build_mo_precincts.py --check                     # the same for Missouri, county by county
python3 mt/scripts/build_mt_precincts.py --check                     # the same for Montana, with its overlap counts and each precinct's own date
python3 nc/scripts/build_nc_precincts.py --check                     # the same for North Carolina
python3 nm/scripts/build_nm_precincts.py --check                     # the same for New Mexico, with its overlap counts and Sandoval's joined pieces
python3 nv/scripts/build_nv_precincts.py --check                     # the same for Nevada, with its overlap counts, its joined pieces and Douglas County's floor for Lake Tahoe
python3 or/scripts/build_or_precincts.py --check                     # the same for Oregon, county by county
python3 pa/scripts/build_pa_precincts.py --check                     # the same for Pennsylvania, county by county
python3 sc/scripts/build_sc_precincts.py --check                     # the same for South Carolina
python3 tn/scripts/build_tn_precincts.py --check                     # the same for Tennessee
python3 ut/scripts/build_ut_precincts.py --check                     # the same for Utah, and its overlap counts across and within counties
python3 va/scripts/build_va_precincts.py --check                     # the same for Virginia
python3 wa/scripts/build_wa_precincts.py --check                     # the same for Washington, with its overlap counts and the strips it trims
python3 wy/scripts/build_wy_precincts.py --check                     # the same for Wyoming, county by county
python3 vt/scripts/build_vt_voting_districts.py --check              # Vermont's municipal voting districts against their record: every town once, the wards of the six places that have them, each county's coverage, the card's stated wording
python3 me/scripts/build_me_voting_districts.py --check              # Maine's voting districts in six counties against their record: every populated block in one district, the card's stated wording
python3 ar/scripts/build_ar_school_board_districts.py --check        # a published school board map: hash and per-board counts against its record, the builder's test points in the districts it names, the card's stated wording
python3 in/scripts/build_in_school_board_districts.py --check        # the same for Indiana (Indianapolis Public Schools)
python3 sc/scripts/build_sc_school_board_districts.py --check        # the same for South Carolina
python3 tn/scripts/build_tn_school_board_districts.py --check        # the same for Tennessee
python3 nc/scripts/build_nc_school_board_districts.py --check        # North Carolina's districts read from results: every seat drawn once, no point in two seats of one tier; needs shapely
python3 ky/scripts/build_ky_school_board_divisions.py --selftest     # Kentucky's division parsers on fixed cases; needs shapely
python3 ky/scripts/build_ky_school_board_divisions.py --check        # Kentucky's divisions: hash against the record, KRS 160.211 as kept in the repository, the precinct agreement, the card's stated wording
python3 ar/scripts/build_ar_fire_districts.py --check                # Arkansas's fire districts against their record
python3 in/scripts/build_in_conservancy_districts.py --check         # Indiana's conservancy districts against their record
python3 in/scripts/build_in_conservancy_directors.py --check         # Indiana's conservancy boards: every district the map draws, each person a name, each district citing the directory
python3 ok/scripts/build_ok_conservation_districts.py --check        # Oklahoma's conservation districts against their record
python3 ok/scripts/build_ok_conservation_offices.py --check          # Oklahoma's district offices: every district the map draws, an office, a telephone and a district e-mail address for each
python3 ok/scripts/build_ok_conservation_directors.py --check        # Oklahoma's district boards from the districts' own sites: five directors each, only the districts SOURCES names, none skipped
python3 mt/scripts/build_mt_conservation_districts.py --check        # Montana's conservation districts against their record, the coverage of each county, and the card's statement of which city centres the map leaves out
python3 mt/scripts/build_mt_conservation_boards.py --check           # Montana's district boards against the directory PDF they were read from: 58 boards, every seat, no contact detail
python3 nm/scripts/build_nm_conservation_districts.py --check        # New Mexico's conservation districts against their record, the coverage of each county, and the card's statement of which towns the map leaves out
python3 nm/scripts/build_nm_conservation_supervisors.py --check      # New Mexico's elected supervisors against the election results they were read from: names the results settle, no one else
python3 nm/scripts/build_nm_special_districts.py --check          # New Mexico's other elected special districts against their record: 31 districts, the four boards elected by district with every district once
python3 nm/scripts/build_nm_special_district_boards.py --check    # their board members against the election results and the 2025 proclamation: only names the two settle, every special district race listed or refused
python3 or/scripts/build_or_conservation_districts.py --check        # Oregon's conservation district zones against their record, and every 2020 census block in a zone except the counts the builder records
python3 or/scripts/build_or_conservation_directors.py --check        # Oregon's district boards against the directory PDF they were read from: 45 boards, every zone the map draws a seat, no contact detail
python3 ar/scripts/build_ar_city_wards.py --check                    # Arkansas's city wards against their record and the card's stated wording
python3 nc/scripts/build_nc_city_wards.py --check                    # a city ward layer from each city's own map: hash against the record, every map read from where the builder now reads it
python3 ok/scripts/build_ok_city_wards.py --check                    # the same for Oklahoma
python3 sc/scripts/build_sc_city_wards.py --check                    # the same for South Carolina
python3 tn/scripts/build_tn_city_wards.py --check                    # the same for Tennessee
python3 ks/scripts/build_ks_city_wards.py --check                    # the same for Kansas
python3 ne/scripts/build_ne_city_wards.py --check                    # the same for Nebraska
python3 nd/scripts/build_nd_city_wards.py --check                    # the same for North Dakota
python3 sd/scripts/build_sd_city_wards.py --check                    # the same for South Dakota
python3 ak/scripts/build_ak_city_wards.py --check                    # the same for Alaska
python3 vt/scripts/build_vt_city_wards.py --check                    # the same for Vermont
python3 me/scripts/build_me_city_wards.py --check                    # the same for Maine
python3 wy/scripts/build_wy_city_wards.py --check                    # the same for Wyoming
python3 mt/scripts/build_mt_city_wards.py --check                    # the same for Montana
python3 nv/scripts/build_nv_city_wards.py --check                    # the same for Nevada
python3 nm/scripts/build_nm_city_wards.py --check                    # the same for New Mexico
python3 md/scripts/build_md_city_wards.py --check                    # the same for Maryland
python3 id/scripts/build_id_city_wards.py --check                    # the same for Idaho
python3 al/scripts/build_al_city_wards.py --check                    # the same for Alabama
python3 mo/scripts/build_mo_city_wards.py --check                    # the same for Missouri
python3 co/scripts/build_co_city_wards.py --check                    # the same for Colorado
python3 ut/scripts/build_ut_city_wards.py --check                    # the same for Utah
python3 wa/scripts/build_wa_city_wards.py --check                    # the same for Washington
python3 az/scripts/build_az_city_wards.py --check                    # the same for Arizona, each district cut to its city's Census outline
python3 fl/scripts/build_fl_city_wards.py --check                    # the same for Florida
python3 tx/scripts/build_tx_city_wards.py --check                    # the same for Texas, Port Arthur's districts cut to its city's Census outline
python3 ky/scripts/build_ky_conservation_boards.py --check           # the County card's conservation board: a board for every county, every district citing a page the record read, no field the card does not show
python3 nc/scripts/build_nc_conservation_boards.py --check           # the same for North Carolina
python3 sc/scripts/build_sc_conservation_boards.py --check           # the same for South Carolina
python3 ia/scripts/ia_county_board_page_scraper.py --selftest       # the four county board pages whose two outside publishers disagree: a role word at the end of a line is not a name, a committee line is not a supervisor, and a no-break space still separates `District 1` from the name
python3 scripts/build_parcel_fabric_districts.py --selftest        # the geometry repair's three refusals and its drop count
python3 scripts/validate_geometry_measure.py                      # the engine's area/overlap/point-weight block, held to shapely
python3 scripts/validate_qr_code.py                               # the engine's QR block, every mask held to qrcode's matrix
python3 scripts/build_block_population.py --check               # every app's block populations: every file's sums, and each legislative map partitioning its state to a recorded count
python3 scripts/build_legislative_boundaries.py --check         # the cross-layer one: every IL Senate boundary vertex is a vertex of its own two House districts, exactly
python3 ia/scripts/build_legislative_boundaries.py --check      # the same relation in Iowa (Code 42.3, two House per Senate); broken on all 50 pairings until 2026-09-26
python3 wi/scripts/build_legislative_boundaries.py --check      # the same relation in Wisconsin (art. IV s. 5, three Assembly per Senate), plus each declared dropped ring's after-answer re-derived from the shipped bytes
python3 nv/scripts/build_legislative_boundaries.py --check      # the same relation in Nevada (two Assembly per Senate, by a measured pairing rather than by number), shared topology from its first day
python3 oh/scripts/build_legislative_boundaries.py --check      # the same relation in Ohio (art. XI s. 4, three House per Senate, by a measured table rather than by number)
python3 md/scripts/build_legislative_boundaries.py --check      # the same relation in Maryland (art. III s. 3, three delegates per Senate district, at large or from subdistricts inside it, by a measured table)
python3 or/scripts/build_legislative_boundaries.py --check      # the same relation in Oregon (art. IV s. 6, Senate N is House 2N-1 and 2N)
python3 mt/scripts/build_legislative_boundaries.py --check      # the same relation in Montana (measured: Senate N is House 2N-1 and 2N)
python3 sd/scripts/build_legislative_boundaries.py --check      # South Dakota: each Senate district is its House district, or its A and B
python3 nd/scripts/build_legislative_boundaries.py --check      # North Dakota: the same, with District 4 split into 4A and 4B
python3 ak/scripts/build_legislative_boundaries.py --check      # Alaska (art. VI s. 6): House 1 and 2 make Senate A, through 39 and 40 in T
python3 wi/scripts/dropped_rings.py --selftest   # the dropped-ring mechanism, fixtures only
python3 wi/scripts/build_wi_supervisory_districts.py --check-shipped   # every declared dropped ring's AFTER answer, offline
python3 ms/scripts/build_ms_county_officials.py --check         # Mississippi's supervisors and election commissioners: five of each per county, a board office only where three share it, and a commissioner carrying nothing but a name
python3 mo/scripts/build_mo_county_officials.py --check         # Missouri's county governing bodies and officers as shipped: one record per county and the City of St. Louis, every body in the shape the build requires, the recalled Jackson County executive still not named, every seat named or vacant, and no fax number
python3 mo/scripts/build_mo_commission_districts.py --check     # Missouri's commission districts: two per drawn county, the roster's seats, each pair the county's whole area, and the County layer agreeing at 2,000 points
python3 nm/scripts/build_nm_county_commissioners.py --check     # New Mexico's county boards against the saved 2022 and 2024 results they were read from, with the 2026 results marking the seats that change on 1 January 2027
python3 nm/scripts/build_nm_commission_districts.py --check     # New Mexico's commission districts against their record: 101 in 23 counties, every county's districts once, and the card's wording
python3 id/scripts/build_id_county_commissioners.py --check     # Idaho's county boards against the saved 2022 and 2024 results they were read from, with each county's 2026 results marking the seats that change in January 2027
python3 me/scripts/build_me_county_commissioners.py --check     # Maine's county boards against the saved 2022 and 2024 tabulations and four appointees, with the 2026 tabulation equal to the state's cycle list marking the seats that change on 1 January 2027
python3 me/scripts/build_me_commission_districts.py --check     # Maine's commission districts against their record: 60 in 16 counties, each county's districts the seats the County card's file names, and the card's wording
python3 mt/scripts/build_mt_county_commissioners.py --check     # Montana's county boards against the saved 2020, 2022 and 2024 results pages, with the 2026 pages marking the seats that change on 1 January 2027 and how each county elects
python3 mt/scripts/build_mt_commission_districts.py --check     # Montana's commission districts against their record: 20 in the six counties elected by district, each county's districts the seats the County card's file names, and the card's wording
python3 ga/scripts/check_ga_county_maps.py --check           # Georgia's county map check: every map's verdict follows from its districts, every district's from its contests (the record alone, offline)
python3 ga/scripts/build_ga_county_officials.py --check       # Georgia's county commissioners and school board members as shipped: one record per county, every name the winner of its seat's newest contest in office that day, every winner not yet in office dated after it, and the floors
python3 ga/scripts/build_ga_superior_courts.py --check        # Georgia's judicial circuits: whole counties, every county in exactly one, each placed by its recorded court contests, and every judge and district attorney the winner of an election in office that day (offline)
python3 ga/scripts/build_ga_board_districts.py --check         # Georgia's drawn county commission and school board districts: exactly the maps the county map check passes, and each district's seats, voting and tested flag as its record says (offline, no geometry library)
python3 wv/scripts/build_wv_county_officials.py --check         # West Virginia's county commissioners and officers as shipped: one record per county, a commission of three (five in Berkeley and Jefferson), a mailing address only as the commission's office, and no fax number
python3 wv/scripts/build_wv_magisterial_districts.py --check     # West Virginia's 195 magisterial districts: the exact count, the number per county, and the County layer agreeing at 2,000 points
python3 wv/scripts/build_wv_city_wards.py --check                # Charleston's 20 wards: the kept files as the City sent them, every drawn ward inside the city's own ward, overlap only where recorded, and the app's empty note and WV_WARD_CITIES naming the cities drawn
python3 wv/scripts/build_wv_city_councils.py --check             # Charleston's council as shipped: every seat once, no street address outside City Hall's, one number per telephone, no number or e-mail on two members
python3 ca/scripts/build_ca_county_officials.py --check         # California's boards of supervisors outside San Francisco as shipped: one record for each of the 57 counties, San Francisco left to the city's own roster, five numbered seats each, and every name a person's
python3 tx/scripts/build_tx_county_officials.py --check         # Texas's county judges as shipped: one record for each of the 254 counties, one county judge's seat each, every name a person's, and every record carrying the directory file's address and date
python3 tx/scripts/build_tx_county_commissioners.py --check     # Texas's county commissioners as shipped: every record a county the builder reads, four numbered seats with four different names that pass the fleet's name test, and the county's own page and read date on each
python3 tx/scripts/build_tx_commissioner_precincts.py --check  # Texas's commissioner precincts against their record: 36 in nine counties, every county the commissioners file names drawn or named in the builder's UNDRAWN with the reason
python3 pa/scripts/build_pa_county_commissioners.py --check     # Pennsylvania's county boards on the County card: every county the layer draws, every hand-read name in its kept excerpt
python3 fl/scripts/build_fl_county_commissioners.py --check     # the same for Florida
python3 az/scripts/build_az_county_supervisors.py --check       # the same for Arizona's supervisors
python3 ak/scripts/build_ak_borough_officials.py --check        # Alaska's Borough card mayor and assembly: every borough the layer draws, every hand-read name in its kept excerpt
python3 nv/scripts/build_nv_county_commissioners.py --check     # Nevada's 16 county boards on the County card against each county's own page, Esmeralda's in its kept excerpt
python3 ut/scripts/build_ut_county_commissioners.py --check     # Utah's 29 county commissions and councils on the County card against each county's own page
python3 wy/scripts/build_wy_county_commissioners.py --check     # Wyoming's 23 county boards on the County card against each county's own page, Crook's and Natrona's in their kept excerpts
python3 co/scripts/build_co_county_commissioners.py --check     # Colorado's 62 county boards on the County card against each county's own page, 26 in their kept excerpts and Cheyenne's in the state's directory
python3 al/scripts/build_al_county_commissioners.py --check     # Alabama's 67 county commissions on the County card against each county's own page (4 in their kept excerpts) and the Secretary of State's results kept as text
python3 md/scripts/build_md_county_commissioners.py --check     # Maryland's 23 county councils and commissions on the County card against each county's own page, the State Archives' Maryland Manual and its 2026 results
python3 al/scripts/build_al_commission_districts.py --check     # Alabama's commission districts against their record: 28 in six counties, each county's districts the seats the County card's file names, and the card's wording
python3 co/scripts/build_co_commission_districts.py --check     # Colorado's commission districts against their record: 13 in El Paso, Arapahoe and Weld, the three counties that elect by district, each county's districts the seats the County card's file names
python3 nv/scripts/build_nv_commission_districts.py --check     # Nevada's commission districts against their record: Clark County's 7, the seats the County card's file names; Washoe's declared undrawn
python3 ut/scripts/build_ut_commission_districts.py --check     # Utah's commission and council districts against their record: Salt Lake County's 6 and Grand County's 5, the seats the County card's file names
python3 az/scripts/build_az_supervisor_districts.py --check     # Arizona's supervisor districts against their record: 43 in nine counties, each county's districts the seats the County card's file names; Apache, Gila, Graham and Santa Cruz declared undrawn
python3 ak/scripts/build_ak_assembly_districts.py --check       # Alaska's borough assembly districts against their record: Kenai Peninsula's 9 and Matanuska-Susitna's 7, the seats the Borough card's file names
python3 fl/scripts/build_fl_commission_districts.py --check    # Florida's commission districts against their record: 46 in eight counties, the seats the County card's file names; the counties whose districts elect and are not drawn are named in the County card builder's UNDRAWN
python3 md/scripts/build_md_precinct_districts.py --check       # the State Board of Elections' 2026 list of each precinct's council or commissioner district, in the 13 counties whose districts elect: every precinct in one district, each county's precinct count
python3 md/scripts/build_md_commission_districts.py --check     # Maryland's council and commission districts against their record: 81 in 13 counties, each county's districts the seats the County card's file names
python3 oh/scripts/build_oh_council_districts.py --check        # Ohio's county council districts against their record: Cuyahoga's 11, each district the seat the County card's file names, Summit named in UNDRAWN with the reason
python3 pa/scripts/build_pa_council_districts.py --check        # Pennsylvania's county council districts against their record: 30 in Allegheny, Erie and Philadelphia, each district the seat the County card's file names
python3 pa/scripts/build_pa_municipal_officials.py --check      # Pennsylvania's municipal officials on the City, Borough or Township card: the file's shape, floors and name rules
python3 ms/scripts/build_ms_supervisor_districts.py --check      # Mississippi's supervisor districts against their build record, the directory's seats, the Census edition the card names, and the County layer
python3 ms/scripts/build_ms_court_districts.py --check           # Mississippi's six court maps against the court's own county lists and the laws that redraw them in 2027 and 2031, every saved copy re-hashed
python3 ms/scripts/build_ms_judges.py --selftest                 # the judges' parse and the change table's staleness tests, on literals
python3 ms/scripts/build_ms_judges.py --check                    # the shipped judges against their shape, their counts and the court maps
python3 ms/scripts/build_ms_city_councils.py --selftest           # the city council page readers, on literals: the four seat shapes, the name test, the seat labels a page prints, each person's own telephone numbers and five refusals of them, and each person's own e-mail address, read by entry and by card, scrambled by Cloudflare's e-mail protection or not, and eleven refusals of it
python3 ms/scripts/build_ms_city_councils.py --check              # the 15 cities' councils against their declared seats and the name test, Greenville naming nobody with its reason, and each city's telephone numbers and e-mail addresses against the cities that declare them and their floors, with no address carried for two people or as an office's mailbox
python3 ms/scripts/build_ms_city_wards.py --check                 # the nine cities' wards against their councils' ward seats, the card's empty state, the sources page and the record of what each ward layer served
python3 la/scripts/build_la_parish_officials.py --check          # Louisiana's parish governing bodies as shipped: all 64 parishes, every member named and seated, the member, telephone and party floors, no telephone on two members' rows, and no field the builder does not read
python3 la/scripts/build_la_parish_districts.py --check          # Louisiana's parish districts against their build record, the list's seats, the Census edition the card names, and the Parish layer
python3 va/scripts/build_va_local_officials.py --check          # Virginia's local seats against their build record: every county and city, its districts, and a member, a reason or a member who left for every seat
python3 va/scripts/build_va_local_districts.py --check          # Virginia's drawn local districts against the precinct file and exactly the districts the names file lists
python3 va/scripts/build_va_conservation_boards.py --check      # Virginia's soil and water conservation directors against their build record, the 133 counties and cities, the seats state law gives each, and the County or City card's sentences on the boards
python3 va/scripts/build_va_magisterial_districts.py --check    # Virginia's magisterial districts against their build record, the 72 counties drawn from the Department of Elections' lines re-derived, and every sampled point answered once and by its own district
python3 la/scripts/build_la_court_districts.py --check          # Louisiana's courts of appeal and district courts against the parish lists in the kept text of La. R.S. 13:312 and 13:477, and the Supreme Court map against its build record
python3 la/scripts/build_la_judges.py --check                   # Louisiana's judges as shipped: their shape, the justice, appeal and district floors, the party and telephone shares, and the districts the three court maps draw
python3 la/scripts/build_la_city_wards.py --check               # Louisiana's city council districts against their build record, the council seats the list names, and the sentences that name the four drawn cities
python3 la/scripts/build_la_conservation_districts.py --check   # Louisiana's soil and water conservation districts against their build record, and the Parish card's two sentences about their boards
python3 wi/scripts/dropped_rings.py --check       # each declaration's `why` prose against its own m2 and verts, and each builder's FIDELITY_MAX_M against its GAP_CLOSED, across every declaring builder
python3 scripts/scraper_common.py --selftest                # the nine AFR builders' what-moved line, both ways: silent on a stamp-only week, names the record on a real one
python3 scripts/arcgis_error.py --selftest                   # a rate limit told apart from a shape error, both measured wordings and a 429; the 5/15/45 ladder taken then raised, never waited on a 404
python3 scripts/comptroller_afr.py --selftest                # the AFR parser eight scrapers import: LOCALITY_CORRECTIONS all three ways, and the middle initial's comma corrected, printed, suffix left alone
python3 scripts/validate_officeholder_names.py              # absolute: a shipped name that is a phone number, a party label or a page-footer fragment
python3 scripts/validate_chamber_rosters.py --selftest       # the seat-record rules, both ways
python3 scripts/validate_chamber_rosters.py                 # every district a chamber elects has a record; a nameless one says which kind of empty it is
python3 scripts/check_roster_retention.py --base origin/main
python3 scripts/check_cache_version.py --base origin/main       # cache-first data vs CACHE_NAME

# --- per-instance static gate (every instance, run from the repo ROOT)
python3 scripts/validate_index.py    il/index.html
python3 ca/scripts/validate_index.py ca/index.html
python3 ny/scripts/validate_index.py ny/index.html
python3 wi/scripts/validate_index.py wi/index.html
python3 ia/scripts/validate_index.py ia/index.html
python3 mi/scripts/validate_index.py mi/index.html
python3 mn/scripts/validate_index.py mn/index.html
python3 in/scripts/validate_index.py in/index.html
python3 nc/scripts/validate_index.py nc/index.html
python3 ky/scripts/validate_index.py ky/index.html
python3 ok/scripts/validate_index.py ok/index.html
python3 sc/scripts/validate_index.py sc/index.html
python3 tn/scripts/validate_index.py tn/index.html
python3 ar/scripts/validate_index.py ar/index.html
python3 ms/scripts/validate_index.py ms/index.html
python3 la/scripts/validate_index.py la/index.html
python3 mo/scripts/validate_index.py mo/index.html
python3 ga/scripts/validate_index.py ga/index.html
python3 va/scripts/validate_index.py va/index.html
python3 wv/scripts/validate_index.py wv/index.html
python3 pa/scripts/validate_index.py pa/index.html
python3 nv/scripts/validate_index.py nv/index.html
python3 az/scripts/validate_index.py az/index.html
python3 nj/scripts/validate_index.py nj/index.html
python3 nh/scripts/validate_index.py nh/index.html
python3 tx/scripts/validate_index.py tx/index.html
python3 fl/scripts/validate_index.py fl/index.html
python3 oh/scripts/validate_index.py oh/index.html
python3 wa/scripts/validate_index.py wa/index.html
python3 ma/scripts/validate_index.py ma/index.html
python3 co/scripts/validate_index.py co/index.html
python3 md/scripts/validate_index.py md/index.html
python3 al/scripts/validate_index.py al/index.html
python3 or/scripts/validate_index.py or/index.html
python3 ct/scripts/validate_index.py ct/index.html
python3 ut/scripts/validate_index.py ut/index.html
python3 ks/scripts/validate_index.py ks/index.html
python3 nm/scripts/validate_index.py nm/index.html
python3 ne/scripts/validate_index.py ne/index.html
python3 id/scripts/validate_index.py id/index.html
python3 hi/scripts/validate_index.py hi/index.html
python3 me/scripts/validate_index.py me/index.html
python3 mt/scripts/validate_index.py mt/index.html
python3 ri/scripts/validate_index.py ri/index.html
python3 sd/scripts/validate_index.py sd/index.html
python3 nd/scripts/validate_index.py nd/index.html
python3 ak/scripts/validate_index.py ak/index.html
python3 vt/scripts/validate_index.py vt/index.html
python3 wy/scripts/validate_index.py wy/index.html
python3 de/scripts/validate_index.py de/index.html

# --- browser gates: ONE server at the repo root, every instance
python3 scripts/build_officeholder_search.py --tree .       # the name search's list, built at deploy and never committed, so built here first
python3 -m http.server 8000 &
BASE_URL=http://localhost:8000/il/ node scripts/smoke_test.mjs
BASE_URL=http://localhost:8000/ca/ node ca/scripts/smoke_test.mjs
BASE_URL=http://localhost:8000/va/ node va/scripts/smoke_test.mjs
BASE_URL=http://localhost:8000/ny/ node ny/scripts/smoke_test.mjs
BASE_URL=http://localhost:8000/wi/ node wi/scripts/smoke_test.mjs
BASE_URL=http://localhost:8000/ia/ node ia/scripts/smoke_test.mjs
BASE_URL=http://localhost:8000/mi/ node mi/scripts/smoke_test.mjs
BASE_URL=http://localhost:8000/mn/ node mn/scripts/smoke_test.mjs
BASE_URL=http://localhost:8000/in/ node in/scripts/smoke_test.mjs
BASE_URL=http://localhost:8000/nc/ node nc/scripts/smoke_test.mjs
BASE_URL=http://localhost:8000/ky/ node ky/scripts/smoke_test.mjs
BASE_URL=http://localhost:8000/ok/ node ok/scripts/smoke_test.mjs
BASE_URL=http://localhost:8000/sc/ node sc/scripts/smoke_test.mjs
BASE_URL=http://localhost:8000/tn/ node tn/scripts/smoke_test.mjs
BASE_URL=http://localhost:8000/ar/ node ar/scripts/smoke_test.mjs
BASE_URL=http://localhost:8000/ms/ node ms/scripts/smoke_test.mjs
BASE_URL=http://localhost:8000/la/ node la/scripts/smoke_test.mjs
BASE_URL=http://localhost:8000/mo/ node mo/scripts/smoke_test.mjs
BASE_URL=http://localhost:8000/ga/ node ga/scripts/smoke_test.mjs
BASE_URL=http://localhost:8000/wv/ node wv/scripts/smoke_test.mjs
BASE_URL=http://localhost:8000/pa/ node pa/scripts/smoke_test.mjs
BASE_URL=http://localhost:8000/nv/ node nv/scripts/smoke_test.mjs
BASE_URL=http://localhost:8000/az/ node az/scripts/smoke_test.mjs
BASE_URL=http://localhost:8000/nj/ node nj/scripts/smoke_test.mjs
BASE_URL=http://localhost:8000/nh/ node nh/scripts/smoke_test.mjs
BASE_URL=http://localhost:8000/tx/ node tx/scripts/smoke_test.mjs
BASE_URL=http://localhost:8000/fl/ node fl/scripts/smoke_test.mjs
BASE_URL=http://localhost:8000/oh/ node oh/scripts/smoke_test.mjs
BASE_URL=http://localhost:8000/wa/ node wa/scripts/smoke_test.mjs
BASE_URL=http://localhost:8000/ma/ node ma/scripts/smoke_test.mjs
BASE_URL=http://localhost:8000/co/ node co/scripts/smoke_test.mjs
BASE_URL=http://localhost:8000/md/ node md/scripts/smoke_test.mjs
BASE_URL=http://localhost:8000/al/ node al/scripts/smoke_test.mjs
BASE_URL=http://localhost:8000/or/ node or/scripts/smoke_test.mjs
BASE_URL=http://localhost:8000/ct/ node ct/scripts/smoke_test.mjs
BASE_URL=http://localhost:8000/ut/ node ut/scripts/smoke_test.mjs
BASE_URL=http://localhost:8000/ks/ node ks/scripts/smoke_test.mjs
BASE_URL=http://localhost:8000/nm/ node nm/scripts/smoke_test.mjs
BASE_URL=http://localhost:8000/ne/ node ne/scripts/smoke_test.mjs
BASE_URL=http://localhost:8000/id/ node id/scripts/smoke_test.mjs
BASE_URL=http://localhost:8000/hi/ node hi/scripts/smoke_test.mjs
BASE_URL=http://localhost:8000/me/ node me/scripts/smoke_test.mjs
BASE_URL=http://localhost:8000/mt/ node mt/scripts/smoke_test.mjs
BASE_URL=http://localhost:8000/ri/ node ri/scripts/smoke_test.mjs
BASE_URL=http://localhost:8000/sd/ node sd/scripts/smoke_test.mjs
BASE_URL=http://localhost:8000/nd/ node nd/scripts/smoke_test.mjs
BASE_URL=http://localhost:8000/ak/ node ak/scripts/smoke_test.mjs
BASE_URL=http://localhost:8000/vt/ node vt/scripts/smoke_test.mjs
BASE_URL=http://localhost:8000/wy/ node wy/scripts/smoke_test.mjs
BASE_URL=http://localhost:8000/de/ node de/scripts/smoke_test.mjs
BASE_URL=http://localhost:8000      node scripts/landing_test.mjs
BASE_URL=http://localhost:8000      node scripts/page_consistency_test.mjs
BASE_URL=http://localhost:8000      node scripts/probe_point_transmission.mjs --check
BASE_URL=http://localhost:8000      node scripts/probe_contrast_pairs.mjs
```

`scripts/landing_test.mjs` defaults to port 8131, so `BASE_URL` is mandatory
for it, and it concatenates `BASE + "/"` without stripping — a trailing slash
fails every bare-visit assertion with `http://localhost:8000//`;
`scripts/page_consistency_test.mjs` and `scripts/probe_contrast_pairs.mjs`
strip one. Do not `pkill -f` the server
by its command line from a shell whose own command line contains it.

`scripts/build_county_pages.py` red comes in four shapes and each names its
own fix. A STALE page means a roster changed and the pages were not
regenerated — run it with no flag. A roster name that "does not appear on the
page it generated" means the template stopped rendering something, not that
the roster is wrong. A workflow that "never runs scripts/build_county_pages.py"
needs the regenerate step beside its `git add`, which is why bot roster PRs
carry it. And `NAMES_NOBODY` records the one county whose roster names nobody;
if it fails as stale, that county's roster has started naming people and the
entry should go so the page generates.

`scripts/page_consistency_test.mjs` red on a `target … is 24px or clear of its
neighbours` line means a control is under WCAG 2.5.8's 24px floor AND close
enough to a neighbour to be mis-tapped; the message gives its size, its parent
and the neighbour's distance. The fix is nearly always the container's spacing
rather than the control (a wrapped link row wants a bigger row gap or
line-height), and a control floating over the map wants `min-height: 24px`. If
one of 2.5.8's own exceptions genuinely covers it, record it in
`TARGET_EXCEPTIONS` naming which exception and why — an entry there fails once
nothing matches it. Red on `carries a skip link` or `carries a <main>` means a
new page shipped without the keyboard entry every other page has.

`scripts/probe_contrast_pairs.mjs` measures every text node on every sitemap
page in both themes and asserts one thing: a pair below its WCAG floor is one
`scripts/validate_contrast.py` already measures and already calls short. Red
here is not "the palette got worse" — it is "a colour pair is painted that the
static table has no row for", which is a real class, since that table is
STATED and a pair with no row reads as covered. The message names the page,
the selector and the two RGB values; write the row in `PAIRS`, run
`python3 scripts/validate_contrast.py` to get its measured ratio, then either
fix the colour or record it in `ACCEPTED_SHORTFALLS`. The join is on painted
colours rather than token names, because that is the only vocabulary both
sides share.

`scripts/probe_point_transmission.mjs` is the one browser gate that is not a
page test: it measures which layers send the reader's selected point to a
server, which neither a regex nor a structural read can see. A registration
factory serves as many layers as it is CALLED, `registerCountyLayer` closes
over its entries, and — the one that cost a wrong published figure — a layer
that merely CARRIES an `.atPoint` hook may never fire it, since the hook is
invoked only inside `queryFeatureAt` and the nearest-point factory calls its
loader directly. So the probe replaces every hook with a recorder and counts
the ones that FIRE, at more than one point because coverage-gated layers are
not queried outside their coverage. Red here
means an app changed what it transmits — re-run it WITHOUT `--check`, then
`python3 scripts/build_privacy_page.py`, and read the diff to
`point-transmission.json` as the privacy claim it is. `build_privacy_page.py`
fails separately, and earlier, when an app's `.atPoint` sites or
`LAYER_AREA_RANK` have moved since the probe last ran; that failure names the
same two commands.

Not in CI, but run before shipping a change that touches a source or a card
link, because the monthly job will otherwise find it for you (both need
`pip install -c scripts/requirements.txt requests`):
`python3 scripts/validate_sources.py` (each instance has its own under
`<tag>/scripts/`) and `python3 scripts/validate_card_links.py`.

## 2. Reading a bot roster PR — four surfaces, and the worst one is quiet

The `update-*.yml` workflows — all but a handful of `.github/workflows/` —
open `bot/*` PRs, so they are the majority of PRs this repo sees, and the
generic "fix and push" posture points the wrong way on them. The cause is
nearly always **a publisher changing what it publishes**, not a defect in the
diff. Where the red is tells you what it is:

- **A red bot PR** is `smoke-test.yml` on the bot branch. `check_roster_retention.py` red = a field stopped being published: read the failure (it names the file, the field and the per-source coverage), look at the publisher's page before touching anything, and either record a legitimate drop in `ACCEPTED_DROPS` with a reason and a date or fix the scraper. A generated-page `--check` red (`build_history_page.py`, `build_county_status.py`) on a bot PR = the WORKFLOW file lacks the regenerate + `git add` step for a file its tiles count; fix `.github/workflows/<job>.yml`, not the branch, or it is red again next week (`update-county-commissioners-roster.yml` regenerates neither, and `build_county_status.py` reads that file's keys).
- **`check_cache_version.py` red** = the change rewrote a file the instance's `sw.js` serves CACHE-FIRST (its `GEOMETRY_URLS` list — `metro-outline.json` above all, which every county join rewrites) without bumping that instance's `CACHE_NAME`. The fix is the bump, in this same change, and any different name will do — it is not an increment. Do NOT satisfy it by moving the file to the network-first list: a returning visitor otherwise keeps the old geometry indefinitely and sees new officeholders drawn against a stale map, which is the failure the gate exists for and which no other gate can see.
- **A red scheduled RUN** in the Actions tab, with no PR at all, is a scraper failing or a builder REFUSING to write — its count guard or floor tripped before the PR step existed. That refusal is the builder working. Diagnose the source; do not lower the floor. `roster-health.yml` is what gives that red an owner.
- **The monthly source issue** is never red: `validate-sources.yml` keeps its job green and opens one tracking issue. A host recorded as `blocked` reported REACHABLE is the deliberate inversion — becoming reachable is the actionable state, and the fix is to reconsider the block, not to silence it.
- **A bot PR with NO checks is worse than a red one** — but ESTABLISH the absence before believing it, because the obvious reader cannot see these checks at all. `pull_request_read`'s `get_status` method reads the commit-status api, and this repo's gates are CHECK RUNS, so it answers `total_count: 0` for every PR here including green ones; it reports no error, so its silence reads as an answer. **`pull_request_read`'s `get_check_runs` method DOES see them, so ask that first** — verified on #1157, where `get_status` said `total_count: 0` and `get_check_runs` returned the smoke run `conclusion: success`. **A zero from it is a TRUE zero**, tested 2026-09-25: PR #5 (merged before this repo had any PR-triggered workflow) answers `total_count: 0`, #40 a day later answers with its smoke run, and a nonexistent PR number returns a 404 rather than a zero — so the reader tells "no checks" from "no such PR", which `get_status` cannot. A bot PR whose trigger was SUPPRESSED rather than absent is the one case still unmeasured, so page `actions_list` to corroborate that and to name the run; note it ignores `workflow_id` as well as `event` and `branch`, so match `head_sha` and read each row's `path`. `actions_list`'s `event` and `branch` arguments are ignored in this build, so a filtered query looks exhaustive and sweeps nothing. **THAT DOES NOT REPRODUCE — it filters correctly** (measured 2026-09-26, kept above because a disproved claim stays under its correction): across two Wisconsin roster workflows, `resource_id` as the workflow filename or as the numeric id returns only that workflow's runs, `page: 3` pages within it rather than mixing, and `workflow_runs_filter: {"event": "schedule"}` returns exactly the scheduled count — `total_count` being the workflow's own, not the repository's. Whether it was ever true is not established. So reach for ONE FILTERED CALL first, and keep the paging for a PR's own run, where you know the `head_sha` and not the workflow. **Page `actions_list` (`perPage` plus `page: 2, 3, …`) and match `head_sha` yourself**: a PR's own run carries `event: "pull_request"` and a `pull_requests: [<number>]` field, runs come newest-first, and an hour-old PR can sit three or four pages in. Only once you have paged past the push that would have started it is the absence real — then the PAT that makes bot PRs run CI has expired, the retention gate never ran, and you check `BOT_PR_TOKEN` first (`CLAUDE.md`, the `BOT_PR_TOKEN` paragraph). Never merge on green-by-absence, and never report the outage without the paging. On 2026-09-25 the manager skipped it, matched a green PR to this symptom and told the operator every roster PR in the fleet might be merging untested; the run had been green for an hour. **Absence of evidence from a reader that cannot see the thing is not evidence of absence.** **A real absence is not automatically the PAT — test the merge first.** Measured on #1150 (2026-09-25): two consecutive pushes produced no run while the pushes either side ran, and both silent heads conflicted with main on a generated file while both that ran merged clean — `git merge-tree --write-tree <head> <main's tip at that minute>` reproduces all four. #1160 hit it again within the hour, on its own paragraph, with `get_check_runs` reporting a true zero. A conflicted PR gives GitHub no merge ref to build a run against, so the PR shows zero checks and looks exactly like an expired PAT; the fix is the conflict, and merging main in made CI fire on its own. A `bot/*` branch cut fresh from its run's SHA rarely conflicts, so on a bot PR check the token first; on a long-lived session branch check the merge first. Where a run genuinely did not fire, `smoke-test.yml` declares `workflow_dispatch` — dispatch it on the branch. That is the legitimate way; an empty commit or a close-and-reopen is not.

## 3. Nevers specific to this repo

- **Never loosen a floor, a count guard, a retention threshold or a population deviation ceiling to get a check green.** Those numbers are the honesty mechanism, not test scaffolding. Raising one is a decision with a named reason and a source that confirms it — `CLAUDE.md`'s Wayne and Clay paragraphs are the two precedents, each for one county on the clerk's own written confirmation, with the measured value recorded rather than smoothed.
- GENERATED regions and ENGINE fences, roster data and `main`, a sandbox `L is not defined`: `CLAUDE.md` carries all three rules; the check that fails on a hand-edited region is telling you the generate step was skipped.

## 4. Judgment

A gate that fails is usually right. Before changing code to satisfy one, state
what the gate is actually asserting and why the current tree violates it — the
most common correct fix in this repo is to run a generator, not to edit an
artifact. **A HAND-BUILT HARNESS THAT FAILS IS USUALLY WRONG**, and
the two are opposite reflexes: a gate has been through review and many runs, a
throwaway verification script has been through neither. Three ad-hoc harnesses
in one session each returned a confident negative about correct code — a wrong
`repo_root`, an Esri-shaped stub where the loader wanted `f=geojson`, and a
GEOID typed from memory. Before believing a harness's no, make it say yes about
a case already known true, and read the two side by side. When regenerating: `build_brand_tokens.py` before `compose_app.py`
(both scripts' docstrings agree; `--check` is order-independent);
`generate_metro_files.py` on either side of those (the two docstrings
disagree on its place and `compose_app.py` says they cannot contend for a
line); `build_coverage_gaps.py` before `build_county_status.py` and
`build_history_page.py`, which read what it writes.
