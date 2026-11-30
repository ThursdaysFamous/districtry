#!/usr/bin/env python3
"""
Build nm/data/app/nm-conservation-supervisors.json: the elected supervisors
of New Mexico's soil and water conservation districts, from the Secretary of
State's official results of the 2023 and 2025 regular local elections.

    python3 nm/scripts/build_nm_conservation_supervisors.py            # fetch the results, write
    python3 nm/scripts/build_nm_conservation_supervisors.py --check    # offline: file against record
    python3 nm/scripts/build_nm_conservation_supervisors.py --watch    # have the results changed?

HOW A BOARD IS MADE UP, from the Department of Agriculture's Supervisor
Handbook (2020, read 2026-11-30): five elected supervisors, positions 1 to 4
living and owning land in the district and position 5 living there, each
elected for four years; and positions 6 and 7 appointed by the Soil and Water
Conservation Commission for one-year terms. The elected seats are filled at the
regular local election in November of odd years, three in one election and two
in the next. The appointed supervisors are not in any election result and are
never named here.

THE SOURCE. The Secretary of State's results site exports each election as
CSV (resultsCSV.aspx, type=STATE): the 2023 Regular Local Election (eid 2858,
7 November 2023) with its automatic recount (eid 2860; the State Canvass
Board ordered recounts in the East Rio Arriba, Tierra y Montes and Valencia
races on 28 November 2023), and the 2025 Regular Local Election (eid 2897,
4 November 2025) with its recount (eid 2899, which holds no conservation
race). A race the recount file holds is read from the recount file. The CSV
gives each race's name, the board, the number to elect and each candidate's
name and votes, and nothing else about a person; that is all this reads.

WHICH SUPERVISORS ARE NAMED. A race's winners are its top vote-getters, as
many as it elects; a tie at the cut stops the build. The CSV repeats some
candidates, the ones whose race went to a recount, sometimes with a vote's
difference between the rows; the winners must come out the same whichever
row is read, or the build stops.
  * The 2025 winners are named for every district (terms to the end of 2029,
    or to 2027 for a seat elected for the rest of an unexpired term).
  * The 2023 winners are named only where the 2023 ballot filled exactly
    three seats and the 2025 ballot no more than two. A district whose 2023
    ballot carried a fourth seat filled one for the two years left on an
    unexpired term, which ended in 2025, and the results do not say which
    winner held it; a district whose 2025 ballot carried a third seat refilled
    a seat one of its 2023 winners had left, and the results do not say whose.
    Either way the 2023 winners are left out and the card says why.
  * A district is "complete" when 3 and 2 seats were on the ballots and every
    seat had a winner. The card then names the five elected supervisors.
Anyone who left a seat after the election, and anyone appointed to one, is
not in the results, and the card says the names are the election's.

NAMES are printed in capitals in the CSV and are re-cased by
scripts/scraper_common.name_case, the fleet's rule for canvass names
(McCleary, never Mccleary; no punctuation added). "(write in)" is taken out of
a name and recorded as writeIn.

DISTRICT NAMES. The results call each board "<NAME> SOIL & WATER CONSERVATION
BOARD" or "... DISTRICT"; it is matched to the map's district by name
(nm/data/app/nm-conservation-districts.json, built by
build_nm_conservation_districts.py). Edgewood's 2023 races and Central
Tri-County's 2025 race are one district, renamed by the Commission on
18 June 2024. The 2025 results' "UTE" board (three seats, 6 precincts
reporting; no race of that name in 2023) is not matched to the map's Ute Creek
district: no source read says they are the same. The map's Ute Creek reaches
parts of 7 precincts (Harding 1, 2 and 3, San Miguel 15, Union 4, 8 and 9,
measured 2026-11-30 against nm-precincts.json), so it may well be, and a source
saying so would let it be matched; until then Ute Creek names no one and gap
nm-conservation-district-supervisors records it. Watershed district boards are on the
same ballots and are a different kind of district, read here not at all.
"""

import argparse
import csv
import hashlib
import io
import json
import os
import re
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(HERE, "..", "..")
sys.path.insert(0, os.path.join(REPO, "scripts"))
from scraper_common import name_case, require_robots_once  # noqa: E402

