"""
Build pa/data/app/pa-municipal-officials.json: the mayor and governing body of
every Pennsylvania city, borough, town and township, from the state's own list.

    python3 pa/scripts/build_pa_municipal_officials.py           # read the list, write
    python3 pa/scripts/build_pa_municipal_officials.py --check   # offline: the shipped file

THE SOURCE. The Department of Community and Economic Development's Municipal
Statistics keeps a list of every municipality's officials, which each
municipality updates itself: the report "Local Officials" at
apps.dced.pa.gov/munstats-public/ReportInformation2.aspx?report=LocalOfficial_Excel.
The page is an ASP.NET form around a report viewer. Choosing every county
(the form's "NULL") and pressing Display Report gives a page whose viewer names
an export address; that address with Format=CSV is the whole state in one file
(11 MB, 54,698 rows, read 2026-11-28 with this file's client). robots.txt
(read 2026-11-28) disallows only /lguda/ paths, so nothing binds this report.

WHAT IS KEPT. The governing body only: official codes 01 (Mayor / Executive),
02 (President / Chairperson) and 03 to 19 (each council member, supervisor or
commissioner), of every municipality that is not a county. Of each row the
build reads the name, the code, the title, the year the term ends and the date
the municipality last updated the row. THE ROWS ALSO CARRY HOME ADDRESSES,
TELEPHONE NUMBERS, E-MAIL ADDRESSES, PARTY AND SEX. None of those is read into
any variable, written, or printed, not even in an error: an official's home is
never shipped (CLAUDE.md), and a number or address beside a name in a list
officials fill in themselves cannot be told apart from a personal one.

WHICH ROWS ARE LEFT OUT, and the card counts them as not listed:
  * a term that has ended. Municipal terms begin on the first Monday of January
    (53 P.S. 46101 for boroughs; the township and city codes say the same), so
    a row whose term ends in a year whose first Monday of January is already
    past names someone whose term is over, unless the municipality re-elected
    or replaced them without updating the list. Measured 2026-11-28: 43 rows.
  * a name that is not a whole name: one word ("john"), or the words "blank".
"Vacant" and "To Be Appointed" are kept as a vacant seat.

NAMES are as the municipality typed them, with three things taken off: a title
before the name (Dr., Mr., Mrs., Ms., Hon., Mayor), a role typed after it
(", Vice President", "/ Chairman", " President/Chairperson", "(Vice
Chairperson)", ", Supervisor, Secretary/Treas."), and stray spaces and a
trailing comma. A name typed in capitals stays in capitals, because casing a
name is a guess (McCandless, DeMoss). A name the municipality typed surname
first stays that way. "Mayor Edward Brown" is Upper Darby's mayor under the
code for the council's president, so a leading "Mayor" also makes the seat
the mayor's. The same person under two codes (Bloomsburg's mayor presides over
its council) is listed once, under the first code.

TITLES are the state's, by class, because the report's own titles are the
same for every municipality of a class: a city or borough has a Mayor, a
Council President and council members; a second class township a Board of
Supervisors with a Chair; a first class township a Board of Commissioners with
a President. A municipality with a home rule charter may use other titles
(Upper Darby's council is listed as commissioners), and the card says so.

WHICH MAP RECORD. The app's City, Borough or Township layer is the Census's
county subdivisions (TIGERweb Places_CouSub_ConCity_SubMCD layer 1, 2,568
records). Each report municipality is matched to its record by county, name
and kind (a borough and a township of one name sit in one county 300 times).
A city or borough that crosses a county line is one record in each county and
one municipality in the report, so its other pieces get the same officials,
when exactly one report municipality of that name and kind exists. One
spelling differs and is written down in RENAME. Every report municipality and
every map record must match, or nothing is written, except Lake Erie's record
and Cold Spring Township's: the Census records it as an inactive government,
the report lists no official for it, and the card says it is inactive. Sandy
Township, which the Census still draws, joined the City of DuBois on 5 January
2026 and gets the city's officials with a note (CONSOLIDATED). A city's or borough's
Census place code is its subdivision code (Harrisburg: subdivision 4204332800,
place 4232800), which is how scripts/build_eam_status.py reaches the 22 places
of 25,000 or more.

THE WEEKLY REFRESH is .github/workflows/update-pa-municipal-officials.yml,
which opens a pull request when the file changes.
"""

