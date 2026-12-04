#!/usr/bin/env python3
"""Build fleet-officeholders.json: every named officeholder the apps can find by name.

WHAT IT IS FOR. Adam, 2026-12-03 (thread "Search officeholders by name"): a
reader who types "Delia Ramirez" or "Ramirez" into any state's search box is
taken to that person's district, and "Pritzker" to the whole of Illinois. A
name is matched on the full name, the last name or the first name, with
the people of the state being looked at listed first.
The search works across apps: typed in Wisconsin's app, an Illinois name is
listed as a row that opens Illinois's app with the name as #q=, where it
resolves locally.

ONE FILE FOR THE FLEET, AT THE ROOT, like fleet-zips.json: a name carries no
state, so every app reads the same list. Each app resolves its own people to a
point and an extent through its own district list (the worksheet's
district_search key, data/app/district-search.json), and lists everyone else
as a row for their own app.

WHO IS IN IT. The rosters the cards already show, read as the cards read them:
  * statewide officials and the two U.S. senators (data/app/statewide-officials.json),
    which frame the whole state rather than a district;
  * each state's U.S. House members and both chambers of its legislature, from
    build_legislator_pages.INSTANCES, which already names every chamber, its
    layer and its roster;
  * Illinois's local seats in LOCAL below, and its county boards, one roster
    file per county.
A seat the roster shows vacant has no name and is left out.

A PERSON IS WRITTEN ONLY WHEN THE APP CAN TAKE A READER THERE: their district
must be in their app's district list (same layer, same id, and for a county
board the same county). Everything else is counted and printed as "waiting for
a district list", and becomes searchable on the first deploy after that list
lands, with nothing to change here. Statewide officials need no list.

BUILT AT DEPLOY, NOT COMMITTED (the build_downloads.py pattern). The rosters
change weekly through about two hundred bot pull requests; a committed copy
would have to be regenerated and staged by every one of them, and two open at
once would conflict on it. Built from the tree being published, it always
matches the rosters and district lists published beside it.

--check is the CI gate. It builds the list in memory and fails when:
  * a roster cannot be read (a shape this reader does not know);
  * a layer IS in an app's district list but a roster seat is not, which is a
    person a reader would search for and not find (ACCEPTED_UNJOINED records a
    measured exception with its reason, and fails when it stops describing the
    tree);
  * an app has no statewide officials, U.S. House members or legislators at all;
  * the list is smaller than FLOOR.

Usage:
  python3 scripts/build_officeholder_search.py --tree _site   # the deploy (and the smoke test, --tree .)
  python3 scripts/build_officeholder_search.py --check        # CI gate
  python3 scripts/build_officeholder_search.py --selftest     # fixtures, no repo files
"""

import argparse
import collections
import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from build_legislator_pages import INSTANCES  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = "fleet-officeholders.json"

# Measured 2026-12-03: 7,761 legislators and U.S. House members in the fifty
# apps' rosters, about 330 named statewide officials and senators, and about
# 1,000 Illinois local seats. A list far under that is a reader failing, not a
# legislature shrinking.
FLOOR = 8000

# Illinois's local seats whose roster key is the district id the district list
# carries. The join is stated, as build_officeholder_tables.py states its own:
# nothing in a roster says which layer it belongs to.
#   (app, layer, roster path, office name, seat word, members key, label field)
# `members` names the list a seat's people sit in when a seat is not one
# record; `label` names a record field holding the name readers use for the
# seat when the id is internal (the school board's 1a..10b; the row numbers
# 1..20 are the shapefile's, shown nowhere).
LOCAL = [
    ("il", "ward", "il/data/source/ward-members.json", "Chicago City Council", "Ward", None, None),
    ("il", "school-board", "il/data/app/school-board-members.json", "Chicago Board of Education",
     "District", None, "subDistrict"),
    ("il", "police-district", "il/data/app/ccpsa-district-councils.json",
     "Chicago Police District Council", "District", None, None),
    ("il", "ccbr", "il/data/app/ccbr-roster.json", "Cook County Board of Review", "District", None, None),
    ("il", "il-supreme-court", "il/data/app/il-court-justices.json", "Illinois Supreme Court",
     "District", "supreme", None),
]

# Illinois county boards: one roster per county, keyed by the district id the
# app's map prints (scripts/build_district_search.py reads the same ids through
# the app). Counties whose board is not a roster file (Cook, read live) are
# not here until it is.
COUNTY_BOARD_GLOBS = ("il/data/app/*-county-board-members.json", "il/data/app/lake-county-board-roles.json")

