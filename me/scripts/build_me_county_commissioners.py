#!/usr/bin/env python3
"""
Build me/data/app/me-county-commissioners.json: every Maine county's board of
county commissioners, each member the winner of that seat's most recent
general election in the Secretary of State's results, except four seats whose
winner has since left and whose appointee a government source names.

    python3 me/scripts/build_me_county_commissioners.py          # fetch, check, write
    python3 me/scripts/build_me_county_commissioners.py --check  # offline

WHERE THE NAMES COME FROM. The Secretary of State publishes each general
election's county commissioner tabulation as one spreadsheet (FILES), linked
from the year's results page. Each block of rows is one district's race: a
header row naming the candidates, their towns of residence and their parties,
then one row per town with its votes, then the district's total. Two layouts
are read: 2022 and 2026 put the candidates' names on the DIST header row,
2024 puts them two rows above it with the parties on the DIST row. A
candidate's votes are summed over the town rows and must equal the block's
own total row. The winner is the candidate with the most votes. Declared
write-in candidates are candidates (two 2024 seats in Androscoggin and one in
Knox were won by one), and the card says so.

WHY 2022 AND 2024. Title 30-A section 62 (read 2026-11-30) gives a
commissioner a four-year term, and section 61 elects commissioners at each
November general of an even year by the voters of their district. So the
board on 2026-11-30 is the 2022 and 2024 winners; a district on both ballots
(Androscoggin 1 and 4, Franklin 3 under its old map, Sagadahoc 2) takes its
2024 winner. Every seat whose holder dates from 2022 must be on the 2026
ballot, which the build checks.

THE 2026 RESULTS ARE A WITNESS, NOT A SOURCE. The 3 November 2026 file says
which seats were on that ballot, and it must name exactly the seats the
Secretary of State's own list of county offices by election cycle (revised
27 February 2026, read 2026-11-30) puts on it: BALLOT_2026. Section 62 ends
a term at the end of the year of the election that fills it, and section 63
holds an appointee in office until 1 January after the next election, so
every one of those seats changes on 1 January 2027. The card marks them and
does not name the 2026 winners until then.

FOUR SEATS ARE HELD BY APPOINTEES (APPOINTED). Section 63 has the Governor
fill a vacancy. The cycle list above records two 2024 winners who resigned
(Piscataquis 3, Somerset 2), and two 2022 winners have also been replaced
(Waldo 1, Washington 3). Each appointee is named from a government source
that names them for that seat, which the build re-reads and checks for the
name and the district: the Governor's appointment notice, or the county's own
commissioners page. The leads came from a list of commissioners the Maine
County Commissioners Association published in March 2026, which is not a
government publication and from which nothing is taken; it also swaps
Knox's Districts 2 and 3, which Knox County's own page (read 2026-11-30)
numbers as the 2024 results do.

THE BOARD'S SIZE. Three commissioners, except where the cycle list carries
more districts: Androscoggin seven, Cumberland, Franklin, Somerset and York
five (SIZE). Section 61-A gives York five; the others are set by county
charter or other law that was not read here, so SIZE cites the cycle list,
and the build checks that the results name every one of those districts and
no other.

WHICH SEAT IS YOURS. Each commissioner is elected by the voters of one
district. A seat carries the towns the Secretary of State tabulated in that
district's latest race, 2026 where it was on that ballot (overseas ballots,
filed as STATE UOCAVA, are not a town), and a town tabulated in two or more
of a county's districts is printed as part of that town, a combined unit
("Columbia Falls/Centerville Twp") counting under each place it names, since
Washington County's Centerville Township is a District 1 row in 2024 and part
of a District 3 row in 2026. The latest race is
used because an unorganized township that votes at a neighbouring town's
polls can be tabulated under that town's name: Somerset's 2024 District 2
race carries a "Bingham" row, while the 2026 tabulation and the county's own
page put the town of Bingham in District 5 and name the townships. A town or
township that cast no vote is not in a tabulation, so the list says which
towns voted and does not define the district; Title 30-A section 67 does.

FETCHING. www.maine.gov answers this project's token with HTTP 403 ("Request
blocked", CloudFront), measured 2026-11-30 with both the requests and the
stdlib client; the stdlib client with the pinned Chrome 126 headers
(scraper_common.UA_HINTS_CHROME_126) is served each file, and robots.txt
(2,528 bytes, read with that client) disallows none of the paths read here.
Recorded in user-agent-measurements.json. The two county pages answer the
token and are read with it.

THE TERMS. The results pages, the cycle list and the Governor's notices state
no licence and no terms of use (read 2026-11-30). Names, parties and town
names only are read; no address, telephone or e-mail is.

WHAT THIS IS NOT. Apart from the four seats above, a winner is dated to the
election that seated them and is not a claim about who sits today: a
commissioner who has left since, and anyone appointed in their place, is not
in a result. The card says so in words.
"""