import argparse
import csv
import datetime
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
INSTANCE = os.path.dirname(HERE)
REPO = os.path.dirname(INSTANCE)
sys.path.insert(0, HERE)  # this instance's build_legislative_boundaries, not the shared one
sys.path.append(os.path.join(REPO, "scripts"))

from scraper_common import require_robots_once  # noqa: E402

LABEL = "build-pa-municipal-officials"
REPORT = ("https://apps.dced.pa.gov/munstats-public/ReportInformation2.aspx"
          "?report=LocalOfficial_Excel")
HEADERS = {"User-Agent": "districtry/1.0 (+https://districtry.com/pa/)"}
COUSUBS = ("https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/"
           "Places_CouSub_ConCity_SubMCD/MapServer/1")
COUNTIES = os.path.join(INSTANCE, "data", "app", "state-counties.json")
OUT = os.path.join(INSTANCE, "data", "app", "pa-municipal-officials.json")
P = "ctl00$ContentPlaceHolder1$"

# measured 2026-11-28: 2,555 report municipalities, 2,567 map records, 12,625
# named officials
MIN_MUNICIPALITIES, MIN_RECORDS, MIN_NAMED = 2500, 2550, 11500
GOVERNING = re.compile(r"^(0[1-9]|1[0-9])$")
# (county, the Census's spelling) -> the report's, both normalised (norm below)
RENAME = {("107", "UPPERMAHANTONGO"): "UPPERMAHANTANGO"}
BODY = {"Cities": ("City Council", "Council President", "Council member"),
        "Boroughs": ("Borough Council", "Council President", "Council member"),
        "Second Class Townships": ("Board of Supervisors", "Chair", "Supervisor"),
        "First Class Townships": ("Board of Commissioners", "President", "Commissioner")}
TOWN_BODY = "Town Council"  # Bloomsburg, the one town, filed as a borough
# report suffix -> kind; Census LSADC -> kind (37, "municipality", is any kind)
REPORT_KIND = {"TWP": "T", "TOWNSHIP": "T", "BORO": "B", "BOROUGH": "B", "TOWN": "B",
               "CITY": "C"}
LSADC_KIND = {"44": "T", "21": "B", "43": "B", "25": "C", "37": None}
# A township the Census still draws whose government has joined another
# municipality: (county, the Census's name, normalised) -> (the report's key,
# the card's note). The City of DuBois and Sandy Township consolidated when the
# new city's officials were sworn in on 5 January 2026 (their consolidation
# agreement, section 6, read 2026-11-28 on duboispa.gov), and the report lists
# only the City of DuBois.
CONSOLIDATED = {("033", "SANDY"): (("033", "DUBOIS", "C"),
                                   "Sandy Township became part of the City of DuBois on "
                                   "5 January 2026. The Census map still draws it on its own.")}
RECORD_KEYS = {"body", "officials", "updated", "read", "notListed", "note"}
OFFICIAL_KEYS = {"role", "name", "vacant"}

ROLE_WORD = (r"(?:pres(?:ident|\.)?|chair(?:man|woman|person)?|supervisor|commissioner|member|"
             r"mayor|secretary|treas(?:urer|\.)?|road\s*master|timekeeper|elected|"
             r"esq(?:uire|\.)?)")
ROLE = (r"(?:assistant\s+|non[\s-]*working\s+)?(?:council\s+)?(?:vice[\s-]*)?(?:council\s+)?"
        r"%s(?:\s+of\s+the\s+(?:board|council))?" % ROLE_WORD)