# (app, layer, id[, where]) -> why that seat is not in the district list.
ACCEPTED_UNJOINED = {}

# Seats drawn OVER other districts and so without a boundary of their own:
# New Hampshire's floterial House districts ("Belknap 8"), 39 of them on
# 2026-12-03, each named as `floterial` on the base districts beneath it in
# the boundary file. They wait, counted, until a pick can frame the districts
# beneath; read from the file, so the set cannot go stale.
FLOTERIALS = {("nh", "nh-house"): "nh/data/app/nh-house-districts.json"}

VACANT_NAMES = {"vacant", "vacancy", "not listed", "tbd", "none"}

# Roster keys that are not a district: the board's own office ("board") and a
# chair elected by the whole county ("chair", Kane, DuPage, McHenry, LaSalle,
# Tazewell), which no district list holds; and a file-level source link.
NON_SEAT_KEYS = {"board", "chair", "sourceUrl"}


class ReadError(Exception):
    pass


def load(path):
    with open(os.path.join(ROOT, path), encoding="utf-8") as f:
        return json.load(f)


def worksheet_path(tag):
    return "metro-worksheet.json" if tag == "il" else "%s/metro-worksheet.json" % tag


def live_tags():
    return [m["tag"] for m in load("metros.json")["metros"]]


def seat_people(rec, members_key=None):
    """The named people a roster seat holds: one record, or a list of them
    under `members` (or the stated key), or a bare list."""
    if members_key:
        rec = (rec or {}).get(members_key) if isinstance(rec, dict) else None
    if isinstance(rec, list):
        people = rec
    elif isinstance(rec, dict) and "name" in rec:
        people = [rec]
    elif isinstance(rec, dict) and isinstance(rec.get("members"), list):
        people = rec["members"]
    elif isinstance(rec, dict):
        # a seat the source shows vacant or names nobody for, or one whose
        # roster carries only contacts while the name is read live with the
        # map (Winnebago's): nobody this list can name
        people = []
    else:
        raise ReadError("a seat shaped %s" % (sorted(rec) if isinstance(rec, dict) else type(rec).__name__))
    out = []
    for p in people:
        if not isinstance(p, dict):
            raise ReadError("a member that is not a record: %r" % (p,))
        name = p.get("name")
        if p.get("vacant") or not isinstance(name, str) or not name.strip():
            continue
        if name.strip().lower() in VACANT_NAMES:
            continue
        out.append(" ".join(name.split()))
    return out


def district_label(seat_word, key, rec, label_field):
    """The seat as the person list prints it, when the app cannot say it from
    the id alone: "District 1a" for an internal id, "10th Bristol District"
    for a district a roster titles. None when seat word + id says it."""
    if label_field and isinstance(rec, dict) and rec.get(label_field):
        return "%s %s" % (seat_word, rec[label_field])
    if isinstance(rec, dict) and rec.get("title"):
        return "%s District" % rec["title"]
    if key == "0":
        return "At large"
    return None


def roster_seats(path, seat_word="District", members_key=None, label_field=None):
    data = load(path)
    if not isinstance(data, dict) or not data:
        raise ReadError("%s is not a non-empty object" % path)
    for key in data:
        if key.startswith("_") or key.startswith("$") or key in NON_SEAT_KEYS:
            continue
        rec = data[key]
        try:
            names = seat_people(rec, members_key)
        except ReadError as e:
            raise ReadError("%s seat %s: %s" % (path, key, e))
        yield key, names, district_label(seat_word, key, rec, label_field)


def county_rosters():
    """(county roster path, its slug) for every Illinois county board roster file."""
    out = []
    for pattern in COUNTY_BOARD_GLOBS:
        for path in sorted(glob.glob(os.path.join(ROOT, pattern))):
            base = os.path.basename(path)
            slug = re.sub(r"-county-board-(members|roles)\.json$", "", base)
            out.append((os.path.relpath(path, ROOT), slug))
    return out


def squash(text):
    return re.sub(r"[^a-z]", "", text.lower())


