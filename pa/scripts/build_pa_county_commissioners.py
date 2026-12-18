#!/usr/bin/env python3
"""
Build pa/data/app/pa-county-commissioners.json: who governs each of
Pennsylvania's 67 counties, written down by hand from each county's own website
and proved against it on every build.

    python3 pa/scripts/build_pa_county_commissioners.py          # read every page, prove every name, write
    python3 pa/scripts/build_pa_county_commissioners.py --check  # offline, writes nothing

WHO GOVERNS A PENNSYLVANIA COUNTY. Sixty counties are governed by a board of
three commissioners. The Pennsylvania Constitution (Article IX, section 4, read
on the General Assembly's site, palegis.us, on 2026-11-28) has all three elected
together by the whole county at the municipal election, which Article VII,
section 3 holds in November of each odd-numbered year, for four-year terms that
begin on the first Monday of January; each voter may vote for no more than two,
and the three with the most votes are elected. The last election was in
November 2023 (Clinton County's page heads its board "2024 - 2028"), the
November 2026 election chose none, and the next is in November 2027, so these
names hold until January 2028 unless a seat falls vacant.

Seven counties have adopted home rule charters, which the same section exempts,
and each is governed by a council (Lehigh's is called a board of commissioners):
  Allegheny    executive + 15 members, 13 from districts and 2 countywide (the
               council's own page says so)
  Delaware     5 members, all elected from the county at large (charter
               section 401, read on ecode360.com, the county's own link), and
               no elected executive
  Erie         executive + 7 members, each from a district (the council's page)
  Lehigh       executive + 9 commissioners, 5 from districts and 4 at large
               (charter section 203(b)(1), the county's own PDF)
  Luzerne      11 members; how each is elected was not read (the county's
               charter is not linked from its site, and its council page does
               not say), so the card does not say
  Northampton  executive + 9 members, some from districts and some at large as
               the council's page labels them; its charter is behind a robots.txt
               disallow, so no count is stated. The council's page also asks for
               applicants to fill a District 3 vacancy (applications close
               2026-12-04) while still listing the member it labels District 3,
               so its members are withheld until the seat is filled (WATCH.md)
  Philadelphia the city and county are one government: the mayor and City
               Council's 17 members, 10 from districts and 7 at large
               (phlcouncil.com, the council's own site, labels each)
No council's districts are drawn yet, so a card where any member is elected from
a district says it cannot tell which district member represents the point. A
member's seat label ships only where the council's page prints one for every
member, and the build proves each label sits beside its member's name.

WHERE THE NAMES COME FROM. Each county's own website. No state office lists
Pennsylvania's commissioners: the County Commissioners Association of
Pennsylvania's directory is an association's publication, used only to find
each county's website and to cross-check, never as a source of a name. The seats
file, pa/data/source/pa-county-commissioner-seats.json, holds each county's page
and the names it prints, and this build re-reads every page and refuses to write
unless every name is on it, with the proof scripts/city_councils.py uses (a
name's words whole and in order in the page's text, both normalised alike).
Franklin County's commissioners page names nobody, so its names are proved on
the county's own release of its proposed 2027 budget. Two counties' servers
send their certificate without the intermediate that signs it; their seats carry
`intermediate`, the key of the pinned certificate in scripts/aia_bundle.py the
build adds to the trusted roots for that page alone.

FOUR PAGES WERE READ BY HAND IN ADAM'S CHROME (Adam, 2026-11-25: one-off reads
of a public page that refuses automated readers). Westmoreland's and Clinton's
sites answer this project's reader with HTTP 403, and Schuylkill's and
Somerset's robots.txt disallow every reader. Each read is kept as a dated
excerpt in pa/data/source/commissioners/, the build proves those names against
the excerpt and does not fetch the page, and the card says the page was read by
hand on that date. Never a weekly source.

ONE COUNTY NAMES NOBODY: Jefferson's website names its commissioners only by
surname, and this app does not complete a name it was not given. Its card says
so; it is on the letters list. Columbia's page gave surnames only on 2026-11-28
and prints each commissioner's full name since (read 2026-12-13).

WHAT IS NOT CARRIED. Contacts, roles and terms: the card names the members and
links the county's page. The county's row officers (sheriff, district attorney
and the rest) are not named; gap pa-county-officials.

A PAGE THAT CANNOT BE READ STOPS THE BUILD, and the file already shipped stays
as it is (Adam, 2026-09-19: a refusal never unpublishes what we have).
shortcut: no per-county carry-forward or --watch mode; add them when this gets
a scheduled re-read (the monthly re-read is a row in pa/WATCH.md).
"""

