#!/usr/bin/env python3
"""
Build nm/data/app/nm-county-commissioners.json: every New Mexico county's
board of county commissioners (Los Alamos's county council), each member the
winner of that seat's most recent general election, from the Secretary of
State's own records.

    python3 nm/scripts/build_nm_county_commissioners.py          # fetch, check, write
    python3 nm/scripts/build_nm_county_commissioners.py --check  # offline
    python3 nm/scripts/build_nm_county_commissioners.py --appointees  # re-read only APPOINTED's pages

WHERE THE NAMES COME FROM. The Secretary of State's Election Statistics Data
Hub (electionstats.sos.nm.gov, robots.txt read 2026-11-30: no rule matches)
exports any search as CSV through the same address its own Download button
uses (/api/download_search.csv); the search here is the office County
Commissioner (office id 36) in one year. Each row is one candidate's votes in
one vote channel of one division, so a winner is found by adding the
candidate's county-level rows and taking the top N for the contest's seats.
The hub's own is_winner column marks who led each CHANNEL, not who won, and
is not read. A few small channel counts are printed as "*" to protect voter
privacy; they count as zero, and a contest whose margin is under
MASKED_MARGIN votes with any such cell stops the build.

The 2022 general's winners read this way were compared on 2026-11-30 with the
Secretary of State's results file for that election (electionresults.sos.nm.gov,
eid 2838): the same 72 people. The 2024 general's results file (eid 2882)
carries only its ballot questions and retention races, so the hub is the
source for both years.

WHY 2022 AND 2024. The constitution gives every elected county official a
four-year term (Article X, Section 2) beginning on the first day of January
after the election (Article XX, Section 3; both read 2026-11-30 in the
Secretary of State's 2025 printing). So on 2026-11-30 the boards are the 2022
winners, whose terms end on 31 December 2026, and the 2024 winners. A seat on
both ballots (Curry District 2, Lincoln District 4) takes its 2024 winner.

THE 2026 RESULTS ARE A WITNESS, NOT A SOURCE. The official results of the
3 November 2026 general (eid 2917) say which seats change hands on
1 January 2027; every 2022 winner's seat and every district seat on that
ballot is marked `changes` and the card says its new commissioner takes office
then. The same results, with the 2024 ones, give each board's size: a district
counted once, at-large seats counted by how many each election filled. A board
whose 2022 and 2024 winners outnumber its seats (Union, three at-large seats
filled in 2022 and one in 2024 for a board of three) names them all, and its
record's `note` says one of the 2022 winners no longer holds a seat, since the
results do not say which.

LOS ALAMOS's 2024 contest is published in the hub as one seat
(contest 15036); its primary results file (eid 2878) says vote for 3, and
3 + the 4 seats of 2022 is the council's seven, so it is read as three seats
(SEATS_OVERRIDE).

THE TERMS. The hub, its About page and the results site state no licence and
no terms of use (read 2026-11-30); the About page says the database exists to
give the general public "an easy way" to explore the state's electoral
history. Names and party only are read; the hub's candidate ids are not kept.

TWO SEATS ARE HELD BY APPOINTEES (APPOINTED). The Governor fills a county
commission vacancy (NMSA 10-3-3, not read; each notice below says the Governor
appointed). The Governor's newsroom (www.governor.state.nm.us/newsroom/, whose
page carries the list of 1,723 releases since 2018 its own script draws from)
was read on 2026-12-06 for every county commission appointment since the 2022
general: Sandoval (January 2023), Lincoln District 4 (February 2023), Torrance
District 3 (March 2023) and Valencia District 5 (July 2024) were each filled
again at the 2024 general, which the results already carry; Sierra District 2
(November 2025) and Doña Ana District 3 (February 2026) were not, and their
appointees are named from the Governor's notice, which the build re-reads
(scripts/county_appointees.py). Sierra's results file calls the seat
"At Large, Position 2"; the notice and the 2026 results call it District 2.

WHAT THIS IS NOT. Apart from the seats above, a winner is dated to the
election that seated them and is not a claim about who sits today: a
commissioner who has resigned or died since, and anyone appointed in their
place, is not in any result. The card says so in words.
"""

import argparse
import collections
import csv
import hashlib
import io
import json
import os
import re
import sys
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(HERE, "..", "..")
sys.path.insert(0, os.path.join(REPO, "scripts"))
from scraper_common import require_robots_once  # noqa: E402
import build_nm_conservation_supervisors as cs  # noqa: E402
import county_appointees as ca  # noqa: E402

