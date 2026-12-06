#!/usr/bin/env python3
"""
Build id/data/app/id-county-commissioners.json: every Idaho county's board of
three county commissioners, each member the winner of that seat's most recent
general election, from the state's and Ada County's own election records.

    python3 id/scripts/build_id_county_commissioners.py          # fetch, check, write
    python3 id/scripts/build_id_county_commissioners.py --check  # offline
    python3 id/scripts/build_id_county_commissioners.py --appointees  # re-read only APPOINTED's pages

WHERE THE NAMES COME FROM. The Secretary of State's Elections Database
(canvass.sos.idaho.gov, robots.txt read 2026-11-30: its `User-agent: *` group
disallows nothing) exports a search as CSV through the address its own
download link uses; the search here is the office County Commissioner
(office id 607) in one year, at county level. Each contest is one seat,
"Adams 1" being Adams County's District 1, and its winner is the candidate
with the most votes. The rows the database marks as pseudo-candidates (total
ballots, undervotes) are not candidates and are not read.

ADA COUNTY'S 2024 RACES ARE NOT IN THAT DATABASE: its 2024 search returns 86
contests, two for each of the other 43 counties and none for Ada (measured
2026-11-30). They are read from Ada County's own official results of the
5 November 2024 general (ADA_2024, a PDF the county links from its election
results page, run 14 November 2024), whose two commissioner races are parsed
from the text `pdftotext -layout` gives.

ADAMS COUNTY'S 2022 GENERAL IS FILED AS ONE CONTEST. The database's "Adams 2"
of 2022 carries three candidates: Daren Ward, who ran in District 2's
primary, and Viki Purdy and Lee Ann Evans, who ran in District 3's (measured
2026-11-30). Every general-election candidate is checked against the
district whose primary they ran in, the year's CSV carrying both; a contest
holding candidates of another district's primary stops the build unless it
is listed in SPLIT_BY_PRIMARY, which sorts its candidates by their primary
district and gives each district its own winner.

WHY 2022 AND 2024. Idaho Code 31-703 (read 2026-11-30) elects one
commissioner for four years and one for two years at every general election,
the four-year term passing in rotation to districts two, three and one after
District 1's in 1936. So 2020 gave District 1 four years, 2022 District 2,
2024 District 3, and 2026 District 1 again, and on 2026-11-30 each board is
District 2's 2022 winner and the 2024 winners of Districts 1 and 3. A
district on both ballots takes its 2024 winner.

THE 2026 RESULTS ARE A WITNESS, NOT A SOURCE. The official results of the
3 November 2026 general, which every county publishes on the state's results
site (results.voteidaho.gov, robots.txt 404 read 2026-11-30, through the
data address its own pages read), say which seats change hands in January
2027: Districts 1 and 2 in every county. Those seats are marked `changes`,
and the card says the members elected then take office in January 2027 and
does not yet name them.

EVERY VOTER IN THE COUNTY VOTES FOR EVERY SEAT. A seat is numbered by its
commissioner district, but in each county's 2026 results every commissioner
race drew votes from more than half of the ballots cast in the county
(lowest: Bonneville District 2, 25,810 of 44,627, measured 2026-11-30), which
a race limited to one of three districts could not do. The build checks this
on every run, and the card says every commissioner is elected by the whole
county; no district map is needed to say which seat is yours.

THE TERMS. The database, the results site and Ada County's page state no
licence and no terms of use (read 2026-11-30). Names and party only are read.

THREE SEATS ARE HELD BY APPOINTEES (APPOINTED). The Governor fills a
commissioner vacancy from three people the county central committee of the
departing member's party names (Idaho Code 59-906A, as the Governor's notice
below describes it; not read). The Governor's press releases
(gov.idaho.gov, all 819 in its sitemap; the earlier news list at
admws.idaho.gov ends in June 2023) were read on 2026-12-06: one county
commission appointment since the 2022 general, Twin Falls's, whose notice
names the commissioner it replaces. Each county's own website, from the list
the Idaho Association of Counties links, was read the same day with this
file's client and its names compared with the results: Teton's and Power's
pages name a District 2 commissioner other than the 2022 winner, and the
appointees are named from those pages, which the build re-reads
(scripts/county_appointees.py). Unchecked: the sites of Ada, Bingham,
Blaine, Boise, Bonneville, Camas, Custer, Fremont, Lincoln and Oneida did not
serve this client (a refusal, a challenge, a TLS or connection failure), the
pages read for Bonner, Cassia, Gooding and Valley name no commissioner in
their text, and Benewah's site is not in the list.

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
import subprocess
import sys
import tempfile
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(HERE, "..", "..")
sys.path.insert(0, os.path.join(REPO, "scripts"))
from scraper_common import require_robots_once  # noqa: E402
import county_appointees as ca  # noqa: E402

LABEL = "build_id_county_commissioners"
USER_AGENT = "districtry/1.0 (+https://districtry.com/id/)"
CANVASS = ("https://canvass.sos.idaho.gov/eng/contests/search/year_from:%s/year_to:%s/"
           "office_id:607/stage:General/show_granularity_dt_id:3/.csv")
CANVASS_PAGE = "https://canvass.sos.idaho.gov/"
GENERALS = (("2022", "2022-11-08"), ("2024", "2024-11-05"))
ADA_2024 = ("https://adacounty.id.gov/elections/wp-content/uploads/sites/38/"
            "01-Ada-County-Results-Election-Night-November-2024-2.pdf")
ADA_PAGE = "https://adacounty.id.gov/elections/election-results/"
RESULTS = "https://results.voteidaho.gov/results/public/api/"
RESULTS_PAGE = "https://results.voteidaho.gov/results/public/id/elections/nov2026"
WITNESS = {"election": "nov2026", "date": "2026-11-03", "takesOffice": "2027-01"}
PARTY = {"REP": "Republican", "DEM": "Democratic", "IND": "Independent",
         "LIB": "Libertarian", "CON": "Constitution"}
COUNTIES = os.path.join(REPO, "id", "data", "app", "state-counties.json")
OUT = os.path.join(REPO, "id", "data", "app", "id-county-commissioners.json")
SOURCE = os.path.join(REPO, "id", "data", "source", "id-county-commissioners.source.json")
INDEX = os.path.join(REPO, "id", "index.html")
CARD_CLAIMS = ("the Secretary of State's election records",
               "appointed in their place",
               "elected by the whole county",
               "A seat marked appointed")
COUNTY_SITE = "the county's own website"
# (county, seat) -> the appointee and the page naming them (see the docstring)
APPOINTED = {
    ("Twin Falls", "District 2"): {
        "name": "Suzanne Hawkins", "replaces": "Don Hall", "appointed": "2025-12-23",
        "source": "the Governor's notice of appointment",
        "url": "https://gov.idaho.gov/pressrelease/gov-little-announces-new-appointments-2/",
        "expect": ("Suzanne Hawkins as Twin Falls County Commissioner",
                   "Hawkins replaces Don Hall who was appointed to the Idaho State Legislature")},
    ("Teton", "District 2"): {
        "name": "Dan Powers", "replaces": "Mike Whitfield", "appointed": None,
        "source": COUNTY_SITE,
        "url": "https://www.tetoncountyidaho.gov/government/elected_officials/county_commissioners/index.php",
        "expect": ("Dan Powers Commissioner, District 2",)},
    ("Power", "District 2"): {
        "name": "Kryst Krein", "replaces": 'William "Bill" Lasley', "appointed": None,
        "source": COUNTY_SITE,
        "url": "https://www.powercounty.gov/171/Commissioners",
        "expect": ("Kryst Krein, Commissioner, District 2",)},
}
SEATS = ("District 1", "District 2", "District 3")
# general contests that hold two districts' candidates (see ADAMS COUNTY above)
SPLIT_BY_PRIMARY = {("2022", "Adams 2")}
# floors against a broken read, measured 2026-11-30: 44 counties of 3
MIN_COUNTIES = 44
MIN_MEMBERS = 132


def fail(msg):
    raise SystemExit("%s: FAIL: %s" % (LABEL, msg))


def get(url, timeout=300):
    require_robots_once(url, USER_AGENT, label=LABEL)
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def county_names():
    with open(COUNTIES, encoding="utf-8") as fh:
        feats = json.load(fh)["features"]
    return {f["properties"]["NAME"][:-len(" County")]: f["properties"]["GEOID"] for f in feats}


def check_card():
    with open(INDEX, encoding="utf-8") as fh:
        page = fh.read()
    ref = '"data/app/id-county-commissioners.json"'
    if page.count(ref) != 1:
        return ["id/index.html names %s %d times; the card's loader names it once" % (ref, page.count(ref))]
    at = page.index(ref)
    module = page[page.rfind("/* ----------", 0, at):page.find("/* ----------", at)]
    module = re.sub(r'"\s*\+\s*"', "", module)
    return ["the County card does not say %r" % c for c in CARD_CLAIMS if c not in module]


def canvass_contests(year, date):
    """One year's general-election contests for County Commissioner."""
    body = get(CANVASS % (year, year))
    contests, primary = {}, {}
    for row in csv.DictReader(io.StringIO(body.decode("utf-8"))):
        if row["office_name"] != "County Commissioner" or row["is_pseudocandidate"] == "1":
            continue
        name = " ".join(row["candidate_name"].split())
        district = row["district_name"].strip()
        if row["election_type"] == "Primary":
            # a primary row naming no district number (Payette's 2022 has one) places nobody
            if re.search(r"\s\d+$", district):
                primary.setdefault(re.sub(r"\s+\d+$", "", district), {})[name] = district
            continue
        if row["election_type"] != "General" or not row["election_date"].startswith(date):
            continue
        m = re.match(r"^(.+?)\s+(\d+)$", district)
        if not m or row["granular_division_type"] != "County":
            fail("%s: contest %s names district %r at %r, which this file does not read"
                 % (year, row["contest_id"], district, row["granular_division_type"]))
        c = contests.setdefault(row["contest_id"], {
            "contest": row["contest_id"], "county": m.group(1), "district": district,
            "seat": "District %d" % int(m.group(2)), "votes": {}, "party": {}})
        c["votes"][name] = c["votes"].get(name, 0) + int(row["votes"])
        if row["candidate_party"].strip():
            c["party"][name] = row["candidate_party"].strip()
    out = []
    for c in sorted(contests.values(), key=lambda c: int(c["contest"])):
        ran, district = primary.get(c["county"], {}), c.pop("district")
        elsewhere = {n: ran[n] for n in c["votes"] if ran.get(n, district) != district}
        if elsewhere and (year, district) not in SPLIT_BY_PRIMARY:
            fail("%s: contest %s (%s %s) holds candidates of another district's primary: %r"
                 % (year, c["contest"], c["county"], c["seat"], elsewhere))
        if not elsewhere:
            out.append(c)
            continue
        groups = {}
        for n, v in c["votes"].items():
            if n not in ran:
                fail("%s: contest %s is split by primary, and %s ran in no primary"
                     % (year, c["contest"], n))
            m = re.search(r"(\d+)$", ran[n])
            part = groups.setdefault(m.group(1), {
                "contest": "%s-%s" % (c["contest"], m.group(1)), "county": c["county"],
                "seat": "District %d" % int(m.group(1)), "votes": {}, "party": {}})
            part["votes"][n] = v
            if c["party"].get(n):
                part["party"][n] = c["party"][n]
        out.extend(groups[k] for k in sorted(groups))
    return out, hashlib.sha256(body).hexdigest()