ROLES = r"%s(?:\s*[,/&]\s*%s|\s+%s)*" % (ROLE, ROLE, ROLE)
# A role after a comma, slash, dash or bracket is cut always; after a bare space only when two
# words are left, so "Ron Chairman" keeps the surname.
TRAILING_ROLE = re.compile(r"(?i)(?P<sep>\s*[,(&/\-\u2013:]\s*|\s+)%s\s*\)?\s*$" % ROLES)
LEADING_ROLE = re.compile(r"(?i)^\s*(?:%s\s*(?:/|[-\u2013:]\s)|(?:council\s+)?vice[\s-]*%s\s)\s*"
                          % (ROLES, ROLE_WORD))
HONORIFIC = re.compile(r"(?i)^\s*(?:dr|mr|mrs|ms|hon|rev)\b\.?\s+")
MAYOR_FIRST = re.compile(r"(?i)^\s*mayor\s+")
VACANT = re.compile(r"(?i)^(?:vacant|to be appointed)$")


def fail(msg):
    sys.exit("%s: FAIL — %s" % (LABEL, msg))


def clean(raw):
    """(name, is_mayor) as typed, without a title or role around it."""
    name = " ".join(str(raw).split())
    mayor = bool(MAYOR_FIRST.match(name))
    name = MAYOR_FIRST.sub("", name)
    name = HONORIFIC.sub("", name)
    name = LEADING_ROLE.sub("", name)
    while True:
        m = TRAILING_ROLE.search(name)
        if not m or (not m.group("sep").strip() and len(name[:m.start()].split()) < 2):
            break
        name = name[:m.start()]
    name = re.sub(r",(?=\S)", ", ", name)
    return name.strip(" ,"), mayor


def whole_name(name):
    return len(name.split()) >= 2 and not re.search(r"[\d@]", name)


def term_over(yte, today):
    """True when the term ended on the first Monday of January of `yte`."""
    if not re.match(r"^\d{4}$", yte or ""):
        return False
    jan = datetime.date(int(yte), 1, 1)
    first_monday = jan + datetime.timedelta(days=(7 - jan.weekday()) % 7)
    return first_monday <= today


def norm(name):
    name = re.sub(r"\bMOUNT\b", "MT", name.upper())
    name = re.sub(r"\bSAINT\b", "ST", name)
    return re.sub(r"[^A-Z0-9]", "", name)


def report_rows(text):
    """The governing-body rows, each reduced to the columns this build reads."""
    out = []
    for row in csv.DictReader(io.StringIO(text)):
        if row["MUNICIPALITY_CLASS"] == "Counties" or not GOVERNING.match(row["OFFICIAL_CODE"]):
            continue
        out.append({k: (row[k] or "").strip() for k in
                    ("COUNTY_NAME", "MUNI_ID", "MUNICIPALITY_NAME", "MUNICIPALITY_CLASS",
                     "OFFICIAL_CODE", "NAME", "YTE", "LAST_UPDATED_DATE")})
    return out


def iso(stamp):
    m = re.match(r"^(\d{1,2})/(\d{1,2})/(\d{4})\b", stamp)
    return "%s-%02d-%02d" % (m.group(3), int(m.group(1)), int(m.group(2))) if m else None


def municipalities(rows, today):
    """{MUNI_ID: record} from the report's governing-body rows."""
    by_muni = {}
    for r in rows:
        by_muni.setdefault(r["MUNI_ID"], []).append(r)
    out = {}
    for muni, mrows in by_muni.items():
        first = mrows[0]
        cls, name = first["MUNICIPALITY_CLASS"], first["MUNICIPALITY_NAME"]
        if cls not in BODY:
            fail("municipality %s is of a class this build does not know: %r" % (muni, cls))
        body, president, member = BODY[cls]
        if name.endswith(" TOWN"):
            body = TOWN_BODY
        officials, seen, dropped = [], set(), 0
        for r in sorted(mrows, key=lambda r: r["OFFICIAL_CODE"]):
            person, mayor = clean(r["NAME"])
            code = r["OFFICIAL_CODE"]
            role = ("Mayor" if code == "01" or mayor else president if code == "02" else member)
            if VACANT.match(person):
                officials.append({"role": role, "vacant": True})
                continue
            if not whole_name(person) or term_over(r["YTE"], today):
                dropped += 1
                continue
            if person.lower() in seen:
                continue
            seen.add(person.lower())
            officials.append({"role": role, "name": person})
        dates = [d for d in (iso(r["LAST_UPDATED_DATE"]) for r in mrows) if d]
        rec = {"body": body, "officials": officials, "updated": max(dates) if dates else None,
               "read": today.isoformat()}
        if dropped:
            rec["notListed"] = dropped
        out[muni] = (first["COUNTY_NAME"], name, rec)
    return out


