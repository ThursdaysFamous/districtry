#!/usr/bin/env python3
"""
Build mt/data/app/mt-commission-districts.json: the districts of the Montana
counties whose commissioners are each elected by the voters of one district,
from the Montana State Library's map of county commissioner districts.

    python3 mt/scripts/build_mt_commission_districts.py            # fetch, check, write
    python3 mt/scripts/build_mt_commission_districts.py --check    # offline
    python3 mt/scripts/build_mt_commission_districts.py --watch    # has the map changed?

The work is scripts/published_district_layers.py, which other builders share;
this file says where the map is, how to read one record and what to expect.

WHAT IS DRAWN. The State Library publishes "Montana County Commissioner
Districts" as a shapefile (MAP, read 2026-12-03 with the districtry roster
token; robots.txt on ftpgeoinfo.msl.mt.gov answers HTTP 404, read as no
policy): 177 districts in 55 counties, each record naming its county (COUNTY)
and district (DISTRICTNO), the kind of source it was drawn from (SOURCE) and
the date it was last updated (LAST_UPDAT). The same districts are layer 37 of
the State Library's map service on gisservice.mt.gov, whose robots.txt
disallows /arcgis/ for every client, so that copy is never read.

Only the six counties in DRAWN are drawn. In each, every commissioner is
elected by the voters of one district: mt/scripts/build_mt_county_commissioners.py
measures it from the Secretary of State's results and writes `byDistrict`
(Big Horn, Blaine, Anaconda-Deer Lodge, Madison, Roosevelt, Rosebud; 20
districts). Everywhere else every commissioner is elected by the whole county,
though each must live in a district (MCA 7-4-2104), and the County card says
all of them represent the point; those 157 records are not drawn.

CHOUTEAU IS LEFT OUT. Its seat on the 3 November 2026 ballot was on the
ballots of two precincts, Big Sandy 9 and Rocky Boy 5 (the Secretary of
State's 2026 precinct-by-precinct report), so it answers to one district from
1 January 2027; on the map those two precincts lie in Districts 2 and 3, and
District 1 holds Big Sandy 8 and most of Loma 7, where the race drew no vote.
The map does not show the district in force, so nothing is drawn there.

THE PRECINCT CHECK. Each district race on the 2024 and 2026 ballots in the
six counties is read from the Secretary of State's precinct-by-precinct files
(RESULTS), and each precinct's share of that race's votes, against its largest
federal or statewide race, is held to the share of its 2020 populated blocks'
people (data/app/population) the map puts inside that district, using the
precinct outlines this app ships (data/app/mt-precincts.json). A precinct whose
race drew a tenth of its ballots or more must have some of its people inside,
and one whose race drew no vote must have at most a twentieth of its people
inside, or no more than 25. On 2026-12-03 all 16 races, in 167 precinct
readings, passed: Madison's Sheridan precinct gave District 1 63% of its
ballots in 2024 and the map puts 78% of its people there, Twin Bridges gave
it 5 of 883 and the map 6 of 1,309 people, Wolf Point Northside gave
Roosevelt's District 2 49% and the map 52%. The 2020 and 2022 files name
Blaine's and Deer Lodge's precincts as they were before those counties
renumbered them, so they are not read. ROOSEVELT'S LINE BETWEEN DISTRICTS 1
AND 3 has had no race since the county's map was updated (July 2023): in
2020, North Poplar Mineral Bench gave District 1 88% of its ballots and in
2022 gave District 3 none, where today's map puts 93 of its 259 people in
District 3. That is either a line the county moved after 2022 or a line the
map has wrong, and gap mt-commission-district-maps asks the county which.

MADISON VOTED FOR FIVE COMMISSIONERS. On the 2026 ballot "Number of county
commissioners" drew 2,715 votes for five members and 2,230 for three; the map
draws the three districts in force until the county draws new ones, and the
card says so (NOTES).

THE TERMS. The shapefile's metadata (read 2026-12-03) gives the State Library
as publisher and says the data are "for informational purposes only" and not
"suitable for legal, engineering, or surveying purposes": a disclaimer, with
no ban on copying and no credit condition. The card names the source.
"""