def collect(tags):
    """[(office dict, district id, label or None, name)] in office rank order:
    statewide officers, U.S. senators, U.S. House, the legislature's chambers
    upper first, then local seats."""
    rows = []
    for tag in tags:
        sw = "%s/data/app/statewide-officials.json" % tag
        if os.path.exists(os.path.join(ROOT, sw)):
            data = load(sw)
            for o in data.get("officers") or []:
                if o.get("name") and not o.get("unnamed"):
                    rows.append((dict(app=tag, layer="", office=str(o["office"]), kind=0), "", None,
                                 " ".join(str(o["name"]).split())))
            for s in data.get("usSenate") or []:
                if s.get("name"):
                    rows.append((dict(app=tag, layer="", office="U.S. Senator", kind=0), "", None,
                                 " ".join(str(s["name"]).split())))
        inst = INSTANCES.get(tag)
        if inst:
            cong = inst["congress"]
            sources = [(cong["layer"], cong["roster"], "U.S. House", 1)]
            for ch in (inst.get("legislature") or {}).get("chambers", []):
                sources.append((ch["layer"], ch["roster"], ch["name"], 2))
            for layer, roster, office, kind in sources:
                for key, names, label in roster_seats("%s/data/app/%s" % (tag, roster)):
                    for name in names:
                        rows.append((dict(app=tag, layer=layer, office=office, kind=kind), key, label, name))
        for app, layer, path, office, seat, members, label_field in LOCAL:
            if app != tag:
                continue
            for key, names, label in roster_seats(path, seat, members, label_field):
                for name in names:
                    rows.append((dict(app=app, layer=layer, office=office, seat=seat, kind=3), key, label, name))
        if tag == "il":
            for path, slug in county_rosters():
                for key, names, label in roster_seats(path):
                    for name in names:
                        rows.append((dict(app="il", layer="county-board", where_slug=slug, kind=3), key, label, name))
    return rows


def district_lists(tags):
    """tag -> {(layer, id, where squashed or ""): district name} from each app's district list."""
    out = {}
    for tag in tags:
        ws = load(worksheet_path(tag))
        spec = ws.get("district_search")
        if not spec:
            continue
        index = load("%s/data/app/%s" % (tag, spec["file"]))
        layers = index.get("layers") or {}
        seen = {}
        for f in index.get("features") or []:
            p = f.get("properties") or {}
            where = squash(p.get("where") or "") if (layers.get(p.get("layer")) or {}).get("where_per_district") else ""
            seen[(p.get("layer"), str(p.get("id")), where)] = p.get("where") or ""
        out[tag] = {"layers": set(layers), "districts": seen}
    return out


def floterial_seats():
    out = {}
    for ref, path in FLOTERIALS.items():
        seats = {str((f.get("properties") or {}).get("floterial"))
                 for f in load(path).get("features") or [] if (f.get("properties") or {}).get("floterial")}
        if not seats:
            raise ReadError("%s names no floterial district; FLOTERIALS no longer describes it" % path)
        out[ref] = seats
    return out


def build(tags):
    """(document, report). The report counts who is written and who waits."""
    lists = district_lists(tags)
    floterials = floterial_seats()
    offices, office_ix, people, seen = [], {}, [], set()
    report = collections.OrderedDict(written=0, waiting=collections.Counter(), unjoined=[],
                                     per_app=collections.Counter())
    for office, key, label, name in collect(tags):
        tag, layer = office["app"], office["layer"]
        where = ""
        if layer:
            lst = lists.get(tag)
            if not lst or layer not in lst["layers"]:
                report["waiting"][(tag, layer)] += 1
                continue
            if office.get("where_slug"):
                match = [k for k in lst["districts"] if k[0] == layer and k[2] == squash(office["where_slug"])]
                if not match:
                    report["waiting"][(tag, layer + ":" + office["where_slug"])] += 1
                    continue
                where = lst["districts"][match[0]]
            if key in floterials.get((tag, layer), ()):
                report["waiting"][(tag, layer + ":floterial")] += 1
                continue
            jkey = (layer, key, squash(where))
            if jkey not in lst["districts"]:
                ref = (tag, layer, key) + ((where,) if where else ())
                if ref not in ACCEPTED_UNJOINED:
                    report["unjoined"].append(ref + (name,))
                continue
        if office.get("where_slug"):
            office = dict(app=tag, layer=layer, office="%s County Board" % where, where=where, kind=3)
        okey = json.dumps(office, sort_keys=True)
        if okey not in office_ix:
            office_ix[okey] = len(offices)
            offices.append(office)
        row = [name, office_ix[okey], key]
        if label:
            row.append(label)
        rkey = json.dumps(row)
        if rkey in seen:
            continue
        seen.add(rkey)
        people.append(row)
        report["written"] += 1
        report["per_app"][tag] += 1
    # statewide offices first, then the U.S. House, the legislatures and local
    # seats, so an office's index is its rank in the search's list
    order = sorted(range(len(offices)), key=lambda i: (offices[i]["kind"], tags.index(offices[i]["app"]), i))
    remap = {old: new for new, old in enumerate(order)}
    offices = [{k: v for k, v in offices[i].items() if k != "kind"} for i in order]
    for row in people:
        row[1] = remap[row[1]]
    people.sort(key=lambda r: (r[1], r[0]))
    doc = collections.OrderedDict()
    doc["_about"] = ("Built by scripts/build_officeholder_search.py at deploy time from the rosters "
                     "the cards show. Each person is [name, office, district id, district name when "
                     "the id does not say it]; office is an index into offices, which run statewide, U.S. House, "
                     "legislature, local, so an index is also a rank. Never committed.")
    doc["offices"] = offices
    doc["people"] = people
    return doc, report


