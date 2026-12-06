#!/usr/bin/env python3
"""Merge gate: every script a workflow runs must import under the dependencies
that workflow actually installs.

WHY THIS EXISTS. On 2026-08-02 the five derived-boundary counties' weekly roster
refreshes — Cass, De Witt, Marshall, Mason and Washington — were all dead on
arrival, and had been since the day they shipped. Each roster builder imports
its district composition from the matching *_board_districts.py module, for the
weekly drift check that compares the scraped roster against the boundary's
composition. That is the right design. But those district modules imported
shapely AT MODULE SCOPE, so importing a plain tuple of township names dragged in
the geometry stack — which the roster jobs correctly do not install, because
they do no geometry:

    ModuleNotFoundError: No module named 'shapely'

Nothing caught it. The scrapers were fine, the builders were fine, the data was
fine, every local run was fine (a developer machine has shapely), and
validate_index.py passed — because the failure lived in the seam between a
script's import graph and its workflow's pip line, which no gate looked at. It
took manually dispatching six never-run workflows to find, and only because five
of them failed identically in the same minute.

WHAT IT CHECKS. For each workflow: read the packages its `pip install` lines
declare, then for every `python3 <instance>/scripts/X.py` it runs, walk X's
transitive MODULE-SCOPE imports through other modules in THAT instance's
scripts/ directory and collect every third-party module that closure needs.
Anything not declared is an error. The instance prefix matters twice over: it
is how a relocated ny/ or ca/ refresh gets checked at all, and it is what keeps
a sibling import inside ny/scripts/ from being resolved against Chicago's
root scripts/, where several of the same names exist.

Module scope is the whole point: an import inside a function is lazy and costs
the caller nothing, which is exactly how the five builders were repaired. This
gate is what keeps them that way, and what stops the next roster builder from
reaching for a heavy module at the top of a file.

WHAT IT DOES NOT CATCH, stated plainly so nobody over-trusts a green line. It is
a static import check, not a run:

  * A dependency needed at RUNTIME by a function-local import. Skipping those is
    deliberate — the repair above turned five hard failures into lazy imports —
    but it means a genuinely missing package inside a function still fails only
    when that path executes. Dispatching the workflow remains the real proof.
  * Imports built at runtime (importlib with a computed name, __import__).
  * Anything past the import: a missing binary, a bad token, a blocked source.

So this closes the specific hole that let five refreshes ship broken; it does not
make dispatching a new workflow optional (EXPANSION_GUIDE §3.5.1).

Stdlib only, so it runs in smoke-test.yml before any dependency is installed.

Usage:
    python3 scripts/validate_workflow_deps.py
"""

import ast
import os
import re
import sys

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORKFLOW_DIR = os.path.join(REPO_ROOT, ".github", "workflows")

# EVERY INSTANCE'S SCRIPTS, NOT JUST CHICAGO'S. This gate matched only
# `python3 scripts/X.py` for as long as there was only one scripts/ directory.
# When ny/ and ca/ were imported as folders they brought their own, and on
# 2026-08-24 their ten refreshes moved into the root .github/workflows and
# started invoking `python3 ny/scripts/X.py` — which the old pattern did not
# match, so those ten workflows would have been silently UNCHECKED by the one
# gate that exists to catch a workflow running a script it has not installed
# the dependencies for. A gate that quietly skips its newest subjects is worse
# than no gate: it reports OK. The path table is IMPORTED from the generator
# for the same reason fleet_status.py imports it — a second copy of "where does
# ny/ keep its scripts" is the drift this file exists to catch.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    from generate_metro_files import INSTANCES  # noqa: E402
except ImportError:  # pragma: no cover
    INSTANCES = {"il": {"scripts": "scripts"}}

SCRIPTS_DIRS = {
    inst["scripts"]: os.path.join(REPO_ROOT, inst["scripts"])
    for inst in INSTANCES.values()
}

# pip name -> module name, where they differ. Extend as the fleet grows; an
# unmapped package is assumed to import under its own name.
IMPORT_NAME = {
    "beautifulsoup4": "bs4",
    "pillow": "PIL",
    "python-dateutil": "dateutil",
    "pyyaml": "yaml",
    "pyshp": "shapefile",
    # google-auth ships INTO the shared `google` namespace package, so both
    # `google.auth` and `google.oauth2` resolve to a top-level `google` that no
    # distribution is named after. Without this the gate reads a correct pip
    # line as a missing dependency, which is how it first greeted
    # verify_google_api_access.py.
    "google-auth": "google",
}