import argparse
import datetime
import html
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
INSTANCE = os.path.dirname(HERE)
REPO = os.path.dirname(INSTANCE)
sys.path.insert(0, os.path.join(REPO, "scripts"))

import aia_bundle  # noqa: E402
import city_councils as cc  # noqa: E402
import scraper_common as sc  # noqa: E402

LABEL = "build-pa-county-commissioners"
SEATS = os.path.join(INSTANCE, "data", "source", "pa-county-commissioner-seats.json")
SOURCE_DIR = os.path.join(INSTANCE, "data", "source")
COUNTIES = os.path.join(INSTANCE, "data", "app", "state-counties.json")
OUT = os.path.join(INSTANCE, "data", "app", "pa-county-commissioners.json")
HEADERS = dict(sc.UA_HEADERS_ROSTER_BOT)
CHARTER = {"Allegheny", "Delaware", "Erie", "Lehigh", "Luzerne", "Northampton", "Philadelphia"}
MIN_NAMED = 59  # measured 2026-12-13: 59 boards named, 1 county unnamed, 7 charter counties
ALT_RE = re.compile(r"""(?is)\balt\s*=\s*(?:"([^"]*)"|'([^']*)')""")
SEAT_KEYS = {"page", "names", "as", "excerpt", "readBy", "why", "unnamed", "charter", "intermediate"}
CHARTER_KEYS = {"body", "executive", "executiveTitle", "executivePage", "councilPage", "seats",
                "districtSeats", "mixed", "members", "seatOf", "withheld", "intermediate",
                "compositionPage", "note"}
CHARTER_REQUIRED = {"body", "councilPage", "seats"}
# a seat label is proved by sitting this close to its member's name in the
# page's normalised text: before it (Allegheny's and Erie's headings) or after
# it (Philadelphia's "Name | District 1")
LABEL_BEFORE, LABEL_AFTER = 100, 60
# The County card (pa/index.html) and the held county pages (PA_LEDE in
# scripts/build_county_pages.py) say the commissioners were last elected in
# 2023 and the next election is in November 2027. From this date the
# November 2027 winners hold the seats and both sentences are wrong, so the
# build refuses, --check included, until a person re-reads every board,
# rewrites both sentences and moves this date four years on.
CARD_TRUE_UNTIL = "2028-01-01"


class Spec(object):
    label = LABEL
    # host -> pinned intermediate (scripts/aia_bundle.py), filled from the
    # seats file's `intermediate` keys by main(), for cc.get to read with
    intermediates = {}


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
        fail("state-counties.json carries %d counties, not Pennsylvania's 67" % len(out))
    return out


def check_charter(name, ch):
    bad = set(ch) - CHARTER_KEYS
    if bad or not CHARTER_REQUIRED <= set(ch):
        fail("%s is a charter county and its record is not one (unknown %s, missing %s)"
             % (name, sorted(bad), sorted(CHARTER_REQUIRED - set(ch))))
    if bool(ch.get("executive")) != bool(ch.get("executivePage")) or \
            bool(ch.get("executive")) != bool(ch.get("executiveTitle")):
        fail("%s names an executive without a title and page, or the reverse" % name)
    members, ds = ch.get("members") or [], ch.get("districtSeats")
    if ch.get("withheld"):
        if members:
            fail("%s both names its council and withholds it" % name)
    elif len(members) != ch["seats"] or len(set(members)) != len(members):
        fail("%s names %d council members for %d seats" % (name, len(members), ch["seats"]))
    if ds is not None and not 0 <= ds <= ch["seats"]:
        fail("%s has %r district seats of %d" % (name, ds, ch["seats"]))
    if ch.get("mixed") and ds is not None:
        fail("%s states a district count and says it is unknown" % name)
    seat_of = ch.get("seatOf") or {}
    if seat_of and set(seat_of) != set(members):
        fail("%s labels the seats of some members and not others" % name)
    if seat_of and ds is not None:
        districts = sum(1 for s in seat_of.values() if s.lower().startswith("district"))
        if districts != ds:
            fail("%s labels %d district seats and states %d" % (name, districts, ds))