LABEL = "build_nm_county_commissioners"
USER_AGENT = cs.USER_AGENT
HUB = "https://electionstats.sos.nm.gov/api/download_search.csv?search=%s"
HUB_PAGE = "https://electionstats.sos.nm.gov/"
OFFICE_ID = 36
GENERALS = (("2022", "2022-11-08"), ("2024", "2024-11-05"))
WITNESS = {"eid": 2917, "date": "2026-11-03", "takesOffice": "2027-01-01"}
SEATS_OVERRIDE = {"15036": 3}
MASKED_MARGIN = 50
COUNTIES = os.path.join(REPO, "nm", "data", "app", "state-counties.json")
MAP_FILE = os.path.join(REPO, "nm", "data", "app", "nm-commission-districts.json")
OUT = os.path.join(REPO, "nm", "data", "app", "nm-county-commissioners.json")
SOURCE = os.path.join(REPO, "nm", "data", "source", "nm-county-commissioners.source.json")
INDEX = os.path.join(REPO, "nm", "index.html")
CARD_CLAIMS = ("the Secretary of State's election records",
               "appointed in their place",
               "A seat marked appointed")
NEWSROOM = "https://www.governor.state.nm.us/newsroom/"
NOTICE = "the Governor's notice of appointment"
# (county, seat) -> the appointee and the notice naming them (see the docstring)
APPOINTED = {
    ("Doña Ana County", "District 3"): {
        "name": "Patricia S. (Susie) Kimble", "replaces": "Shannon Dale Reynolds",
        "appointed": "2026-02-10", "source": NOTICE,
        "url": NEWSROOM + "release-governor-appoints-patricia-s-kimble-to-do-a-ana-county-board-o-100002710/",
        "expect": ("the appointment of Patricia S. (Susie) Kimble to the Doña Ana County Board of "
                   "Commissioners, District 3", "Kimble will complete the term of Shannon Reynolds")},
    ("Sierra County", "At-large position 2"): {
        "name": "Sandy Ray Jones", "replaces": "Travis L. Day",
        "appointed": "2025-11-14", "source": NOTICE,
        "url": NEWSROOM + "release-acting-governor-morales-appoints-sandy-ray-jones-to-sierra-cou-100002427/",
        "expect": ("the appointment of Sandy Ray Jones to the Sierra County Commission for "
                   "District 2", "the remainder of the term previously held by Travis Day")},
}
COUNCIL = {"Los Alamos County"}
# floors against a broken read, measured 2026-11-30: 33 counties, 135 seats
MIN_COUNTIES = 33
MIN_MEMBERS = 130


def fail(msg):
    raise SystemExit("%s: FAIL: %s" % (LABEL, msg))


def get(url, timeout=120):
    require_robots_once(url, USER_AGENT, label=LABEL)
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def plain(text):
    return re.sub(r"\s+", " ", str(text).replace("ñ", "n").replace("Ñ", "N")).strip()


def county_names():
    with open(COUNTIES, encoding="utf-8") as fh:
        feats = json.load(fh)["features"]
    return {plain(f["properties"]["NAME"][:-len(" County")]).upper(): (f["properties"]["NAME"],
                                                                      f["properties"]["GEOID"])
            for f in feats}


def drawn_counties():
    with open(MAP_FILE, encoding="utf-8") as fh:
        return sorted({f["properties"]["county"] for f in json.load(fh)["features"]})


def check_card():
    with open(INDEX, encoding="utf-8") as fh:
        page = fh.read()
    ref = '"data/app/nm-county-commissioners.json"'
    if page.count(ref) != 1:
        return ["nm/index.html names %s %d times; the card's loader names it once" % (ref, page.count(ref))]
    at = page.index(ref)
    module = page[page.rfind("/* ----------", 0, at):page.find("/* ----------", at)]
    module = re.sub(r'"\s*\+\s*"', "", module)
    return ["the County card does not say %r" % c for c in CARD_CLAIMS if c not in module]