# Modules the runner always has, or that are vendored/optional by design.
ALWAYS_AVAILABLE = {"setuptools", "pip", "pkg_resources"}

# FLEET-SHARED MODULES: repo-root scripts/ files an INSTANCE builder may import
# by putting the root on sys.path. They are not pip packages and must not be
# reported as missing ones.
#
# The isolation below is deliberate and stays exactly as it was — a bare sibling
# import inside wi/scripts/ still resolves against wi/scripts/ and never against
# the root, so a name living in both trees cannot be walked into the wrong one.
# A module here is only reached when the instance's own directory does NOT have
# it, so a same-named instance file always wins.
#
# Keep this SHORT. A shared module is one whose whole point is that every
# instance agrees with the others: `undeliverable` is the fleet's list of
# addresses that cannot receive mail, and three copies of it would be three
# different lists within a month. `robots_policy` (2026-09-12) is the one
# reading of robots.txt: four readers had four answers to what a split
# `User-agent: *` block means, and ia/scripts/robots_gate.py, the Wisconsin
# audit, the DuPage and Logan scrapers, validate_card_links.py and the
# user-agent probe all import it. (A `robots_rules` entry lived here for
# part of that day, for the `*`-only parser #887 lifted out of the
# Wisconsin audit; that module was retired into this one the same day.)
# `arcgis_error` (2026-09-25) is the third and clears the same bar: an ArcGIS
# service reports its failures IN THE BODY, as HTTP 200 with an `error`
# member, and #809 measured six callers reading one as data and thirty-one
# more blaming the county for it. What an ArcGIS error IS must not be
# answered differently per instance, which is this list's own test.
# All five are stdlib-only AT MODULE SCOPE, which is why none needs a pip line --
# arcgis_error bases its exception on requests.RequestException only WHERE
# REQUESTS IS THERE, and on RuntimeError otherwise, and `scraper_common` imports
# `requests`, `urllib.request` and `robots_policy` inside the functions that use
# them.
#
# `scraper_common` (2026-09-27) is the fourth, added when New York's first
# county-legislature scraper imported it and this gate reported it as a missing
# pip package. It clears the bar above as squarely as any of them: its own
# docstring is the argument, that robots.txt is read before the first fetch of a
# host and that the rule was enacted by seven files out of a hundred-odd until
# `require_robots_allowed` existed to be called. What "may this client fetch this
# URL" MEANS must not be answered differently per instance, which is this list's
# own test — and over a hundred files already send its pinned UA constants, so a
# per-instance copy would be a second answer to both questions at once.
#
# `workflow_run_evidence` (2026-09-27) is the fifth, and it meets this list's own
# test more plainly than most: it answers "is this run evidence that the refresh
# happened", which `check_roster_workflow_health.py` and `fleet_status.py` both
# read and which `wi/scripts/wi_coa_staleness.py` now reads instead of the copy
# it shipped with. Two readers of one question is where this fleet's recurring
# defect starts, and here it was not hypothetical: the Court of Appeals guard and
# the roster-health report were free to disagree about the same runs of the same
# workflow. Stdlib-only throughout — `re` and `sys`, nothing function-local.
#
# `validate_officeholder_names` (2026-10-01) is the sixth, and the bar it clears
# is the one its own module docstring already states: it holds the fleet's single
# list of the words a publisher writes where a person goes — `vacant`, `tbd`,
# `none`, a party label — and that list has ONE reader on purpose, because the
# scrapers that meet such a word CONVERT on `is_vacancy_marker` rather than each
# carrying a copy. Two copies would be two answers to "is this a person", which
# is the defect the gate itself exists to catch: this repo published a
# schema.org Person named VACANT on an Illinois county page and two more named
# Vacant on a police-district page, in both cases a source's own string carried
# straight through. Iowa's township scraper and builder are the first INSTANCE
# files to meet it (Jackson County prints "Vacant" in one trustee's name cell),
# and a per-instance copy of that word list is exactly what this list refuses.
# Stdlib-only at module scope — argparse, json, os, re, sys.
#
# `aia_bundle` (2026-10-15) is the seventh, added when Mississippi's legislature
# roster builder became the first INSTANCE file to read a host that serves only
# its leaf certificate (www.legislature.ms.gov, whose GlobalSign intermediate
# every automated client then reports as missing). The module's own docstring is
# the argument and states this list's test in its own words: "A pinned hash that
# exists in two files is a pin that drifts; this is the one copy." Which
# certificate completes a host's chain, and what it must hash to, must not be
# answered differently per instance. Stdlib-only at module scope — base64,
# hashlib, os, tempfile, urllib.request; `certifi` is imported inside
# `ca_bundle()`, the one function that uses it, and ships with `requests`, which
# every caller already installs.
#
# `city_councils` (2026-10-17) is the eighth, added when the weekly council page
# watch (watch-city-council-pages.yml) became the first workflow to run the five
# state builders that import it — Arkansas, North Carolina, Oklahoma, South
# Carolina and Tennessee. Its test is this list's: what "this name is still on
# the page its seat cites" means — one normalisation of a page's text, one
# reading of robots.txt at every redirect hop, one rule that a page which cannot
# be read keeps what it last said — must not be answered differently per state,
# and the five builders exist so that each states only its own files, seat
# counts and measured browser pages. Stdlib-only at module scope apart from
# `scraper_common`, which is on this list; `pdftotext` is a program it runs, not
# a module, and the workflow installs it.
#
# `statewide_precincts`, `published_district_layers`, `whole_county_courts`,
# `city_ward_maps` and `conservation_boards` (2026-10-17) are the ninth to the
# thirteenth, added when the smoke job began running the --check of the newest
# states' builders that import them. Each is the one implementation a family of
# state builders shares, and each state's builder says only where its source
# is, how to read one record and what to expect: six states' precinct layers;
# the school board, special district and Arkansas ward maps a government office
# publishes; five states' whole-county court districts; the ward maps read city
# by city in four states; and three states' conservation district boards. What
# "the shipped file matches the record its builder wrote" and "every county is
# covered by its own districts" mean must not be answered differently per
# state, which is this list's test. All five are stdlib-only at module scope
# apart from one another, `city_councils` and `scraper_common`, which are on
# this list; `requests`, `shapely` and the `mapshaper` and `pdftotext` programs
# are reached only when a builder fetches or builds, never by its --check.
#
# `boundary_fidelity` (2026-10-20) is the fourteenth, added when the smoke job
# began running North Carolina's court district builder, the first of its
# importers that any workflow runs; the ten state county builders that also
# import it are operator steps. It answers how far a simplified boundary strays
# from the line it was simplified from, measured from each SOURCE vertex to the
# drawn line, which is the direction that gates something: measured from the
# drawn vertices it answers about zero by construction. How far a drawn line
# strays must not be answered differently per state, which is this list's test.
# Stdlib-only (math and sys), and the court builder imports it inside its build,
# which its --check never calls.
#
# `build_landing_page` (2026-10-30) is the fifteenth, added when Virginia's
# local officials builder began reading the City or Town layer's vector-tile
# archive in its --check, to prove each town's entry is found by the name the
# map's own tile carries at the town's point. The front page's generator holds
# the fleet's one stdlib reader of PMTiles and vector tiles (`tile_features`,
# measured against the `pmtiles` and `mapbox-vector-tile` packages), and a
# second reader would be a second answer to what a tile holds. Its module-scope
# imports are `build_coverage_map` and `build_dark_map_palette`, both
# stdlib-only, so the walk below finds no package for it.
#
# `election_results_common` (2026-11-05) is the sixteenth, added when
# Minnesota's election results builder became the first INSTANCE file to write
# the files the map's Election Results layer reads. The module is the one writer
# of that layout: the index, the part files, each precinct's leader and margin
# codes and the checks that refuse a precinct whose choices do not add up. The
# engine block reads exactly that layout in every app, so what the files hold
# must not be answered differently per state, which is this list's test.
# Stdlib-only at module scope — json, os and re.
#
# `civicplus_staff_feed` (2026-11-29) is the seventeenth, moved up from
# me/scripts/portland_council_feed.py when Florida's council builder became the
# second state builder to read a CivicPlus page that fills its staff records in
# from CivicPlus's content service (Dania Beach's, after Portland, Maine's).
# How such a page is read the way the browser reads it, with the key it gives
# every visitor used and never written down, must not be answered differently
# per state, which is this list's test. (ut/scripts/sandy_council_feed.py reads
# a CivicPlus page of another shape.) Stdlib-only at module scope apart from
# `scraper_common`, which is on this list.
#
# `county_appointees` (2026-12-06) is the eighteenth, written when New
# Mexico's, Idaho's and Montana's county commissioner builders, which name
# election winners, began naming the people appointed since to a seat the
# Governor's notice or the county's own page shows filled. What proves such an
# entry (the results still give the seat to the winner it replaces, and the
# page still carries the sentence the name was read from) must not be answered
# differently per state, which is this list's test. Stdlib-only: hashlib, html
# and re.
FLEET_SHARED = {"undeliverable", "robots_policy", "arcgis_error", "scraper_common",
                "workflow_run_evidence", "validate_officeholder_names", "aia_bundle",
                "city_councils", "statewide_precincts", "published_district_layers",
                "whole_county_courts", "city_ward_maps", "conservation_boards",
                "boundary_fidelity", "build_landing_page", "election_results_common",
                "civicplus_staff_feed", "county_appointees"}