def stale_accepted(report_unjoined_all):
    return [k for k in ACCEPTED_UNJOINED if k not in report_unjoined_all]


def check(tags):
    doc, report = build(tags)
    errors = []
    for ref in report["unjoined"]:
        errors.append("%s: %s seat %s%s (%s) is not in the app's district list, so a reader "
                      "searching that name would find nothing" % (
                          ref[0], ref[1], ref[2], " in " + ref[3] if len(ref) == 5 else "", ref[-1]))
    statewide = {o["app"] for o in doc["offices"] if not o["layer"]}
    for tag in tags:
        has_roster = tag in INSTANCES
        if not has_roster:
            errors.append("%s: no U.S. House or legislature roster is known for this app" % tag)
    if len(doc["people"]) + sum(report["waiting"].values()) < FLOOR:
        errors.append("only %d people read, under the floor of %d" % (
            len(doc["people"]) + sum(report["waiting"].values()), FLOOR))
    waiting = collections.Counter()
    for (tag, layer), n in report["waiting"].items():
        waiting[tag] += n
    print("build-officeholder-search --check: %d people searchable across %d apps; %d wait for a "
          "district list (%d apps); statewide officials in %d apps" % (
              report["written"], len(report["per_app"]), sum(waiting.values()), len(waiting),
              len(statewide)))
    for tag in sorted(report["per_app"]):
        print("  %s: %d searchable" % (tag, report["per_app"][tag]))
    if errors:
        for e in errors[:40]:
            print("build-officeholder-search: FAIL — %s" % e, file=sys.stderr)
        if len(errors) > 40:
            print("build-officeholder-search: … and %d more" % (len(errors) - 40), file=sys.stderr)
        return 1
    return 0


def write(tree, tags):
    doc, report = build(tags)
    path = os.path.join(tree, OUT)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, separators=(",", ":"))
        f.write("\n")
    for ref in report["unjoined"]:
        print("build-officeholder-search: warning — %s %s seat %s not in the district list" % ref[:3])
    print("build-officeholder-search: wrote %s, %d people (%d bytes); %d wait for a district list" % (
        path, len(doc["people"]), os.path.getsize(path), sum(report["waiting"].values())))
    return 0


def selftest():
    assert seat_people({"name": "  Delia C.  Ramirez "}) == ["Delia C. Ramirez"]
    assert seat_people({"members": [{"name": "A B"}, {"name": "Vacant"}, {"vacant": True}]}) == ["A B"]
    assert seat_people({"vacant": True, "vacantWhy": "x", "asOf": "y"}) == []
    assert seat_people({"asOf": "2026-11-01"}) == []
    assert seat_people({"appellate": {}, "supreme": [{"name": "Mary K. O'Brien"}]}, "supreme") == ["Mary K. O'Brien"]
    assert seat_people([{"name": "X Y"}]) == ["X Y"]
    assert seat_people({"email": "a@b.gov", "phone": "1"}) == []
    try:
        seat_people("Someone")
        raise AssertionError("an unknown seat shape must fail")
    except ReadError:
        pass
    assert district_label("District", "7", {"name": "x"}, None) is None
    assert district_label("District", "0", {"name": "x"}, None) == "At large"
    assert district_label("District", "2", {"subDistrict": "1b"}, "subDistrict") == "District 1b"
    assert district_label("District", "10th Bristol", {"title": "10th Bristol"}, None) == "10th Bristol District"
    assert squash("St. Clair") == squash("st-clair") == "stclair"
    print("build-officeholder-search --selftest: OK")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--tree", help="write fleet-officeholders.json into this directory")
    g.add_argument("--check", action="store_true")
    g.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        return selftest()
    tags = live_tags()
    try:
        return check(tags) if args.check else write(args.tree, tags)
    except ReadError as e:
        print("build-officeholder-search: FAIL — %s" % e, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
