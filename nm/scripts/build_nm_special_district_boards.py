#!/usr/bin/env python3
"""
Build nm/data/app/nm-special-district-boards.json: the elected members of the
boards of the special districts nm/scripts/build_nm_special_districts.py
draws, from the Secretary of State's official results of the 2023 and 2025
regular local elections.

    python3 nm/scripts/build_nm_special_district_boards.py            # fetch the results, write
    python3 nm/scripts/build_nm_special_district_boards.py --check    # offline: file against record
    python3 nm/scripts/build_nm_special_district_boards.py --watch    # have the results changed?

THE SOURCES. The same results files nm/scripts/build_nm_conservation_supervisors.py
reads (the 2023 Regular Local Election, eid 2858, with its recount, eid 2860;
the 2025 one, eid 2897, with its recount, eid 2899), read through that
builder's own functions, and the Secretary of State's proclamation of the
2025 regular local election (FinalProclamation_2025_English.pdf, a scanned
certificate of 46 pages, read 2026-11-30 page by page as images), which lists
every seat on that ballot and its term. The Secretary's 2025 Regular Local
Election Candidate Guide says the regular local election is held every
November of odd-numbered years and that a term begins on January 1 after it.

WHO IS NAMED. The results give each race's seats and winners, and nothing
about which earlier seats a race refilled, so a name is shown only where the
results and the proclamation settle that its seat is still that person's:
  * Every board: the winners of 2025 (terms from January 2026).
  * The four boards elected by numbered district (Albuquerque Metropolitan
    Arroyo Flood Control, Artesia and Nor-Lea hospitals, the Lower Rio Grande
    Public Water Works Authority): also the 2023 winner of each district whose
    seat was not on the 2025 ballot. A term is at least two years, so a 2023
    seat that ended before 2027 would have been on that ballot.
  * A board with no seat on the 2025 ballot at all (the proclamation's pages
    for its counties read as images, not only as text): every 2023 winner,
    by the same reasoning.
  * Any other board's 2023 winners are left out: some 2023 seats were for the
    rest of an unexpired term that ended in 2025, and the results do not say
    which winner held one.
Nobody elected before 2023 is named (a six-year seat filled in 2021 runs to
the end of 2027), and anyone who left a seat after the election, or was
appointed to one, is not in the results; the card says both. A seat the 2025
ballot carried with no winner in the results is shown as not listed, never as
the earlier holder.

THE RACES ARE LISTED BY NAME (RACES), each with its board and, for a board
elected by district, the district's number. A special district race in either
file that is neither listed nor in NOT_DRAWN stops the build, so a new race is
read by a person before it ships. NOT_DRAWN are races for districts the
Secretary of State's map does not draw (four water and sanitation districts,
two arroyo flood control districts, an ambulance and hospital district in Rio
Arriba County, and Roosevelt General's hospital district, whose races the
results print only as "DISTRICT 1" and the like); they go to the gap record
nm-special-district-boards.

NAMES are printed in capitals in the results and are re-cased by the
conservation builder's display(), the fleet's rule for canvass names.
"""

import argparse
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(HERE, "..", "..")
sys.path.insert(0, HERE)
import build_nm_conservation_supervisors as cs  # noqa: E402

LABEL = "build_nm_special_district_boards"
MAP_FILE = os.path.join(REPO, "nm", "data", "app", "nm-special-districts.json")
OUT = os.path.join(REPO, "nm", "data", "app", "nm-special-district-boards.json")
SOURCE = os.path.join(REPO, "nm", "data", "source", "nm-special-district-boards.source.json")
INDEX = os.path.join(REPO, "nm", "index.html")
PROCLAMATION = ("https://www.sos.nm.gov/wp-content/uploads/2025/08/"
                "FinalProclamation_2025_English.pdf")
# what the card must say about these names, checked before a build and by --check
CARD_CLAIMS = ("official results of the regular local elections",
               "not in these results")