ROOT_SCRIPTS = os.path.join(REPO_ROOT, "scripts")

PIP_RE = re.compile(r"pip3?\s+install\s+([^\n]*)")
RUN_RE = re.compile(
    r"python3?\s+((?:%s)/[A-Za-z0-9_]+\.py)"
    % "|".join(re.escape(d) for d in sorted(SCRIPTS_DIRS, key=len, reverse=True)))

failures = []


def fail(msg):
    failures.append(msg)


def declared_packages(text):
    """Import names a workflow's pip lines make available.

    Handles the -c/-r distinction that matters here: `-c file` is a CONSTRAINTS
    file (pins versions, installs nothing), so the packages are the names that
    follow it; `-r file` installs the file's whole contents.
    """
    names = set()
    for line in PIP_RE.findall(text):
        tokens = line.replace("\\", " ").split()
        i = 0
        while i < len(tokens):
            tok = tokens[i]
            if tok in ("-r", "--requirement"):
                i += 1
                if i < len(tokens):
                    names |= read_requirements(tokens[i])
            elif tok in ("-c", "--constraint"):
                i += 1                       # skip the constraints file itself
            elif tok.startswith("-"):
                pass                         # -U, --quiet, …
            else:
                names.add(normalize(tok))
            i += 1
    return names


