#!/usr/bin/env python3
"""
Build md/data/app/md-commission-districts.json: the districts whose own voters
elect a Maryland county's council members or commissioners, in the 13
counties that elect some or all of them that way.

    python3 md/scripts/build_md_commission_districts.py            # fetch, check, write
    python3 md/scripts/build_md_commission_districts.py --check    # offline
    python3 md/scripts/build_md_commission_districts.py --watch    # has a map changed?

The work is scripts/city_ward_maps.py, which draws Florida's, Arizona's and
Texas's county board districts with the same county outline and census
checks; this file says where each county's districts come from. WHICH
districts are drawn is read from the seats file the County card is built from
(md/data/source/md-county-commission-seats.json): every seat that file says
one district's voters elect. The ten counties whose whole electorate elects
every member are not drawn, and neither are the at-large seats of the
counties that have both.

TWO ROUTES. No state office publishes a map of county council districts (the
Department of Planning's election boundaries service on MD iMAP draws
congressional and legislative districts and precincts, and its precinct layer
carries no council field). The State Board of Elections does publish, for the
2026 general election, the district every precinct is in
(md/data/source/md-precinct-districts.json, written by
md/scripts/build_md_precinct_districts.py from its precinct reference file),
and in every one of the 13 counties each precinct is in one district. So a
county's districts are drawn either from the county's own map or from that
list, by merging the precincts of each district on the Department of
Planning's 2026 precinct map (layer 2 of MD_ElectionBoundaries, the map the
Voting Precinct layer draws). The county's own map is used where its licence
allows it and it leaves no more 2020 census residents outside every district
than the precinct route does; elsewhere the precinct route. Measured
2026-12-09 with the districtry token, robots.txt first (services*.arcgis.com
answer robots.txt with HTTP 403, which reads as no policy; mdgeodata.md.gov
and the counties' servers answer 404, which allows all). Only each layer's
district or precinct field and geometry are read; the fields that carry a
member's name, telephone or e-mail address never are.

FROM THE COUNTY'S OWN MAP:
  * Frederick (24021): fcgis.frederickcountymd.gov Elections/MapServer/8,
    "Council District", the county's own server: 74 records, one per
    precinct, each carrying COUNCIL_DIST 1 to 5, merged into the five
    districts. No licence text. (The precinct map is older here: eight
    precincts on it, holding 71 people, are not on the 2026 list.)
  * Montgomery (24031): geohub.montgomerycountymd.gov Boundaries/
    Council_Districts/FeatureServer/0, the county's own server (item
    977af9e2, edited 10 November 2026), seven records in COUNCIL. Its terms
    disclaim warranty; its description says it supports "election-related
    activities" and "public information", and its credits say the Board of
    Elections gave the legal descriptions.
  * Wicomico (24045): "Wicomico Councilmanic Districts 2025 (7 Districts)",
    published by the City of Salisbury's GIS organisation and credited to
    Wicomico County GIS (item 5553360f, edited 30 June 2026), seven records in
    DISTRICT. Its terms: "The Data can be freely distributed as long as the
    metadata entry is not modified or deleted. Any data derived from the Data
    must acknowledge the City of Salisbury in the metadata." This file is
    derived from it, so its record and the card name the City of Salisbury.

FROM THE STATE'S PRECINCTS (ten counties), and why not the county's map:
  * Anne Arundel (24003): the county's map (gis.aacounty.org OpenData/
    Political_OpenData/MapServer/4, CNCLDIST) leaves 953 people, in eight
    census blocks 4 to 217 m outside its lines, in no district; the precinct
    route leaves none.
  * Baltimore County (24005): the county's map (Political/MapServer/3)
    leaves 172 outside every district, the precinct route 103.
  * Carroll (24013): the county's item licence says it provides the data
    "for your personal use", which this app is not.
  * Charles (24017): the county's map (CommDistricts_2022) puts 24 people's
    census blocks in two districts; the precinct route puts none in two.
  * Dorchester (24019): the county's map (Council_Districts, its copyright
    line dated 2018) puts three 2026 precincts in another district than the
    list does, and its districts differ by 14.49% on the 2020 census.
  * Harford (24025): the county's map is shared under the Creative Commons
    Attribution-NonCommercial-ShareAlike licence, which would keep it out of
    the downloads commercial newsrooms may use; the precincts draw the same
    districts (63 of 63 precincts agree with it).
  * Howard (24027): an ArcGIS Online search found no map of the council
    districts published by the county.
  * Prince George's (24033): the county's council district layer
    (councildist) draws the 2011 map, which puts four 2026 precincts in
    another district and differs by 17.06% on the 2020 census.
  * Somerset (24039): the county's commissioner district layer names each
    district only by its member, a field this app does not read.
  * Worcester (24047): an ArcGIS Online search found no map of the
    commissioner districts published by the county.

PRECINCTS ON THE MAP THAT THE 2026 LIST DOES NOT NAME are left out (each
holds no one in the 2020 census unless a count is given): Anne Arundel
01-098, 01-099, 04-098, 04-099 and 07-099; Carroll 04-008 and 05-007;
Prince George's 29 (PG_LEFT_OUT, five of them holding 88 people; 20 are
under 1.5 km round). Dorchester's 01-002
(13 people) and 01-003 are drawn in District 5: the 2026 list names one
precinct in Election District 1, 01-001, in District 5, and both border
District 5 alone.

THE CHECKS, on every build:
  * the census check (census_check in scripts/city_ward_maps.py): every
    populated 2020 census block is placed in its district, and the build
    stops if the largest and smallest districts differ by more than
    MAX_RANGE of the even share, if anyone is in two districts, or if anyone
    is in none beyond NOWHERE_MAX;
  * the precinct check (precincts_agree below): the interior point of every
    2026 precinct on the Voting Precinct layer's file lies in the district
    the list names for it. On the three own maps this tests the map; on the
    precinct route it tests the merge.

THE CARD. The County Council or Commission District layer is the engine's
registerCityWardLayer, given the County card's roster: the district, the
member its voters elect, how the seats are elected and where the names come
from, then whose map the line is drawn from, to within 4 metres.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts"))
import city_ward_maps as cwm  # noqa: E402

# the most a county's largest and smallest districts may differ, as a share of
# the even share of its 2020 census population (THE CHECKS above)
MAX_RANGE = 10.0
# county -> a wider limit, each a measured spread (2026-12-09) for a county
# whose districts the precinct check shows are the ones the 2026 election used
RANGE_MAX = {
    # 10.15%: Districts 1 to 4 hold 89,862 to 90,412 people and 5 to 9 hold
    # 97,556 to 99,502; all 258 precincts lie in their listed district
    "24005": 10.2,
    # 65.88%: one census block, at -75.70434,38.15732 in District 1, holds
    # 3,258 of the county's 24,620 people; without it the five districts
    # hold 4,063 to 4,591
    "24039": 66.0,
}
# county -> the 2020 census people the districts leave in no district, each a
# measured count (2026-12-09) of blocks in gaps between precincts or in a
# precinct left out
NOWHERE_MAX = {
    "24005": 103,  # three blocks, up to 174 m outside
    "24013": 5,    # one block, 39 m outside
    "24033": 109,  # six blocks, up to 134 m outside, most in precincts left out
}

APP = os.path.join(HERE, "..", "data", "app")
with open(os.path.join(HERE, "..", "data", "source", "md-precinct-districts.json"),
          encoding="utf-8") as fh:
    LISTED = json.load(fh)["counties"]

# Dorchester's 01-002 and 01-003 are drawn in District 5 because the list
# names one precinct in Election District 1, in District 5 (PRECINCTS ON THE MAP
# above); stop if that changes.
if {k: v for k, v in LISTED["24019"].items() if k.startswith("01-")} != {"01-001": "5"}:
    raise SystemExit("build_md_commission_districts: FATAL: the 2026 list's Election "
                     "District 1 in Dorchester County is no longer one precinct in District 5")

IMAP = ("https://mdgeodata.md.gov/imap/rest/services/Boundaries/MD_ElectionBoundaries/"
        "FeatureServer/2")
PRECINCT_MAP = ("the State Board of Elections' 2026 list of the district each precinct is "
                "in, on the Maryland Department of Planning's 2026 precinct map")


# Each county's Census outline takes in its water, which a precinct map mostly
# leaves undrawn: the share of the outline the districts cover (measured
# 2026-12-09) is Anne Arundel 79.7% (water 29.4% of the outline), Baltimore
# County 89.3% (12.2%), Charles 72.5% (28.8%), Dorchester 58.5% (45.0%),
# Harford 83.5% (17.0%) and Somerset 54.6% (47.6%), the water shares as
# md/scripts/build_md_precincts.py records them, and 96.8% or more elsewhere.
# `covers` is set a few points under each.
def own(geoid, layer, field, pattern, records, drawn_from, covers=95.0, **kw):
    return cwm.Source(geoid, layer, field, pattern, records=records, covers=covers,
                      outside=5.0, drawn_from=drawn_from, **kw)


def prec(geoid, records, parts, left_out=(), also=None, covers=95.0, **kw):
    where = "COUNTY='%s'" % geoid
    if left_out:
        where += " AND LABEL NOT IN (%s)" % ",".join("'%s'" % p for p in left_out)
    rename = dict(LISTED[geoid])
    rename.update(also or {})
    return cwm.Source(geoid, IMAP, "LABEL", r"(\d\d-\d\d\d)", records=records, covers=covers,
                      outside=5.0, drawn_from=PRECINCT_MAP, where=where, parts=parts,
                      rename=rename, dissolve=True, **kw)


PG_LEFT_OUT = ("02-096", "02-097", "02-098", "02-099", "06-097", "06-098", "06-099",
               "07-098", "07-099", "09-015", "09-099", "13-099", "14-099", "16-098",
               "16-099", "18-099", "19-098", "19-099", "20-097", "20-098", "20-099",
               "21-091", "21-092", "21-094", "21-095", "21-096", "21-097", "21-098",
               "21-099")

SOURCES = (
    prec("24003", 195, 188, left_out=("01-098", "01-099", "04-098", "04-099", "07-099"),
         covers=75.0),
    prec("24005", 258, 249, covers=85.0),
    prec("24013", 49, 44, left_out=("04-008", "05-007")),
    prec("24017", 34, 30, covers=70.0),
    prec("24019", 46, 41, also={"01-002": "5", "01-003": "5"}, covers=55.0),
    own("24021", "https://fcgis.frederickcountymd.gov/server_pub/rest/services/Elections/"
        "Elections/MapServer/8", "COUNCIL_DIST", r"([1-5])", 74,
        "Frederick County's own map of its council districts", parts=69, dissolve=True),
    prec("24025", 63, 57, covers=80.0),
    prec("24027", 67, 62),
    own("24031", "https://geohub.montgomerycountymd.gov/mapping1/rest/services/Boundaries/"
        "Council_Districts/FeatureServer/0", "COUNCIL", r"([1-7])", 7,
        "Montgomery County's own map of its council districts"),
    prec("24033", 326, 317, left_out=PG_LEFT_OUT),
    prec("24039", 23, 18, covers=50.0),
    own("24045", "https://services6.arcgis.com/Hx8jJ6McXQ0jnqLk/arcgis/rest/services/"
        "Wicomico_Councilmanic_Districts_2025/FeatureServer/1", "DISTRICT", r"([1-7])", 7,
        "the City of Salisbury's map of Wicomico County's council districts"),
    prec("24047", 20, 13),
)


def precincts_agree(spec, feats):
    """Each 2026 precinct's interior point on the Voting Precinct layer's file
    lies in the district the State Board of Elections lists it in."""
    from shapely.geometry import shape  # noqa: PLC0415  (build-time only)
    from shapely.prepared import prep  # noqa: PLC0415
    with open(os.path.join(APP, "md-precincts.json"), encoding="utf-8") as fh:
        precincts = json.load(fh)["features"]
    problems = []
    for geoid in sorted({s.geoid for s in spec.sources.values()}):
        shapes = [(f["properties"]["ward"], prep(shape(f["geometry"]).buffer(0)))
                  for f in feats if f["properties"]["geoid"] == geoid]
        agree, wrong, outside = 0, [], []
        for p in precincts:
            label = p["properties"]["name"]
            if p["properties"]["countyFips"] != geoid or label not in LISTED[geoid]:
                continue
            pt = shape(p["geometry"]).representative_point()
            hits = [w for w, g in shapes if g.contains(pt)]
            if not hits:
                outside.append(label)
            elif hits != [LISTED[geoid][label]]:
                wrong.append("%s in %s, listed in %s" % (label, "/".join(hits),
                                                         LISTED[geoid][label]))
            else:
                agree += 1
        name = spec.cities[geoid]["name"]
        print("  %-24s %d precincts in their listed district, %d in another, %d in none %s"
              % (name, agree, len(wrong), len(outside), " ".join(outside)))
        if wrong:
            problems.append("%s: %d precincts lie in another district than the State Board of "
                            "Elections lists: %s" % (name, len(wrong), "; ".join(wrong)))
        if outside:
            problems.append("%s: %d precincts' interior points lie in no district: %s"
                            % (name, len(outside), " ".join(outside)))
    return problems


CENSUS = cwm.census_check(MAX_RANGE, NOWHERE_MAX, RANGE_MAX)

SPEC = cwm.Spec(
    tag="md",
    label="build_md_commission_districts",
    user_agent="districtry/1.0 (+https://districtry.com/md/)",
    seats_file="md-county-commission-seats.json",
    out_file="md-commission-districts.json",
    sources=SOURCES,
    undrawn={},
    outlines=cwm.county_outlines,
    outlines_from="md/data/app/state-counties.json (the Census Bureau's county outlines)",
    nouns=("county", "counties"),
    card_noun="council or commission district card",
    extra_check=lambda spec, feats: CENSUS(spec, feats) + precincts_agree(spec, feats),
    # each county's first district's shapely representative point on the
    # shipped file, measured 2026-12-09, each inside its county on the County
    # layer's file
    inside=(
        (-76.69092, 39.17198, "24003-1", "a point in Anne Arundel County"),
        (-76.72708, 39.26014, "24005-1", "a point in Baltimore County"),
        (-77.13117, 39.60102, "24013-1", "a point in Carroll County"),
        (-76.91547, 38.44070, "24017-1", "a point in Charles County"),
        (-76.06776, 38.42296, "24019-1", "a point in Dorchester County"),
        (-77.52175, 39.35294, "24021-1", "a point in Frederick County"),
        (-76.28958, 39.38312, "24025-A", "a point in Harford County"),
        (-76.81835, 39.25315, "24027-1", "a point in Howard County"),
        (-77.16999, 39.01029, "24031-1", "a point in Montgomery County"),
        (-76.88350, 39.06462, "24033-1", "a point in Prince George's County"),
        (-75.67737, 38.16041, "24039-1", "a point in Somerset County"),
        (-75.59369, 38.44393, "24045-1", "a point in Wicomico County"),
        (-75.35679, 38.13839, "24047-1", "a point in Worcester County"),
    ),
    # each county's shapely representative point on the County layer's file,
    # measured 2026-12-09; the whole county elects every member in Calvert and
    # Allegany, and Baltimore City is governed by its city council
    outside=(
        (-76.55366, 38.53691, "a point in Calvert County"),
        (-78.59525, 39.58063, "a point in Allegany County"),
        (-76.62049, 39.28397, "a point in Baltimore City"),
    ),
)

if __name__ == "__main__":
    cwm.main(SPEC, __doc__)