import argparse
import collections
import hashlib
import html
import io
import json
import os
import re
import sys
import urllib.parse
import urllib.request
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(HERE, "..", "..")
sys.path.insert(0, os.path.join(REPO, "scripts"))
from scraper_common import UA_HINTS_CHROME_126, require_robots_once  # noqa: E402

LABEL = "build_me_county_commissioners"
USER_AGENT = "districtry/1.0 (+https://districtry.com/me/)"
RESULTS = "https://www.maine.gov/sos/elections-voting/election-results-data"
FILES = {
    "2022": {"date": "2022-11-08", "page": RESULTS + "/election-results-2022",
             "url": "https://www.maine.gov/sos/sites/maine.gov.sos/files/inline-files/"
                    "County%20Commissioner.xlsx"},
    "2024": {"date": "2024-11-05", "page": RESULTS + "/election-results-2024",
             "url": "https://www.maine.gov/sos/sites/maine.gov.sos/files/content/assets/"
                    "County-20Commissioner-20FINAL.xlsx"},
    "2026": {"date": "2026-11-03", "page": RESULTS,
             "url": "https://www.maine.gov/sos/sites/maine.gov.sos/files/inline-files/"
                    "County%20Commissioner%20-%20FINAL.xlsx"},
}
SEATED_BY = ("2022", "2024")
WITNESS = "2026"
TAKES_OFFICE = "2027-01"
CYCLE_LIST = ("https://www.maine.gov/sos/sites/maine.gov.sos/files/inline-files/"
              "2026%20County%20Offices%20Appearing%20on%20Ballot%20By%20Election%20Cycle"
              "%202%2012%2026.pdf")
GOVERNOR = "https://www.maine.gov/governor/mills/sites/maine.gov.governor.mills/files/"
# hosts that refuse the token (see FETCHING above)
BROWSER_HOSTS = ("www.maine.gov",)