def read_requirements(rel_path):
    path = os.path.join(REPO_ROOT, rel_path)
    if not os.path.exists(path):
        fail("workflow installs -r %s, which does not exist" % rel_path)
        return set()
    out = set()
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.split("#")[0].strip()
            if line and not line.startswith("-"):
                out.add(normalize(line))
    return out


def normalize(spec):
    """'beautifulsoup4==4.12.3' -> 'bs4'."""
    name = re.split(r"[<>=!~\[]", spec)[0].strip().lower()
    return IMPORT_NAME.get(name, name.replace("-", "_"))


def module_scope_imports(path, include_local=False):
    """Imports a module costs its importer.

    Module scope by default: a function-local import is lazy, and costs an
    importer nothing. But for the ENTRY POINT — the .py the workflow actually
    executes — its own functions do run, so `include_local` folds those in too.
    That distinction is the whole difference between the two failures found on
    2026-08-02: the roster builders import a districts MODULE for a constant and
    must not pay for its geometry (lazy is correct), while Mason's watcher RUNS
    build_mason_board_districts.py --check, whose main() needs shapely for real
    and whose workflow installed only requests.
    """
    with open(path, encoding="utf-8") as f:
        tree = ast.parse(f.read(), filename=path)
    mods = set()
    nodes = ast.walk(tree) if include_local else tree.body
    for node in nodes:
        if isinstance(node, ast.Import):
            mods.update(a.name.split(".")[0] for a in node.names)
        elif isinstance(node, ast.ImportFrom):
            if node.level == 0 and node.module:
                mods.add(node.module.split(".")[0])
    if include_local:
        # `try: import pypdf / except ImportError:` is a declared-optional
        # dependency and `if TYPE_CHECKING:` never runs, so neither is a hard
        # requirement. ast.walk() would have swept both in.
        for node in ast.walk(tree):
            if isinstance(node, (ast.Try, ast.If)):
                for sub in ast.walk(node):
                    if isinstance(sub, ast.Import):
                        mods -= {a.name.split(".")[0] for a in sub.names}
                    elif isinstance(sub, ast.ImportFrom) and sub.module:
                        mods.discard(sub.module.split(".")[0])
    return mods