def seat_label(district_name, modifier, seats):
    m = re.match(r"^(.+?)\s*-\s*(\d+)$", district_name)
    if m:
        return "District %d" % int(m.group(2))
    # Los Alamos's 2022 contest for four seats is filed as "At Large, Position 1"
    if seats > 1 and modifier.startswith("At Large"):
        return "At large"
    m = re.match(r"^At Large, Position (\d+)$", modifier)
    if m:
        return "At-large position %d" % int(m.group(1))
    if modifier == "At Large":
        return "At large"
    fail("a contest names district %r and seat %r, which this file does not read"
         % (district_name, modifier))


def hub_contests(year, date):
    """One year's general-election contests for County Commissioner, county rows only."""
    search = {"global": {"years": {"from": int(year), "to": int(year)}},
              "ballotQuestions": {"text": "", "types": [], "number": "", "divisions": []},
              "contests": {"candidates": [], "divisions": [], "offices": [{"id": OFFICE_ID}]},
              "specialElectionsOnly": False, "voterStats": False, "stages": []}
    url = HUB % urllib.parse.quote(json.dumps(search, separators=(",", ":")))
    require_robots_once(url, USER_AGENT, label=LABEL)
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    contests, digest = {}, hashlib.sha256()
    with urllib.request.urlopen(req, timeout=600) as r:
        for row in csv.DictReader(io.TextIOWrapper(r, encoding="utf-8")):
            if (row["office_name"] != "County Commissioner" or row["election_type"] != "General"
                    or row["division_type"] != "County" or not row["election_date"].startswith(date)):
                continue
            name = row["candidate_name"].strip()
            if name in ("Total Votes Cast", "Total Ballots Cast"):
                continue
            digest.update(json.dumps(row, sort_keys=True).encode("utf-8"))
            seats = SEATS_OVERRIDE.get(row["contest_id"], int(row["number_seats"]))
            c = contests.setdefault(row["contest_id"], {
                "contest": row["contest_id"], "county": plain(row["division_name"]),
                "seat": seat_label(row["district_name"].strip(), row["office_modifier"].strip(), seats),
                "seats": seats, "votes": {}, "party": {}, "masked": 0})
            v = row["votes"].strip()
            if not v.isdigit():
                c["masked"] += 1
                v = "0"
            c["votes"][name] = c["votes"].get(name, 0) + int(v)
            if row["candidate_party_name"].strip():
                c["party"][name] = row["candidate_party_name"].strip()
    return sorted(contests.values(), key=lambda c: int(c["contest"])), digest.hexdigest()


WITNESS_RACE = (
    (re.compile(r"^County Commissioner by Commissioner District - (.+?) - .+$"), "area"),
    (re.compile(r"^County Commissioner District (\d+) - (.+)$"), "named"),
    (re.compile(r"^County Commissioner At Large Position (\d+) - (.+?)(?: - .+)?$"), "position"),
    (re.compile(r"^County Commissioner At Large - (.+?)(?: - .+)?$"), "at-large"),
)


def witness_seats(text):
    """county -> {seat label: seats} on the 2026 general's ballot."""
    out, seen = collections.defaultdict(dict), set()
    for r in csv.DictReader(io.StringIO(text)):
        race = (r["RaceName"] or "").strip()
        if not race.startswith("County Commissioner"):
            continue
        for rx, kind in WITNESS_RACE:
            m = rx.match(race)
            if m:
                break
        else:
            fail("the 2026 results carry a race %r that this file does not read" % race)
        if kind == "area":
            n = re.search(r"(\d+)\s*$", r["AreaNum"] or "")
            if not n:
                fail("%r names no district number (%r)" % (race, r["AreaNum"]))
            county, label = m.group(1), "District %d" % int(n.group(1))
        elif kind == "named":
            county, label = m.group(2), "District %d" % int(m.group(1))
        elif kind == "position":
            county, label = m.group(2), "At-large position %d" % int(m.group(1))
        else:
            county, label = m.group(1), "At large"
        key = (r["RaceID"], county, label)
        if key in seen:
            continue
        seen.add(key)
        out[plain(county).upper()][label] = out[plain(county).upper()].get(label, 0) + int(r["VoteFor"])
    return {k: dict(v) for k, v in out.items()}


def winners(c):
    ranked = sorted(c["votes"].items(), key=lambda kv: (-kv[1], kv[0]))
    n = c["seats"]
    if len(ranked) > n:
        margin = ranked[n - 1][1] - ranked[n][1]
        if margin == 0:
            fail("contest %s (%s %s) ties at the cut" % (c["contest"], c["county"], c["seat"]))
        if c["masked"] and margin < MASKED_MARGIN:
            fail("contest %s (%s %s) is decided by %d votes and has %d masked cells"
                 % (c["contest"], c["county"], c["seat"], margin, c["masked"]))
    return [name for name, votes in ranked[:n] if votes > 0]


