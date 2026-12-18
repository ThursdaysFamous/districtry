#!/usr/bin/env python3
"""
Emit docs/EAM_STATUS.md — whether each state instance is EXAMINED, ANSWERED
and MAINTAINED, computed from the tree on every run.

WHY THIS EXISTS. "When is a state done?" had no answer, so nothing could be
declared finished and no session could be moved off expansion. The obvious
definition — no gaps left — is worse than useless here and inverts the
incentive: Illinois carries 104 gap records and is the DEEPEST instance in the
fleet, while an instance with two records is more likely under-researched than
complete. A gap record is how an absence is made visible; counting them
punishes looking.

So E.A.M. measures three things the project controls, rather than one thing
county publishers control (ruled by Adam, 2026-09-22):

  EXAMINED    Every county in the state is either served by a roster or named
              by a gap record. Not "we shipped everywhere" — "we looked
              everywhere, and where we could not ship, a record says why."
              The denominator is the whole state, never the coverage ring.

  ANSWERED    Every district these pages draw either names a member, is marked
              vacant by the county, or carries a note saying why no name can
              be shown. HONESTY IS THE BAR, NOT COMPLETENESS: a card that names
              two of three seats and states the third is unlisted passes, which
              is the standard Alexander County already shipped under. Requiring
              a name in every seat would hand the definition to county clerks
              and hold a state open forever on one appointment nobody published.

              AN INSTANCE WHOSE COUNTY DISTRICTS ARE NOT DRAWN YET passes on the
              third branch, through the records that say so, and the report says
              "by record" rather than "all" — publishing "all" over a tier that
              draws nothing is a stronger sentence than the tree supports, and
              the distinction is the same one this report already makes between
              a watched file and a rewritten one.

  MAINTAINED  Every data file THE APP READS is under a stated plan — a
              SCHEDULED job that REWRITES it, a SCHEDULED WATCHER on its
              source, or a WATCH.md row that names it and states WHEN it is
              re-checked. A file under none of those decays silently, because
              every count guard still passes on one nobody is refreshing.
              The watch file is `<tag>/WATCH.md` for five instances and the
              REPO ROOT's for Illinois, which has none of its own and never
              did — see WATCH_FILE.

              THE SURFACE IS THE APP'S, NOT THE PAGES'. The first version
              measured only the roster files the per-county pages read, and
              Wisconsin found the hole that leaves: it flagged a 72-record
              directory of seat counts and MISSED
              county-supervisory-districts.json — 1,590 districts, 4.6 MB, the
              file the whole county-board card is drawn on, and the file the
              directory is derived from (`seats` is `max(SUPERID)` read back
              off it). A bar that fails a restatement and passes its source is
              not measuring what it claims to.

              A WATCH.md ROW COUNTS AND IS NOT A LOOPHOLE, because boundaries
              do not move weekly and a weekly job on them would be a
              guaranteed no-op. What the row must carry is a WHEN — a cadence,
              or a trigger. Wisconsin's supervisory boundaries are filed with
              LTSB on 15 January and 15 July by statute; that is the clock,
              and a row saying so is a plan. A filename sitting in prose is a
              mention, and the difference is the whole reason this clause can
              be allowed.

              AND THAT SENTENCE WAS THE RULE WHILE THE CODE DID NOT ENFORCE IT,
              found by the Minnesota thread on 2026-10-01. Every WATCH.md
              carries several tables and only some are cadence tables; the rest
              lead with a prose SUBJECT — blockers, open questions, deliberate
              omissions. Reading the first cell alone for a cadence word meant
              every long row in those tables counted as a plan for whatever file
              it happened to name, so Minnesota's narrative about another
              state's negative point and its record of a coordinate sweep were
              read as plans for four files neither row is about. Minnesota had
              SIX files with no plan, not five. The table's own first-column
              header decides now, against a declared set of time words
              (`is_schedule_table`), and the fix immediately found its own
              opposite: a BLANK LINE inside Illinois's exposure-class table had
              read as the end of that table, dropping the four real plans in the
              rows after it and taking the one instance that passes all three
              tests down to two. A headerless fragment is a CONTINUATION; prose
              or a heading is what ends a table. Re-scored across all eight live
              instances, no state's mark moves and only Minnesota's count does —
              which is worth saying plainly, because a stricter reading that
              changed nothing anywhere would have been the tell that it was not
              reading anything.

              THE WATCHER CASE IS NOT A LOOPHOLE AND WAS LEARNED THE HARD WAY.
              Mason County's roster is transcribed BY HAND on purpose: its
              source is a scanned PDF whose text layer extracts as noise that
              PARSES rather than failing, so a scraper would not error, it
              would ship confident garbage under real officeholders' names.
              watch-mason-roster-source.yml checks weekly that the county still
              links that exact PDF and that its bytes still hash the same, and
              opens an issue when either moves. That is maintenance — the
              output is a request for a person rather than a diff — and a bar
              that only counted `git add` called it unmaintained and would have
              sent somebody to build the very scraper that workflow's own
              comment warns against.

              A WATCHER IS READ FROM THE WORKFLOW AND NOT FROM THE SCRIPT IT
              RUNS, and that is a BOUNDED UNDERSTATEMENT rather than an
              oversight. Raised by the Kentucky thread, 2026-10-01: its monthly
              source check names its files one level down, inside the script,
              so `watched_by` does not see them and the report credits it with
              nothing. Reading one level in would find them — and would also
              credit every instance's monthly `validate_sources.py`, whose
              manifest names most of the boundary files in the fleet, which
              would turn a REACHABILITY check into a maintenance plan for
              geometry across six states at once. That script proves a source
              still answers and a built file is still present; it does not
              notice a boundary being redrawn, and a floor on a feature count
              cannot either. So nothing is widened here on this module's own
              authority: the understatement is recorded, and whether a monthly
              reachability check counts as a plan for a map is a question for
              the operator rather than a regex.

              Both kinds are reported, and the report SAYS WHICH, because
              watched is a weaker guarantee than rewritten: a watcher tells you
              the source moved, and a person still has to act. The report also
              distinguishes what a file holds. A file naming PEOPLE goes stale
              at the speed officeholders change; a file of structure — seat
              counts and county URLs — decays far more slowly, on
              reapportionment and link rot. The first draft justified this bar
              by officeholder churn alone and then reported a Wisconsin file
              holding no people at all, which is a measure whose stated reason
              does not match its own finding.

WHAT THIS IS FOR. A state that passes all three switches from expansion to
maintenance — its session stops hunting counties and only tends what ships.
That is an operational consequence, so THE MARK MUST BE ABLE TO GO BACKWARD:
a tranche that adds ten counties without records takes E away again, and this
file is regenerated rather than edited so it does. It is deliberately INTERNAL
— docs and CI, never a reader-facing badge — because publishing it would
promise readers something county publishers can revoke on any given week.

EVERYTHING IS DERIVED BUT ONE TABLE. STATE_COUNTIES is the number of counties
each state has, which changes on a constitutional timescale (the same
justification build_county_status.py gives for owning Illinois's 102). It is
stated rather than counted because every derivable source for it is a coverage
list, and a coverage list as the denominator would make E vacuously true: a
state that serves every county it has bothered to list would always score
100%. The stated number is then CHECKED against the tree, so a typo in it
fails rather than flattering the result.

Usage:
    python3 scripts/build_eam_status.py            # write docs/EAM_STATUS.md
    python3 scripts/build_eam_status.py --check    # CI drift gate
    python3 scripts/build_eam_status.py --report   # print, write nothing
"""

import argparse
import ast
import contextlib
import fnmatch
import glob
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(HERE)
WORKFLOW_DIR = os.path.join(REPO_ROOT, ".github", "workflows")
OUT_PATH = os.path.join(REPO_ROOT, "docs", "EAM_STATUS.md")

sys.path.insert(0, HERE)

# ONE READER FOR WHICH INSTANCES ARE LIVE. `validate_instance_registration`
# already holds metros.json, the tree and the deploy's own excludes together on
# every pull request, so reading its two functions means a state reaches this
# report on the commit that publishes it and no table here has to be remembered.
from build_coverage_gaps import (  # noqa: E402  (ONE reader of the gaps block)
    ASK, ASK_OUTCOMES, ASK_SILENCE_DAYS, COVERS, load_gaps)
from validate_instance_registration import (  # noqa: E402  (FLEET_SHARED)
    dark_instances, discovered_instances,
)

# The county universe per state. STATED, then checked against the tree below.
# Counted from a coverage list instead, E would measure nothing: a state serves
# every county it has listed, by construction.
STATE_COUNTIES = {"il": 102, "wi": 72, "ia": 99, "mi": 83, "mn": 87,
                  "ky": 120, "ny": 62, "in": 92,
                  "nc": 100, "ok": 77, "sc": 46, "tn": 95, "ar": 75,
                  "ms": 82, "la": 64,
                  # Missouri's 114 counties. The independent City of St. Louis
                  # belongs to none of them and the Census counts it as a county
                  # of its own; its governing body is a city's, so it is scored
                  # once, under level 6 with the other places of 25,000 or more
                  # (its mayor and aldermen from the city's own pages, in
                  # mo/data/app/mo-city-councils.json), rather than here as well.
                  "mo": 114,
                  # Virginia's 95 counties. Its 38 independent cities belong to
                  # no county and the Census files each as a county equivalent,
                  # so they are in the coverage ring; each is scored once, as
                  # St. Louis is, under level 6 with the other places of 25,000
                  # or more (INDEPENDENT_CITIES below).
                  "va": 95,
                  # West Virginia's 55 counties, added at its go-live.
                  "wv": 55,
                  # Georgia's 159 counties. Its eight consolidated city-county
                  # governments are each one of these counties, so none is
                  # scored again as a city.
                  "ga": 159,
                  # Batch 1 of the state-level launch, added at its go-live
                  # (2026-11-11). Nevada's 17 are its 16 counties and Carson
                  # City, a consolidated municipality the Census files as a
                  # county equivalent and whose Board of Supervisors is its
                  # county government. The Census also files it as a place of
                  # 58,639, so it is owed under level 6 as well.
                  "pa": 67, "nv": 17, "az": 15, "nj": 21, "nh": 10,
                  # Batch 2, added at its go-live (2026-11-11). California
                  # grew in the same batch and is in NO_COUNTY_TIER below.
                  "tx": 254, "fl": 67, "oh": 88, "wa": 39,
                  # Batch 3, added at its go-live (2026-11-12). Massachusetts's
                  # 14 include the eight whose governments it abolished between
                  # 1997 and 2000, because their voters still elect a sheriff and
                  # registers of deeds (gap ma-county-officials covers all 14).
                  # Colorado's 64 include Denver and Broomfield, each a city and a
                  # county in one government, which are also places of 25,000 or
                  # more and owed under level 6 as well. Maryland's 23 counties
                  # leave out Baltimore City, part of no county, which the
                  # Census files as a county equivalent and which is scored once,
                  # under level 6 (INDEPENDENT_CITIES). Kansas's 105 include
                  # Wyandotte and Greeley, each one government with a city.
                  # Connecticut has no county government and is in
                  # NO_COUNTY_TIER below.
                  "ma": 14, "co": 64, "md": 23, "al": 67, "or": 36, "ut": 29,
                  "ks": 105,
                  # Batch 4, added at its go-live (2026-11-12). Hawaii's five
                  # include Kalawao, which the State administers and which
                  # elects no county government. Alaska's 30 are its 19
                  # organized boroughs and the 11 census areas of the
                  # Unorganized Borough, which have no government of their own.
                  # Vermont's 14 counties have no governing board; their voters
                  # elect assistant judges, a sheriff, a state's attorney, a
                  # probate judge and a high bailiff. Rhode Island has no county
                  # government and is in NO_COUNTY_TIER below.
                  "nm": 33, "ne": 93, "id": 44, "hi": 5, "me": 16, "mt": 56,
                  "sd": 66, "nd": 53, "ak": 30, "vt": 14, "wy": 23, "de": 3}

# County equivalents that are cities, scored under level 6 and not here. The
# number is STATED and checked: the coverage ring must hold the state's counties
# plus these, and the county pages' adapter must mark no more records as
# independent cities than this.
INDEPENDENT_CITIES = {"va": 38, "md": 1}

# Instances with no county tier at all. Recorded with a reason rather than
# skipped, because a silently absent row reads as a passing one.
#
# NEW YORK IS SCORED AS A STATEWIDE APP ON ALL FOUR TESTS SINCE 2026-10-01, and
# the reading it replaces is kept here because this file's convention is to put
# a superseded reading under its correction rather than delete it. That reading
# ran: "the instance's subject is New York City; its county frontier is not the
# state's 62, and scoring E against that number would hand the New York thread a
# 62-county obligation on the strength of a bookkeeping change rather than a
# decision." The missing piece was the decision, and it has been taken by the
# thread that bears the obligation: New York asked for all four tests to score
# it statewide, having first MEASURED the tier it was asking to be held to —
# #1328 records what 57 county front pages outside the city publish, and what
# they do not. So E and A now use the state's own 62 and C's separate
# COVERED_COUNTIES entry is no longer a divergence.
#
# CALIFORNIA'S ENTRY USED TO READ "San Francisco — a consolidated city and
# county, so the county tier is the city and there is no frontier", which was
# true while the app answered for San Francisco alone. It grew to the whole
# state on 2026-11-11 (Adam's "Grow" of 2026-11-10), so its frontier is now
# the state's 58 counties, and scoring E and A against them needs a coverage
# ring this report can read (ring_size) and a county-page adapter that names
# San Francisco's board, neither of which California has yet. Until that
# change, E and A are recorded as not scored, with the reason, rather than
# passed on the old reading.
NO_COUNTY_TIER = {
    # Connecticut abolished its county governments in 1960. Its nine planning
    # regions, which the Census Bureau has filed as county equivalents since
    # 2022 and the County layer draws, are councils of governments whose boards
    # are the chief elected officials of their towns: nobody is elected to one,
    # so there is no county governing body to name in any of them. Added at its
    # go-live (2026-11-12).
    "ct": "Connecticut has had no county government since 1960. Its nine "
          "planning regions are councils of governments whose boards are made "
          "up of the chief elected officials of their towns, and nobody is "
          "elected to one, so there is no county governing body to name.",
    # Rhode Island abolished its county governments in 1842; its five counties
    # survive as geography and court districts, and nobody is elected to run
    # one. Added at its go-live (2026-11-12).
    "ri": "Rhode Island has had no county government since 1842. Its five "
          "counties survive as geography and as court districts, and nobody is "
          "elected to govern one, so there is no county governing body to name.",
    # THE SECOND SENTENCE CHANGED ON 2026-11-16, when the County card began
    # naming the supervisors of the 57 counties outside San Francisco from the
    # Secretary of State's California Roster (ca-county-officials.json). It
    # had read "only San Francisco names a county governing body so far". The
    # frontier is still not scored: that waits for the county-page adapter,
    # which is held for Adam's "merge" of California's county pages
    # (build_county_pages.NOT_COUNTY_BOARDS).
    "ca": "California's app grew from San Francisco to the whole state on "
          "2026-11-11 and its 58-county frontier is not scored here yet. The "
          "County card names the board of supervisors in the 57 counties "
          "outside San Francisco, and the Supervisor District card names San "
          "Francisco's.",
}


def fail(msg):
    print("build-eam-status: FAIL — %s" % msg)
    sys.exit(1)


def live_instances():
    """Every instance tag the deploy publishes, in tag order.

    DERIVED, NEVER LISTED, and that is the whole of this change. The first
    version iterated the tuple ("il", "wi", "ia", "mi"), so Minnesota and
    Kentucky — live since 2026-09-30 — were scored by nobody and nothing said
    so: an absent row reads exactly like a row with no findings, which is the
    failure mode this module already records three times over in its own
    docstrings. New York and San Francisco fared worse than absent; they got a
    one-line note and no Maintained reading at all, on the two instances whose
    files are the least watched in the fleet.

    So the fleet is read rather than restated, and a go-live PR joins its state
    to this report with nothing here to edit. `check_county_universe()` is the
    other half: a newly published state with no entry in STATE_COUNTIES and no
    entry in NO_COUNTY_TIER FAILS, naming the tag and both ways to clear it,
    because the alternative is a state that silently scores nothing.
    """
    live = sorted(discovered_instances() - dark_instances())
    if len(live) < 2:
        fail("found %d live instance(s) (%s). The fleet reader has broken, and "
             "a short list reads as a fleet with nothing to report."
             % (len(live), ", ".join(live) or "none"))
    return live


def check_county_universe(live):
    """Every live instance states its county universe or why it has none."""
    unstated = [t for t in live
                if t not in STATE_COUNTIES and t not in NO_COUNTY_TIER]
    if unstated:
        fail("%s now published and this report cannot score Examined for "
             "%s: add the state's county count to STATE_COUNTIES, or record in "
             "NO_COUNTY_TIER why a county frontier is not this instance's "
             "subject. Either is one line; neither can be guessed from the tree, "
             "because every derivable source for the number is a coverage list "
             "and a coverage list as the denominator makes Examined vacuous."
             % (", ".join(unstated), "it" if len(unstated) == 1 else "them"))
    stale = [t for t in sorted(set(STATE_COUNTIES) | set(NO_COUNTY_TIER))
             if t not in live]
    if stale:
        fail("%s is named in STATE_COUNTIES or NO_COUNTY_TIER and is not a live "
             "instance. Drop the entry, or publish the instance."
             % ", ".join(stale))


def outline_path(tag):
    if tag == "il":
        return os.path.join(REPO_ROOT, "scripts", "build_metro_outline.py")
    return os.path.join(REPO_ROOT, tag, "scripts", "build_metro_outline.py")


def paren_literal(path, name):
    """The parenthesised literal assigned to `name`, or None.

    Read by balancing parentheses rather than by regex: METRO_COUNTY_FIPS runs
    to dozens of lines with comments between the entries, and a line-anchored
    pattern stops at the first one.
    """
    if not os.path.exists(path):
        return None
    src = open(path, encoding="utf-8").read()
    m = re.search(r"^%s\s*=\s*\(" % re.escape(name), src, re.M)
    if not m:
        return None
    start = m.end() - 1
    depth = 0
    for i in range(start, len(src)):
        if src[i] == "(":
            depth += 1
        elif src[i] == ")":
            depth -= 1
            if depth == 0:
                try:
                    # literal_eval, never eval: this reads another script's
                    # source, and `eval` made `validate_python_hygiene.py`
                    # skip its whole-file name check — on the one file in
                    # this repo that has been wrong five times.
                    return ast.literal_eval(src[start:i + 1])
                except (ValueError, SyntaxError):
                    return None
    return None


def ring_size(tag):
    got = paren_literal(outline_path(tag), "METRO_COUNTY_FIPS")
    return len(got) if got else None


def load_rosters():
    """{tag: {county name: record}} plus {tag: [roster paths read]}.

    Uses build_county_pages' own adapters rather than re-reading the roster
    files, because those adapters are where the shapes are already settled —
    Illinois keys districts to a members list with a per-county extra beside
    it, Wisconsin keys by seat, Iowa joins a chair onto a supervisor, Michigan
    carries a contradicted seat. A second reader of that question is exactly
    the defect this repository keeps rediscovering.
    """
    import build_county_pages as B
    counties, paths = {}, {}
    quiet = io.StringIO()
    with contextlib.redirect_stdout(quiet):
        # HELD_INSTANCES are read here and rendered nowhere: an instance whose
        # county-page adapter is settled while its pages wait for go-live
        # (South Carolina was the first, until its go-live). Without them its
        # county tier read as naming nobody, which is what a state with no
        # adapter looks like.
        for inst in B.INSTANCES + B.HELD_INSTANCES:
            tag = inst["tag"]
            merged, read = {}, []
            for adapter in inst["adapters"]:
                out, _problems, _nameless, used, _note = getattr(B, adapter)(inst)
                merged.update(out)
                read.extend(used)
            # A STATE CAN HOLD MORE THAN ONE ENTRY (New York's legislatures
            # and boards of supervisors, Indiana's commissioners and the
            # Indianapolis City-County Council), so each entry ADDS to its
            # tag. Assigning here let the second entry replace the first, and
            # New York's Tompkins County read as naming nobody.
            # AN INDEPENDENT CITY IS NOT A COUNTY HERE. Virginia's county
            # pages hold its 38 cities beside its 95 counties, because a reader
            # in Richmond has no county above the council; scored as counties
            # they would push Examined past 95 of 95. The city tier reads them
            # from the city roster (CITY_ROSTERS), so they are dropped here.
            cities = [n for n, r in merged.items() if r.get("independent_city")]
            if len(cities) > INDEPENDENT_CITIES.get(tag, 0):
                fail("%s: the county pages mark %d record(s) as independent "
                     "cities and INDEPENDENT_CITIES allows %d"
                     % (tag, len(cities), INDEPENDENT_CITIES.get(tag, 0)))
            for n in cities:
                del merged[n]
            counties.setdefault(tag, {}).update(merged)
            paths.setdefault(tag, []).extend(read)
    return counties, paths, B


# A record naming a PERSON carries one of these beside its name. The list is
# what the fleet's own rosters publish; it is deliberately short, because the
# question is only "does this file name people", never "who".
#
# `termEnds` JOINED 2026-10-16 with Kentucky's conservation boards, whose
# sheets give a supervisor's name and the year the term ends and nothing else,
# so 843 named supervisors read as a file naming nobody. Measured on the tree
# that day it moved one other count, nc-county-commissioners.json from 583 to
# 584, a winner whose record carries a term end and no party.
PERSON_FIELDS = ("email", "phone", "party", "role", "title", "term",
                 "termEnds", "profileUrl", "vacant")

# A RECORD CAN NAME A PERSON WITHOUT A FIELD CALLED `name`, and reading only
# that one key published a false claim about the whole fleet. Found by the
# Wisconsin thread, 2026-10-01: its 72 town-clerk directories name a clerk for
# all 1,847 Wisconsin municipalities and a deputy for 639 of them, under the keys
# `clerk` and `deputyClerk`, so every one of those files was reported as
# reference data and the benchmark's headline — that not one unplanned file names
# a person — was wrong. Iowa's county-board chairs are the same shape under
# `chair`.
#
# THE ROLE KEY IS ITS OWN EVIDENCE, which is why these do not need the
# PERSON_FIELDS corroboration that `name` does. `name` is ambiguous — a
# polygon's label, a library building, an education agency — and this module has
# already published 12,654 imaginary people by trusting it alone. `clerk` is not
# ambiguous: an organisation has a telephone and does not have a chair.
#
# STATED, AND THE STATEMENT IS GATED. Each key below is measured on a named file
# in this tree, and `check_undeclared_name_keys()` sweeps every `data/app` record
# for a role-shaped key holding a string and FAILS on one that is not declared
# here — so the next state to ship `auditor` or `treasurer` is told to declare
# it rather than being read as reference data. A key ending in `Url` is excluded
# there by its value, not by its name: `membersUrl` and `clerkUrl` are the two
# in the tree today and both hold a link.
ROLE_NAME_KEYS = (
    # key, the file it is measured on, what it holds
    ("clerk", "wi/data/app/town-clerks-001.json", "the municipal clerk"),
    ("deputyClerk", "wi/data/app/town-clerks-001.json", "the deputy clerk"),
    ("chair", "ia/data/app/ia-county-board-chairs.json",
     "the county board chair — this file carries no email, phone or term, so "
     "the PERSON_FIELDS test alone reads 43 named chairs as reference data"),
    ("president", "il/data/app/school-board-members.json",
     "the Chicago Board of Education's president, found by the sweep below on "
     "its first run"),
)
NAME_KEYS = ("name",) + tuple(k for k, _, _ in ROLE_NAME_KEYS)


def _records(obj, depth=0):
    """Every dict inside a roster, at any nesting the fleet actually uses."""
    if depth > 6:
        return
    if isinstance(obj, dict):
        yield obj
        for v in obj.values():
            for x in _records(v, depth + 1):
                yield x
    elif isinstance(obj, list):
        for v in obj:
            for x in _records(v, depth + 1):
                yield x


def names_in(rec):
    """How many people this record names.

    COUNTED, NOT A BOOLEAN, because a Wisconsin clerk record names two: a clerk
    and a deputy. Returning 1 per record would report 1,847 people where the
    files hold 2,486, and the figure is what decides whether a report line reads
    "no officeholder is going stale here".
    """
    n = 0
    if (rec.get("name") or "").strip() if isinstance(rec.get("name"), str) \
            else False:
        if any(f in rec for f in PERSON_FIELDS):
            n += 1
    elif "name" in rec and any(f in rec for f in PERSON_FIELDS):
        # A name that is present and not a plain string — the fleet's nested
        # shapes put a list under it — still counts the record once.
        n += 1
    for key, _file, _what in ROLE_NAME_KEYS:
        v = rec.get(key)
        if isinstance(v, str) and is_name_shaped(v):
            n += 1
    return n


def is_name_shaped(value):
    """True when this string is shaped like a person's name.

    ONE READER, used by `names_in` to count people and by
    `check_undeclared_name_keys` to decide what it is looking at. Two tests of
    one question is where this repository's recurring defect starts, and here it
    would mean the gate demanding a key be declared for a value the counter then
    refuses to count.
    """
    value = (value or "").strip()
    return bool(value and not URLISH.search(value)
                and NAME_SHAPED.match(value)
                and 2 <= len(value.split()) <= 6)


def shape_of(path):
    """(kind, n) for a data file: geometry, roster or structure.

    CORRECTED 2026-09-22, and the defect is worth keeping in view because this
    module's report is what four sessions read. This counted `"name"` in the
    raw bytes and called the answer PEOPLE. A GeoJSON feature's
    `properties.name` is a polygon's label, so `mi-precincts.json` was
    published as naming 3,895 people and `adams-county-outline.json` as naming
    1, each with the sentence "they go stale at the speed that board turns
    over" attached to a boundary that moves once a decade. Measured on the
    shipped tree the day it was fixed: 171 report lines claimed a person
    count, 12,654 people in total, and EVERY ONE was wrong — 169 GeoJSON
    FeatureCollections plus two polling-place files whose names are buildings.
    An OVERSTATEMENT misroutes work exactly as an understatement does: it
    sends a session to build a weekly job for a file that needs none.

    The three shapes are read off the file instead:

      geometry   a FeatureCollection. Names nobody; rots on reapportionment.
      roster     a record carrying a name and one of PERSON_FIELDS.
      structure  neither — seat counts, addresses, links.

    That a FeatureCollection never names a person is MEASURED, not assumed:
    CLAUDE.md records seven Illinois counties whose members ride the same GIS
    feature as the boundary, so the case is real. It does not reach
    `data/app` today, and `check_geometry_names_nobody()` re-measures that on
    every run rather than trusting this sentence.
    """
    rel = os.path.relpath(path, REPO_ROOT)
    if os.path.isdir(path):
        kind = PREFIX_KIND.get(rel.replace(os.sep, "/") + "/")
        if not kind:
            fail("%s is a directory on the surface with no PREFIX_CLASSES "
                 "entry, so its kind would be guessed." % rel)
        return (kind, len(glob.glob(os.path.join(path, "*.json"))))
    try:
        with open(path, encoding="utf-8") as fh:
            doc = json.load(fh)
    except (OSError, ValueError):
        return ("structure", 0)
    if isinstance(doc, dict) and doc.get("type") == "FeatureCollection":
        return ("geometry", len(doc.get("features") or []))
    people = sum(names_in(rec) for rec in _records(doc))
    return ("roster", people) if people else ("structure", 0)


# The gate below asks a DIFFERENT question from `shape_of` and therefore uses a
# different test, which is deliberate rather than the duplication this repo
# usually warns about. `shape_of` asks "does this file name people", where a
# `name` beside an `email` or a `phone` is a roster: measured on the shipped
# tree, narrowing PERSON_FIELDS to the two lists below would reclassify 14 real
# rosters as structure — Wisconsin's 134 alderpersons, Illinois's 101 county
# clerks, six county boards. The gate asks "is a BOUNDARY FEATURE naming a
# person", where those two fields prove nothing, because an organisation has a
# telephone: `ia-aeas.json` (nine education agencies) and `library-sites.json`
# (482 library buildings) both carry name + phone and name nobody. Both were
# flagged by the broad list on the gate's own first run.
PERSON_ONLY_FIELDS = ("party", "term", "vacant", "role", "profileUrl")

# Matched as whole keys, never as substrings: `FirePD` contains "rep" and
# `supervisorial_district` contains "supervisor", and a substring test reported
# both as officeholders.
ROLE_KEYS = frozenset("""member official chair chairman supervisor
commissioner alderman alderperson trustee president mayor clerk judge
incumbent officeholder representative rep""".split())


# Each case is (path, expected kind, why this file settles it). The files are
# named because a shape is only real in a file — and each is re-read from the
# tree, so a case naming a file that has LEFT the tree fails rather than
# quietly stopping being checked, the property `ACCEPTED_DROPS` had to be
# given after the fact.
# (value, is it a person's name, why). Every string here is one the sweep met in
# the tree, or the shape it had to be taught to refuse.
NAME_SHAPE_CASES = (
    ("Terri L Horacek", True, "a Wisconsin town clerk"),
    ("Sean B. Harden", True, "the Chicago school board's president — a period"),
    ("Miranda Christensen", True, "two words is the floor"),
    ("Mary-Kate O'Brien", True, "a hyphen and an apostrophe"),
    ("(217) 277-2150", False, "`clerkPhone` — digits"),
    ("PLAN 3", False, "`supervisorPlan` — a plan code"),
    ("TRANSITIONING", False,
     "`supervisorPlan` again, and THE case that forced the two-word floor: one "
     "all-letter word passes every other test here"),
    ("the county directory lists 4, and Iowa Code 331.201 allows only 3 or 5",
     False, "`supervisorsWithheld` — a sentence"),
    ("https://adamscounty.iowa.gov/supervisors/", False, "a link"),
    ("townofadamswi.gov", False, "a bare hostname, which has no scheme to catch"),
    ("", False, "empty"),
)


def check_name_shapes():
    bad = 0
    for value, want, why in NAME_SHAPE_CASES:
        got = is_name_shaped(value)
        if got != want:
            bad += 1
            print("  NAME  %-56r want=%s got=%s  (%s)"
                  % (value[:56], want, got, why))
    print("  NAME  %d value case(s), %d names / %d refused"
          % (len(NAME_SHAPE_CASES), sum(1 for c in NAME_SHAPE_CASES if c[1]),
             sum(1 for c in NAME_SHAPE_CASES if not c[1])))
    return bad


SHAPE_CASES = (
    ("il/data/app/adams-county-outline.json", "geometry",
     "one polygon whose only property is its own label — the exact file the "
     "old reader published as naming 1 person"),
    ("mi/data/app/mi-precincts.json", "geometry",
     "3,895 polygons; the old reader published 3,895 people"),
    ("wi/data/app/library-sites.json", "geometry",
     "482 library buildings carrying name + phone: an organisation's "
     "telephone is not a person"),
    ("ia/data/app/ia-aeas.json", "geometry",
     "nine education agencies, likewise name + phone"),
    ("wi/data/app/madison-polling-places.json", "structure",
     "137 buildings with a name and an address and no person"),
    ("il/data/app/boone-fire-districts.json", "geometry",
     "six polygons whose only property is a district number — the old "
     "reader called this 'structure (seat counts, county links)', which it "
     "carries neither of"),
    ("il/data/app/il-county-commissioners.json", "roster",
     "a real roster: people under counties"),
    ("il/data/app/congress-roster.json", "roster",
     "a real roster keyed by district"),
    ("wi/data/app/county-board-members.json", "roster",
     "783 supervisors, the fleet's largest roster keyed by seat"),
    ("il/data/app/il-county-clerks.json", "roster",
     "101 clerks carrying name + email only, which is why PERSON_FIELDS "
     "cannot be narrowed to the person-only list the gate uses"),
    ("wi/data/app/town-clerks-001.json", "roster",
     "a clerk and often a deputy per municipality under `clerk` and "
     "`deputyClerk` and no `name` key at all — 72 of these files were reported "
     "as reference data, which is what made the benchmark's headline wrong"),
    ("ia/data/app/ia-county-board-chairs.json", "roster",
     "43 chairs under `chair`, with no email, phone or term beside them, so "
     "the role key has to be its own evidence"),
    ("ia/data/app/ia-county-officers.json", "roster",
     "`supervisorPlan` holds PLAN 1 and TRANSITIONING in the same file as real "
     "officers: the record is a roster and the plan is not a person"),
)


# (E, A, M, letters, done, why). A test that does not APPLY is None and must
# never render like one that FAILED: `..M` for San Francisco reads as an instance
# failing two bars when it is answering the only one it has, and `is_done` has to
# treat the dash as satisfied or no city instance could ever be done.
MARK_CASES = (
    (True, True, True, True, "EAMC", True, "every bar met"),
    (True, True, False, True, "EA\u00b7C", False, "M outstanding"),
    (False, True, True, True, "\u00b7AMC", False,
     "a tranche landed without records"),
    (True, True, True, False, "EAM\u00b7", False,
     "every state today: the fourth test is the one nothing passes yet"),
    (None, None, True, False, "--M\u00b7", False,
     "a city instance: E and A are the wrong question, and C is still a bar"),
    (None, None, True, True, "--MC", True,
     "a city instance with every test it is asked met"),
    (None, None, False, False, "--\u00b7\u00b7", False, "nothing met"),
    (None, True, True, True, "-AMC", True, "mixed, for completeness"),
)


def check_marks():
    bad = 0
    for E_, A_, M_, C_, want, want_done, why in MARK_CASES:
        row = {"E": E_, "A": A_, "M": M_, "C": C_}
        got, got_done = letters(row), is_done(row)
        if got != want or got_done != want_done:
            bad += 1
            print("  MARK  E=%-5s A=%-5s M=%-5s C=%-5s want=%s/%s got=%s/%s  (%s)"
                  % (E_, A_, M_, C_, want, want_done, got, got_done, why))
    print("  MARK  %d mark case(s), %d done / %d not"
          % (len(MARK_CASES), sum(1 for c in MARK_CASES if c[5]),
             sum(1 for c in MARK_CASES if not c[5])))
    return bad


def check_live_fleet():
    """The fleet reader answers the published instances and nothing else.

    Held against the tree rather than a list, so this case cannot be the thing
    it is checking. What it CAN catch is the two failures that made this change
    necessary: a dark folder scored as though it served readers, and a published
    instance missing from the report with nothing saying so.
    """
    bad = 0
    live, dark = set(live_instances()), dark_instances()
    overlap = sorted(live & dark)
    if overlap:
        bad += 1
        print("  FLEET %s is both published and blanket-excluded from the "
              "deploy" % ", ".join(overlap))
    for tag in sorted(live):
        if not os.path.exists(os.path.join(REPO_ROOT, tag, "sw.js")):
            bad += 1
            print("  FLEET %s is published and ships no sw.js, so its "
                  "Maintained surface would read as empty" % tag)
    unscored = sorted(live - set(STATE_COUNTIES) - set(NO_COUNTY_TIER))
    if unscored:
        bad += 1
        print("  FLEET %s is published and this report scores no Examined for "
              "it" % ", ".join(unscored))
    print("  FLEET %d published instance(s): %s; %d dark: %s"
          % (len(live), ", ".join(sorted(live)), len(dark),
             ", ".join(sorted(dark)) or "none"))
    return bad


# (tag, filename, is it planned, why this case is here). Both halves of the
# table-header rule, held to the two real files that forced it. A check on only
# the refusals would pass a reader that credits nothing, and a check on only the
# credits would pass the lenient reader this replaced.
WATCH_TABLE_CASES = (
    ("mn", "fleet-outlines.json", False,
     "named in passing by a blockers row about ANOTHER state's negative point. "
     "That table leads with a prose subject, not a cadence"),
    ("mn", "metros.json", False, "named by a row recording a coordinate sweep"),
    ("il", "metro-outline.json", True,
     "a real plan, in a row that sits after a BLANK LINE inside its own "
     "exposure-class table — the continuation case"),
    ("il", "coverage-gaps.json", True, "the last row of that same continuation"),
    ("il", "early-voting-sites.json", True,
     "a plan in an ordinary `Cadence | What` table, so it holds whichever way "
     "the continuation rule goes"),
)


def check_watch_tables():
    """Hold the table-header rule to real rows in real WATCH.md files."""
    bad = 0
    for tag, name, want, why in WATCH_TABLE_CASES:
        got = name in watch_rows(tag)[0]
        if got != want:
            bad += 1
            print("  WATCH %-4s %-32s want=%s got=%s  (%s)"
                  % (tag, name, want, got, why))
    print("  WATCH %d watch-row case(s), %d planned / %d not"
          % (len(WATCH_TABLE_CASES),
             sum(1 for _, _, w, _ in WATCH_TABLE_CASES if w),
             sum(1 for _, _, w, _ in WATCH_TABLE_CASES if not w)))
    return bad


# (workflow text, path, is it staged, why this case is here). Each shape a
# `git add` takes in the tree, and the two ways a reader of it goes wrong: a
# path on a continued line read as unstaged, and a glob or a folder read as
# staging something it does not.
STAGED_CASES = (
    ("git add il/data/app/a.json", "il/data/app/a.json", True, "a file, named"),
    ("git add il/data/source", "il/data/source/b.json", True,
     "a folder stages what is under it"),
    ("git add il/data/source", "il/data/sourced.json", False,
     "a folder is not a prefix of another name"),
    ("git add -A x.json \\\n  '*/data/app/zip-index.json' y.json",
     "wi/data/app/zip-index.json", True,
     "a glob on a continued line: the census tile job's ZIP code indexes"),
    ("git add -A x.json \\\n  '*/data/app/zip-index.json' y.json",
     "wi/data/app/zip-search.json", False, "a glob matches its own files only"),
    ("git add -A x.json\n  '*/data/app/zip-index.json'", "wi/data/app/zip-index.json",
     False, "a line after one that does not continue is not part of the command"),
)


def check_staged_reader():
    """Hold the `git add` reader to fixtures, then to the census tile job."""
    bad = 0
    for text, rel, want, why in STAGED_CASES:
        got = bool(refreshed_by(rel, [(t, "w") for t in staged_tokens(text)]))
        if got != want:
            bad += 1
            print("  STAGE %-30s want=%s got=%s  (%s)" % (rel, want, got, why))
    tiger = ".github/workflows/update-tiger-tiles.yml"
    if tiger not in refreshed_by("il/data/app/zip-index.json", staged_paths()):
        bad += 1
        print("  STAGE %s no longer stages il/data/app/zip-index.json, which "
              "scripts/build_zip_index.mjs rebuilds from that job's archives"
              % tiger)
    print("  STAGE %d staged-path case(s), %d staged / %d not, and the census "
          "tile job's ZIP code indexes"
          % (len(STAGED_CASES), sum(1 for c in STAGED_CASES if c[2]),
             sum(1 for c in STAGED_CASES if not c[2])))
    return bad


def selftest():
    """Hold `shape_of` to files whose shape is settled.

    This module's own record says it was corrected four times on the day it
    was built and had no self-test that would have caught any of them. The
    fifth correction was the classifier, so the classifier gets one.
    """
    bad = check_marks() + check_live_fleet() + check_name_shapes()
    bad += check_watch_tables() + check_named_unit() + check_ask_credit()
    bad += check_ward_cases() + check_staged_reader()
    for head, want, why in HEADER_CASES:
        got = is_schedule_table([head])
        if got != want:
            bad += 1
            print("  HEAD  %-20s want=%s got=%s  (%s)" % (head, want, got, why))
    print("  HEAD  %d table-header case(s), %d schedules / %d not"
          % (len(HEADER_CASES), sum(1 for _, w, _ in HEADER_CASES if w),
             sum(1 for _, w, _ in HEADER_CASES if not w)))
    for cell, want, why in WHEN_CASES:
        got = states_a_when(cell)
        if got != want:
            bad += 1
            print("  WHEN  %-58s want=%s got=%s  (%s)"
                  % (cell[:58], want, got, why))
    print("  WHEN  %d cadence-cell case(s), %d accepted / %d refused"
          % (len(WHEN_CASES), sum(1 for _, w, _ in WHEN_CASES if w),
             sum(1 for _, w, _ in WHEN_CASES if not w)))
    for rel, want, why in SHAPE_CASES:
        path = os.path.join(REPO_ROOT, rel)
        if not os.path.exists(path):
            print("  ORPHAN %s — the case has left the tree; name another "
                  "file of the same shape" % rel)
            bad += 1
            continue
        got, n = shape_of(path)
        mark = "ok" if got == want else "WRONG"
        if got != want:
            bad += 1
        print("  %-5s %-52s %-9s n=%-5d %s"
              % (mark, rel, got, n, why if got == want
                 else "expected %s" % want))
    if bad:
        fail("%d case(s) failed" % bad)
    print("build-eam-status: selftest OK — %d shape case(s), %d cadence cell(s), "
          "%d table header(s), %d watch row(s), %d mark case(s), "
          "%d name-value case(s), %d unit-roster case(s), "
          "%d ask-credit case(s)"
          % (len(SHAPE_CASES), len(WHEN_CASES), len(HEADER_CASES),
             len(WATCH_TABLE_CASES), len(MARK_CASES), len(NAME_SHAPE_CASES),
             len(NAMED_UNIT_CASES), len(ASK_CREDIT_CASES)))


def check_geometry_names_nobody():
    """FAIL if a shipped FeatureCollection starts naming people.

    `shape_of` calls every FeatureCollection nameless. That is true of the
    tree today and is not true by construction — CLAUDE.md records seven
    Illinois counties whose members ride the same GIS feature as the
    boundary, so a roster arriving inside a FeatureCollection is a shape this
    fleet already produces. It does not reach `data/app` today; if one did,
    the report would go on calling a roster a boundary and nothing would say
    so. Measured on the shipped tree: zero features flagged.
    """
    stems = {r.rstrip("s") for r in ROLE_KEYS}
    bad = []
    for inst in sorted(glob.glob(os.path.join(REPO_ROOT, "*", "data", "app"))):
        for path in sorted(glob.glob(os.path.join(inst, "*.json"))):
            try:
                with open(path, encoding="utf-8") as fh:
                    doc = json.load(fh)
            except (OSError, ValueError):
                continue
            if not (isinstance(doc, dict)
                    and doc.get("type") == "FeatureCollection"):
                continue
            for feat in doc.get("features") or []:
                props = feat.get("properties") or {}
                why = []
                if "name" in props:
                    why += [f for f in PERSON_ONLY_FIELDS if f in props]
                why += [k for k in props
                        if k.strip().lower().rstrip("s_0123456789") in stems]
                if why:
                    bad.append("%s (%s)" % (os.path.relpath(path, REPO_ROOT),
                                            ", ".join(sorted(set(why)))))
                    break
    if bad:
        fail("a shipped FeatureCollection names people, so shape_of would "
             "report it as a boundary: %s. Teach shape_of to read it, or "
             "move the roster into its own file." % "; ".join(sorted(set(bad))))


# Matched on a key's own words, so `membersUrl` and `clerkUrl` are reached and
# then excluded BY THEIR VALUE: both hold a link, and a URL is not a name.
ROLE_WORD = re.compile(r"[a-z]+")
# WHAT A PERSON'S NAME LOOKS LIKE, measured on what the sweep below turned up
# rather than imagined. A role-shaped key is not enough on its own: the tree
# carries `clerkPhone` holding "(217) 277-2150", `supervisorPlan` holding
# "PLAN 3" and `supervisorsWithheld` holding a sentence of explanation, and all
# three would be counted as officeholders by the key alone. So the VALUE has to
# be name-shaped — letters and the punctuation names carry, no digits, at most
# six words, AND AT LEAST TWO — which keeps the three out and lets "Terri L
# Horacek" and "Sean B. Harden" through. A URL is excluded first, for
# `membersUrl` and `clerkUrl`.
#
# TWO WORDS IS WHAT SEPARATES A NAME FROM A STATUS, and the value that forced it
# is `supervisorPlan`'s "TRANSITIONING" — one all-letter word, which every other
# test here accepts. Every officeholder in every roster this fleet ships carries
# a forename and a surname, so the floor costs nothing today. THE COST IT WOULD
# HAVE is a mononym: a one-word name would be read as a status and counted as
# nobody, and the sweep below would not flag it either, because it applies the
# same test. Stated rather than left to be discovered.
URLISH = re.compile(r"(?i)^(https?:|//|www\.)|\.(gov|com|org|net|us|edu)\b")
NAME_SHAPED = re.compile(r"^[A-Za-z][A-Za-z .'\u2019-]{1,58}$")


def role_shaped_keys(rec):
    """Keys in this record whose own words name an office and whose value is a
    person-shaped string."""
    stems = {r.rstrip("s") for r in ROLE_KEYS}
    out = []
    for key, value in rec.items():
        if not isinstance(value, str) or not value.strip():
            continue
        value = value.strip()
        if not is_name_shaped(value):
            continue
        words = ROLE_WORD.findall(re.sub(r"(?<!^)(?=[A-Z])", "_", key).lower())
        if any(w.rstrip("s") in stems for w in words):
            out.append(key)
    return out


def check_undeclared_name_keys():
    """FAIL when a shipped record names a person under a key nobody declared.

    `names_in` reads a STATED list of keys, and a stated list goes stale: the
    whole reason this gate exists is that `name` alone was stated and 2,486
    Wisconsin clerks and deputies went uncounted for as long as the report
    existed, which made its headline finding — that no unplanned file names a
    person — false. The next state to publish `auditor` or `treasurer` would do
    the same silently, so the tree is swept for the shape rather than trusted to
    match the list.
    """
    declared = set(NAME_KEYS)
    found = {}
    for inst in sorted(glob.glob(os.path.join(REPO_ROOT, "*", "data", "app"))):
        for path in sorted(glob.glob(os.path.join(inst, "*.json"))):
            try:
                with open(path, encoding="utf-8") as fh:
                    doc = json.load(fh)
            except (OSError, ValueError):
                continue
            for rec in _records(doc):
                for key in role_shaped_keys(rec):
                    if key not in declared:
                        found.setdefault(key, set()).add(
                            os.path.relpath(path, REPO_ROOT))
    if found:
        fail("a shipped record names somebody under a key this report does not "
             "read, so the file would be reported as reference data: %s. Add "
             "the key to ROLE_NAME_KEYS with the file it is measured on, or "
             "rename the field."
             % "; ".join("`%s` (%s%s)"
                         % (k, sorted(v)[0],
                            "" if len(v) == 1 else " and %d more" % (len(v) - 1))
                         for k, v in sorted(found.items())))


def gap_counties(tag):
    """(county slugs named one by one, ids of records covering the whole state).

    TWO ANSWERS BECAUSE THE FILE MAKES TWO DIFFERENT CLAIMS. A `counties` tag is
    a promise the Data gaps panel can locate that county, which is why
    build_coverage_gaps.py refuses one with no shipped outline. `everyCounty`
    says the record accounts for every county in the state, which is what
    EXAMINED is actually asking, and costs no outlines because it locates
    nothing.

    Read through the tags alone, Minnesota scored 0 of 87 counties examined and
    Kentucky 0 of 120, while each publishes a record reading "all 87 counties" /
    "all 120 counties" with a measured reason. That answer is false, and it
    points the wrong way: it would send a state to ship 87 county outlines to
    move a bookkeeping number, when the outlines exist for a reader's panel that
    would have nothing to show there.

    Both are returned and both are reported, so a statewide declaration cannot
    stand in for county-by-county work without the difference being printed.
    """
    path = os.path.join(REPO_ROOT, tag, "data", "app", "coverage-gaps.json")
    if not os.path.exists(path):
        return set(), []
    blob = json.load(open(path, encoding="utf-8"))
    records = blob.values() if isinstance(blob, dict) else blob
    out, statewide = set(), []
    for rec in records:
        for slug in rec.get("counties") or []:
            out.add(slug)
        if rec.get("everyCounty"):
            statewide.append(rec.get("id") or "<unnamed record>")
    return out, sorted(statewide)


def staged_paths():
    """[(repo-relative path staged, workflow file)] for every scheduled job.

    A workflow counts only if it is BOTH scheduled and stages something. A
    manually-dispatched job is a tool, not maintenance, and a watcher that
    commits nothing is not refreshing anything — both would make M pass on a
    roster no cron ever touches.

    THE STAGED TOKEN IS OFTEN A DIRECTORY, which the first draft of this
    function got wrong and which is why `git add il/data/source` has to be read
    as covering every roster beneath it. Matching whole file paths only, this
    reported seven Illinois GIS rosters as having no job while
    update-il-gis-board-rosters.yml refreshes all seven every Thursday —
    a clean, confident, false answer.
    """
    out = []
    for path in sorted(glob.glob(os.path.join(WORKFLOW_DIR, "*.yml"))):
        text = open(path, encoding="utf-8").read()
        if "schedule:" not in text or "git add " not in text:
            continue
        rel = os.path.relpath(path, REPO_ROOT)
        out += [(token, rel) for token in staged_tokens(text)]
    return out


def staged_tokens(text):
    """The paths one workflow's `git add` commands name.

    A `git add` CONTINUED WITH A BACKSLASH names paths on the lines after it
    too, and a token can be a PATHSPEC GLOB (`'*/data/app/zip-index.json'`).
    Both are how the two tile mirrors stage their files, and until 2026-10-21
    this read the first line of a command alone and matched its tokens
    letter for letter, which nothing it scored depended on until the census
    tile job began rebuilding each app's ZIP code index: every one of those
    files then read as under no job at all, while that job rewrote them.
    """
    out = []
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if "git add " not in line:
            continue
        words = line.split()[2:]
        j = i
        while lines[j].rstrip().endswith("\\") and j + 1 < len(lines):
            j += 1
            words += lines[j].split()
        for token in words:
            token = token.strip("\"'")
            if token.startswith("-") or "/" not in token:
                continue
            out.append(token)
    return out


GLOB_CHARS = re.compile(r"[*?[]")


def refreshed_by(rel_path, staged):
    """The scheduled workflows that stage `rel_path`, by file or by directory.

    THE MATCH RUNS BOTH WAYS because a surface entry can itself be a folder
    (PREFIX_CLASSES). A workflow that stages `il/data/app/` refreshes a class
    under it, and a workflow that stages one file inside the class refreshes the
    class — testing only the first direction would report a folder as
    unrefreshed while a job rewrote its contents every week.
    """
    hits = []
    for token, workflow in staged:
        if GLOB_CHARS.search(token):
            # git matches a pathspec's `*` across `/`, as fnmatch does
            if fnmatch.fnmatchcase(rel_path, token):
                hits.append(workflow)
            continue
        if (rel_path == token
                or rel_path.startswith(token.rstrip("/") + "/")
                or (rel_path.endswith("/") and token.startswith(rel_path))):
            hits.append(workflow)
    return sorted(set(hits))


def watcher_texts():
    """[(workflow rel path, text)] for every scheduled job that can open an issue.

    Read once. A watcher names the file, runs on a schedule, and commits
    nothing, which is the point: where a source cannot be re-read safely by
    machine, the honest output is a request for a person. Requiring `git add`
    alone reads that deliberate design as neglect.
    """
    out = []
    for path in sorted(glob.glob(os.path.join(WORKFLOW_DIR, "*.yml"))):
        text = open(path, encoding="utf-8").read()
        if "schedule:" in text and "issues: write" in text:
            out.append((os.path.relpath(path, REPO_ROOT), text))
    return out


def watched_by(rel_path, watchers=None):
    """The scheduled watchers naming `rel_path`.

    A folder class is searched for with AND without its trailing slash: this
    module writes `il/data/app/population/` and a workflow naming the same
    folder is as likely to write it bare.
    """
    if watchers is None:
        watchers = watcher_texts()
    forms = {rel_path, rel_path.rstrip("/")}
    return sorted({rel for rel, text in watchers
                   if any(f in text for f in forms)})


# A WATCH.md row counts only if it states WHEN. A cadence or a trigger is a
# plan; a filename sitting in prose is a mention, and the difference is the
# whole reason this clause is not a loophole.
#
# THE FIRST VOCABULARY HELD ONLY INTERVAL WORDS AND REJECTED THE CLEAREST
# CADENCE IN THE FLEET. Wisconsin's supervisory row reads "Shortly after 15
# January and 15 July" — the statutory LTSB filing dates, which is a harder
# commitment than "semiannual" because it names the days — and the regex
# matched none of it. A CALENDAR DATE IS A CADENCE, so month names count.
WHEN = re.compile(r"(?i)\b(dail|week|month|quarter|semiannual|semi-annual|annual|"
                  r"year|decenn|census|any change|on a change|20\d\d-\d\d-\d\d|"
                  r"january|february|march|april|may|june|july|august|september|"
                  r"october|november|december)")

# A row whose cadence cell points at the row above ("Same windows", "Same run")
# INHERITS that row's when. Grouping rows under one cadence is how a reader
# writes a table, and refusing it would push an author into repeating a
# statutory date on every line — or, worse, into inventing a different-looking
# cadence to satisfy a gate. It only ever inherits from a row that itself
# stated a when, so a table of nothing but back-references still counts for
# nothing.
SAME_AS_ABOVE = re.compile(r"(?i)^\W*same\b")


# A ROW CAN ONLY STATE A SCHEDULE IF ITS TABLE IS A SCHEDULE, AND READING THE
# FIRST CELL ALONE IS WHAT GOT THIS WRONG. Every WATCH.md carries several
# tables, and only some of them are cadence tables: the rest are blockers
# (`What | Why it cannot wait | Last done`), open questions (`Question | Why it
# is open | What would close it`) and deliberate omissions (`What | Why it was
# left, and what it costs a reader | Last done`). Their first column is a
# SUBJECT, written as prose — and prose about a boundary or an election matches
# the cadence vocabulary readily, so every long row in those tables read as a
# plan for whatever file it happened to mention. Measured on `mn/WATCH.md`: four
# files were credited by two rows, one a narrative about another state's
# negative point and one a record of a coordinate sweep, neither of them a plan
# for anything. Minnesota had six files with no plan, not five.
#
# So the table's own header decides, and the header words are DECLARED rather
# than guessed at from the shape of the cell: measured across all eight live
# instances' files, the first column is one of `Cadence`, `When`, `Date` or
# `Edition` in every cadence table and one of `What` or `Question` in every
# table that is not one. A header this does not know is treated as NOT a
# schedule, so a new table shape reads as unplanned — visible as files short of
# a plan — rather than silently crediting its rows.
TIME_HEADERS = ("cadence", "when", "date", "edition")


def is_schedule_table(header_cells):
    """True when this table's first column commits each row to a time."""
    first = (header_cells[0] if header_cells else "").strip().strip("*").lower()
    return first in TIME_HEADERS

# A DATE IS A WHEN, AND ONLY WHERE THE CELL LEADS WITH IT (Adam's ruling,
# 2026-09-25: "widen the vocabulary to accept a date"). A year — with or without
# a quarter or a range — is a MORE specific commitment than `annually`, and
# rejecting it forced a row to be worded vaguer than what the project actually
# knows: the root WATCH.md's `**2029 Q4**`, `**2031 Q2**`, `**2031–2032**` and
# `**2032–2033**` are all real plans, and the identical set is in `ny/WATCH.md`
# and `ca/WATCH.md`, so this is a fleet rule that reaches only `il` today
# because the report reads four instances.
#
# ANCHORED AT THE START OF THE CELL, `**` AND ALL, BECAUSE A BARE `\b20\d\d\b`
# IS TOO LOOSE AND THE CELL IT BREAKS IS NAMED: `ia/WATCH.md` line 53 reads
# "Iowa specifically, no fixed cadence (the Legislature's own ArcGIS org has
# already revised this boundary once, mid-2026, ...)" — a cell that states
# outright that it has NO cadence, which a year matched anywhere inside it would
# silently promote to a plan. The date has to be the cell's OWN commitment
# rather than a numeral somewhere in its prose, and that Iowa cell still failing
# is the negative test this clause is worth nothing without. `WHEN_CASES` below
# ships it, with the five other phrases that must keep failing.
WHEN_DATE = re.compile(r"^\W*20\d\d\b")


def states_a_when(cell):
    """True when a cadence cell commits to a time, by vocabulary or by date."""
    return bool(WHEN.search(cell) or WHEN_DATE.match(cell))


# (cell, should it count as a when, why this case is here). Each is a REAL cell
# from a WATCH.md in this tree or a phrase the ruling deliberately leaves out.
WHEN_CASES = (
    ("**2029 Q4**", True, "root WATCH.md's pre-cycle dry read — a date, no vocabulary word"),
    ("**2031 Q2**", True, "P.L. 94-171 delivery; the same cell is in ny/ and ca/"),
    ("**2031\u20132032**", True, "a RANGE is still the cell's own commitment"),
    ("**2032\u20132033**", True, "municipal remaps"),
    ("**2031**, when TIGERweb publishes 2030 census blocks", True,
     "matched twice over — the anchored date and the word census"),
    ("Iowa specifically, no fixed cadence (the Legislature's own ArcGIS org has "
     "already revised this boundary once, mid-2026, ...)", False,
     "THE negative test, and the cell that forced WHEN_DATE to be anchored: it "
     "says outright that it has no cadence, and a year matched anywhere inside "
     "it would promote that to a plan. It was ia/WATCH.md line 53 when this case "
     "was written; the Iowa thread is replacing that row with one that names "
     "real dates, so the string is kept here as the shape to refuse rather than "
     "as a cell to go looking for"),
    ("Rolling, post-enactment", False, "states a trigger shape, not a when"),
    ("Per-body, ad hoc", False, "ad hoc is the absence of a cadence"),
    ("Ad hoc", False, "same, standing alone"),
    ("no fixed cadence", False, "says so in words"),
    ("Before each election", False,
     "an election has no fixed date; a row wanting this names the months"),
    ("Every PR, by CI", False,
     "a gate is not a cadence — and a --check proves a file matches its inputs, "
     "never that the inputs are current"),
)


# (first header cell, is it a schedule table, why this case is here). Every one
# is a REAL header row from a WATCH.md in this tree, read 2026-10-01 across all
# eight live instances — the refused ones being the tables whose rows were
# counted as plans before this reader existed.
HEADER_CASES = (
    ("Cadence", True, "the weekly-jobs table at the top of all eight files"),
    ("When", True, "the runbook and post-election tables"),
    ("Date", True, "il's and ca's trigger tables"),
    ("Edition", True, "il's CPS attendance-dataset roll"),
    ("What", False,
     "THE negative test. mn's and ky's blockers table, mn's deliberate "
     "omissions, ia's and ky's open-questions tables all lead with a prose "
     "SUBJECT, and prose about a boundary or an election matches the cadence "
     "vocabulary readily — which is how two mn rows, one about another state's "
     "negative point and one a coordinate sweep, were read as plans for four "
     "files neither row is about"),
    ("Question", False, "mi's open-questions table; a question is not a clock"),
    ("Trigger", False,
     "a real header, but never a FIRST column — it is il's and ca's second. "
     "Refused here so the set cannot be widened by a word that happens to "
     "appear in a header somewhere"),
    ("", False, "a separator with no header above it credits nothing"),
)


# ILLINOIS'S WATCH FILE IS THE ROOT ONE, and reading `<tag>/WATCH.md` for
# every state meant reading NOTHING for the instance that carries most of the
# fleet's files. Five instances ship `<tag>/WATCH.md`; Illinois does not and
# never did, because it was the only instance when that file was written, so
# its rows — the CPS attendance-dataset drill, the district-search index, the
# LTSB filing — sit at the repo root. The instrument therefore reported every
# Illinois file as unplanned whether or not a row named it, and no gate could
# see the difference: an empty `planned_rows` is what a state with no plans
# looks like. Keyed by tag rather than by "root if the per-tag file is absent",
# so a new instance that forgets its WATCH.md reads as having none rather than
# silently inheriting Illinois's.
WATCH_FILE = {"il": "WATCH.md"}


# A CLASS ROW NAMES A PATTERN, BECAUSE A ROW CANNOT NAME 101 FILES. Illinois
# carries 101 `<county>-county-outline.json`, 79 library-district files and 46
# precinct layers, and every file in each of those sets has ONE clock — the
# TIGER vintage roll, an annexation, a re-precincting. Writing them out would
# be 234 lines restating three facts, which is the shape this report exists to
# replace, so a row may name its class as a glob inside backticks.
#
# THREE THINGS KEEP IT FROM BECOMING A BLANKET. The glob must be written
# `*-<suffix>.json` in backticks, so prose cannot match by accident and a bare
# `*.json` is not expressible. The suffix must be at least six characters, so
# `*-x.json` cannot stand in for everything. And `measure()` FAILS when one
# pattern covers more than a third of an instance's surface, because a single
# cadence claimed over that many files is a statement about several different
# clocks — fire, park, library and board districts do not move together — and
# prints every pattern's match count on each run so a widening one is visible
# before it reaches that ceiling.
CLASS_GLOB = re.compile(r"`\*-([A-Za-z0-9_-]{6,}\.json)`")


def watch_rows(tag):
    """({filename: cadence}, [(pattern, cadence)]) for rows that state a when."""
    path = os.path.join(REPO_ROOT, WATCH_FILE.get(tag, os.path.join(tag, "WATCH.md")))
    if not os.path.exists(path):
        return {}, []
    out, globs, last_when = {}, [], None
    # The header is the row BEFORE the `|---|` separator, so each row is held
    # until the separator says whether the table it opened is a schedule.
    pending, schedule = None, False
    for line in open(path, encoding="utf-8"):
        if not line.lstrip().startswith("|"):
            # A BLANK LINE DOES NOT END THE TABLE, and reading it as one cost
            # Illinois its mark. `WATCH.md`'s exposure-class table has a blank
            # line in the middle of it, for breathing room — the three rows
            # after it carry no header of their own, so resetting there read
            # them as a headerless table and dropped the plans for
            # `metro-outline.json`, `il-state-outline.json`,
            # `il-county-board-offices.json` and `coverage-gaps.json`. A
            # fragment with no header and no separator of its own is a
            # CONTINUATION; what genuinely ends a table is prose or a heading,
            # and a real new table re-establishes the verdict with its own
            # header and separator anyway.
            if line.strip():
                pending, schedule, last_when = None, False, None
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not cells:
            continue
        if set(cells[0]) <= set("-: "):
            schedule = is_schedule_table(pending or [])
            last_when = None
            continue
        pending = cells
        if not schedule:
            continue
        when = None
        if states_a_when(cells[0]):
            when = cells[0]
            last_when = when
        elif SAME_AS_ABOVE.match(cells[0]) and last_when:
            when = "%s (%s)" % (cells[0], last_when)
        if not when:
            continue
        for suffix in CLASS_GLOB.findall(line):
            globs.append((re.compile(r"^[A-Za-z0-9_-]+-%s$" % re.escape(suffix)),
                          "*-" + suffix, when))
        for name in re.findall(r"[A-Za-z0-9_.-]+\.json", line):
            out.setdefault(name, when)
        # A FOLDER CLASS CARRIES NO FILENAME, so the `.json` scan above cannot
        # see it and a row written for one would count for nothing while
        # looking exactly like a plan. Matched on the class's own rel path,
        # with or without its trailing slash.
        for rel in PREFIX_KIND:
            if rel in line or rel.rstrip("/") in line:
                out.setdefault(rel, when)
    return out, globs


# THE APP'S OWN STATEMENT OF WHICH FILES IT FETCHES IS `sw.js`, AND THE
# INSTRUMENT USED TO RE-DERIVE IT WRONG. The first version kept every
# `<tag>/data/app/*.json` whose BASENAME appears in that instance's
# `index.html`, and three of Illinois's loaders build their URL by
# concatenation — `"data/app/" + slug + "-county-outline.json"` — so no literal
# ever appears for the file they fetch. Measured 2026-09-25, that filter missed
# 86 of Illinois's 388 files, 215 of Wisconsin's 262, 24 of Iowa's 57, 31 of
# Michigan's 53, 5 of New York's 25 and 1 of San Francisco's 14. The files it
# dropped are not marginal: Wisconsin's whole per-county polling-place set and
# Illinois's county outlines, the geometry the gaps panel tests a pin against.
#
# A RUNTIME SLUG CAN COME FROM A DATA FILE, which is why no amount of reading
# the app more cleverly would have fixed this. The gaps panel draws any county
# whose outline ships, and the slugs it asks for come from `coverage-gaps.json`
# — so eight Illinois outlines (Bureau, Champaign, Fayette, Jasper, Lawrence,
# Marion, Piatt, Pope) are fetched for counties no layer serves, and "no code
# path in index.html can produce this name" is not a conclusion a grep of
# index.html can reach. That reading cost this module a false "dead files"
# finding before it was caught by reading the loader.
#
# So ask the app. `sw.js` splits `data/app` in two — cache-first geometry and
# network-first rosters — and every instance's own `validate_index.py` fails
# when a `data/app` file is in neither list or in both, so the two lists ARE
# the directory, held equal per instance by a gate that runs on every PR.
# `validate_index.py` is also the honest reader of the question this filter was
# badly answering: it checks the literal reference and carries
# DYNAMIC_REFERENCE, 98 files each with a note saying which slug builds its
# URL. Nothing here re-derives that. The worksheet's `data_files` and a bare
# glob of the directory both give the same 388 today, and the three agree
# because each link in the chain is gated; `sw.js` is read rather than either
# because it is the app's statement about its own fetches rather than an
# authoring surface or an inventory of a folder.
SW_LIST = re.compile(r"const (GEOMETRY_URLS|ROSTER_URLS) = \[(.*?)\n\];", re.S)
SW_ENTRY = re.compile(r'"\./(data/app/[^"/]+\.json)"')


def app_data_files(tag):
    """Every flat `<tag>/data/app/*.json` the instance's own sw.js fetches."""
    path = os.path.join(REPO_ROOT, tag, "sw.js")
    if not os.path.exists(path):
        return []
    src = open(path, encoding="utf-8").read()
    found, out = set(), []
    for name, body in SW_LIST.findall(src):
        found.add(name)
        out += ["%s/%s" % (tag, u) for u in SW_ENTRY.findall(body)]
    # A READER THAT SILENTLY MATCHES NOTHING IS THE FAILURE THIS MODULE IS
    # FIXING, one level up: `robots_policy` answered "no group binds this
    # client" for a year because a byte-order mark stopped its parser opening a
    # group, and every path read as permitted. A renamed list here would empty
    # an instance's surface and report it fully maintained, so say so loudly.
    missing = {"GEOMETRY_URLS", "ROSTER_URLS"} - found
    if missing:
        fail("%s/sw.js: no %s list found. The surface would be silently short, "
             "and an instance with no files reads as fully maintained."
             % (tag, " or ".join(sorted(missing))))
    return out


# A FOLDER SERVED BY PREFIX IS ONE CLASS, NOT N FILES. `il/data/app/population/`
# holds 103 files — one per county plus an index — that `sw.js` serves by URL
# prefix rather than by listing (every other instance's folder is the same
# shape, one file per county; since 2026-11-06 every app has one), deliberately: precaching 6.6 MB for a feature
# most readers never open is the wrong trade, so the folder sits below the flat
# surface where `validate_index.py`'s one-list rule does not reach. Reading the
# sw.js lists alone would therefore drop all 103 without saying so, which is
# the defect above wearing a different hat. They enter as ONE row because they
# are one build, one gate and one clock: `scripts/build_block_population.py`
# writes every one of them from a single census vintage, so a plan that covers
# the folder covers each file and 103 rows would be 103 copies of one fact.
# THE KIND IS DECLARED HERE AND NOT READ, because no shape can be read off a
# folder, and the folder's clock is neither of the two the report already knows.
# Census 2020 block weights do not rot on reapportionment (the blocks are the
# census's, not a district plan's) and not on link rot; they are superseded by
# the next decennial census and by nothing else, which is a date rather than a
# cadence and so belongs on WATCH.md rather than in a weekly job.
PREFIX_CLASSES = {
    "il": [("il/data/app/population/", "census",
            "scripts/build_block_population.py")],
    "ca": [("ca/data/app/population/", "census",
            "scripts/build_block_population.py")],
    "ny": [("ny/data/app/population/", "census",
            "scripts/build_block_population.py")],
    "wi": [("wi/data/app/population/", "census",
            "scripts/build_block_population.py")],
    "ia": [("ia/data/app/population/", "census",
            "scripts/build_block_population.py")],
    "mi": [("mi/data/app/population/", "census",
            "scripts/build_block_population.py")],
    "mn": [("mn/data/app/population/", "census",
            "scripts/build_block_population.py")],
    "ky": [("ky/data/app/population/", "census",
            "scripts/build_block_population.py")],
    "in": [("in/data/app/population/", "census",
            "scripts/build_block_population.py")],
    "nc": [("nc/data/app/population/", "census",
            "scripts/build_block_population.py")],
    "ok": [("ok/data/app/population/", "census",
            "scripts/build_block_population.py")],
    "sc": [("sc/data/app/population/", "census",
            "scripts/build_block_population.py")],
    "tn": [("tn/data/app/population/", "census",
            "scripts/build_block_population.py")],
    "ar": [("ar/data/app/population/", "census",
            "scripts/build_block_population.py")],
    "ms": [("ms/data/app/population/", "census",
            "scripts/build_block_population.py")],
    "la": [("la/data/app/population/", "census",
            "scripts/build_block_population.py")],
    "mo": [("mo/data/app/population/", "census",
            "scripts/build_block_population.py")],
    "va": [("va/data/app/population/", "census",
            "scripts/build_block_population.py")],
    "ga": [("ga/data/app/population/", "census",
            "scripts/build_block_population.py")],
    "wv": [("wv/data/app/population/", "census",
            "scripts/build_block_population.py")],
    "pa": [("pa/data/app/population/", "census",
            "scripts/build_block_population.py")],
    "nv": [("nv/data/app/population/", "census",
            "scripts/build_block_population.py")],
    "az": [("az/data/app/population/", "census",
            "scripts/build_block_population.py")],
    "nj": [("nj/data/app/population/", "census",
            "scripts/build_block_population.py")],
    "nh": [("nh/data/app/population/", "census",
            "scripts/build_block_population.py")],
    "tx": [("tx/data/app/population/", "census",
            "scripts/build_block_population.py")],
    "fl": [("fl/data/app/population/", "census",
            "scripts/build_block_population.py")],
    "oh": [("oh/data/app/population/", "census",
            "scripts/build_block_population.py")],
    "wa": [("wa/data/app/population/", "census",
            "scripts/build_block_population.py")],
    "ma": [("ma/data/app/population/", "census",
            "scripts/build_block_population.py")],
    "co": [("co/data/app/population/", "census",
            "scripts/build_block_population.py")],
    "md": [("md/data/app/population/", "census",
            "scripts/build_block_population.py")],
    "al": [("al/data/app/population/", "census",
            "scripts/build_block_population.py")],
    "or": [("or/data/app/population/", "census",
            "scripts/build_block_population.py")],
    "ct": [("ct/data/app/population/", "census",
            "scripts/build_block_population.py")],
    "ut": [("ut/data/app/population/", "census",
            "scripts/build_block_population.py")],
    "ks": [("ks/data/app/population/", "census",
            "scripts/build_block_population.py")],
    "nm": [("nm/data/app/population/", "census",
            "scripts/build_block_population.py")],
    "ne": [("ne/data/app/population/", "census",
            "scripts/build_block_population.py")],
    "id": [("id/data/app/population/", "census",
            "scripts/build_block_population.py")],
    "hi": [("hi/data/app/population/", "census",
            "scripts/build_block_population.py")],
    "me": [("me/data/app/population/", "census",
            "scripts/build_block_population.py")],
    "mt": [("mt/data/app/population/", "census",
            "scripts/build_block_population.py")],
    "ri": [("ri/data/app/population/", "census",
            "scripts/build_block_population.py")],
    "sd": [("sd/data/app/population/", "census",
            "scripts/build_block_population.py")],
    "nd": [("nd/data/app/population/", "census",
            "scripts/build_block_population.py")],
    "ak": [("ak/data/app/population/", "census",
            "scripts/build_block_population.py")],
    "vt": [("vt/data/app/population/", "census",
            "scripts/build_block_population.py")],
    "wy": [("wy/data/app/population/", "census",
            "scripts/build_block_population.py")],
    "de": [("de/data/app/population/", "census",
            "scripts/build_block_population.py")],
}
PREFIX_KIND = {rel: kind for rows in PREFIX_CLASSES.values()
               for rel, kind, _ in rows}


def prefix_classes(tag):
    out = []
    for rel, _kind, builder in PREFIX_CLASSES.get(tag, ()):
        d = os.path.join(REPO_ROOT, rel)
        if not os.path.isdir(d):
            fail("%s is recorded as a prefix-served class and is not in the "
                 "tree. Drop the entry or restore the folder." % rel)
        if not glob.glob(os.path.join(d, "*.json")):
            fail("%s holds no .json files; the class describes nothing." % rel)
        if not os.path.exists(os.path.join(REPO_ROOT, builder)):
            fail("%s names %s as its builder and that file is not in the tree."
                 % (rel, builder))
        out.append(rel)
    return out


# ---- the fourth test: COVERED --------------------------------------------
#
# Settled with Adam on 2026-10-01 and specified in `docs/DONE_STANDARD.md`,
# which is the rule of record; this is its implementation and takes its rules
# from that document. An app is Covered when it answers every level of
# government it is expected to answer, or carries a measured record of why it
# cannot.
#
# WHAT THIS SCORES IS WHETHER WE DID THE WORK, NOT WHETHER THE DATA EXISTS,
# which is the whole reason coverage was kept out of the standard in September
# and the reason it can be let back in now. A level no publisher offers, that we
# asked about and were refused, counts as covered; a level nobody has looked at
# does not. So a county clerk cannot fail an app — only we can.
#
# THE EXPECTED LIST IS ONE LIST FOR EVERY STATE and the entries are FUNCTIONS,
# not layer names: a county governing body is a board in Illinois and Wisconsin,
# supervisors in Iowa, commissioners in Michigan, a fiscal court in Kentucky, a
# legislature in New York. Each instance maps its own layers onto the function.
#
# WHY THE MAP IS DECLARED RATHER THAN DERIVED. Nothing in the tree says that a
# technical college district is a special district the state's law creates and a
# post office is not a government at all; no pattern over layer ids can tell
# them apart, and one that tried would be guessing in a report whose subject is
# honesty. So the map is stated, and two guards keep a stated map from rotting:
# every layer id it names must exist in that instance's own worksheet, so a
# rename fails the build; and every registered layer it does NOT name is printed
# on every run, so a layer that answers an expected function cannot sit
# unclaimed without somebody seeing it.
FUNCTIONS = (
    # number, key, title, required in every state
    (1, "us-house", "The U.S. House seat", True),
    (2, "state-legislature", "Both chambers of the state legislature", True),
    (3, "county-boundaries", "County boundaries", True),
    (4, "county-government",
     "The county governing body, in every county of the state", True),
    (5, "municipal-boundaries", "Municipal boundaries", True),
    (6, "local-government",
     "The governing body of every general-purpose local government "
     "above 25,000 people", True),
    (7, "school-district-boundaries", "School district boundaries", True),
    (8, "courts-by-district",
     "Courts whose judges are elected by district", False),
    (9, "sub-county-government",
     "Townships or other general-purpose sub-county governments", False),
    (10, "school-boards-by-district",
     "School boards elected by district", False),
    (11, "precincts", "Election precincts", False),
    (12, "special-districts",
     "Special districts the state's own law creates", False),
    (13, "tribal-government", "Tribal governments", False),
    # Added 2026-10-14 (Adam). Numbered 14 so every earlier level keeps its
    # number; it is a boundary level owed in every state, like 3, 5 and 7.
    (14, "subdivision-boundaries",
     "Township or county subdivision boundaries", True),
)

# Two entries have a SIZE in them rather than a layer, so they are measured
# against the state's own county list and against the committed population
# measurement rather than read off a map of layer ids.
class Entry(object):
    """How one instance stands on one expected function.

    `verdict` is one of:
      answered   the app answers it, and `layers` names what does
      depth      it has a size in it, so it is measured; `layers` names what
                 the app draws towards it, which the unclaimed-layer print needs
      open       nothing answers it yet — work to do, or a record to write
      unsettled  the standard leaves a question to that state's thread, and
                 nothing here measured it, so it is neither passed nor failed
                 quietly: it is printed as the question it is
      na         the function does not apply to this instance, reason stated
    """

    def __init__(self, verdict, layers=(), reason=None):
        self.verdict = verdict
        self.layers = tuple(layers)
        self.reason = reason


def answers(*layer_ids):
    return Entry("answered", layer_ids)


def depth(*layer_ids):
    return Entry("depth", layer_ids)


def na(reason):
    return Entry("na", reason=reason)


OPEN = Entry("open")
UNSETTLED = Entry("unsettled")


# CALIFORNIA HAS NO GENERAL-PURPOSE GOVERNMENT BETWEEN ITS COUNTIES AND ITS
# CITIES. Its county subdivisions are the Census's county divisions, drawn for
# statistics with no government of their own, and an unincorporated place is
# governed by its county. (Until 2026-11-11 this table held CITY_INSTANCE,
# "San Francisco is one city, so its city tier is the whole app and the state
# tiers above it are another app's subject", which ended when the app grew to
# the whole state.)
CA_NO_SUBCOUNTY_GOVERNMENT = (
    "California has no government between the county and the city: its county "
    "subdivisions are census county divisions drawn for statistics, and an "
    "unincorporated place is governed by its county.")

# A STATE WITH NO TRIBAL LAND IS THE STANDARD'S "the state does not have the
# level" CASE, and this reason is the record it asks for: the fact, and
# where it was checked. It was measured against the Census's own AIANNHA
# service — the current vintage's reservation, trust-land and state-reservation
# layers, resolved by `scripts/tribal_areas.py` — with a CONTROL whose answer
# was known before the query ran, because an ArcGIS service answers a bad query
# with HTTP 200 carrying an error envelope and a bare `.get("features", [])`
# turns that into a confident uniform zero.
#
# SAN FRANCISCO GETS NO GAP RECORD AND THAT IS DELIBERATE. A gap record tells a
# reader the app cannot answer something it should; here there is nothing on the
# ground to answer, so a record would be a false statement about the app rather
# than an honest absence. The fact belongs here, beside the test it settles.
NO_TRIBAL_LAND_SF = (
    "No tribal land lies inside San Francisco: measured 2026-10-01, the "
    "current-vintage reservation, trust-land and state-reservation layers "
    "return no feature intersecting the city's own shipped outline's extent, "
    "with a box over North Carolina's Qualla Boundary as the positive control.")

# Measured 2026-10-01 by this app's own thread; the working is in ca/WATCH.md.
SF_NO_COURT_DISTRICTS = (
    "No court-district line falls inside San Francisco. California elects its "
    "Supreme Court at large statewide, its Court of Appeal by appellate "
    "district, and — Cal. Const. art. VI sec. 16 — its superior court judges "
    "\"in their counties\". San Francisco is one consolidated city and county, "
    "and it sits whole inside the twelve-county First Appellate District, so "
    "both lines are the city's own edge.")

SF_SCHOOL_BOARDS_AT_LARGE = (
    "Neither San Francisco school board is elected by district. The San "
    "Francisco Unified School District's seven commissioners and City College "
    "of San Francisco's seven trustees are each elected by all of the "
    "district's voters, so there is no district to draw; the standard's "
    "at-large precedent is that naming the members is the whole answer, and "
    "both bodies are the city-wide school tier the app already covers.")

# Measured 2026-10-01 by Michigan's own thread; the working is in mi/WATCH.md.
MI_NO_SCHOOL_BOARD_DISTRICTS = (
    "Michigan elects no school board by district. Ordinary boards are elected "
    "at large under the Revised School Code; its one by-district scheme is for "
    "a first-class district, and no district is first-class; and the Detroit "
    "Public Schools Community District's board is elected districtwide under "
    "MCL 380.384(3). Every board contest on the Wayne and Macomb 2024 "
    "canvasses is districtwide.")

# Per instance, what answers each expected function. A tuple names the layer
# ids; `depth(...)` is measured; OPEN is nothing yet; UNSETTLED is a question the
# standard leaves to that state's thread.
ANSWERS = {
    "il": {
        "us-house": answers("congress"),
        "state-legislature": answers("il-senate", "il-house"),
        "county-boundaries": answers("county"),
        "county-government": depth("county-board"),
        "municipal-boundaries": answers("municipality"),
        "local-government": depth("ward"),
        "school-district-boundaries": answers("school-district-unified", "school-district-elementary", "school-district-secondary"),
        # Illinois elects its circuit judges from subcircuits in nine counties.
        # Adam ruled on 2026-10-14 that the Census map's single "Chicago city"
        # area does not pass; the layer has drawn Cook County's eight townships
        # inside the city since #1540, so it passes.
        "subdivision-boundaries": answers("township"),
        "courts-by-district": answers("judicial-subcircuit"),
        # Illinois townships are limited purpose, which is why they are NOT in
        # the 25,000 city tier above; they are owed here, and the app draws them
        # and names Cook's township boards.
        "sub-county-government": answers("township"),
        "school-boards-by-district": answers("school-board"),
        "precincts": answers("county-precinct", "ward-precinct"),
        "special-districts": answers("fire-district", "park-district", "library-district", "mwrd", "ssa"),
        # SHIPPED 2026-10-01. Illinois holds exactly ONE governed tribal area —
        # the Prairie Band Potawatomi Nation's off-reservation trust land near
        # Shabbona — and the card names the NATION and the Kansas town it is
        # governed from, which is what this level asks for: a reader on that
        # ground is told which government answers for it. Since 2026-10-10 it
        # also names the nation's seven-member council, read weekly from the
        # nation's own page, which had answered with a Cloudflare challenge
        # until then. The Census draws no tribal subdivision on this land,
        # measured against a positive control, so there is no district here
        # for a seat to belong to.
        "tribal-government": answers("tribal-government"),
    },
    "wi": {
        "us-house": answers("us-house"),
        "state-legislature": answers("wi-senate", "wi-assembly"),
        "county-boundaries": answers("county"),
        "county-government": depth("county-board"),
        "municipal-boundaries": answers("municipality"),
        "local-government": depth("aldermanic-district"),
        "school-district-boundaries": answers("school-district-unified", "school-district-elementary", "school-district-secondary"),
        "subdivision-boundaries": answers("county-subdivision"),
        "courts-by-district": answers("wi-circuit-court", "wi-court-of-appeals"),
        # A Wisconsin town IS the general-purpose government outside a village
        # or city. Until 2026-10-15 the card named only the town CLERK, who
        # does not govern, so this was open. It now names the town BOARD
        # wherever the county publishes a list of town officials, read county
        # by county (wi-town-boards.json), and in every other county it says
        # why it cannot — which is the test Adam set on 2026-10-15 for this
        # level: it passes where a list is published, and the card says so for
        # the towns it cannot name.
        "sub-county-government": answers("county-subdivision"),
        "school-boards-by-district": answers("mps-school-board"),
        "precincts": answers("ward"),
        # Answered under Adam's rule of 2026-10-21 (an elected board must be
        # named; an appointed one need not be): a technical college district's
        # board is appointed by a committee of the county board chairs or
        # school board presidents (Wis. Stat. 38.08), and a tax increment
        # district has no board of its own.
        "special-districts": answers("wtcs-district", "tid-district"),
        # SHIPPED 2026-10-01. The app draws all 21 pieces of tribal land in
        # Wisconsin -- 11 reservations and 10 of off-reservation trust land --
        # and names the nation that governs each and the town its government
        # sits in, which is what this level asks for: a reader on that ground
        # is told which government answers for it. It names NO COUNCIL MEMBER
        # for any of the 12 nations, and that is the narrower gap recorded as
        # `wi-tribal-government` rather than a level unanswered -- each
        # nation's own published list is the only authority for a council, and
        # the card states per nation which of the two reasons applies.
        "tribal-government": answers("tribal-government"),
    },
    "ia": {
        "us-house": answers("us-house"),
        "state-legislature": answers("ia-senate", "ia-house"),
        "county-boundaries": answers("county"),
        "county-government": depth("county-supervisor"),
        "municipal-boundaries": answers("municipality"),
        "local-government": depth("city-ward"),
        "school-district-boundaries": answers("school-district-unified"),
        "subdivision-boundaries": answers("county-subdivision"),
        "courts-by-district": answers("ia-judicial-district"),
        # Iowa townships are limited purpose and none reaches the city floor.
        # The app DRAWS them and, since 2026-10-01, names the clerk and trustees
        # of 186 of them from the twelve counties that publish a roster — which
        # is why the older reading here, that nothing draws a township
        # government, no longer describes the tree. It was held open on the
        # measurement that about 1,400 of Iowa's roughly 1,600 civil townships
        # still name nobody. Adam ruled on 2026-10-15 that this level passes
        # when the boards are named wherever a list is published, and the other
        # counties publish none, so it is answered; the card still says so on
        # every township it cannot name.
        "sub-county-government": answers("county-subdivision"),
        "school-boards-by-district": answers("school-director-district"),
        "precincts": answers("precinct"),
        # REOPENED 2026-10-21 under Adam's rule of that day, that a special
        # district whose board the voters elect answers this level only where
        # the card names the board ("Only ones with elected reps"; see the
        # done standard). An area education agency's directors are chosen by
        # the boards of its member school districts and no voter elects them
        # (Iowa Code 273.8), so the AEA layer meets the test by being drawn.
        # A community college's trustees ARE elected, one from each director
        # district by its own voters (Iowa Code 260C.11). Iowa keeps no
        # statewide list, so the level stayed open until the card named the
        # trustee for every college's districts. CLOSED 2026-10-26: fourteen
        # colleges number their districts on their own pages, and Northeast
        # Iowa's nine, which its page lists by school district, are keyed from
        # election records (PAIRED in ia/scripts/build_ia_cc_trustees.py).
        "special-districts": answers("community-college", "cc-director-district", "iowa-aea"),
        # SHIPPED 2026-10-10 (#1496) by the fleet-wide tribal thread: four
        # areas across three nations, each named with the town its government
        # sits in, and the Winnebago council named -- the Wisconsin and
        # Michigan shape.
        "tribal-government": answers("tribal-government"),
    },
    "mi": {
        "us-house": answers("us-house"),
        "state-legislature": answers("mi-senate", "mi-house"),
        "county-boundaries": answers("county"),
        "county-government": depth("county-commissioner"),
        "municipal-boundaries": answers("municipality"),
        "local-government": depth("city-ward"),
        "school-district-boundaries": answers("school-district-unified", "school-district-elementary"),
        # Built 2026-10-01 from statute as unions of whole counties; the judges
        # are named from one reading in a person's browser on 2026-11-25 (gap
        # mi-judge-roster: the court system's site asks every client to stay out).
        "subdivision-boundaries": answers("county-subdivision"),
        "courts-by-district": answers("mi-court-of-appeals", "mi-circuit-court"),
        # A Michigan township governs everyone outside a village or city, so
        # the 34 that clear 25,000 are already owed under the city tier; the
        # rest are owed here. The app draws all 1,240 and names the board of
        # each large township whose own page names every seat — the Illinois
        # precedent above, which answers this level by drawing every township
        # and naming Cook's 29 boards.
        "sub-county-government": answers("county-subdivision"),
        "school-boards-by-district": na(MI_NO_SCHOOL_BOARD_DISTRICTS),
        "precincts": answers("precinct"),
        # Intermediate school districts: special districts the Revised School
        # Code creates (MCL 380.601 et seq.), each with its own levy. They stay
        # answered under Adam's rule of 2026-10-21 (an elected board must be
        # named; an appointed one need not be) because a board is chosen by
        # one representative of each local school board (MCL 380.614), not by
        # the voters. The law lets a district's voters choose to elect its
        # board at the ballot instead (MCL 380.615-380.617); which of the 56,
        # if any, have done so is not measured, and each one that has would
        # owe its board's names (gap mi-isd-board-members).
        "special-districts": answers("mi-isd"),
        # SHIPPED 2026-10-01, on the same builder and the same join as
        # Wisconsin's: 24 areas, 13 reservations and 11 of off-reservation
        # trust land, carrying 12 nations, each named with the town its
        # government sits in. The Ontonagon Reservation is the fleet's one
        # area the Census names and no BIA-listed government is filed under,
        # and it is answered from two measurements by one publisher rather
        # than inferred -- see `mi-tribal-government`, which is also where the
        # council absence is recorded, per nation.
        "tribal-government": answers("tribal-government"),
    },
    "mn": {
        "us-house": answers("us-house"),
        "state-legislature": answers("mn-senate", "mn-house"),
        "county-boundaries": answers("county"),
        # THE DISTRICTS SHIPPED 2026-10-01 AND THE LEVEL IS STILL OPEN, which is
        # the point of scoring this one by depth. Minn. Stat. 375.025 makes every
        # Minnesota county districted, so the app now draws all 447 commissioner
        # districts in all 87 counties — and the level asks for the governing
        # BODY, which means the people. No publisher pairs the 447 districts with
        # the people holding them, so no county is counted here yet
        # (gap mn-county-commissioner-roster, whose route is measured: five
        # county GIS layers carry the commissioner's name).
        "county-government": depth("county-commissioner"),
        "municipal-boundaries": answers("municipality"),
        "local-government": depth(),
        "school-district-boundaries": answers("school-district-unified", "school-district-elementary", "school-district-secondary"),
        # SETTLED 2026-10-01: Minn. Stat. 2.722 subd. 1 divides the state into
        # ten judicial districts by naming the counties in each, and Minnesota
        # elects its district court judges on a nonpartisan ballot within the
        # district they serve — so this is a district a reader votes in, and
        # the app draws all ten. It names no judge: www.mncourts.gov serves a
        # Cloudflare managed challenge to every client, which is an access
        # control (gap mn-judicial-roster).
        "subdivision-boundaries": answers("county-subdivision"),
        "courts-by-district": answers("mn-judicial-district"),
        # STILL OPEN 2026-10-15, one half done. The standard's township rule
        # passes a state where boards are named wherever a list of them is
        # published. The Township or City card now names the board of each of
        # the 704 towns that hold their town election in November, from the
        # Secretary of State's local results files
        # (mn/scripts/build_mn_town_boards.py). The March towns' results are in
        # no state file, BUT a town clerk certifies its officers to the county
        # each spring, and a survey of all 87 counties on 2026-10-15 found 42
        # that publish a list of them (mn/data/source/
        # mn-county-township-officer-survey.json). 32 of those lists are READ
        # (mn/scripts/build_mn_county_town_officers.py): 29 since 2026-10-16,
        # and Goodhue, Renville and Traverse (a scanned page, read by eye)
        # since 2026-10-26, 2,218 officers in 456 March towns. The other 10
        # are not: five behind a robots.txt Disallow, three behind a
        # Cloudflare 403, and two that name no March town's officers in a
        # form that can be read (Anoka, Olmsted). Until those are settled the
        # level stays open. Gap mn-township-officers carries it.
        "sub-county-government": OPEN,
        # SETTLED 2026-10-01 by this instance's own thread: the level exists
        # only where a district has opted into it (Minn. Stat. 205A.12 subds.
        # 1-5 — three to seven election districts by board resolution or
        # petition; every other board is elected at large). ANSWERED
        # 2026-10-08 (#1429): the Secretary of State's precinct results name
        # which boards file district offices, and school-board-district draws
        # the 59 districts of the 13 that elect by geography, each from the
        # precincts that voted in its seat's latest contest. Anoka-Hennepin,
        # whose odd-year results are by shared polling place, joined
        # 2026-10-15 from the district's own 2022 board map, read precinct by
        # precinct (65 districts on 14 boards); Duluth's rural townships carry
        # gap mn-school-board-election-districts.
        "school-boards-by-district": answers("school-board-district"),
        # The Secretary of State publishes all 4,105 precincts statewide, from
        # the office that maintains them, and the app draws them.
        "precincts": answers("voting-precinct"),
        # Watershed districts (Minn. Stat. ch. 103D) and the metro area's
        # watershed management organizations (103B.211), from the Board of
        # Water and Soil Resources' own statewide layer, 2026-10-06. Both can
        # levy a property tax, and the state's own law creates both — the
        # Wisconsin and Michigan precedent of one statewide family answering
        # this level. Not the only family Minnesota has: the Secretary of
        # State's precinct service also carries soil-and-water, hospital and
        # park districts, which are further layers rather than a gap here.
        # Answered under Adam's rule of 2026-10-21 (an elected board must be
        # named; an appointed one need not be): a watershed district's managers
        # are appointed by the county boards (Minn. Stat. 103D.311), and a
        # watershed management organization is run by members its cities and
        # towns appoint or by the county board itself.
        # The elected kind is the soil and water conservation district (Minn.
        # Stat. ch. 103C), SHIPPED 2026-10-26: 88 districts dissolved from the
        # precincts' own soil and water ballot, and their supervisors named
        # from the Secretary of State's results (417 of 440 seats; the rest
        # were won by write-in votes or have had no election since 2022, and
        # the card says which).
        "special-districts": answers("watershed-district", "conservation-district"),
        # SHIPPED 2026-10-10 (#1470): the app draws Minnesota's 22 pieces of
        # tribal land across 13 nations, and the card names nine councils
        # from the nations' own pages and says why the other four name
        # nobody -- the Wisconsin and Michigan shape.
        "tribal-government": answers("tribal-government"),
    },
    "ky": {
        "us-house": answers("us-house"),
        "state-legislature": answers("ky-senate", "ky-house"),
        "county-boundaries": answers("county"),
        # The magisterial districts of the fiscal courts the State Board's
        # precinct results can place whole, and the Louisville and Lexington
        # council districts (2026-10-15). Which counties that is, is read off
        # the shipped file by _ky_county_maps_owed.
        "county-government": depth("fiscal-court"),
        "municipal-boundaries": answers("municipality"),
        "local-government": depth(),
        # All three Census tilings, because Kentucky needs all three: measured
        # 2026-10-01, 170 unified districts plus 4 elementary ones partition the
        # state's land exactly (102,228.8 + 39.0 = 102,267.8 km2, which is the
        # 120-county total from the same service), and 4 secondary districts run
        # grades 9-12 over the same 39 km2. Shipping unified alone would answer
        # "no school district" to every reader inside those four areas.
        "school-district-boundaries": answers(
            "school-district-unified", "school-district-elementary",
            "school-district-secondary"),
        # The Census's 493 county divisions, drawn live from TIGERweb as North
        # Carolina's townships are, with a card saying no one is elected from
        # them (2026-10-15).
        "subdivision-boundaries": answers("county-subdivision"),
        # ALL FOUR COURTS ANSWER, from statute text alone. Every Kentucky
        # judge is elected from a district or circuit made of WHOLE COUNTIES
        # named in the statute (KRS 21A.010, 22A.010(2), 23A.020, 24A.030), so
        # the three tilings dissolve offline from the county fabric this app
        # already ships — no publisher asked and no map read. Measured
        # 2026-10-01, each one partitions all 120 counties exactly once. Three
        # files answer four courts because KRS 22A.010(2) gives the Court of
        # Appeals the Supreme Court's own districts. Every unit's judges are
        # named since 2026-10-07 (Louisville's from the three Jefferson court
        # sites its Court of Justice page links), though the standard asks
        # whether the app answers the level and would count it without them.
        "courts-by-district": answers(
            "ky-supreme-court", "ky-court-of-appeals", "ky-circuit-court",
            "ky-district-court"),
        # KENTUCKY HAS NO SUB-COUNTY GENERAL-PURPOSE GOVERNMENT, which is the
        # standard's "the state does not have the level" case. Measured
        # 2026-10-01: the only sub-county units the Census publishes for
        # Kentucky are 493 Census County Divisions, which are statistical areas
        # drawn for tabulation and govern nobody, so there is no elected
        # sub-county body to draw. Recorded in ky/CLAUDE.md with the method.
        "sub-county-government": na(
            "Kentucky has no sub-county general-purpose government — outside a "
            "city limit the county governs. The 493 sub-county units the Census "
            "publishes for Kentucky are Census County Divisions: statistical "
            "areas, not governments."),
        # Kentucky owes these: its thread has confirmed every county school board
        # is elected by division, five per county from whole precincts, while its
        # independent school boards are elected at large and so are named rather
        # than drawn. PART DRAWN 2026-10-17: the divisions of 2 of the 120 county
        # boards, Jefferson's from the precinct lists in KRS 160.211 and Rowan's
        # from the 2022 and 2024 general election results
        # (ky/scripts/build_ky_school_board_divisions.py), so the level stays
        # open on gap ky-school-board-members. The layer is named here so the
        # unclaimed-layer print does not list it.
        "school-boards-by-district": Entry("open", ("school-board-district",)),
        # The State Board of Elections compiles all 3,194 precincts statewide
        # from the counties' own files, and the app draws them (2026-10-15).
        "precincts": answers("voting-precinct"),
        # ANSWERED 2026-10-16 ON THE COUNTY CARD, by Adam's choice of that day
        # ("Count them"): every county is one conservation district (Logan two,
        # whose line no publisher draws), so its seven supervisors are named
        # on the County card from the Division of Conservation's sheet for each
        # district rather than drawn (ky/scripts/build_ky_conservation_boards.py).
        "special-districts": answers("county"),
        # NO TRIBAL LAND IN KENTUCKY, measured 2026-10-01 against the Census
        # AIANNHA service over an envelope covering the whole state: zero
        # features in federal reservations, off-reservation trust lands, state
        # reservations, tribal subdivisions, and the state- and
        # tribal-designated statistical areas — six layers, all empty. RUN WITH
        # CONTROLS, because a zero from a query is also what an error looks
        # like: the same two layers return the Qualla Boundary over western
        # North Carolina and eleven reservations over northern Wisconsin. So
        # there is no tribal land here to draw, and this is the standard's
        # "the state does not have the level" case rather than work not done.
        # The fleet-wide tribal layer and its mandate stay the tribal thread's;
        # this entry only records Kentucky's own measurement.
        "tribal-government": na(
            "Kentucky has no tribal land. The Census publishes no federal or "
            "state reservation, no off-reservation trust land and no tribal "
            "statistical area anywhere in the state, measured 2026-10-01 with "
            "controls in North Carolina and Wisconsin."),
    },
    # Indiana, added at its 2026-10-07 go-live with the national tier only.
    # Every level it does not draw is OPEN rather than na: Indiana has every
    # one of them (two county bodies, 1,004 civil townships, elected school
    # boards, circuit courts by county, precincts, and one piece of Pokagon
    # trust land), and this app simply does not answer them yet.
    "in": {
        "us-house": answers("us-house"),
        "state-legislature": answers("in-senate", "in-house"),
        "county-boundaries": answers("county"),
        # Since 2026-10-15 the council districts of 55 counties are drawn, 60
        # since 2026-10-26 (Marion's are the City-County Council's 25); COUNTY_MAPS_DRAWN reads
        # which from the shipped file.
        "county-government": depth("county-council"),
        "municipal-boundaries": answers("municipality"),
        "local-government": depth(),
        # UNIFIED ALONE TILES THE STATE: TIGERweb's elementary and secondary
        # school layers both answer zero features for STATE='18' (measured
        # 2026-09-29), so there is no second tiling to ship.
        "school-district-boundaries": answers("school-district-unified"),
        "subdivision-boundaries": answers("county-subdivision"),
        # The Court of Appeals' 1st, 2nd and 3rd Districts (2026-10-16): three
        # judges come from each and stand for retention there alone, read from
        # the court's own districts page; the counties are read off the court's
        # map, because the Indiana Code is served only through a site this
        # project cannot read (in/scripts/build_in_appeals_districts.py). The
        # 4th and 5th Districts are statewide and not drawn. Indiana's trial
        # courts need no layer of their own: every judicial circuit is one
        # county except Dearborn and Ohio, which share one (the Prosecuting
        # Attorneys Council's list, citing IC 33-33, which was not read), so
        # the County map already draws the ground a circuit court's voters
        # live on.
        "courts-by-district": answers("in-court-of-appeals"),
        # Since 2026-10-15 the Township or City card names each civil
        # township's trustee and board from the Election Division's certified
        # 2022 general (in-township-officials.json): 973 trustees and 921
        # boards of 1,004 townships. The rest are recorded on the card (no
        # race in the results, and Marion's boards are not in them). Adam's
        # 2026-10-15 rule passes a level once its boards are named wherever a
        # list is published, so it is answered.
        "sub-county-government": answers("county-subdivision"),
        # PART DRAWN 2026-10-16: the five districts the Indianapolis Public
        # Schools board is elected from, from the City of Indianapolis's map
        # (in/scripts/build_in_school_board_districts.py). Indiana publishes no
        # statewide map of these districts, and the vote counts in the 2022 and
        # 2024 results point to about forty school corporations, IPS among
        # them, electing some seats by district, so the level stays open on gap
        # in-school-board-districts. The layer is named here so the
        # unclaimed-layer print does not list it.
        "school-boards-by-district": Entry("open", ("school-board-district",)),
        # IndianaMap's 2026 layer, from the General Assembly and the Election
        # Division, carries all 5,121 precincts, and the app draws them
        # (2026-10-15).
        "precincts": answers("voting-precinct"),
        # The Department of Natural Resources' map of the 100 active
        # conservancy districts, whose directors the property owners elect,
        # with each board named from the department's 2026 directory
        # (2026-10-16; in/scripts/build_in_conservancy_districts.py and
        # build_in_conservancy_directors.py). Seven districts' boards are not
        # in that directory, gap in-conservancy-district-records. Indiana's
        # other statewide special-district map, the State Library's library
        # districts, has appointed boards and is not drawn yet.
        "special-districts": answers("conservancy-district"),
        # SHIPPED 2026-10-10 (#1496): the Pokagon Band's trust land, the one
        # piece of tribal land in Indiana, with the band's council named.
        "tribal-government": answers("tribal-government"),
    },
    # North Carolina, added at its 2026-10-09 go-live with the national tier.
    "nc": {
        "us-house": answers("us-house"),
        "state-legislature": answers("nc-senate", "nc-house"),
        "county-boundaries": answers("county"),
        "county-government": depth(),
        "municipal-boundaries": answers("municipality"),
        # ANSWERED 2026-10-16: the mayor and council of all 42 cities and towns
        # above 25,000 people, written down from each place's own pages and
        # proved against them (nc/scripts/build_nc_city_councils.py), Raleigh's
        # and Matthews's from the State Board of Elections' results, and the
        # districts of the 17 whose districts or wards elect their own members,
        # drawn from each city's or its county's map
        # (nc/scripts/build_nc_city_wards.py). WARD_MAPS says which.
        "local-government": depth("city-ward"),
        "school-district-boundaries": answers("school-district-unified"),
        "subdivision-boundaries": answers("county-subdivision"),
        # The 73 superior court districts of G.S. 7A-41 and the 47 district
        # court districts of G.S. 7A-133 (2026-10-20), read from the statutes'
        # text as the General Assembly publishes it
        # (nc/scripts/build_nc_court_districts.py): whole counties from the
        # county file the app ships, and inside the nine counties the superior
        # court law divides and the two the district court law divides, the
        # 2010 Census voting districts and blocks the statutes list. Each
        # district's voters elect its judges. No judge is named: the court
        # system's judicial directory is disallowed by its robots.txt, gap
        # nc-judges.
        "courts-by-district": answers("nc-superior-court", "nc-district-court"),
        # NORTH CAROLINA'S TOWNSHIPS GOVERN NOBODY. The Census carries every
        # one with FUNCSTAT N (non-functioning): the boundaries exist and the
        # governments do not, which is why nc/index.html's township card names
        # no officeholder and records no gap. Recorded in nc/CLAUDE.md.
        "sub-county-government": na(
            "North Carolina's townships are boundaries without governments — "
            "the Census marks every one non-functioning — so outside a city or "
            "town limit the county governs."),
        # ANSWERED 2026-10-17: no published map of these districts was found,
        # so school-board-district draws them from the State Board of Elections'
        # precinct-level results (nc/scripts/build_nc_school_board_districts.py).
        # The results show which boards elect by district, 38 of the 115 with a
        # contest since 2022, and each of their 214 district seats is drawn from
        # the precincts whose ballots carried its latest contest. Ground the
        # results cannot place (a precinct a line runs through, a seat not on
        # the ballot lately) is drawn as what it is and the card says so, gap
        # nc-school-board-districts.
        "school-boards-by-district": answers("school-board-district"),
        # The State Board of Elections' statewide file carries all 2,625
        # precincts, and the app draws them (2026-10-15).
        "precincts": answers("voting-precinct"),
        # ANSWERED 2026-10-16 ON THE COUNTY CARD, by Adam's choice of that day
        # ("Count them"): 95 soil and water conservation districts follow county
        # lines and the 96th covers five whole counties, so each board is named
        # on the County card from the state's District Directory rather than
        # drawn (nc/scripts/build_nc_conservation_boards.py).
        "special-districts": answers("county"),
        # SHIPPED 2026-10-10 (#1496): the Eastern Band of Cherokee Indians'
        # Qualla Boundary and its one piece of trust land, the only tribal
        # land in the state, named with the government that answers there.
        "tribal-government": answers("tribal-government"),
    },
    # Oklahoma, added at its go-live with the national tier.
    "ok": {
        "us-house": answers("us-house"),
        "state-legislature": answers("ok-senate", "ok-house"),
        "county-boundaries": answers("county"),
        # 19 O.S. 321 gives every county three commissioners from three
        # districts; the layer draws all 231 districts and names each seat
        # from the State Election Board's roster (2 listed vacant).
        "county-government": depth("county-commissioner"),
        "municipal-boundaries": answers("municipality"),
        # ANSWERED 2026-10-16: the mayor and council of all 16 cities above
        # 25,000 people, written down from each city's own pages and proved
        # against them (ok/scripts/build_ok_city_councils.py), Muskogee's from
        # the county election board's official results and news reports, and
        # the wards of ten of the eleven that elect members by ward or
        # district, drawn from each city's own map
        # (ok/scripts/build_ok_city_wards.py), Lawton's since 2026-10-21 on
        # the city's answer to Ask ok-lawton-ward-map. WARD_MAPS says which.
        "local-government": depth("city-ward"),
        # Both tilings, because Oklahoma needs both: unified (415) and
        # elementary (91) districts together cover the state's land exactly,
        # and the secondary tiling is empty. Recorded in ok/CLAUDE.md.
        "school-district-boundaries": answers(
            "school-district-unified", "school-district-elementary"),
        # The Census's 305 county divisions, drawn live from TIGERweb with a
        # card saying no one is elected from them (2026-10-15).
        "subdivision-boundaries": answers("county-subdivision"),
        # The 26 district court judicial districts (2026-10-16), each with its
        # district judge offices and the counties whose voters elect each one,
        # read from the State Election Board's 2024 roster because both of the
        # state's publishers of the statutes refuse this project in robots.txt
        # (ok/scripts/build_ok_judicial_districts.py). The appellate courts
        # are not drawn: the roster lists their districts but not whether a
        # retention vote is held in the district or across the state, and the
        # constitution that says so could not be read.
        "courts-by-district": answers("ok-judicial-district"),
        # OKLAHOMA HAS NO SUB-COUNTY GENERAL-PURPOSE GOVERNMENT. All 305 county
        # subdivisions TIGERweb carries for the state are census county
        # divisions (LSADC 22, FUNCSTAT S), statistical areas that govern
        # nobody. Recorded in ok/CLAUDE.md with the method.
        "sub-county-government": na(
            "Oklahoma has no sub-county general-purpose government — outside a "
            "city or town limit the county governs. The 305 sub-county units "
            "the Census publishes for Oklahoma are census county divisions: "
            "statistical areas, not governments."),
        "school-boards-by-district": OPEN,
        "precincts": OPEN,
        # REOPENED 2026-10-21 by Adam ("Reopen for OK. Who the rep is, is the
        # whole point of the app"): offices without the people do not answer
        # this level. It had counted as answered since 2026-10-16, when the
        # Conservation Commission's map of the 84 conservation districts,
        # which cover the state, shipped with each district's office from the
        # Commission's directory (ok/scripts/build_ok_conservation_districts.py
        # and build_ok_conservation_offices.py). Three of each board's five
        # directors are elected by the district's voters, and the card names
        # none of them, because the Commission publishes no list of directors
        # (gap ok-conservation-district-directors). The layer is named here so
        # the unclaimed-layer print does not list it.
        "special-districts": Entry("open", ("conservation-district",)),
        # The fleet-wide tribal layer thread drew Oklahoma's nations, as census
        # statistical areas labeled as such (Adam, 2026-10-10), and the app went
        # live with them: 31 areas across 33 nations (ok/CLAUDE.md).
        "tribal-government": answers("tribal-government"),
    },
    # South Carolina, added at its go-live with its county councils.
    "sc": {
        "us-house": answers("us-house"),
        "state-legislature": answers("sc-senate", "sc-house"),
        "county-boundaries": answers("county"),
        # Every county has been governed by an elected council since the Home
        # Rule Act of 1975; the layer draws all 46 counties' council districts
        # from the Revenue and Fiscal Affairs Office and names every one of
        # the 334 seats from the Election Commission's certified results.
        "county-government": depth("county-council"),
        "municipal-boundaries": answers("municipality"),
        # ANSWERED 2026-10-16: the mayor and council of all 17 cities and towns
        # above 25,000 people, written down from each place's own pages and
        # proved against them (sc/scripts/build_sc_city_councils.py), and the
        # districts of the twelve that elect by district, drawn from each
        # place's own map where one can be drawn and the state's copy where it
        # cannot (sc/scripts/build_sc_city_wards.py). WARD_MAPS says which.
        "local-government": depth("city-ward"),
        # TIGER's unified tiling holds all 72 districts and the other two hold
        # none, measured in sc/CLAUDE.md, so one layer is the whole level.
        "school-district-boundaries": answers("school-district-unified"),
        # The Census's 299 county divisions, drawn live from TIGERweb with a
        # card saying no one is elected from them (2026-10-15).
        "subdivision-boundaries": answers("county-subdivision"),
        # The 16 judicial circuits of S.C. Code Section 14-5-610 (2026-10-16).
        # The General Assembly, not the voters, elects each circuit's judges,
        # for that circuit and from among its residents (S.C. Const. art. V,
        # sec. 13), and the circuit's voters elect its solicitor (Section
        # 1-7-310), so the circuit is the court's district even though no
        # judge faces its voters; the card says so. Adam was asked on
        # 2026-10-16 whether to draw it on that reading, and the default, to
        # draw it, stands until he says otherwise.
        "courts-by-district": answers("sc-circuit-court"),
        # SOUTH CAROLINA HAS NO SUB-COUNTY GENERAL-PURPOSE GOVERNMENT. All 299
        # county subdivisions TIGERweb carries for the state are census county
        # divisions (LSADC 22, FUNCSTAT S). Recorded in sc/CLAUDE.md.
        "sub-county-government": na(
            "South Carolina has no sub-county general-purpose government — "
            "outside a city or town limit the county governs. The 299 "
            "sub-county units the Census publishes for South Carolina are "
            "census county divisions: statistical areas, not governments."),
        # ANSWERED 2026-10-16: the Revenue and Fiscal Affairs Office's
        # statewide map draws the 383 districts of the 54 boards elected by
        # district and marks the other 18 school districts At Large
        # (sc/scripts/build_sc_school_board_districts.py). Who votes for each
        # seat is read from each board's own act; for 16 boards the act does
        # not say, which the card states (gap sc-school-board-who-votes).
        "school-boards-by-district": answers("school-board-district"),
        # The Revenue and Fiscal Affairs Office keeps the official maps of all
        # 2,315 precincts the General Assembly sets by act, and the app draws
        # them (2026-10-15).
        "precincts": answers("voting-precinct"),
        # ANSWERED 2026-10-16 ON THE COUNTY CARD, by Adam's choice of that day
        # ("Count them"): each county is one conservation district, so its five
        # commissioners are named on the County card from the Department of
        # Natural Resources' page for each district rather than drawn
        # (sc/scripts/build_sc_conservation_boards.py).
        "special-districts": answers("county"),
        # SHIPPED 2026-10-12: the Catawba Nation's reservation and its trust
        # land in York County, the only tribal land in the state, named with
        # the nation's executive committee.
        "tribal-government": answers("tribal-government"),
    },
    # Tennessee, added at its go-live with the national tier and the county
    # commission layer.
    "tn": {
        "us-house": answers("us-house"),
        "state-legislature": answers("tn-senate", "tn-house"),
        "county-boundaries": answers("county"),
        # Every county elects its legislative body from districts, and the
        # Comptroller publishes all 859 of them in one statewide layer; the
        # members are named county by county from each county's own pages.
        "county-government": depth("county-commissioner"),
        "municipal-boundaries": answers("municipality"),
        # ANSWERED 2026-10-16: the mayor and council of all 28 cities and towns
        # above 25,000 people, written down from each city's own pages and
        # proved against them (tn/scripts/build_tn_city_councils.py), and the
        # districts of nine of the thirteen that elect by district, drawn from
        # each city's own map (tn/scripts/build_tn_city_wards.py). Nashville's
        # council is named and drawn by the county commission layer. WARD_MAPS
        # says which.
        "local-government": depth("city-ward"),
        # All three tilings, because Tennessee uses all three: unified (127)
        # districts cover most of the state, and fifteen elementary districts
        # sit inside fifteen secondary ones. Recorded in tn/CLAUDE.md.
        "school-district-boundaries": answers(
            "school-district-unified", "school-district-elementary",
            "school-district-secondary"),
        # The 855 civil districts, drawn live from TIGERweb and titled "Civil
        # District N", with a card saying no one is elected to run one and that
        # the number is not a county commission district's (2026-10-15).
        "subdivision-boundaries": answers("county-subdivision"),
        # The 32 judicial districts (2026-10-16), whose voters elect the
        # circuit judges, chancellors and district attorney general, read from
        # the District Attorneys General Conference's county list and checked
        # against 31 district pages and the Comptroller's FY2019 map, because
        # the code's public copy is published by LexisNexis and the General
        # Assembly's site admits only named search engines and archives
        # (tn/scripts/build_tn_judicial_districts.py).
        "courts-by-district": answers("tn-judicial-district"),
        # TENNESSEE HAS NO SUB-COUNTY GENERAL-PURPOSE GOVERNMENT. All 855 county
        # subdivisions TIGERweb carries for the state are civil districts
        # (LSADC 28, FUNCSTAT N): legal areas nobody is elected to run.
        # Recorded in tn/CLAUDE.md with the method.
        "sub-county-government": na(
            "Tennessee has no sub-county general-purpose government — outside a "
            "city or town limit the county governs. The 855 sub-county units "
            "the Census publishes for Tennessee are civil districts, which the "
            "Census records as having no functioning government."),
        # PART DRAWN 2026-10-16: the 114 districts the boards of education of
        # eighteen counties are elected from, from the Comptroller of the
        # Treasury's map (tn/scripts/build_tn_school_board_districts.py). County
        # boards of education are elected from districts (Tenn. Code Ann.
        # 49-2-201, as quoted in Bradley County's private act), and the map
        # holds 18 of the 95 counties, so the level stays open on gap
        # tn-school-board-districts. The layer is named here so the
        # unclaimed-layer print does not list it.
        "school-boards-by-district": Entry("open", ("school-board-district",)),
        # The Comptroller of the Treasury's layer carries all 1,870 precincts the
        # county election commissions set, and the app draws them (2026-10-15).
        "precincts": answers("voting-precinct"),
        # The fourteen special school districts, whose voters elect their
        # boards, are drawn by the two school district layers and their boards
        # named on those cards from each district's own page (2026-10-26,
        # tn/scripts/build_tn_special_school_boards.py). Utility districts'
        # commissioners are elected by their customers, which Adam ruled are
        # "Not voters" (2026-10-26). Open on the soil and water conservation
        # districts: their supervisors are elected by the district's landowners
        # (Tenn. Code Ann. 43-14-202(6), as the Tennessee Farm Bureau quotes
        # it), which Adam ruled count as voters, noting that only landowners
        # vote ("Voters", 2026-10-26), and the state's list of them refuses
        # this project's reader (gap tn-conservation-boards).
        "special-districts": Entry("open", ("school-district-unified",
                                            "school-district-elementary")),
        # SHIPPED 2026-10-15: the one piece of tribal land in the state, the
        # Mississippi Band of Choctaw Indians' trust land near Henning, named
        # with the nation's Tribal Chief and Tribal Council.
        "tribal-government": answers("tribal-government"),
    },
    # Arkansas, added at its go-live with the national tier and the quorum
    # court layer.
    "ar": {
        "us-house": answers("us-house"),
        "state-legislature": answers("ar-senate", "ar-house"),
        "county-boundaries": answers("county"),
        # Every county elects a county judge and a quorum court of justices of
        # the peace, each from a district. The layer draws all 775 districts
        # from the state's mapping office, names every county judge, and names
        # a district's justice from the county's own numbered list or the 2024
        # results. Recorded in ar/CLAUDE.md.
        "county-government": depth("quorum-court"),
        "municipal-boundaries": answers("municipality"),
        # ANSWERED 2026-10-16: the mayor and council of all 19 cities above
        # 25,000 people, written down from each city's own pages and proved
        # against them (ar/scripts/build_ar_city_councils.py), and the wards of
        # the twelve that elect by ward, drawn from the state's map of municipal
        # wards (ar/scripts/build_ar_city_wards.py). WARD_MAPS says which.
        "local-government": depth("city-ward"),
        # TIGER's unified tiling holds all 234 districts and the other two hold
        # none, measured in ar/CLAUDE.md, so one layer is the whole level.
        "school-district-boundaries": answers("school-district-unified"),
        # The 820 townships of the state's own map (ar/data/app/ar-townships.json),
        # not the Census's, which disagrees with it about how many townships a
        # county has in 27 counties and, in the two checked, is the out-of-date
        # one (2026-10-15, ar/scripts/build_ar_townships.py).
        "subdivision-boundaries": answers("county-subdivision"),
        # The Court of Appeals' 7 districts and the 28 judicial circuits
        # (2026-10-16), both whole counties dissolved from the county fabric
        # (ar/scripts/build_ar_court_districts.py): each district's counties
        # from Act 1812 of 2003 as the state GIS office's metadata quotes it,
        # because the official Code is published only through LexisNexis, and
        # each circuit's from the Administrative Office of the Courts' circuit
        # judge directory. Both are held county by county to the state's own
        # court layers. The five circuits a federal court order divides into
        # election subdistricts are drawn whole, and their cards say so.
        "courts-by-district": answers("ar-court-of-appeals", "ar-circuit-court"),
        # ARKANSAS HAS NO SUB-COUNTY GENERAL-PURPOSE GOVERNMENT. All 1,051
        # county subdivisions TIGERweb carries for the state are townships and
        # districts with FUNCSTAT N, measured 2026-10-13. A township elects a
        # constable and has no governing body. Recorded in ar/CLAUDE.md.
        "sub-county-government": na(
            "Arkansas has no sub-county general-purpose government — outside a "
            "city or town limit the county governs. The 1,051 sub-county units "
            "the Census publishes for Arkansas are townships, which the Census "
            "records as having no functioning government."),
        # ANSWERED 2026-10-16: the GIS Office's statewide layer of school board
        # zones, compiled by the Secretary of State, draws 965 zones on the 176
        # boards that elect by zone (ar/scripts/build_ar_school_board_districts
        # .py). The layer's own description says the districts missing from it
        # elect their boards at large, and the eight boards moving to at large
        # seat by seat keep only the zones whose terms have not ended.
        "school-boards-by-district": answers("school-board-district"),
        # The Arkansas GIS Office's layer carries all 2,920 precincts as the
        # counties report them, and the app draws them (2026-10-15).
        "precincts": answers("voting-precinct"),
        # REOPENED 2026-10-21 under Adam's rule of that day, that a special
        # district whose board the voters elect answers this level only where
        # the card names the board ("Only ones with elected reps"; see the
        # done standard). It had counted as answered since 2026-10-16, when
        # the GIS Office's FIRE_DISTRICTS layer, the map state law has every
        # fire district file with it, shipped with 971 districts
        # (ar/scripts/build_ar_fire_districts.py). A fire protection district
        # formed under A.C.A. 14-284-201 et seq. has five commissioners elected
        # by its qualified electors (14-284-208), as Garland County's ordinance
        # 0-19-52 of 2019, converting the Fountain Lake district, sets out (read
        # 2026-10-21 from the county's own site, robots.txt read first), and the
        # card names nobody (gap ar-fire-district-boards). Not every district
        # on the map is that kind (the map's type codes are defined nowhere the
        # GIS Office publishes), but the ones that are elect their boards. The
        # layer is named here so the unclaimed-layer print does not list it.
        "special-districts": Entry("open", ("fire-district",)),
        # NO TRIBAL LAND IN ARKANSAS, measured 2026-10-15 with
        # validate_tribal_join's own queries: the reservation, trust-land and
        # state-reservation layers keep nothing inside the state, while the same
        # queries keep Tennessee's one known piece as a control. Two Oklahoma
        # Tribal Statistical Areas cross the line by a sliver; a statistical
        # area is drawn only in Oklahoma.
        "tribal-government": na(
            "Arkansas has no tribal land. The Census publishes no federal or "
            "state reservation and no off-reservation trust land in the state, "
            "measured 2026-10-15 with a control in Tennessee."),
    },
    # Mississippi, added at its go-live with the national tier, the
    # supervisor-district layer, the four courts and the Choctaw land.
    "ms": {
        "us-house": answers("us-house"),
        "state-legislature": answers("ms-senate", "ms-house"),
        "county-boundaries": answers("county"),
        # Every county elects a board of five supervisors, each from one of
        # the county's five districts, and the Secretary of State's directory
        # names all of them. The layer draws a county's districts only where
        # its current lines are confirmed (Adam, "Confirmed only",
        # 2026-10-15), so the other counties owe a map. Recorded in
        # ms/CLAUDE.md.
        "county-government": depth("county-supervisor"),
        "municipal-boundaries": answers("municipality"),
        # The 15 cities of 25,000 or more. The City card names the council of
        # 14 of them from each city's own website, and every one of the 14
        # elects by ward, so a city counts only where the City Ward layer
        # draws its wards: nine, each from a plan confirmed against the 2020
        # census. Greenville's site names nobody. Recorded in ms/CLAUDE.md.
        "local-government": depth("city-ward"),
        # TIGER's unified tiling holds all 137 districts and the other two hold
        # none, measured in ms/CLAUDE.md, so one layer is the whole level.
        "school-district-boundaries": answers("school-district-unified"),
        # MISSISSIPPI'S COUNTY SUBDIVISIONS ARE ITS SUPERVISOR DISTRICTS, so
        # this map is the supervisor-district layer's, and it is drawn only in
        # the counties whose current lines are confirmed. In 70 counties the
        # Census's own copy still carries the lines of its 2020 edition, which
        # in 64 of them are more than 10% out of balance on the 2020 blocks, so
        # it is not drawn instead (ms/CLAUDE.md). Open until every county is
        # drawn.
        "subdivision-boundaries": OPEN,
        # The Supreme Court, the Court of Appeals and the chancery and circuit
        # courts, each district a list of whole counties on the court's own
        # page or in the Code. Two parts are recorded as missing rather than
        # drawn: the ten counties the Court of Appeals splits by precinct, and
        # the parts of a district some chancery and circuit judges are elected
        # from. The justice courts, whose judges the directory lists by
        # district or post within a county, are not drawn.
        "courts-by-district": answers(
            "ms-supreme-court", "ms-court-of-appeals", "ms-chancery-court",
            "ms-circuit-court"),
        # MISSISSIPPI HAS NO SUB-COUNTY GENERAL-PURPOSE GOVERNMENT. All 410
        # county subdivisions the Census carries for the state are supervisor
        # districts with FUNCSTAT N. Recorded in ms/CLAUDE.md.
        "sub-county-government": na(
            "Mississippi has no sub-county general-purpose government — outside "
            "a city, town or village the county governs. The 410 sub-county "
            "units the Census publishes for Mississippi are its supervisor "
            "districts, which the Census records as having no functioning "
            "government."),
        "school-boards-by-district": OPEN,
        "precincts": OPEN,
        "special-districts": OPEN,
        # The Mississippi Band of Choctaw Indians' reservation and trust land,
        # named with the band's Tribal Chief and Tribal Council.
        "tribal-government": answers("tribal-government"),
    },
    # Louisiana, added at its go-live with the national tier, the parish
    # governing bodies, the towns' and school boards' officials and the four
    # nations' land.
    "la": {
        "us-house": answers("us-house"),
        "state-legislature": answers("la-senate", "la-house"),
        "county-boundaries": answers("county"),
        # Every parish's police jury, council or commission seats its members
        # by ward or district, and the Secretary of State's list names them.
        # The layer draws a parish's districts only where its current lines
        # are confirmed (Adam, "Confirmed only", 2026-10-20), so the other
        # parishes owe a map. Recorded in la/CLAUDE.md.
        "county-government": depth("parish-district"),
        "municipal-boundaries": answers("municipality"),
        # The 13 places of 25,000 or more. The City card names the mayor and
        # council of ten from the Secretary of State's list, and all ten seat
        # members by district, so a city counts only where its districts are
        # drawn: four by the City Council District layer, each from the city's
        # own map confirmed against the 2020 census
        # (la/scripts/build_la_city_wards.py, 2026-10-21), and six owed (gap
        # la-municipal-ward-lines). New Orleans, Baton Rouge and Houma are
        # governed by their parishes' bodies, which the Parish card names
        # (COUNTY_GOVERNED_UNITS), and the parish-district layer draws all
        # three parishes' districts. Recorded in la/CLAUDE.md.
        "local-government": depth("city-ward"),
        # TIGER's unified tiling holds all 69 districts and the other two hold
        # none, measured in la/CLAUDE.md, so one layer is the whole level.
        "school-district-boundaries": answers("school-district-unified"),
        # LOUISIANA'S COUNTY SUBDIVISIONS ARE THE DISTRICTS ITS PARISHES'
        # GOVERNING BODIES ARE ELECTED FROM, so this map is the parish-district
        # layer's, and it is drawn only in the eight parishes whose current
        # lines are confirmed: six from the Census's copy, which two
        # measurements confirm, and Orleans and East Baton Rouge from the
        # parish government's own map (2026-10-21). Elsewhere the Census's own
        # copy carries older lines, more than 10% out of balance on the 2020
        # blocks, so it is not drawn instead (la/CLAUDE.md). Open until every
        # parish is drawn.
        "subdivision-boundaries": OPEN,
        # ANSWERED 2026-10-21: the three courts whose judges Louisiana elects
        # by district, each drawn and its judges named from the Secretary of
        # State's list (la/scripts/build_la_court_districts.py,
        # build_la_judges.py): the Supreme Court's seven districts from the
        # Legislature's own map of Act 7 of 2024, and the 15 court of appeal
        # districts and 41 judicial districts, with Orleans Parish's own two
        # courts, from the laws that name their parishes. The election
        # sections some judges are elected from are not drawn (la/CLAUDE.md).
        "courts-by-district": answers("la-supreme-court", "la-court-of-appeal",
                                      "la-district-court"),
        # LOUISIANA HAS NO SUB-COUNTY GENERAL-PURPOSE GOVERNMENT. Every county
        # subdivision the Census carries outside Orleans is one of those
        # districts, at FUNCSTAT N, and Orleans's single one is at FUNCSTAT F,
        # the Census's code for a unit made only to fill its own geographic
        # hierarchy (measured 2026-10-20, la/CLAUDE.md).
        "sub-county-government": na(
            "Louisiana has no sub-county general-purpose government — outside "
            "a city, town or village the parish governs. The sub-county units "
            "the Census publishes for Louisiana are the districts its parishes' "
            "governing bodies are elected from, which the Census records as "
            "having no functioning government, and one for Orleans Parish, "
            "which it records as a placeholder made only to complete its own "
            "geography."),
        # Every school board's members are named on the School District card,
        # and nobody maps their election districts (gap
        # la-school-board-district-lines).
        "school-boards-by-district": OPEN,
        # The Legislature's statewide precinct file carries all 3,569
        # precincts in all 64 parishes, its edition of 27 January 2026, and
        # the app draws them (2026-10-21, la/scripts/build_la_precincts.py).
        "precincts": answers("voting-precinct"),
        # OPEN, by Adam's choice of 2026-10-21 ("Leave it open. ... Who the rep
        # is, is the whole point of the app"). Since that day the Parish card
        # lists the soil and water conservation district that covers the
        # parish, with its offices, from the Department of Agriculture and
        # Forestry's map of the 44 districts and its list of their offices
        # (la/scripts/build_la_conservation_districts.py). Each district is a
        # governmental subdivision of the state (La. R.S. 3:1208) run by five
        # supervisors, and no published list names them, so the card names
        # none (gap la-conservation-district-supervisors), and offices without
        # the people do not answer this level.
        "special-districts": OPEN,
        # SHIPPED 2026-10-21 (#1668): the land of Louisiana's four nations,
        # each named with its government, and the councils of three named from
        # the nations' own pages; the Coushatta Tribe's council is the narrower
        # gap la-tribal-government -- the Wisconsin and Michigan shape.
        "tribal-government": answers("tribal-government"),
    },
    # Missouri, added at its go-live with the national tier, every county's
    # commission or council from the Secretary of State's Missouri Roster (the
    # charter counties from their own pages), and the commission districts of
    # the counties whose lines are drawn.
    "mo": {
        "us-house": answers("us-house"),
        "state-legislature": answers("mo-senate", "mo-house"),
        "county-boundaries": answers("county"),
        # Every county's body seats members by district, so a county counts
        # only where the county-commissioner layer draws its districts: 28 at
        # go-live, each county's own lines (gap
        # mo-county-commission-district-lines carries the rest).
        "county-government": depth("county-commissioner"),
        "municipal-boundaries": answers("municipality"),
        # The twenty-seven cities of 25,000 or more name their mayor and
        # council or Board of Aldermen (mo/scripts/build_mo_city_councils.py,
        # since 2026-11-28), St. Louis's fourteen ward aldermen among them, and
        # the City Council District layer draws the wards of nineteen of the
        # twenty-four that elect by ward.
        "local-government": depth("city-ward"),
        "school-district-boundaries": answers("school-district-unified",
                                              "school-district-elementary"),
        "subdivision-boundaries": answers("county-subdivision"),
        # The Judicial Circuit layer draws Missouri's 46 judicial circuits of
        # whole counties (the city of St. Louis is its own) and names every
        # circuit's circuit judges (since 2026-11-28). Associate circuit judges
        # are not named.
        "courts-by-district": answers("mo-judicial-circuit"),
        # The 20 counties that adopted township organization (RSMo chapter 65)
        # elect township boards, 282 active townships, and nothing here names
        # them (gap mo-township-officers).
        "sub-county-government": OPEN,
        "school-boards-by-district": OPEN,
        # The Voting Precinct layer draws the precincts of 10 of the 114 counties and the
        # City of St. Louis (mo/scripts/build_mo_precincts.py, since 2026-11-29); the other
        # 104 publish none found or usable (gap mo-voting-precincts).
        "precincts": answers("voting-precinct"),
        "special-districts": OPEN,
        "tribal-government": na(
            "Missouri has no tribal land. The Census publishes no federal or "
            "state reservation and no off-reservation trust land in the state, "
            "measured 2026-10-21 with a control on the state's own code."),
    },
    "va": {
        "us-house": answers("us-house"),
        "state-legislature": answers("va-senate", "va-house"),
        "county-boundaries": answers("county"),
        # Every county's board of supervisors is named from the Department of
        # Elections' results, and every district a board is elected from is
        # drawn from the Department's precincts
        # (va/scripts/build_va_local_districts.py). The 38 independent cities
        # are scored under level 6 (INDEPENDENT_CITIES).
        "county-government": depth("supervisor-district"),
        "municipal-boundaries": answers("municipality"),
        # The 20 independent cities and two towns of 25,000 or more, read
        # from the same results (`va_place_units`). Hampton's, Roanoke's and
        # Staunton's councils and Leesburg's are not named, because the results
        # do not settle who sits (gap va-municipal-officeholders).
        "local-government": depth("supervisor-district", "municipality"),
        "school-district-boundaries": answers("school-district-unified",
                                              "school-district-elementary"),
        "subdivision-boundaries": answers("county-subdivision"),
        # Virginia's voters elect no judge. The General Assembly elects every
        # judge of every court (Constitution of Virginia, Article VI, section
        # 7), so no court has a district a voter chooses a judge from.
        "courts-by-district": na(
            "Virginia's voters elect no judge: the General Assembly elects the "
            "judges of every court (Constitution of Virginia, Article VI, "
            "section 7), so there is no district a voter elects a judge from."),
        # Measured 2026-10-31 on TIGERweb's county subdivisions, with
        # Illinois's townships (1,411 recorded as active governments) as the
        # control: Virginia's 513 subdivisions inside its counties are all
        # recorded as having no functioning government, and its other 38 are
        # the independent cities, each standing in for itself.
        "sub-county-government": na(
            "Virginia has no general-purpose government that divides a county. "
            "The 513 county subdivisions the Census publishes inside Virginia's "
            "counties are its magisterial and election districts, which the "
            "Census records as having no functioning government, and its other "
            "38 are the independent cities, which belong to no county. "
            "Virginia's towns do govern inside their counties, and they are "
            "municipalities, scored with the cities."),
        # Every elected school board's members are named from the same results
        # and every district a board is elected from is drawn.
        "school-boards-by-district": answers("school-board-district"),
        "precincts": answers("voting-precinct"),
        # ANSWERED ON THE COUNTY OR CITY CARD, the Kentucky, North Carolina and
        # South Carolina shape: each of the 47 soil and water conservation
        # districts is made of whole counties and cities, so its elected
        # directors are named on the County or City card from the Department
        # of Elections' results rather than drawn
        # (va/scripts/build_va_conservation_boards.py). It is the one kind of
        # special district whose board Virginia's voters elect.
        "special-districts": answers("county"),
        # The Pamunkey Indian Tribe's and the Mattaponi Tribe's land is drawn
        # and their councils named; for the Rappahannock Tribe the card names
        # the Chief and the Assistant Chief (gap va-tribal-government).
        "tribal-government": answers("tribal-government"),
    },
    # West Virginia, added at its go-live on 2026-11-10 with the national
    # tier, every county's commission and other elected officers from the
    # Secretary of State's directory of county officials, and Charleston's
    # wards and council.
    "wv": {
        "us-house": answers("us-house"),
        "state-legislature": answers("wv-senate", "wv-house"),
        "county-boundaries": answers("county"),
        # Every county's commission is elected by the whole county (three
        # members, five in Berkeley and Jefferson), so no county owes a map:
        # a seat elected countywide that must only LIVE in a magisterial
        # district is an at-large seat, the Indiana commissioners' shape.
        "county-government": depth(),
        "municipal-boundaries": answers("municipality"),
        # Charleston's council is named and its 20 wards drawn from the city's
        # own map (wv/scripts/build_wv_city_councils.py); Huntington's,
        # Morgantown's, Parkersburg's and Wheeling's are not named yet (gap
        # wv-municipal-officeholders).
        "local-government": depth("city-ward"),
        "school-district-boundaries": answers("school-district-unified"),
        "subdivision-boundaries": answers("county-subdivision"),
        # The Judicial Circuit layer draws West Virginia's 30 judicial circuits
        # of whole counties and names the circuit judges elected there (since
        # 2026-11-27). Family court judges and magistrates are not drawn or
        # named yet.
        "courts-by-district": answers("wv-judicial-circuit"),
        # Measured 2026-11-10 on TIGERweb's Census 2020 county subdivisions,
        # with Illinois as the control (1,412 active): all 228 of West
        # Virginia's are FUNCSTAT N. They are the counties' magisterial
        # districts, which the Magisterial District layer draws from the
        # state's own map, and a magisterial district elects nobody of its own.
        "sub-county-government": na(
            "West Virginia has no general-purpose government that divides a "
            "county. Its county subdivisions are the counties' magisterial "
            "districts, which elect nobody of their own and which the Census "
            "records as having no functioning government (all 228, measured "
            "2026-11-10)."),
        # A county board of education is elected by the whole county, no more
        # than two members from one magisterial district (W. Va. Code 18-5-1,
        # as wv/metro-worksheet.json records), so no board has a district a
        # voter elects a member from. The members are not named yet (gap
        # wv-school-board-members), which is the county tier's question.
        "school-boards-by-district": na(
            "West Virginia's county boards of education are elected by the "
            "whole county, no more than two members from one magisterial "
            "district (W. Va. Code 18-5-1), so there is no district a voter "
            "elects a member from."),
        "precincts": OPEN,
        "special-districts": OPEN,
        # NO TRIBAL LAND IN WEST VIRGINIA, measured 2026-11-10 with
        # scripts/tribal_areas.py --report: the reservation, trust-land and
        # state-reservation layers keep nothing inside the state, while the
        # same run keeps the Mississippi Choctaw trust land in Tennessee as a
        # control.
        "tribal-government": na(
            "West Virginia has no tribal land. The Census publishes no federal "
            "or state reservation and no off-reservation trust land in the "
            "state, measured 2026-11-10 with a control in Tennessee."),
    },
    # BATCH 1 OF THE STATE-LEVEL LAUNCH, scored at its go-live (2026-11-11).
    # Each answers the federal and legislative levels and the Census tilings;
    # no county, city or school official is named yet.
    "pa": {
        "us-house": answers("us-house"),
        "state-legislature": answers("pa-senate", "pa-house"),
        "county-boundaries": answers("county"),
        # Since 2026-11-28 the County card names the three commissioners of 58
        # counties from each county's own website, counted through
        # build_county_pages' pa_commissioners adapter. Columbia and Jefferson
        # name nobody (their websites give only surnames), and the seven home
        # rule counties' councils are named on the card but counted nowhere,
        # because five of them elect members by district and no council's
        # districts are drawn, so all nine stay open (gap pa-county-officials).
        "county-government": depth(),
        "municipal-boundaries": answers("municipality"),
        # Since 2026-11-28 the City, Borough or Township card names the mayor and
        # governing body of every municipality from the state's list of local
        # officials (pa/scripts/build_pa_municipal_officials.py; CITY_ROSTERS).
        # The list does not say which ward a member represents, and no ward is
        # drawn (gap pa-municipal-officeholders).
        "local-government": depth(),
        "school-district-boundaries": answers("school-district-unified"),
        # Pennsylvania's municipalities ARE its county subdivisions (TIGERweb layer 1),
        # so the municipality layer is this map.
        "subdivision-boundaries": answers("municipality"),
        # The Judicial District layer draws Pennsylvania's 60 judicial districts
        # of whole counties and names the Common Pleas judges the voters elect
        # there (since 2026-11-27). Magisterial district judges, elected by
        # magisterial district, are not drawn or named yet.
        "courts-by-district": answers("pa-judicial-district"),
        # Measured 2026-11-11 on TIGERweb: 1,543 of Pennsylvania's county
        # subdivisions are active townships, general-purpose governments the
        # municipality layer draws. Since 2026-11-28 its card names each
        # township's supervisors or commissioners from the state's list of local
        # officials (Cold Spring, an inactive government, has none).
        "sub-county-government": answers("municipality"),
        # Public School Code of 1949, section 303(b) (palegis.us, read
        # 2026-11-27): a board, or a quarter of the electors, may adopt a region
        # plan the court of common pleas approves, and then the directors who
        # reside in each region are elected by and from that region; a first
        # class A district's board (section 302.1) is elected by specified
        # districts, one member from each. Which districts use a region plan is
        # not measured; no region is drawn or director named yet.
        "school-boards-by-district": OPEN,
        # The Voting Precinct layer draws the precincts of 22 of the 67 counties
        # from each county's own layer (pa/scripts/build_pa_precincts.py, since
        # 2026-11-29); the other 45 publish none found or none this project may use (gap pa-precincts).
        "precincts": answers("voting-precinct"),
        "special-districts": OPEN,
        "tribal-government": na(
            "Pennsylvania has no tribal land. The Census publishes no federal or state "
            "reservation and no off-reservation trust land in the state, "
            "measured 2026-11-11 with scripts/tribal_areas.py --report, whose "
            "same-day runs kept 28 pieces in Arizona and 35 in Nevada."),
    },
    "nv": {
        "us-house": answers("us-house"),
        "state-legislature": answers("nv-senate", "nv-assembly"),
        "county-boundaries": answers("county"),
        # Every county's board of county commissioners but Carson City's
        # (named on the City card) is named on the County card from the
        # county's own page (nv/scripts/build_nv_county_commissioners.py,
        # since 2026-11-30). Clark and Washoe elect by district, Clark's drawn
        # on the County Commission District layer since 2026-12-03, and ten
        # counties' pages do not say how they elect (_council_maps_owed; gap
        # nv-commission-district-maps).
        "county-government": depth(),
        "municipal-boundaries": answers("municipality"),
        # Las Vegas, Henderson, Reno, North Las Vegas, Sparks and Carson City,
        # the six cities of 25,000 or more, name their mayor and council
        # (nv/scripts/build_nv_city_councils.py, since 2026-11-28), and the
        # City Council District layer draws the first five cities' wards.
        # Carson City elects at large.
        "local-government": depth("city-ward"),
        "school-district-boundaries": answers("school-district-unified"),
        # Measured 2026-11-11 on TIGERweb's county subdivisions, with Illinois
        # as the control (1,411 active of 1,695): all 71 of Nevada's are census
        # county divisions (FUNCSTAT S), statistical areas that govern nobody.
        # The Census County Division layer draws all 71 of Nevada's county
        # subdivisions from TIGERweb's layer 1, mirrored into a tile archive,
        # and its card says they govern nobody (since 2026-11-27).
        "subdivision-boundaries": answers("county-subdivision"),
        "sub-county-government": na(
            "Nevada has no sub-county general-purpose government — outside a city "
            "or town limit the county governs. The 71 sub-county units the "
            "Census publishes for Nevada are census county divisions: statistical "
            "areas, not governments (measured 2026-11-11)."),
        # The Judicial District layer draws Nevada's 11 judicial districts of
        # whole counties and names the district judges elected there (since
        # 2026-11-27). Justices of the peace, elected by township, are not
        # drawn or named yet.
        "courts-by-district": answers("nv-judicial-district"),
        # The Clark County and Washoe County school boards elect trustees from
        # districts; no district is drawn or trustee named yet.
        "school-boards-by-district": OPEN,
        # The Voting Precinct layer draws all 1,855 precincts from the Secretary
        # of State's map of the precincts for 2026
        # (nv/scripts/build_nv_precincts.py, since 2026-11-29).
        "precincts": answers("voting-precinct"),
        "special-districts": OPEN,
        # Drawn 2026-11-12: all 35 pieces the Census keeps in Nevada (27
        # reservations and 8 off-reservation trust lands), each named with its
        # government -- 20 nations, the Fort Mojave and Timbisha Shoshone seated
        # in California and the Goshute in Utah among them, and eight the Bureau
        # lists with no office town, seated from their own sites by Adam's
        # choice of that day. Since 2026-11-13 the councils of 11 of the 20
        # nations are named from each nation's own page, two of them with the
        # card saying which seats the page leaves out, and since 2026-11-25 a
        # twelfth (Summit Lake), read once by hand in a web browser; each of
        # the other eight says why it names nobody (gap nv-tribal-government).
        "tribal-government": answers("tribal-government"),
    },
    "az": {
        "us-house": answers("us-house"),
        "state-legislature": answers("az-senate", "az-house"),
        "county-boundaries": answers("county"),
        # Since 2026-11-28 the County card names the board of supervisors
        # from each county's own website, counted through build_county_pages'
        # az_supervisors adapter: 14 counties since 2026-12-06 (Greenlee's site
        # answers again), seat by seat. La Paz names nobody, so the level stays
        # open (gap az-county-officials). Every supervisor is elected by one
        # district (Arizona Revised Statutes 11-213), drawn on the County
        # Supervisor District layer in nine counties since 2026-12-06
        # (az/scripts/build_az_supervisor_districts.py says why the others are
        # not).
        "county-government": depth(),
        "municipal-boundaries": answers("municipality"),
        # The thirty-one cities and towns of 25,000 or more name their mayor
        # and council (az/scripts/build_az_city_councils.py, since
        # 2026-11-28), and the City Council District layer draws the districts
        # of all six whose seats a district's own voters elect.
        "local-government": depth("city-ward"),
        "school-district-boundaries": answers(
            "school-district-unified", "school-district-elementary",
            "school-district-secondary"),
        # Measured 2026-11-11 on TIGERweb's county subdivisions, with Illinois
        # as the control (1,411 active of 1,695): all 80 of Arizona's are census
        # county divisions (FUNCSTAT S), statistical areas that govern nobody.
        # The Census County Division layer draws all 80 of Arizona's county
        # subdivisions from TIGERweb's layer 1, mirrored into a tile archive,
        # and its card says they govern nobody (since 2026-11-27).
        "subdivision-boundaries": answers("county-subdivision"),
        "sub-county-government": na(
            "Arizona has no sub-county general-purpose government — outside a city "
            "or town limit the county governs. The 80 sub-county units the "
            "Census publishes for Arizona are census county divisions: statistical "
            "areas, not governments (measured 2026-11-11)."),
        # Justices of the peace are elected by precinct, and superior court
        # judges by county outside the counties that use merit retention;
        # neither is drawn or named yet.
        "courts-by-district": OPEN,
        # A.R.S. 15-431(A) (azleg.gov, read 2026-11-27): a district of 1,000 or
        # more pupils, a quarter or more of them minority students, may vote to
        # elect its board from single-member districts; boards are otherwise
        # elected at large. Which districts have done so is not measured; no
        # board district is drawn or member named yet.
        "school-boards-by-district": OPEN,
        # The Voting Precinct layer draws the precincts of 10 of the 15 counties
        # from each county's own layer (az/scripts/build_az_precincts.py, since
        # 2026-11-29); Pinal, Yuma, Apache, Santa Cruz and La Paz publish none
        # found (gap az-precincts).
        "precincts": answers("voting-precinct"),
        "special-districts": OPEN,
        # Drawn 2026-11-12: all 28 pieces the Census keeps in Arizona (21
        # reservations and 7 off-reservation trust lands), each named with its
        # government -- 21 nations, the Fort Mojave and Quechan seated in
        # California and the Zuni in New Mexico among them. Since 2026-11-13 the
        # councils of 15 of the 21 nations are named from each nation's own
        # page, two of them with the card saying which seat the page leaves
        # out; each of the other six says why it names nobody
        # (gap az-tribal-government).
        "tribal-government": answers("tribal-government"),
    },
    "nj": {
        "us-house": answers("us-house"),
        "state-legislature": answers("nj-senate", "nj-assembly"),
        "county-boundaries": answers("county"),
        # No county governing body is named yet (the state-level launch names
        # the legislature first, Adam's plan of 2026-11-10).
        "county-government": depth(),
        "municipal-boundaries": answers("municipality"),
        # No city council is named yet.
        "local-government": depth(),
        "school-district-boundaries": answers(
            "school-district-unified", "school-district-elementary",
            "school-district-secondary"),
        # New Jersey's municipalities ARE its county subdivisions (TIGERweb layer 1),
        # so the municipality layer is this map.
        "subdivision-boundaries": answers("municipality"),
        # New Jersey elects no judge: the Governor nominates and appoints them
        # with the Senate's consent (N.J. Const. art. VI, sec. VI), not
        # re-read for this change.
        "courts-by-district": na(
            "New Jersey elects no judge. Its judges are nominated and appointed "
            "by the Governor with the Senate's consent (N.J. Const. art. VI, "
            "sec. VI), so there is no district a voter elects a judge from."),
        # Measured 2026-11-11 on TIGERweb: 240 of New Jersey's county
        # subdivisions are active townships, municipalities the municipality
        # layer draws and whose governing bodies it does not name.
        "sub-county-government": OPEN,
        "school-boards-by-district": UNSETTLED,
        "precincts": OPEN,
        "special-districts": OPEN,
        "tribal-government": na(
            "New Jersey has no tribal land. The Census publishes no federal or state "
            "reservation and no off-reservation trust land in the state, "
            "measured 2026-11-11 with scripts/tribal_areas.py --report, whose "
            "same-day runs kept 28 pieces in Arizona and 35 in Nevada."),
    },
    "nh": {
        "us-house": answers("us-house"),
        "state-legislature": answers("nh-senate", "nh-house"),
        "county-boundaries": answers("county"),
        # No county governing body is named yet (the state-level launch names
        # the legislature first, Adam's plan of 2026-11-10).
        "county-government": depth(),
        "municipal-boundaries": answers("municipality"),
        # No city council is named yet.
        "local-government": depth(),
        "school-district-boundaries": answers(
            "school-district-unified", "school-district-elementary",
            "school-district-secondary"),
        # New Hampshire's municipalities ARE its county subdivisions (TIGERweb layer 1),
        # so the municipality layer is this map.
        "subdivision-boundaries": answers("municipality"),
        # New Hampshire elects no judge: the Governor and Executive Council
        # nominate and appoint them (N.H. Const. pt. II, art. 46), not re-read
        # for this change.
        "courts-by-district": na(
            "New Hampshire elects no judge. Its judges are nominated and "
            "appointed by the Governor and the Executive Council (N.H. Const. "
            "pt. II, art. 46), so there is no district a voter elects a judge "
            "from."),
        # Measured 2026-11-11 on TIGERweb: 221 of New Hampshire's county
        # subdivisions are active towns, general-purpose governments the City
        # or Town layer draws and whose select boards it does not name.
        "sub-county-government": OPEN,
        "school-boards-by-district": UNSETTLED,
        "precincts": OPEN,
        "special-districts": OPEN,
        "tribal-government": na(
            "New Hampshire has no tribal land. The Census publishes no federal or state "
            "reservation and no off-reservation trust land in the state, "
            "measured 2026-11-11 with scripts/tribal_areas.py --report, whose "
            "same-day runs kept 28 pieces in Arizona and 35 in Nevada."),
    },
    "tx": {
        "us-house": answers("us-house"),
        "state-legislature": answers("tx-senate", "tx-house"),
        "county-boundaries": answers("county"),
        # Since 2026-11-16 the County card names each county's judge, one of
        # the commissioners court's five members, from the Office of Court
        # Administration's judicial directory, and since 2026-11-17 the four
        # commissioners of the largest counties whose own sites are read.
        # The count here is read through the county-page adapters, and since
        # 2026-11-17 (Adam's "merge") each county whose commissioners are read
        # has a page, so those counties count and the rest do not.
        "county-government": depth(),
        "municipal-boundaries": answers("municipality"),
        # The 119 cities and towns of 25,000 or more name their mayor and
        # council (tx/scripts/build_tx_city_councils.py, since 2026-11-29), and
        # the City Council District layer draws the districts of 45 of the 63
        # whose seats a district's own voters elect.
        "local-government": depth("city-ward"),
        "school-district-boundaries": answers(
            "school-district-unified", "school-district-elementary",
            "school-district-secondary"),
        # Measured 2026-11-11 on TIGERweb's county subdivisions, with Illinois
        # as the control (1,411 active of 1,695): all 862 of Texas's are census
        # county divisions (FUNCSTAT S), statistical areas that govern nobody.
        # The Census County Division layer draws all 862 of Texas's county
        # subdivisions from TIGERweb's layer 1, mirrored into a tile archive,
        # and its card says they govern nobody (since 2026-11-27).
        "subdivision-boundaries": answers("county-subdivision"),
        "sub-county-government": na(
            "Texas has no sub-county general-purpose government — outside a "
            "city, town or village the county governs. The 862 sub-county units "
            "the Census publishes for Texas are census county divisions: "
            "statistical areas, not governments (measured 2026-11-11)."),
        # The Court of Appeals District layer draws Texas's 15 courts of appeals
        # districts of whole counties, the overlapping ones as shared pieces,
        # and names every court's justices (since 2026-11-28). District, county-
        # court-at-law and justice of the peace judges are elected too and are
        # not drawn or named.
        "courts-by-district": answers("tx-court-of-appeals"),
        # Several large independent school districts elect trustees from
        # single-member districts; no trustee district is drawn yet.
        "school-boards-by-district": OPEN,
        "precincts": OPEN,
        "special-districts": OPEN,
        # SHIPPED 2026-11-12: the 3 reservations and 3 trust lands the Census
        # keeps in Texas (the Alabama-Coushatta, the Kickapoo Traditional Tribe
        # and Ysleta del Sur Pueblo), each named with its government, and all
        # three councils named from the nations' own pages.
        "tribal-government": answers("tribal-government"),
    },
    "fl": {
        "us-house": answers("us-house"),
        "state-legislature": answers("fl-senate", "fl-house"),
        "county-boundaries": answers("county"),
        # Since 2026-11-28 the County card names the governing board of 62
        # counties from each county's own website (Brevard's and Seminole's
        # from their supervisor of elections), counted through
        # build_county_pages' fl_commissioners adapter. Orange names the board
        # sworn in on 8 December 2026 (re-read 2026-12-09), and Baker, Broward,
        # Dixie and Union name nobody. Many counties elect commissioners by
        # district (Florida Statutes, section 124.011) and no commission
        # district is drawn, so the level stays open (gap fl-county-officials).
        "county-government": depth(),
        "municipal-boundaries": answers("municipality"),
        # The 103 cities, towns and villages of 25,000 or more name their mayor
        # and council (fl/scripts/build_fl_city_councils.py, since 2026-11-29),
        # and the City Council District layer draws the districts of 24 of the
        # 31 whose seats a district's own voters elect.
        "local-government": depth("city-ward"),
        # Florida's constitution makes each county one school district, and
        # TIGER carries the 67 as unified districts and nothing else.
        "school-district-boundaries": answers("school-district-unified"),
        # Measured 2026-11-11 on TIGERweb's county subdivisions, with Illinois
        # as the control (1,411 active of 1,695): all 316 of Florida's are
        # census county divisions (FUNCSTAT S), statistical areas that govern
        # nobody.
        # The Census County Division layer draws all 316 of Florida's county
        # subdivisions from TIGERweb's layer 1, mirrored into a tile archive,
        # and its card says they govern nobody (since 2026-11-27).
        "subdivision-boundaries": answers("county-subdivision"),
        "sub-county-government": na(
            "Florida has no sub-county general-purpose government — outside a "
            "city, town or village the county governs. The 316 sub-county units "
            "the Census publishes for Florida are census county divisions: "
            "statistical areas, not governments (measured 2026-11-11)."),
        # The Judicial Circuit layer draws Florida's 20 judicial circuits of
        # whole counties and names the circuit judges of sixteen of them (since
        # 2026-11-27); the other four circuits' sites do not say which judges
        # are circuit judges, or refuse this client. County judges are elected
        # by county, whose ground the County map draws, and are not named.
        "courts-by-district": answers("fl-judicial-circuit"),
        # School board members are elected from residence districts; no
        # school board district is drawn yet.
        "school-boards-by-district": OPEN,
        # The Voting Precinct layer draws the precincts of 15 of the 67 counties
        # from each county's own layer (fl/scripts/build_fl_precincts.py, since
        # 2026-11-29); the other 52 publish none found (gap fl-precincts).
        "precincts": answers("voting-precinct"),
        "special-districts": OPEN,
        # SHIPPED 2026-11-12: the 7 reservations and 4 trust lands the Census
        # keeps in Florida, each named with its government, and the Seminole
        # Tribe of Florida's council named from its own page, and since
        # 2026-11-25 the Poarch Band's, read once by hand in a web browser
        # because its site answers this project with a challenge page; the
        # Miccosukee's council is the narrower gap fl-tribal-government (its
        # site gives nothing of its government) -- the Louisiana shape.
        "tribal-government": answers("tribal-government"),
    },
    "oh": {
        "us-house": answers("us-house"),
        "state-legislature": answers("oh-senate", "oh-house"),
        "county-boundaries": answers("county"),
        # Since 2026-11-27 the County card names the three commissioners of 83
        # counties from each county's own website, counted through
        # build_county_pages' oh_commissioners adapter. Ashland, Holmes and
        # Lawrence name nobody, and Cuyahoga's and Summit's charter councils are
        # elected mostly by district and not drawn, so all five stay open (gap
        # oh-county-officials).
        "county-government": depth(),
        "municipal-boundaries": answers("municipality"),
        # No city or village council is named yet.
        "local-government": depth(),
        # TIGER carries Ohio's 612 school districts as unified districts and
        # nothing on its elementary or secondary layers (measured 2026-11-11).
        "school-district-boundaries": answers("school-district-unified"),
        # Measured 2026-11-11 on TIGERweb's county subdivisions: 1,308 of
        # Ohio's are active townships (LSADC 44, FUNCSTAT A), general-purpose
        # governments each electing three trustees and a fiscal officer, and
        # no township layer is drawn yet (gap oh-townships).
        # The Township or City layer draws all of Ohio's county subdivisions
        # from TIGERweb's layer 1, mirrored into a tile archive, and states each
        # one's functional status in the Census's own terms (since 2026-11-27).
        "subdivision-boundaries": answers("county-subdivision"),
        # The active townships are drawn and their officers are not named (gap
        # oh-townships), so this level stays open.
        "sub-county-government": OPEN,
        # Common pleas judges are elected by county and court of appeals
        # judges by appellate district; neither is drawn or named yet.
        # Ohio elects its court of appeals judges by appellate district (Ohio
        # Constitution, Article IV, section 6(A)(2)). The 12 districts and their
        # judges were read 2026-11-27 from the Supreme Court of Ohio
        # (scripts/build_state_courts.py). Common pleas judges are elected by
        # county and are not named yet.
        "courts-by-district": answers("oh-court-of-appeals"),
        # Whether any board elects its members by district has not been
        # measured for Ohio.
        "school-boards-by-district": UNSETTLED,
        "precincts": OPEN,
        "special-districts": OPEN,
        "tribal-government": na(
            "Ohio has no tribal land. The Census publishes no federal or state "
            "reservation and no off-reservation trust land in the state, "
            "measured 2026-11-11 with scripts/tribal_areas.py --report."),
    },
    "wa": {
        "us-house": answers("us-house"),
        "state-legislature": answers("wa-senate", "wa-house"),
        "county-boundaries": answers("county"),
        # No county governing body is named yet (the state-level launch names
        # the legislature first, Adam's plan of 2026-11-10).
        "county-government": depth(),
        "municipal-boundaries": answers("municipality"),
        # The forty-five cities of 25,000 or more name their mayor and council
        # (wa/scripts/build_wa_city_councils.py, since 2026-11-28), and the
        # City Council District layer draws the districts of eight of the ten
        # whose seats a district's own voters elect.
        "local-government": depth("city-ward"),
        # TIGER carries Washington's 295 school districts as unified districts
        # and nothing on its elementary or secondary layers (measured 2026-11-11).
        "school-district-boundaries": answers("school-district-unified"),
        # Measured 2026-11-11 on TIGERweb's county subdivisions, with Illinois
        # as the control (1,411 active of 1,695): all 242 of Washington's are
        # census county divisions (FUNCSTAT S), statistical areas that govern
        # nobody.
        # The Census County Division layer draws all 242 of Washington's county
        # subdivisions from TIGERweb's layer 1, mirrored into a tile archive,
        # and its card says they govern nobody (since 2026-11-27).
        "subdivision-boundaries": answers("county-subdivision"),
        "sub-county-government": na(
            "Washington has no sub-county general-purpose government — outside a "
            "city or town limit the county governs. The 242 sub-county units the "
            "Census publishes for Washington are census county divisions: "
            "statistical areas, not governments (measured 2026-11-11)."),
        # The Superior Court layer draws Washington's 32 superior courts of
        # whole counties and names the judges each court's voters elect (since
        # 2026-11-27).
        "courts-by-district": answers("wa-superior-court"),
        # RCW 28A.343.030 (read 2026-11-27): a district's director districts are
        # a residency rule, and the whole district elects each director; RCW
        # 29A.92.040, the Washington Voting Rights Act, lets a district adopt
        # district-based elections. Which districts have done so is not
        # measured; no director district is drawn or director named yet.
        "school-boards-by-district": OPEN,
        # The Voting Precinct layer draws all 8,117 precincts with a shape from the
        # Secretary of State's statewide precinct file for the 2026 general
        # election (wa/scripts/build_wa_precincts.py, since 2026-11-29).
        "precincts": answers("voting-precinct"),
        "special-districts": OPEN,
        # Drawn 2026-11-12: all 50 pieces the Census keeps in Washington (28
        # reservations and 22 off-reservation trust lands), each named with its
        # government -- 29 nations, the Umatilla seated in Oregon among them.
        # Since 2026-11-13 the councils of 20 of the 29 nations are named from
        # each nation's own page, and since 2026-11-25 five more, read once by
        # hand in a web browser; each of the other four says why it names
        # nobody (gap wa-tribal-government).
        "tribal-government": answers("tribal-government"),
    },
    # BATCH 3 OF THE STATE-LEVEL LAUNCH, added at its go-live (2026-11-12).
    "ma": {
        "us-house": answers("us-house"),
        "state-legislature": answers("ma-senate", "ma-house"),
        "county-boundaries": answers("county"),
        # No county official is named yet. Eight of the fourteen counties have
        # had no county government since 1997-2000; their voters still elect a
        # sheriff and registers of deeds (gap ma-county-officials).
        "county-government": depth(),
        "municipal-boundaries": answers("municipality"),
        # No city or town council is named yet.
        "local-government": depth(),
        "school-district-boundaries": answers(
            "school-district-unified", "school-district-elementary",
            "school-district-secondary"),
        # Massachusetts's cities and towns ARE its county subdivisions (TIGERweb
        # layer 22), so the City or Town layer is this map.
        "subdivision-boundaries": answers("municipality"),
        # Massachusetts elects no judge: the Governor nominates and appoints
        # them with the consent of the Governor's Council (Mass. Const. pt. 2,
        # c. 2, s. 1, art. 9), not re-read for this change.
        "courts-by-district": na(
            "Massachusetts elects no judge. Its judges are nominated and "
            "appointed by the Governor with the consent of the Governor's "
            "Council, so there is no district a voter elects a judge from."),
        # Measured 2026-11-12 on TIGERweb: 293 of Massachusetts's county
        # subdivisions are active towns, general-purpose governments the City or
        # Town layer draws and whose select boards it does not name.
        "sub-county-government": OPEN,
        "school-boards-by-district": UNSETTLED,
        "precincts": OPEN,
        "special-districts": OPEN,
        # Measured 2026-11-12 with scripts/tribal_areas.py --report Massachusetts: the Census keeps two trust
        # lands (the Wampanoag Tribe of Gay Head (Aquinnah)'s and the Mashpee
        # Wampanoag's) and one state reservation (Hassanamisco). All three are
        # drawn since 2026-11-13, the reservation joined to the tribe the
        # Commonwealth recognizes under Executive Order 126 of 1976, and no
        # council is named yet (gap ma-tribal-government).
        "tribal-government": answers("tribal-government"),
    },
    "co": {
        "us-house": answers("us-house"),
        "state-legislature": answers("co-senate", "co-house"),
        "county-boundaries": answers("county"),
        # Every county's board of commissioners but Denver's and Broomfield's
        # (each a city and county with a council the City card names) is named
        # on the County card from the county's own page, Cheyenne's from the
        # Secretary of State's directory (co/scripts/build_co_county_commissioners.py,
        # since 2026-12-01). El Paso, Arapahoe and Weld elect by district,
        # drawn on the County Commission District layer since 2026-12-03
        # (_council_maps_owed; gap co-commission-district-maps).
        "county-government": depth(),
        "municipal-boundaries": answers("municipality"),
        # The twenty-eight cities and towns of 25,000 or more name their mayor
        # and council (co/scripts/build_co_city_councils.py, since
        # 2026-11-28), Denver's and Broomfield's among them, and the City
        # Council District layer draws the districts and wards of nineteen of
        # the twenty-three that elect by ward or district.
        "local-government": depth("city-ward"),
        # TIGER carries Colorado's 178 school districts as unified districts and
        # nothing on its elementary or secondary layers (measured 2026-11-12).
        "school-district-boundaries": answers("school-district-unified"),
        # Measured 2026-11-12 on TIGERweb's current county subdivisions, with
        # Illinois as the control (1,411 active of 1,695): all 209 of Colorado's are
        # census county divisions (FUNCSTAT S), statistical areas that govern
        # nobody.
        # The Census County Division layer draws all 209 of Colorado's county
        # subdivisions from TIGERweb's layer 1, mirrored into a tile archive,
        # and its card says they govern nobody (since 2026-11-27).
        "subdivision-boundaries": answers("county-subdivision"),
        "sub-county-government": na(
            "Colorado has no sub-county general-purpose government — outside a "
            "city or town the county governs. The 209 sub-county units the Census "
            "publishes for Colorado are census county divisions: statistical areas, "
            "not governments (measured 2026-11-12)."),
        # The Judicial District layer draws Colorado's 23 judicial districts of
        # whole counties and names the district judges each district's voters
        # retain (since 2026-11-27).
        "courts-by-district": answers("co-judicial-district"),
        # C.R.S. 22-31-105(1)(b) and 22-31-131(1.5)(b)(I) (Colorado Revised
        # Statutes 2024, read 2026-11-27): Denver Public Schools elects five of
        # its seven directors from director districts, each voted on only by
        # that district's electors; under 22-31-105(6.5) any other district may
        # put such a plan to its voters. No director district is drawn or
        # director named yet.
        "school-boards-by-district": OPEN,
        # The Voting Precinct layer draws the precincts of 19 of the 64 counties
        # from each county's own layer (co/scripts/build_co_precincts.py, since
        # 2026-11-29); the other 45 publish none found or none this project may read (gap co-precincts).
        "precincts": answers("voting-precinct"),
        "special-districts": OPEN,
        # Measured 2026-11-12 with scripts/tribal_areas.py --report Colorado: the Census keeps two
        # reservations in Colorado (Southern Ute and Ute Mountain),
        # drawn since 2026-11-13, the Ute Mountain whole across the state line;
        # no council is named yet (gap co-tribal-government).
        "tribal-government": answers("tribal-government"),
    },
    "md": {
        "us-house": answers("us-house"),
        "state-legislature": answers("md-senate", "md-house"),
        "county-boundaries": answers("county"),
        # Every county's council or board of commissioners is named on the
        # County card from the county's own page or the Maryland State
        # Archives (md/scripts/build_md_county_commissioners.py, since
        # 2026-12-08). Most counties elect some seats by district, or their
        # sources do not say, and none is drawn (_council_maps_owed; gap
        # md-county-officials). Baltimore City is scored under level 6
        # (INDEPENDENT_CITIES).
        "county-government": depth(),
        "municipal-boundaries": answers("municipality"),
        # The ten cities of 25,000 or more name their mayor and council,
        # Baltimore's among them (md/scripts/build_md_city_councils.py, since
        # 2026-11-28), and the City Council District layer draws the districts
        # or wards of six of them; Frederick's are not drawn.
        "local-government": depth("city-ward"),
        # TIGER carries Maryland's 24 school districts as unified districts and
        # nothing on its elementary or secondary layers (measured 2026-11-12).
        "school-district-boundaries": answers("school-district-unified"),
        # Measured 2026-11-12 on TIGERweb's current county subdivisions: 289 of
        # Maryland's 290 are its counties' election districts, every one
        # non-functioning (FUNCSTAT N), and the 290th is Baltimore City, which
        # is counted as a place.
        # The Election District layer draws all 290 of Maryland's county
        # subdivisions from TIGERweb's layer 1, mirrored into a tile archive,
        # and its card says they govern nobody (since 2026-11-27).
        "subdivision-boundaries": answers("county-subdivision"),
        "sub-county-government": na(
            "Maryland has no sub-county general-purpose government — outside a "
            "city or town the county governs. Its county subdivisions are its "
            "counties' election districts, which the Census marks "
            "non-functioning (measured 2026-11-12)."),
        # The Appellate Circuit layer draws Maryland's 7 appellate judicial
        # circuits and names the justice of the Supreme Court of Maryland and
        # the Appellate Court judge each circuit's voters retain (since
        # 2026-11-27). Circuit court judges are elected by county, whose ground
        # the County map draws, and are not named.
        "courts-by-district": answers("md-appellate-circuit"),
        # Education Article (mgaleg.maryland.gov, read 2026-11-27): Prince
        # George's County's board members are elected by the voters of each of
        # nine school board districts (section 3-1002), and Baltimore County's
        # by the voters of each of seven councilmanic districts (section
        # 3-2B-01). The other counties' sections are not read. No board district
        # is drawn or member named yet.
        "school-boards-by-district": OPEN,
        # The Voting Precinct layer draws all 2,040 precincts from Maryland
        # Precincts 2026, the layer the Department of Planning builds from the
        # maps the State Board of Elections collects from each county
        # (md/scripts/build_md_precincts.py, since 2026-11-29).
        "precincts": answers("voting-precinct"),
        "special-districts": OPEN,
        "tribal-government": na(
            "Maryland has no tribal land. The Census publishes no federal or "
            "state reservation and no off-reservation trust land in the state, "
            "measured 2026-11-12 with scripts/tribal_areas.py --report, whose "
            "same-day runs kept land in the seven other states of its batch."),
    },
    "al": {
        "us-house": answers("us-house"),
        "state-legislature": answers("al-senate", "al-house"),
        "county-boundaries": answers("county"),
        # Every county's commission is named on the County card, from the
        # county's own page where one could be read and from the Secretary of
        # State's precinct results elsewhere (al/scripts/build_al_county_commissioners.py,
        # since 2026-12-01). Who elects each seat was measured from the
        # results; ten counties elect every district seat countywide and
        # Chilton all seven; the six that elect by district are drawn on the
        # County Commission District layer (_council_maps_owed; gap
        # al-commission-district-maps).
        "county-government": depth(),
        "municipal-boundaries": answers("municipality"),
        # The twenty-four cities of 25,000 or more name their mayor and
        # council (al/scripts/build_al_city_councils.py, since 2026-11-28), and
        # the City Council District layer draws the districts of fourteen of
        # the twenty-one that elect by district.
        "local-government": depth("city-ward"),
        # TIGER carries Alabama's 141 school districts as unified districts and
        # nothing on its elementary or secondary layers (measured 2026-11-12).
        "school-district-boundaries": answers("school-district-unified"),
        # Measured 2026-11-12 on TIGERweb's current county subdivisions, with
        # Illinois as the control (1,411 active of 1,695): all 390 of Alabama's are
        # census county divisions (FUNCSTAT S), statistical areas that govern
        # nobody.
        # The Census County Division layer draws all 390 of Alabama's county
        # subdivisions from TIGERweb's layer 1, mirrored into a tile archive,
        # and its card says they govern nobody (since 2026-11-27).
        "subdivision-boundaries": answers("county-subdivision"),
        "sub-county-government": na(
            "Alabama has no sub-county general-purpose government — outside a "
            "city or town the county governs. The 390 sub-county units the Census "
            "publishes for Alabama are census county divisions: statistical areas, "
            "not governments (measured 2026-11-12)."),
        # The Judicial Circuit layer draws Alabama's 41 judicial circuits of
        # whole counties and names the circuit judges elected there (since
        # 2026-11-27). District and probate judges are not drawn or named yet.
        "courts-by-district": answers("al-judicial-circuit"),
        # Code of Alabama 16-8-1(b) (read 2026-11-27 through the Legislature's
        # code page): unless another law provides otherwise, a county board of
        # education may establish five or seven single-member election
        # districts, one member elected from each. City boards and local acts
        # are not read. No board district is drawn or member named yet.
        "school-boards-by-district": OPEN,
        # The Voting Precinct layer draws the precincts of 11 of the 67 counties
        # (al/scripts/build_al_precincts.py, since 2026-11-29); the other 56 publish
        # none found or readable (gap al-precincts).
        "precincts": answers("voting-precinct"),
        "special-districts": OPEN,
        # Measured 2026-11-12 with scripts/tribal_areas.py --report Alabama: the Census keeps the Poarch Band of
        # Creek Indians' reservation and trust land and one state reservation
        # (MOWA Choctaw),
        # drawn since 2026-11-13, the MOWA Band named from the Alabama Indian
        # Affairs Commission's list; since 2026-11-25 the Poarch Band's council
        # is named, read once by hand in a web browser, and the MOWA Band's is
        # not sought yet (gap al-tribal-government).
        "tribal-government": answers("tribal-government"),
    },
    "or": {
        "us-house": answers("us-house"),
        "state-legislature": answers("or-senate", "or-house"),
        "county-boundaries": answers("county"),
        # No county governing body is named yet (the state-level launch names
        # the legislature first, Adam's plan of 2026-11-10).
        "county-government": depth(),
        "municipal-boundaries": answers("municipality"),
        # No city or town council is named yet.
        "local-government": depth(),
        "school-district-boundaries": answers(
            "school-district-unified", "school-district-elementary",
            "school-district-secondary"),
        # Measured 2026-11-12 on TIGERweb's current county subdivisions, with
        # Illinois as the control (1,411 active of 1,695): all 212 of Oregon's are
        # census county divisions (FUNCSTAT S), statistical areas that govern
        # nobody.
        # The Census County Division layer draws all 212 of Oregon's county
        # subdivisions from TIGERweb's layer 1, mirrored into a tile archive,
        # and its card says they govern nobody (since 2026-11-27).
        "subdivision-boundaries": answers("county-subdivision"),
        "sub-county-government": na(
            "Oregon has no sub-county general-purpose government — outside a "
            "city the county governs. The 212 sub-county units the Census "
            "publishes for Oregon are census county divisions: statistical areas, "
            "not governments (measured 2026-11-12)."),
        # The Judicial District layer draws Oregon's 27 judicial districts of
        # whole counties and names the circuit judges each district's voters
        # elect (since 2026-11-27).
        "courts-by-district": answers("or-judicial-district"),
        # ORS 332.124 and 332.126 (read 2026-11-27): a school board is elected
        # at large unless it provides for directors nominated and elected from
        # zones. Which districts have done so is not measured; no zone is drawn
        # or director named yet.
        "school-boards-by-district": OPEN,
        # The Voting Precinct layer draws the precincts of 16 of the 36 counties
        # from each county's own layer (or/scripts/build_or_precincts.py, since
        # 2026-11-29); the other 20 publish none found (gap or-precincts).
        "precincts": answers("voting-precinct"),
        # The Conservation District layer draws the 45 soil and water
        # conservation districts by zone from the Department of Agriculture's
        # map and names every board's directors from its SWCD Directory
        # (or/scripts/build_or_conservation_districts.py and
        # build_or_conservation_directors.py, since 2026-12-06). The level
        # stays open because Oregon's other kinds of special district are not
        # surveyed here. The layer is named here so the unclaimed-layer print
        # does not list it.
        "special-districts": Entry("open", ("conservation-district",)),
        # Measured 2026-11-12 with scripts/tribal_areas.py --report Oregon: the Census keeps 10 reservations and
        # 8 off-reservation trust lands in Oregon,
        # drawn since 2026-11-13, held by 11 nations, Celilo Village named with
        # the three the Oregon Blue Book says administer it; the Umatilla tribes'
        # Board of Trustees is named since 2026-11-13, the other ten nations'
        # councils not yet (gap or-tribal-government).
        "tribal-government": answers("tribal-government"),
    },
    "ct": {
        "us-house": answers("us-house"),
        "state-legislature": answers("ct-senate", "ct-house"),
        # The nine planning regions, the Census's county equivalents since 2022.
        "county-boundaries": answers("county"),
        # No county government exists (NO_COUNTY_TIER), so this level is not
        # scored.
        "county-government": depth(),
        "municipal-boundaries": answers("municipality"),
        # No town council or board of selectmen is named yet.
        "local-government": depth(),
        "school-district-boundaries": answers(
            "school-district-unified", "school-district-elementary",
            "school-district-secondary"),
        # Connecticut's towns ARE its county subdivisions (TIGERweb layer 22), so
        # the Town layer is this map.
        "subdivision-boundaries": answers("municipality"),
        # Probate judges are elected by probate district; no district is drawn
        # or judge named yet. Every other judge is nominated by the Governor and
        # appointed by the General Assembly.
        "courts-by-district": OPEN,
        # Measured 2026-11-12 on TIGERweb: 169 of Connecticut's county
        # subdivisions are towns (149 FUNCSTAT A and 20 consolidated with a
        # city, FUNCSTAT C), general-purpose governments the Town layer draws
        # and whose governing bodies it does not name.
        "sub-county-government": OPEN,
        "school-boards-by-district": UNSETTLED,
        "precincts": OPEN,
        "special-districts": OPEN,
        # Measured 2026-11-12 with scripts/tribal_areas.py --report Connecticut: the Census keeps two reservations
        # (Mashantucket Pequot and Mohegan), one trust land and three state
        # reservations in Connecticut,
        # drawn since 2026-11-13, the three state reservations named from the
        # Department of Energy and Environmental Protection's tribal affairs
        # page; no council is named yet (gap ct-tribal-government).
        "tribal-government": answers("tribal-government"),
    },
    "ut": {
        "us-house": answers("us-house"),
        "state-legislature": answers("ut-senate", "ut-house"),
        "county-boundaries": answers("county"),
        # Every county's commission or council is named on the County card
        # from the county's own page (ut/scripts/build_ut_county_commissioners.py,
        # since 2026-12-01). Grand and Salt Lake elect some members by district,
        # drawn on the County Commission District layer since 2026-12-03, and 23
        # counties' pages do not say how some or all members are elected
        # (_council_maps_owed; gap ut-commission-district-maps).
        "county-government": depth(),
        "municipal-boundaries": answers("municipality"),
        # The thirty-eight cities and metro townships of 25,000 or more name
        # their mayor and council (ut/scripts/build_ut_city_councils.py, since
        # 2026-11-28), and the City Council District layer draws the districts
        # of seventeen of the eighteen that elect by district.
        "local-government": depth("city-ward"),
        # TIGER carries Utah's 41 school districts as unified districts and
        # nothing on its elementary or secondary layers (measured 2026-11-12).
        "school-district-boundaries": answers("school-district-unified"),
        # Measured 2026-11-12 on TIGERweb's current county subdivisions, with
        # Illinois as the control (1,411 active of 1,695): all 93 of Utah's are
        # census county divisions (FUNCSTAT S), statistical areas that govern
        # nobody.
        # The Census County Division layer draws all 93 of Utah's county
        # subdivisions from TIGERweb's layer 1, mirrored into a tile archive,
        # and its card says they govern nobody (since 2026-11-27).
        "subdivision-boundaries": answers("county-subdivision"),
        "sub-county-government": na(
            "Utah has no sub-county general-purpose government — outside a "
            "city or town the county governs. The 93 sub-county units the Census "
            "publishes for Utah are census county divisions: statistical areas, "
            "not governments (measured 2026-11-12)."),
        # The Judicial District layer draws Utah's 8 judicial districts of whole
        # counties and names the district judges each district's voters retain
        # (since 2026-11-27).
        "courts-by-district": answers("ut-judicial-district"),
        # Utah Code 20A-14-201(1) and 20A-14-202(3) (le.utah.gov, read
        # 2026-11-27): every local school district is divided into local school
        # board districts, and each member is elected from the district the
        # member lives in. No board district is drawn or member named yet.
        "school-boards-by-district": OPEN,
        # The Voting Precinct layer draws all 3,331 ballot areas in 2,783
        # precincts from VistaBallotAreas, the layer UGRC keeps with the
        # Lieutenant Governor's Office of Elections from the state's voter
        # database (ut/scripts/build_ut_precincts.py, since 2026-11-29).
        "precincts": answers("voting-precinct"),
        "special-districts": OPEN,
        # Measured 2026-11-12 with scripts/tribal_areas.py --report Utah: the Census keeps 7 reservations and 2
        # off-reservation trust lands in Utah,
        # drawn since 2026-11-13, held by 7 nations, the Navajo Nation's
        # reservation whole; the Goshute tribes' and the Navajo Nation's councils
        # are named since 2026-11-13, the other five not yet
        # (gap ut-tribal-government).
        "tribal-government": answers("tribal-government"),
    },
    "ks": {
        "us-house": answers("us-house"),
        "state-legislature": answers("ks-senate", "ks-house"),
        "county-boundaries": answers("county"),
        # No county governing body is named yet (the state-level launch names
        # the legislature first, Adam's plan of 2026-11-10).
        "county-government": depth(),
        "municipal-boundaries": answers("municipality"),
        # The 16 cities of 25,000 or more name their mayor and council or
        # commission (ks/scripts/build_ks_city_councils.py), and the City Council
        # District layer draws the wards of seven of the ten that elect by ward or
        # district (ks/scripts/build_ks_city_wards.py). WARD_MAPS says which.
        "local-government": depth("city-ward"),
        # TIGER carries Kansas's 285 school districts as unified districts and
        # nothing on its elementary or secondary layers (measured 2026-11-12).
        "school-district-boundaries": answers("school-district-unified"),
        # Measured 2026-11-12 on TIGERweb's current county subdivisions: 1,258 of
        # Kansas's are active townships (FUNCSTAT A), governments of their own,
        # and no township layer is drawn yet.
        # The Township or City layer draws all of Kansas's county subdivisions
        # from TIGERweb's layer 1, mirrored into a tile archive, and states each
        # one's functional status in the Census's own terms (since 2026-11-27).
        "subdivision-boundaries": answers("county-subdivision"),
        # The active townships are drawn and their officers are not named (gap
        # ks-township-officers), so this level stays open.
        "sub-county-government": OPEN,
        # District judges are elected by judicial district in some districts
        # and stand for retention in the rest; no district is drawn or judge
        # named yet.
        # Kansas elects its district judges by judicial district unless a
        # district adopted nonpartisan selection (Kansas Constitution, Article
        # 3, section 6). The 31 districts and their judges were read 2026-11-27
        # from kscourts.gov (scripts/build_state_courts.py).
        "courts-by-district": answers("ks-judicial-district"),
        "school-boards-by-district": UNSETTLED,
        "precincts": OPEN,
        "special-districts": OPEN,
        # Measured 2026-11-12 with scripts/tribal_areas.py --report Kansas: the Census keeps 4 reservations and 2
        # off-reservation trust lands in Kansas,
        # drawn since 2026-11-13, held by 4 nations, and the Prairie Band
        # Potawatomi Nation's council named from its own page; the other three
        # councils are not named yet (gap ks-tribal-government).
        "tribal-government": answers("tribal-government"),
    },
    # Georgia, added at its go-live: the national tier, every county's board of
    # commissioners named from the Secretary of State's election results, the
    # commission and school board districts the precinct check confirmed, the
    # judicial circuits and the office's 2024 precinct map.
    "ga": {
        "us-house": answers("us-house"),
        "state-legislature": answers("ga-senate", "ga-house"),
        "county-boundaries": answers("county"),
        # Every county's board of commissioners, or its sole commissioner, is
        # named from the Secretary of State's results where the results name
        # it. The layer draws a county's districts only where the precincts
        # that voted in its district contests confirm the map office's map, so
        # a county whose districts vote alone owes a map until then
        # (_ga_county_maps_owed; gap ga-county-commission-district-lines).
        "county-government": depth("county-commissioner"),
        "municipal-boundaries": answers("municipality"),
        # No city council is named yet. The four city-county governments'
        # commissions and councils are named on the County card where the
        # results name them, which does not answer this level for the other
        # cities of 25,000 or more.
        "local-government": OPEN,
        # TIGER's unified tiling holds all 181 districts. Its one elementary
        # district is Fort Benning's own schools, which the app does not draw
        # and whose card says so (ga/CLAUDE.md).
        "school-district-boundaries": answers("school-district-unified"),
        # The Census's 586 county divisions, drawn live from TIGERweb with a
        # card saying nobody governs them.
        "subdivision-boundaries": answers("county-subdivision"),
        # The 51 judicial circuits, each a list of whole counties read from the
        # ballots, whose voters elect each circuit's superior court judges and
        # district attorney, named from the same results
        # (ga/scripts/build_ga_superior_courts.py).
        "courts-by-district": answers("ga-superior-court"),
        # GEORGIA HAS NO SUB-COUNTY GENERAL-PURPOSE GOVERNMENT. All 586 county
        # subdivisions TIGERweb carries for the state are census county
        # divisions (FUNCSTAT S). Recorded in ga/CLAUDE.md.
        "sub-county-government": na(
            "Georgia has no sub-county general-purpose government — outside a "
            "city limit the county governs. The 586 sub-county units the "
            "Census publishes for Georgia are census county divisions: "
            "statistical areas, not governments."),
        # PART DRAWN: the school board districts of 105 county systems whose
        # maps the precinct check confirmed. The members are named on the
        # School District card, and the other boards elected by district owe a
        # map (gap ga-school-board-district-lines). The layer is named here so
        # the unclaimed-layer print does not list it.
        "school-boards-by-district": Entry("open", ("school-board-district",)),
        # The map office's 2024 statewide precinct map, all 2,724 precincts,
        # each card saying what the ballots since say about its county.
        "precincts": answers("voting-precinct"),
        "special-districts": OPEN,
        # Measured 2026-11-10 with scripts/tribal_areas.py --report Georgia,
        # the Census publishes no federal reservation and no trust land in
        # Georgia and one state reservation, the Tama (state) Reservation,
        # 0.367 km2, drawn since 2026-11-13 and named with the Lower Muscogee
        # Creek Tribe from Code Section 44-12-300; no council is named yet
        # (gap ga-tribal-government).
        "tribal-government": answers("tribal-government"),
    },
    "ny": {
        "us-house": answers("congress"),
        "state-legislature": answers("state-senate", "state-assembly"),
        "county-boundaries": answers("county", "borough"),
        # TWO LAYERS, ONE LEVEL, because New York's counties are governed in
        # two forms and the app answers both: a county that elects a legislature
        # from districts, and a county governed by a board of supervisors, where
        # the county board seat IS the town or city and the supervisor who runs
        # your town is the one who votes for you at the county. Measuring the
        # depth over both is what keeps the figure honest either way — a county
        # of either form counts once when it is answered and not at all when it
        # is not.
        "county-government": depth("county-legislature", "county-supervisor"),
        "municipal-boundaries": answers("municipality", "village"),
        "local-government": depth("council"),
        "school-district-boundaries": answers("nys-school-district", "nys-central-hs-district"),
        # New York's cities and towns ARE its county subdivisions, so the
        # city-and-town layer is this map.
        "subdivision-boundaries": answers("municipality"),
        "courts-by-district": answers("judicial-district", "municipal-court"),
        # A New York town governs everyone outside a village or city, so the 67
        # that clear 25,000 are owed under the city tier; the rest are owed
        # here. The app draws towns and names no town board.
        "sub-county-government": OPEN,
        "school-boards-by-district": answers("cec"),
        "precincts": answers("election-district"),
        # Sullivan County's own register, the first county in this tier. New
        # York State's map server publishes not one statutory special district,
        # so this level is reached county by county; the twelve other layers in
        # Sullivan's service are tax-map assessment districts a town board
        # governs, with no body of their own, so they are not governments.
        # REOPENED 2026-10-21 under Adam's rule of that day, that a special
        # district whose board the voters elect answers this level only where
        # the card names the board ("Only ones with elected reps"; see the
        # done standard): a fire district elects five commissioners and a
        # library district its trustees, and the cards name none of them (gap
        # ny-special-district-officials). The layers are named here so the
        # unclaimed-layer print does not list them.
        "special-districts": Entry("open", ("fire-district", "library-district")),
        # SHIPPED (#1480): eleven areas across eight nations, federal and state
        # reservations both, each named with its government, and two nations'
        # councils named -- the Wisconsin and Michigan shape.
        "tribal-government": answers("tribal-government"),
    },
    # CALIFORNIA IS A WHOLE-STATE APP SINCE 2026-11-11. While it answered for
    # San Francisco alone, the county, city and school-district boundary rows
    # were "not this app's subject", and the courts, school boards and tribal
    # rows were the city's own measurements (NO_TRIBAL_LAND_SF,
    # SF_NO_COURT_DISTRICTS, SF_SCHOOL_BOARDS_AT_LARGE, kept above as the
    # record of San Francisco). Those three are true of the city and not of
    # the state, so each row now says what the state app does.
    "ca": {
        "us-house": answers("congress"),
        "state-legislature": answers("ca-senate", "ca-assembly"),
        "county-boundaries": answers("county"),
        # Every county's board of supervisors is named: the 57 outside San
        # Francisco on the County card from the Secretary of State's California
        # Roster (2026-11-16), San Francisco's on its Supervisor District card,
        # and since 2026-11-17 (Adam's "merge") each has a county page, so the
        # count is read through the county-page adapter as it is elsewhere.
        "county-government": depth(),
        "municipal-boundaries": answers("municipality"),
        # The same board is San Francisco's city council; no other city's
        # council is named yet.
        "local-government": Entry("open", ("supervisor-district",)),
        "school-district-boundaries": answers("school-district-unified",
                                              "school-district-elementary",
                                              "school-district-secondary"),
        "subdivision-boundaries": na(CA_NO_SUBCOUNTY_GOVERNMENT),
        # Superior court judges are elected countywide, and Court of Appeal
        # justices are retained by the voters of their appellate district:
        # whether those six districts are owed as drawn lines is left to
        # California's own thread.
        "courts-by-district": UNSETTLED,
        "sub-county-government": na(CA_NO_SUBCOUNTY_GOVERNMENT),
        # Many California school districts elect trustees by area; none is
        # drawn yet. San Francisco's two boards are elected at large.
        "school-boards-by-district": OPEN,
        # San Francisco's precincts only.
        "precincts": Entry("open", ("election-precinct",)),
        "special-districts": Entry("open", ("bart-director",)),
        # Drawn 2026-11-12: all 150 pieces the Census keeps in California (103
        # reservations and rancherias and 47 off-reservation trust lands), each
        # named with its government -- 98 nations, the Colorado River Indian
        # Tribes seated in Arizona and the Washoe Tribe in Nevada among them, and
        # the two the Bureau lists with no office town seated from their own
        # sites by Adam's choice of that day for Nevada. Since 2026-11-13 the
        # councils of 51 of the 98 nations are named from each nation's own
        # page, two of them with the card saying which seat the page leaves
        # out, and since 2026-11-25 four more, read once by hand in a web
        # browser (one, Pechanga, leaving out a seat); each of the others says
        # why it names nobody, and twelve whose
        # Bureau-listed site no longer reaches them link no site of the
        # Bureau's, two of them (Chemehuevi, San Pasqual) since 2026-11-25
        # (gap ca-tribal-government).
        "tribal-government": answers("tribal-government"),
    },
    # BATCH 4 OF THE STATE-LEVEL LAUNCH, added at its go-live (2026-11-12),
    # the change that gave every state an app.
    "nm": {
        "us-house": answers("us-house"),
        "state-legislature": answers("nm-senate", "nm-house"),
        "county-boundaries": answers("county"),
        # Every county's board of county commissioners (Los Alamos's county
        # council) is named on the County card, each member the winner of the
        # seat's most recent general election in the Secretary of State's
        # records (nm/scripts/build_nm_county_commissioners.py, since
        # 2026-11-30), and the County Commission District layer draws the
        # districts of the 23 counties the Secretary of State's map draws as
        # the board that sits; COUNTY_MAPS_OWED holds the other districted
        # counties open.
        "county-government": depth("county-commissioner"),
        "municipal-boundaries": answers("municipality"),
        # The ten cities of 25,000 or more name their mayor and council or
        # commission (nm/scripts/build_nm_city_councils.py, since 2026-11-28),
        # and the City Council District layer draws the districts of eight of
        # them; Las Cruces' and Farmington's are not drawn.
        "local-government": depth("city-ward"),
        # TIGER carries New Mexico's school districts as unified districts and
        # nothing on its elementary or secondary layers (measured 2026-11-12).
        "school-district-boundaries": answers("school-district-unified"),
        # Measured 2026-11-12 on TIGERweb's current county subdivisions, with
        # Illinois as the control (1,411 active of 1,695): all 130 of New
        # Mexico's are census county divisions (FUNCSTAT S), statistical areas
        # that govern nobody.
        # The Census County Division layer draws all 130 of New Mexico's county
        # subdivisions from TIGERweb's layer 1, mirrored into a tile archive,
        # and its card says they govern nobody (since 2026-11-27).
        "subdivision-boundaries": answers("county-subdivision"),
        # The Judicial District layer draws New Mexico's 13 judicial districts
        # of whole counties and names the district judges chosen there in
        # partisan elections and retained (since 2026-11-27).
        "courts-by-district": answers("nm-judicial-district"),
        "sub-county-government": na(
            "New Mexico has no sub-county general-purpose government \u2014 outside "
            "a city or town the county governs. The 130 sub-county units the "
            "Census publishes for New Mexico are census county divisions: "
            "statistical areas, not governments (measured 2026-11-12)."),
        # NMSA 1978, section 22-5-1.1 (nmonesource.com, the state's statutes
        # site, read once by eye in Adam's Chrome on 2026-11-28 after its
        # document address refused this client): members of a local school board
        # in a district of more than 16,000 people reside in and are elected
        # from single-member districts, and a smaller district may do the same.
        # No board district is drawn or member named yet.
        "school-boards-by-district": OPEN,
        # The Voting Precinct layer draws all 2,169 precincts from the Voting
        # Precinct layer of the Secretary of State's map of political
        # subdivisions (nm/scripts/build_nm_precincts.py, since 2026-11-29).
        "precincts": answers("voting-precinct"),
        # The Conservation District layer draws the 47 soil and water
        # conservation districts from the Secretary of State's map of special
        # districts and names the supervisors the 2023 and 2025 regular local
        # election results elected (nm/scripts/build_nm_conservation_districts.py
        # and build_nm_conservation_supervisors.py, since 2026-11-30). The
        # Special District layer draws the same map's 31 other elected
        # districts (hospital, water and sanitation, flood control, watershed,
        # conservancy and the Lower Rio Grande water works) and names the
        # members the two results settle, 62 in 24 boards
        # (nm/scripts/build_nm_special_districts.py and
        # build_nm_special_district_boards.py, since 2026-11-30). The level
        # stays open: the two conservancy districts' boards are in neither
        # result, most boards name only their 2025 winners, and nine districts
        # whose races are on those ballots are not on the map (gap
        # nm-special-district-boards). Both layers are named here so the
        # unclaimed-layer print does not list them.
        "special-districts": Entry("open", ("conservation-district", "special-district")),
        # Measured 2026-11-12 with scripts/tribal_areas.py --report "New
        # Mexico": the Census keeps 24 reservations and 13 off-reservation trust
        # lands in New Mexico,
        # drawn since 2026-11-13, held by 24 nations, the Navajo Nation's
        # reservation whole and simplified; the Navajo Nation's and the Zuni
        # Tribe's councils are named since 2026-11-13, the other 22 not yet
        # (gap nm-tribal-government).
        "tribal-government": answers("tribal-government"),
    },
    "ne": {
        "us-house": answers("us-house"),
        "state-legislature": answers("ne-legislature"),
        "county-boundaries": answers("county"),
        # No county governing body is named yet (the state-level launch names
        # the legislature first, Adam's plan of 2026-11-10).
        "county-government": depth(),
        "municipal-boundaries": answers("municipality"),
        # The 7 cities of 25,000 or more name their mayor and council
        # (ne/scripts/build_ne_city_councils.py), and the City Council District
        # layer draws the wards of all six that elect by ward or district
        # (ne/scripts/build_ne_city_wards.py). WARD_MAPS says which.
        "local-government": depth("city-ward"),
        # TIGER carries Nebraska's school districts as unified districts and
        # nothing on its elementary or secondary layers (measured 2026-11-12).
        "school-district-boundaries": answers("school-district-unified"),
        # Measured 2026-11-12 on TIGERweb's current county subdivisions, with
        # Illinois as the control (1,411 active of 1,695): 319 of Nebraska's are
        # active townships (FUNCSTAT A), governments of their own, and no
        # township layer is drawn yet.
        # The Township or Precinct layer draws all of Nebraska's county
        # subdivisions from TIGERweb's layer 1, mirrored into a tile archive,
        # and states each one's functional status in the Census's own terms
        # (since 2026-11-27).
        "subdivision-boundaries": answers("county-subdivision"),
        # Judges are appointed and stand for retention by judicial district; no
        # district is drawn or judge named yet.
        # Nebraska district judges face a retention vote by the district's
        # voters every six years (Nebraska Constitution, Article V, section 21).
        # The 12 districts and their judges were read 2026-11-27 from the
        # Nebraska Judicial Branch (scripts/build_state_courts.py).
        "courts-by-district": answers("ne-judicial-district"),
        # The active townships are drawn and their officers are not named (gap
        # ne-township-officers), so this level stays open.
        "sub-county-government": OPEN,
        "school-boards-by-district": UNSETTLED,
        "precincts": OPEN,
        "special-districts": OPEN,
        # Measured 2026-11-12 with scripts/tribal_areas.py --report Nebraska:
        # the Census keeps 6 reservations and 3 off-reservation trust lands in
        # Nebraska,
        # drawn since 2026-11-13, held by 7 nations, and the Winnebago Tribe's
        # council named from its own page; the other six councils are not named
        # yet (gap ne-tribal-government).
        "tribal-government": answers("tribal-government"),
    },
    "id": {
        "us-house": answers("us-house"),
        "state-legislature": answers("id-senate", "id-house"),
        "county-boundaries": answers("county"),
        # Every county's board of three county commissioners is named on the
        # County card, each member the winner of the seat's most recent general
        # election in the state's records (id/scripts/
        # build_id_county_commissioners.py, since 2026-11-30). A seat is
        # numbered by its district, but the whole county votes for every seat
        # (measured in the 2026 results by that builder), so no district map
        # is owed.
        "county-government": depth(),
        "municipal-boundaries": answers("municipality"),
        # The thirteen cities of 25,000 or more name their mayor and council
        # (id/scripts/build_id_city_councils.py, since 2026-11-28), and the
        # City Council District layer draws the districts of Boise, Meridian
        # and Nampa, the three that elect by district.
        "local-government": depth("city-ward"),
        # TIGER carries Idaho's school districts as unified districts and
        # nothing on its elementary or secondary layers (measured 2026-11-12).
        "school-district-boundaries": answers("school-district-unified"),
        # Measured 2026-11-12 on TIGERweb's current county subdivisions, with
        # Illinois as the control (1,411 active of 1,695): all 170 of Idaho's
        # are census county divisions (FUNCSTAT S), statistical areas that
        # govern nobody.
        # The Census County Division layer draws all 170 of Idaho's county
        # subdivisions from TIGERweb's layer 1, mirrored into a tile archive,
        # and its card says they govern nobody (since 2026-11-27).
        "subdivision-boundaries": answers("county-subdivision"),
        # The Judicial District layer draws Idaho's 7 judicial districts of
        # whole counties and names the district judges each district's voters
        # elect (since 2026-11-27).
        "courts-by-district": answers("id-judicial-district"),
        "sub-county-government": na(
            "Idaho has no sub-county general-purpose government \u2014 outside a "
            "city or town the county governs. The 170 sub-county units the "
            "Census publishes for Idaho are census county divisions: "
            "statistical areas, not governments (measured 2026-11-12)."),
        # Idaho Code 33-313(1) and 33-503(1) (read 2026-11-27): every school
        # district is divided into trustee zones, three to nine, and each zone's
        # trustee is the person with the most votes cast within the zone. No
        # trustee zone is drawn or trustee named yet.
        "school-boards-by-district": OPEN,
        # The Voting Precinct layer draws all 976 precincts from the state's layer
        # of every county's precincts
        # (id/scripts/build_id_precincts.py, since 2026-11-29).
        "precincts": answers("voting-precinct"),
        "special-districts": OPEN,
        # Measured 2026-11-12 with scripts/tribal_areas.py --report Idaho: the
        # Census keeps 5 reservations and 2 off-reservation trust lands in
        # Idaho,
        # drawn since 2026-11-13, held by 5 nations, the Duck Valley
        # Reservation seated at Owyhee from the tribes' own site; the
        # Shoshone-Paiute Tribes' Business Council is named since 2026-11-13,
        # the other four nations' councils not yet (gap id-tribal-government).
        "tribal-government": answers("tribal-government"),
    },
    "hi": {
        "us-house": answers("us-house"),
        "state-legislature": answers("hi-senate", "hi-house"),
        "county-boundaries": answers("county"),
        # No county governing body is named yet (the state-level launch names
        # the legislature first, Adam's plan of 2026-11-10).
        "county-government": depth(),
        "municipal-boundaries": na(
            "Hawaii has no incorporated city or town. Its four county "
            "governments, Honolulu's a consolidated city and county, are its "
            "local governments, and every place the Census names in the state "
            "is a census-designated place, measured 2026-11-12 on TIGERweb (no "
            "incorporated place, with Illinois as the control)."),
        "local-government": na(
            "Hawaii has no incorporated city or town. Its four county "
            "governments, Honolulu's a consolidated city and county, are its "
            "local governments, and every place the Census names in the state "
            "is a census-designated place, measured 2026-11-12 on TIGERweb (no "
            "incorporated place, with Illinois as the control)."),
        # Hawaii's one statewide school district, the Department of Education,
        # on TIGER's unified layer.
        "school-district-boundaries": answers("school-district-unified"),
        # Measured 2026-11-12 on TIGERweb's current county subdivisions, with
        # Illinois as the control (1,411 active of 1,695): all 44 of Hawaii's
        # are census county divisions (FUNCSTAT S), statistical areas that
        # govern nobody.
        # The Census County Division layer draws all 44 of Hawaii's county
        # subdivisions from TIGERweb's layer 1, mirrored into a tile archive,
        # and its card says they govern nobody (since 2026-11-27).
        "subdivision-boundaries": answers("county-subdivision"),
        # Not re-read for this change: the constitution's own rule.
        "courts-by-district": na(
            "Hawaii elects no judge. Its judges are appointed by the Governor, "
            "or by the Chief Justice, from lists the Judicial Selection "
            "Commission sends (Haw. Const. art. VI, sec. 3), so there is no "
            "district a voter elects a judge from."),
        "sub-county-government": na(
            "Hawaii has no government below its counties: it has no "
            "incorporated city or town, and the 44 sub-county units the Census "
            "publishes for Hawaii are census county divisions: statistical "
            "areas, not governments (measured 2026-11-12)."),
        "school-boards-by-district": na(
            "Hawaii elects no school board. The Board of Education of its one "
            "statewide school district has been appointed by the Governor with "
            "the Senate's consent since 2011, so there is no district a voter "
            "elects a member from."),
        "precincts": OPEN,
        "special-districts": OPEN,
        "tribal-government": na(
            "Hawaii has no tribal land. The Census publishes no federal or "
            "state reservation and no off-reservation trust land in the state, "
            "measured 2026-11-12 with scripts/tribal_areas.py --report, with "
            "Hawaii resolving to its own state code (15) as the control. Its "
            "Hawaiian home lands are administered by the State's Department of "
            "Hawaiian Home Lands, not by a tribal government."),
    },
    "me": {
        "us-house": answers("us-house"),
        "state-legislature": answers("me-senate", "me-house"),
        "county-boundaries": answers("county"),
        # Every county's board of county commissioners is named on the County
        # card, each member the winner of the seat's most recent general
        # election in the Secretary of State's tabulations or an appointee a
        # government source names (me/scripts/build_me_county_commissioners.py,
        # since 2026-11-30). Each is elected by one district, which is not
        # drawn: each seat lists the towns its district tabulated (gap
        # me-commission-district-maps).
        "county-government": depth(),
        "municipal-boundaries": answers("municipality"),
        # Portland, Lewiston, Bangor and South Portland, the four cities of
        # 25,000 or more, name their mayor and council
        # (me/scripts/build_me_city_councils.py, since 2026-11-28), and the
        # City Council District layer draws Portland's five districts and
        # Lewiston's seven wards, whose own voters each elect a councilor.
        "local-government": depth("city-ward"),
        "school-district-boundaries": answers(
            "school-district-unified", "school-district-elementary", "school-district-secondary"),
        # Maine's cities and towns ARE its county subdivisions (TIGERweb layer
        # 22), so the City or Town layer is this map.
        "subdivision-boundaries": answers("municipality"),
        # Probate judges are elected by county, and none is named yet; every
        # other judge is nominated by the Governor and confirmed by the Senate.
        "courts-by-district": OPEN,
        # Measured 2026-11-12 on TIGERweb: 459 of Maine's county subdivisions
        # are active towns and plantations, general-purpose governments the City
        # or Town layer draws and whose governing bodies it does not name.
        "sub-county-government": OPEN,
        # 20-A M.R.S. section 1472 (legislature.maine.gov, read 2026-11-27): a
        # regional school unit's board may represent subdistricts, each with its
        # own voting place (Method A), or member municipalities whose directors
        # each municipality elects (Method B); Method C is at large. Which units
        # use which method is not measured; no subdistrict is drawn or director
        # named yet.
        "school-boards-by-district": OPEN,
        # The Voting District layer draws the towns of the six counties the
        # Census Bureau's 2020 voting districts cover and the wards of five
        # places from their own maps (me/scripts/build_me_voting_districts.py,
        # since 2026-11-30). It stays open because the other ten counties have
        # no list of the towns that vote by ward (gap me-voting-districts); the
        # layer is named here so the unclaimed-layer print does not list it.
        "precincts": Entry("open", ("voting-precinct",)),
        "special-districts": OPEN,
        # Measured 2026-11-12 with scripts/tribal_areas.py --report Maine: the
        # Census keeps 4 reservations and 4 off-reservation trust lands in
        # Maine,
        # drawn since 2026-11-13, held by 4 nations and 5 governments; no
        # council is named yet (gap me-tribal-government).
        "tribal-government": answers("tribal-government"),
    },
    "mt": {
        "us-house": answers("us-house"),
        "state-legislature": answers("mt-senate", "mt-house"),
        "county-boundaries": answers("county"),
        # Every county's board of county commissioners but Butte-Silver Bow's
        # (named on the City Council District card) is named on the County
        # card, each member the winner of the seat's most recent general
        # election on the Secretary of State's results site
        # (mt/scripts/build_mt_county_commissioners.py, since 2026-11-30). Six
        # counties elect by district, and Chouteau's 2026 seat answers to one
        # district; none is drawn (_mt_county_maps_owed; gap
        # mt-commission-district-maps).
        "county-government": depth(),
        "municipal-boundaries": answers("municipality"),
        # Billings, Missoula, Great Falls, Bozeman, Butte-Silver Bow and Helena,
        # the six cities of 25,000 or more, name their mayor (Butte-Silver Bow
        # its chief executive) and council or commission
        # (mt/scripts/build_mt_city_councils.py, since 2026-11-28), and the
        # City Council District layer draws Billings' and Missoula's wards and
        # Butte-Silver Bow's commissioner districts. The other three elect at
        # large.
        "local-government": depth("city-ward"),
        "school-district-boundaries": answers(
            "school-district-unified", "school-district-elementary", "school-district-secondary"),
        # Measured 2026-11-12 on TIGERweb's current county subdivisions, with
        # Illinois as the control (1,411 active of 1,695): all 194 of Montana's
        # are census county divisions (FUNCSTAT S), statistical areas that
        # govern nobody.
        # The Census County Division layer draws all 194 of Montana's county
        # subdivisions from TIGERweb's layer 1, mirrored into a tile archive,
        # and its card says they govern nobody (since 2026-11-27).
        "subdivision-boundaries": answers("county-subdivision"),
        # The Judicial District layer draws Montana's 22 judicial districts of
        # whole counties and names the district judges each district's voters
        # elect (since 2026-11-27).
        "courts-by-district": answers("mt-judicial-district"),
        "sub-county-government": na(
            "Montana has no sub-county general-purpose government \u2014 outside a "
            "city or town the county governs. The 194 sub-county units the "
            "Census publishes for Montana are census county divisions: "
            "statistical areas, not governments (measured 2026-11-12)."),
        # MCA 20-3-337 and 20-3-338 (leg.mt.gov, read 2026-11-27): a board of
        # trustees may create single-member trustee districts, and each
        # trustee's election is put to the electors of that trustee district.
        # Which districts have done so is not measured; no trustee district is
        # drawn or trustee named yet.
        "school-boards-by-district": OPEN,
        # The Voting Precinct layer draws all 728 precincts from the Voting
        # Precincts layer the Montana State Library keeps from each county's map
        # (mt/scripts/build_mt_precincts.py, since 2026-11-29).
        "precincts": answers("voting-precinct"),
        # The Conservation District layer draws the 58 conservation districts
        # from the Department of Natural Resources and Conservation's map and
        # names every board's supervisors from its directory
        # (mt/scripts/build_mt_conservation_districts.py and
        # build_mt_conservation_boards.py, since 2026-11-30). The level stays
        # open because Montana's fire, hospital, library, park, water and
        # sewer, irrigation, drainage and resort area districts also elect
        # their boards (Census 2022 Individual State Descriptions), and no card
        # names them (gap mt-special-district-boards). The layer is named here
        # so the unclaimed-layer print does not list it.
        "special-districts": Entry("open", ("conservation-district",)),
        # Measured 2026-11-12 with scripts/tribal_areas.py --report Montana: the
        # Census keeps 7 reservations and 7 off-reservation trust lands in
        # Montana,
        # drawn since 2026-11-13, held by 8 nations; no council is named yet
        # (gap mt-tribal-government).
        "tribal-government": answers("tribal-government"),
    },
    "ri": {
        "us-house": answers("us-house"),
        "state-legislature": answers("ri-senate", "ri-house"),
        "county-boundaries": answers("county"),
        # Rhode Island has had no county government since 1842 (NO_COUNTY_TIER),
        # so this level is not scored.
        "county-government": depth(),
        "municipal-boundaries": answers("municipality"),
        # No city or town council is named yet.
        "local-government": depth(),
        "school-district-boundaries": answers(
            "school-district-unified", "school-district-elementary", "school-district-secondary"),
        # Rhode Island's cities and towns ARE its county subdivisions (TIGERweb
        # layer 22), so the City or Town layer is this map.
        "subdivision-boundaries": answers("municipality"),
        # Not re-read for this change: the constitution's own rule.
        "courts-by-district": na(
            "Rhode Island elects no judge. Its judges are appointed by the "
            "Governor from lists a judicial nominating commission sends (R.I. "
            "Const. art. X, sec. 4), so there is no district a voter elects a "
            "judge from."),
        # Measured 2026-11-12 on TIGERweb: 31 of Rhode Island's county
        # subdivisions are active towns, general-purpose governments the City or
        # Town layer draws and whose governing bodies it does not name.
        "sub-county-government": OPEN,
        "school-boards-by-district": UNSETTLED,
        "precincts": OPEN,
        "special-districts": OPEN,
        # Measured 2026-11-12 with scripts/tribal_areas.py --report "Rhode
        # Island": the Census keeps 1 reservation and no off-reservation trust
        # land in Rhode Island,
        # drawn since 2026-11-13, the Narragansett Reservation held by the
        # Narragansett Indian Tribe; no council is named yet
        # (gap ri-tribal-government).
        "tribal-government": answers("tribal-government"),
    },
    "sd": {
        "us-house": answers("us-house"),
        "state-legislature": answers("sd-senate", "sd-house"),
        "county-boundaries": answers("county"),
        # No county governing body is named yet (the state-level launch names
        # the legislature first, Adam's plan of 2026-11-10).
        "county-government": depth(),
        "municipal-boundaries": answers("municipality"),
        # The 3 cities of 25,000 or more name their mayor and council
        # (sd/scripts/build_sd_city_councils.py), and the City Council District
        # layer draws Sioux Falls's and Aberdeen's districts
        # (sd/scripts/build_sd_city_wards.py). WARD_MAPS says which.
        "local-government": depth("city-ward"),
        # TIGER carries South Dakota's school districts as unified districts and
        # nothing on its elementary or secondary layers (measured 2026-11-12).
        "school-district-boundaries": answers("school-district-unified"),
        # Measured 2026-11-12 on TIGERweb's current county subdivisions, with
        # Illinois as the control (1,411 active of 1,695): 898 of South Dakota's
        # are active townships (FUNCSTAT A), governments of their own, and no
        # township layer is drawn yet.
        # The Township or City layer draws all of South Dakota's county
        # subdivisions from TIGERweb's layer 1, mirrored into a tile archive,
        # and states each one's functional status in the Census's own terms
        # (since 2026-11-27).
        "subdivision-boundaries": answers("county-subdivision"),
        # Circuit judges are elected by judicial circuit; no circuit is drawn or
        # judge named yet.
        # South Dakota elects its circuit judges by circuit in a nonpolitical
        # election (South Dakota Constitution, Article V, section 7). The 7
        # circuits and their judges were read 2026-11-27 from the Unified
        # Judicial System (scripts/build_state_courts.py).
        "courts-by-district": answers("sd-judicial-circuit"),
        # The active townships are drawn and their officers are not named (gap
        # sd-township-officers), so this level stays open.
        "sub-county-government": OPEN,
        "school-boards-by-district": UNSETTLED,
        "precincts": OPEN,
        "special-districts": OPEN,
        # Measured 2026-11-12 with scripts/tribal_areas.py --report "South
        # Dakota": the Census keeps 9 reservations and 7 off-reservation trust
        # lands in South Dakota,
        # drawn since 2026-11-13, held by 12 nations, and the Shakopee
        # Mdewakanton Sioux Community's council named from its own page; the
        # other eleven councils are not named yet (gap sd-tribal-government).
        "tribal-government": answers("tribal-government"),
    },
    "nd": {
        "us-house": answers("us-house"),
        "state-legislature": answers("nd-senate", "nd-house"),
        "county-boundaries": answers("county"),
        # No county governing body is named yet (the state-level launch names
        # the legislature first, Adam's plan of 2026-11-10).
        "county-government": depth(),
        "municipal-boundaries": answers("municipality"),
        # The cities of 25,000 or more name their mayor and council or commission
        # (nd/scripts/build_nd_city_councils.py), and the City Council District
        # layer draws Grand Forks's wards (nd/scripts/build_nd_city_wards.py).
        # WARD_MAPS says which.
        "local-government": depth("city-ward"),
        "school-district-boundaries": answers(
            "school-district-unified", "school-district-elementary"),
        # Measured 2026-11-12 on TIGERweb's current county subdivisions, with
        # Illinois as the control (1,411 active of 1,695): 1,305 of North
        # Dakota's are active townships (FUNCSTAT A), governments of their own,
        # and no township layer is drawn yet.
        # The Township or City layer draws all of North Dakota's county
        # subdivisions from TIGERweb's layer 1, mirrored into a tile archive,
        # and states each one's functional status in the Census's own terms
        # (since 2026-11-27).
        "subdivision-boundaries": answers("county-subdivision"),
        # District judges are elected by judicial district; no district is drawn
        # or judge named yet.
        # North Dakota's electors of each judicial district choose its district
        # judges (North Dakota Constitution, Article VI, section 9). The 8
        # districts (Administrative Rule 6) and their judges were read
        # 2026-11-27 from ndcourts.gov (scripts/build_state_courts.py).
        "courts-by-district": answers("nd-judicial-district"),
        # The active townships are drawn and their officers are not named (gap
        # nd-township-officers), so this level stays open.
        "sub-county-government": OPEN,
        "school-boards-by-district": UNSETTLED,
        "precincts": OPEN,
        "special-districts": OPEN,
        # Measured 2026-11-12 with scripts/tribal_areas.py --report "North
        # Dakota": the Census keeps 5 reservations and 2 off-reservation trust
        # lands in North Dakota,
        # drawn since 2026-11-13, held by 5 nations; no council is named yet
        # (gap nd-tribal-government).
        "tribal-government": answers("tribal-government"),
    },
    "ak": {
        "us-house": answers("us-house"),
        "state-legislature": answers("ak-senate", "ak-house"),
        "county-boundaries": answers("county"),
        # Since 2026-11-28 the Borough card names the mayor and assembly of
        # each of the 19 organized boroughs from its own website: 15 mayors
        # and 129 of 142 seats, the rest unnamed with the reason, seat by seat
        # since 2026-12-06 (ak-borough-officials.json, and Anchorage's and
        # Juneau's from ak-city-councils.json). The Borough Assembly District
        # layer draws the districts of Kenai Peninsula and Matanuska-Susitna,
        # the two boroughs whose districts elect their own members, since
        # 2026-12-06. Seats left unnamed after the 2026 elections keep the
        # level open (gap ak-county-officials). The eleven census areas of the
        # Unorganized Borough have no government of their own.
        "county-government": depth(),
        "municipal-boundaries": answers("municipality"),
        # The 3 cities of 25,000 or more name their mayor and assembly or
        # council (ak/scripts/build_ak_city_councils.py, since 2026-11-28),
        # and the Anchorage Assembly District layer draws the six districts
        # whose own voters elect Anchorage's members. Juneau ties seats to two
        # districts and every voter votes for each; Fairbanks elects at large.
        "local-government": depth("city-ward"),
        # TIGER carries Alaska's school districts as unified districts and
        # nothing on its elementary or secondary layers (measured 2026-11-12).
        "school-district-boundaries": answers("school-district-unified"),
        # Measured 2026-11-12 on TIGERweb's current county subdivisions, with
        # Illinois as the control (1,411 active of 1,695): all 37 of Alaska's
        # are census county divisions (FUNCSTAT S), statistical areas that
        # govern nobody.
        # The Census Subarea layer draws all 37 of Alaska's county subdivisions
        # from TIGERweb's layer 1, mirrored into a tile archive, and its card
        # says they govern nobody (since 2026-11-27).
        "subdivision-boundaries": answers("county-subdivision"),
        # Judges stand for retention by judicial district; no district is drawn
        # or judge named yet.
        "courts-by-district": OPEN,
        "sub-county-government": na(
            "Alaska has no government between the borough and the city. The 37 "
            "sub-county units the Census publishes for Alaska are census "
            "subareas: statistical areas, not governments (measured "
            "2026-11-12)."),
        # AS 14.08.041(d) and 14.08.051(b) and (e) (akleg.gov, read 2026-11-27):
        # a regional educational attendance area's board is elected at large
        # unless its voters approve electing each member from a section by that
        # section's voters. Borough and city school boards are not read. No
        # section is drawn or member named yet.
        "school-boards-by-district": OPEN,
        # The Voting Precinct layer draws all 402 precincts from the Division of
        # Elections' precinct file for the 2023 final redistricting plan
        # (ak/scripts/build_ak_precincts.py, since 2026-11-29).
        "precincts": answers("voting-precinct"),
        "special-districts": OPEN,
        # Measured 2026-11-12 with scripts/tribal_areas.py --report Alaska: the
        # Census keeps 1 reservation and no off-reservation trust land in
        # Alaska,
        # drawn since 2026-11-13, the Annette Island Reserve held by the
        # Metlakatla Indian Community; no council is named yet
        # (gap ak-tribal-government).
        "tribal-government": answers("tribal-government"),
    },
    "vt": {
        "us-house": answers("us-house"),
        "state-legislature": answers("vt-senate", "vt-house"),
        "county-boundaries": answers("county"),
        # A Vermont county has no governing board; its voters elect two
        # assistant judges, who run the county's budget, a sheriff, a state's
        # attorney, a probate judge and a high bailiff. The County card names
        # the judges (since 2026-11-28, vt-county-judges.json); the sheriff,
        # state's attorney and high bailiff are not named yet.
        "county-government": depth(),
        "municipal-boundaries": answers("municipality"),
        # Burlington, the one city of 25,000 or more, names its mayor and
        # council (vt/scripts/build_vt_city_councils.py, since 2026-11-28),
        # and the Burlington Ward layer draws the eight wards and four
        # districts whose own voters each elect a councilor.
        "local-government": depth("city-ward"),
        "school-district-boundaries": answers(
            "school-district-unified", "school-district-elementary", "school-district-secondary"),
        # Vermont's cities and towns ARE its county subdivisions (TIGERweb layer
        # 22), so the City or Town layer is this map.
        "subdivision-boundaries": answers("municipality"),
        # Assistant judges and probate judges are elected by county, so the
        # County map draws the ground their voters live on, and the County card
        # names each county's probate judge and two assistant judges from the
        # Vermont Judiciary's court location pages (since 2026-11-28,
        # vt/scripts/build_vt_county_judges.py). Every other judge is appointed
        # by the Governor and confirmed by the Senate.
        "courts-by-district": answers("county"),
        # Measured 2026-11-12 on TIGERweb: 237 of Vermont's county subdivisions
        # are active towns, general-purpose governments the City or Town layer
        # draws and whose governing bodies it does not name.
        "sub-county-government": OPEN,
        # 16 V.S.A. section 730(a)(1) (legislature.vermont.gov, read
        # 2026-11-27): where a unified union school district's board is
        # apportioned to its towns by population, the voters of each town elect
        # that town's members. Which districts are apportioned this way is not
        # measured; no member is named yet.
        "school-boards-by-district": OPEN,
        # The Voting District layer draws every town and city as one district
        # and the 27 wards of the six places that have them, from the Vermont
        # Center for Geographic Information's statewide layer of municipal
        # voting districts (vt/scripts/build_vt_voting_districts.py, since
        # 2026-11-30).
        "precincts": answers("voting-precinct"),
        "special-districts": OPEN,
        "tribal-government": na(
            "Vermont has no tribal land. The Census publishes no federal or "
            "state reservation and no off-reservation trust land in the state, "
            "measured 2026-11-12 with scripts/tribal_areas.py --report, with "
            "Vermont resolving to its own state code (50) as the control."),
    },
    "wy": {
        "us-house": answers("us-house"),
        "state-legislature": answers("wy-senate", "wy-house"),
        "county-boundaries": answers("county"),
        # Every county's board of commissioners is named on the County card
        # from the county's own page (wy/scripts/build_wy_county_commissioners.py,
        # since 2026-12-01). No county's page says whether the whole county or a
        # district's voters elect its commissioners, and none is drawn
        # (_council_maps_owed; gap wy-commission-district-maps).
        "county-government": depth(),
        "municipal-boundaries": answers("municipality"),
        # Cheyenne, Casper, Gillette and Laramie, the four cities of 25,000 or
        # more, name their mayor and council
        # (wy/scripts/build_wy_city_councils.py, since 2026-11-28), and the
        # City Council District layer draws Cheyenne's and Casper's wards.
        # Gillette's and Laramie's wards elect their own members and are not
        # drawn yet.
        "local-government": depth("city-ward"),
        "school-district-boundaries": answers(
            "school-district-unified", "school-district-elementary"),
        # Measured 2026-11-12 on TIGERweb's current county subdivisions, with
        # Illinois as the control (1,411 active of 1,695): all 71 of Wyoming's
        # are census county divisions (FUNCSTAT S), statistical areas that
        # govern nobody.
        # The Census County Division layer draws all 71 of Wyoming's county
        # subdivisions from TIGERweb's layer 1, mirrored into a tile archive,
        # and its card says they govern nobody (since 2026-11-27).
        "subdivision-boundaries": answers("county-subdivision"),
        # The Judicial District layer draws Wyoming's 9 judicial districts of
        # whole counties and names the district judges who stand for retention
        # there (since 2026-11-27).
        "courts-by-district": answers("wy-judicial-district"),
        "sub-county-government": na(
            "Wyoming has no sub-county general-purpose government \u2014 outside a "
            "city or town the county governs. The 71 sub-county units the "
            "Census publishes for Wyoming are census county divisions: "
            "statistical areas, not governments (measured 2026-11-12)."),
        # W.S. 21-6-215(b) (wyoleg.gov, read 2026-11-27): every trustee is
        # elected by the electorate of the entire school district, and a trustee
        # residence area only says where a trustee must live (21-3-111(b),
        # 22-22-201(a)).
        "school-boards-by-district": na(
            "Wyoming's school trustees are elected by the voters of the whole "
            "school district (W.S. 21-6-215(b)); a trustee residence area only "
            "says where a trustee must live, so there is no district a voter "
            "elects a member from."),
        # The Voting Precinct layer draws the precincts of 10 of the 23 counties
        # from each county's own layer (wy/scripts/build_wy_precincts.py, since
        # 2026-11-29); the other 13 publish none found (gap wy-precincts).
        "precincts": answers("voting-precinct"),
        "special-districts": OPEN,
        # Measured 2026-11-12 with scripts/tribal_areas.py --report Wyoming: the
        # Census keeps 1 reservation and 1 off-reservation trust land in
        # Wyoming,
        # drawn since 2026-11-13, the Wind River Reservation and its trust land
        # held by the Eastern Shoshone and Northern Arapaho tribes together; no
        # council is named yet (gap wy-tribal-government).
        "tribal-government": answers("tribal-government"),
    },
    "de": {
        "us-house": answers("us-house"),
        "state-legislature": answers("de-senate", "de-house"),
        "county-boundaries": answers("county"),
        # No county governing body is named yet (the state-level launch names
        # the legislature first, Adam's plan of 2026-11-10).
        "county-government": depth(),
        "municipal-boundaries": answers("municipality"),
        # No city or town council is named yet.
        "local-government": depth(),
        # TIGER carries Delaware's school districts as unified districts and
        # nothing on its elementary or secondary layers (measured 2026-11-12).
        "school-district-boundaries": answers("school-district-unified"),
        # Measured 2026-11-12 on TIGERweb's current county subdivisions, with
        # Illinois as the control (1,411 active of 1,695): all 27 of Delaware's
        # are census county divisions (FUNCSTAT S), statistical areas that
        # govern nobody.
        # The Census County Division layer draws all 27 of Delaware's county
        # subdivisions from TIGERweb's layer 1, mirrored into a tile archive,
        # and its card says they govern nobody (since 2026-11-27).
        "subdivision-boundaries": answers("county-subdivision"),
        # Not re-read for this change: the constitution's own rule.
        "courts-by-district": na(
            "Delaware elects no judge. Its judges are nominated by the Governor "
            "and confirmed by the Senate (Del. Const. art. IV, sec. 3), so "
            "there is no district a voter elects a judge from."),
        "sub-county-government": na(
            "Delaware has no sub-county general-purpose government \u2014 outside a "
            "city or town the county governs. The 27 sub-county units the "
            "Census publishes for Delaware are census county divisions: "
            "statistical areas, not governments (measured 2026-11-12)."),
        "school-boards-by-district": UNSETTLED,
        "precincts": OPEN,
        "special-districts": OPEN,
        "tribal-government": na(
            "Delaware has no tribal land. The Census publishes no federal or "
            "state reservation and no off-reservation trust land in the state, "
            "measured 2026-11-12 with scripts/tribal_areas.py --report, with "
            "Delaware resolving to its own state code (10) as the control."),
    },
}

# What names the governing body of each 25,000+ unit the app answers, and what
# the join is keyed on. A keyed roster is joined by the unit's own Census id; an
# instance that publishes one file per city declares the unit instead, because a
# filename is not a key.
#
# A city is answered when a reader clicking inside it is told who governs that
# point. Where the council elects by district that means the districts are drawn
# and the members named; where it elects at large, naming the members is the
# whole answer and there is no district to draw — which is why the test below is
# NAMES rather than districts. Many Illinois villages above the floor elect
# their trustees at large, and a rule demanding drawn districts would fail them
# for a boundary that does not exist.
CITY_ROSTERS = {
    # tag: (relative path, how the file's keys reach a Census place id)
    "il": [("il/data/app/municipal-officials.json", "geoid7")],
    # TWO FILES FOR WISCONSIN BECAUSE THE STATE ELECTS TWO WAYS. The first is
    # keyed by district; the second carries the municipalities that elect their
    # whole board at large, where there is no district to key on. Counting only
    # the first would read an at-large municipality as naming nobody, which is
    # the shape a first triage of this tier got wrong.
    "wi": [("wi/data/app/wi-alderpersons.json", "place5"),
           ("wi/data/app/wi-municipal-boards.json", "geoid7")],
    "ia": [("ia/data/app/ia-city-officials.json", "geoid7"),
           ("ia/data/app/ia-city-councils.json", "geoid7"),
           ("ia/data/app/ia-county-city-officials.json", "geoid7")],
    # Keyed by the Census id as written: 7 digits for a city, 10 for a
    # township (a county subdivision), which is the id the expected-units
    # measurement carries for each.
    "mi": [("mi/data/app/mi-municipal-officials.json", "geoid7")],
    # Election winners from the Secretary of State's city results files, keyed
    # by the city's Census id, each seat dated to the election that filled it.
    "mn": [("mn/data/app/mn-city-councils.json", "geoid7")],
    # The Department for Local Government's municipal directory, keyed by the
    # Census place id the City card's feature carries. Louisville's one entry
    # answers both of the Census's Louisville places, the consolidated metro
    # (balance) and the pre-merger city inside it.
    "ky": [("ky/data/app/ky-city-officials.json", "geoid7")],
    # Election winners from the Election Division's certified 2023 municipal
    # general, keyed by the city's Census id, each seat dated to its election.
    "in": [("in/data/app/in-city-officials.json", "geoid7")],
    # Written down from each city's own pages and proved against them on every
    # build (ar/scripts/build_ar_city_councils.py), keyed by the city's Census
    # id, every seat saying whether its ward or the whole city elects it.
    "ar": [("ar/data/app/ar-city-councils.json", "geoid7")],
    # Written down from each place's own pages and proved against them on
    # every build (sc/scripts/build_sc_city_councils.py), keyed by the place's
    # Census id, every seat saying whether its district or the whole place
    # elects it.
    "sc": [("sc/data/app/sc-city-councils.json", "geoid7")],
    # Written down from each city's own pages and proved against them on every
    # build (tn/scripts/build_tn_city_councils.py), keyed by the city's Census
    # id, every seat saying whether its district or the whole city elects it.
    "tn": [("tn/data/app/tn-city-councils.json", "geoid7")],
    # Written down from each place's own pages and proved against them on
    # every build (nc/scripts/build_nc_city_councils.py), keyed by the place's
    # Census id, every seat saying whether its district or the whole place
    # elects it.
    "nc": [("nc/data/app/nc-city-councils.json", "geoid7")],
    # Written down from each city's own pages and proved against them on every
    # build (ok/scripts/build_ok_city_councils.py), keyed by the city's Census
    # id, every seat saying whether its ward or the whole city elects it.
    "ok": [("ok/data/app/ok-city-councils.json", "geoid7")],
    # Each city's own website, read for the 15 cities of 25,000 or more and
    # keyed by the city's Census id, each seat dated to the day it was read.
    "ms": [("ms/data/app/ms-city-councils.json", "geoid7")],
    # The Secretary of State's list of elected officials, read weekly, keyed by
    # the place's Census id: every place but the three whose governments are
    # their parishes' (COUNTY_GOVERNED_UNITS below).
    "la": [("la/data/app/la-municipal-officials.json", "geoid7")],
    # The Department of Elections' results for every independent city's council
    # and every town's, in the file the County or City and City or Town cards
    # read. It is keyed by county-equivalent GEOID and by town name rather than
    # by place id, so it is joined by name (`va_place_units` says how).
    "va": [("va/data/app/va-local-officials.json", "va-localities")],
    # Each city's own council page, keyed by the city's Census id; today
    # Charleston's (wv/scripts/build_wv_city_councils.py).
    "wv": [("wv/data/app/wv-city-councils.json", "geoid7")],
    # Written down from each city's own pages and proved against them on every
    # build (<tag>/scripts/build_<tag>_city_councils.py), keyed by the city's
    # Census id, every seat saying whether its ward or the whole city elects
    # it: the cities of 25,000 people or more in each state (2026-11-27).
    "ks": [("ks/data/app/ks-city-councils.json", "geoid7")],
    "ne": [("ne/data/app/ne-city-councils.json", "geoid7")],
    "nd": [("nd/data/app/nd-city-councils.json", "geoid7")],
    "sd": [("sd/data/app/sd-city-councils.json", "geoid7")],
    # Each city's own pages, read for the 3 cities of 25,000 or more and proved
    # on every build (ak/scripts/build_ak_city_councils.py, 2026-11-28).
    "ak": [("ak/data/app/ak-city-councils.json", "geoid7")],
    # Burlington's own pages, proved on every build
    # (vt/scripts/build_vt_city_councils.py, 2026-11-28).
    "vt": [("vt/data/app/vt-city-councils.json", "geoid7")],
    # Each city's own pages, read for the 4 cities of 25,000 or more and proved
    # on every build (me/scripts/build_me_city_councils.py, 2026-11-28).
    "me": [("me/data/app/me-city-councils.json", "geoid7")],
    # Each city's own pages, read for the 4 cities of 25,000 or more and proved
    # on every build (wy/scripts/build_wy_city_councils.py, 2026-11-28).
    "wy": [("wy/data/app/wy-city-councils.json", "geoid7")],
    # Each city's own pages, read for the 6 cities of 25,000 or more and proved
    # on every build (mt/scripts/build_mt_city_councils.py, 2026-11-28).
    "mt": [("mt/data/app/mt-city-councils.json", "geoid7")],
    # Each city's own pages, read for the 6 cities of 25,000 or more and proved
    # on every build (nv/scripts/build_nv_city_councils.py, 2026-11-28).
    "nv": [("nv/data/app/nv-city-councils.json", "geoid7")],
    # Each city's own pages, read for the 10 cities of 25,000 or more and
    # proved on every build (nm/scripts/build_nm_city_councils.py, 2026-11-28).
    "nm": [("nm/data/app/nm-city-councils.json", "geoid7")],
    # Each city's own pages, read for the 10 cities of 25,000 or more and
    # proved on every build (md/scripts/build_md_city_councils.py, 2026-11-28).
    "md": [("md/data/app/md-city-councils.json", "geoid7")],
    # Each city's own pages, read for the 13 cities of 25,000 or more and
    # proved on every build (id/scripts/build_id_city_councils.py, 2026-11-28).
    "id": [("id/data/app/id-city-councils.json", "geoid7")],
    # Each city's own pages, read for the 24 cities of 25,000 or more and
    # proved on every build (al/scripts/build_al_city_councils.py, 2026-11-28);
    # Dothan's six commissioners from the city's own district map.
    "al": [("al/data/app/al-city-councils.json", "geoid7")],
    # Each city's own pages, read for the 27 cities of 25,000 or more and
    # proved on every build (mo/scripts/build_mo_city_councils.py, 2026-11-28);
    # Kansas City's, Kirkwood's and Grandview's pages read once by hand.
    "mo": [("mo/data/app/mo-city-councils.json", "geoid7")],
    # Each city's or town's own pages, read for the 28 of 25,000 or more and
    # proved on every build (co/scripts/build_co_city_councils.py,
    # 2026-11-28); Loveland's, Englewood's and Fountain's pages read once by
    # hand.
    "co": [("co/data/app/co-city-councils.json", "geoid7")],
    # Each city's own pages, read for the 38 cities and metro townships of
    # 25,000 or more and proved on every build
    # (ut/scripts/build_ut_city_councils.py, 2026-11-28); Cottonwood Heights'
    # and Taylorsville's pages read once by hand, Sandy's through its feed.
    "ut": [("ut/data/app/ut-city-councils.json", "geoid7")],
    # Each city's own pages, read for the 45 cities of 25,000 or more and
    # proved on every build (wa/scripts/build_wa_city_councils.py,
    # 2026-11-28); Kent's, Richland's, Shoreline's, Wenatchee's, Walla
    # Walla's, Tumwater's and Spokane's pages read once by hand.
    "wa": [("wa/data/app/wa-city-councils.json", "geoid7")],
    # Each city's or town's own pages, read for the 31 of 25,000 or more and
    # proved on every build (az/scripts/build_az_city_councils.py,
    # 2026-11-28); Gilbert's, Peoria's, Tempe's, Yuma's, Goodyear's,
    # Buckeye's, Queen Creek's, Sierra Vista's and Kingman's pages read once
    # by hand.
    "az": [("az/data/app/az-city-councils.json", "geoid7")],
    # Each city's, town's or village's own pages, read for the 103 of 25,000
    # or more and proved on every build (fl/scripts/build_fl_city_councils.py,
    # 2026-11-29); Davie's, Delray Beach's, Lauderhill's, North Lauderdale's,
    # Ocala's, Palm Bay's, Plantation's, Sunrise's, Venice's, Wellington's and
    # Weston's pages read once by hand.
    "fl": [("fl/data/app/fl-city-councils.json", "geoid7")],
    # Each city's or town's own pages, read for the 119 of 25,000 or more and
    # proved on every build (tx/scripts/build_tx_city_councils.py,
    # 2026-11-29); 24 cities' pages read once by hand, Plano's and
    # Pflugerville's through the CivicPlus feed each page reads.
    "tx": [("tx/data/app/tx-city-councils.json", "geoid7")],
    # Every Pennsylvania municipality's mayor and governing body, keyed by
    # Census county subdivision. A city's or borough's Census place code is its
    # subdivision code ("42" and the last five digits), so the one file answers
    # the 47 townships and the 22 places of 25,000 or more (join "cousub10").
    "pa": [("pa/data/app/pa-municipal-officials.json", "cousub10")],
}

# A COUNTY SUBDIVISION THE CENSUS HAS RECODED SINCE 2020. docs/expected-
# governments.json carries each unit's 2020 census code; the app's map and
# rosters carry TIGERweb's current one. Mount Lebanon and Penn Hills,
# Pennsylvania, were townships in 2020 and are "municipality" in TIGERweb's
# current county subdivisions, each under a new code (read 2026-11-28: no
# record carries the 2020 code). 2020 code -> current code.
RECODED_SUBDIVISIONS = {"4200351696": "4200351794", "4200359032": "4200359040"}

# One file per city, so the unit is declared rather than keyed. A filename is
# not a key: `mi-grand-rapids-council-members.json` is a name somebody chose and
# the Census id is what the measurement carries, so the two are joined here once
# and the build fails if a declared id is not in the measurement.

CITY_FILES = {
    "ia": {"1912000": "ia/data/app/cedar-rapids-council-members.json",
           "1921000": "ia/data/app/dsm-council-members.json",
           "1982425": "ia/data/app/waterloo-council-members.json"},
    "mi": {"2605920": "mi/data/app/mi-battle-creek-commission-members.json",
           "2622000": "mi/data/app/mi-detroit-council-members.json",
           "2634000": "mi/data/app/mi-grand-rapids-council-members.json",
           "2641420": "mi/data/app/mi-jackson-council-members.json"},
    "ny": {"3651000": "ny/data/app/council-members.json"},
}

# Units whose governing body is their county's, joined to that county's record
# in the state's county roster. Without the join a unit the city roster leaves
# out because its county governs it reads as naming nobody, when the app names
# the body that governs it on another card. Louisiana's three: the Secretary of
# State's list names the Mayor and the New Orleans City Council as Orleans
# Parish's governing body and the Metropolitan Council as East Baton Rouge
# Parish's, and has no record for either city of its own; and the Census
# records Houma as a legal entity with no government of its own operating
# (FUNCSTAT N), where the City card says the parish governs. Re-audited every
# run: the unit must be one the measurement carries, the county record must
# name somebody, and a unit a city roster names too FAILS, because then one of
# the two joins is wrong.
COUNTY_GOVERNED_UNITS = {
    "la": ("la/data/app/la-parish-officials.json",
           {"2255000": "22071",    # New Orleans: Orleans Parish
            "2205000": "22033",    # Baton Rouge: East Baton Rouge Parish
            "2236255": "22109"}),  # Houma: Terrebonne Parish
}


# ---------------------------------------------------------------------------
# WHERE A BODY IS ELECTED BY DISTRICT, NAMES ARE NOT THE WHOLE ANSWER (Adam,
# 2026-10-15, "Keep maps"). The standard's test for levels 4 and 6 is that a
# reader clicking inside the unit is told who governs THAT POINT. A board
# elected at large answers that with its names. A board elected by ward or
# district does not: a reader is owed the one member whose district holds the
# point, and only a drawn district says which. So a unit whose body is elected
# by district counts as answered only where its districts are drawn. A seat
# that is elected countywide or citywide but must LIVE in a district (Indiana's
# county commissioners, Kentucky's commissioner-form fiscal courts) is an
# at-large seat and owes no map.
# ---------------------------------------------------------------------------

def _ky_county_maps_owed(B, records=None):
    """Kentucky counties whose fiscal court is elected by district.

    Read off each county's own `form` in the Department for Local Government's
    directory. Magistrates are elected from magisterial districts (KRS 25.010),
    and so are the Louisville Metro Council and the Lexington-Fayette Urban
    County Council. A commissioner-form court elects its commissioners
    countywide from residency districts (KRS 67.060), which owes no map.

    A county the fiscal-court layer draws owes nothing more, and which counties
    it draws is MEASURED off the shipped file, never listed here: the builder
    (ky/scripts/build_ky_county_districts.py) writes a county only when every
    one of its precincts is placed, and its --check holds that.
    """
    rel = "ky/data/app/ky-county-officials.json"
    with open(os.path.join(REPO_ROOT, rel), encoding="utf-8") as fh:
        doc = json.load(fh)
    drawn_rel = "ky/data/app/ky-county-districts.json"
    with open(os.path.join(REPO_ROOT, drawn_rel), encoding="utf-8") as fh:
        drawn = {f["properties"]["countyFips"] for f in json.load(fh)["features"]}
    stray = sorted(drawn - set(doc))
    if stray:
        fail("ky: `%s` draws counties %s, which the county roster does not carry"
             % (drawn_rel, ", ".join(stray)))
    by_district = {"magistrate", "metro", "urban-county"}
    at_large = {"commissioner"}
    owed = set()
    for fips, rec in doc.items():
        form = rec.get("form")
        if form not in by_district | at_large:
            fail("ky: `%s` gives county %s the form %r, which the county-map "
                 "test does not know. Say whether that court is elected by "
                 "district before it is scored." % (rel, fips, form))
        if form in by_district and fips not in drawn:
            owed.add(B.slug_of(rec["county"]))
    return owed


def _in_county_maps_owed(B):
    """Indiana counties whose fiscal body seats members by district.

    A county council elects four members from districts and three at large
    (IC 36-2-3-4), so every council carrying a seat that is not at large owes a
    map. Daviess labels its four district seats only as "County Council
    Member", which is why the test is "not at large" rather than "says
    District". County commissioners are elected by the whole county from
    residency districts (IC 36-2-2-4) and owe none, except in Lake and St.
    Joseph, which elect them by district; both councils are elected by district
    too, so those two counties are owed a map either way. Marion County is governed by
    the Indianapolis City-County Council, elected from 25 districts, and is not
    in the council file.
    """
    rel = "in/data/app/in-county-councils.json"
    with open(os.path.join(REPO_ROOT, rel), encoding="utf-8") as fh:
        doc = json.load(fh)
    owed = set()
    for fips, rec in doc.items():
        seats = [str(s.get("seat") or "") for s in rec.get("seats") or []]
        if any(s and not re.search(r"\bat[- ]large\b", s, re.I)
               for s in seats):
            owed.add(B.slug_of(rec["county"]))
    owed.add(B.slug_of("Marion"))
    return owed


def _in_county_maps_drawn(B):
    """Indiana counties whose council districts the app draws.

    Read off the shipped district file itself (in/scripts/
    build_in_council_districts.py), so a county counts as drawn exactly when a
    reader can click inside one of its districts. Marion's features are the
    Indianapolis City-County Council's 25 districts.
    """
    rel = "in/data/app/in-council-districts.json"
    with open(os.path.join(REPO_ROOT, rel), encoding="utf-8") as fh:
        doc = json.load(fh)
    return {B.slug_of(f["properties"]["county"]) for f in doc["features"]}


def _in_county_maps_undrawn(B, records):
    """Indiana counties owed a council map that the shipped file does not draw."""
    return _in_county_maps_owed(B) - _in_county_maps_drawn(B)


def _il_county_maps_owed(B, records):
    """Illinois counties whose board is elected by district and is not drawn.

    A county's roster keys its members by district when its board is elected
    that way, and a board elected at large rides the shared commissioners file,
    which carries no districts. The county-board layer draws a county exactly
    when its dispatch table carries that county's `key:`, so a named county
    with districted members and no key is owed a map. Read from il/index.html
    rather than listed, because counties join the dispatch table weekly.
    """
    with open(os.path.join(REPO_ROOT, "il", "index.html"), encoding="utf-8") as fh:
        text = fh.read()
    mark = '    id: "county-board",\n'
    if mark not in text:
        fail("il: il/index.html no longer registers county-board in the shape "
             "the county-map test reads, so it cannot tell which counties draw "
             "their board districts.")
    start = text.index(mark)
    end = re.compile(r"\n  \}\);\n").search(text, start)
    drawn = set(re.findall(r'key: "([a-z-]+)"', text[start:end.start()]
                           if end else ""))
    if len(drawn) < 2:
        fail("il: parsed %d counties out of the county-board dispatch table — "
             "it has changed shape" % len(drawn))
    owed = set()
    for name, rec in records.items():
        if rec.get("districts") and B.slug_of(name) not in drawn:
            owed.add(B.slug_of(name))
    return owed


def _ia_county_maps_owed(B, records):
    """Iowa counties whose supervisors are elected by district and unmatched.

    The county board directory gives each county's plan: Plan 1 elects at
    large, Plan 2 at large from residency districts, and Plan 3 by district
    (Iowa Code 331.206). A county "transitioning" to districts still has a
    board elected at large. The supervisor-district layer draws every Plan 3
    county, so what a Plan 3 county can still lack is the pairing: a roster
    that names its supervisors without saying which district each holds tells
    a reader the board, not the one member whose district holds the point.
    """
    rel = "ia/data/app/ia-county-board-directory.json"
    with open(os.path.join(REPO_ROOT, rel), encoding="utf-8") as fh:
        doc = json.load(fh)
    rel_geo = "ia/data/app/ia-supervisor-districts.json"
    with open(os.path.join(REPO_ROOT, rel_geo), encoding="utf-8") as fh:
        drawn = {f["properties"].get("COUNTY")
                 for f in json.load(fh).get("features") or []}
    by_district = {"PLAN 3"}
    at_large = {"PLAN 1", "PLAN 2", "TRANSITIONING"}
    owed = set()
    for fips, rec in doc.items():
        plan = rec.get("plan")
        if plan not in by_district | at_large:
            fail("ia: `%s` gives county %s the plan %r, which the county-map "
                 "test does not know. Say whether that board is elected by "
                 "district before it is scored." % (rel, fips, plan))
        if plan not in by_district:
            continue
        name = rec["county"]
        named = records.get(name) or {}
        if name not in drawn or not named.get("districts"):
            owed.add(B.slug_of(name))
    return owed


def _ms_county_maps_owed(B, records):
    """Mississippi counties whose supervisor districts are not drawn.

    Every county's five supervisors are each elected from one of its five
    districts, so every county owes a map. Which counties the layer draws is
    read off the shipped districts file, never listed here; build_county_pages'
    own Mississippi adapter already holds that file to the app's list of drawn
    counties, and this holds it to the roster.
    """
    rel = "ms/data/app/ms-supervisor-districts.json"
    with open(os.path.join(REPO_ROOT, rel), encoding="utf-8") as fh:
        drawn = {(f.get("properties") or {}).get("county")
                 for f in json.load(fh).get("features") or []}
    named = {re.sub(r" County$", "", name) for name in records}
    drawn = {re.sub(r" County$", "", name or "") for name in drawn}
    stray = sorted(drawn - named)
    if stray:
        fail("ms: `%s` draws %s, which the county roster does not name"
             % (rel, ", ".join(stray)))
    return {B.slug_of(name) for name in records
            if re.sub(r" County$", "", name) not in drawn}


def _la_county_maps_owed(B, records):
    """Louisiana parishes whose governing body's districts are not drawn.

    A parish whose record seats its members by ward or district owes a map, and
    on 2026-10-20 that was all 64: the Secretary of State's list gives a ward or
    district for every seat but the at-large ones seven councils elect besides.
    Which parishes the layer draws is read off the shipped districts file, never
    listed here; build_county_pages' own Louisiana adapter already holds that
    file to the app's list of drawn parishes, and this holds it to the roster.
    """
    rel = "la/data/app/la-parish-districts.json"
    with open(os.path.join(REPO_ROOT, rel), encoding="utf-8") as fh:
        drawn = {re.sub(r" Parish$", "",
                        (f.get("properties") or {}).get("parish") or "")
                 for f in json.load(fh).get("features") or []}
    stray = sorted(drawn - set(records))
    if stray:
        fail("la: `%s` draws %s, which the parish roster does not name"
             % (rel, ", ".join(stray)))
    return {B.slug_of(name) for name, rec in records.items()
            if rec.get("districts") and name not in drawn}


def _mo_county_maps_owed(B, records):
    """Missouri counties whose commission or council districts are not drawn.

    Every county's body seats members by district: a commission's two
    associate commissioners each from half the county (RSMo 49.010), and the
    four charter counties' councils and legislature from their own districts
    beside any at-large seats. So a county whose record carries district
    sections owes a map. Which counties the layer draws is read off the
    shipped districts file, never listed here; build_county_pages' own
    Missouri adapter already holds that file's seats to the roster, and this
    holds its counties to the roster.
    """
    rel = "mo/data/app/mo-commission-districts.json"
    with open(os.path.join(REPO_ROOT, rel), encoding="utf-8") as fh:
        drawn = {re.sub(r" County$", "",
                        (f.get("properties") or {}).get("county") or "")
                 for f in json.load(fh).get("features") or []}
    stray = sorted(drawn - set(records))
    if stray:
        fail("mo: `%s` draws %s, which the county roster does not name"
             % (rel, ", ".join(stray)))
    return {B.slug_of(name) for name, rec in records.items()
            if rec.get("districts") and name not in drawn}


def _ga_county_maps_owed(B, records):
    """Georgia counties whose commission is elected by district and not drawn.

    Which seats a district's voters elect, rather than the whole county's, is
    read off the county map check's record (ga/data/source/county-map-check.json,
    written by ga/scripts/check_ga_county_maps.py), which says for every
    commission contest on the results site whether the precincts that voted
    in it were one district's or the whole county's. A county owes a map when
    it is not drawn and either a contest of its commission was voted by
    district, or the map office lists a commission map the check could not
    settle (untested, untestable or in conflict), because nothing then shows
    its seats are elected countywide. A county whose contests were all voted
    countywide owes none (Adam, 2026-10-15: a seat elected countywide that
    must live in a district is an at-large seat), and neither does a sole
    commissioner. Which counties the layer draws is read off the shipped
    counties file, never listed here.
    """
    rel = "ga/data/source/county-map-check.json"
    with open(os.path.join(REPO_ROOT, rel), encoding="utf-8") as fh:
        check = json.load(fh)
    drawn_rel = "ga/data/app/ga-board-district-counties.json"
    with open(os.path.join(REPO_ROOT, drawn_rel), encoding="utf-8") as fh:
        drawn_doc = json.load(fh)
    drawn = {(rec or {}).get("county") for rec in drawn_doc.values()
             if (rec or {}).get("commission")}
    roster_rel = "ga/data/app/ga-county-officials.json"
    with open(os.path.join(REPO_ROOT, roster_rel), encoding="utf-8") as fh:
        roster = {(rec or {}).get("county") for rec in json.load(fh).values()}
    stray = sorted(drawn - roster)
    if stray:
        fail("ga: `%s` draws %s, which the county roster does not carry"
             % (drawn_rel, ", ".join(stray)))
    unsettled = {"untested", "untestable", "conflicts"}
    known = {"passes", "voted-countywide"} | unsettled
    by_district = set()
    for m in check.get("maps") or []:
        if m.get("body") != "commission":
            continue
        if m.get("verdict") not in known:
            fail("ga: `%s` gives %s's commission map the verdict %r, which the "
                 "county-map test does not know. Say whether that county owes "
                 "a map before it is scored." % (rel, m.get("county"),
                                                m.get("verdict")))
        if m.get("verdict") in unsettled or any(
                c.get("voted") == "by district" for c in m.get("contests") or []):
            by_district.add(m.get("county"))
    for c in check.get("contests_without_a_map") or []:
        if "ommission" in (c.get("contest") or "") and \
                c.get("voted") == "by district":
            by_district.add((c.get("county") or "").title())
    return {B.slug_of(name) for name in records
            if name in by_district and name not in drawn}


def _nm_county_maps_owed(B, records):
    """New Mexico counties whose board seats members by district and whose
    districts are not drawn.

    A county is elected by district when a seat its board holds, or a seat on
    the 3 November 2026 ballot, is a district (nm-county-commissioners.json,
    nm/scripts/build_nm_county_commissioners.py): so Harding, Hidalgo and
    Sierra, whose boards are at large until their first district members take
    office on 1 January 2027, owe a map with the rest. Los Alamos and Union
    elect at large and owe none. Which counties the layer draws is read off
    the shipped districts file, and held to the roster's own `drawn` flags.
    """
    rel = "nm/data/app/nm-county-commissioners.json"
    with open(os.path.join(REPO_ROOT, rel), encoding="utf-8") as fh:
        boards = {re.sub(r" County$", "", (rec or {}).get("county") or ""): rec
                  for k, rec in json.load(fh).items() if not k.startswith("_")}
    map_rel = "nm/data/app/nm-commission-districts.json"
    with open(os.path.join(REPO_ROOT, map_rel), encoding="utf-8") as fh:
        drawn = {re.sub(r" County$", "", (f.get("properties") or {}).get("county") or "")
                 for f in json.load(fh).get("features") or []}
    flagged = {name for name, rec in boards.items() if rec.get("drawn")}
    if flagged != drawn:
        fail("nm: `%s` draws %s and `%s` marks %s as drawn"
             % (map_rel, ", ".join(sorted(drawn)) or "nothing", rel,
                ", ".join(sorted(flagged)) or "nothing"))
    by_district = {name for name, rec in boards.items()
                   if any(str(s.get("seat", "")).startswith("District")
                          for s in rec.get("seats") or [])
                   or any(str(l).startswith("District") for l in rec.get("ballot2026") or {})}
    return {B.slug_of(name) for name in records
            if name in by_district and name not in drawn}


def _no_layer(derive):
    """A state whose county-government level draws no county district."""
    def wrapped(B, records):
        return derive(B)
    wrapped.draws_none = True
    return wrapped


def _mt_county_maps_owed(B, records):
    """Montana counties whose commission is elected by district: the six whose
    seats each answer to one district's voters, and Chouteau, whose seat on the
    3 November 2026 ballot did (`elected` and `elected2026` in
    mt-county-commissioners.json, mt/scripts/build_mt_county_commissioners.py),
    less the counties the County Commissioner District layer draws
    (mt-commission-districts.json; Chouteau is gap mt-commission-district-maps)."""
    rel = "mt/data/app/mt-county-commissioners.json"
    with open(os.path.join(REPO_ROOT, rel), encoding="utf-8") as fh:
        boards = {re.sub(r" County$", "", (rec or {}).get("county") or ""): rec
                  for k, rec in json.load(fh).items() if not k.startswith("_")}
    by_district = {name for name, rec in boards.items()
                   if "byDistrict" in (rec.get("elected"), rec.get("elected2026"))}
    with open(os.path.join(REPO_ROOT, "mt/data/app/mt-commission-districts.json"),
              encoding="utf-8") as fh:
        drawn = {re.sub(r" County$", "", (f.get("properties") or {}).get("county") or "")
                 for f in json.load(fh).get("features") or []}
    # a county drawn although its seats are not all elected by district would
    # be drawing what the County card says it does not need
    if drawn - by_district:
        fail("mt: mt-commission-districts.json draws %s, which the roster does not mark "
             "byDistrict" % ", ".join(sorted(drawn - by_district)))
    return {B.slug_of(name) for name in records if name in by_district and name not in drawn}


def _council_maps_owed(tag):
    """Nevada's, Utah's, Wyoming's, Colorado's, Alabama's and Maryland's counties with a seat elected by district
    or a seat whose county's page does not say who elects it (`byWard` or
    `byUnknown` in <tag>-county-commissioners.json, written through
    scripts/city_councils.py by <tag>/scripts/build_<tag>_county_commissioners.py):
    nothing shows those seats are elected countywide, and no district is drawn
    (gaps nv-, ut-, wy-, co- and al-commission-district-maps, and md-county-officials). A county whose
    record does not carry `wardsDrawn: false` has its districts drawn on the
    County Commission District layer (<tag>-commission-districts.json, which
    the commissioners builder's --check holds to the seats): Alabama's six,
    Colorado's three, Clark in Nevada, and Salt Lake and Grand in Utah."""
    def owed_maps(B, records):
        rel = "%s/data/app/%s-county-commissioners.json" % (tag, tag)
        with open(os.path.join(REPO_ROOT, rel), encoding="utf-8") as fh:
            boards = {re.sub(r" County$", "", (rec or {}).get("name") or ""): rec
                      for rec in json.load(fh).values()}
        owed = {name for name, rec in boards.items()
                if any(s.get("byUnknown") or (s.get("byWard") and rec.get("wardsDrawn") is False)
                       for s in rec.get("seats") or [])}
        return {B.slug_of(name) for name in records if name in owed}
    return owed_maps


def _me_county_maps_owed(B, records):
    """Maine counties whose districts the County Commissioner District layer
    does not draw: each commissioner is elected by the voters of one district
    (me/scripts/build_me_county_commissioners.py, WHICH SEAT IS YOURS), and the
    layer draws every county's from the state's map (me-commission-districts.json),
    so a county is owed only if that file stops carrying it."""
    with open(os.path.join(REPO_ROOT, "me/data/app/me-commission-districts.json"),
              encoding="utf-8") as fh:
        drawn = {re.sub(r" County$", "", (f.get("properties") or {}).get("county") or "")
                 for f in json.load(fh).get("features") or []}
    return {B.slug_of(name) for name in records if name not in drawn}


# A STATE WHOSE ENTRY DRAWS NO DISTRICT is wrapped in `_no_layer`,
# and the audit below fails the day its county-government entry gains a layer,
# because which counties that layer draws then has to be measured. A state
# whose entry draws some (Illinois, Iowa, Kentucky, Indiana) measures it itself.
COUNTY_MAPS_OWED = {
    "ky": _ky_county_maps_owed,
    "in": _in_county_maps_undrawn,
    "il": _il_county_maps_owed,
    "ia": _ia_county_maps_owed,
    "ms": _ms_county_maps_owed,
    "la": _la_county_maps_owed,
    "mo": _mo_county_maps_owed,
    "ga": _ga_county_maps_owed,
    "nm": _nm_county_maps_owed,
    "me": _me_county_maps_owed,
    "mt": _mt_county_maps_owed,
    "nv": _council_maps_owed("nv"),
    "ut": _council_maps_owed("ut"),
    "wy": _council_maps_owed("wy"),
    "co": _council_maps_owed("co"),
    "al": _council_maps_owed("al"),
    "md": _council_maps_owed("md"),
}


def county_maps_owed(tag, counties, B):
    """The counties that name a body elected by district and draw no district."""
    derive = COUNTY_MAPS_OWED.get(tag)
    if derive is None:
        return set()
    entry = ANSWERS[tag]["county-government"]
    if getattr(derive, "draws_none", False) and (
            entry.verdict != "depth" or entry.layers):
        fail("%s: the county-map test assumes this state draws no county "
             "district, and its county-government entry now names %s. Measure "
             "which counties that layer draws and narrow COUNTY_MAPS_OWED."
             % (tag, ", ".join(entry.layers) or entry.verdict))
    records = counties.get(tag, {})
    owed = derive(B, records)
    known = {B.slug_of(n) for n in records}
    stray = sorted(owed - known)
    # Illinois and Iowa may owe a map for a county they do not name yet; that
    # county is open on names already, and the set is intersected with the
    # named counties before it is scored. Indiana names every county it
    # derives from, so a stray there is a misread file; Kentucky's derive
    # checks its own drawn file against its roster.
    if stray and getattr(derive, "draws_none", False):
        fail("%s: COUNTY_MAPS_OWED names %s, which is not a county this state's "
             "rosters carry" % (tag, ", ".join(stray)))
    return owed


# Counties that a city government governs, credited to the county tier when the
# city's own roster names its council. New York City's five boroughs are five
# counties with no county legislature: the City Council is their government,
# elected from 51 drawn districts.
CITY_GOVERNED_COUNTIES = {
    "ny": (("Bronx", "Kings", "New York", "Queens", "Richmond"),
           "ny/data/app/council-members.json"),
}


def city_governed_counties(tag, B):
    names, rel = CITY_GOVERNED_COUNTIES.get(tag, ((), None))
    if not names:
        return set()
    with open(os.path.join(REPO_ROOT, rel), encoding="utf-8") as fh:
        doc = json.load(fh)
    if not _named_anywhere(doc):
        fail("%s: `%s` is credited with governing %s and names nobody"
             % (tag, rel, ", ".join(names)))
    return {B.slug_of(n) for n in names}


# A zone is Springfield, Missouri's word for its council districts, and
# Joplin's for seats its whole city elects (WARD_MAPS says which).
WARD_ELECTED = re.compile(r"\b(ward|district|zone)\b", re.I)
WARD_KEYS = ("seat", "district", "ward", "role", "office", "label")


def elects_by_ward(record):
    """Does this unit's roster seat anybody by ward or district?

    A roster keyed by `districts` or `wards`, or a seat, role or office whose
    wording names a ward or a district. It is a SWEEP, not the decision: what
    it finds must be listed in WARD_MAPS as drawn, owed or elected at large, so
    a ward-electing city cannot pass the level on its names alone by being
    missed here and read as at large.
    """
    stack = [record]
    while stack:
        x = stack.pop()
        if isinstance(x, dict):
            for k, v in x.items():
                if k in ("districts", "wards") and v:
                    return True
                if k in WARD_KEYS and isinstance(v, str) \
                        and WARD_ELECTED.search(v):
                    return True
                stack.append(v)
        elif isinstance(x, list):
            stack.extend(x)
    return False


# Measured 2026-10-15 over every named unit at the floor. `drawn` is "all" where
# one layer draws every ward the state's rosters seat (Wisconsin's statewide
# aldermanic layer, New York City's council layer), and otherwise the units the
# app draws. `owed` are units elected by ward or district with no drawn wards;
# `at_large` are units the sweep finds whose district seats are elected by the
# whole city, with the reason. A unit the sweep finds in none of the three FAILS
# the build, and so does an entry the sweep no longer finds.
# Kennewick, Mount Vernon, Camas, Bellingham and Walla Walla tie council seats
# to wards (wa/scripts/build_wa_city_councils.py, 2026-11-28).
WA_WARDS_CITYWIDE = ("the Secretary of State's precinct results for the general elections "
                     "of 7 November 2023 and 4 November 2025 put each of its ward contests "
                     "on the ballot in every precinct of the city, so the whole city elects "
                     "each ward seat, as RCW 35.18.020 allows")
WARD_MAPS = {
    "il": dict(
        drawn={"1701114", "1703012", "1704845", "1705092", "1705573",
               "1706613", "1709642", "1710487", "1714000", "1714026",
               "1719642", "1722697", "1724582", "1728326", "1730926",
               "1738570", "1744225", "1749867", "1753559", "1754638",
               "1754820", "1755249", "1757225", "1757875", "1759000",
               "1762367", "1765000", "1765078", "1770122", "1772000",
               "1779293", "1718563"},
        owed={"1712385": "Champaign", "1777005": "Urbana"}),
    "wi": dict(drawn="all"),
    "ny": dict(drawn="all"),
    "ia": dict(
        drawn={"1912000", "1921000", "1982425",
               # nine more on 2026-10-15, ia/scripts/build_ia_city_wards.py
               "1901855", "1906355", "1911755", "1919000", "1922395",
               "1949485", "1949755", "1950160", "1983910"},
        at_large={"1938595": "Iowa City's charter nominates its district "
                             "council members by district and elects them by "
                             "the whole city"}),
    "mi": dict(
        drawn={"2605920", "2622000", "2629000", "2634000", "2638640",
               "2641420", "2646000", "2653780", "2656320", "2665440",
               "2682960", "2684000", "2606020"},
        owed={"2603000": "Ann Arbor", "2642820": "Kentwood"}),
    # Minnesota's 22 are drawn by one layer, mn/scripts/build_mn_city_wards.py,
    # which reads the cities off the city council roster.
    "mn": dict(
        drawn={"2702908", "2706382", "2706616", "2707966", "2710972",
               "2713114", "2717000", "2718674", "2722814", "2739878",
               "2743000", "2743252", "2743864", "2749300", "2751730",
               "2753026", "2754214", "2754880", "2756896", "2757220",
               "2758000", "2771032"}),
    # Kentucky's city roster carries no ward labels, so the sweep finds nothing
    # there; the two councils elected by district are declared. Louisville's
    # Metro Council answers both of the Census's Louisville places. Both are
    # drawn by the fiscal-court layer from the governments' own council maps
    # (2026-10-15).
    "ky": dict(
        drawn={"2148006", "2148000", "2146027"},
        declared={"2148006", "2148000", "2146027"}),
    # Indianapolis's council districts are the City-County Council's, drawn by
    # the County Council District layer for Marion County.
    "in": dict(
        drawn={"1836003",
               # eleven more on 2026-10-26, in/scripts/build_in_city_wards.py
               "1805860", "1820728", "1828386", "1829898", "1838358",
               "1842426", "1852326", "1854180", "1860246", "1878326",
               "1882700"},
        owed={"1801468": "Anderson", "1808416": "Brownsburg",
              "1810342": "Carmel", "1814734": "Columbus",
              "1822000": "Evansville",
              "1823278": "Fishers", "1825000": "Fort Wayne",
              "1825450": "Franklin", "1840392": "Kokomo",
              "1840788": "Lafayette", "1846908": "Marion", "1848528": "Merrillville",
              "1848798": "Michigan City", "1849932": "Mishawaka",
              "1851876": "Muncie", "1861092": "Portage",
              "1864260": "Richmond", "1868220": "Schererville", "1871000": "South Bend",
              "1875428": "Terre Haute", "1882862": "West Lafayette",
              "1886372": "Zionsville"}),
    # Arkansas's twelve that elect by ward are drawn by one layer,
    # ar/scripts/build_ar_city_wards.py, which reads the cities off the seats
    # file. The other seven tie every seat to a ward and elect it citywide,
    # measured from the ballot (2026-10-16, ar/scripts/build_ar_city_councils.py
    # says how): every seat's contest was on as many precincts as the mayor's.
    "ar": dict(
        drawn={"0505290", "0515190", "0523290", "0524550", "0533400",
               "0541000", "0550450", "0553390", "0555310", "0561670",
               "0563800", "0568810"},
        at_large={
            "0504840": "Bella Vista ties each council seat to a ward and "
                       "elects every one by the whole city",
            "0505320": "Bentonville ties each council seat to a ward and "
                       "elects every one by the whole city",
            "0510300": "Cabot ties each council seat to a ward and elects "
                       "every one by the whole city",
            "0534750": "Jacksonville ties each council seat to a ward and "
                       "elects every one by the whole city",
            "0535710": "Jonesboro ties each council seat to a ward and "
                       "elects every one by the whole city",
            "0560410": "Rogers ties each council seat to a ward and elects "
                       "every one by the whole city",
            "0566080": "Springdale ties each council seat to a ward and "
                       "elects every one by the whole city"}),
    # South Carolina's twelve that elect by district or ward are drawn by one
    # layer, sc/scripts/build_sc_city_wards.py, which reads the places off the
    # seats file. Anderson elects Seats 1 to 6 by district and publishes those
    # districts only as pictures in PDF files, so they are owed; its roster
    # labels its seats "Seat 1" to "Seat 8", so the sweep cannot find it and it
    # is declared. The other four elect every seat by the whole place and seat
    # nobody by district, so the sweep does not find them either.
    "sc": dict(
        drawn={"4500550", "4513330", "4516000", "4525810", "4530850",
               "4530985", "4534045", "4550875", "4561405", "4568290",
               "4570270", "4570405"},
        owed={"4501360": "Anderson"},
        declared={"4501360"}),
    # Tennessee's eleven drawn are drawn by one layer,
    # tn/scripts/build_tn_city_wards.py, which reads the cities off the seats
    # file, Memphis's districts and super districts from two maps of its own,
    # Chattanooga's from a copy the city publishes beside the map its own
    # server will not let this project read, and Hendersonville's from Sumner
    # County's copy (2026-10-17); Knoxville and Lebanon elect by district or
    # ward and their maps cannot be drawn (tn/scripts/build_tn_city_councils.py
    # says why for each), so they are owed. Nashville's Metropolitan Council
    # districts are Davidson County's commission districts, drawn and named by
    # the county commission layer, and its roster names only the mayor and vice
    # mayor, so the sweep cannot find it and it is declared. Spring Hill and
    # Bristol tie seats to districts or wards and elect them by the whole city
    # (2026-10-16, read from each city's charter or results). Knoxville did
    # too until 2025, and its 2025 district contests were each on its own
    # district's precincts alone.
    "tn": dict(
        drawn={"4714000", "4715160", "4715400", "4716540", "4727740",
               "4728540", "4733280", "4737640", "4748000", "4750280",
               "4750780", "4752006"},
        owed={"4740000": "Knoxville", "4741520": "Lebanon"},
        at_large={
            "4708540": "Bristol elects the members from its three council "
                       "districts by the whole city",
            "4770580": "Spring Hill ties two aldermen to each ward and elects "
                       "every one by the whole city"},
        declared={"4752006"}),
    # North Carolina's seventeen that elect members by district or ward are
    # drawn by one layer, nc/scripts/build_nc_city_wards.py, which reads the
    # places off the seats file, twelve from the city's own map and five from
    # its county's. Durham, Concord, Hickory and Morrisville tie seats to wards
    # or districts and elect every seat by the whole place, measured from
    # the precincts each contest was on in the State Board of Elections'
    # results (2026-10-16, nc/scripts/build_nc_city_councils.py says how).
    "nc": dict(
        drawn={"3710740", "3712000", "3722920", "3725580", "3726880",
               "3728000", "3728080", "3731400", "3734200", "3744220",
               "3746340", "3755000", "3757500", "3759280", "3764740",
               "3774540", "3775000"},
        at_large={
            "3714100": "Concord ties each council seat to a district and "
                       "elects every one by the whole city",
            "3719000": "Durham ties three council seats to wards and elects "
                       "every one by the whole city",
            "3731060": "Hickory ties each council seat to a ward and elects "
                       "every one by the whole city",
            "3744520": "Morrisville ties four council seats to districts and "
                       "elects every one by the whole town"}),
    # Oklahoma's ten drawn are drawn by one layer,
    # ok/scripts/build_ok_city_wards.py, which reads the cities off the seats
    # file, each from the city's own map: Lawton's since 2026-10-21, when the
    # city answered Ask ok-lawton-ward-map by pointing to its public ward map,
    # which draws the same layer. Muskogee elects by ward and its map cannot
    # be drawn (ok/scripts/build_ok_city_councils.py says why), so it is owed.
    # Broken Arrow, Owasso, Jenks and Edmond tie seats to wards and elect them
    # by the whole city, read from each city's charter or council page
    # (2026-10-16). Stillwater's council has no wards, so the sweep does not
    # find it.
    "ok": dict(
        drawn={"4004450", "4006400", "4023950", "4041850", "4048350",
               "4049200", "4052500", "4055000", "4066800", "4075000"},
        owed={"4050050": "Muskogee"},
        at_large={
            "4009050": "Broken Arrow ties four council seats to wards and "
                       "elects every seat by the whole city",
            "4023200": "Edmond's wards nominate their council members and "
                       "the whole city elects every one",
            "4037800": "Jenks ties six council seats to wards and elects "
                       "every seat by the whole city",
            "4056650": "Owasso ties each council seat to a ward and elects "
                       "every one by the whole city"}),
    # Mississippi's nine are drawn by one layer, ms/scripts/build_ms_city_wards.py,
    # which draws a city only where its current plan is confirmed; its
    # NOT_DRAWN table says why each of the others is not. The drawn set is
    # held to the shipped file below, so it cannot outlive a city the layer
    # stops drawing.
    "ms": dict(
        drawn={"2808300", "2814420", "2829700", "2836000", "2854040",
               "2854840", "2855760", "2869280", "2874840"},
        drawn_file=("ms/data/app/ms-city-wards.json", "geoid"),
        owed={"2806220": "Biloxi", "2831020": "Hattiesburg",
              "2833700": "Horn Lake", "2844520": "Madison",
              "2846640": "Meridian"}),
    # Louisiana's ten that the city roster names all seat members by district.
    # The City Council District layer draws four of them, la/scripts/
    # build_la_city_wards.py, only where the city's current plan is
    # confirmed; its NOT_DRAWN table says why each of the other six is not
    # (gap la-municipal-ward-lines). New Orleans, Baton Rouge and Houma are
    # governed by their parishes' bodies (COUNTY_GOVERNED_UNITS), and the
    # parish-district layer draws Orleans's, East Baton Rouge's and
    # Terrebonne's districts, which are theirs. Both halves are held to the
    # shipped files, in both directions.
    "la": dict(
        drawn={"2205000", "2208920", "2213960", "2236255", "2240735",
               "2255000", "2270805"},
        drawn_file=("la/data/app/la-city-wards.json", "geoid"),
        county_drawn=("la/data/app/la-parish-districts.json", "parishfips"),
        owed={"2200975": "Alexandria", "2239475": "Kenner",
              "2241155": "Lake Charles", "2251410": "Monroe",
              "2254035": "New Iberia", "2270000": "Shreveport"}),
    # Virginia's nine cities at the floor whose councils are elected by ward
    # or district are drawn by the Supervisor or Council District layer, which
    # draws every district the names file seats anybody in
    # (va/scripts/build_va_local_districts.py --check holds the two files to
    # each other). Its other cities and both towns elect at large.
    "va": dict(
        drawn={"5129744", "5147672", "5156000", "5157000", "5161832",
               "5167000", "5176432", "5182000", "5186720"}),
    # Charleston elects 20 of its 26 council members by ward, and the City
    # Council Ward layer draws all 20 from the city's own map.
    "wv": dict(
        drawn={"5414600"},
        drawn_file=("wv/data/app/wv-city-wards.json", "geoid")),
    # The cities of 25,000 or more in Kansas, Nebraska, North Dakota and South
    # Dakota that elect members by ward or district (each state's
    # build_<tag>_city_councils.py says how each city elects). The City
    # Council District layer draws 16 of the 20 (2026-11-28), each state's
    # build_<tag>_city_wards.py from the map the city or its county
    # publishes; the four owed are each council builder's NOT_DRAWN (Lenexa,
    # whose only map this project may not read, Shawnee and Leawood, whose
    # maps are unequal on the 2020 census, and Rapid City, which publishes its
    # wards only as a PDF). The others elect every seat by the whole city.
    "ks": dict(
        drawn={"2079000", "2053775", "2036000", "2052575", "2071000",
               "2033625", "2017800"},
        drawn_file=("ks/data/app/ks-city-wards.json", "geoid"),
        owed={"2064500": "Shawnee", "2039350": "Lenexa",
              "2039075": "Leawood"}),
    "ne": dict(
        drawn={"3137000", "3128000", "3103950", "3119595", "3117670",
               "3121415"},
        drawn_file=("ne/data/app/ne-city-wards.json", "geoid")),
    "nd": dict(
        drawn={"3832060"},
        drawn_file=("nd/data/app/nd-city-wards.json", "geoid")),
    "sd": dict(
        drawn={"4659020", "4600100"},
        drawn_file=("sd/data/app/sd-city-wards.json", "geoid"),
        owed={"4652980": "Rapid City"}),
    # Anchorage's six assembly districts each elect two members, drawn from
    # the Municipality's own map (ak/scripts/build_ak_city_wards.py,
    # 2026-11-28). Juneau's guide for candidates says every voter in the city
    # and borough votes for every seat, its district seats included.
    "ak": dict(
        drawn={"0203000"},
        drawn_file=("ak/data/app/ak-city-wards.json", "geoid"),
        at_large={
            "0236400": "Juneau ties six assembly seats to two districts and "
                       "every voter in the city and borough votes for each"}),
    # Burlington's eight wards and four districts each elect a councilor,
    # drawn from the city's own ward map, each district its two wards joined
    # as the charter sets them (vt/scripts/build_vt_city_wards.py, 2026-11-28).
    "vt": dict(
        drawn={"5010675"},
        drawn_file=("vt/data/app/vt-city-wards.json", "geoid")),
    # Portland's five districts and Lewiston's seven wards each elect a
    # councilor, drawn from each city's own map
    # (me/scripts/build_me_city_wards.py, 2026-11-28). South Portland's charter
    # (section 207) has the whole city elect each district's councilor.
    "me": dict(
        drawn={"2360545", "2338740"},
        drawn_file=("me/data/app/me-city-wards.json", "geoid"),
        at_large={
            "2371990": "South Portland ties five seats to its districts and "
                       "the whole city elects each"}),
    # Cheyenne's and Casper's three wards each elect three members, drawn from
    # the map each city or its joint GIS office publishes
    # (wy/scripts/build_wy_city_wards.py, 2026-11-28). Gillette's map server
    # reset every connection, and Laramie publishes its ward map only as a
    # picture.
    "wy": dict(
        drawn={"5613900", "5613150"},
        drawn_file=("wy/data/app/wy-city-wards.json", "geoid"),
        owed={"5631855": "Gillette", "5645050": "Laramie"}),
    # Billings' five wards and Missoula's six each elect two members, and
    # Butte-Silver Bow's twelve districts one commissioner each, drawn from the
    # map each city publishes (mt/scripts/build_mt_city_wards.py, 2026-11-28).
    "mt": dict(
        drawn={"3006550", "3050200", "3011397"},
        drawn_file=("mt/data/app/mt-city-wards.json", "geoid")),
    # The wards of Las Vegas, Henderson, Reno, North Las Vegas and Sparks each
    # elect one member, drawn from the map each city publishes, or Clark
    # County's for North Las Vegas (nv/scripts/build_nv_city_wards.py,
    # 2026-11-28). Carson City's charter (section 2.010) has the whole city
    # elect every supervisor.
    "nv": dict(
        drawn={"3240000", "3231900", "3260600", "3251800", "3268400"},
        drawn_file=("nv/data/app/nv-city-wards.json", "geoid"),
        at_large={
            "3209700": "Carson City ties four supervisor seats to its wards and "
                       "the whole city elects each"}),
    # Each district or ward elects its own members in all ten cities; eight
    # are drawn from the map each city publishes (nm/scripts/build_nm_city_wards.py,
    # 2026-11-28). Las Cruces publishes its map only on a server whose
    # robots.txt disallows this project's reader, and Farmington publishes
    # none this project could read.
    "nm": dict(
        drawn={"3502000", "3563460", "3570500", "3564930", "3532520", "3516420",
               "3512150", "3501780"},
        drawn_file=("nm/data/app/nm-city-wards.json", "geoid"),
        owed={"3539380": "Las Cruces", "3525800": "Farmington"}),
    # Seven of the ten cities elect members by district or ward; six are drawn
    # from the map each city publishes (md/scripts/build_md_city_wards.py,
    # 2026-11-28). Frederick's council page links to a map that draws no
    # districts, and the layer behind it is no longer on its map server.
    # Gaithersburg, Rockville and Hagerstown elect every member at large.
    "md": dict(
        drawn={"2404000", "2401600", "2408775", "2418750", "2445900", "2469925"},
        drawn_file=("md/data/app/md-city-wards.json", "geoid"),
        owed={"2430325": "Frederick"}),
    # Boise, Meridian and Nampa elect by district (Idaho Code section
    # 50-707A) and all three are drawn from the map each city publishes
    # (id/scripts/build_id_city_wards.py, 2026-11-28); the other ten elect
    # every member at large.
    "id": dict(
        drawn={"1608830", "1652120", "1656260"},
        drawn_file=("id/data/app/id-city-wards.json", "geoid"),
        owed={}),
    # Fourteen of the twenty-one Alabama cities at the floor that elect by
    # district are drawn from the map each city publishes
    # (al/scripts/build_al_city_wards.py, 2026-11-28); the other seven publish
    # none this project can read (UNDRAWN in al/scripts/build_al_city_councils.py).
    # Hoover, Vestavia Hills and Trussville elect every member at large.
    "al": dict(
        drawn={"0107000", "0151000", "0150000", "0103076", "0177256", "0121184",
               "0145784", "0162328", "0100820", "0155200", "0157048", "0119648",
               "0135800", "0105980"},
        drawn_file=("al/data/app/al-city-wards.json", "geoid"),
        owed={"0137000": "Huntsville", "0120104": "Decatur",
              "0126896": "Florence", "0159472": "Phenix City", "0128696": "Gadsden",
              "0124184": "Enterprise", "0102956": "Athens"}),
    # Nineteen of the twenty-four Missouri cities at the floor that elect by
    # ward are drawn from the map each city, or St. Louis County's election
    # board, publishes (mo/scripts/build_mo_city_wards.py, 2026-11-28); the
    # other five publish none this project can read (UNDRAWN in
    # mo/scripts/build_mo_city_councils.py). Joplin, Kirkwood and Gladstone
    # elect every member citywide.
    "mo": dict(
        drawn={"2938000", "2965000", "2970000", "2915670", "2935000", "2941348",
               "2964550", "2964082", "2978442", "2911242", "2942032", "2960788",
               "2903160", "2913600", "2924778", "2931276", "2946586", "2975220",
               "2979820"},
        drawn_file=("mo/data/app/mo-city-wards.json", "geoid"),
        owed={"2954074": "O'Fallon", "2906652": "Blue Springs", "2965126": "St. Peters",
              "2937000": "Jefferson City", "2928324": "Grandview"},
        at_large={"2937592": "Joplin's charter has four of its nine council "
                             "members live in its four zones and elects every "
                             "one by the whole city"}),
    # Nineteen of the twenty-three Colorado cities and towns at the floor that
    # elect by ward or district are drawn from the map each one publishes
    # (co/scripts/build_co_city_wards.py, 2026-11-28); the other four publish
    # none this project can read (UNDRAWN in
    # co/scripts/build_co_city_councils.py). Westminster, Boulder, Parker and
    # Lafayette elect every member at large.
    "co": dict(
        drawn={"0820000", "0816000", "0804000", "0827425", "0843000", "0877290",
               "0803455", "0862000", "0832155", "0812815", "0845970", "0846465",
               "0809280", "0812415", "0845255", "0808675", "0884440", "0824950",
               "0827865"},
        drawn_file=("co/data/app/co-city-wards.json", "geoid"),
        owed={"0816495": "Commerce City", "0854330": "Northglenn", "0824785": "Englewood",
              "0885485": "Windsor"},
        at_large={"0831660": "Grand Junction's council candidate guidelines say its "
                             "voters elect the members for Districts A to E by the "
                             "whole city; a district member must live in the district"}),
    # Seventeen of the eighteen Utah cities and metro townships at the floor
    # that elect by district are drawn from the map each one, or the district
    # that runs its elections, publishes (ut/scripts/build_ut_city_wards.py,
    # 2026-11-28); West Valley City's map is served only from a host this
    # project cannot read (UNDRAWN in ut/scripts/build_ut_city_councils.py).
    # The other twenty elect every member at large.
    "ut": dict(
        drawn={"4967000", "4982950", "4962470", "4967440", "4955980", "4970850",
               "4950150", "4975360", "4934970", "4953230", "4964340", "4940470",
               "4947290", "4949710", "4916270", "4936070", "4971070"},
        drawn_file=("ut/data/app/ut-city-wards.json", "geoid"),
        owed={"4983470": "West Valley City"}),
    # Eight of the ten Washington cities at the floor whose seats a district's
    # own voters elect are drawn from the map each one, or the county that
    # runs its elections, publishes (wa/scripts/build_wa_city_wards.py,
    # 2026-11-28); Yakima's map is served only from a host whose robots.txt
    # disallows every reader, and Wenatchee publishes none this project found
    # (UNDRAWN in wa/scripts/build_wa_city_councils.py). Five more tie seats
    # to wards that the whole city elects, and the other thirty elect every
    # member at large.
    "wa": dict(
        drawn={"5363000", "5370000", "5322640", "5353545", "5356695", "5307695",
               "5367000", "5356625"},
        drawn_file=("wa/data/app/wa-city-wards.json", "geoid"),
        owed={"5380010": "Yakima", "5377105": "Wenatchee"},
        at_large={g: WA_WARDS_CITYWIDE for g in ("5335275", "5347560", "5309480",
                                                   "5305280", "5375775")}),
    # All six Arizona cities at the floor whose seats a district's own voters
    # elect are drawn from Maricopa County Elections' map, cut to each city's
    # Census outline (az/scripts/build_az_city_wards.py, 2026-11-28). Tucson
    # ties seats to wards that the whole city elects, and the other
    # twenty-four elect every member at large.
    "az": dict(
        drawn={"0455000", "0446000", "0427820", "0454050", "0471510", "0407940"},
        drawn_file=("az/data/app/az-city-wards.json", "geoid"),
        at_large={"0477000": "Tucson's city clerk's elections page says each ward nominates "
                             "its member in the primary and the whole city elects in the "
                             "general election"}),
    # Twenty-five of the thirty-one Florida cities at the floor whose seats a
    # district's own voters elect are drawn from the map each city, or its
    # county, publishes (fl/scripts/build_fl_city_wards.py, 2026-11-29;
    # Jacksonville's 2026-12-06); the other six publish none this project can read (UNDRAWN in
    # fl/scripts/build_fl_city_councils.py). Eighteen more tie seats to
    # districts that the whole city elects, each in its page's or charter's
    # words, kept in the seats file's `how`.
    "fl": dict(
        drawn={"1207875", "1216475", "1216525", "1216725", "1217200", "1224000",
               "1224125", "1224300", "1225175", "1232000", "1235000", "1236550",
               "1239081", "1239875", "1245000", "1245060", "1249450", "1251075",
               "1253000", "1253150", "1254700", "1255775", "1258050", "1263650",
               "1264175"},
        drawn_file=("fl/data/app/fl-city-wards.json", "geoid"),
        # Miami Gardens labels its district seats "Residential Area Seat 1" to
        # "Seat 4", so the sweep cannot find it and it is declared.
        declared={"1245060"},
        owed={"1271000": "Tampa", "1255925": "Pensacola",
              "1270675": "Tamarac", "1249425": "North Lauderdale",
              "1278250": "Winter Garden", "1207525": "Bonita Springs"},
        at_large={
            "1200950": "Altamonte Springs's page says its commissioners are elected at large",
            "1207950": "Bradenton's charter elects the mayor and every council member by the "
                       "city at large, one council member from each ward",
            "1210275": "Cape Coral's page says council members qualify in their districts "
                       "and are elected at large",
            "1213275": "Coconut Creek's page says each commissioner represents a district "
                       "and is elected at large",
            "1221150": "Estero's charter elects one council member from each district by the "
                       "voters of the village at large",
            "1227322": "Greenacres's page says its council members are elected by all the "
                       "city's voters",
            "1243975": "Melbourne's page says the mayor and council members are elected by a "
                       "city-wide vote",
            "1248625": "New Smyrna Beach's charter elects each zone's commissioner in a "
                       "citywide election",
            "1249675": "North Port's election page says commissioners are elected at large "
                       "to the district seat in which they reside",
            "1250750": "Ocala's charter elects its five council members at large",
            "1254200": "Palm Coast's page says the mayor and council members are elected at "
                       "large",
            "1254450": "Palm Springs's page says the council is elected by the voters of the "
                       "village, one member from each district",
            "1255125": "Parkland's page says commissioners live in their districts and are "
                       "elected at large",
            "1258575": "Port Orange's charter elects council members from the city at large, "
                       "one residing in each district",
            "1258715": "Port St. Lucie's charter elects one member residing in each district "
                       "at large",
            "1260975": "Riviera Beach's charter divides the city into four voting districts "
                       "and makes the election city-wide",
            "1263000": "St. Petersburg's charter has each district nominate in the primary "
                       "and the whole city elect in the general election",
            "1276600": "West Palm Beach's page says commissioners are elected in city-wide "
                       "elections, one for each district"}),
    # Forty-five of the sixty-three Texas cities at the floor whose seats a
    # district's own voters elect are drawn from the map each city, or its
    # county, publishes (tx/scripts/build_tx_city_wards.py, 2026-11-29); the
    # other eighteen publish none this project can read (UNDRAWN in
    # tx/scripts/build_tx_city_councils.py). Plano, Richardson and the others
    # that tie a seat to a place the whole city elects label their seats
    # "Place", which the sweep does not read as a district.
    "tx": dict(
        drawn={"4804000", "4805000", "4805372", "4806128", "4807000", "4810912",
               "4814920", "4817000", "4819000", "4821628", "4824000", "4825452",
               "4827000", "4828068", "4829000", "4829336", "4830464", "4830920",
               "4832372", "4835000", "4837000", "4839952", "4841212", "4841440",
               "4841464", "4845000", "4845744", "4848072", "4850256", "4850820",
               "4853388", "4858820", "4863284", "4864472", "4865000", "4866644",
               "4868636", "4870808", "4872176", "4872368", "4872392", "4872530",
               "4874144", "4875428", "4877272"},
        drawn_file=("tx/data/app/tx-city-wards.json", "geoid"),
        # Balch Springs, Cibolo, Greenville and The Colony label the seats
        # their districts elect "Place", and Corsicana labels them "Precinct",
        # so the sweep cannot find them and they are declared.
        declared={"4805372", "4814920", "4817060", "4830920", "4872530"},
        owed={"4802272": "Alvin", "4808236": "Big Spring", "4810768": "Brownsville",
              "4815364": "Cleburne", "4817060": "Corsicana", "4819792": "Del Rio",
              "4819972": "Denton", "4835528": "Huntsville", "4839148": "Killeen",
              "4843012": "Little Elm", "4843888": "Longview", "4845072": "Lufkin",
              "4845384": "McAllen", "4847892": "Mesquite", "4848804": "Missouri City",
              "4856000": "Pasadena", "4876000": "Waco", "4879000": "Wichita Falls"}),
}


def ward_maps_owed(tag, units, ward):
    """The named units elected by ward or district whose wards are not drawn.

    `ward` is the sweep's finding for this state. Every unit in it must be
    accounted for in WARD_MAPS, and every entry there must still be found by the
    sweep (or be declared), so the table cannot rot in either direction.
    """
    if not ward and tag not in WARD_MAPS:
        return set()
    if tag not in WARD_MAPS:
        fail("%s: these named units seat members by ward or district and "
             "WARD_MAPS has no entry for the state: %s. Say which are drawn."
             % (tag, ", ".join(sorted(units[g]["name"] for g in ward))))
    m = WARD_MAPS[tag]
    drawn, owed = m.get("drawn", set()), m.get("owed", {})
    at_large, declared = m.get("at_large", {}), m.get("declared", set())
    # Where one shipped file draws every ward the table credits, the stated set
    # is held to that file, in both directions. A unit its county's body
    # governs is drawn by the county's districts file instead, and is held to
    # that file below, so it is left out of this comparison.
    if m.get("drawn_file"):
        rel, prop = m["drawn_file"]
        with open(os.path.join(REPO_ROOT, rel), encoding="utf-8") as fh:
            shipped = {str(f["properties"][prop])
                       for f in json.load(fh)["features"]}
        governed = set(COUNTY_GOVERNED_UNITS.get(tag, (None, {}))[1]) \
            if m.get("county_drawn") else set()
        if drawn - governed != shipped:
            fail("%s: WARD_MAPS says the wards drawn are those of %s and `%s` "
                 "draws %s. Correct the table to match the shipped file."
                 % (tag, ", ".join(sorted(drawn)), rel,
                    ", ".join(sorted(shipped))))
    # A unit its county's body governs is drawn exactly when that county's
    # districts are, so where the table credits one either way the claim is
    # held to the shipped districts file.
    if m.get("county_drawn"):
        rel, prop = m["county_drawn"]
        with open(os.path.join(REPO_ROOT, rel), encoding="utf-8") as fh:
            counties_drawn = {str((f.get("properties") or {}).get(prop))
                              for f in json.load(fh)["features"]}
        joins = COUNTY_GOVERNED_UNITS.get(tag, (None, {}))[1]
        for g, county in sorted(joins.items()):
            if drawn != "all" and g in drawn and county not in counties_drawn:
                fail("%s: WARD_MAPS credits %s's districts as drawn and `%s` "
                     "draws none of county %s's"
                     % (tag, units[g]["name"], rel, county))
            if g in owed and county in counties_drawn:
                fail("%s: WARD_MAPS says %s's districts are owed and `%s` "
                     "now draws county %s's. Move it to drawn."
                     % (tag, units[g]["name"], rel, county))
    both = sorted(set(owed) & (set() if drawn == "all" else drawn))
    if both:
        fail("%s: WARD_MAPS lists %s as both drawn and owed"
             % (tag, ", ".join(both)))
    listed = set(owed) | set(at_large) | (set() if drawn == "all" else drawn)
    if drawn != "all":
        missing = sorted(ward - listed)
        if missing:
            fail("%s: these named units seat members by ward or district and "
                 "WARD_MAPS does not say whether their wards are drawn: %s"
                 % (tag, ", ".join("%s (%s)" % (units[g]["name"], g)
                                   for g in missing)))
    stale = sorted(g for g in listed if g not in ward and g not in declared)
    if stale:
        fail("%s: WARD_MAPS lists %s, which the sweep no longer finds electing "
             "by ward or district. Re-measure and drop or declare the entry."
             % (tag, ", ".join(stale)))
    outside = sorted(g for g in set(owed) | declared if g not in units)
    if outside:
        fail("%s: WARD_MAPS names %s, which is not a unit at the floor"
             % (tag, ", ".join(outside)))
    return set(owed)


EXPECTED_GOVERNMENTS = os.path.join(REPO_ROOT, "docs", "expected-governments.json")


def worksheet_layer_ids(tag):
    """The layer ids this instance registers, from its own worksheet."""
    path = (os.path.join(REPO_ROOT, "metro-worksheet.json") if tag == "il"
            else os.path.join(REPO_ROOT, tag, "metro-worksheet.json"))
    with open(path, encoding="utf-8") as fh:
        return {l["id"] for l in json.load(fh)["layers"]}


def check_answer_map(live):
    """A stated map must keep describing the tree, in both directions.

    FORWARD: every layer id the map names must exist in that instance's own
    worksheet, so a rename fails the build rather than quietly un-answering an
    expected function. REVERSE: every registered layer the map does NOT name is
    printed, so a layer that answers an expected function cannot sit unclaimed
    without somebody seeing it. The reverse direction is a print and not a
    failure, because most layers are facilities and census geography rather than
    governments and no pattern can tell those apart.
    """
    missing = []
    for tag in live:
        if tag not in ANSWERS:
            fail("%s is live and has no entry in ANSWERS, so the fourth test "
                 "would skip it — and a skipped row reads like a passing one. "
                 "Map that instance's layers onto the expected functions in "
                 "scripts/build_eam_status.py." % tag)
        have = worksheet_layer_ids(tag)
        claimed = set()
        for key, entry in ANSWERS[tag].items():
            for lid in entry.layers:
                claimed.add(lid)
                if lid not in have:
                    missing.append("  %s: `%s` answers `%s` in the map and is "
                                   "not a layer this instance registers"
                                   % (tag, lid, key))
        for key in ANSWERS[tag]:
            if key not in {k for _, k, _, _ in FUNCTIONS}:
                fail("%s: ANSWERS names `%s`, which is not an expected "
                     "function. The list of functions is "
                     "docs/DONE_STANDARD.md's." % (tag, key))
        for _, key, _, _ in FUNCTIONS:
            if key not in ANSWERS[tag]:
                fail("%s: ANSWERS says nothing about the expected function "
                     "`%s`. Every entry gets a verdict, including `open`."
                     % (tag, key))
        unclaimed = sorted(have - claimed)
        print("build-eam-status: %s — %d of %d registered layer(s) answer an "
              "expected function; the rest are not claimed by one: %s"
              % (tag, len(claimed), len(have),
                 ", ".join(unclaimed) or "none"))
    if missing:
        fail("the expected-function map names layers that do not exist:\n"
             + "\n".join(missing))


# A state MEASURED to hold no unit above the floor, with what it rests on. An
# empty list is otherwise refused as a failed fetch recorded as an answer, and
# each entry is re-audited: it fails once the file lists a unit for that state,
# or once the state leaves the file, so an entry cannot outlive its reason.
MEASURED_EMPTY = {
    "hi": ("Hawaii has no incorporated place and no county subdivision that "
           "governs anyone: its four county governments, Honolulu's a "
           "consolidated city and county, are its local governments, measured "
           "2026-11-12 on TIGERweb (Incorporated Places: 0 in Hawaii, 1,294 in "
           "Illinois as the control; its 44 county subdivisions are census "
           "county divisions, FUNCSTAT S)."),
}


def load_expected_units():
    """The committed 25,000+ measurement, audited before it is used.

    IT CANNOT GO STALE BEFORE 2030, which is why it is committed rather than
    re-fetched: the floor is a 2020 decennial count, so no unit crosses it until
    the next census. What CAN move is a unit's government — a village
    incorporating, a township charter — and that reaches this report through the
    rosters rather than through the population.
    """
    if not os.path.exists(EXPECTED_GOVERNMENTS):
        fail("docs/expected-governments.json is missing — run "
             "`python3 scripts/build_expected_governments.py` (it needs the "
             "network). The fourth test's city tier cannot be scored without "
             "it, and scoring it as covered would be a false pass.")
    with open(EXPECTED_GOVERNMENTS, encoding="utf-8") as fh:
        doc = json.load(fh)
    floor = doc.get("floor")
    if not isinstance(floor, int) or floor <= 0:
        fail("docs/expected-governments.json states no floor")
    seen = {}
    for tag in sorted(MEASURED_EMPTY):
        if tag not in doc.get("units", {}):
            fail("MEASURED_EMPTY names %s, which docs/expected-governments.json "
                 "does not measure. Retire the entry." % tag)
        if doc["units"][tag]:
            fail("MEASURED_EMPTY says %s holds no unit above the floor, and "
                 "docs/expected-governments.json now lists %d. Retire the entry."
                 % (tag, len(doc["units"][tag])))
    for tag, units in sorted(doc.get("units", {}).items()):
        if not units and tag not in MEASURED_EMPTY:
            fail("docs/expected-governments.json lists no unit for %s. A state "
                 "with no unit above the floor is possible, but it has never "
                 "been measured as empty here, so this is more likely a failed "
                 "fetch recorded as an answer." % tag)
        for u in units:
            if u["pop"] < floor:
                fail("docs/expected-governments.json: %s %s is below the "
                     "stated floor of %d" % (tag, u["geoid"], floor))
            if u["kind"] not in ("place", "subdivision"):
                fail("docs/expected-governments.json: %s %s has an unknown "
                     "kind %r" % (tag, u["geoid"], u["kind"]))
            if u["kind"] == "subdivision" and not doc.get(
                    "subdivision_is_general_purpose", {}).get(tag):
                fail("docs/expected-governments.json counts a county "
                     "subdivision in %s while recording that state's "
                     "subdivisions as not the general-purpose government. One "
                     "of the two is wrong." % tag)
            key = (tag, u["geoid"])
            if key in seen:
                fail("docs/expected-governments.json lists %s twice in %s"
                     % (u["geoid"], tag))
            seen[key] = u
    return doc


# The state each statewide app answers for, for the one join that needs it: a
# Wisconsin roster is keyed by the five-digit place code inside the state.
STATE_FIPS_OF = {"il": "17", "wi": "55", "ia": "19", "mi": "26",
                 "mn": "27", "ky": "21", "ny": "36", "in": "18",
                 "nc": "37", "ok": "40", "sc": "45", "tn": "47",
                 "ar": "05"}


def _named_anywhere(record):
    """Does this unit's roster record name a person anywhere inside it?

    NESTED, through the report's own `_records` walk, because these rosters put
    the people a level or two down — Illinois under `board` and `head`, Wisconsin
    under `members` keyed by district, Iowa under `members`.

    THE UNIT RECORD'S OWN `name` IS THE UNIT'S NAME AND IS SKIPPED. Illinois
    writes "Village of Gurnee" there, and six of its units carry that and an
    office address and nobody at all; counting the top-level name would report
    each of them as a city whose government is named.

    AND THE TEST IS THE NAME'S SHAPE RATHER THAN `names_in`, which asks for a
    person field beside the name. That companion test is right where it is used —
    telling a person from a place in a file whose shape is unknown — and wrong
    here, where the file is a DECLARED roster of a governing body: Kenosha,
    Milwaukee, Racine, Sheboygan, Eau Claire and New Berlin publish their
    alderpersons as a bare name, so `names_in` answers nobody for all six and
    Wisconsin's city tier read 8 where it is 14. `is_name_shaped` is the fleet's
    one name-shape reader, which is what keeps this from being a second opinion
    about what a name is.
    """
    for sub in _records(record):
        if sub is not record:
            v = sub.get("name")
            if isinstance(v, str) and is_name_shaped(v):
                return True
        for key, _f, _w in ROLE_NAME_KEYS:
            v = sub.get(key)
            if isinstance(v, str) and is_name_shaped(v):
                return True
    return False


def va_place_units(tag, roster, units, rel):
    """(place id, governing-body record) for Virginia's units at the floor.

    va-local-officials.json keys an independent city by its county-equivalent
    GEOID and writes its name without the word "city", and keys a town by its
    name, so each unit is found by its Census name: "Richmond city" is the
    city locality named "Richmond", and "Leesburg town" is the town named
    "Leesburg". A unit the file does not hold FAILS, because a join that
    finds nothing reads exactly like a council that names nobody.

    ONLY THE SITTING COUNCIL IS PASSED ON. A city's record also holds its
    school board, its mayor, its districts' names ("Ward 1"), a member who has
    left and a winner who has not yet taken office, and any of them would let a
    council that names nobody read as answered: an elected mayor is not the
    council, the school board is level 10's, and Blacksburg's record lists as
    `left` a member who is now its mayor. So the record handed to the sweep is
    the sitting members of the council's at-large seats and of each district's
    council seat.
    """
    def sitting(seat):
        return {"members": list((seat or {}).get("members") or [])}

    cities = {}
    for rec in (roster.get("localities") or {}).values():
        if rec.get("kind") == "city":
            cities[rec.get("name")] = rec
    towns = roster.get("towns") or {}
    pairs = []
    for geoid, unit in sorted(units.items()):
        name = unit["name"]
        if name.endswith(" city"):
            rec = cities.get(name[:-len(" city")])
            if rec is None:
                fail("%s: `%s` holds no city locality named for %s"
                     % (tag, rel, name))
            board = (rec.get("bodies") or {}).get("board") or {}
            council = {"atLarge": sitting(board.get("atLarge"))}
            seats = {k: sitting((d.get("seats") or {}).get("board"))
                     for k, d in (rec.get("districts") or {}).items()
                     if (d.get("seats") or {}).get("board")}
            if seats:
                council["districts"] = seats
        elif name.endswith(" town"):
            rec = towns.get(name[:-len(" town")])
            if rec is None:
                fail("%s: `%s` holds no town named for %s" % (tag, rel, name))
            council = {"atLarge": sitting(rec.get("town"))}
        else:
            fail("%s: %s is neither a city nor a town, and `%s` keys only "
                 "those" % (tag, name, rel))
        pairs.append((geoid, council))
    return pairs


def city_tier(tag, expected):
    """Which of this state's 25,000+ units the app names a governing body for.

    The test is NAMES, because the standard's test is that a reader clicking
    inside the unit is told who governs that point: where the council elects at
    large there is no district to draw, and many units above the floor do.
    """
    # A STATE THE MEASUREMENT NEVER REACHED IS NOT A STATE WITH NO LARGE
    # TOWNS. Reading a missing entry as an empty list scored zero units of
    # zero, which is "answered": Indiana, North Carolina and Oklahoma passed
    # this level unchecked from their go-lives until 2026-10-11, because the
    # measurement had been taken for the first seven apps only.
    if tag not in expected.get("units", {}):
        fail("%s: docs/expected-governments.json carries no measurement for "
             "this state, so its city tier cannot be scored. Add the state to "
             "STATE_FIPS in scripts/build_expected_governments.py and run it "
             "(it needs the network); a missing state must not read as one "
             "with nothing to answer." % tag)
    units = {u["geoid"]: u for u in expected["units"][tag]}
    named, ward = set(), set()
    for rel, keyed_by in CITY_ROSTERS.get(tag, []):
        path = os.path.join(REPO_ROOT, rel)
        if not os.path.exists(path):
            fail("%s: the fourth test reads `%s` for its city tier and the "
                 "file is gone. Point CITY_ROSTERS at what replaced it rather "
                 "than letting the tier read as unanswered." % (tag, rel))
        with open(path, encoding="utf-8") as fh:
            roster = json.load(fh)
        if not isinstance(roster, dict):
            fail("%s: `%s` is not keyed by unit, so the city-tier join cannot "
                 "be made" % (tag, rel))
        if keyed_by == "va-localities":
            pairs = va_place_units(tag, roster, units, rel)
        elif keyed_by in ("geoid7", "place5"):
            prefix = STATE_FIPS_OF.get(tag, "") if keyed_by == "place5" else ""
            pairs = [(prefix + str(k), r) for k, r in roster.items()]
        elif keyed_by == "cousub10":
            # a 10-digit county subdivision, the place that shares its code, and
            # the 2020 code of a subdivision the Census has since recoded
            old = {new: was for was, new in RECODED_SUBDIVISIONS.items()}
            pairs = [(g, r) for k, r in roster.items()
                     for g in (k, k[:2] + k[-5:], old.get(k))]
        else:
            fail("%s: CITY_ROSTERS asks for an unknown join `%s`"
                 % (tag, keyed_by))
        hits = set()  # a unit, not a key: the pieces of a place across a county line share it
        for geoid, record in pairs:
            if geoid in units and _named_anywhere(record):
                named.add(geoid)
                hits.add(geoid)
                if elects_by_ward(record):
                    ward.add(geoid)
        hit = len(hits)
        print("build-eam-status: %s — city tier: `%s` names a governing body "
              "for %d of this state's %d unit(s) at %s+"
              % (tag, rel, hit, len(units),
                 "{:,}".format(expected["floor"])))
    for geoid, rel in sorted(CITY_FILES.get(tag, {}).items()):
        path = os.path.join(REPO_ROOT, rel)
        if not os.path.exists(path):
            fail("%s: the fourth test reads `%s` for unit %s and the file is "
                 "gone" % (tag, rel, geoid))
        with open(path, encoding="utf-8") as fh:
            doc = json.load(fh)
        if not _named_anywhere(doc):
            fail("%s: `%s` is declared as naming unit %s's governing body and "
                 "names nobody" % (tag, rel, geoid))
        if geoid not in units:
            fail("%s: CITY_FILES declares unit %s and the measurement does not "
                 "carry it. Either the unit has fallen below the floor or the "
                 "id is wrong; a declaration matching nothing is a pass nobody "
                 "earned." % (tag, geoid))
        named.add(geoid)
        if elects_by_ward(doc):
            ward.add(geoid)
        print("build-eam-status: %s — city tier: `%s` names %s's governing body"
              % (tag, rel, units[geoid]["name"]))
    rel, joins = COUNTY_GOVERNED_UNITS.get(tag, (None, {}))
    if rel:
        path = os.path.join(REPO_ROOT, rel)
        if not os.path.exists(path):
            fail("%s: COUNTY_GOVERNED_UNITS reads `%s` and the file is gone"
                 % (tag, rel))
        with open(path, encoding="utf-8") as fh:
            doc = json.load(fh)
        for geoid, county in sorted(joins.items()):
            if geoid not in units:
                fail("%s: COUNTY_GOVERNED_UNITS declares unit %s and the "
                     "measurement does not carry it" % (tag, geoid))
            if geoid in named:
                fail("%s: COUNTY_GOVERNED_UNITS joins %s to county %s, and a "
                     "city roster names a governing body for it too. One of "
                     "the two joins is wrong; re-measure which body governs it."
                     % (tag, units[geoid]["name"], county))
            record = doc.get(county)
            if not isinstance(record, dict) or not _named_anywhere(record):
                fail("%s: COUNTY_GOVERNED_UNITS joins %s to county %s, and "
                     "`%s` names nobody there"
                     % (tag, units[geoid]["name"], county, rel))
            named.add(geoid)
            if elects_by_ward(record):
                ward.add(geoid)
            print("build-eam-status: %s — city tier: `%s` names %s's governing "
                  "body, county %s's" % (tag, rel, units[geoid]["name"], county))
    return units, named, ward


# `_named_anywhere` decides whether a 25,000+ unit is answered, which is the
# whole of the fourth test's city tier, and both halves of it have been wrong
# once already in one sitting — too strict on six Wisconsin cities, too loose on
# six Illinois villages. So the cases are stated.
NAMED_UNIT_CASES = (
    ({"members": {"01": [{"name": "Eric J. Haugaard"}]}}, True,
     "Kenosha's shape: a bare name under a district, no person field beside it"),
    ({"board": [{"name": "Braden Meyer", "role": "Trustee"}],
      "head": {"name": "Tom Hundley", "role": "Mayor"}}, True,
     "Illinois's shape: people under `board` and `head`"),
    ({"members": [{"name": "Roy Miller", "role": "Mayor"}]}, True,
     "Iowa's shape: people under `members`"),
    ({"name": "Village of Gurnee", "county": "Lake",
      "office": {"address": "325 N O'Plaine Rd", "phone": "847-599-7500"},
      "url": "https://www.gurnee.il.us/"}, False,
     "the unit's own name and an address and nobody at all — six Illinois "
     "units look like this, and counting the top-level name would pass them"),
    ({"name": "City of Normal", "office": {"address": "11 Uptown Cir"}}, False,
     "the same, with no county"),
    ({"chair": "Jane Doe"}, True,
     "a declared role key at the top level is a person"),
    ({"districts": 4, "seats": 4, "municipality": "Altoona"}, False,
     "seat counts and a municipality name are structure, not people"),
)


# A ROSTER NOBODY ADDED TO THE TABLES ABOVE READS AS AN ABSENCE, SILENTLY. Both
# tables are stated, which is right -- a filename cannot say which unit a file
# names, and a clerk directory cannot say that a clerk does not govern -- but a
# stated table has one cost: a file nobody added reads exactly like a file that
# does not exist. On 2026-10-01 Iowa shipped its fourteen city councils and the
# city tier went on reporting 4 of 18 units answered, because the row that reads
# the file is written by hand and nobody wrote it. Nothing was red.
#
# So the sweep below runs the question backwards: any file in a live instance's
# own `data/app` whose keys reach units of that state at the floor AND which
# names people is a candidate for the city tier, and an undeclared candidate
# FAILS. Two ways to clear it -- read the file, or record here why it is not a
# governing body.
#
# Declared entries are re-audited every run and fail when they stop describing
# the tree, which is the property `ACCEPTED_DROPS` has: an entry naming a file
# that is gone, or one the sweep no longer finds, is an exception covering
# nothing.
CITY_ROSTER_NOT_GOVERNING = {
    # relative path: (why it is not a governing body, when that was decided)
    "wi/data/app/wi-municipal-clerks.json": (
        "A CLERK IS NOT A COUNCIL. This names the clerk of 608 Wisconsin "
        "municipalities, which is the person who runs the election and keeps "
        "the records, not the body that governs. Counting it would answer all "
        "35 of this state's units at the floor with nobody who holds a seat. "
        "Wisconsin's own instructions state this rule for exactly this file.",
        "2026-10-01"),
}


def city_roster_candidates(tag, expected):
    """Files in this instance's `data/app` that could answer its city tier.

    A candidate is keyed by the unit's own Census place id -- either the whole
    7-digit id or the 5-digit place within this state, the two joins the tables
    above use -- and names at least one person under a key that is a unit at the
    floor. Everything else in `data/app` is a different question: a 5-digit key
    is a county and a 10-digit one a county subdivision, and neither is the city
    tier.
    """
    units = {u["geoid"] for u in expected.get("units", {}).get(tag, [])}
    fips = STATE_FIPS_OF.get(tag, "")
    folder = os.path.join(REPO_ROOT, tag, "data", "app")
    found = {}
    if not units or not os.path.isdir(folder):
        return found
    for name in sorted(os.listdir(folder)):
        if not name.endswith(".json"):
            continue
        rel = "%s/data/app/%s" % (tag, name)
        try:
            with open(os.path.join(folder, name), encoding="utf-8") as fh:
                doc = json.load(fh)
        except (ValueError, OSError):
            continue
        if not isinstance(doc, dict):
            continue
        hits = [k for k in doc
                if (str(k) in units or (fips and fips + str(k) in units))
                and isinstance(doc[k], (dict, list))
                and _named_anywhere(doc[k])]
        if hits:
            found[rel] = len(hits)
    return found


def check_city_rosters(live, expected):
    """Every candidate city roster is either read or recorded as not governing."""
    bad = 0
    read = {rel for rows in CITY_ROSTERS.values() for rel, _join in rows}
    read |= {rel for mapping in CITY_FILES.values()
             for rel in mapping.values()}
    read |= {rel for rel, _joins in COUNTY_GOVERNED_UNITS.values()}
    seen = set()
    for tag in sorted(live):
        found = city_roster_candidates(tag, expected)
        for rel, hits in sorted(found.items()):
            seen.add(rel)
            if rel in read or rel in CITY_ROSTER_NOT_GOVERNING:
                continue
            bad += 1
            print("build-eam-status: FAIL — `%s` names people for %d of %s's "
                  "unit(s) at the floor and the city tier does not read it, so "
                  "those units read as unanswered. Either add it to "
                  "CITY_ROSTERS (or CITY_FILES, if it is one city) or record "
                  "in CITY_ROSTER_NOT_GOVERNING why it is not a governing "
                  "body." % (rel, hits, tag))
    for rel, (_why, when) in sorted(CITY_ROSTER_NOT_GOVERNING.items()):
        if not os.path.exists(os.path.join(REPO_ROOT, rel)):
            bad += 1
            print("build-eam-status: FAIL — CITY_ROSTER_NOT_GOVERNING records "
                  "`%s` (%s) and that file is gone, so the exception covers "
                  "nothing." % (rel, when))
        elif rel not in seen:
            bad += 1
            print("build-eam-status: FAIL — CITY_ROSTER_NOT_GOVERNING records "
                  "`%s` (%s) and the sweep no longer finds it, so the "
                  "exception covers nothing. Retire the entry." % (rel, when))
        else:
            print("build-eam-status: `%s` is recorded as not a governing body "
                  "(%s), still matching" % (rel, when))
    return bad


def check_named_unit():
    bad = 0
    for record, want, why in NAMED_UNIT_CASES:
        got = _named_anywhere(record)
        if got != want:
            bad += 1
            print("  UNIT  want=%s got=%s  (%s)" % (want, got, why))
    print("  UNIT  %d unit-roster case(s), %d named / %d not"
          % (len(NAMED_UNIT_CASES),
             sum(1 for _, w, _ in NAMED_UNIT_CASES if w),
             sum(1 for _, w, _ in NAMED_UNIT_CASES if not w)))
    return bad


# `elects_by_ward` is the sweep that decides which named cities must show a
# drawn ward before they count, so its cases are stated too.
WARD_CASES = (
    ({"members": {"01": [{"name": "Eric J. Haugaard"}]}}, False,
     "members keyed by a bare number say nothing about how they are elected"),
    ({"wards": {"1": [{"name": "A. Person"}]}}, True, "a `wards` key"),
    ({"members": [{"name": "A. Person", "role": "Council Member, Ward 3"}]},
     True, "a role naming a ward"),
    ({"seats": [{"name": "A. Person", "seat": "District B"}]}, True,
     "a seat naming a lettered district"),
    ({"members": [{"name": "A. Person", "role": "Council Member At Large"}]},
     False, "an at-large council"),
    ({"board": [{"name": "A. Person", "role": "Trustee"}]}, False,
     "a village board of trustees"),
    ({"districts": []}, False, "an empty `districts` key seats nobody"),
)


def check_ward_cases():
    bad = 0
    for record, want, why in WARD_CASES:
        got = elects_by_ward(record)
        if got != want:
            bad += 1
            print("  WARD  want=%s got=%s  (%s)" % (want, got, why))
    print("  WARD  %d ward-sweep case(s)" % len(WARD_CASES))
    return bad


def metro_key(tag):
    """The guidebook's own block name for this instance, read off its worksheet.

    `docs/DATA_LAYER_GUIDEBOOK.md` keys its gaps block by metro (`chicago`,
    `nyc`, `sf`) where this report keys by tag, and the mapping is in each
    instance's own `this_metro`. A hand table here would be a second copy of a
    fact the worksheets already carry, which is how `compose_app.SUBPAGES` came
    to miss five pages.
    """
    # ILLINOIS'S WORKSHEET IS AT THE REPO ROOT, NOT UNDER il/, and the first
    # version of this function looked only under <tag>/ — so metro_key("il")
    # returned None, blocks.get(None) returned None, and ALL 105 of Illinois's
    # gap records were dropped from the fourth test with nothing said. R2.3 kept
    # the repo-level files (metro-worksheet.json, metros.json, sitemap.xml) at
    # the root when the app moved into il/, which build_about_page.py and
    # audit_layer_provenance.py both already spell out the same way.
    ws = os.path.join(REPO_ROOT, *(("metro-worksheet.json",) if tag == "il"
                                   else (tag, "metro-worksheet.json")))
    # AND A MISSING WORKSHEET FAILS RATHER THAN RETURNING None. A None key reads
    # downstream as "this instance declares no records", which is exactly what a
    # state with a hundred records looks like when the path is wrong, and is the
    # silent-absence shape this report exists to refuse.
    if not os.path.exists(ws):
        fail("%s: no worksheet at %s, so the guidebook block holding this "
             "instance's gap records cannot be named. Every live instance has "
             "one; Illinois's is the repo-root file."
             % (tag, os.path.relpath(ws, REPO_ROOT)))
    with open(ws, encoding="utf-8") as f:
        key = json.load(f).get("this_metro")
    if not key:
        fail("%s: %s sets no `this_metro`, so there is no guidebook block name "
             "to read its gap records from"
             % (tag, os.path.relpath(ws, REPO_ROOT)))
    return key


ASK_CREDIT_CASES = (
    (None, False, "no ask at all — the ordinary state of a gap nobody has "
                  "written to, legal and worth nothing"),
    ({}, False, "an empty ask is the same as none"),
    ({"who": "County Clerk Amy Britton", "asked": "2026-08-01",
      "outcome": "refused"}, True,
     "a refusal counts straight away, with no follow-up needed"),
    ({"who": "County Clerk", "asked": "2026-06-01",
      "followedUp": "2026-06-22", "outcome": "unresponsive"}, True,
     "silence after one follow-up and thirty days"),
    ({"who": "County Clerk", "asked": "2026-06-01",
      "outcome": "answered"}, False,
     "an answered ask means the data is obtainable, so the work is to use it"),
    ({"who": "County Clerk", "asked": "2026-06-01"}, False,
     "an ask with no outcome has not reached one of the standard's two states"),
    ({"who": "County Clerk", "asked": "2026-06-01",
      "outcome": "pending"}, False,
     "a letter that is out and waiting earns nothing, whatever its date"),
    ({"who": "County Clerk", "asked": "2026-01-01",
      "followedUp": "2026-01-20", "outcome": "pending"}, False,
     "and still nothing once the thirty days are long past: only the thread "
     "writing `unresponsive` moves it, never the calendar"),
)


def check_ask_credit():
    bad = 0
    for ask, want, why in ASK_CREDIT_CASES:
        got, _note = ask_credit(ask)
        if got != want:
            bad += 1
            print("  ASK   want=%s got=%s  (%s)" % (want, got, why))
    print("  ASK   %d ask-credit case(s), %d credited / %d not"
          % (len(ASK_CREDIT_CASES),
             sum(1 for _, w, _ in ASK_CREDIT_CASES if w),
             sum(1 for _, w, _ in ASK_CREDIT_CASES if not w)))
    return bad


def ask_credit(ask):
    """(qualifies, note) for one record's `ask` block.

    The standard's rule, and nothing more: a refusal counts straight away,
    silence counts once we have asked, followed up once and waited thirty days
    from that follow-up. Anything else earns nothing and says why.

    THE THIRTY DAYS ARE NOT COUNTED HERE. `build_coverage_gaps.ask_problems`
    refuses an `unresponsive` claim whose own follow-up date is more recent than
    that, in CI, so the outcome this function reads is one the dates already
    bear out. Counting them again would put the verdict on the calendar: the
    same record would earn nothing one morning and credit the next with nothing
    edited, which moves a generated document by the clock and fails `--check` on
    a day nobody touched the tree.
    """
    if not ask:
        return False, ("no ask recorded, so it covers nothing yet under the "
                       "standard")
    outcome = ask.get("outcome")
    if outcome == "refused":
        return True, "%s refused on %s" % (ask.get("who"), ask.get("asked"))
    if outcome == "unresponsive":
        return True, ("%s asked %s, followed up %s, no reply in %d days"
                      % (ask.get("who"), ask.get("asked"),
                         ask.get("followedUp"), ASK_SILENCE_DAYS))
    if outcome == "answered":
        return False, ("the ask was answered, so this level is work to do "
                       "rather than a level to record")
    if outcome == "pending":
        # SENT AND WAITING, WHICH IS NOT ONE OF THE STANDARD'S TWO STATES. It
        # earns nothing however old it is, and deliberately says so without
        # arithmetic: reading the clock here would flip this record the morning
        # the thirtieth day passed, with nothing edited. The clock is printed by
        # `build_coverage_gaps.pending_ask_lines`, on stdout, where no committed
        # byte depends on it.
        return False, ("%s was asked on %s and has not answered; the record "
                       "earns nothing until a thread writes the outcome"
                       % (ask.get("who"), ask.get("asked")))
    return False, "ask outcome %r earns nothing" % outcome


def covering_records(live):
    """{tag: {function key: [record]}} — every gap record declaring `covers`.

    Each record is (id, qualifies, note, unit). `unit` is the id after the colon
    in a `<level key>:<unit id>` entry, or None for a claim about a whole level.
    A level measured over every county or every large town is credited UNIT BY
    UNIT, so it needs the unit; `score_covered` refuses a whole-level claim on
    one of those by name.

    `qualifies` is the standard's own rule
    in `docs/DONE_STANDARD.md`: a refusal counts straight away, silence counts
    once we have asked, followed up once and waited thirty days from the
    follow-up. A record with no `ask` is legal and qualifies for nothing, which
    the standard asks be SAID rather than passed — so it is returned with its
    reason and printed, not dropped.

    THE DATES ARE NOT RE-ARITHMETICKED HERE. `build_coverage_gaps.ask_problems`
    already refuses an `unresponsive` claim its own follow-up date does not
    support, in CI, so by the time a record reaches this function the outcome it
    states is one the dates bear out. Two readers of the thirty days is exactly
    the duplication this repository keeps finding wrong; this one reads the
    stated outcome and names the gate that holds it.

    A `covers` key no function uses FAILS, by name: the whole point of the field
    is to join a record to a level, and a typo joins it to nothing while looking
    exactly like a record that counts.
    """
    known = {key for _n, key, _t, _r in FUNCTIONS}
    blocks = load_gaps()
    out = {}
    for tag in live:
        key = metro_key(tag)
        per = {}
        for rec in blocks.get(key) or []:
            covers = rec.get(COVERS)
            if not covers:
                continue
            gid = rec.get("id") or "<unnamed record>"
            claims = []
            for entry in covers:
                fkey, _sep, unit = entry.partition(":")
                unit = unit.strip() or None
                if fkey not in known:
                    fail("%s: gap record `%s` says it covers %r and no expected "
                         "level has that key. The keys are the ones in "
                         "`FUNCTIONS`: %s"
                         % (tag, gid, fkey, ", ".join(sorted(known))))
                claims.append((fkey, unit))
            qualifies, note = ask_credit(rec.get(ASK))
            for fkey, unit in claims:
                per.setdefault(fkey, []).append((gid, qualifies, note, unit))
        out[tag] = per
    return out


def _names_a_body(rec):
    """Does this county record name anybody on its governing body?

    Two shapes, because the fleet's boards come in two: a districted board
    keys its people under `districts[].members[]`, and a board elected AT
    LARGE has no districts at all and carries `members[]` at the top of the
    record beside `at_large`. Both are a county naming its governing body.
    """
    for d in rec.get("districts") or []:
        for m in d.get("members") or []:
            if isinstance(m, dict) and m.get("name"):
                return True
    for m in rec.get("members") or []:
        if isinstance(m, dict) and m.get("name"):
            return True
    # A THIRD SHAPE, VIRGINIA'S: a board with some or all of its members elected
    # by the whole county keeps them in an `at-large` section of their own
    # beside the districts, because its pages also give an elected chair a
    # section. Arlington, Highland, Madison and Mathews elect every member that
    # way and have no districts, so read through the first two shapes alone
    # they named nobody. Only the `at-large` anchor counts: other sections
    # beside the districts hold an office, a clerk or a meeting time.
    #
    # A FOURTH, GEORGIA'S: seven counties are governed by one sole
    # commissioner, whose page is that one office in a `sole-commissioner`
    # section with no districts, so it counts the same way.
    for extra in rec.get("extras") or []:
        if extra[0] in ("at-large", "sole-commissioner"):
            for m in extra[2] or []:
                if isinstance(m, dict) and m.get("name"):
                    return True
    return False


def score_covered(tag, counties_named, total_counties, expected, records,
                  named_counties=(), county_maps_owed=()):
    """Every expected function for one instance: verdict, and why.

    Returns (entries, covered) where `entries` is one record per function in the
    standard's own order and `covered` is True only when every function is
    answered or does not apply. An `open` or `unsettled` function fails, and the
    two are reported differently: open is work to do or a record to write,
    unsettled is a question the standard hands to that state's thread.

    A RECORD CAN NOW COVER A FUNCTION, which is what `covers` and `ask` on a
    gap record are for. The standard lets a written record stand in for a level
    the app cannot answer, but only after a dated ask: a refusal counts at once,
    silence once we have asked, followed up and waited thirty days. A qualifying
    record turns `open` into `recorded`, which satisfies the test.

    A record that declares `covers` and carries no qualifying ask leaves the
    function OPEN and is reported beside it with the reason. That is the
    standard's own instruction — "a record written without an ask does not
    count, and the report should say so rather than pass it" — and it is the
    direction that matters, because the cheap failure here is an app passing on
    a note somebody wrote without ever contacting a publisher.

    A record is never credited against a function the app ALREADY answers: the
    verdict is read before the records are, so a stray `covers` cannot turn a
    real answer into a recorded one.
    """
    entries = []
    for number, key, title, required in FUNCTIONS:
        entry = ANSWERS[tag][key]
        verdict, detail = entry.verdict, None
        # `short_units` is None where the level is NOT measured unit by unit,
        # and otherwise the ids of the units the app does not answer. Its
        # presence is what makes a level credited per unit below.
        short_units, unit_universe = None, None
        unit_word = unit_plural = None
        if verdict == "depth":
            if key == "county-government":
                if total_counties is None:
                    verdict = "na"
                    detail = NO_COUNTY_TIER.get(tag)
                else:
                    short = total_counties - counties_named
                    verdict = "answered" if short == 0 else "open"
                    detail = ("%d of %d counties name a governing body"
                              % (counties_named, total_counties))
                    if county_maps_owed:
                        detail += (" and draw it where it is elected by "
                                   "district; %d more %s a body elected by "
                                   "district whose districts are not drawn, "
                                   "or not matched to their members"
                                   % (len(county_maps_owed),
                                      "names" if len(county_maps_owed) == 1
                                      else "name"))
                    # THE COUNTY UNIVERSE IS A COUNT, NOT A LIST. STATE_COUNTIES
                    # holds a number on purpose (every derivable list is a
                    # coverage list, which would make the denominator vacuous),
                    # so the unanswered counties cannot be enumerated and a
                    # credited slug cannot be checked against a universe. What
                    # CAN be checked is the arithmetic: the level closes only
                    # when the counties that name a body plus the distinct
                    # counties with a credited record reach the state's total,
                    # and a slug naming an already-answered county earns
                    # nothing. So `short_units` is the shortfall as a NUMBER of
                    # unnamed counties, carried as an opaque sentinel rather
                    # than a set.
                    short_units = short
                    unit_word, unit_plural = "county", "counties"
                    unit_universe = set(named_counties)
            elif key == "local-government":
                units, named, ward = city_tier(tag, expected)
                owed = ward_maps_owed(tag, units, ward) & named
                named = named - owed
                short = len(units) - len(named)
                verdict = "answered" if short == 0 else "open"
                detail = ("%d of %d units at %s+ name a governing body"
                          % (len(named), len(units),
                             "{:,}".format(expected["floor"])))
                if owed:
                    detail += (" and draw it where it is elected by ward or "
                               "district; %d more %s a body elected by ward "
                               "or district whose wards are not drawn"
                               % (len(owed),
                                  "names" if len(owed) == 1 else "name"))
                if short:
                    rest = sorted((u["name"] for g, u in units.items()
                                   if g not in named))
                    detail += "; unanswered: " + ", ".join(rest[:8])
                    if len(rest) > 8:
                        detail += " and %d more" % (len(rest) - 8)
                short_units = {g for g in units if g not in named}
                unit_universe = set(units)
                unit_word, unit_plural = "unit", "units"
            else:
                fail("%s: `%s` is measured as a depth entry and nothing "
                     "measures it" % (tag, key))
        elif verdict == "answered":
            detail = ", ".join("`%s`" % l for l in entry.layers)
        elif verdict == "na":
            detail = entry.reason
        claimed = records.get(key) or []
        # ONE LETTER MUST NOT PASS A WHOLE TIER. A level measured over every
        # county or every large town used to turn `recorded` the moment ANY
        # record covering it qualified, so one city's refusal would have passed
        # a state's whole local tier with the other units unasked. A record on
        # such a level therefore names the unit it is about, and the level
        # closes only when EVERY unanswered unit has one.
        if short_units is not None:
            # A WHOLE-LEVEL CLAIM WITH NO QUALIFYING ASK IS LEGAL AND EARNS
            # NOTHING, which is the ordinary state of a level nobody has written
            # to yet — New York's two are exactly that, and a first version of
            # this refused them on SHAPE alone, failing the build over records
            # that could never have been credited. The fault Michigan found is
            # about CREDITING, so that is where the refusal belongs: a claim
            # carrying an ask that counts must name its units, because that is
            # the one that would otherwise pass a tier on one letter.
            for gid, qualifies, _n, unit in claimed:
                if unit is None and qualifies:
                    fail("%s: gap record `%s` carries an ask that counts and "
                         "claims the whole of `%s`, which is measured %s by %s. "
                         "Name the %s it is about, as `%s:<%s id>` — one letter "
                         "cannot speak for the %s nobody has asked about."
                         % (tag, gid, key, unit_word, unit_word, unit_word,
                            key, unit_word, unit_plural))
        else:
            for gid, _q, _n, unit in claimed:
                if unit is not None:
                    fail("%s: gap record `%s` names unit %r under `%s`, which "
                         "is answered for the whole state at once rather than "
                         "unit by unit. Drop the unit."
                         % (tag, gid, unit, key))

        credited = [r for r in claimed if r[1]]
        if verdict == "open" and short_units is not None:
            # A credited unit the app already answers earns nothing and is
            # reported: it is a record written about the wrong unit, which is a
            # mistake worth seeing rather than a free pass.
            answered_already = sorted(
                {u for _g, q, _n, u in credited
                 if q and unit_universe is not None and u in unit_universe})
            got = {u for _g, q, _n, u in credited
                   if q and not (unit_universe is not None
                                 and u in unit_universe)}
            if isinstance(short_units, set):
                outside = sorted(got - short_units)
                if outside:
                    fail("%s: `%s` has credited record(s) naming %s, which is "
                         "not a unit this level measures. The level's units are "
                         "this state's %s at the standard's floor."
                         % (tag, key, ", ".join(repr(u) for u in outside),
                            unit_plural))
                left = len(short_units - got)
                closed = len(short_units) - left
                total_short = len(short_units)
            else:
                left = max(short_units - len(got), 0)
                closed, total_short = len(got), short_units
            if closed:
                detail = ((detail.rstrip(". ") + ". " if detail else "")
                          + "%d of the %d unanswered %s %s a credited "
                            "record: %s"
                          % (closed, total_short, unit_plural,
                             "has" if closed == 1 else "have",
                             "; ".join("`%s` (%s) — %s" % (gid, u, note)
                                       for gid, q, note, u in credited if q)))
            if closed and left == 0:
                verdict = "recorded"
            elif closed and left:
                # Only where there is PARTIAL credit. With no credited record
                # the first clause already says how many units are unanswered,
                # and repeating it would make every open level carry the same
                # number twice.
                detail = ((detail.rstrip(". ") + ". " if detail else "")
                          + "The other %d still %s neither an answer nor a "
                            "credited record, so the level stays open"
                          % (left, "has" if left == 1 else "have"))
            if answered_already:
                detail = ((detail.rstrip(". ") + ". " if detail else "")
                          + "Credited record(s) name %s, which the app already "
                            "answers, so they earn nothing here"
                          % ", ".join(answered_already))
        elif verdict == "open" and credited:
            verdict = "recorded"
            detail = "; ".join("`%s` — %s" % (gid, note)
                               for gid, _q, note, _u in credited)
        # A whole-level claim on a per-unit level cannot be credited, so it is
        # never in `credited` and falls through to the earns-nothing line below
        # with its own reason.
        if verdict == "open" and claimed and not credited:
            unearned = "; ".join(
                "`%s`%s — %s" % (gid, " (%s)" % u if u else "", note)
                for gid, _q, note, u in claimed)
            detail = ((detail.rstrip(". ") + ". " if detail else "")
                      + "A record declares this level and earns nothing: "
                      + unearned)
        entries.append(dict(number=number, key=key, title=title,
                           required=required, verdict=verdict, detail=detail,
                           layers=entry.layers, claimed=claimed))
    covered = all(e["verdict"] in ("answered", "na", "recorded")
                  for e in entries)
    return entries, covered


# THE FOURTH TEST USED TO SCORE NEW YORK'S COUNTY TIER WHILE E AND A DASHED IT,
# on the reading recorded above, and that divergence is gone: New York is scored
# statewide on all four tests, so this table is STATE_COUNTIES and the keys
# agree by construction. It is kept as its own name because the two questions
# are still different ones — E asks where we looked and C asks what we ship — and
# a state could again need a different denominator for the two. San Francisco
# has no county above it to ship, so its entry is absent and reads as "does not
# apply" rather than as a failing zero.
COVERED_COUNTIES = dict(STATE_COUNTIES)


def measure(counties, paths, B):
    staged = staged_paths()
    watchers = watcher_texts()
    live = live_instances()
    check_county_universe(live)
    check_answer_map(live)
    expected = load_expected_units()
    if check_city_rosters(live, expected):
        sys.exit(1)
    covering = covering_records(live)
    rows = []

    for tag in live:
        scored = tag not in NO_COUNTY_TIER
        total = STATE_COUNTIES.get(tag)
        ring = ring_size(tag)
        if scored:
            if ring is None:
                fail("%s: no METRO_COUNTY_FIPS in %s — the county universe cannot "
                     "be checked" % (tag, os.path.relpath(outline_path(tag), REPO_ROOT)))
            if ring - INDEPENDENT_CITIES.get(tag, 0) > total:
                fail("%s: the coverage ring holds %d counties%s and "
                     "STATE_COUNTIES says the state has %d. One of the two is "
                     "wrong, and E's denominator depends on it."
                     % (tag, ring,
                        " (%d of them independent cities)"
                        % INDEPENDENT_CITIES[tag]
                        if tag in INDEPENDENT_CITIES else "", total))

        served = {B.slug_of(name) for name in counties.get(tag, {})}
        recorded, statewide = gap_counties(tag)
        covered = served | recorded
        # A STATEWIDE RECORD COVERS THE REST, AND BOTH NUMBERS ARE KEPT. The
        # per-county figure is what a state's own research looks like, so it is
        # carried beside the statewide one rather than replaced by it — reporting
        # 99/99 on the strength of one declaration would hide the fact that Iowa
        # got there county by county and did not need the declaration at all.
        short = (total - len(covered)) if scored else 0
        # LOAD-BEARING ONLY WHERE IT CHANGES THE ANSWER. Iowa and Michigan both
        # publish a record covering every county and both already reach their
        # whole state one county at a time, so saying "Examined does not rest on
        # county-by-county records here" would be false of them — it is true of
        # Minnesota and Kentucky, which reach 0 of 87 and 0 of 120 that way. The
        # console line below names every such record on every run whether or not
        # it carries weight, so one cannot go unseen.
        load_bearing = sorted(statewide) if (scored and short > 0) else []
        unexamined = 0 if load_bearing else short
        if statewide:
            print("build-eam-status: %s — %d statewide gap record(s) covering "
                  "every county: %s%s"
                  % (tag, len(statewide), ", ".join(sorted(statewide)),
                     "" if load_bearing else
                     " (not load-bearing — the state already reaches "
                     "%d of %d counties one at a time)"
                     % (len(covered), total) if scored else ""))

        districts = unanswered = people = 0
        unanswered_names = []
        # The SLUGS of the counties that name a governing body, not just how
        # many: the fourth test credits a county-level record by the county it
        # names, and a record naming a county the app already answers has to be
        # told apart from one naming a county nobody has reached.
        named_counties = set()
        for name, rec in counties.get(tag, {}).items():
            # A COUNTY NAMES A GOVERNING BODY WHEN ANY OF ITS SEATS NAMES
            # SOMEBODY, which is the fourth test's county-tier question and is
            # not the same as Answered's: Answered asks whether every district
            # the app DRAWS says something, and passes a county whose board is
            # recorded as unavailable. Covered asks how many of the state's
            # counties the app answers at all.
            #
            # AN AT-LARGE BOARD HAS NO DISTRICTS AND ITS MEMBERS SIT AT THE TOP
            # OF THE RECORD, so a walk of `districts` alone finds nothing in it
            # and the county reads as naming nobody. Measured on 2026-10-01, 20
            # Illinois and 70 Iowa records are that shape and every one names
            # real people, so Illinois published 63 of 102 counties where it is
            # 83 and Iowa 21 of 99 where it is 91. The standard is explicit that
            # naming the members IS the whole answer for a body elected at
            # large — there is no district to draw — so both shapes count.
            # Wisconsin and Michigan carry no flat records and do not move.
            #
            # The two routes are exhaustive on today's tree: 63 + 20 = 83 is
            # every Illinois county with a record and 21 + 70 = 91 every Iowa
            # one, so no county is left naming somebody by a third route.
            if _names_a_body(rec):
                named_counties.add(B.slug_of(name))
            for d in rec.get("districts") or []:
                districts += 1
                people += sum(1 for m in d.get("members") or []
                              if (m.get("name") or "").strip())
                if not d.get("members") and not d.get("vacancies") and not d.get("note"):
                    unanswered += 1
                    if len(unanswered_names) < 12:
                        unanswered_names.append("%s district %s" % (name, d.get("label")))

        # HOW ANSWERED WAS EARNED, because "all" over a county tier that draws
        # nothing yet is a stronger sentence than the tree supports. The standard
        # gives a district three ways to pass — a name, a vacancy the county
        # states, or a note saying why no name can be shown — and an instance
        # whose county districts are not on the map yet passes on the third,
        # through the records that say so. That is a weaker guarantee than a
        # named seat, exactly as a watched file is weaker than a rewritten one,
        # so the report says which.
        if districts:
            answered_by = "name"
        elif recorded or statewide:
            answered_by = "record"
        else:
            answered_by = None

        # THE SURFACE IS EVERY DATA FILE THE APP READS, not the roster files
        # alone. Wisconsin found that hole: M flagged a 72-record directory of
        # seat counts and missed county-supervisory-districts.json, the 1,590
        # districts it is derived from and the file the whole county-board card
        # is drawn on. A bar that fails the restatement and passes the source
        # is not measuring what it claims to.
        surface = sorted(
            {os.path.relpath(p, REPO_ROOT) for p in set(paths.get(tag, ()))} |
            set(app_data_files(tag)) | set(prefix_classes(tag)))

        planned_rows, class_globs = watch_rows(tag)
        # THE CEILING COUNTS WHAT A PATTERN COULD MATCH, NEVER WHAT IT WAS LEFT,
        # and the first version counted the leftovers — which made it nearly
        # vacuous, caught by its own negative test. The lookup below breaks on
        # the FIRST matching row, so a blanket `*-districts.json` written under
        # the narrow rows only ever claimed the files they had not taken, and a
        # guard reading those claims would have passed it. Counted against the
        # whole surface instead, a blanket is a blanket wherever it sits.
        glob_reach = {label: sum(1 for r in surface
                                 if rx.match(os.path.basename(r) or r))
                      for rx, label, _ in class_globs}
        glob_hits = {label: 0 for _, label, _ in class_globs}
        unmaintained, watched, planned = [], [], []
        for rel in surface:
            if refreshed_by(rel, staged):
                continue
            hits = watched_by(rel, watchers)
            if hits:
                watched.append((rel, hits[0]))
                continue
            # A folder class is keyed by its own path; `os.path.basename` of a
            # path ending in "/" is the empty string, which would look up
            # nothing and read as unplanned forever.
            base = rel if rel.endswith("/") else os.path.basename(rel)
            when = planned_rows.get(base)
            if not when:
                for rx, label, cadence in class_globs:
                    if rx.match(base):
                        when, glob_hits[label] = cadence, glob_hits[label] + 1
                        break
            if when:
                planned.append((rel, when))
                continue
            # What the unrefreshed file IS, which is what decides how fast it
            # rots. Read off the file's own shape rather than the adapter's
            # output: a directory of seat counts contributes no districts, so
            # the adapter view cannot tell it from an empty one.
            unmaintained.append((rel,) + shape_of(os.path.join(REPO_ROOT, rel)))

        for label, reach in sorted(glob_reach.items()):
            claimed = glob_hits[label]
            print("build-eam-status: %s — WATCH.md class `%s` matches %d file(s)"
                  "%s" % (tag, label, reach,
                          "" if claimed == reach
                          else ", %d of them claimed here (the rest by an "
                               "earlier row)" % claimed))
            # A THIRD OF A SEVEN-FILE INSTANCE IS TWO, which refuses a row
            # naming three files of one kind and is not what this guard is for.
            # Its subject is a BLANKET — one cadence claimed over so much of an
            # instance that it must be covering several different clocks, which
            # fire, park, library and board districts do not share. At Illinois's
            # 398 files a third is 132 and the ceiling bites where it should; at
            # Minnesota's 7 it bites on an honest class row. Raised by the Iowa
            # thread, which hit it at Iowa's size. So the ceiling is a third or
            # four files, whichever is larger: four is stated rather than derived,
            # and it is the smallest number at which a class row can name more
            # than a pair without being called a blanket.
            ceiling = max(len(surface) // 3, 4)
            if reach > ceiling:
                fail("%s: WATCH.md class `%s` matches %d of %d files on the "
                     "surface, past this instance's ceiling of %d. One cadence "
                     "over that much of an instance is a claim about several "
                     "different clocks; split the row."
                     % (tag, label, reach, len(surface), ceiling))

        # New York City's five counties are governed by the City Council.
        named_counties |= city_governed_counties(tag, B)
        # A county naming a body elected by district passes only where those
        # districts are drawn (Adam, 2026-10-15).
        maps_owed = county_maps_owed(tag, counties, B) & named_counties
        mapped = named_counties - maps_owed
        # A STATE WHOSE EVERY COUNTY BODY IS ELECTED AT LARGE DRAWS NO COUNTY
        # DISTRICT BECAUSE IT HAS NONE, and naming the members is the whole
        # answer there (the loop above says the same for Covered). West
        # Virginia, at its go-live on 2026-11-10, is the first such state: its
        # 55 commissions are elected countywide, every one is named, and none
        # owes a map, so `districts` is 0 and the test above found nothing to
        # credit. Kentucky is not this case: its records are flat too, but
        # COUNTY_MAPS_OWED names its counties elected by district, so it keeps
        # the record branch.
        if (answered_by is None and scored and not maps_owed
                and len(named_counties) >= (total or 0) > 0):
            answered_by = "name"
        counties_named = len(mapped)
        cov_entries, cov = score_covered(
            tag, counties_named, COVERED_COUNTIES.get(tag), expected,
            covering.get(tag) or {}, mapped, maps_owed)

        rows.append(dict(
            tag=tag, scored=scored, total=total, ring=ring,
            served=len(served), recorded=len(recorded), covered=len(covered),
            statewide=statewide, load_bearing=load_bearing,
            unexamined=unexamined,
            districts=districts, people=people, answered_by=answered_by,
            unanswered=unanswered, unanswered_names=unanswered_names,
            rosters=len(surface), unmaintained=unmaintained,
            watched=watched, planned=planned,
            # None, never False, where a test does not apply to this instance.
            # A city instance has no county frontier, and scoring it zero would
            # read as a failing state rather than as the wrong question.
            E=(unexamined == 0) if scored else None,
            A=(unanswered == 0 and answered_by is not None) if scored else None,
            M=(not unmaintained),
            counties_named=counties_named,
            covered_entries=cov_entries,
            C=cov,
        ))
    return rows


TESTS = ("E", "A", "M", "C")


def letters(row):
    """E.A.M.C. for this row, with `-` where a test does not apply.

    A dot is a test this instance failed and a dash is one it was never asked,
    and the two must not render alike: `··M·` for San Francisco would read as an
    instance failing three bars when it is answering the ones it has.
    """
    return "".join("-" if row[L] is None else (L if row[L] else "\u00b7")
                   for L in TESTS)


def is_done(row):
    """Done when every test that APPLIES is met."""
    return all(row[L] is not False for L in TESTS)


VERDICT_WORD = {"answered": "answered", "open": "open",
                "recorded": "covered by a record", "unsettled": "unsettled",
                "na": "does not apply"}


def covered_lines(row):
    """The fourth test for one instance, level by level, in the standard's order.

    A level covered by a RECORD is printed as well as a level that is short.
    Passing on a written record is a different thing from answering, and the
    whole point of the fourth test is that the difference stays legible — a
    credited level dropping silently out of this list would make an app read as
    though it answered something it only accounted for.

    THE FLOOR SENTENCE IS CONDITIONAL, because it is a claim about this
    instance and it stops being true the moment one of its records is credited.
    A first draft stated it unconditionally; it was correct on the day the test
    shipped, when nothing declared `covers`, and would have gone on telling a
    reader that nothing is credited underneath a list of credited levels.
    """
    out = []
    entries = row["covered_entries"]
    short = [e for e in entries if e["verdict"] not in ("answered", "na",
                                                       "recorded")]
    recorded = [e for e in entries if e["verdict"] == "recorded"]
    unearned = [e for e in short if e.get("claimed")]
    if not short:
        out.append("- **Covered: yes.** Every expected level of government is "
                   "answered%s."
                   % ("" if not recorded else
                      " or covered by a record, %d of them by record"
                      % len(recorded)))
        for e in recorded:
            out.append("  - **%d. %s** — covered by a record rather than "
                       "answered: %s"
                       % (e["number"], e["title"], e["detail"]))
        _append_not_applicable(row, out)
        return out
    floor = ("Each is a floor: a level listed here may already have a "
             "record behind it that does not yet say which level it "
             "covers." if not unearned else
             "A level whose record earns nothing says so underneath it.")
    out.append("- **Covered: no.** %d of the %d expected levels of "
               "government are not answered. %s"
               % (len(short), len(entries), floor))
    for e in short:
        out.append("  - **%d. %s** — %s%s%s"
                   % (e["number"], e["title"], VERDICT_WORD[e["verdict"]],
                      "" if e["required"] else " (required only where the "
                                               "state has the level)",
                      (". " + e["detail"]) if e["detail"] else ""))
        if e["verdict"] == "unsettled":
            out.append("    The standard leaves this one to this app's own "
                       "thread: whether the level exists here at all has not "
                       "been measured, so it is neither passed nor failed "
                       "quietly.")
    for e in recorded:
        out.append("  - **%d. %s** — covered by a record rather than answered: "
                   "%s" % (e["number"], e["title"], e["detail"]))
    _append_not_applicable(row, out)
    return out


def _append_not_applicable(row, out):
    """List the levels that do not apply here, with the reason each time.

    A LEVEL THAT DOES NOT APPLY USED TO RENDER NOWHERE, which is the shape this
    project keeps finding wrong: the test passes and a reader of the report
    cannot see on what grounds. The standard's own words for this branch are
    that "the record states the fact and where it was checked", so the fact and
    the check are printed rather than left in this file's source.
    """
    skipped = [e for e in row["covered_entries"] if e["verdict"] == "na"]
    if not skipped:
        return
    out.append("- **Does not apply here (%d):** each one below is counted "
               "towards Covered by a stated fact rather than by work."
               % len(skipped))
    for e in skipped:
        out.append("  - **%d. %s** — %s" % (e["number"], e["title"],
                                            e["detail"] or "reason not stated"))


def render(rows):
    out = []
    out.append("# E.A.M.C. status")
    out.append("")
    out.append("**Generated by `scripts/build_eam_status.py` — never hand-edit.**")
    out.append("`--check` runs in CI. Regenerate after any roster, gap-record or")
    out.append("workflow change.")
    out.append("")
    out.append("A state is **done** when it is Examined, Answered, Maintained")
    out.append("and Covered, at which point its session moves from expansion to")
    out.append("maintenance. The mark is computed on every run and **goes")
    out.append("backward** the moment a tranche lands without records, a district")
    out.append("stops naming anyone, a roster loses its scheduled job, or a layer")
    out.append("that answered an expected level stops shipping.")
    out.append("")
    out.append("**Covered** is the fourth test, settled on 2026-10-01 and specified")
    out.append("in [`DONE_STANDARD.md`](DONE_STANDARD.md): the app answers every")
    out.append("level of government it is expected to answer, or carries a measured")
    out.append("record of why it cannot. It scores **whether we did the work, not")
    out.append("whether the data exists** — a level no publisher offers, that we")
    out.append("asked about and were refused, counts as covered — so a county")
    out.append("publisher cannot fail an app on it.")
    out.append("")
    # THIS PARAGRAPH IS MEASURED, NOT WRITTEN. It used to state that nothing in
    # a gap record says which level it is about and that no record is credited —
    # true on the day the fourth test shipped, false from the moment a thread
    # tagged its first record, and it would have gone on saying it above a list
    # of credited levels. It is the second hardcoded claim in this renderer to
    # have needed that treatment.
    tagged = sum(len(e["claimed"]) for r in rows
                 for e in r["covered_entries"])
    credited = sum(1 for r in rows for e in r["covered_entries"]
                   for c in e["claimed"] if c[1])
    if not tagged:
        out.append("**No gap record claims a level yet, so every count here is a")
        out.append("floor.** A record can say which levels it covers and who was")
        out.append("asked, when, and what came back; none does, so a level this")
        out.append("report calls open may already have a record behind it. The")
        out.append("report understates an app rather than passing one.")
    else:
        out.append("**%d gap-record claim%s name%s a level, %d of which %s a"
                   % (tagged, "" if tagged == 1 else "s",
                      "s" if tagged == 1 else "", credited,
                      "carries" if credited == 1 else "carry"))
        out.append("dated ask that counts.** A level this report calls open and")
        out.append("that no record claims is still a floor. A claim that earns")
        out.append("nothing is printed under its level with the reason, rather")
        out.append("than passed.")
    out.append("")
    out.append("A level measured over every county, or every local government")
    out.append("above the standard's floor, is credited **unit by unit**: a record")
    out.append("names the county or unit it is about and the level closes only")
    out.append("when every unanswered one is either answered or has its own")
    out.append("credited record. One refusal cannot carry a whole tier.")
    out.append("")
    out.append("Raw gap-record counts are still reported and are deliberately")
    out.append("**not** a bar: a county that will never publish a map would keep a")
    out.append("state open forever while telling a reader nothing.")
    out.append("")
    out.append("Every instance the deploy publishes is scored, and a state joins")
    out.append("this table on the commit that publishes it: the fleet is read from")
    out.append("the tree and the deploy's own excludes, never from a list here. A")
    out.append("`-` is a test that does not apply to an instance, which is a")
    out.append("different thing from one it failed.")
    out.append("")
    out.append("| state | E.A.M.C. | counties | examined | districts | named | "
               "answered | files | maintained | covered |")
    out.append("|---|---|---|---|---|---|---|---|---|---|")
    for r in rows:
        if r["scored"]:
            counties = "%d" % r["total"]
            examined = "%d/%d" % (r["total"] if r["load_bearing"]
                                  else min(r["covered"], r["total"]), r["total"])
            if r["load_bearing"]:
                examined += " §"
            answered = ("all" if r["A"] else
                        ("%d short" % r["unanswered"] if r["unanswered"]
                         else "nothing recorded"))
            if r["A"] and r["answered_by"] == "record":
                answered = "by record"
        else:
            counties = examined = answered = "—"
        ok = sum(1 for e in r["covered_entries"]
                 if e["verdict"] in ("answered", "na"))
        out.append("| %s | **%s** | %s | %s | %d | %s | %s | %d | %s | %s |" % (
            r["tag"], letters(r), counties, examined,
            r["districts"], "{:,}".format(r["people"]), answered,
            r["rosters"],
            "all" if r["M"] else "%d without a job" % len(r["unmaintained"]),
            "all %d levels" % len(r["covered_entries"]) if r["C"]
            else "%d of %d levels" % (ok, len(r["covered_entries"])),
        ))
    out.append("")
    if any(r["load_bearing"] for r in rows):
        out.append("§ Examined in part by a record covering the whole state rather")
        out.append("than county by county. That is a weaker statement than a record")
        out.append("per county, so each one is named under its state below.")
        out.append("")
    for tag, why in sorted(NO_COUNTY_TIER.items()):
        out.append("- **%s** — no county frontier, so E and A do not apply. %s"
                   % (tag, why))
    out.append("")

    out.append("## What each state still needs")
    out.append("")
    for r in rows:
        done = is_done(r)
        # The mark is four tests since 2026-10-01, and this heading is the one
        # place it was still spelled with three. San Francisco is the first
        # instance to pass all four, so it is the first run where the stale
        # literal would have been read by anybody.
        out.append("### %s — %s" % (r["tag"], "**E.A.M.C.**" if done else letters(r)))
        out.append("")
        if not r["scored"]:
            out.append("- **E and A do not apply.** %s" % NO_COUNTY_TIER[r["tag"]])
            if r["districts"]:
                out.append("  The county roster it does ship is reported and not "
                           "gated: %d district(s), %s people named."
                           % (r["districts"], "{:,}".format(r["people"])))
            out.append("  The mark therefore rests on Maintained alone.")
        if r["load_bearing"]:
            out.append("- **Examined by a statewide record:** %s account%s for "
                       "every county in the state, which is what Examined rests "
                       "on here: %d of %d counties are covered one at a time — "
                       "served by a roster or named individually — and the rest "
                       "by the record%s. That is a weaker statement, and it is "
                       "the honest one while the answer is the same in every "
                       "county."
                       % (", ".join("`%s`" % g for g in r["load_bearing"]),
                          "s" if len(r["load_bearing"]) == 1 else "",
                          min(r["covered"], r["total"]), r["total"],
                          "" if len(r["load_bearing"]) == 1 else "s"))
        if r["scored"] and r["A"] and r["answered_by"] == "record":
            out.append("- **Answered by record, not by name.** No county district "
                       "is drawn yet, so nothing is left silent — the absence is "
                       "written down. That is the standard's third branch and it "
                       "is a weaker guarantee than a named seat: the mark will "
                       "move to names the day the districts ship.")
        if done:
            out.append("")
            out.append("Every test that applies is met. Expansion is finished;")
            out.append("this instance is in maintenance.")
            out.append("")
            out.extend(covered_lines(r))
            out.append("")
            for rel, workflow in r["watched"]:
                out.append("- **Watched, not rewritten:** `%s` is refreshed by no "
                           "job because it cannot safely be — `%s` checks its "
                           "source weekly and opens an issue when it moves. "
                           "That is a weaker guarantee than a rewrite: it tells "
                           "you the source changed and a person still has to "
                           "act." % (rel, workflow))
            if r["watched"]:
                out.append("")
            continue
        if r["E"] is False:
            out.append("- **Examined: no.** %d of %d counties have neither a roster "
                       "nor a gap record naming them. They are not blocked — they "
                       "are unlooked-at, which is the one state this bar refuses."
                       % (r["unexamined"], r["total"]))
        if r["A"] is False and r["answered_by"] is None:
            out.append("- **Answered: no.** The app's county tier draws no "
                       "district and records no absence, so a reader is told "
                       "neither a name nor a reason.")
        elif r["A"] is False:
            out.append("- **Answered: no.** %d district(s) name nobody, are not "
                       "marked vacant and carry no note: %s"
                       % (r["unanswered"], "; ".join(r["unanswered_names"])))
        for rel, workflow in r["watched"]:
            out.append("- **Watched, not rewritten:** `%s`, by `%s` — counts "
                       "for Maintained, and is a weaker guarantee than a "
                       "rewrite." % (rel, workflow))
        if r["planned"]:
            out.append("- **Under a WATCH.md plan (%d):** re-checked on a "
                       "stated cadence rather than by a job — %s"
                       % (len(r["planned"]),
                          ", ".join("`%s`" % (x if x.endswith("/")
                                                 else os.path.basename(x))
                                    for x, _ in r["planned"])))
        if not r["M"]:
            by = {}
            for _, kind, _ in r["unmaintained"]:
                by[kind] = by.get(kind, 0) + 1
            out.append("- **Maintained: no.** %d file(s) under no scheduled job "
                       "at all, neither rewriting nor watching — %d boundary, "
                       "%d census, %d structure, **%d naming people**. %s"
                       % (len(r["unmaintained"]),
                          by.get("geometry", 0), by.get("census", 0),
                          by.get("structure", 0), by.get("roster", 0),
                          "No officeholder is going stale here; what these want "
                          "is a stated re-check cadence, not a weekly scraper."
                          if not by.get("roster") else
                          "The roster files are the urgent ones: a name goes "
                          "wrong the week a member leaves."))
            for rel, kind, n in r["unmaintained"]:
                if kind == "roster":
                    out.append("  - `%s` — names **%d** people and nothing "
                               "refreshes them, so they go stale at the speed "
                               "that body turns over." % (rel, n))
                elif kind == "geometry":
                    out.append("  - `%s` — **%d** boundary feature(s), naming "
                               "nobody. It rots on reapportionment rather than "
                               "on officeholder churn, so a weekly job would "
                               "be a guaranteed no-op; what it wants is a "
                               "`WATCH.md` row stating when the lines are "
                               "re-checked." % (rel, n))
                elif kind == "census":
                    out.append("  - `%s` — **%d** file(s), served by URL prefix "
                               "rather than listed, naming nobody. It is "
                               "superseded by the next decennial census and by "
                               "nothing else, so what it wants is a `WATCH.md` "
                               "row carrying that date." % (rel, n))
                else:
                    out.append("  - `%s` — names nobody; it carries structure "
                               "(seat counts, addresses, links). Slower to "
                               "rot, on link rot rather than on officeholder "
                               "churn, and still refreshed by nothing." % rel)
        out.extend(covered_lines(r))
        out.append("")
    return "\n".join(out).rstrip() + "\n"


def city_surface():
    """Every city roster the report counts, read off the tables that count them.

    A path named in one of those tables and missing from the tree is reported
    by the measurement itself, so it is skipped here rather than failed twice.
    """
    rels = set()
    for rows in CITY_ROSTERS.values():
        rels.update(rel for rel, _key in rows)
    for files in CITY_FILES.values():
        rels.update(files.values())
    for _names, rel in CITY_GOVERNED_COUNTIES.values():
        rels.add(rel)
    return sorted(r for r in rels
                  if os.path.exists(os.path.join(REPO_ROOT, r)))


def check_workflows(paths, staged):
    """A scheduled workflow that rewrites a roster this report COUNTS must
    regenerate it and commit it.

    The same rule `build_county_pages.py`, `build_officeholder_tables.py` and
    `build_concept_pages.py` already enforce, and it arrived here the way those
    three predict: #1093's bot PR went red on `build_eam_status.py --check`
    because Sangamon lost a member to a vacancy, the `people` figure moved, and
    no roster workflow rebuilds this file. The bot wrote the change and a human
    had to work out why a refresh of one county's names failed a gate about the
    whole fleet.

    THE SURFACE IS MEASURED, NEVER LISTED. The three siblings each carry a
    hand-written `counts` list because each owns a handful of pages; this report
    reads every roster `build_county_pages`' adapters read — 71 files across
    four instances on the day this was written — and that set moves whenever a
    county ships. So the surface is `load_rosters()`'s own `paths`, and the
    workflows are whatever `refreshed_by()` already says stages one. A list
    here would go stale at the speed of the Illinois frontier.

    IT IS THE ADAPTER SURFACE AND NOT EVERY `data/app` FILE, which Michigan
    measured rather than assumed (`mi/BOARD.md`, 2026-09-22): of its six weekly
    roster jobs only `update-mi-commissioner-roster.yml` moves the figure,
    because `people` counts the districts these adapters name and not every
    officeholder an instance ships. Requiring the step on the other five would
    ask 59 workflows across the fleet to regenerate a file they cannot change.

    THE CITY TIER IS COUNTED TOO, AND THE FIRST VERSION OF THIS GATE NEVER ASKED
    ABOUT IT (2026-10-16). The adapter surface is the county boards; the report
    also counts the city rosters `CITY_ROSTERS`, `CITY_FILES` and
    `CITY_GOVERNED_COUNTIES` name, and the jobs that rewrite those had no step
    and no gate. Wisconsin's #1572 went red on its own pull request that way on
    2026-10-15. So the surface is both sets, each read from the table the
    measurement itself uses. The files `ROLE_NAME_KEYS` and `SHAPE_CASES` name
    are NOT on it: they are fixtures for the self-tests, and nothing the report
    prints is counted from them.
    """
    surface = sorted({os.path.relpath(p, REPO_ROOT)
                      for tag in paths for p in paths[tag]}
                     | set(city_surface()))
    named = {}
    for rel in surface:
        for workflow in refreshed_by(rel, staged):
            named.setdefault(workflow, set()).add(rel)
    for workflow in sorted(named):
        text = open(os.path.join(REPO_ROOT, workflow), encoding="utf-8").read()
        lines = text.splitlines()
        rosters = ", ".join(sorted(named[workflow]))
        # RUN and STAGED, never merely MENTIONED, for both of these. The step
        # this gate asks for carries a comment naming the script and the file,
        # so a plain `in text` test is satisfied by that comment and passes a
        # workflow that regenerates nothing — measured on this gate's own
        # first draft, where the second check was vacuous for exactly that
        # reason and a negative test caught it.
        if not any(line.strip() == "python3 scripts/build_eam_status.py"
                   for line in lines):
            fail("%s rewrites %s and never regenerates docs/EAM_STATUS.md — "
                 "add a step running python3 scripts/build_eam_status.py and "
                 "`git add docs/EAM_STATUS.md`, or its next refresh that moves "
                 "a count fails this gate on the bot's own pull request"
                 % (workflow, rosters))
        if not any("git add " in line and "docs/EAM_STATUS.md" in line
                   for line in lines):
            fail("%s regenerates docs/EAM_STATUS.md and never commits it — "
                 "add it to that job's `git add`" % workflow)
    if not named:
        fail("no scheduled workflow stages any of the %d rosters this report "
             "counts, which cannot be true — the surface or the staged-path "
             "reader has broken" % len(surface))
    print("build-eam-status: %d scheduled workflows regenerate this report"
          % len(named))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true",
                    help="fail if docs/EAM_STATUS.md is not what this run produces")
    ap.add_argument("--report", action="store_true",
                    help="print the table and write nothing")
    ap.add_argument("--selftest", action="store_true",
                    help="hold shape_of to files whose shape is settled")
    args = ap.parse_args()

    if args.selftest:
        selftest()
        return

    check_geometry_names_nobody()
    check_undeclared_name_keys()
    counties, paths, B = load_rosters()
    check_workflows(paths, staged_paths())
    rows = measure(counties, paths, B)
    body = render(rows)

    if args.report:
        print(body)
        return

    if args.check:
        if not os.path.exists(OUT_PATH):
            fail("docs/EAM_STATUS.md is missing — run "
                 "`python3 scripts/build_eam_status.py`")
        if open(OUT_PATH, encoding="utf-8").read() != body:
            fail("docs/EAM_STATUS.md is stale — run "
                 "`python3 scripts/build_eam_status.py`")
    else:
        with open(OUT_PATH, "w", encoding="utf-8") as f:
            f.write(body)

    marks = " ".join("%s=%s" % (r["tag"], letters(r)) for r in rows)
    for r in rows:
        short = [e for e in r["covered_entries"]
                 if e["verdict"] not in ("answered", "na")]
        print("build-eam-status: %s — covered: %d of %d expected level(s)%s"
              % (r["tag"], len(r["covered_entries"]) - len(short),
                 len(r["covered_entries"]),
                 "" if not short else "; not answered: " +
                 ", ".join("%d %s" % (e["number"], e["key"]) for e in short)))
    done = [r["tag"] for r in rows if is_done(r)]
    print("build-eam-status: OK — %s; %s" % (
        marks,
        ("in maintenance: " + ", ".join(done)) if done
        else "no instance is E.A.M.C. yet"))


if __name__ == "__main__":
    main()