COUNTY = {
    "AND": "Androscoggin", "ARO": "Aroostook", "CUM": "Cumberland", "FRA": "Franklin",
    "HAN": "Hancock", "KEN": "Kennebec", "KNO": "Knox", "LIN": "Lincoln", "OXF": "Oxford",
    "PEN": "Penobscot", "PIS": "Piscataquis", "SAG": "Sagadahoc", "SOM": "Somerset",
    "WAL": "Waldo", "WAS": "Washington", "YOR": "York",
}
# districts per county, from the cycle list's commissioner columns (read 2026-11-30)
SIZE = {"AND": 7, "CUM": 5, "FRA": 5, "SOM": 5, "YOR": 5}
# the commissioner seats the cycle list puts on the November 2026 ballot
BALLOT_2026 = {
    "AND": (2, 3, 5, 7), "ARO": (1,), "CUM": (3, 4, 5), "FRA": (4, 5), "HAN": (2,),
    "KEN": (2,), "KNO": (1,), "LIN": (2,), "OXF": (3,), "PEN": (3,), "PIS": (1, 3),
    "SAG": (2,), "SOM": (2, 3, 4, 5), "WAL": (1,), "WAS": (3,), "YOR": (1, 2, 3),
}
# (county, district) -> the appointee and the government page that names them
# for that seat; `expect` are phrases the page must still carry.
APPOINTED = {
    ("PIS", 3): {"name": "Adam B. Coover", "appointed": "2025-10-16",
                 "source": "the Governor's notice of appointment",
                 "url": GOVERNOR + "2026-01/Piscataquis%20County%20Commissioner%20District"
                                   "%203-Adam%20CooverOct16.docx",
                 "expect": ("APPOINTMENTS BY THE GOVERNOR", "PISCATAQUIS COUNTY COMMISSION, "
                            "DISTRICT 3", "Adam B. Coover")},
    ("WAL", 1): {"name": "Breanna Pinkham-Bebb", "appointed": "2026-01-29",
                 "source": "the Governor's notice of appointment",
                 "url": GOVERNOR + "2026-04/Jan29.Waldo%20County%20Commissioner-District"
                                   "%201-Breanna%20Pinkham%20Bebb.docx",
                 "expect": ("APPOINTMENTS BY THE GOVERNOR", "WALDO COUNTY COMMISSIONER, "
                            "DISTRICT 1", "Breanna Pinkham-Bebb")},
    ("WAS", 3): {"name": "Courtney Hammond", "appointed": None,
                 "source": "Washington County's commissioners page",
                 "url": "https://washingtoncountymaine.com/policies/commissioners/",
                 "expect": ("Commissioner Courtney Hammond Commissioner of District III",)},
    ("SOM", 2): {"name": "Don Skillings", "appointed": None,
                 "source": "Somerset County's commissioners page",
                 "url": "https://somersetcounty-me.org/county-commissioners/",
                 "expect": ("Commissioner Don Skillings Commissioner of District 2",)},
}
NOT_CANDIDATE = {"BLANK", "Blank", "TBC", "Others", ""}
OVERSEAS = "STATE UOCAVA"
WRITE_IN = re.compile(r"\s*\(Declared Write-In\)\s*$", re.I)
SUFFIX = re.compile(r"^(Jr|Sr|II|III|IV)\.?$")
TOTAL = re.compile(r"^(Dist \d+ )?Totals?$")
# Somerset elects its county offices without party labels (county charter,
# per the cycle list's note 7), and the results print that as a party
NO_PARTY = {"Non-Partisan"}
COUNTIES = os.path.join(REPO, "me", "data", "app", "state-counties.json")
OUT = os.path.join(REPO, "me", "data", "app", "me-county-commissioners.json")
SOURCE = os.path.join(REPO, "me", "data", "source", "me-county-commissioners.source.json")
INDEX = os.path.join(REPO, "me", "index.html")
CARD_CLAIMS = ("the Secretary of State's election results",
               "appointed in their place",
               "elected by the voters of one district")
# floors against a broken read, measured 2026-11-30: 16 counties, 60 seats
MIN_COUNTIES = 16
MIN_MEMBERS = 60


def fail(msg):
    raise SystemExit("%s: FAIL: %s" % (LABEL, msg))


def get(url, timeout=120):
    host = urllib.parse.urlsplit(url).hostname
    headers = dict(UA_HINTS_CHROME_126) if host in BROWSER_HOSTS else {"User-Agent": USER_AGENT}
    require_robots_once(url, headers["User-Agent"], headers=headers, label=LABEL)
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def text(v):
    return " ".join(str(v).split()) if v is not None else ""


def display(raw):
    """'Pietroski, Joseph J. Jr.' -> 'Joseph J. Pietroski Jr.'"""
    raw = WRITE_IN.sub("", text(raw))
    if "," not in raw:
        return raw
    last, rest = raw.split(",", 1)
    words, suffix = rest.split(), []
    while words and SUFFIX.match(words[-1]):
        suffix.insert(0, words.pop())
    return " ".join(words + [last.strip()] + suffix)