LABEL = "build_nm_conservation_supervisors"
USER_AGENT = "districtry/1.0 (+https://districtry.com/nm/)"
CSV_URL = "https://electionresults.sos.nm.gov/resultsCSV.aspx?text=All&type=STATE&map=CTY&eid=%d"
RESULTS_PAGE = "https://electionresults.sos.nm.gov/resultsSW.aspx?type=SWC&map=CTY&eid=%d"
# (year, election id, recount id, name, date)
ELECTIONS = (
    ("2023", 2858, 2860, "2023 Regular Local Election", "2023-11-07"),
    ("2025", 2897, 2899, "2025 Regular Local Election", "2025-11-04"),
)
MAP_FILE = os.path.join(REPO, "nm", "data", "app", "nm-conservation-districts.json")
OUT = os.path.join(REPO, "nm", "data", "app", "nm-conservation-supervisors.json")
INDEX = os.path.join(REPO, "nm", "index.html")
# what the card must say about these names, checked before a build and by --check
CARD_CLAIMS = ("official results of the regular local elections",
               "appointed by the Soil and Water Conservation Commission")
SOURCE = os.path.join(REPO, "nm", "data", "source", "nm-conservation-supervisors.source.json")

# results name (normalised) -> the map's district key, where the two differ
ALIASES = {"EDGEWOOD": "central-tri-county", "CENTRAL TRI COUNTY": "central-tri-county"}
# results boards matched to no drawn district, on purpose (see the docstring)
UNMATCHED = {"UTE"}
EXPECT_DISTRICTS = 47
EXPECT_2023, EXPECT_2025 = 3, 2
# floors against a broken read, a little under the counts measured on 2026-11-30
MIN_NAMED_DISTRICTS = 44     # 46 measured 2026-11-30 (all but Ute Creek)
MIN_COMPLETE = 24            # 26 measured 2026-11-30

AREA = re.compile(r"SOIL\s*(&|AND)\s*WATER", re.I)
SEAT = re.compile(r"supervisor", re.I)
QUESTION = re.compile(r"shall|question|levy|\?", re.I)
WRITE_IN = re.compile(r"\s*\(write[ -]?in\)\s*", re.I)


def fail(msg):
    raise SystemExit("%s: FAIL: %s" % (LABEL, msg))


def norm(text):
    t = str(text).upper().replace("Ñ", "N").replace("-", " ")
    t = AREA.split(t)[0]
    return re.sub(r"\s+", " ", t).strip()


def check_card():
    with open(INDEX, encoding="utf-8") as fh:
        page = fh.read()
    ref = '"data/app/nm-conservation-supervisors.json"'
    if page.count(ref) != 1:
        return ["nm/index.html names %s %d times; the card's loader names it once" % (ref, page.count(ref))]
    at = page.index(ref)
    module = page[page.rfind("/* ----------", 0, at):page.find("/* ----------", at)]
    module = re.sub(r'"\s*\+\s*"', "", module)
    return ["the Conservation District card does not say %r" % c for c in CARD_CLAIMS if c not in module]


def drawn_districts():
    with open(MAP_FILE, encoding="utf-8") as fh:
        feats = json.load(fh)["features"]
    out = {}
    for f in feats:
        p = f["properties"]
        out[p["key"]] = p["label"]
    if len(out) != EXPECT_DISTRICTS:
        fail("the map file draws %d districts, not %d" % (len(out), EXPECT_DISTRICTS))
    return out


def key_for(area, drawn):
    n = norm(area)
    if n in ALIASES:
        return ALIASES[n]
    if n in UNMATCHED:
        return None
    k = re.sub(r"[^a-z0-9]+", "-", n.lower()).strip("-")
    if k not in drawn:
        fail("the results name a board %r that matches no district on the map; read "
             "both again before adding an alias" % area)
    return k


def fetch(eid):
    url = CSV_URL % eid
    require_robots_once(url, USER_AGENT, label=LABEL)
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read().decode("utf-8-sig")