def check_seats(seats, geoids):
    counties = seats.get("counties") or {}
    if set(counties) != set(geoids):
        fail("the seats file's counties differ from state-counties.json: missing %s, extra %s"
             % (sorted(set(geoids) - set(counties)), sorted(set(counties) - set(geoids))))
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", seats.get("read") or ""):
        fail("the seats file carries no read date")
    for name, rec in counties.items():
        bad = set(rec) - SEAT_KEYS
        if bad:
            fail("%s carries keys this build does not know: %s" % (name, sorted(bad)))
        for key in [rec.get("intermediate"), (rec.get("charter") or {}).get("intermediate")]:
            if key and key not in aia_bundle.INTERMEDIATES:
                fail("%s names an intermediate scripts/aia_bundle.py does not pin: %s" % (name, key))
        if name in CHARTER:
            check_charter(name, rec.get("charter") or {})
            continue
        if rec.get("charter"):
            fail("%s is not a charter county" % name)
        if rec.get("unnamed"):
            if rec.get("names"):
                fail("%s both names people and says it names nobody" % name)
            continue
        names = rec.get("names") or []
        if len(names) != 3 or len(set(names)) != 3:
            fail("%s names %d commissioners, not three" % (name, len(names)))
        if not str(rec.get("page") or "").startswith(("https://", "http://")):
            fail("%s carries no page" % name)
        for spelt in (rec.get("as") or {}):
            if spelt not in names:
                fail("%s spells %r on its page and names no such person" % (name, spelt))
        if rec.get("excerpt") and not (rec.get("readBy") in ("hand", "reader")
                                       and rec.get("why")):
            fail("%s is proved against an excerpt and says neither who read it "
                 "(hand or reader) nor why" % name)


def proof_of(rec, name):
    return (rec.get("as") or {}).get(name, name)


def text_of(body):
    raw = body.decode("utf-8", "replace")
    alts = " ".join(html.unescape(a or b) for a, b in ALT_RE.findall(raw))
    return cc.page_text(body) + "\n" + alts


def get_page(url):
    """One page through cc.get, robots.txt read first on every redirect hop
    and a host in Spec.intermediates read with its pinned intermediate added
    to the roots, tried up to three times when the connection drops: York's,
    Fayette's, Clearfield's and Butler's servers each reset one connection on
    2026-11-28 and answered the next. A refusal (an HTTP error status or
    robots.txt) is never retried."""
    for attempt in range(3):
        try:
            return cc.get(Spec, url, HEADERS)
        except urllib.error.HTTPError:
            raise
        except OSError:
            if attempt == 2:
                raise
            time.sleep(cc.PACE_SECONDS * (attempt + 2))


def pin_intermediates(seats):
    """Spec.intermediates from the seats file: each page's host, for the
    counties whose server omits its intermediate."""
    for rec in seats["counties"].values():
        ch = rec.get("charter") or {}
        key = rec.get("intermediate") or ch.get("intermediate")
        for page in (rec.get("page"), ch.get("councilPage"), ch.get("executivePage")):
            if key and page:
                Spec.intermediates[urllib.parse.urlsplit(page).hostname] = key


def read_text(rec):
    """The text a county's names are proved in: its page, or the hand-read excerpt."""
    if rec.get("excerpt"):
        with open(os.path.join(SOURCE_DIR, rec["excerpt"]), encoding="utf-8") as fh:
            return fh.read()
    return text_of(get_page(rec["page"])[1])


def label_beside(name, label, text):
    """True when the seat label sits beside the name in the normalised text."""
    needle, lab = cc.norm(name).strip(), cc.norm(label)
    for m in re.finditer(re.escape(needle), text):
        if lab in text[max(0, m.start() - LABEL_BEFORE):m.end() + LABEL_AFTER]:
            return True
    return False


