#!/usr/bin/env python3
"""
Build ak/data/app/ak-borough-officials.json: the mayor and assembly of each of
Alaska's 19 organized boroughs, written down by hand from the borough's own
website and proved against it on every build.

    python3 ak/scripts/build_ak_borough_officials.py          # read every page, prove every name, write
    python3 ak/scripts/build_ak_borough_officials.py --check  # offline, writes nothing

WHO GOVERNS AN ALASKA BOROUGH. An elected assembly and an elected mayor; six
of the 19 (Anchorage, Juneau, Sitka, Skagway, Wrangell and Yakutat) are a city
and a borough in one government. The 11 census areas the Census Bureau draws
over the Unorganized Borough have no borough government, so they have no
entry here and the card says so (ak/index.html, AK_COUNTY_NOTES).

WHERE THE NAMES COME FROM. Each borough's own website, and in Bristol Bay its
official results of the October 2026 election. The state's list of borough
officials (maps.commerce.alaska.gov, Govt_Related/Govt_Elected_Officials,
layers 2 and 7) was read on 2026-11-28 and is not used: its newest record is
dated before the October 2026 elections. The Alaska Municipal League is an
association of the municipalities and was used only to find the Denali and
Yakutat website addresses. The seats file, ak/data/source/ak-borough-officials.json,
holds each borough's pages and the names they print, and this build re-reads
every page and refuses to write unless every name is on one of its pages,
with the proof scripts/city_councils.py uses (a name's words whole and in
order in the page's text, both normalised alike). Anchorage's members page
fills itself in from the site's own feed, _includes_/published/catalogue.json,
which the build reads instead.

THE OCTOBER 2026 ELECTIONS. Most boroughs elect in October and some pages had
not caught up by 28 November 2026. A seat is left unnamed, with the reason on
the card, where the borough's own page or results show that its term ended at
the October or November 2026 election and the page has not been brought up to
date since (Aleutians East, Kenai Peninsula and North Slope mayors; Yakutat's
mayor and three members; two seats each in Denali and Lake and Peninsula; five
in North Slope). A page that prints no terms is taken as it stands on the read
date. Kodiak Island's page shows one vacant seat, and the card prints it.

THREE SITES WERE READ BY HAND IN ADAM'S CHROME (Adam, 2026-11-25: one-off reads
of a public page that refuses automated readers): Haines, Skagway and Yakutat
answer this project's reader with HTTP 403. Each read is kept as a dated
excerpt in ak/data/source/boroughs/, the build proves those names against the
excerpt and does not fetch the page, and the card says it was read by hand on
that date. Never a weekly source.

WHAT IS NOT CARRIED. Contacts, roles, seats and terms. No assembly district is
drawn (TIGER carries none), so the card cannot say which member represents
the point in the boroughs that elect by district.

A PAGE THAT CANNOT BE READ STOPS THE BUILD, and the file already shipped stays
as it is (Adam, 2026-09-19: a refusal never unpublishes what we have).

shortcut: no per-borough carry-forward or --watch mode; add them when this gets
a scheduled re-read (the monthly re-read is a row in ak/WATCH.md).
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

LABEL = "build-ak-borough-officials"
SEATS = os.path.join(INSTANCE, "data", "source", "ak-borough-officials.json")
SOURCE_DIR = os.path.join(INSTANCE, "data", "source")
COUNTIES = os.path.join(INSTANCE, "data", "app", "state-counties.json")
OUT = os.path.join(INSTANCE, "data", "app", "ak-borough-officials.json")
HEADERS = dict(sc.UA_HEADERS_ROSTER_BOT)

MIN_MEMBERS = 129  # measured 2026-11-28: 129 of 142 assembly seats named, 1 vacant
MIN_MAYORS = 15    # measured 2026-11-28: 15 of 19 mayors named
KEYS = {"link", "pages", "excerpt", "readBy", "why", "mayor", "mayorNote", "members",
        "seats", "unnamedNote", "vacant", "vacantProof", "fromResults"}


class Spec(object):
    label = LABEL


def fail(msg):
    sys.exit("%s: FAIL — %s" % (LABEL, msg))


def load(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def boroughs():
    """BASENAME -> (GEOID, NAME) for the 19 organized boroughs; census areas are left out."""
    feats = load(COUNTIES)["features"]
    if len(feats) != 30:
        fail("state-counties.json carries %d areas, not Alaska's 30" % len(feats))
    out = {f["properties"]["BASENAME"]: (f["properties"]["GEOID"], f["properties"]["NAME"])
           for f in feats if not f["properties"]["NAME"].endswith("Census Area")}
    if len(out) != 19:
        fail("state-counties.json carries %d organized boroughs, not 19" % len(out))
    return out


def check_seats(seats, known):
    recs = seats.get("boroughs") or {}
    if set(recs) != set(known):
        fail("the seats file's boroughs differ from state-counties.json: missing %s, extra %s"
             % (sorted(set(known) - set(recs)), sorted(set(recs) - set(known))))
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", seats.get("read") or ""):
        fail("the seats file carries no read date")
    for name, rec in recs.items():
        bad = set(rec) - KEYS
        if bad:
            fail("%s carries keys this build does not know: %s" % (name, sorted(bad)))
        members = rec.get("members") or []
        if len(set(members)) != len(members):
            fail("%s names a member twice" % name)
        if not rec.get("mayor") and not rec.get("mayorNote"):
            fail("%s names no mayor and says not why" % name)
        seats_n, vacant = rec.get("seats"), rec.get("vacant") or 0
        if not isinstance(seats_n, int) or len(members) + vacant > seats_n:
            fail("%s names %d members and %d vacant seats on a %r-seat assembly"
                 % (name, len(members), vacant, seats_n))
        if len(members) + vacant < seats_n and not rec.get("unnamedNote"):
            fail("%s leaves %d seat(s) unnamed and says not why"
                 % (name, seats_n - len(members) - vacant))
        if vacant and not rec.get("vacantProof"):
            fail("%s shows a vacant seat with no words of its page to prove it" % name)
        pages = rec.get("pages") or []
        if not pages or not all(str(p).startswith("https://") for p in pages + [rec.get("link")]):
            fail("%s carries no page, or one that is not https" % name)
        if rec.get("excerpt") and not (rec.get("readBy") == "hand" and rec.get("why")):
            fail("%s is proved against an excerpt and says neither who read it nor why" % name)


_PAGES = {}


def page_text(page):
    """The normalised text of a page, fetched once per build."""
    if page not in _PAGES:
        time.sleep(cc.PACE_SECONDS)
        _PAGES[page] = cc.norm(cc.page_text(cc.get(Spec, page, HEADERS)[1]))
    return _PAGES[page]


def prove(seats, offline):
    """Every name on one of its borough's pages; offline, only the hand-read excerpts."""
    missing, unread = [], []
    for name, rec in sorted(seats["boroughs"].items()):
        if offline and not rec.get("excerpt"):
            continue
        try:
            if rec.get("excerpt"):
                with open(os.path.join(SOURCE_DIR, rec["excerpt"]), encoding="utf-8") as fh:
                    text = cc.norm(fh.read())
            else:
                text = " ".join(page_text(p) for p in rec["pages"])
        except (OSError, SystemExit, RuntimeError, ValueError) as e:
            unread.append("%s (%s)" % (name, str(e).splitlines()[0][:120]))
            continue
        want = ([rec["mayor"]] if rec.get("mayor") else []) + rec["members"]
        if rec.get("vacantProof"):
            want.append(rec["vacantProof"])
        missing += ["%s: %r" % (name, n) for n in want if not cc.on_page(n, text)]
    if missing or unread:
        fail("%d name(s) are not on the pages their borough cites: %s. "
             "%d borough(s) could not be read: %s"
             % (len(missing), "; ".join(missing) or "none", len(unread),
                "; ".join(unread) or "none"))