import csv
import hashlib
import io
import json
import os
import re
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts"))
sys.path.insert(0, HERE)
import published_district_layers as psb  # noqa: E402
from scraper_common import UA_HEADERS_ROSTER_BOT, UA_ROSTER_BOT, require_robots_once  # noqa: E402

LABEL = "build_mt_commission_districts"
MAP = ("https://ftpgeoinfo.msl.mt.gov/Data/Spatial/MSDI/AdministrativeBoundaries/"
       "MontanaCountyCommissionerDistricts_shp.zip")
STEM = "MontanaCountyCommissionerDistricts"
RESULTS = {
    "2024": "https://sosmt.gov/docs/32/results/66992/2024_general_precinct_by_precinct",
    "2026": ("https://sosmt.gov/docs/31/post-election/78070/"
             "2026-general-election-precinct-by-precinct-report"),
}
# districts per county, read 2026-12-03, for the counties whose commissioners
# are elected by district
DRAWN = {"Big Horn": 3, "Blaine": 3, "Deer Lodge": 5, "Madison": 3, "Roosevelt": 3,
         "Rosebud": 3}
NOTES = {
    "Madison": ("On November 3, 2026, Madison County's voters chose a board of five "
                "commissioners serving four-year terms. This map draws the three districts "
                "in force until the county draws new ones."),
}
RECORDS = 177
APP = os.path.join(HERE, "..", "data", "app")
ROSTER = os.path.join(APP, "mt-county-commissioners.json")
PRECINCTS = os.path.join(APP, "mt-precincts.json")
POPULATION = os.path.join(APP, "population")
# the precinct check's thresholds (THE PRECINCT CHECK above)
VOTED = 0.10
UNVOTED_SHARE, UNVOTED_PEOPLE = 0.05, 25
EVERY_VOTER = re.compile(r"^(PRESIDENT|UNITED STATES SENATOR|UNITED STATES REPRESENTATIVE|"
                         r"GOVERNOR)")


def get(url, timeout=180):
    import urllib.request  # noqa: PLC0415
    require_robots_once(url, UA_ROSTER_BOT, headers=UA_HEADERS_ROSTER_BOT, label=LABEL)
    req = urllib.request.Request(url, headers=dict(UA_HEADERS_ROSTER_BOT))
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def fetch_map(spec, geometry=True):
    """Every record of the State Library's shapefile, in longitude and latitude."""
    import shapefile  # noqa: PLC0415  (pyshp)
    body = get(MAP)
    z = zipfile.ZipFile(io.BytesIO(body))
    names = {n.rsplit("/", 1)[-1]: n for n in z.namelist()}
    for ext in (".shp", ".shx", ".dbf", ".prj"):
        if STEM + ext not in names:
            psb.fail(spec, "the zip no longer holds %s%s: %r" % (STEM, ext, sorted(names)))
    reader = shapefile.Reader(shp=io.BytesIO(z.read(names[STEM + ".shp"])),
                              shx=io.BytesIO(z.read(names[STEM + ".shx"])),
                              dbf=io.BytesIO(z.read(names[STEM + ".dbf"])))
    to_lnglat = None
    if geometry:
        from pyproj import CRS, Transformer  # noqa: PLC0415
        prj = z.read(names[STEM + ".prj"]).decode("utf-8")
        to_lnglat = Transformer.from_crs(CRS.from_wkt(prj), "EPSG:4326", always_xy=True)
    records = []
    for sr in reader.iterShapeRecords():
        p = sr.record.as_dict()
        rec = {"properties": {"COUNTY": str(p.get("COUNTY") or "").strip(),
                              "DISTRICTNO": str(p.get("DISTRICTNO") or "").strip(),
                              "SOURCE": str(p.get("SOURCE") or "").strip(),
                              "LAST_UPDAT": str(p.get("LAST_UPDAT") or ""),
                              "Shape_Area": p.get("Shape_Area")}}
        if geometry:
            rec["geometry"] = lnglat(sr.shape.__geo_interface__, to_lnglat)
        records.append(rec)
    if len(records) != RECORDS:
        psb.fail(spec, "the map holds %d records; it held %d on 2026-12-03. Read it before "
                 "changing RECORDS" % (len(records), RECORDS))
    return records, {"layer_edited": None, "item": None,
                     "sha256": hashlib.sha256(body).hexdigest()}