# (year, race name, area) -> (board, district number or None)
RACES = {
    ("2023", "DIRECTOR", "AMAFCA DISTRICT 5"): ("albuquerque-metro-flood", 5),
    ("2025", "DISTRICT 3 DIRECTOR",
     "ALBUQUERQUE METROPOLITAN ARROYO FLOOD CONTROL AUTHORITY DIRECTOR DISTRICT 3"):
        ("albuquerque-metro-flood", 3),
    ("2025", "DISTRICT 4 DIRECTOR",
     "ALBUQUERQUE METROPOLITAN ARROYO FLOOD CONTROL AUTHORITY DIRECTOR DISTRICT 4"):
        ("albuquerque-metro-flood", 4),
    ("2023", "Flood Control Director", "RIO SAN JOSE FLOOD CONTROL DISTRICT BOARD"):
        ("rio-san-jose-flood", None),
    ("2023", "Flood Control Director", "SSCAFCA"): ("southern-sandoval-flood", None),
    ("2025", "Flood Control Director", "SSCAFCA"): ("southern-sandoval-flood", None),
    ("2023", "Hospital Board Member 1", "ARTESIA HOSPITAL DISTRICT 1"): ("artesia-hospital", 1),
    ("2023", "Hospital Board Member 2", "ARTESIA HOSPITAL DISTRICT 2"): ("artesia-hospital", 2),
    ("2023", "Hospital Board Member 3", "ARTESIA HOSPITAL DISTRICT 3"): ("artesia-hospital", 3),
    ("2025", "Hospital Board Member 4", "ARTESIA HOSPITAL DISTRICT 4"): ("artesia-hospital", 4),
    ("2025", "Hospital Board Member 5", "ARTESIA HOSPITAL DISTRICT 5"): ("artesia-hospital", 5),
    ("2023", "Hospital Board Member 1", "NOR LEA HOSPITAL 1"): ("nor-lea-hospital", 1),
    ("2023", "Hospital Board Member 2", "NOR LEA HOSPITAL 2"): ("nor-lea-hospital", 2),
    ("2025", "Hospital Board Member 3", "NOR LEA HOSPITAL 3"): ("nor-lea-hospital", 3),
    ("2025", "Hospital Board Member 4", "NOR LEA HOSPITAL 4"): ("nor-lea-hospital", 4),
    ("2025", "Hospital Board Member 5", "NOR LEA HOSPITAL 5"): ("nor-lea-hospital", 5),
    ("2023", "Hospital Board Member At Large", "EUNICE SPECIAL HOSPITAL DISTRICT"):
        ("eunice-hospital", None),
    ("2025", "Hospital Board Member", "EUNICE HOSPITAL DISTRICT"): ("eunice-hospital", None),
    ("2023", "Hospital Board Member At Large", "JAL SPECIAL HOSPITAL DISTRICT"):
        ("jal-hospital", None),
    ("2025", "Hospital Board Member", "JAL HOSPITAL DISTRICT"): ("jal-hospital", None),
    ("2023", "Hospital Board Member At Large", "SOUTH CENTRAL COLFAX COUNTY- DISTRICT 3"):
        ("south-central-colfax-hospital", None),
    ("2023", "Hospital Board Member At Large", "SOUTH CENTRAL COLFAX COUNTY- DISTRICT 4"):
        ("south-central-colfax-hospital", None),
    ("2025", "Hospital Board Member 1", "SOUTH CENTRAL COLFAX COUNTY- DISTRICT 1"):
        ("south-central-colfax-hospital", None),
    ("2025", "Hospital Board Member 2", "SOUTH CENTRAL COLFAX COUNTY- DISTRICT 2"):
        ("south-central-colfax-hospital", None),
    ("2025", "Hospital Board Member 3", "SOUTH CENTRAL COLFAX COUNTY- DISTRICT 3"):
        ("south-central-colfax-hospital", None),
    ("2023", "Public Water Works Authority Director",
     "LOWER RIO GRANDE PUBLIC WATER WORKS AUTHORITY 2"): ("lower-rio-grande-water-works", 2),
    ("2023", "Public Water Works Authority Director",
     "LOWER RIO GRANDE PUBLIC WATER WORKS AUTHORITY 6"): ("lower-rio-grande-water-works", 6),
    ("2025", "Public Water Works Authority Director",
     "LOWER RIO GRANDE PUBLIC WATER WORKS AUTHORITY 3"): ("lower-rio-grande-water-works", 3),
    ("2025", "Public Water Works Authority Director",
     "LOWER RIO GRANDE PUBLIC WATER WORKS AUTHORITY 5"): ("lower-rio-grande-water-works", 5),
    ("2025", "Public Water Works Authority Director",
     "LOWER RIO GRANDE PUBLIC WATER WORKS AUTHORITY 7"): ("lower-rio-grande-water-works", 7),
    ("2023", "Water and Sanitation Director", "EL DORADO AREA WATER & SANITATION BOARD"):
        ("eldorado-ws", None),
    ("2025", "Water and Sanitation Director", "EL DORADO AREA WATER & SANITATION DISTRICT"):
        ("eldorado-ws", None),
    ("2023", "Water and Sanitation Director At Large", "ALPINE VILLAGE WATER & SANITATION BOARD"):
        ("alpine-village-ws", None),
    ("2025", "Water and Sanitation Director", "ALPINE VILLAGE WATER & SANITATION BOARD"):
        ("alpine-village-ws", None),
    ("2023", "Water and Sanitation Director At Large", "ALTO LAKES WATER & SANITATION BOARD"):
        ("alto-lakes-ws", None),
    ("2025", "Water and Sanitation Director", "ALTO LAKES WATER & SANITATION BOARD"):
        ("alto-lakes-ws", None),
    ("2023", "Water and Sanitation Director At Large", "ANTHONY WATER & SANITATION BOARD"):
        ("anthony-ws", None),
    ("2023", "Water and Sanitation Director At Large", "BLUEWATER WATER & SANITATION BOARD"):
        ("bluewater-ws", None),
    ("2025", "Water and Sanitation Director", "BLUEWATER WATER & SANITATION BOARD"):
        ("bluewater-ws", None),
    ("2023", "Water and Sanitation Director At Large", "EL PRADO WATER & SANITATION BOARD"):
        ("el-prado-ws", None),
    ("2025", "Water and Sanitation Director", "EL PRADO WATER & SANITATION BOARD"):
        ("el-prado-ws", None),
    ("2023", "Water and Sanitation Director At Large",
     "EL VALLE DE LOS RANCHOS WATER & SANITATION BOARD"): ("el-valle-ws", None),
    ("2023", "Water and Sanitation Director At Large", "PEÑA BLANCA WATER & SANITATION BOARD"):
        ("pena-blanca-ws", None),
    ("2025", "Water and Sanitation Director", "PEÑA BLANCA WATER & SANITATION BOARD"):
        ("pena-blanca-ws", None),
    ("2023", "Water and Sanitation Director At Large", "SUN VALLEY WATER & SANITATION BOARD"):
        ("sun-valley-ws", None),
    ("2025", "Water and Sanitation Director", "SUN VALLEY WATER & SANITATION BOARD"):
        ("sun-valley-ws", None),
    ("2023", "Water and Sanitation Director At Large", "TIMBERON WATER & SANITATION BOARD"):
        ("timberon-ws", None),
    ("2025", "Water and Sanitation Director At Large", "TIMBERON WATER & SANITATION BOARD"):
        ("timberon-ws", None),
    ("2023", "Watershed Supervisor At Large", "COTTONWOOD WALNUT CREEK WATERSHED BOARD"):
        ("cottonwood-walnut-watershed", None),
    ("2023", "Watershed Supervisor At Large", "HACKBERRY WATERSHED BOARD"):
        ("hackberry-watershed", None),
    ("2023", "Watershed Supervisor At Large", "UPPER GILA VALLEY WATERSHED BOARD"):
        ("upper-gila-valley-watershed", None),
    ("2023", "Watershed Supervisor At Large", "UPPER RIO GRANDE WATERSHED BOARD"):
        ("upper-rio-grande-watershed", None),
    ("2023", "Watershed Treasurer At Large", "LA UNION WATERSHED BOARD TREASURER"):
        ("la-union-watershed", None),
}
# special district races for districts the map does not draw (see the docstring)
NOT_DRAWN = {
    ("2023", "Water and Sanitation Director At Large",
     "NORTH RANCHOS DE PLACITAS WATER & SANITATION BOARD MEMBER"),
    ("2025", "Water and Sanitation Director",
     "NORTH RANCHOS DE PLACITAS WATER & SANITATION BOARD MEMBER"),
    ("2025", "Water and Sanitation Director", "RANCHOS DE PLACITAS WATER & SANITATION BOARD MEMBER"),
    ("2023", "Water and Sanitation Director At Large", "RAMAH WATER & SANITATION BOARD"),
    ("2025", "Water and Sanitation Director", "RAMAH WATER & SANITATION BOARD"),
    ("2025", "Water and Sanitation Director", "YAHTAHEY WATER & SANITATION BOARD"),
    ("2025", "Flood Control Director", "SIERRA COUNTY ARROYO FLOOD DISTRICT"),
    ("2025", "Flood Control Director", "VALENCIA ARROYO FLOOD CONTROL DISTRICT BOARD MEMBER"),
    ("2025", "Hospital Board Member", "LA CLINICA DEL PUEBLO HOSPITAL BOARD MEMBER"),
    # Roosevelt General Hospital District (the proclamation's districts 1 and 2 in 2025)
    ("2023", "Hospital Board Member 3", "DISTRICT 3"),
    ("2023", "Hospital Board Member 4", "DISTRICT 4"),
    ("2023", "Hospital Board Member 5", "DISTRICT 5"),
    ("2025", "Hospital Board Member 1", "DISTRICT 1"),
    ("2025", "Hospital Board Member 2", "DISTRICT 2"),
}
# what makes a race a special district board's, for the stop on an unlisted one
SPECIAL = re.compile(r"hospital board|sanitation director|watershed|flood control director|"
                     r"water works|AMAFCA|ARROYO", re.I)