def build(seats, known):
    out = {}
    for name, rec in sorted(seats["boroughs"].items()):
        geoid, full = known[name]
        entry = {"borough": full, "read": seats["read"], "sourceUrl": rec["link"],
                 "members": list(rec["members"]), "seats": rec["seats"]}
        for key in ("mayor", "mayorNote", "unnamedNote", "vacant", "fromResults"):
            if rec.get(key):
                entry[key] = rec[key]
        if rec.get("readBy") == "hand":
            entry["readByHand"] = True
        out[geoid] = entry
    members = sum(len(e["members"]) for e in out.values())
    mayors = sum(1 for e in out.values() if e.get("mayor"))
    if members < MIN_MEMBERS or mayors < MIN_MAYORS:
        fail("%d members and %d mayors named, below the floors of %d and %d"
             % (members, mayors, MIN_MEMBERS, MIN_MAYORS))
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
    known = boroughs()
    seats = load(SEATS)
    check_seats(seats, known)
    prove(seats, offline=args.check)
    if args.watch:
        print("%s --watch: OK — every name is on the page its borough cites" % LABEL)
        return
    want = dump(build(seats, known))
    if args.check:
        have = open(OUT, encoding="utf-8").read() if os.path.exists(OUT) else ""
        if have != want:
            fail("%s is not what the seats file builds; run this script without --check"
                 % os.path.relpath(OUT, REPO))
        print("%s: OK — 19 boroughs, every hand-read name in its excerpt" % LABEL)
        return
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(want)
    print("%s: wrote %s" % (LABEL, os.path.relpath(OUT, REPO)))


if __name__ == "__main__":
    main()