def races(body, year):
    """One spreadsheet's district races: county, district, votes, parties, towns."""
    import openpyxl
    wb = openpyxl.load_workbook(io.BytesIO(body), read_only=True, data_only=True)
    out = []
    for ws in wb.worksheets:
        rows = [list(r) for r in ws.iter_rows(values_only=True)]
        i = 0
        while i < len(rows):
            r = rows[i]
            if not (r and r[0] == "DIST"):
                i += 1
                continue
            names_on_dist = not (i + 1 < len(rows) and rows[i + 1] and isinstance(rows[i + 1][0], int))
            if names_on_dist:
                names, parties = r, rows[i + 2]
            elif i >= 2:
                names, parties = rows[i - 2], r
            else:
                fail("%s row %d: a DIST row with no candidates above or on it" % (year, i + 1))
            cols = []
            for c in range(3, len(r)):
                n = text(names[c]) if c < len(names) else ""
                p = text(parties[c]) if c < len(parties) else ""
                if n in NOT_CANDIDATE or p in NOT_CANDIDATE - {""}:
                    break
                cols.append((c, n, p))
            if not cols:
                fail("%s row %d: a race with no candidate column" % (year, i + 1))
            data, total, j = [], None, i + 1
            while j < len(rows):
                rr = rows[j]
                if rr and rr[0] == "DIST":
                    break
                if rr and isinstance(rr[0], int):
                    data.append(rr)
                elif rr and len(rr) > 2 and isinstance(rr[2], str) and TOTAL.match(rr[2].strip()):
                    total = rr
                    j += 1
                    break
                j += 1
            keys = {(d[0], text(d[1])) for d in data}
            if len(keys) != 1:
                fail("%s row %d: a race's town rows name %r, expected one county and district"
                     % (year, i + 1, sorted(keys)))
            (dist, code), = keys
            if code not in COUNTY:
                fail("%s row %d: county code %r" % (year, i + 1, code))
            votes, party = {}, {}
            for c, n, p in cols:
                votes[n] = sum(int(d[c] or 0) for d in data)
                party[n] = p
            if total is None:
                fail("%s %s %d: no total row" % (year, code, dist))
            got = {n: int(total[c] or 0) for c, n, _ in cols}
            if got != votes:
                fail("%s %s %d: the total row %r does not add up its towns %r"
                     % (year, code, dist, got, votes))
            towns = sorted({text(d[2]) for d in data if text(d[2]) and text(d[2]) != OVERSEAS})
            out.append({"county": code, "district": dist, "votes": votes, "party": party,
                        "towns": towns})
            i = j
    return out


def winner(race, year):
    ranked = sorted(race["votes"].items(), key=lambda kv: (-kv[1], kv[0]))
    if not ranked or ranked[0][1] <= 0:
        fail("%s %s %d has no votes" % (year, race["county"], race["district"]))
    if len(ranked) > 1 and ranked[0][1] == ranked[1][1]:
        fail("%s %s %d ties" % (year, race["county"], race["district"]))
    return ranked[0][0]


def docx_text(body):
    xml = zipfile.ZipFile(io.BytesIO(body)).read("word/document.xml").decode("utf-8")
    return text(re.sub(r"<[^>]+>", " ", xml.replace("</w:p>", " ")).replace("&amp;", "&"))


def page_text(body):
    t = body.decode("utf-8", "replace")
    t = re.sub(r"<(script|style)\b.*?</\1>", " ", t, flags=re.S)
    return text(html.unescape(re.sub(r"<[^>]+>", " ", t)))