def lnglat(geom, tr):
    def ring(r):
        xs, ys = tr.transform([c[0] for c in r], [c[1] for c in r])
        return [[round(x, 7), round(y, 7)] for x, y in zip(xs, ys)]
    if geom["type"] == "Polygon":
        return {"type": "Polygon", "coordinates": [ring(r) for r in geom["coordinates"]]}
    return {"type": "MultiPolygon",
            "coordinates": [[ring(r) for r in poly] for poly in geom["coordinates"]]}


def read(props):
    county, num = props.get("COUNTY"), props.get("DISTRICTNO")
    if county not in DRAWN:
        return None
    if not re.match(r"^[1-9]$", num or "") or not 1 <= int(num) <= DRAWN[county]:
        psb.fail(SPEC, "%s: a record numbered %r, outside 1 to %d" % (county, num, DRAWN[county]))
    name = county + " County"
    out = {"key": "%s-%s" % (slug(county), num), "county": name, "seat": int(num),
           "label": "%s Commissioner District %s" % (name, num)}
    if county in NOTES:
        out["note"] = NOTES[county]
    return out


def every_district_once(feats):
    roster = json.load(open(ROSTER, encoding="utf-8"))
    boards = {c["county"]: c for g, c in roster.items() if not g.startswith("_")}
    for county, want in DRAWN.items():
        name = county + " County"
        got = sorted(f["properties"]["seat"] for f in feats if f["properties"]["county"] == name)
        if got != list(range(1, want + 1)):
            psb.fail(SPEC, "%s: districts %r on the map, expected 1 to %d" % (name, got, want))
        board = boards.get(name) or {}
        if board.get("elected") != "byDistrict":
            psb.fail(SPEC, "%s: the County card's file says its commissioners are elected %r, "
                     "and this layer draws only counties elected by district"
                     % (name, board.get("elected")))
        seats = sorted(s["seat"] for s in board.get("seats") or [])
        if seats != ["District %d" % n for n in got]:
            psb.fail(SPEC, "%s: the map draws districts %r and the County card's file names "
                     "seats %r; the two must agree" % (name, got, seats))
    # the precinct check reads the Secretary of State's files, so it runs on a
    # build only: --check stays offline and --watch reads no geometry
    if not {"--check", "--watch"} & set(sys.argv) and all(f.get("geometry") for f in feats):
        precinct_check(feats)


def result_rows(year, body):
    """(county, precinct, race, votes) from one year's precinct-by-precinct file."""
    if body[:2] == b"PK":
        import openpyxl  # noqa: PLC0415
        wb = openpyxl.load_workbook(io.BytesIO(body), read_only=True, data_only=True)
        rows = wb[wb.sheetnames[0]].iter_rows(values_only=True)
        head = [str(h or "").strip() for h in next(rows)]
        cols = [head.index(c) for c in ("CountyName", "PrecinctName", "Race Name", "Votes")]
    else:
        rows = csv.reader(io.StringIO(body.decode("utf-8-sig")), delimiter="\t")
        head = [h.strip() for h in next(rows)]
        cols = [head.index(c) for c in ("County", "Precinct", "Race", "Votes")]
    for r in rows:
        if len(r) > max(cols) and r[cols[2]]:
            yield (str(r[cols[0]] or "").strip().upper(), " ".join(str(r[cols[1]]).split()).upper(),
                   " ".join(str(r[cols[2]]).split()).upper(), int(r[cols[3]] or 0))