def person(name):
    """Last name and first initial, enough to see one person elected twice."""
    words = re.sub(r"[^A-Za-z ]", " ", name).upper().split()
    words = [w for w in words if w not in ("JR", "SR", "II", "III", "IV")]
    return (words[-1], words[0][0]) if words else ("", "")


def show(name):
    """The hub prints names in ordinary case and they ship as printed, but for
    the fleet's canvass casing of Mc (the hub's "Mccall" is "MCCALL" in the
    Secretary of State's results files)."""
    return re.sub(r"\bMc([a-z])", lambda m: "Mc" + m.group(1).upper(), " ".join(name.split()))


def build_from(source):
    names = county_names()
    drawn = set(drawn_counties())
    witness = source["witness"]["seats"]
    by_county = collections.defaultdict(lambda: {"2022": [], "2024": []})
    for year, _ in GENERALS:
        for c in source["generals"][year]["contests"]:
            if c["county"].upper() not in names:
                fail("a %s contest names county %r" % (year, c["county"]))
            by_county[c["county"].upper()][year].append(c)
    out, applied = {}, set()
    for key, (county, geoid) in sorted(names.items()):
        years = by_county.get(key)
        if not years:
            fail("%s has no commission contest in 2022 or 2024" % county)
        w26 = witness.get(key, {})
        # the board's size: a district once, at-large seats by how many each filled
        districts, at_large = set(), 0
        for c in years["2024"]:
            if c["seat"].startswith("District"):
                districts.add(c["seat"])
            else:
                at_large += c["seats"]
        for label, n in w26.items():
            if label.startswith("District"):
                districts.add(label)
            else:
                at_large += n
        size = len(districts) + at_large
        seats, held = [], set()
        newer = {person(w) for c in years["2024"] for w in winners(c)}
        for year in ("2024", "2022"):
            for c in years[year]:
                if year == "2022" and c["seat"] in held:
                    continue
                for w in winners(c):
                    if year == "2022" and person(w) in newer:
                        continue
                    changes = year == "2022" or (c["seat"].startswith("District") and c["seat"] in w26)
                    seat = {"seat": c["seat"], "name": show(w), "election": dict(GENERALS)[year]}
                    if c["party"].get(w):
                        seat["party"] = c["party"][w]
                    if changes:
                        seat["changes"] = WITNESS["takesOffice"]
                    seats.append(seat)
                # a numbered seat on both ballots takes its 2024 winner; "At large"
                # names no one seat, so a 2022 at-large contest is never displaced
                if year == "2024" and c["seat"] != "At large":
                    held.add(c["seat"])
        if len(seats) < size:
            fail("%s: %d seats named for a board of %d" % (county, len(seats), size))
        note = None
        if len(seats) > size:
            extra = len(seats) - size
            if not any(s["election"] == GENERALS[0][1] and not s["seat"].startswith("District")
                       for s in seats):
                fail("%s: %d seats named for a board of %d, and none of them an at-large "
                     "seat of 2022" % (county, len(seats), size))
            named_at_large = sum(1 for s in seats if not s["seat"].startswith("District"))
            note = ("The 2022 and 2024 results name %d commissioners elected at large, and the "
                    "2024 and 2026 ballots give this board %d seats elected at large, so %s of "
                    "those elected in 2022 no longer %s a seat; the results do not say which."
                    % (named_at_large, at_large, "one" if extra == 1 else str(extra),
                       "holds" if extra == 1 else "hold"))
        seats = [ca.apply(APPOINTED, county, s, source.get("appointees", {}), fail) for s in seats]
        applied.update((county, s["seat"]) for s in seats if "source" in s)
        seats.sort(key=lambda s: (not s["seat"].startswith("District"),
                                  int(re.sub(r"\D", "", s["seat"]) or 0), s["name"]))
        rec = {"county": county, "body": "County Council" if county in COUNCIL
               else "Board of County Commissioners", "size": size, "seats": seats,
               "drawn": county in drawn}
        # the seats on the 2026 ballot, whose winners take office on 1 January 2027
        rec["ballot2026"] = w26
        if note:
            rec["note"] = note
        out[geoid] = rec
    ca.unused(APPOINTED, applied, fail)
    return out