def match(munis, cousubs, county_fips):
    """{subdivision GEOID: record}: each map record joined to its municipality."""
    keyed = {}
    for muni, (county, name, rec) in munis.items():
        words = name.split()
        kind = REPORT_KIND.get(words[-1])
        if kind is None:
            fail("municipality %s %r ends in no kind this build knows" % (muni, name))
        fips = county_fips.get(county.upper())
        if fips is None:
            fail("municipality %s is in county %r, which state-counties.json does not carry"
                 % (muni, county))
        base = norm(" ".join(words[:-1]) or name)
        keyed.setdefault((fips, base, kind), []).append(muni)
        if kind == "C":  # "OIL CITY": the Census's base name keeps the word
            keyed.setdefault((fips, norm(name), kind), []).append(muni)
    out, used, unmatched = {}, set(), []
    for c in cousubs:
        if c["LSADC"] == "00" or c.get("FUNCSTAT") == "I":
            continue  # Lake Erie, and Cold Spring Township, an inactive government
        base = RENAME.get((c["COUNTY"], norm(c["BASENAME"])), norm(c["BASENAME"]))
        kinds = [LSADC_KIND[c["LSADC"]]] if LSADC_KIND.get(c["LSADC"]) else ["T", "B", "C"]
        hits = {m for k in kinds for m in keyed.get((c["COUNTY"], base, k), [])}
        if len(hits) == 1:
            muni = hits.pop()
            out[c["GEOID"]] = munis[muni][2]
            used.add(muni)
        elif hits:
            fail("map record %s %r matches %d municipalities" % (c["GEOID"], c["NAME"], len(hits)))
        else:
            unmatched.append(c)
    for c in unmatched:  # the other pieces of a city or borough across a county line
        joined = CONSOLIDATED.get((c["COUNTY"], norm(c["BASENAME"])))
        if joined:
            hits = keyed.get(joined[0], [])
            if len(hits) != 1:
                fail("map record %s %r has joined a municipality the report does not "
                     "list once" % (c["GEOID"], c["NAME"]))
            out[c["GEOID"]] = dict(munis[hits[0]][2], note=joined[1])
            continue
        kind = LSADC_KIND.get(c["LSADC"])
        hits = {m for (f, b, k), ms in keyed.items() for m in ms
                if b == norm(c["BASENAME"]) and k == kind and kind in ("B", "C")}
        if len(hits) != 1:
            fail("map record %s %r (county %s) matches no municipality"
                 % (c["GEOID"], c["NAME"], c["COUNTY"]))
        out[c["GEOID"]] = munis[hits.pop()][2]
    missing = sorted(set(munis) - used)
    if missing:
        fail("%d report municipalities match no map record: %s"
             % (len(missing), ", ".join("%s %s" % (m, munis[m][1]) for m in missing)))
    return out


def check(doc):
    """The shipped file's shape, floors and name rules, offline."""
    if not isinstance(doc, dict) or len(doc) < MIN_RECORDS:
        fail("the file carries %d map records, below the floor of %d"
             % (len(doc) if isinstance(doc, dict) else 0, MIN_RECORDS))
    named = 0
    for geoid, rec in doc.items():
        if not re.match(r"^42\d{8}$", geoid):
            fail("%r is not a Pennsylvania subdivision code" % geoid)
        if set(rec) - RECORD_KEYS or not {"body", "officials", "read"} <= set(rec):
            fail("%s carries keys %s" % (geoid, sorted(rec)))
        for o in rec["officials"]:
            if set(o) - OFFICIAL_KEYS or "role" not in o or ("name" in o) == bool(o.get("vacant")):
                fail("%s carries an official %r" % (geoid, o))
            if "name" in o:
                if not whole_name(o["name"]) or clean(o["name"]) != (o["name"], False):
                    fail("%s carries a name this build would not ship: %r" % (geoid, o["name"]))
                named += 1
    if named < MIN_NAMED:
        fail("the file names %d officials, below the floor of %d" % (named, MIN_NAMED))
    return named


