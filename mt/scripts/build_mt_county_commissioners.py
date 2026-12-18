#!/usr/bin/env python3
"""
Build mt/data/app/mt-county-commissioners.json: every Montana county's board
of county commissioners, each member the winner of that seat's most recent
general election, from the Secretary of State's election results.

    python3 mt/scripts/build_mt_county_commissioners.py              # fetch, check, write
    python3 mt/scripts/build_mt_county_commissioners.py --pages DIR  # the same, from saved pages
    python3 mt/scripts/build_mt_county_commissioners.py --check      # offline
    python3 mt/scripts/build_mt_county_commissioners.py --appointees # re-read only APPOINTED's pages

WHERE THE NAMES COME FROM. The Secretary of State's election results site
(electionresults.mt.gov; no robots.txt, HTTP 404, read 2026-11-30 with the
districtry token) keeps every general election since 2010 and shows each
county's contests on one page, ResultsSW.aspx?type=CTYALL&cty=NN&eid=EID, the
address its own "Results By County" list links. The county commissioner
races of the 2020, 2022 and 2024 generals are read from those pages; each
contest is one seat, and its winner is the candidate with the most votes.
The 2026 general is the site's current election and has no eid of its own
yet, so its pages are read without one and the build checks that each says
3 November 2026. When the site moves on to another election, that check
fails and WITNESS needs the 2026 general's eid.

WHY 2020, 2022 AND 2024. Montana Code Annotated 7-4-2105 (read 2026-11-30):
a commissioner's term is 6 years unless a county's own plan of government
says otherwise, and a commissioner takes office at 12:01 a.m. on January 1
after the election. So a three-member board elects one seat at each general,
and each seat's most recent election falls in 2020, 2022 or 2024. A seat on
two of those ballots (a race to finish a term, under 7-4-2106) takes the
later winner.

THE 2026 RESULTS SAY WHICH SEATS CHANGE. A seat on the 3 November 2026
ballot for a full term changes hands on 1 January 2027; it is marked
`changes`, and the card says the member elected then takes office that day
and does not yet name them. A seat on the 2026 ballot to finish a term is
different: 7-4-2106(2) has the appointee hold office only until the next
general election, so whoever sits there now was appointed after the earlier
winner left, and no result names the appointee. That seat names the 2026
winner, marked `finish`, as the person elected to finish the term; it does
not say on what day they took the seat.

WHO VOTES FOR EACH SEAT. Under 7-4-2104 (read 2026-11-30) a commissioner must
live in the district, but the election is submitted to the entire county
unless the county's own plan of government or a court order says otherwise.
The build measures it: a race the whole county votes in draws more than half
as many votes as the county's largest federal or statewide race (the
largest of its races for President, United States Senator or
Representative, Governor, Secretary of State, Attorney General and State
Auditor; a multi-seat race such as a study commission counts each ballot
several times and is no measure), and a race one of several districts votes
in cannot. A county whose races all draw more than half is
`countywide` and the card says all its commissioners represent every point
in it; one whose races all draw less is `byDistrict`, and the card says so
and that no map of its districts is drawn here (gap
mt-commission-district-maps). A county with some of each stops the build.

BUTTE-SILVER BOW IS LEFT OUT. Its Council of Commissioners is named on the
City Council District layer from the city and county's own directory
(mt/scripts/build_mt_city_councils.py); the County card points there.

SEATS TOLD APART BY ELECTION (BY_ELECTION). Three counties' results do not
name each seat by a district that holds from one election to the next:
Powder River's name no district at all; Glacier's name District 2 in 2020,
again in 2024 and again in 2026; Petroleum's name District 3 in 2020 and in
2024 and District 2 in 2026 (all read 2026-11-30). Each of their races drew
more than half the county's ballots, so every commissioner is elected by the
whole county. Each seat is shown as "Commissioner", told apart by the
general that filled it: one full-term race at each of 2020, 2022 and 2024,
and the 2026 full-term race is the 2020 seat's (6-year terms, 7-4-2105). The
card names no district for them (`districts` false).

TREASURE COUNTY IN 2024 (FALLBACK). The site answers its page for Treasure
County in the 2024 general with its error page (measured twice, 2026-11-30),
so those races are read from the 2024 precinct-by-precinct workbook the
Secretary of State's results page links, summed over its precincts. The app
file names the workbook under `_source.workbook`, and the county page cites it.

A 2026 PAGE WITH NO COUNTY RACES. Meagher's and Roosevelt's 2026 pages carry
no county race of any kind (no sheriff, clerk or commissioner; read
2026-11-30), which says the state's results do not carry their county
ballots, not that no seat was up. Their `ballot2026` is null and the card
says it cannot tell which seats change. A 2026 page with commissioner races
and no other county race stops the build.

ANACONDA-DEER LODGE (BODY). A consolidated city and county with five
commissioners elected by district; its results name the seats "County
Commissioner District N", so its body is "County Commissioners" and the card
claims no more than that.

THE TERMS. The results site states no licence and no terms of use (read
2026-11-30). Names, party and votes only are read.

NAMES. The site prints names in capitals. They are shown in ordinary case
(`display`): Mc gets a second capital, suffixes Jr, Sr, II, III and IV keep
their form, and anything in quotes or brackets is cased the same way. A
surname that may carry a second capital the site cannot show (MacX, DeX,
LaX, VanX and the like) stops the build unless SPELLING gives the name as the
county's own page writes it, or PLAIN lists it as an ordinary one-capital
word. SPELLING also carries names the results run together: Big Horn
County's page writes George Real Bird III and Lawrence Pete Big Hair, which
the results print as REALBIRD and BIGHAIR.

FIVE SEATS ARE HELD BY APPOINTEES (APPOINTED). No state office publishes a
county commission appointment. Each county's own website, from the list the
Montana Association of Counties links (www.mtcounties.org/counties/
county-websites/), was read on 2026-12-06 with the districtry token, and its
names compared with the results. Five pages name someone else in a seat whose
winner is in the results, and say which seat: Yellowstone District 1,
Daniels District 1, Lincoln District 2 and Anaconda-Deer Lodge District 4 by
number, and Lake's by naming the commissioners of its other two districts,
who are the results' District 1 and District 3. Those appointees are named
from the county's page, which the build re-reads (scripts/county_appointees.py).
NOT SETTLED, and left as the results give them: Golden Valley's page lists
Russ Pearce and not Nora Isabel Melius, and gives Tony Schaff District One
where the 2024 results give him District 3; Hill's page lists Douglas
Kaercher and Perry Atchison, no district for either, and dates Sheri
Williams's service 2023 to 2026. NOT READ: Chouteau and Prairie (a managed
challenge), Dawson (its robots.txt disallows every path), Musselshell and
Powell (HTTP 403), Toole (no connection), Phillips and Wibaux (no site in
the list); Glacier, Madison, Sheridan, Sweet Grass and Teton's pages name no
commissioner in their text.

WHAT THIS IS NOT. Apart from the seats above, a winner is dated to the
election that seated them and is not a claim about who sits today: a
commissioner who has resigned or died since, and anyone appointed in their
place, is not in any result. The card says so in words.
"""