def serialise(out, source):
    doc = {"_source": {
        "name": "New Mexico Secretary of State, Election Statistics Data Hub (general elections "
                "of 8 November 2022 and 5 November 2024), with the official results of the "
                "3 November 2026 general for the seats that change on 1 January 2027",
        "url": HUB_PAGE,
        "witnessUrl": cs.RESULTS_PAGE % WITNESS["eid"],
        "takesOffice": WITNESS["takesOffice"],
        "read": source["read"]}}
    doc.update(out)
    return (json.dumps(doc, ensure_ascii=False, indent=1, sort_keys=True) + "\n").encode("utf-8")


def floors(out):
    members = sum(len(r["seats"]) for r in out.values())
    if len(out) < MIN_COUNTIES:
        fail("only %d counties (floor %d)" % (len(out), MIN_COUNTIES))
    if members < MIN_MEMBERS:
        fail("only %d members named (floor %d)" % (members, MIN_MEMBERS))


def record_for(source, out, data):
    return {"read": source["read"],
            "generals": {y: {"contests": len(g["contests"]), "sha256": g["sha256"]}
                         for y, g in source["generals"].items()},
            "witness": {"eid": WITNESS["eid"], "sha256": source["witness"]["sha256"]},
            "appointees": source.get("appointees", {}),
            "counties": len(out),
            "members": sum(len(r["seats"]) for r in out.values()),
            "changing": sum(1 for r in out.values() for s in r["seats"] if s.get("changes")),
            "shipped_sha256": hashlib.sha256(data).hexdigest()}


def write(source):
    out = build_from(source)
    floors(out)
    data = serialise(out, source)
    return out, data


def run_build(today):
    stale = check_card()
    if stale:
        fail("; ".join(stale) + " — change the card before building")
    source = {"read": today, "generals": {}}
    for year, date in GENERALS:
        contests, digest = hub_contests(year, date)
        source["generals"][year] = {"date": date, "contests": contests, "sha256": digest}
    text = cs.fetch(WITNESS["eid"])
    source["witness"] = {"eid": WITNESS["eid"], "seats": witness_seats(text),
                         "sha256": hashlib.sha256(text.encode("utf-8")).hexdigest()}
    source["appointees"] = ca.read(APPOINTED, get, fail)
    save(source)


def run_appointees():
    """Re-read only the appointees' pages and rebuild from the saved results."""
    stale = check_card()
    if stale:
        fail("; ".join(stale) + " — change the card before building")
    with open(SOURCE, encoding="utf-8") as fh:
        source = json.load(fh)["source"]
    source["appointees"] = ca.read(APPOINTED, get, fail)
    save(source)


def save(source):
    out, data = write(source)
    with open(OUT, "wb") as fh:
        fh.write(data)
    rec = record_for(source, out, data)
    with open(SOURCE, "w", encoding="utf-8") as fh:
        json.dump({"record": rec, "source": source}, fh, ensure_ascii=False, indent=1, sort_keys=True)
        fh.write("\n")
    print("wrote %s: %d counties, %d members, %d seats change on %s"
          % (os.path.relpath(OUT, REPO), rec["counties"], rec["members"], rec["changing"],
             WITNESS["takesOffice"]))


def run_check():
    stale = check_card()
    if stale:
        fail("; ".join(stale))
    with open(SOURCE, encoding="utf-8") as fh:
        saved = json.load(fh)
    out, data = write(saved["source"])
    with open(OUT, "rb") as fh:
        if fh.read() != data:
            fail("%s is not what the saved results build; rebuild it" % os.path.relpath(OUT, REPO))
    rec = record_for(saved["source"], out, data)
    if rec != saved["record"]:
        fail("the record no longer describes the file; rebuild it")
    print("%s --check: OK — %d counties, %d members, %d change on %s, read %s"
          % (LABEL, rec["counties"], rec["members"], rec["changing"], WITNESS["takesOffice"],
             rec["read"]))


if __name__ == "__main__":
    import datetime
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n")[0])
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--appointees", action="store_true")
    args = ap.parse_args()
    if args.check:
        run_check()
    elif args.appointees:
        run_appointees()
    else:
        run_build(datetime.date.today().isoformat())