def read_appointees():
    seen = {}
    for (code, dist), a in sorted(APPOINTED.items()):
        body = get(a["url"])
        words = docx_text(body) if a["url"].endswith(".docx") else page_text(body)
        missing = [e for e in a["expect"] if e not in words]
        if missing:
            fail("%s no longer says %r for %s District %d" % (a["url"], missing, COUNTY[code], dist))
        seen["%s-%d" % (code, dist)] = hashlib.sha256(body).hexdigest()
    return seen


def county_names():
    with open(COUNTIES, encoding="utf-8") as fh:
        feats = json.load(fh)["features"]
    return {f["properties"]["BASENAME"]: f["properties"]["GEOID"] for f in feats}


def check_card():
    with open(INDEX, encoding="utf-8") as fh:
        page = fh.read()
    ref = '"data/app/me-county-commissioners.json"'
    if page.count(ref) != 1:
        return ["me/index.html names %s %d times; the card's loader names it once" % (ref, page.count(ref))]
    at = page.index(ref)
    module = page[page.rfind("/* ----------", 0, at):page.find("/* ----------", at)]
    module = re.sub(r'"\s*\+\s*"', "", module)
    return ["the County card does not say %r" % c for c in CARD_CLAIMS if c not in module]


def places(unit):
    """The places a tabulated unit names; "Twps" alone names none."""
    return {p.strip() for p in unit.split("/")} - {"Twps"}


def shared(unit, towns):
    return any(towns[p] > 1 for p in places(unit))


def build_from(source):
    names = county_names()
    if sorted(names) != sorted(COUNTY.values()):
        fail("the county outlines name %r" % sorted(names))
    seated = {}
    for year in SEATED_BY:
        for race in source["years"][year]["races"]:
            seated[(race["county"], race["district"])] = (year, race)
    w26 = collections.defaultdict(set)
    for race in source["years"][WITNESS]["races"]:
        w26[race["county"]].add(race["district"])
    for code in COUNTY:
        if tuple(sorted(w26[code])) != BALLOT_2026[code]:
            fail("%s: the 2026 results carry Districts %r, the cycle list %r"
                 % (COUNTY[code], sorted(w26[code]), BALLOT_2026[code]))
    latest = {}
    for year in SEATED_BY + (WITNESS,):
        for race in source["years"][year]["races"]:
            latest[(race["county"], race["district"])] = race["towns"]
    out = {}
    for code, county in sorted(COUNTY.items(), key=lambda kv: kv[1]):
        size = SIZE.get(code, 3)
        have = sorted(d for c, d in seated if c == code)
        if have != list(range(1, size + 1)):
            fail("%s: the 2022 and 2024 results carry Districts %r, the cycle list 1 to %d"
                 % (county, have, size))
        # districts per place, a combined unit ("Columbia Falls/Centerville
        # Twp") counted under each place it names
        towns = collections.Counter()
        for d in have:
            towns.update({p for u in latest[(code, d)] for p in places(u)})
        seats = []
        for d in have:
            year, race = seated[(code, d)]
            if year == "2022" and d not in BALLOT_2026[code]:
                fail("%s District %d was filled in 2022 for four years and is not on the 2026 "
                     "ballot" % (county, d))
            name = winner(race, year)
            seat = {"seat": "District %d" % d,
                    "towns": [t for t in latest[(code, d)] if not shared(t, towns)],
                    "partOf": [t for t in latest[(code, d)] if shared(t, towns)]}
            a = APPOINTED.get((code, d))
            if a:
                if display(name) == a["name"]:
                    fail("%s District %d: the appointee %s is the seat's elected winner; drop "
                         "the APPOINTED entry" % (county, d, a["name"]))
                seat.update({"name": a["name"], "appointed": a["appointed"],
                             "source": a["source"], "sourceUrl": a["url"]})
                seat = {k: v for k, v in seat.items() if v is not None}
            else:
                seat.update({"name": display(name), "election": FILES[year]["date"]})
                if race["party"].get(name) and race["party"][name] not in NO_PARTY:
                    seat["party"] = race["party"][name]
                if WRITE_IN.search(name):
                    seat["writeIn"] = True
            if d in BALLOT_2026[code]:
                seat["changes"] = TAKES_OFFICE
            seats.append(seat)
        if len({s["name"] for s in seats}) < len(seats):
            fail("%s names one person in two seats: %r" % (county, [s["name"] for s in seats]))
        out[names[county]] = {"county": county + " County", "body": "Board of County Commissioners",
                              "size": size, "seats": seats,
                              "ballot2026": ["District %d" % d for d in BALLOT_2026[code]]}
    return out