QUESTION = re.compile(r"shall|question|levy|\?", re.I)

# the 2025 proclamation: the seats each drawn board had on that ballot, by
# district number for a board elected by district, and the pages read
BALLOT_2025 = {
    "albuquerque-metro-flood": ([3, 4], "page 3 (Bernalillo County)"),
    "eastern-sandoval-flood": (1, "page 34 (Sandoval County)"),
    "rio-san-jose-flood": (0, "pages 7 to 9 (Cibola County) and 22 to 23 (McKinley County)"),
    "southern-sandoval-flood": (2, "page 34 (Sandoval County)"),
    "artesia-hospital": ([4, 5], "page 14 (Eddy County)"),
    "eunice-hospital": (2, "page 19 (Lea County)"),
    "jal-hospital": (2, "page 19 (Lea County)"),
    "nor-lea-hospital": ([3, 4, 5], "page 19 (Lea County)"),
    "south-central-colfax-hospital": (3, "page 10 (Colfax County) and page 44 (Union County)"),
    "lower-rio-grande-water-works": ([3, 4, 5, 7], "page 13 (Doña Ana County)"),
    "timberon-ws": (5, "page 25 (Otero County)"),
    "alpine-village-ws": (1, "page 21 (Lincoln County)"),
    "alto-lakes-ws": (3, "pages 20 to 21 (Lincoln County)"),
    "anthony-ws": (0, "pages 11 to 13 (Doña Ana County)"),
    "bluewater-ws": (3, "page 9 (Cibola County)"),
    "eldorado-ws": (2, "page 37 (Santa Fe County)"),
    "el-prado-ws": (2, "page 42 (Taos County)"),
    "el-valle-ws": (0, "pages 40 to 42 (Taos County)"),
    "pena-blanca-ws": (4, "page 35 (Sandoval County)"),
    "sun-valley-ws": (2, "page 21 (Lincoln County)"),
    "cottonwood-walnut-watershed": (0, "pages 5 to 7 (Chaves County) and 13 to 14 (Eddy County)"),
    "hackberry-watershed": (0, "pages 13 to 14 (Eddy County)"),
    "upper-gila-valley-watershed": (0, "pages 14 to 15 (Grant County)"),
    "upper-rio-grande-watershed": (0, "pages 27 to 28 (Rio Arriba County)"),
    "la-union-watershed": (0, "pages 11 to 13 (Doña Ana County)"),
}
# floors against a broken read, a little under the counts measured on 2026-11-30
MIN_NAMED_BOARDS = 20
MIN_MEMBERS = 60