import argparse
import hashlib
import html
import json
import os
import re
import sys
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(HERE, "..", "..")
sys.path.insert(0, os.path.join(REPO, "scripts"))
from scraper_common import UA_HEADERS_ROSTER_BOT, UA_ROSTER_BOT, require_robots_once  # noqa: E402
import county_appointees as ca  # noqa: E402

LABEL = "build_mt_county_commissioners"
PAGE = "https://electionresults.mt.gov/ResultsSW.aspx?type=CTYALL&cty=%02d%s&map=CTY"
SITE = "https://electionresults.mt.gov/ResultsList.aspx"
# (year, eid, ISO date, the date the page itself prints)
SEATED_BY = (("2020", "19", "2020-11-03", "11/3/2020"),
             ("2022", "22", "2022-11-08", "11/8/2022"),
             ("2024", "450002785", "2024-11-05", "11/5/2024"))
WITNESS = ("2026", "", "2026-11-03", "11/3/2026")
TAKES_OFFICE = "2027-01-01"
COUNTIES = os.path.join(REPO, "mt", "data", "app", "state-counties.json")
OUT = os.path.join(REPO, "mt", "data", "app", "mt-county-commissioners.json")
SOURCE = os.path.join(REPO, "mt", "data", "source", "mt-county-commissioners.source.json")
INDEX = os.path.join(REPO, "mt", "index.html")
CARD_CLAIMS = ("the Secretary of State's election results",
               "appointed in their place",
               "elected by the whole county",
               "A seat marked appointed")