def fetch_report():
    import requests  # noqa: PLC0415 (only the fetching path needs it)
    require_robots_once(REPORT, HEADERS["User-Agent"], headers=HEADERS, label=LABEL)
    s = requests.Session()
    s.headers.update(HEADERS)

    def form(page):
        out = {}
        for tag in re.findall(r'<input[^>]*type="hidden"[^>]*>', page):
            n = re.search(r'name="([^"]+)"', tag)
            v = re.search(r'value="([^"]*)"', tag)
            if n:
                out[n.group(1)] = html_unescape(v.group(1) if v else "")
        return out

    page = s.get(REPORT, timeout=60)
    page.raise_for_status()
    data = form(page.text)
    data.update({P + "ddCountyId": "NULL", "__EVENTTARGET": P + "ddCountyId"})
    page = s.post(REPORT, data=data, timeout=120)
    page.raise_for_status()
    data = form(page.text)
    data.update({P + k: "NULL" for k in ("ddCountyId", "ddMunicipalityId",
                                         "ddMunicipalityTypeCode", "ddPoliticalAffiliation",
                                         "ddYearTermEnds", "ddSex")})
    data.update({P + "btnDisplay": "Display Report", "__EVENTTARGET": ""})
    page = s.post(REPORT, data=data, timeout=300)
    page.raise_for_status()
    base = re.findall(r'ExportUrlBase":"([^"]+)"', page.text)
    if not base:
        fail("the report page no longer names an export address")
    resp = s.get("https://apps.dced.pa.gov" + base[0].replace("\\u0026", "&") + "CSV",
                 timeout=300)
    resp.raise_for_status()
    text = resp.content.decode("utf-8-sig")
    if not text.startswith("COUNTY_NAME,"):
        fail("the export is not the officials list (it starts %r)" % text[:40])
    return text


def html_unescape(value):
    import html  # noqa: PLC0415
    return html.unescape(value)


def fetch_cousubs():
    import build_legislative_boundaries as blb  # noqa: PLC0415 (same instance tree)
    doc = blb._get_json(COUSUBS + "/query", {
        "where": "STATE='42'", "outFields": "GEOID,NAME,BASENAME,COUNTY,LSADC,FUNCSTAT",
        "returnGeometry": "false", "f": "json"})
    if doc.get("exceededTransferLimit"):
        fail("TIGERweb hit its transfer cap on the county subdivisions; page the query")
    return [f["attributes"] for f in doc.get("features") or []]


def county_fips():
    with open(COUNTIES, encoding="utf-8") as fh:
        feats = json.load(fh)["features"]
    return {f["properties"]["BASENAME"].upper(): f["properties"]["GEOID"][2:] for f in feats}


def dump(obj):
    return json.dumps(obj, indent=1, ensure_ascii=False, sort_keys=True) + "\n"


