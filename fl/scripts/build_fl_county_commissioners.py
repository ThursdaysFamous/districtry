#!/usr/bin/env python3
"""
Build fl/data/app/fl-county-commissioners.json: who governs each of Florida's
67 counties, written down by hand from each county's own website and proved
against it on every build.

    python3 fl/scripts/build_fl_county_commissioners.py          # read every page, prove every name, write
    python3 fl/scripts/build_fl_county_commissioners.py --check  # offline, writes nothing

WHO GOVERNS A FLORIDA COUNTY. Unless a county charter sets another form, a
board of five or seven commissioners serving staggered four-year terms, one
living in each district (Florida Constitution, Article VIII, section 1(e),
read on the Legislature's site, flsenate.gov, 2026-11-28). Florida Statutes
section 100.041(2)(a) (read the same day) elects the commissioners for
odd-numbered districts in years that are multiples of 4 and those for
even-numbered districts in the other even years, each for a term beginning on
the second Tuesday after the general election: 17 November 2026 this year. A
charter county may set a later date by ordinance and referendum
(100.041(2)(b)). Section 124.011 lets a county's voters choose election by a
district's own voters instead of the whole county, with five district seats
or five district seats and two at large.

Three charter counties have a form of their own, and each card says so with a
sentence proved on the county's own page (`proofs`):
  Miami-Dade  13 commissioners from districts and an elected mayor
  Volusia     a seven-member County Council: the county chair and one member
              countywide, five from districts
  Duval       consolidated with the City of Jacksonville: the mayor and the 19
              members of the City Council, 14 from districts and 5 at large
Orange County's mayor and its commissioners for districts 2, 4 and 6 were on
the November 2026 ballot, and the county's own news page shows its newly
elected commissioners taking office on 3 December in 2024, so its board is
WITHHELD until its page is read after this year's new members take office
(fl/WATCH.md). Volusia's council members elected in November take office in
January (the 2025 swearing-in was reported on 9 January 2025); its card names
the members serving now, and fl/WATCH.md re-reads it in January.

WHERE THE NAMES COME FROM. Each county's own website, except Brevard and
Seminole, whose own servers refuse this project's reader (a 403 and a
robots.txt disallow), and whose names come from the county Supervisor of
Elections' list of officials (`publisher: elections`); the card says so. The
Florida Association of Counties' directory is an association's publication,
used only to find each county's website, never as a source of a name. The
seats file, fl/data/source/fl-county-commissioner-seats.json, holds each
county's page and the names it prints, and this build re-reads every page and
refuses to write unless every name is on it, with the proof
scripts/city_councils.py uses (a name's words whole and in order in the page's
text, both normalised alike). A page that lists a name surname first
("Brown, Michael", Gadsden's directory) proves the name in that order too.

A PAGE THAT NAMES FEWER COMMISSIONERS THAN THE BOARD HAS SEATS (DeSoto,
Holmes, Madison, Walton and Citrus) ships the names it does print, and the
card carries the seats file's `missing` sentence saying which seat its page
leaves out. Nothing is filled in from anywhere else.

TEN PAGES WERE READ BY HAND IN ADAM'S CHROME (Adam, 2026-11-25: one-off reads
of a public page that refuses automated readers): Clay, Gadsden, Lake, Lee,
Marion, Miami-Dade (commission and mayor), Okeechobee, Sarasota and St. Lucie
answer this project's reader with HTTP 403, and Glades's robots.txt disallows
it. Each read is kept as a dated excerpt in fl/data/source/commissioners/, the
build proves those names against the excerpt and does not fetch the page, and
the card says the page was read by hand on that date. Never a weekly source.

FOUR COUNTIES NAME NOBODY, each card saying why: Baker's page asks every
visitor to tick a "verify you are human" box (stopped there); Dixie's site
presents a certificate for another address (stopped at the browser's warning);
Broward's commission page lists nine districts without names, and the district
links did not open a page; Union's home and contact pages print no
commissioner's name. All four are on the letters list.

WHAT IS NOT CARRIED. Contacts, roles, seats and terms: the card names the
members and links the county's page. No commission district is drawn, so the
card says it cannot tell which commissioner represents the point. The county's
other elected officers are not named (gap fl-county-officials).

A PAGE THAT CANNOT BE READ STOPS THE BUILD, and the file already shipped stays
as it is (Adam, 2026-09-19: a refusal never unpublishes what we have).

shortcut: no per-county carry-forward or --watch mode; add them when this gets
a scheduled re-read (the monthly re-read is a row in fl/WATCH.md).
"""

import argparse
import html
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

LABEL = "build-fl-county-commissioners"
SEATS = os.path.join(INSTANCE, "data", "source", "fl-county-commissioner-seats.json")
SOURCE_DIR = os.path.join(INSTANCE, "data", "source")
COUNTIES = os.path.join(INSTANCE, "data", "app", "state-counties.json")
OUT = os.path.join(INSTANCE, "data", "app", "fl-county-commissioners.json")
HEADERS = dict(sc.UA_HEADERS_ROSTER_BOT)

MIN_NAMED = 62  # measured 2026-11-28: 62 boards named, Orange withheld, 4 unnamed
MAX_SEATS = 19  # Duval's City Council; every other board has 5, 7, 9 or 13
ALT_RE = re.compile(r"""(?is)\balt\s*=\s*(?:"([^"]*)"|'([^']*)')""")
KEYS = {"page", "names", "as", "missing", "excerpt", "readBy", "why", "publisher",
        "unnamed", "withheld", "body", "executive", "executiveTitle", "executivePage",
        "executiveExcerpt", "how", "note", "proofs"}