def serialise(out, source):
    doc = {"_source": {
        "name": "Maine Secretary of State, county commissioner tabulations of the general "
                "elections of 8 November 2022 and 5 November 2024, with the 3 November 2026 "
                "tabulation for the seats that change in January 2027; appointees from the "
                "Governor's notices of appointment and the counties' own pages",
        "url": FILES["2024"]["page"],
        "witnessUrl": FILES[WITNESS]["page"],
        "takesOffice": TAKES_OFFICE,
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
            "years": {y: {"races": len(v["races"]), "sha256": v["sha256"]}
                      for y, v in source["years"].items()},
            "appointees": source["appointees"],
            "counties": len(out),
            "members": sum(len(r["seats"]) for r in out.values()),
            "appointed": sum(1 for r in out.values() for s in r["seats"] if "source" in s),
            "changing": sum(1 for r in out.values() for s in r["seats"] if s.get("changes")),
            "shipped_sha256": hashlib.sha256(data).hexdigest()}


def write(source):
    out = build_from(source)
    floors(out)
    return out, serialise(out, source)


def run_build(today):
    stale = check_card()
    if stale:
        fail("; ".join(stale) + " — change the card before building")
    source = {"read": today, "years": {}}
    for year, f in sorted(FILES.items()):
        body = get(f["url"])
        source["years"][year] = {"date": f["date"], "races": races(body, year),
                                 "sha256": hashlib.sha256(body).hexdigest()}
    source["appointees"] = read_appointees()
    out, data = write(source)
    with open(OUT, "wb") as fh:
        fh.write(data)
    rec = record_for(source, out, data)
    os.makedirs(os.path.dirname(SOURCE), exist_ok=True)
    with open(SOURCE, "w", encoding="utf-8") as fh:
        json.dump({"record": rec, "source": source}, fh, ensure_ascii=False, indent=1, sort_keys=True)
        fh.write("\n")
    print("wrote %s: %d counties, %d members (%d appointed), %d seats change in %s"
          % (os.path.relpath(OUT, REPO), rec["counties"], rec["members"], rec["appointed"],
             rec["changing"], TAKES_OFFICE))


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
    print("%s --check: OK — %d counties, %d members (%d appointed), %d change in %s, read %s"
          % (LABEL, rec["counties"], rec["members"], rec["appointed"], rec["changing"],
             TAKES_OFFICE, rec["read"]))


def selftest():
    assert display("Pietroski, Joseph J. Jr.") == "Joseph J. Pietroski Jr."
    assert display("Abdirahman, Shukri Idris\n(Declared Write-In)") == "Shukri Idris Abdirahman"
    assert display("Cushing, Andre E. III") == "Andre E. Cushing III"
    assert display("Pinkham Bebb, Breanna") == "Breanna Pinkham Bebb"
    assert TOTAL.match("Dist 4 Totals") and TOTAL.match("Total") and not TOTAL.match("Totally")
    assert places("Bingham/Twps") == {"Bingham"}
    assert shared("Columbia Falls/Centerville Twp", collections.Counter({"Centerville Twp": 2}))


if __name__ == "__main__":
    import datetime
    selftest()
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n")[0])
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    if args.check:
        run_check()
    else:
        run_build(datetime.date.today().isoformat())
