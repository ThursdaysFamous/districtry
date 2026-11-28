#!/usr/bin/env python3
"""
Build az/data/app/az-county-supervisors.json: each of Arizona's 15 counties'
board of supervisors, written down by hand from the county's own website and
proved against it on every build.

    python3 az/scripts/build_az_county_supervisors.py          # read every page, prove every name, write
    python3 az/scripts/build_az_county_supervisors.py --check  # offline, writes nothing

WHO GOVERNS AN ARIZONA COUNTY. A board of supervisors, one elected from each
supervisorial district by that district's voters (Arizona Revised Statutes
11-213), five members in a county of 175,000 people or more and three in a
smaller one unless its voters chose five (11-211, read on the Legislature's
site, azleg.gov, 2026-11-28). Every supervisor is elected at the general
election at which the President is elected, takes office on 1 January after
it and serves four years (11-211(A)), so the boards elected in November 2024
serve until 1 January 2029. A vacancy is filled by the other supervisors and
the clerk of the board, who appoint a resident of the district (11-213(B)).
No Arizona county has a charter government.

WHERE THE NAMES COME FROM. Each county's own website. No state office lists
Arizona's supervisors; the County Supervisors Association of Arizona is an
association of the counties, so it is not a source of names. The seats file,
az/data/source/az-county-supervisor-seats.json, holds each county's page
and the names it prints, in district order, and this build re-reads every page
and refuses to write unless every name is on it, with the proof
scripts/city_councils.py uses (a name's words whole and in order in the page's
text, both normalised alike). Pima's home page names the supervisors in the
data its own page script draws them from, which the page text includes.

SEVEN PAGES WERE READ BY HAND IN ADAM'S CHROME (Adam, 2026-11-25: one-off reads
of a public page that refuses automated readers): Apache, Coconino, Graham,
Navajo, Pinal, Santa Cruz and Yuma answer this project's reader with HTTP 403.
Each read is kept as a dated excerpt in az/data/source/supervisors/, the build
proves those names against the excerpt and does not fetch the page, and the
card says the page was read by hand on that date. Never a weekly source.

TWO COUNTIES NAME NOBODY, each card saying why: Greenlee's site presents an
expired certificate (stopped at the browser's warning), and La Paz's old
address, lapazcountyaz.org, now shows a domain parking page. Both are on the
letters list.

WHAT IS NOT CARRIED. Contacts, roles, districts and terms: the card names the
supervisors and links the county's page. No supervisorial district is drawn,
so the card says it cannot tell which supervisor represents the point. The
county's other elected officers are not named (gap az-county-officials).

A PAGE THAT CANNOT BE READ STOPS THE BUILD, and the file already shipped stays
as it is (Adam, 2026-09-19: a refusal never unpublishes what we have).

shortcut: no per-county carry-forward or --watch mode; add them when this gets
a scheduled re-read (the monthly re-read is a row in az/WATCH.md).
"""

import argparse
import json
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
INSTANCE = os.path.dirname(HERE)
REPO = os.path.dirname(INSTANCE)
sys.path.insert(0, os.path.join(REPO, "scripts"))
import city_councils as cc  # noqa: E402
import scraper_common as sc  # noqa: E402

LABEL = "build-az-county-supervisors"
SEATS = os.path.join(INSTANCE, "data", "source", "az-county-supervisor-seats.json")
SOURCE_DIR = os.path.join(INSTANCE, "data", "source")
COUNTIES = os.path.join(INSTANCE, "data", "app", "state-counties.json")
OUT = os.path.join(INSTANCE, "data", "app", "az-county-supervisors.json")
HEADERS = dict(sc.UA_HEADERS_ROSTER_BOT)

MIN_NAMED = 13  # measured 2026-11-28: 13 boards named, Greenlee and La Paz unnamed
KEYS = {"page", "names", "excerpt", "readBy", "why", "unnamed"}


class Spec(object):
    label = LABEL


def fail(msg):
    sys.exit("%s: FAIL — %s" % (LABEL, msg))