def conservation_rows(text):
    rows = []
    for r in csv.DictReader(io.StringIO(text)):
        area, race = r["AreaNum"].strip(), r["RaceName"].strip()
        if not AREA.search(area) or not SEAT.search(race) or QUESTION.search(race):
            continue
        rows.append({"race": r["RaceID"].strip(), "title": race, "area": area,
                     "votefor": int(r["VoteFor"]), "candidate": r["CandidateName"].strip(),
                     "votes": int(r["CandidateVotes"] or 0)})
    return rows


def clean(raw):
    return re.sub(r"\s+", " ", WRITE_IN.sub(" ", raw)).strip().upper()


SUFFIX = {"JR": "Jr", "SR": "Sr", "Ii": "II", "Iii": "III", "Iv": "IV"}


def display(raw):
    """The fleet's canvass casing, Jr/Sr cased as words rather than initials, and
    II/III/IV as numerals rather than words."""
    words = name_case(clean(raw)).split()
    return " ".join(SUFFIX.get(w, w) for w in words)


def winners(race_rows, which):
    seen = {}
    for r in race_rows:
        if which == "first":
            seen.setdefault(r["candidate"], r["votes"])
        else:
            seen[r["candidate"]] = r["votes"]
    cands = sorted(seen.items(), key=lambda kv: (-kv[1], kv[0]))
    v = race_rows[0]["votefor"]
    if len(cands) > v and cands[v - 1][1] == cands[v][1]:
        fail("race %s (%s) ties at the cut: %r" % (race_rows[0]["race"], race_rows[0]["area"], cands))
    won = [c for c, n in cands[:v] if n > 0]
    return won, v - len(won)


def build_from(source, drawn):
    by_district = {}
    for el in source["elections"]:
        year = el["year"]
        recounted = {r["race"] for r in el["recount"]}
        races = {}
        for r in el["rows"]:
            if r["race"] not in recounted:
                races.setdefault(r["race"], []).append(r)
        for r in el["recount"]:
            races.setdefault(r["race"], []).append(r)
        for rid, rows in races.items():
            key = key_for(rows[0]["area"], drawn)
            if key is None:
                continue
            a, unfilled = winners(rows, "first")
            b, _ = winners(rows, "last")
            if sorted(a) != sorted(b):
                fail("race %s (%s): the winners differ between the repeated rows" % (rid, rows[0]["area"]))
            d = by_district.setdefault(key, {})
            e = d.setdefault(year, {"seats": 0, "unfilled": 0, "winners": []})
            e["seats"] += rows[0]["votefor"]
            e["unfilled"] += unfilled
            e["winners"] += a
    out = {}
    for key in sorted(drawn):
        d = by_district.get(key, {})
        s23 = d.get("2023", {}).get("seats", 0)
        s25 = d.get("2025", {}).get("seats", 0)
        named = []
        won = {y: [clean(w) for w in d.get(y, {}).get("winners", [])] for y in ("2023", "2025")}
        # someone who won in 2023 and again in 2025 holds one seat, not two,
        # and which 2023 seat came free is not in the results
        twice = set(won["2023"]) & set(won["2025"])
        use23 = s23 == EXPECT_2023 and s25 <= EXPECT_2025 and not twice
        for year in ("2025", "2023"):
            if year == "2023" and not use23:
                continue
            for raw in d.get(year, {}).get("winners", []):
                m = {"name": display(raw), "elected": year}
                if WRITE_IN.search(raw):
                    m["writeIn"] = True
                named.append(m)
        if len(named) > EXPECT_2023 + EXPECT_2025:
            fail("%s would name %d elected supervisors, more than its five seats" % (key, len(named)))
        complete = (use23 and s25 == EXPECT_2025 and
                    not d.get("2023", {}).get("unfilled") and not d.get("2025", {}).get("unfilled"))
        out[key] = {"name": drawn[key], "supervisors": named, "complete": complete,
                    "seats2023": s23, "seats2025": s25}
    return out