# the client the county pages below were read with on 2026-12-06
PAGE_UA = "districtry/1.0 (+https://districtry.com/mt/)"
COUNTY_SITE = "the county's own website"
# (county, seat) -> the appointee and the county page naming them (see the docstring)
APPOINTED = {
    ("Yellowstone", "District 1"): {
        "name": "Chris White", "replaces": "John Ostlund", "appointed": None,
        "source": COUNTY_SITE, "url": "https://www.yellowstonecountymt.gov/Commissioners/",
        "expect": ("District No. 1 Chris White",)},
    ("Daniels", "District 1"): {
        "name": "Michel Thievin", "replaces": "L Lee Humbert", "appointed": None,
        "source": COUNTY_SITE, "url": "https://www.danielscountymt.gov/commissioners",
        "expect": ("District 1: Michel Thievin",)},
    ("Lincoln", "District 2"): {
        "name": "John Boyke", "replaces": "Jim C. Hammons", "appointed": None,
        "source": COUNTY_SITE, "url": "https://lincolncountymt.us/commissioners-home/",
        "expect": ("Dr. John Boyke, Ph. D. – Commissioner District 2",)},
    ("Deer Lodge", "District 4"): {
        "name": "Paul Smith", "replaces": "Tom Gallagher", "appointed": "2024-09-11",
        "source": COUNTY_SITE, "url": "https://www.adlc.us/207/County-Commission",
        "expect": ("Paul Smith, District 4 Commissioner September 11, 2024 - December 31, 2026",)},
    ("Lake", "District 2"): {
        "name": "Christopher Adler", "replaces": "Stephen Stanley", "appointed": None,
        "source": COUNTY_SITE, "url": "https://www.lakemt.gov/188/Board-of-Lake-County-Commissioners",
        "expect": ("Currently, Bill Barron represents the North District, Gale Decker the Middle "
                   "District, and Christopher Adler the South District",)},
}
# the site's county numbers, as its own Results By County list names them (read 2026-11-30)
COUNTY = ("Beaverhead", "Big Horn", "Blaine", "Broadwater", "Carbon", "Carter", "Cascade",
          "Chouteau", "Custer", "Daniels", "Dawson", "Deer Lodge", "Fallon", "Fergus",
          "Flathead", "Gallatin", "Garfield", "Glacier", "Golden Valley", "Granite", "Hill",
          "Jefferson", "Judith Basin", "Lake", "Lewis and Clark", "Liberty", "Lincoln",
          "Madison", "McCone", "Meagher", "Mineral", "Missoula", "Musselshell", "Park",
          "Petroleum", "Phillips", "Pondera", "Powder River", "Powell", "Prairie", "Ravalli",
          "Richland", "Roosevelt", "Rosebud", "Sanders", "Sheridan", "Silver Bow",
          "Stillwater", "Sweet Grass", "Teton", "Toole", "Treasure", "Valley", "Wheatland",
          "Wibaux", "Yellowstone")
LEFT_OUT = {"Silver Bow"}
# a county page the results site answers with its error page (measured 2026-11-30, twice):
# that county's races are read from the year's precinct-by-precinct workbook instead,
# the file the Secretary of State's results page links as "Precinct by Precinct"
FALLBACK = {("2024", "Treasure"):
            "https://sosmt.gov/docs/32/results/66992/2024_general_precinct_by_precinct"}
# the size of a board other than three, from its own districts in the results
SIZE = {"Deer Lodge": 5}
# a body named other than a board of county commissioners: Anaconda-Deer Lodge is a
# consolidated city and county, and its results name the seats only "County
# Commissioner District N", so the card says no more than that
BODY = {"Deer Lodge": "County Commissioners"}
NO_PARTY = {"Non-Partisan"}
# counties whose seats are told apart by the general that filled them, not by district:
# Powder River's results name no district; Glacier's and Petroleum's name one district
# for two different seats (see the docstring)
BY_ELECTION = {"Powder River", "Glacier", "Petroleum"}
# a name as the county itself writes it, where the results' capitals cannot show it: the
# results print a name -> (the county's spelling, the page it was read on, the day)
BIG_HORN = "https://bighorncountymt.gov/182/Big-Horn-County-Commissioners"
SPELLING = {
    "GEORGE REALBIRD III": ("George Real Bird III", BIG_HORN, "2026-11-30"),
    "LAWRENCE PETE BIGHAIR": ("Lawrence Pete Big Hair", BIG_HORN, "2026-11-30"),
    "LARRY VANDERSLOOT": ("Larry Vandersloot", BIG_HORN, "2026-11-30"),
}
# surnames that begin like DeX or DuX and are written with one capital: ordinary words,
# not names the results could be hiding a second capital in
PLAIN = {"DECKER", "DELLWO", "DEVLIN", "DINSTEL", "DUNBAR", "DURAM"}
MIN_COUNTIES = 55
MIN_MEMBERS = 160

BLOCK = re.compile(r'<div class="display-results-box-a">\s*<h1>(.*?)</h1>(.*?)'
                   r'(?=<div class="display-results-box-a">|\Z)', re.S)
CAND = re.compile(r'display-results-box-d">\s*<h1>(.*?)</h1>\s*<h2[^>]*>(.*?)</h2>.*?'
                  r'display-results-box-f">\s*<h1>([\d,]+)</h1>', re.S)
