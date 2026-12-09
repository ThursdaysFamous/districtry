#!/usr/bin/env python3
"""
Write md/data/source/md-precinct-districts.json: which council or commission
district each 2026 election precinct is in, in the 13 Maryland counties whose
districts elect their own council members or commissioners, from the State
Board of Elections' precinct reference file for the 2026 general election.

    python3 md/scripts/build_md_precinct_districts.py          # fetch and write
    python3 md/scripts/build_md_precinct_districts.py --check  # offline

THE SOURCE. The State Board of Elections links "State Precinct Reference with
Polling Places and Districts (XLSX)" from its 2026 election page
(https://elections.maryland.gov/elections/2026/index.html), one row per
precinct and polling place with each district the precinct is in. Read
2026-12-09 with the districtry token: robots.txt served, no rule matches the
file's path; HTTP 200, 240,030 bytes, Last-Modified 21 October 2026. Only
four columns are read: COUNTY_NAME, ED_PRECINCT, COUNCILMANIC_DISTRICT_CODE
and COMMISSIONER_DISTRICT_CODE. The polling place columns are not read.

THE KEY. ED_PRECINCT is the election district times 1,000 plus the precinct
number (1003 is election district 1, precinct 3), which is the label the
Department of Planning's 2026 precinct map gives it ("01-003", the Voting
Precinct layer's key).

WHAT IT SHOWS. Measured 2026-12-09: in each of the 13 counties every
precinct has one district, none two (a precinct with two would have two
rows with different codes). md/scripts/build_md_commission_districts.py
reads this file to draw five counties' districts from the precinct map and
to test the other eight counties' own maps precinct by precinct.
"""
import argparse
import collections
import io
import json
import os
import sys
import zipfile
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts"))
import scraper_common  # noqa: E402

LABEL = "build_md_precinct_districts"
UA = "districtry/1.0 (+https://districtry.com/md/)"
URL = ("https://elections.maryland.gov/elections/2026/PREEX-007_MDVOTERSPrecinctsandPolling"
       "PlaceReferenceFiles-2026-10-21-5-23-18_PM.xlsx")
OUT = os.path.join(HERE, "..", "data", "source", "md-precinct-districts.json")
COLUMNS = ("COUNTY_NAME", "ED_PRECINCT", "COUNCILMANIC_DISTRICT_CODE",
           "COMMISSIONER_DISTRICT_CODE")
# the counties whose districts elect their own members (the seats file), by
# the name the file gives each, and the number of precincts it lists
COUNTIES = {
    "Anne Arundel County": ("24003", 196), "Baltimore County": ("24005", 258),
    "Carroll County": ("24013", 49), "Charles County": ("24017", 34),
    "Dorchester County": ("24019", 44), "Frederick County": ("24021", 66),
    "Harford County": ("24025", 63), "Howard County": ("24027", 67),
    "Montgomery County": ("24031", 257), "Prince George's County": ("24033", 326),
    "Somerset County": ("24039", 23), "Wicomico County": ("24045", 69),
    "Worcester County": ("24047", 22),
}
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"


def fail(msg):
    raise SystemExit("%s: FAIL: %s" % (LABEL, msg))


def rows_of(data):
    """The first sheet's rows as lists of cell text, with the standard library."""
    z = zipfile.ZipFile(io.BytesIO(data))
    shared = []
    if "xl/sharedStrings.xml" in z.namelist():
        for si in ET.fromstring(z.read("xl/sharedStrings.xml")).iter(NS + "si"):
            shared.append("".join(t.text or "" for t in si.iter(NS + "t")))
    sheet = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
    for row in sheet.iter(NS + "row"):
        cells = {}
        for c in row.iter(NS + "c"):
            ref, kind = c.get("r"), c.get("t")
            col = "".join(ch for ch in ref if ch.isalpha())
            v = c.find(NS + "v")
            if kind == "inlineStr":
                text = "".join(t.text or "" for t in c.iter(NS + "t"))
            elif v is None:
                text = ""
            else:
                text = shared[int(v.text)] if kind == "s" else v.text
            cells[col] = text
        if cells:
            width = max(_col_index(k) for k in cells) + 1
            out = [""] * width
            for k, text in cells.items():
                out[_col_index(k)] = text
            yield out


def _col_index(col):
    n = 0
    for ch in col:
        n = n * 26 + ord(ch) - 64
    return n - 1


def label_of(ed_precinct):
    n = int(float(ed_precinct))
    return "%02d-%03d" % (n // 1000, n % 1000)


def build(data):
    rows = rows_of(data)
    head = next(rows)
    missing = [c for c in COLUMNS if c not in head]
    if missing:
        fail("the file has no column %s" % ", ".join(missing))
    ix = {c: head.index(c) for c in COLUMNS}
    seen = collections.defaultdict(lambda: collections.defaultdict(set))
    for r in rows:
        r = r + [""] * (len(head) - len(r))
        name = r[ix["COUNTY_NAME"]].strip()
        if name not in COUNTIES:
            continue
        code = (r[ix["COUNCILMANIC_DISTRICT_CODE"]] or r[ix["COMMISSIONER_DISTRICT_CODE"]]).strip()
        code = str(int(float(code))) if code.replace(".", "").isdigit() else code
        seen[name][label_of(r[ix["ED_PRECINCT"]])].add(code)
    out, problems = {}, []
    for name, (geoid, expect) in sorted(COUNTIES.items()):
        precincts = seen.get(name, {})
        two = sorted(p for p, codes in precincts.items() if len(codes) != 1)
        blank = sorted(p for p, codes in precincts.items() if codes == {""})
        if len(precincts) != expect:
            problems.append("%s: %d precincts, and the builder expects %d"
                            % (name, len(precincts), expect))
        if two or blank:
            problems.append("%s: precincts with no district or more than one: %s"
                            % (name, ", ".join(two + blank)))
        out[geoid] = {p: sorted(codes)[0] for p, codes in sorted(precincts.items())}
    if problems:
        fail("; ".join(problems))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n")[0])
    ap.add_argument("--check", action="store_true", help="offline: read the written file")
    args = ap.parse_args()
    if args.check:
        with open(OUT, encoding="utf-8") as fh:
            rec = json.load(fh)
        counts = {g: len(p) for g, p in rec["counties"].items()}
        want = {g: n for g, n in COUNTIES.values()}
        if counts != want:
            fail("the file lists %s precincts by county, and the builder expects %s"
                 % (counts, want))
        print("%s --check: OK — %d counties, %d precincts, each in one district"
              % (LABEL, len(counts), sum(counts.values())))
        return
    scraper_common.require_robots_once(URL, UA, label=LABEL)
    import requests  # noqa: PLC0415
    r = requests.get(URL, headers={"User-Agent": UA}, timeout=120)
    r.raise_for_status()
    counties = build(r.content)
    rec = {
        "source": URL,
        "lastModified": r.headers.get("Last-Modified"),
        "bytes": len(r.content),
        "columns": list(COLUMNS),
        "counties": counties,
    }
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(rec, fh, indent=1, ensure_ascii=False)
        fh.write("\n")
    print("wrote %s: %d counties, %d precincts" % (os.path.relpath(OUT), len(counties),
                                                    sum(len(p) for p in counties.values())))


if __name__ == "__main__":
    main()