def record_for(source, out, data):
    return {"elections": [{"year": e["year"], "eid": e["eid"], "recountEid": e["recountEid"],
                           "name": e["name"], "date": e["date"], "rows": len(e["rows"]),
                           "recountRows": len(e["recount"]), "sha256": e["sha256"]}
                          for e in source["elections"]],
            "read": source["read"],
            "districts": len(out),
            "named": sum(1 for v in out.values() if v["supervisors"]),
            "complete": sum(1 for v in out.values() if v["complete"]),
            "supervisors": sum(len(v["supervisors"]) for v in out.values()),
            "shipped_sha256": hashlib.sha256(data).hexdigest()}


def serialise(out, source):
    doc = {"source": "New Mexico Secretary of State, official results of the 2023 and 2025 "
                     "regular local elections",
           "resultsUrl": {e["year"]: RESULTS_PAGE % e["eid"] for e in source["elections"]},
           "read": source["read"], "districts": out}
    return (json.dumps(doc, ensure_ascii=False, indent=1, sort_keys=True) + "\n").encode("utf-8")


def floors(out):
    named = sum(1 for v in out.values() if v["supervisors"])
    complete = sum(1 for v in out.values() if v["complete"])
    if named < MIN_NAMED_DISTRICTS:
        fail("only %d districts name a supervisor (floor %d)" % (named, MIN_NAMED_DISTRICTS))
    if complete < MIN_COMPLETE:
        fail("only %d districts name a whole elected board (floor %d)" % (complete, MIN_COMPLETE))


def run_build(today):
    stale = check_card()
    if stale:
        fail("; ".join(stale) + " — change the card before building")
    drawn = drawn_districts()
    source = {"read": today, "elections": []}
    for year, eid, recount, name, date in ELECTIONS:
        text = fetch(eid)
        rec = fetch(recount)
        source["elections"].append({
            "year": year, "eid": eid, "recountEid": recount, "name": name, "date": date,
            "sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
            "rows": conservation_rows(text), "recount": conservation_rows(rec)})
    out = build_from(source, drawn)
    floors(out)
    data = serialise(out, source)
    with open(OUT, "wb") as fh:
        fh.write(data)
    rec = record_for(source, out, data)
    with open(SOURCE, "w", encoding="utf-8") as fh:
        json.dump({"record": rec, "elections": source["elections"]}, fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    print("wrote %s: %d districts, %d name supervisors (%d whole boards), %d supervisors"
          % (os.path.relpath(OUT, REPO), rec["districts"], rec["named"], rec["complete"], rec["supervisors"]))


def run_check():
    stale = check_card()
    if stale:
        fail("; ".join(stale))
    with open(SOURCE, encoding="utf-8") as fh:
        saved = json.load(fh)
    source = {"read": saved["record"]["read"], "elections": saved["elections"]}
    out = build_from(source, drawn_districts())
    floors(out)
    data = serialise(out, source)
    with open(OUT, "rb") as fh:
        shipped = fh.read()
    if shipped != data:
        fail("%s is not what the saved results build; rebuild it" % os.path.relpath(OUT, REPO))
    rec = record_for(source, out, data)
    if rec != saved["record"]:
        fail("the record no longer describes the file; rebuild it")
    print("%s --check: OK — %d districts, %d name supervisors (%d whole boards), %d supervisors, "
          "read %s" % (LABEL, rec["districts"], rec["named"], rec["complete"], rec["supervisors"], rec["read"]))


def run_watch():
    with open(SOURCE, encoding="utf-8") as fh:
        saved = json.load(fh)
    changed = []
    for e in saved["elections"]:
        if conservation_rows(fetch(e["recountEid"])) != e["recount"] or \
                conservation_rows(fetch(e["eid"])) != e["rows"]:
            changed.append(e["name"])
    if changed:
        print("changed: " + ", ".join(changed))
        raise SystemExit(1)
    print("%s --watch: the conservation races are unchanged" % LABEL)


if __name__ == "__main__":
    import datetime
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n")[0])
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--watch", action="store_true")
    args = ap.parse_args()
    if args.check:
        run_check()
    elif args.watch:
        run_watch()
    else:
        run_build(datetime.date.today().isoformat())