def load(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def county_geoids():
    out = {f["properties"]["BASENAME"]: f["properties"]["GEOID"]
           for f in load(COUNTIES)["features"]}
    if len(out) != 15:
        fail("state-counties.json carries %d counties, not Arizona's 15" % len(out))
    return out


def check_seats(seats, geoids):
    counties = seats.get("counties") or {}
    if set(counties) != set(geoids):
        fail("the seats file's counties differ from state-counties.json: missing %s, extra %s"
             % (sorted(set(geoids) - set(counties)), sorted(set(counties) - set(geoids))))
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", seats.get("read") or ""):
        fail("the seats file carries no read date")
    for name, rec in counties.items():
        bad = set(rec) - KEYS
        if bad:
            fail("%s carries keys this build does not know: %s" % (name, sorted(bad)))
        names = rec.get("names") or []
        if rec.get("unnamed"):
            if names:
                fail("%s both names people and says it names nobody" % name)
            continue
        # 11-211: three or five, nothing else
        if len(names) not in (3, 5) or len(set(names)) != len(names):
            fail("%s names %d supervisors; a board has three or five" % (name, len(names)))
        if not str(rec.get("page") or "").startswith("https://"):
            fail("%s carries no page" % name)
        if rec.get("excerpt") and not (rec.get("readBy") == "hand" and rec.get("why")):
            fail("%s is proved against an excerpt and says neither who read it nor why" % name)


_PAGES = {}


def page_text(page=None, excerpt=None, offline=False):
    """The normalised text of a page (fetched once per build) or an excerpt."""
    if excerpt:
        with open(os.path.join(SOURCE_DIR, excerpt), encoding="utf-8") as fh:
            return cc.norm(fh.read())
    if offline:
        return None
    if page not in _PAGES:
        time.sleep(cc.PACE_SECONDS)
        _PAGES[page] = cc.norm(cc.page_text(cc.get(Spec, page, HEADERS)[1]))
    return _PAGES[page]


def prove(seats, offline):
    """Every name on its page; offline, only the hand-read excerpts."""
    missing, unread = [], []
    for county, rec in sorted(seats["counties"].items()):
        if not rec.get("names") or (offline and not rec.get("excerpt")):
            continue
        try:
            text = page_text(rec["page"], rec.get("excerpt"), offline)
        except (OSError, SystemExit, RuntimeError, ValueError) as e:
            unread.append("%s (%s)" % (county, str(e).splitlines()[0][:120]))
            continue
        missing += ["%s: %r" % (county, n) for n in rec["names"] if not cc.on_page(n, text)]
    if missing or unread:
        fail("%d name(s) are not on the page their county cites: %s. "
             "%d page(s) could not be read: %s"
             % (len(missing), "; ".join(missing) or "none", len(unread),
                "; ".join(unread) or "none"))


def build(seats, geoids):
    out = {}
    for county, rec in sorted(seats["counties"].items()):
        entry = {"county": county + " County", "read": seats["read"],
                 "members": list(rec.get("names") or [])}
        if rec.get("page"):
            entry["sourceUrl"] = rec["page"]
        if rec.get("unnamed"):
            entry["unnamed"] = rec["unnamed"]
        if rec.get("readBy") == "hand":
            entry["readByHand"] = True
        out[geoids[county]] = entry
    named = sum(1 for e in out.values() if e["members"])
    if named < MIN_NAMED:
        fail("only %d counties name their supervisors, below the floor of %d"
             % (named, MIN_NAMED))
    return out


def dump(obj):
    return json.dumps(obj, indent=1, ensure_ascii=False, sort_keys=True) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--check", action="store_true",
                    help="offline: the shipped file is what the seats file builds, and "
                         "every hand-read name is in its excerpt")
    ap.add_argument("--watch", action="store_true",
                    help="re-read every page and write nothing; a name gone or a page "
                         "not read prints FAIL (the weekly watch-city-council-pages job)")
    args = ap.parse_args()
    geoids = county_geoids()
    seats = load(SEATS)
    check_seats(seats, geoids)
    prove(seats, offline=args.check)
    if args.watch:
        print("%s --watch: OK — every name is on the page its county cites" % LABEL)
        return
    want = dump(build(seats, geoids))
    if args.check:
        have = open(OUT, encoding="utf-8").read() if os.path.exists(OUT) else ""
        if have != want:
            fail("%s is not what the seats file builds; run this script without --check"
                 % os.path.relpath(OUT, REPO))
        print("%s: OK — 15 counties, every hand-read name in its excerpt" % LABEL)
        return
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(want)
    print("%s: wrote %s" % (LABEL, os.path.relpath(OUT, REPO)))


if __name__ == "__main__":
    main()