TOTAL = re.compile(r'display-results-box-total">\s*<h2>([\d,]+)</h2>')
DATE = re.compile(r'id="hidElectionDate" value="([^"]*)"')
UNEXPIRED = re.compile(r"\s*-?\s*\(?(?:\d+ YEAR )?UNEXPIRED(?: \d+ YEAR)?(?: TERM)?\)?")
# the races every voter in a county votes in, whose largest total stands for the county's ballots
EVERY_VOTER = re.compile(r"^(?:UNITED STATES SENATOR|UNITED STATES REPRESENTATIVE|PRESIDENT|"
                         r"GOVERNOR|SECRETARY OF STATE|ATTORNEY GENERAL|STATE AUDITOR)\b")
SEAT = re.compile(r"^(?:COUNTY )?COMMISSION(?:ER)?S?\b(.*)$")
# contests whose titles begin like a seat's and are ballot questions or other bodies
NOT_BOARD = re.compile(r"STUDY|RECOMMENDATION|PROPOSAL|OPTION|FORM OF|STRUCTURE|GOVERNMENT")
# a county's own partisan offices, every one of which is elected in 2026: a 2026 page with
# none of them does not carry the county's own races
LOCAL = re.compile(r"\b(?:SHERIFF|COUNTY ATTORNEY|CLERK (?:AND|&) RECORDER|TREASURER|CORONER|"
                   r"ASSESSOR|SUPERINTENDENT OF SCHOOLS|COMMISSIONER)\b")


def fail(msg):
    raise SystemExit("%s: FAIL: %s" % (LABEL, msg))