ADA_RACE = re.compile(r"^Ada County Commissioner District (\d)\s*$")
ADA_ROW = re.compile(r"^(\S.*?\S)\s+([A-Z]{3})\s+([\d,]+)\s+[\d.]+%")


def ada_2024():
    """Ada County's two commissioner races from its official 2024 results."""
    body = get(ADA_2024)
    with tempfile.TemporaryDirectory() as tmp:
        pdf = os.path.join(tmp, "ada.pdf")
        with open(pdf, "wb") as fh:
            fh.write(body)
        try:
            text = subprocess.run(["pdftotext", "-layout", pdf, "-"], check=True,
                                  capture_output=True).stdout.decode("utf-8")
        except (OSError, subprocess.CalledProcessError) as exc:
            fail("pdftotext could not read Ada County's 2024 results (%s)" % exc)
    if "Official Results" not in text or "11/05/2024" not in text:
        fail("Ada County's 2024 results no longer say Official Results for 11/05/2024")
    contests, race = [], None
    for line in text.splitlines():
        m = ADA_RACE.match(line.strip())
        if m:
            race = {"contest": "ada-2024-%s" % m.group(1), "county": "Ada",
                    "seat": "District %s" % m.group(1), "votes": {}, "party": {}}
            contests.append(race)
            continue
        if race is None:
            continue
        if line.strip().startswith("Votes Cast:"):
            race = None
            continue
        r = ADA_ROW.match(line.strip())
        if r:
            if r.group(2) not in PARTY:
                fail("Ada County's 2024 results print party %r, which this file does not read"
                     % r.group(2))
            race["votes"][r.group(1)] = int(r.group(3).replace(",", ""))
            race["party"][r.group(1)] = PARTY[r.group(2)]
    if sorted(c["seat"] for c in contests) != ["District 1", "District 3"] or \
            any(len(c["votes"]) < 1 for c in contests):
        fail("Ada County's 2024 results carry commissioner races %r, expected Districts 1 and 3"
             % [(c["seat"], len(c["votes"])) for c in contests])
    return contests, hashlib.sha256(body).hexdigest()