DEFAULT_BODY = "Board of County Commissioners"


class Spec(object):
    label = LABEL


def fail(msg):
    sys.exit("%s: FAIL — %s" % (LABEL, msg))


def load(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def county_geoids():
    out = {}
    for f in load(COUNTIES)["features"]:
        p = f["properties"]
        out[p["BASENAME"]] = p["GEOID"]
    if len(out) != 67:
        fail("state-counties.json carries %d counties, not Florida's 67" % len(out))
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
        if rec.get("unnamed") or rec.get("withheld"):
            if names or rec.get("executive"):
                fail("%s both names people and says it names nobody" % name)
            if rec.get("unnamed") and rec.get("withheld"):
                fail("%s is both unnamed and withheld" % name)
            continue
        if not 4 <= len(names) <= MAX_SEATS or len(set(names)) != len(names):
            fail("%s names %d commissioners" % (name, len(names)))
        if len(names) not in (5, 6, 7, 9, 13, 19) and not rec.get("missing"):
            fail("%s names %d commissioners and says no seat is missing" % (name, len(names)))
        if not str(rec.get("page") or "").startswith(("https://", "http://")):
            fail("%s carries no page" % name)
        for spelt in (rec.get("as") or {}):
            if spelt not in names:
                fail("%s spells %r on its page and names no such person" % (name, spelt))
        if rec.get("excerpt") and not (rec.get("readBy") == "hand" and rec.get("why")):
            fail("%s is proved against an excerpt and says neither who read it nor why" % name)
        if rec.get("publisher") not in (None, "elections"):
            fail("%s names publisher %r" % (name, rec.get("publisher")))
        if rec.get("publisher") and not rec.get("why"):
            fail("%s's names come from another office and it does not say why" % name)
        exe = [bool(rec.get(k)) for k in ("executive", "executiveTitle", "executivePage")]
        if any(exe) and not all(exe):
            fail("%s names an executive without a title and page, or the reverse" % name)
        if (rec.get("how") or rec.get("body") or rec.get("executive")) and not rec.get("proofs"):
            fail("%s describes a government of its own and proves no sentence of it" % name)


def text_of(body):
    raw = body.decode("utf-8", "replace")
    alts = " ".join(html.unescape(a or b) for a, b in ALT_RE.findall(raw))
    return cc.page_text(body) + "\n" + alts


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
        _PAGES[page] = cc.norm(text_of(cc.get(Spec, page, HEADERS)[1]))
    return _PAGES[page]


def name_on(name, text):
    """A name's words in order, or surname first ("Brown, Michael")."""
    if cc.on_page(name, text):
        return True
    given, _, surname = name.rpartition(" ")
    return bool(given) and cc.on_page("%s, %s" % (surname, given), text)


def prove(seats, offline):
    """Every name and quote on its page; offline, only the hand-read excerpts."""
    missing, unread = [], []

    def check(county, items, page=None, excerpt=None):
        if offline and not excerpt:
            return
        try:
            text = page_text(page, excerpt, offline)
        except (OSError, SystemExit, RuntimeError, ValueError) as e:
            unread.append("%s (%s)" % (county, str(e).splitlines()[0][:120]))
            return
        for kind, value in items:
            ok = name_on(value, text) if kind == "name" else cc.on_page(value, text)
            if not ok:
                missing.append("%s: %s %r" % (county, kind, value))

    for county, rec in sorted(seats["counties"].items()):
        alias = rec.get("as") or {}
        if rec.get("names"):
            check(county, [("name", alias.get(n, n)) for n in rec["names"]],
                  rec["page"], rec.get("excerpt"))
        if rec.get("executive"):
            check(county, [("name", rec["executive"])], rec["executivePage"],
                  rec.get("executiveExcerpt"))
        for p in rec.get("proofs") or []:
            check(county, [("quote", p["quote"])], p.get("page"), p.get("excerpt"))
    if missing or unread:
        fail("%d name(s) or sentence(s) are not on the page their county cites: %s. "
             "%d page(s) could not be read: %s"
             % (len(missing), "; ".join(missing) or "none", len(unread),
                "; ".join(unread) or "none"))


def build(seats, geoids):
    out = {}
    for county, rec in sorted(seats["counties"].items()):
        entry = {"county": county + " County", "read": seats["read"],
                 "body": rec.get("body") or DEFAULT_BODY, "members": list(rec.get("names") or [])}
        if rec.get("page"):
            entry["sourceUrl"] = rec["page"]
        for key in ("unnamed", "withheld", "missing", "how", "note", "publisher"):
            if rec.get(key):
                entry[key] = rec[key]
        if rec.get("executive"):
            entry.update(executive=rec["executive"], executiveTitle=rec["executiveTitle"],
                         executiveUrl=rec["executivePage"])
        if rec.get("readBy") == "hand":
            entry["readByHand"] = True
        out[geoids[county]] = entry
    named = sum(1 for e in out.values() if e["members"])
    if named < MIN_NAMED:
        fail("only %d counties name their commissioners, below the floor of %d"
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
        print("%s: OK — 67 counties, every hand-read name in its excerpt" % LABEL)
        return
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(want)
    print("%s: wrote %s" % (LABEL, os.path.relpath(OUT, REPO)))


if __name__ == "__main__":
    main()