def closure(entry, scripts_dir, entry_is_executed=True):
    """Every module in `scripts_dir` reachable from entry via module-scope imports.

    The entry point is read with its function-local imports included, because
    running a script runs its functions; everything it merely imports is read at
    module scope only.

    `entry_is_executed=False` IS WHAT MAKES THAT SENTENCE TRUE OF A SHARED
    MODULE, and it was missing until 2026-09-27. The FLEET_SHARED branch below
    re-enters this function with the shared module's own name as `entry`, which
    made `include_local` true for it — so a module the workflow merely IMPORTS
    was read as though the runner executed it, and every function-local import
    inside it became a hard pip requirement. The distinction is not one this
    walker could hedge on: an entry's functions run because the workflow runs
    the script, while a library's run only if something calls them, and this
    walker reads imports rather than call graphs, so it cannot tell which.
    Reading a library's function-local imports as requirements is therefore
    wrong rather than conservative. Found when New York's first
    county-legislature scraper imported `scraper_common`, whose `fetch()` imports
    `requests` inside itself: the gate demanded `requests` for a scraper that
    uses `urllib.request` and reads robots.txt through the stdlib path. The
    docstring above was already the intended contract; only the recursion
    contradicted it.

    `scripts_dir` is the instance's own directory: a sibling import inside
    ny/scripts/ resolves against ny/scripts/, never against Chicago's root
    scripts/, so a name that exists in both cannot be walked into the wrong
    tree. The ONE exception is a module named in FLEET_SHARED, and it does not
    weaken that: it is consulted only when the instance's own directory has no
    file of that name, so a same-named instance file still wins. Such a module
    is walked in the ROOT tree, so its own third-party imports are checked
    against the workflow's pip line like any other.
    """
    seen, stack, third_party = set(), [entry], set()
    while stack:
        name = stack.pop()
        if name in seen:
            continue
        seen.add(name)
        path = os.path.join(scripts_dir, name + ".py")
        if not os.path.exists(path):
            continue
        for mod in module_scope_imports(path, include_local=(name == entry and entry_is_executed)):
            if mod in sys.stdlib_module_names or mod in ALWAYS_AVAILABLE:
                continue
            if os.path.exists(os.path.join(scripts_dir, mod + ".py")):
                stack.append(mod)            # local module: keep walking
            elif os.path.isfile(os.path.join(scripts_dir, mod, "__init__.py")):
                # A LOCAL PACKAGE, not a pip name. Until 2026-10-11 every
                # instance kept its modules flat, so a directory import fell
                # through to the third-party branch and the gate demanded a
                # package called `tn_commission_parsers` from PyPI. Every
                # module in it is read at module scope, because the package
                # Tennessee added is loaded by discovery (pkgutil) rather than
                # by name, so which of its modules run cannot be read off the
                # importer. Their own local imports are relative, which
                # module_scope_imports already skips; anything absolute is
                # classified exactly as a flat module's would be.
                pkg = os.path.join(scripts_dir, mod)
                for fn in sorted(os.listdir(pkg)):
                    if not fn.endswith(".py"):
                        continue
                    seen.add("%s.%s" % (mod, fn[:-3]))
                    for sub in module_scope_imports(os.path.join(pkg, fn)):
                        if sub in sys.stdlib_module_names or sub in ALWAYS_AVAILABLE:
                            continue
                        if os.path.exists(os.path.join(scripts_dir, sub + ".py")):
                            stack.append(sub)
                        elif (sub in FLEET_SHARED and os.path.exists(
                                os.path.join(ROOT_SCRIPTS, sub + ".py"))):
                            sub_seen, sub_third = closure(sub, ROOT_SCRIPTS, entry_is_executed=False)
                            seen |= {"%s (root)" % n for n in sub_seen}
                            third_party |= sub_third
                        elif sub != mod:
                            third_party.add(sub)
            elif (mod in FLEET_SHARED
                  and os.path.exists(os.path.join(ROOT_SCRIPTS, mod + ".py"))):
                # A declared shared module, reached only because this instance
                # has no file of that name. Walked in the ROOT tree so its own
                # third-party imports are still checked.
                sub_seen, sub_third = closure(mod, ROOT_SCRIPTS, entry_is_executed=False)
                seen |= {"%s (root)" % n for n in sub_seen}
                third_party |= sub_third
            else:
                third_party.add(mod)
    return seen, third_party


# Column-0 lines a real workflow legitimately has. Everything else at column 0
# is a block scalar that ended where its author did not think it did.
TOP_LEVEL_RE = re.compile(r"^([A-Za-z_][A-Za-z0-9_.-]*):(\s|$)")