def get(url, timeout=120):
    require_robots_once(url, UA_ROSTER_BOT, headers=UA_HEADERS_ROSTER_BOT, label=LABEL)
    req = urllib.request.Request(url, headers=dict(UA_HEADERS_ROSTER_BOT))
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def get_page(url, timeout=60):
    require_robots_once(url, PAGE_UA, label=LABEL)
    req = urllib.request.Request(url, headers={"User-Agent": PAGE_UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def clean(s):
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", s)).split())


AT_LARGE = "At large"


def seat_of(title):
    """'COUNTY COMMISSIONER DISTRICT #3 (UNEXPIRED TERM)' -> ('District 3', True); None if
    the contest is not a seat on the board."""
    m = SEAT.match(title)
    if not m or NOT_BOARD.search(title):
        return None
    rest = m.group(1).strip(" -,")
    finish = bool(UNEXPIRED.search(rest))
    rest = UNEXPIRED.sub("", rest).strip(" -,")
    d = re.match(r"^(?:DISTRICT|DIST\.?)\s*(?:NO\.?|#)?\s*([0-9]+|[IVX]+|[A-Z])$", rest) or \
        re.match(r"^#\s*([0-9]+)$", rest) or re.match(r"^([IVX]+)$", rest)
    if d:
        v = d.group(1)
        roman = {"I": 1, "II": 2, "III": 3, "IV": 4, "V": 5}
        if v.isdigit():
            return "District %d" % int(v), finish
        if v in roman:
            return "District %d" % roman[v], finish
        return "District %s" % v, finish
    n = re.match(r"^([A-Z]+(?: END)?)(?: DISTRICT)?$", rest)
    if n:
        return "%s District" % n.group(1).title(), finish
    if not rest:
        return AT_LARGE, finish
    return ("UNREAD", title), finish


def core(title, county):
    """A title without the '<County> County - ' some pages put first, in capitals. Only the
    county's own name is taken off: 'NUMBER OF COUNTY COMMISSIONERS' is a ballot question."""
    names = "|".join(re.escape(n) for n in {county, county.replace(" and ", " & ")})
    return re.sub(r"^(?:%s) County\s*-?\s*" % names, "", title, flags=re.I).upper()


def page_contests(body, want_date, where, county):
    text = body.decode("utf-8", "replace")
    d = DATE.search(text)
    if not d or d.group(1).split(" ")[0] != want_date:
        fail("%s: the page is for the election of %r, not %s" % (where, d and d.group(1), want_date))
    every, local, seats = 0, False, []
    for title, block in BLOCK.findall(text):
        title = clean(title)
        cands = [[clean(n), clean(p), int(v.replace(",", ""))] for n, p, v in CAND.findall(block)]
        t = TOTAL.search(block)
        total = int(t.group(1).replace(",", "")) if t else sum(c[2] for c in cands)
        up = core(title, county)
        if EVERY_VOTER.match(up):
            every = max(every, total)
        if LOCAL.search(up) and "PUBLIC SERVICE" not in up:
            local = True
        s = seat_of(up)
        if s is None:
            continue
        seat, finish = s
        if isinstance(seat, tuple):
            fail("%s: a contest %r that this file does not read" % (where, title))
        seats.append({"title": title, "seat": seat, "finish": finish,
                      "candidates": cands, "total": total})
    if not every:
        fail("%s: no federal or statewide race to measure the county's ballots by" % where)
    return {"everyVoter": every, "local": local, "contests": seats,
            "sha256": hashlib.sha256(body).hexdigest()}


WORKBOOK_PARTY = {"REP": "Republican", "DEM": "Democrat", "LIB": "Libertarian",
                  "IND": "Independent", "NP": "Non-Partisan", "NON": "Non-Partisan"}


def workbook_contests(body, county, where):
    """One county's races from the 2024 precinct-by-precinct workbook, summed over its
    precincts, in the shape page_contests gives."""
    import io
    import openpyxl
    wb = openpyxl.load_workbook(io.BytesIO(body), read_only=True, data_only=True)
    rows = wb[wb.sheetnames[0]].iter_rows(values_only=True)
    head = [str(h or "").strip() for h in next(rows)]
    want = ["County ID", "CountyName", "PrecinctName", "Race Name", "Area", "Last Name",
            "Party", "Votes", "Name On Ballot"]
    if head[:len(want)] != want:
        fail("%s: the workbook's columns are %r, not %r" % (where, head[:len(want)], want))
    races = {}
    for r in rows:
        if str(r[1] or "").strip().upper() != county.upper() or not r[3]:
            continue
        race = races.setdefault(" ".join(str(r[3]).split()), {})
        name = " ".join(str(r[8]).split())
        party = str(r[6] or "").strip()
        if party and party not in WORKBOOK_PARTY:
            party = "?" + party
        got = race.setdefault(name, [name, WORKBOOK_PARTY.get(party, party), 0])
        got[2] += int(r[7] or 0)
    every, local, seats = 0, False, []
    for title, cands in races.items():
        total = sum(c[2] for c in cands.values())
        up = core(title, county)
        if EVERY_VOTER.match(up):
            every = max(every, total)
        if LOCAL.search(up) and "PUBLIC SERVICE" not in up:
            local = True
        s = seat_of(up)
        if s is None:
            continue
        seat, finish = s
        if isinstance(seat, tuple):
            fail("%s: a contest %r that this file does not read" % (where, title))
        if any(c[1].startswith("?") for c in cands.values()):
            fail("%s: %s carries a party code this file does not read" % (where, title))
        seats.append({"title": title, "seat": seat, "finish": finish,
                      "candidates": sorted(cands.values()), "total": total})
    if not every:
        fail("%s: no federal or statewide race to measure the county's ballots by" % where)
    return {"everyVoter": every, "local": local, "contests": seats,
            "sha256": hashlib.sha256(body).hexdigest(), "from": "workbook"}


def read_election(year, eid, iso, printed, pages=None):
    out = {}
    for n, county in enumerate(COUNTY, 1):
        url = PAGE % (n, "&eid=" + eid if eid else "")
        where = "%s %s" % (year, county)
        if (year, county) in FALLBACK:
            if pages:
                with open(os.path.join(pages, year, "workbook.xlsx"), "rb") as fh:
                    body = fh.read()
            else:
                body = get(FALLBACK[(year, county)])
            out[county] = workbook_contests(body, county, where)
        else:
            if pages:
                with open(os.path.join(pages, year, "%02d.html" % n), "rb") as fh:
                    body = fh.read()
            else:
                body = get(url)
                time.sleep(1)
            out[county] = page_contests(body, printed, where, county)
    return out


AMBIGUOUS = re.compile(r"^(MAC|DE|DI|DU|LA|LE|VAN|VON)[A-Z]{3,}$")
SUFFIX = {"JR": "Jr", "SR": "Sr", "II": "II", "III": "III", "IV": "IV"}


def display(name):
    if name in SPELLING:
        return SPELLING[name][0]
    words = []
    for w in name.split():
        pre, body, post = re.match(r"^([\"'(]*)(.*?)([\"').,]*)$", w).groups()
        if body in SUFFIX:
            words.append(pre + SUFFIX[body] + post)
            continue
        parts = []
        for p in re.split(r"([-'.])", body):
            # a letter alone, or letters with no vowel (a nickname of initials, "JV"), stay capitals
            if p in ("-", "'", ".") or len(p) <= 1 or not re.search(r"[AEIOUY]", p):
                parts.append(p)
            elif re.match(r"^MC[A-Z]{2,}$", p):
                parts.append("Mc" + p[2] + p[3:].lower())
            else:
                parts.append(p[0] + p[1:].lower())
        words.append(pre + "".join(parts) + post)
    return " ".join(words)


def surname_problems(name):
    if name in SPELLING:
        return []
    toks = [re.sub(r"[^A-Z'-]", "", w) for w in name.split()]
    toks = [t for t in toks if t and t not in SUFFIX]
    last = toks[-1] if toks else ""
    return [last] if AMBIGUOUS.match(last) and last not in PLAIN else []


def winner(c, where):
    ranked = sorted(c["candidates"], key=lambda x: (-x[2], x[0]))
    if not ranked or ranked[0][2] <= 0:
        fail("%s %s has no votes" % (where, c["seat"]))
    if len(ranked) > 1 and ranked[0][2] == ranked[1][2]:
        fail("%s %s ties" % (where, c["seat"]))
    return ranked[0]


def county_geoids():
    with open(COUNTIES, encoding="utf-8") as fh:
        feats = json.load(fh)["features"]
    names = {f["properties"]["NAME"][:-len(" County")]: f["properties"]["GEOID"] for f in feats}
    if sorted(names) != sorted(COUNTY):
        fail("state-counties.json names %r, the results site %r"
             % (sorted(set(names) ^ set(COUNTY)), "the rest"))
    return names


def seat_key(label):
    m = re.match(r"^District (\d+)$", label)
    return (0, int(m.group(1)), "") if m else (1, 0, label)


def classify(county, races):
    """'countywide' or 'byDistrict', from each race's share of the county's ballots."""
    shares = sorted(share for share, _n in races)
    mid = shares[len(shares) // 2]
    elected = "countywide" if mid > 0.5 else "byDistrict"
    # an unopposed race can fall under half on blank ballots alone; an opposed one cannot
    odd = [(round(share, 2), n) for share, n in races if (share > 0.5) != (mid > 0.5) and n > 1]
    if odd:
        fail("%s County's races draw %r of its federal and statewide races' votes, and the "
             "opposed races %r sit on the other side of half" % (
                 county, [round(x, 2) for x in shares], odd))
    return elected


def by_election(county, source):
    """Seats keyed by the general that filled them, for a county in BY_ELECTION: one full-term
    race at each of 2020, 2022 and 2024, and the 2026 one in the 2020 seat's place."""
    latest = {}
    for year, _eid, iso, _p in SEATED_BY:
        races = source["elections"][year][county]["contests"]
        if len(races) != 1 or races[0]["finish"]:
            fail("%s County is read by election, and its %s results carry %r" % (
                county, year, [c["title"] for c in races]))
        latest["Elected %s" % year] = (iso, races[0], "%s %s County" % (year, county))
    ballot = {}
    for c in source["witness"][county]["contests"]:
        if c["finish"] or ballot:
            fail("%s County is read by election, and its 2026 results carry %r" % (
                county, [x["title"] for x in source["witness"][county]["contests"]]))
        ballot["Elected %s" % SEATED_BY[0][0]] = c
    return latest, ballot


def build_from(source):
    geoids = county_geoids()
    out, problems, applied = {}, [], set()
    for county in COUNTY:
        if county in LEFT_OUT:
            continue
        w = source["witness"][county]
        races = []
        for year, _eid, _iso, _p in SEATED_BY:
            page = source["elections"][year][county]
            races += [(c["total"] / float(page["everyVoter"]), len(c["candidates"]))
                      for c in page["contests"]]
        if not races:
            fail("%s County has no commissioner race in 2020, 2022 or 2024" % county)
        # how the sitting members were elected; the 2026 races are measured on their own,
        # since a county can change how it elects (Chouteau's 2026 race was on two of its
        # nine precincts' ballots, measured 2026-11-30)
        elected = classify(county, races)
        later = [(c["total"] / float(w["everyVoter"]), len(c["candidates"])) for c in w["contests"]]
        elected2026 = classify(county + " (2026)", later) if later else None
        if county in BY_ELECTION:
            latest, ballot = by_election(county, source)
        else:
            latest, ballot = {}, {}
            for year, _eid, iso, _p in SEATED_BY:
                for c in source["elections"][year][county]["contests"]:
                    if c["seat"] == AT_LARGE:
                        fail("%s County's %s race %r names no district" % (county, year, c["title"]))
                    latest[c["seat"]] = (iso, c, "%s %s County" % (year, county))
            for c in w["contests"]:
                if c["seat"] not in latest:
                    fail("%s County's 2026 ballot has %s, which no 2020-2024 race filled"
                         % (county, c["seat"]))
                ballot[c["seat"]] = c
        if len(latest) != SIZE.get(county, 3):
            fail("%s County: the 2020-2024 races fill %d seats %r, and its board has %d" % (
                county, len(latest), sorted(latest), SIZE.get(county, 3)))
        if not w["local"] and w["contests"]:
            fail("%s County's 2026 page has commissioner races and no other county race" % county)
        seats = []
        for label in sorted(latest, key=seat_key):
            iso, c, where = latest[label]
            name, party, _v = winner(c, where)
            b = ballot.get(label)
            if b and b["finish"]:
                name, party, _v = winner(b, "2026 %s County" % county)
                iso = WITNESS[2]
            problems += surname_problems(name)
            seat = {"seat": "Commissioner" if county in BY_ELECTION else label,
                    "name": display(name), "election": iso}
            if party and party not in NO_PARTY:
                seat["party"] = party
            if b and b["finish"]:
                seat["finish"] = True
            elif c["finish"]:
                seat["finished"] = True
            if b and not b["finish"]:
                seat["changes"] = TAKES_OFFICE
            seat = ca.apply(APPOINTED, county, seat, source.get("appointees", {}), fail)
            if "source" in seat:
                applied.add((county, label))
            seats.append(seat)
        if len({s["name"] for s in seats}) < len(seats):
            fail("%s County names one person in two seats: %r" % (county, [s["name"] for s in seats]))
        out[geoids[county]] = {
            "county": county + " County", "body": BODY.get(county, "Board of County Commissioners"),
            "size": len(seats), "elected": elected, "seats": seats,
            "elected2026": elected2026 if elected2026 != elected else None,
            "districts": county not in BY_ELECTION,
            # None: the state's 2026 results do not carry this county's own races
            "ballot2026": (sum(1 for v in ballot.values() if not v["finish"])
                           if w["local"] else None)}
    if problems:
        fail("surnames whose casing the results cannot show; add each name to SPELLING with "
             "the county page that writes it: %r" % sorted(set(problems)))
    ca.unused(APPOINTED, applied, fail)
    return out


def serialise(out, source):
    doc = {"_source": {
        "name": "Montana Secretary of State, election results by county (general elections of "
                "3 November 2020, 8 November 2022 and 5 November 2024), with the 3 November 2026 "
                "general for the seats that change on 1 January 2027",
        "url": SITE,
        "takesOffice": TAKES_OFFICE,
        "read": source["read"],
        "spelling": {v[0]: {"url": v[1], "read": v[2]} for _k, v in sorted(SPELLING.items())},
        # a county whose races for one election were read from its precinct workbook
        "workbook": {county + " County": {"election": iso, "url": url}
                     for (year, county), url in sorted(FALLBACK.items())
                     for (y, _eid, iso, _printed) in SEATED_BY + (WITNESS,) if y == year}}}
    doc.update(out)
    return (json.dumps(doc, ensure_ascii=False, indent=1, sort_keys=True) + "\n").encode("utf-8")


def floors(out):
    members = sum(len(r["seats"]) for r in out.values())
    if len(out) < MIN_COUNTIES:
        fail("only %d counties (floor %d)" % (len(out), MIN_COUNTIES))
    if members < MIN_MEMBERS:
        fail("only %d members named (floor %d)" % (members, MIN_MEMBERS))


def record_for(source, out, data):
    def digest(pages):
        h = hashlib.sha256()
        for county in COUNTY:
            h.update(pages[county]["sha256"].encode())
        return h.hexdigest()
    return {"read": source["read"],
            "elections": {y: digest(p) for y, p in source["elections"].items()},
            "witness": digest(source["witness"]),
            "appointees": source.get("appointees", {}),
            "counties": len(out),
            "members": sum(len(r["seats"]) for r in out.values()),
            "byDistrict": sorted(r["county"] for r in out.values() if r["elected"] == "byDistrict"),
            "changing": sum(1 for r in out.values() for s in r["seats"] if s.get("changes")),
            "finishing": sum(1 for r in out.values() for s in r["seats"] if s.get("finish")),
            "shipped_sha256": hashlib.sha256(data).hexdigest()}


def check_card():
    with open(INDEX, encoding="utf-8") as fh:
        page = fh.read()
    ref = '"data/app/mt-county-commissioners.json"'
    if page.count(ref) != 1:
        return ["mt/index.html names %s %d times; the card's loader names it once" % (ref, page.count(ref))]
    at = page.index(ref)
    module = page[page.rfind("/* ----------", 0, at):page.find("/* ----------", at)]
    module = re.sub(r'"\s*\+\s*"', "", module)
    return ["the County card does not say %r" % c for c in CARD_CLAIMS if c not in module]


def write(source):
    out = build_from(source)
    floors(out)
    return out, serialise(out, source)


def run_build(today, pages):
    stale = check_card()
    if stale:
        fail("; ".join(stale) + " — change the card before building")
    source = {"read": today, "elections": {}}
    for year, eid, iso, printed in SEATED_BY:
        source["elections"][year] = read_election(year, eid, iso, printed, pages)
    source["witness"] = read_election(WITNESS[0], WITNESS[1], WITNESS[2], WITNESS[3], pages)
    source["appointees"] = ca.read(APPOINTED, get_page, fail)
    save(source)


def run_appointees():
    """Re-read only the appointees' pages and rebuild from the saved results."""
    stale = check_card()
    if stale:
        fail("; ".join(stale) + " — change the card before building")
    with open(SOURCE, encoding="utf-8") as fh:
        source = json.load(fh)["source"]
    source["appointees"] = ca.read(APPOINTED, get_page, fail)
    save(source)


def save(source):
    out, data = write(source)
    with open(OUT, "wb") as fh:
        fh.write(data)
    rec = record_for(source, out, data)
    with open(SOURCE, "w", encoding="utf-8") as fh:
        json.dump({"record": rec, "source": source}, fh, ensure_ascii=False, indent=1, sort_keys=True)
        fh.write("\n")
    print("wrote %s: %d counties, %d members, %d seats change on %s, %d elected to finish a term; "
          "elected by district: %s" % (os.path.relpath(OUT, REPO), rec["counties"], rec["members"],
                                       rec["changing"], TAKES_OFFICE, rec["finishing"],
                                       ", ".join(rec["byDistrict"]) or "none"))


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
          % (LABEL, rec["counties"], rec["members"], rec["changing"], TAKES_OFFICE, rec["read"]))


def selftest():
    assert seat_of(core("Beaverhead County - COUNTY COMMISSIONER DISTRICT 1", "Beaverhead")) == \
        ("District 1", False)
    assert seat_of(core("County Commissioner District 1", "Chouteau")) == ("District 1", False)
    assert seat_of(core("Lewis & Clark County - COUNTY COMMISSIONER DISTRICT #2",
                        "Lewis and Clark")) == ("District 2", False)
    assert seat_of(core("NUMBER OF COUNTY COMMISSIONERS", "Madison")) is None
    assert seat_of(core("TERM OF OFFICE OF COUNTY COMMISSIONER", "Madison")) is None
    assert core("Treasure County Commissioner District # 3", "Treasure") == "COMMISSIONER DISTRICT # 3"
    assert seat_of(core("Powder River County - COUNTY COMMISSIONER", "Powder River")) == \
        (AT_LARGE, False)
    assert seat_of(core("GALLATIN COUNTY GOVERNMENT STUDY COMMISSIONER", "Gallatin")) is None
    assert seat_of(core("Park County - COUNTY COMMISSIONER DISTRICT 2", "Park")) == ("District 2", False)
    assert seat_of("COMMISSION RECOMMENDATION #1") is None
    assert seat_of("COMMISSIONER DISTRICT #3 (UNEXPIRED TERM)") == ("District 3", True)
    assert seat_of("COUNTY COMMISSIONER DISTRICT I") == ("District 1", False)
    assert seat_of("COMMISSIONER DISTRICT NO. 1") == ("District 1", False)
    assert seat_of("COUNTY COMMISSIONER - DISTRICT 1") == ("District 1", False)
    assert seat_of("COMMISSIONER WEST END") == ("West End District", False)
    assert seat_of("COMMISSIONER DISTRICT C") == ("District C", False)
    assert seat_of("COUNTY COMMISSIONER DISTRICT 2 UNEXPIRED 2 YEAR TERM") == ("District 2", True)
    assert seat_of("COUNTY COMMISSIONER DISTRICT #1 - 2 YEAR UNEXPIRED TERM") == ("District 1", True)
    assert seat_of("COUNTY COMMISSIONER DISTRICT 1 - UNEXPIRED TERM") == ("District 1", True)
    assert seat_of("COUNTY COMMISSIONER #3") == ("District 3", False)
    assert seat_of("COUNTY COMMISSIONER EAST END DISTRICT") == ("East End District", False)
    assert seat_of("COUNTY ATTORNEY") is None
    assert display('JAMES L. LARSON (JIM)') == "James L. Larson (Jim)"
    assert display('BLANCHE MCLURE') == "Blanche McLure"
    assert display('JOHN SMITH III') == "John Smith III"
    assert display('GEORGE REALBIRD III') == "George Real Bird III"
    assert display('MAUREEN "MORB" WICKS') == 'Maureen "Morb" Wicks'
    assert display("PAT O'NEIL SR.") == "Pat O'Neil Sr."
    assert display("R.F. SAM CARLSON") == "R.F. Sam Carlson"
    assert display('JAMES "JV" MOODY') == 'James "JV" Moody'
    assert display("TY R TAYLOR") == "Ty R Taylor"
    assert surname_problems("DANIEL MACDONALD JR.") == ["MACDONALD"]
    assert surname_problems("JAMES SMITH") == []


if __name__ == "__main__":
    import datetime
    selftest()
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n")[0])
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--pages", help="read saved pages DIR/<year>/NN.html instead of fetching")
    ap.add_argument("--appointees", action="store_true")
    args = ap.parse_args()
    if args.check:
        run_check()
    elif args.appointees:
        run_appointees()
    else:
        run_build(datetime.date.today().isoformat(), args.pages)