def fail(msg):
    raise SystemExit("%s: FAIL: %s" % (LABEL, msg))


def check_card():
    with open(INDEX, encoding="utf-8") as fh:
        page = fh.read()
    ref = '"data/app/nm-special-district-boards.json"'
    if page.count(ref) != 1:
        return ["nm/index.html names %s %d times; the card's loader names it once" % (ref, page.count(ref))]
    at = page.index(ref)
    module = page[page.rfind("/* ----------", 0, at):page.find("/* ----------", at)]
    module = re.sub(r'"\s*\+\s*"', "", module)
    return ["the Special District card does not say %r" % c for c in CARD_CLAIMS if c not in module]


def drawn_boards():
    with open(MAP_FILE, encoding="utf-8") as fh:
        feats = json.load(fh)["features"]
    out = {}
    for f in feats:
        p = f["properties"]
        b = out.setdefault(p["district"], {"name": p["districtName"], "seats": 0})
        if p.get("seat"):
            b["seats"] += 1
    return out


def special_rows(text, year):
    import csv  # noqa: PLC0415
    import io  # noqa: PLC0415
    rows = []
    for r in csv.DictReader(io.StringIO(text)):
        race, area = r["RaceName"].strip(), r["AreaNum"].strip()
        k = (year, race, area)
        if k in RACES:
            rows.append({"race": r["RaceID"].strip(), "title": race, "area": area,
                         "votefor": int(r["VoteFor"]), "candidate": r["CandidateName"].strip(),
                         "votes": int(r["CandidateVotes"] or 0)})
        elif k not in NOT_DRAWN and SPECIAL.search(race + " " + area) and not QUESTION.search(race):
            fail("an unlisted special district race in %s: %r / %r; read it and add it to "
                 "RACES or NOT_DRAWN" % (year, race, area))
    return rows