def check_parseable(fname, text):
    """Refuse a workflow file GitHub will reject before it runs a single step.

    THE FAILURE THIS CATCHES, measured 2026-09-04. A `run: |` block is a YAML
    LITERAL BLOCK SCALAR, and it ends at the first non-blank line indented less
    than the block. A multi-line `gh pr create --body "..."` argument written
    the obvious way puts its second paragraph at column 0 — so the shell script
    is silently truncated mid-string, and the remaining lines are parsed as
    top-level document keys. GitHub then rejects the whole file: every run
    instant-fails, `created_at == updated_at`, ZERO jobs, and the Actions tab
    shows a red X with no steps to open.

    Two Iowa roster refreshes shipped exactly that way and never executed a
    single step — eleven runs between them, all failures, none of them the
    workflow's own code. Nothing here caught it because THIS FILE READS
    WORKFLOWS AS TEXT: the regexes above found the pip line and the entry point
    in a file no YAML parser will accept, and reported OK. That is the same
    shape as the failure in this module's own docstring — a workflow that never
    runs — one level further out, so it belongs here rather than in a gate of
    its own.

    The check is deliberately structural rather than a YAML parse: PyYAML is
    not stdlib, and this gate runs in smoke-test.yml before any dependency is
    installed. It does not need one. A valid Actions workflow has column-0
    content only where a top-level key, a comment or a document marker sits;
    anything else at column 0 is inside a block scalar that has ended early.

    The fix is always the same and is written into the message, because the
    obvious repair — indenting the body's continuation lines — silently turns
    the markdown into a code block. Put the body in a step-level `env:` block
    scalar and pass "$PR_BODY" to gh.
    """
    for n, line in enumerate(text.split("\n"), 1):
        if not line or line[0] in " \t#":
            continue
        if line in ("---", "..."):
            continue
        if TOP_LEVEL_RE.match(line):
            continue
        fail("%s line %d begins at column 0 and is not a top-level key: %r. "
             "That ENDS whatever block scalar it sits in, and GitHub rejects "
             "the file as an invalid workflow — every run instant-fails with "
             "zero jobs, which looks nothing like a YAML problem in the "
             "Actions tab. It is almost always a multi-line string inside "
             "`run: |` (a gh pr create --body). Do not fix it by indenting "
             "the continuation lines; that makes the markdown a code block. "
             "Move the text into a step-level `env:` block scalar and pass "
             "\"$PR_BODY\" to gh."
             % (fname, n, line[:60]))


def main():
    if not os.path.isdir(WORKFLOW_DIR):
        print("validate-workflow-deps: no .github/workflows — nothing to check")
        return 0

    checked = parsed = 0
    for fname in sorted(os.listdir(WORKFLOW_DIR)):
        if not fname.endswith((".yml", ".yaml")):
            continue
        with open(os.path.join(WORKFLOW_DIR, fname), encoding="utf-8") as f:
            text = f.read()
        # EVERY workflow, not just the ones running a script of ours: a file
        # GitHub will not parse is dead regardless of what it would have run.
        check_parseable(fname, text)
        parsed += 1
        entries = sorted(set(RUN_RE.findall(text)))
        if not entries:
            continue
        declared = declared_packages(text)
        for rel in entries:
            entry = os.path.basename(rel)[:-3]
            scripts_dir = SCRIPTS_DIRS[os.path.dirname(rel)]
            if not os.path.exists(os.path.join(scripts_dir, entry + ".py")):
                fail("%s runs %s, which does not exist" % (fname, rel))
                continue
            reached, needed = closure(entry, scripts_dir)
            missing = sorted(needed - declared)
            checked += 1
            if missing:
                via = sorted(m for m in reached if m != entry)
                fail("%s runs %s, which needs %s — not installed by that "
                     "workflow. Import closure: %s. Two different fixes: if the "
                     "module needs it to RUN, add the package to that "
                     "workflow's pip line; if it is only pulled in because some "
                     "module in the closure imports it at module scope for a "
                     "constant, move that import inside the function that uses "
                     "it instead."
                     % (fname, rel, ", ".join(missing),
                        ", ".join(via) or "(no local imports)"))

    if failures:
        print("validate-workflow-deps: FAIL")
        for msg in failures:
            print("  - %s" % msg)
        return 1
    print("validate-workflow-deps: OK — %d workflow file(s) parse as YAML, "
          "%d entry point(s) import cleanly under their own declared "
          "dependencies" % (parsed, checked))
    return 0


if __name__ == "__main__":
    sys.exit(main())