WITNESS_RACE = re.compile(r"^County Commissioner District (\d+)$")


def witness():
    """county -> {seat: the ballot's term words}, from each county's 2026 results."""
    juris = json.loads(get(RESULTS + "jurisdictions/id"))
    localities = sorted((c["shortName"], c["name"][0]["text"]) for c in juris["childLocalities"])
    seats, digest, lowest = {}, hashlib.sha256(), None
    for short, name in localities:
        body = get(RESULTS + "elections/%s/%s/data" % (short, WITNESS["election"]))
        digest.update(body)
        doc = json.loads(body)
        e = doc["election"]
        if not e.get("isOfficialResults") or e.get("electionDate") != WITNESS["date"]:
            fail("%s's 2026 results are not the official results of %s" % (name, WITNESS["date"]))
        county = re.sub(r" County$", "", name)
        cast = float(e.get("ballotsCast") or 0)
        found = {}
        for b in doc["ballotItems"]:
            title = " ".join(" ".join(x["text"] for x in b["name"] if x.get("languageId") == "en").split())
            if "Commission" not in title or not title.startswith("County"):
                continue
            m = WITNESS_RACE.match(title)
            if not m:
                fail("%s's 2026 results carry a race %r that this file does not read" % (name, title))
            term = " ".join(" ".join(x["text"] for x in (b.get("voteFor") or [])
                                     if x.get("languageId") == "en").split())
            found["District %d" % int(m.group(1))] = term
            share = (b.get("voteTotal") or 0) / cast if cast else 0
            if share <= 0.5:
                fail("%s District %s drew votes from %.0f%% of the county's ballots; a race the "
                     "whole county votes in draws more than half" % (name, m.group(1), share * 100))
            lowest = min(lowest or (2, ""), (share, "%s District %s" % (name, m.group(1))))
        seats[county] = found
        time.sleep(1)
    return seats, digest.hexdigest(), lowest