def build_from(source, drawn):
    won = {}   # board -> year -> [(seat, raw name)]
    seen = set()
    for el in source["elections"]:
        year = el["year"]
        recounted = {r["race"] for r in el["recount"]}
        races = {}
        for r in el["rows"]:
            if r["race"] not in recounted:
                races.setdefault(r["race"], []).append(r)
        for r in el["recount"]:
            races.setdefault(r["race"], []).append(r)
        for rid, rows in sorted(races.items()):
            board, seat = RACES[(year, rows[0]["title"], rows[0]["area"])]
            seen.add((year, rows[0]["title"], rows[0]["area"]))
            if board not in drawn:
                fail("race %s names board %s, which the map file does not draw" % (rid, board))
            a, _ = cs.winners(rows, "first")
            b, _ = cs.winners(rows, "last")
            if sorted(a) != sorted(b):
                fail("race %s (%s): the winners differ between the repeated rows" % (rid, rows[0]["area"]))
            seat_label = None
            m = re.search(r"DISTRICT (\d)$", rows[0]["area"])
            if board == "south-central-colfax-hospital" and m:
                seat_label = "District " + m.group(1)
            for raw in a:
                won.setdefault(board, {}).setdefault(year, []).append((seat, seat_label, raw))
    missing = set(RACES) - seen
    if missing:
        fail("races listed in RACES are not in the results: %r" % sorted(missing))
    out = {}
    for board in sorted(drawn):
        ballot, pages = BALLOT_2025.get(board, (None, None))
        numbered = drawn[board]["seats"]
        w = won.get(board, {})
        named = []
        for seat, seat_label, raw in w.get("2025", []):
            named.append((seat, seat_label, raw, "2025"))
        if numbered:
            if not isinstance(ballot, list):
                fail("%s is elected by district and its 2025 ballot is not listed by district" % board)
            for seat, seat_label, raw in w.get("2023", []):
                if seat not in ballot:
                    named.append((seat, seat_label, raw, "2023"))
        elif ballot == 0:
            for seat, seat_label, raw in w.get("2023", []):
                named.append((seat, seat_label, raw, "2023"))
        members = []
        for seat, seat_label, raw, year in named:
            m = {"name": cs.display(raw), "elected": year}
            if seat:
                m["seat"] = seat
            if seat_label:
                m["seatName"] = seat_label
            if cs.WRITE_IN.search(raw):
                m["writeIn"] = True
            members.append(m)
        members.sort(key=lambda m: (m.get("seat") or 0, m.get("seatName") or "", m["name"]))
        if numbered:
            seats = [m["seat"] for m in members]
            if len(seats) != len(set(seats)) or any(not 1 <= s <= numbered for s in seats):
                fail("%s: seats %r do not fit its %d districts" % (board, seats, numbered))
        entry = {"members": members}
        if numbered:
            entry["seats"] = numbered
            entry["openOnBallot"] = sorted(s for s in ballot
                                           if s not in [m["seat"] for m in members if m["elected"] == "2025"])
        if ballot is None:
            entry["basis"] = "none"
        elif numbered:
            entry["basis"] = "by-district"
        elif ballot == 0:
            entry["basis"] = "no-2025-seat"
        else:
            entry["basis"] = "2025-only"
        if members == [] and entry["basis"] != "none":
            entry["basis"] = "no-result"
        if pages:
            entry["proclamationPages"] = pages
        out[board] = entry
    return out