def precinct_check(feats):
    from shapely.geometry import Point, shape  # noqa: PLC0415  (build-time only)
    from shapely.prepared import prep  # noqa: PLC0415
    import build_mt_county_commissioners as roster_builder  # noqa: PLC0415  (its seat reader)
    by_name = {}
    for county in DRAWN:
        by_name[county.upper()] = county + " County"
    drawn = {(f["properties"]["county"], f["properties"]["seat"]): prep(shape(f["geometry"]))
             for f in feats}
    precincts, people = {}, {}
    for f in json.load(open(PRECINCTS, encoding="utf-8"))["features"]:
        p = f["properties"]
        if p["county"] in by_name.values():
            precincts[(p["county"], p["name"].upper())] = (shape(f["geometry"]), p["countyFips"])
    readings, races, wrong = 0, 0, []
    for year, url in sorted(RESULTS.items()):
        race_votes, top = {}, {}
        for county, precinct, race, votes in result_rows(year, get(url)):
            name = by_name.get(county)
            if not name:
                continue
            if EVERY_VOTER.match(race):
                key = (name, precinct, race)
                top[key] = top.get(key, 0) + votes
            seat = roster_builder.seat_of(roster_builder.core(race, county.title()))
            if seat and seat[0].startswith("District "):
                race_votes.setdefault((name, int(seat[0].split()[1])), {}).setdefault(precinct, 0)
                race_votes[(name, int(seat[0].split()[1]))][precinct] += votes
        for (name, num), votes in sorted(race_votes.items()):
            races += 1
            district = drawn[(name, num)]
            for (cty, precinct), (outline, fips) in sorted(precincts.items()):
                if cty != name:
                    continue
                if fips not in people:
                    blocks = json.load(open(os.path.join(POPULATION, fips + ".json"),
                                            encoding="utf-8"))["points"]
                    people[fips] = [(Point(b[0], b[1]), b[2]) for b in blocks if b[2] > 0]
                inner = [(pt, n) for pt, n in people[fips] if outline.contains(pt)]
                total = sum(n for _, n in inner)
                inside = sum(n for pt, n in inner if district.contains(pt))
                ballots = max([v for (c, p, _), v in top.items() if c == name and p == precinct]
                              or [0])
                if not ballots or not total:
                    continue
                readings += 1
                got = votes.get(precinct, 0)
                if (got >= VOTED * ballots and inside == 0) or \
                        (got == 0 and inside > UNVOTED_SHARE * total and inside > UNVOTED_PEOPLE):
                    wrong.append("%s %s District %d, %s: %d of %d ballots, %d of %d people inside"
                                 % (year, name, num, precinct, got, ballots, inside, total))
    if wrong:
        psb.fail(SPEC, "%d precinct reading(s) disagree with the map: %s"
                 % (len(wrong), "; ".join(wrong[:12])))
    if races < 16:
        psb.fail(SPEC, "the precinct check read %d district races; it read 16 on 2026-12-03"
                 % races)
    print("  precinct check: %d district races, %d precinct readings, every one agreeing "
          "with the map" % (races, readings))


SPEC = psb.Spec(
    tag="mt",
    label=LABEL,
    layer=MAP,
    user_agent=UA_ROSTER_BOT,
    out_fields="COUNTY,DISTRICTNO",
    expect=sum(DRAWN.values()),
    expect_groups=len(DRAWN),
    read=read,
    out_file="mt-commission-districts.json",
    group="county",
    group_nouns=("county", "counties"),
    card_noun="county commissioner district card",
    interval="4",
    measure_field="Shape_Area",
    skipped_records=RECORDS - sum(DRAWN.values()),
    required=("key", "county", "seat", "label"),
    extra_check=every_district_once,
    fetcher=fetch_map,
    card_claims=(
        "the Montana State Library's map of county commissioner districts",
    ),
)

if __name__ == "__main__":
    psb.main(SPEC, __doc__)