def selftest():
    assert clean("Mayor Edward Brown") == ("Edward Brown", True)
    assert clean("Dr. Ruth B. Patterson") == ("Ruth B. Patterson", False)
    assert clean("Jeffery Young, Jr,") == ("Jeffery Young, Jr", False)
    assert clean("James W. Simon,Jr.") == ("James W. Simon, Jr.", False)
    assert clean("Shyanne Rippole/Vice President")[0] == "Shyanne Rippole"
    assert clean("David Brandon President/Chairperson")[0] == "David Brandon"
    assert clean("JAMES C GROFF, VICE-CHAIRMAN")[0] == "JAMES C GROFF"
    assert clean("James Montone, Supervisor, Secretary/Treas.")[0] == "James Montone"
    assert clean("Stephen Castle (Vice Chairperson)")[0] == "Stephen Castle"
    assert clean("Vice President / Ryan L. Rubaker")[0] == "Ryan L. Rubaker"
    assert clean("Robert Anderson, Chairman/Road Master")[0] == "Robert Anderson"
    assert clean("Barbara N. Lyons, Esquire")[0] == "Barbara N. Lyons"
    assert clean("VICE CHAIRMAN - TRAVIS WETZEL")[0] == "TRAVIS WETZEL"
    assert clean("Ann Lee - Vice President")[0] == "Ann Lee"
    assert clean("Mary Smith-Jones")[0] == "Mary Smith-Jones"
    assert clean('Robert "Bobby" Wilson ')[0] == 'Robert "Bobby" Wilson'
    assert clean("Sarah (Sally) Thomas")[0] == "Sarah (Sally) Thomas"
    assert clean("Keith Blankenbiller")[0] == "Keith Blankenbiller"
    assert clean("Ron Chairman")[0] == "Ron Chairman"  # a surname, no separator
    assert clean("Aaron Martin Vice Chairman")[0] == "Aaron Martin"
    assert clean("Gerald Slater Jr. Supervisor")[0] == "Gerald Slater Jr."
    assert clean("THOMAS E DONAHOO-Chairman Roadmaster Supervisor")[0] == "THOMAS E DONAHOO"
    assert clean("Dave Garland- Vice Chairman  & Roadmaster")[0] == "Dave Garland"
    assert clean("Lars Lange -Non Working Supervisor")[0] == "Lars Lange"
    assert clean("Matthew Claybaugh-Vice Pres.")[0] == "Matthew Claybaugh"
    assert clean("Spence Snyder, Chairman of the Board")[0] == "Spence Snyder"
    assert clean("Sara S. Selverian, Assistant Secretary")[0] == "Sara S. Selverian"
    assert clean("Norman Laferte,  Council Vice President")[0] == "Norman Laferte"
    assert clean("JAMES MOUNTS - ELECTED")[0] == "JAMES MOUNTS"
    assert clean("Leonard B. Altieri, III Esq.")[0] == "Leonard B. Altieri, III"
    assert clean("Vice President Ralph Ewart")[0] == "Ralph Ewart"
    assert clean("Wendy A. Senior Secretary Treasurer")[0] == "Wendy A. Senior"
    assert clean("Bradley Smith  Vice -Chairman")[0] == "Bradley Smith"
    assert clean("Jim Treaster Jr.")[0] == "Jim Treaster Jr."
    assert clean("Danielle Council")[0] == "Danielle Council"
    assert not whole_name("john") and not whole_name("blank") and whole_name("Ann Lee")
    monday = datetime.date(2026, 1, 5)  # the first Monday of January 2026
    assert term_over("2026", monday) and not term_over("2026", monday - datetime.timedelta(1))
    assert not term_over("", monday) and not term_over("2028", monday)
    assert norm("Mount Jewett") == norm("MT JEWETT") and norm("Oil Creek") == norm("OILCREEK")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--check", action="store_true",
                    help="offline: the shipped file's shape, floors and name rules")
    args = ap.parse_args()
    selftest()
    if args.check:
        with open(OUT, encoding="utf-8") as fh:
            named = check(json.load(fh))
        print("%s: OK — %d officials named" % (LABEL, named))
        return
    today = datetime.date.today()
    munis = municipalities(report_rows(fetch_report()), today)
    if len(munis) < MIN_MUNICIPALITIES:
        fail("the report carries %d municipalities, below the floor of %d"
             % (len(munis), MIN_MUNICIPALITIES))
    doc = match(munis, fetch_cousubs(), county_fips())
    named = check(doc)
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(dump(doc))
    print("%s: wrote %s — %d municipalities, %d map records, %d officials named"
          % (LABEL, os.path.relpath(OUT, REPO), len(munis), len(doc), named))


if __name__ == "__main__":
    main()