def record_for(source, out, data):
    return {"elections": [{"year": e["year"], "eid": e["eid"], "recountEid": e["recountEid"],
                           "name": e["name"], "date": e["date"], "rows": len(e["rows"]),
                           "recountRows": len(e["recount"]), "sha256": e["sha256"]}
                          for e in source["elections"]],
            "read": source["read"],
            "boards": len(out),
            "named": sum(1 for v in out.values() if v["members"]),
            "members": sum(len(v["members"]) for v in out.values()),
            "shipped_sha256": hashlib.sha256(data).hexdigest()}


def serialise(out, source):
    doc = {"source": "New Mexico Secretary of State, official results of the 2023 and 2025 "
                     "regular local elections, and the proclamation of the 2025 regular local election",
           "resultsUrl": {e["year"]: cs.RESULTS_PAGE % e["eid"] for e in source["elections"]},
           "proclamationUrl": PROCLAMATION,
           "read": source["read"], "districts": out}
    return (json.dumps(doc, ensure_ascii=False, indent=1, sort_keys=True) + "\n").encode("utf-8")


def floors(out):
    named = sum(1 for v in out.values() if v["members"])
    members = sum(len(v["members"]) for v in out.values())
    if named < MIN_NAMED_BOARDS:
        fail("only %d boards name a member (floor %d)" % (named, MIN_NAMED_BOARDS))
    if members < MIN_MEMBERS:
        fail("only %d members named (floor %d)" % (members, MIN_MEMBERS))


def run_build(today):
    stale = check_card()
    if stale:
        fail("; ".join(stale) + " — change the card before building")
    drawn = drawn_boards()
    unknown = set(BALLOT_2025) - set(drawn)
    if unknown:
        fail("BALLOT_2025 names boards the map does not draw: %r" % sorted(unknown))
    source = {"read": today, "elections": []}
    for year, eid, recount, name, date in cs.ELECTIONS:
        text = cs.fetch(eid)
        rec = cs.fetch(recount)
        source["elections"].append({
            "year": year, "eid": eid, "recountEid": recount, "name": name, "date": date,
            "sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
            "rows": special_rows(text, year), "recount": special_rows(rec, year)})
    out = build_from(source, drawn)
    floors(out)
    data = serialise(out, source)
    with open(OUT, "wb") as fh:
        fh.write(data)
    rec = record_for(source, out, data)
    with open(SOURCE, "w", encoding="utf-8") as fh:
        json.dump({"record": rec, "elections": source["elections"]}, fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    print("wrote %s: %d boards, %d name members, %d members"
          % (os.path.relpath(OUT, REPO), rec["boards"], rec["named"], rec["members"]))


def run_check():
    stale = check_card()
    if stale:
        fail("; ".join(stale))
    with open(SOURCE, encoding="utf-8") as fh:
        saved = json.load(fh)
    source = {"read": saved["record"]["read"], "elections": saved["elections"]}
    out = build_from(source, drawn_boards())
    floors(out)
    data = serialise(out, source)
    with open(OUT, "rb") as fh:
        shipped = fh.read()
    if shipped != data:
        fail("%s is not what the saved results build; rebuild it" % os.path.relpath(OUT, REPO))
    rec = record_for(source, out, data)
    if rec != saved["record"]:
        fail("the record no longer describes the file; rebuild it")
    print("%s --check: OK — %d boards, %d name members, %d members, read %s"
          % (LABEL, rec["boards"], rec["named"], rec["members"], rec["read"]))


def run_watch():
    with open(SOURCE, encoding="utf-8") as fh:
        saved = json.load(fh)
    changed = []
    for e in saved["elections"]:
        if special_rows(cs.fetch(e["recountEid"]), e["year"]) != e["recount"] or \
                special_rows(cs.fetch(e["eid"]), e["year"]) != e["rows"]:
            changed.append(e["name"])
    if changed:
        print("changed: " + ", ".join(changed))
        raise SystemExit(1)
    print("%s --watch: the special district races are unchanged" % LABEL)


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