def winner(c):
    ranked = sorted(c["votes"].items(), key=lambda kv: (-kv[1], kv[0]))
    if not ranked or ranked[0][1] <= 0:
        fail("contest %s (%s %s) has no votes" % (c["contest"], c["county"], c["seat"]))
    if len(ranked) > 1 and ranked[0][1] == ranked[1][1]:
        fail("contest %s (%s %s) ties" % (c["contest"], c["county"], c["seat"]))
    return ranked[0][0]


def show(name):
    return re.sub(r"\bMc([a-z])", lambda m: "Mc" + m.group(1).upper(), name)


def build_from(source):
    names = county_names()
    by_county = collections.defaultdict(dict)
    for year, date in GENERALS:
        contests = list(source["generals"][year]["contests"])
        if year == "2024":
            contests += source["ada2024"]["contests"]
        for c in contests:
            if c["county"] not in names:
                fail("a %s contest names county %r" % (year, c["county"]))
            if c["seat"] not in SEATS:
                fail("%s County names a %s, and its board has three districts" % (c["county"], c["seat"]))
            by_county[c["county"]][c["seat"]] = (date, c)
    out, applied = {}, set()
    for county, geoid in sorted(names.items()):
        w26 = source["witness"]["seats"].get(county)
        if w26 is None:
            fail("%s County has no 2026 results" % county)
        seats = []
        for label in SEATS:
            if label not in by_county[county]:
                fail("%s County %s has no winner in 2022 or 2024" % (county, label))
            date, c = by_county[county][label]
            name = winner(c)
            seat = {"seat": label, "name": show(name), "election": date}
            if c["party"].get(name):
                seat["party"] = c["party"][name]
            if label in w26:
                seat["changes"] = WITNESS["takesOffice"]
            seat = ca.apply(APPOINTED, county, seat, source.get("appointees", {}), fail)
            if "source" in seat:
                applied.add((county, label))
            seats.append(seat)
        if len({s["name"] for s in seats}) < len(seats):
            fail("%s County names one person in two seats: %r" % (county, [s["name"] for s in seats]))
        out[geoid] = {"county": county + " County", "body": "Board of County Commissioners",
                      "size": len(SEATS), "seats": seats, "ballot2026": w26}
    ca.unused(APPOINTED, applied, fail)
    return out