def prove(seats, offline):
    """Every name on its page; offline, only the hand-read excerpts."""
    missing, unread = [], []
    for county, rec in sorted(seats["counties"].items()):
        if county in CHARTER or rec.get("unnamed"):
            continue
        if offline and not rec.get("excerpt"):
            continue
        try:
            text = cc.norm(read_text(rec))
        except (OSError, SystemExit, RuntimeError, ValueError) as e:
            # a refusal or a dropped connection is reported with the others at
            # the end, and nothing is written
            unread.append("%s (%s)" % (county, str(e).splitlines()[0][:120]))
            continue
        for name in rec["names"]:
            if not cc.on_page(proof_of(rec, name), text):
                missing.append("%s: %s" % (county, name))
        if not offline:
            time.sleep(cc.PACE_SECONDS)
    for county in sorted(CHARTER):
        if offline:
            continue
        ch = seats["counties"][county]["charter"]
        pages = [(ch["councilPage"], ch.get("members") or [])]
        if ch.get("executive"):
            pages.append((ch["executivePage"], [ch["executive"]]))
        for page, names in pages:
            try:
                text = cc.norm(text_of(get_page(page)[1]))
            except (OSError, SystemExit, RuntimeError, ValueError) as e:
                unread.append("%s (%s)" % (county, str(e).splitlines()[0][:120]))
                continue
            missing += ["%s: %s" % (county, n) for n in names if not cc.on_page(n, text)]
            missing += ["%s: %s is not labelled %s" % (county, n, s)
                        for n, s in sorted((ch.get("seatOf") or {}).items())
                        if n in names and not label_beside(n, s, text)]
            time.sleep(cc.PACE_SECONDS)
    if missing or unread:
        fail("%d name(s) are not on the page their county cites: %s. %d page(s) "
             "could not be read: %s" % (len(missing), "; ".join(missing) or "none",
                                        len(unread), "; ".join(unread) or "none"))


def seat_display(label):
    return "At large" if label.lower().replace("-", " ") == "at large" else label


def build(seats, geoids):
    out = {}
    read = seats["read"]
    for county, rec in sorted(seats["counties"].items()):
        entry = {"county": county + " County", "read": read}
        if county in CHARTER:
            ch = rec["charter"]
            seat_of = ch.get("seatOf") or {}
            entry.update(kind="charter", body=ch["body"], councilUrl=ch["councilPage"],
                         seats=ch["seats"], districtSeats=ch.get("districtSeats"),
                         members=[dict({"name": n}, **({"seat": seat_display(seat_of[n])}
                                                       if n in seat_of else {}))
                                  for n in ch.get("members") or []])
            if ch.get("executive"):
                entry.update(executive=ch["executive"], executiveTitle=ch["executiveTitle"],
                             executiveUrl=ch["executivePage"])
            if ch.get("mixed"):
                entry["mixed"] = True
            if ch.get("withheld"):
                entry["withheld"] = ch["withheld"]
            if ch.get("note"):
                entry["note"] = ch["note"]
        elif rec.get("unnamed"):
            entry.update(kind="commissioners", members=[], unnamed=rec["unnamed"])
            if rec.get("page"):
                entry["sourceUrl"] = rec["page"]
        else:
            entry.update(kind="commissioners", members=list(rec["names"]),
                         sourceUrl=rec["page"])
            if rec.get("readBy") == "hand":
                entry["readByHand"] = True
        out[geoids[county]] = entry
    named = sum(1 for e in out.values() if e["kind"] == "commissioners" and e["members"])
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
    if datetime.date.today().isoformat() >= CARD_TRUE_UNTIL:
        fail("the County card and PA_LEDE say the next commissioners' election is in "
             "November 2027, and since %s its winners hold the seats: re-read every "
             "board, rewrite both sentences and move CARD_TRUE_UNTIL" % CARD_TRUE_UNTIL)
    geoids = county_geoids()
    seats = load(SEATS)
    check_seats(seats, geoids)
    pin_intermediates(seats)
    try:
        prove(seats, offline=args.check)
    finally:
        cc.remove_bundles()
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