def serialise(out, source):
    doc = {"_source": {
        "name": "Idaho Secretary of State, Elections Database (general elections of "
                "8 November 2022 and 5 November 2024), with Ada County's official results of "
                "5 November 2024 and each county's official results of the 3 November 2026 "
                "general for the seats that change in January 2027",
        "url": CANVASS_PAGE,
        "adaUrl": ADA_PAGE,
        "witnessUrl": RESULTS_PAGE,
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
            "ada2024": {"contests": len(source["ada2024"]["contests"]),
                        "sha256": source["ada2024"]["sha256"]},
            "witness": {"election": WITNESS["election"], "sha256": source["witness"]["sha256"],
                        "lowestShare": source["witness"]["lowestShare"]},
            "appointees": source.get("appointees", {}),
            "counties": len(out),
            "members": sum(len(r["seats"]) for r in out.values()),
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
    source = {"read": today, "generals": {}}
    for year, date in GENERALS:
        contests, digest = canvass_contests(year, date)
        source["generals"][year] = {"date": date, "contests": contests, "sha256": digest}
    contests, digest = ada_2024()
    source["ada2024"] = {"contests": contests, "sha256": digest}
    seats, digest, lowest = witness()
    source["witness"] = {"seats": seats, "sha256": digest,
                         "lowestShare": [round(lowest[0], 3), lowest[1]]}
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
    print("wrote %s: %d counties, %d members, %d seats change in %s; lowest county-wide share %s"
          % (os.path.relpath(OUT, REPO), rec["counties"], rec["members"], rec["changing"],
             WITNESS["takesOffice"], rec["witness"]["lowestShare"]))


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
    print("%s --check: OK — %d counties, %d members, %d change in %s, read %s"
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
