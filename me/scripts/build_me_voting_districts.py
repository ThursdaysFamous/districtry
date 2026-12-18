#!/usr/bin/env python3
"""
Build me/data/app/me-voting-districts.json: the voting districts of the six
Maine counties the Census Bureau's 2020 voting districts cover, every town and
city there, with the wards or districts of the cities and towns that vote by
ward drawn from each one's own map where it publishes one.

    python3 me/scripts/build_me_voting_districts.py            # fetch, check, write
    python3 me/scripts/build_me_voting_districts.py --check    # offline
    python3 me/scripts/build_me_voting_districts.py --watch    # has any map changed?

The work is scripts/published_district_layers.py; this file assembles the
layer from several maps (its `fetcher`) and says what to expect of each.

WHY THIS LAYER (Adam, 2026-11-30, "Draw split towns' wards", then "Use each
city's own map" on the card asking how to find Maine's towns that vote by
ward): nearly every Maine town votes as one district, so the town is the
answer, and the places that vote by ward are the work. No state office
publishes a map of any Maine ward, and the one list of every town's voting
places, the Secretary of State's "Voting Place Report", is on a site that
refuses this project's reader (maine.gov answered 403, 2026-11-29), so which
towns vote by ward is read from the Census Bureau instead.

WHICH TOWNS VOTE BY WARD. The Census Bureau's 2020 voting districts
(TIGERweb tigerWMS_Census2020, layer 58, read 2026-11-30), which the state
drew for the 2020 census, cover only six of Maine's sixteen counties:
Androscoggin, Cumberland, Kennebec, Sagadahoc, Waldo and York, 199 districts
for 826,128 people. In them twelve places are split, and SPLIT below lists
them with the Census's own word for one part; every other town and city in the
six counties is one district. The other ten counties have no such list, so
this layer stops at the six counties' lines and a point beyond them gets the
empty note; the gap record me-voting-districts says what would close it.

THE MAPS, each read 2026-11-30 from the city's or town's own account, none
with a licence or a restriction in its item:
  * Portland: "Council Districts", layer 112 of Political/Council_Districts
    on gis.portlandmaine.gov, 5 records, the map me/scripts/
    build_me_city_wards.py reads (effective June 2022). The city says "Your
    district is the same as your ward", and it divides its wards into
    precincts (11 in the Census's 2020 districts), which no map it publishes
    draws, so the card says so.
  * Lewiston: "Wards - City Council", layer 0 of Public/Wards_council on
    maps2.lewistonmaine.gov, 7 records (effective January 1, 2024), the map
    build_me_city_wards.py reads.
  * Auburn: "Wards", layer 6 of the ElectedOfficials service in the City of
    Auburn's ArcGIS Online account (item 2f800ece86204298a09d10265c179420,
    credited "City of Auburn, State of Maine"), 7 records: five wards with
    EFFECTIVEDATE 7/1/2015 and two "At Large" records of the whole city,
    which the query leaves out. The item says "Last update of district
    lines, 2015".
  * Brunswick: "Brunswick Council-Voting Districts", layer 0 of the Town of
    Brunswick's Brunswick_Council_Voting_Districts service (item
    fa1d7253631c44c38fbc2b582d8c55ea, account jhanscom@brunswickme.gov),
    7 records, field DistNew, last edited 2024-05-16. The same account's
    "Brunswick Voting Districts 2016" is the older map.
  * Westbrook: "Wards", layer 177 of the City of Westbrook's Voting service
    (item 5e495c618c534b6fa611e3545c3fe3f3, account admin_westbrook), 5
    records, last edited 2026-03-16. The same service's polling place layers
    are not read.
THE MAPS ARE THE ONES IN FORCE as far as 2020 population shows (printed by
covers_the_counties on every build, from the Census 2020 blocks): Portland's
districts hold 13,497 to 13,816 people, Lewiston's wards 5,128 to 5,496,
Brunswick's districts 3,078 to 3,147 and Westbrook's wards 3,977 to 4,226,
each drawn on the 2020 census; Auburn's 4,615 to 5,040, the same as the
Census's 2020 Auburn wards ward for ward, so its 2015 lines are the ones the
city still votes in, within 9% of each other.

Each map is cut to the Census Bureau's outline of its town (the county
subdivision, which is what every other district here is), so no point lands
in a ward and a neighbouring town at once.

NOT DRAWN, because no current map of their wards could be found that this
project may read, measured 2026-11-30: Saco (7 wards), whose own "Wards" layer
(layer 3 of Saco_Viewer_Other in the City of Saco's account, item
97f522b678ac4388914014dc8138039e, 11 records for 7 wards) is not the map in
force as far as can be measured: its wards hold 2,348 to 3,359 people in
2020, 35% apart, so it was not drawn on the 2020 census, and it is not the
map the Census's 2020 districts drew either (those hold 2,641 to 3,215
people per ward; Ward 4's intersection over union with the Census's is
0.21, Ward 6's 0.55);  South Portland (5 districts; its own map
server, arcweb.southportland.org, reset the connection to robots.txt three
times, which reads as disallow all), Augusta (4 wards), Waterville (7), Bath
(7) and Sanford (3), for which ArcGIS Online holds no ward or voting layer
in or over the city, and Belfast (5), whose only copy online is a private
account's tracing of the city's PDF whose licence says "Do not reference
without written consent". The card names the ward count and says to ask the
city clerk.

THE TOWNS. Every other district is a county subdivision from the Census
Bureau's TIGERweb (Places_CouSub_ConCity_SubMCD, layer 1, the January 1, 2026
vintage the Town or City layer's tiles are mirrored from), so the town on
this card and on the Town or City card are the same shape.

A POINT LANDS IN ONE DISTRICT, measured on every build and every --check
(covers_the_counties): the internal point of every populated Census 2020
block in the six counties (me/data/app/population/) must land in exactly
one district, and the population of each drawn ward is printed, which is how
each map's age shows: a map drawn after 2020 holds wards of close to equal
2020 population.
"""

import json
import os
import re
import sys
import types

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts"))
import published_district_layers as psb  # noqa: E402
import statewide_precincts as sp  # noqa: E402

COUSUBS = ("https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/"
           "Places_CouSub_ConCity_SubMCD/MapServer/1")
TOWN_FIELDS = "GEOID,BASENAME,NAME,COUNTY,LSADC,AREALAND,AREAWATER"
POPULATION = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "app",
                          "population")

# the six counties the Census Bureau's 2020 voting districts cover
COUNTIES = {"001": "Androscoggin", "005": "Cumberland", "011": "Kennebec",
            "023": "Sagadahoc", "027": "Waldo", "031": "York"}

# the places those districts split, with the Census's word for a part and how
# many parts (tigerWMS_Census2020 layer 58, read 2026-11-30)
SPLIT = {
    "Portland": ("Precinct", 11), "Lewiston": ("Ward", 7), "Waterville": ("Ward", 7),
    "Bath": ("Ward", 7), "Brunswick": ("Voting District", 7), "Saco": ("Ward", 7),
    "Auburn": ("Ward", 5), "Westbrook": ("Ward", 5), "South Portland": ("District", 5),
    "Belfast": ("Ward", 5), "Augusta": ("Ward", 4), "Sanford": ("Ward", 3),
}


class Map(object):
    """One place's own map of its wards: the field and pattern that read the
    number, how many records and wards, the word the card uses, whose map it
    is, and the least share of the place's 2020 population it must hold."""

    def __init__(self, town, layer, field, pattern, records, wards, word, drawn_from,
                 where="1=1"):
        self.town = town
        self.layer = layer
        self.field = field
        self.pattern = re.compile(pattern)
        self.records = records
        self.wards = wards
        self.word = word
        self.drawn_from = drawn_from
        self.where = where


MAPS = (
    Map("Portland", "https://gis.portlandmaine.gov/maps/rest/services/Political/"
        "Council_Districts/FeatureServer/112", "NAME", r"([1-5])", 5, 5, "District",
        "the City of Portland's own map of its council districts"),
    Map("Lewiston", "https://maps2.lewistonmaine.gov/arcgis/rest/services/Public/"
        "Wards_council/MapServer/0", "WARD", r"([1-7])", 7, 7, "Ward",
        "the City of Lewiston's own map of its wards"),
    Map("Auburn", "https://services1.arcgis.com/4nU7cbKqLfftauX2/arcgis/rest/services/"
        "ElectedOfficials/FeatureServer/6", "NAME", r"Ward ([1-5])", 5, 5, "Ward",
        "the City of Auburn's own map of its wards", where="DISTRICTID <> 'At Large'"),
    Map("Brunswick", "https://services8.arcgis.com/WTosIGSFx8SISAaB/arcgis/rest/services/"
        "Brunswick_Council_Voting_Districts/FeatureServer/0", "DistNew", r"([1-7])", 7, 7,
        "District", "the Town of Brunswick's own map of its council and voting districts"),
    Map("Westbrook", "https://services5.arcgis.com/Cxl8RQ4PEBjdRbtW/arcgis/rest/services/"
        "Voting/FeatureServer/177", "Ward", r"([1-5])", 5, 5, "Ward",
        "the City of Westbrook's own map of its wards"),
)

# TIGERweb's legal/statistical area code for an unorganized territory: two in
# the six counties, Perkins UT (Sagadahoc) and Unity UT (Kennebec)
UT = "46"

# a piece of a drawn town its own map leaves out is drawn when it is at least
# this large; below it, it is where two drawings of one line differ
REMAINDER_MIN_M2 = 10000.0

# every populated block's internal point in the six counties lands in exactly
# one district: a miss is a hole in a ward map inside its town
COVER_MAX_MISSED = 0


def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def _layer(url, where, fields):
    return types.SimpleNamespace(
        label="build_me_voting_districts (%s)" % url.split("/services/")[1], layer=url,
        user_agent=SPEC.user_agent, out_fields=fields, where=where, page=None, pace=0.0,
        instance=SPEC.instance)


def _m2(geom):
    return sp._m2(geom)


def fetch_all(spec, geometry=True):
    """Every town of the six counties from TIGERweb, with each drawn place
    replaced by its own map's wards, each cut to the place's outline. Always
    read with geometry: the maps are small, and the measure each district
    carries is its area as read."""
    from shapely.geometry import mapping, shape  # noqa: PLC0415  (build-time only)
    from shapely.ops import unary_union  # noqa: PLC0415
    from shapely.validation import make_valid  # noqa: PLC0415

    where = "STATE='23' AND COUNTY IN (%s)" % ",".join("'%s'" % c for c in sorted(COUNTIES))
    towns, _meta = sp.fetch_layer(_layer(COUSUBS, where, TOWN_FIELDS), True)
    by_name = {}
    for rec in towns:
        p = rec["properties"]
        # an unorganized territory goes by its whole name ("Unity UT"), which
        # also tells it from the town of the same name in another county
        name = str(p.get("NAME" if p.get("LSADC") == UT else "BASENAME") or "").strip()
        if not name or p.get("COUNTY") not in COUNTIES:
            psb.fail(spec, "TIGERweb answered a county subdivision %r in county %r"
                     % (name, p.get("COUNTY")))
        if name in by_name:
            psb.fail(spec, "two county subdivisions in the six counties are named %s; key them "
                     "by county before building" % name)
        by_name[name] = rec
    missing = sorted(set(SPLIT) - set(by_name))
    if missing:
        psb.fail(spec, "TIGERweb has no county subdivision named %s" % ", ".join(missing))

    records, layers = [], {}
    drawn = {}
    for m in MAPS:
        if m.town not in SPLIT:
            psb.fail(spec, "%s has a ward map and is not split in the Census's 2020 voting "
                     "districts" % m.town)
        got, meta = sp.fetch_layer(_layer(m.layer, m.where, m.field), True)
        if len(got) != m.records:
            psb.fail(spec, "%s's map published %d records, and the builder expects %d. Read "
                     "the layer before changing the number" % (m.town, len(got), m.records))
        town = make_valid(shape(by_name[m.town]["geometry"]))
        wards = {}
        for rec in got:
            raw = (rec.get("properties") or {}).get(m.field)
            hit = m.pattern.fullmatch(str(raw).strip()) if raw is not None else None
            if not hit:
                psb.fail(spec, "%s: a record's %s reads %r, which the builder does not read "
                         "as a ward number" % (m.town, m.field, raw))
            n = str(int(hit.group(1)))
            part = sp._polygonal(make_valid(shape(rec["geometry"])))
            wards[n] = part if n not in wards else sp._polygonal(wards[n].union(part))
        if sorted(wards, key=int) != [str(i) for i in range(1, m.wards + 1)]:
            psb.fail(spec, "%s's map draws %s %s, and the builder expects 1 to %d"
                     % (m.town, m.word.lower() + "s", ", ".join(sorted(wards, key=int)),
                        m.wards))
        for n, whole in sorted(wards.items(), key=lambda kv: int(kv[0])):
            kept = sp._polygonal(whole.intersection(town))
            if kept.is_empty:
                psb.fail(spec, "%s %s %s lies wholly outside the Census outline of the town"
                         % (m.town, m.word, n))
            records.append({"geometry": json.loads(json.dumps(mapping(kept))), "properties": {
                "town": m.town, "county": COUNTIES[by_name[m.town]["properties"]["COUNTY"]],
                "ward": n, "word": m.word, "wards": m.wards, "drawnFrom": m.drawn_from,
                "_area": round(_m2(whole) / 1000.0)}})
        # the part of the town the map leaves out (most of it the town's water
        # in Casco Bay) is one district of its own, so a
        # point there is told to ask the clerk rather than told nothing; slivers
        # under REMAINDER_MIN_M2, where two drawings of one line differ, are not
        rest = sp._polygonal(town.difference(unary_union(list(wards.values()))))
        rest = [g for g in getattr(rest, "geoms", [rest]) if _m2(g) >= REMAINDER_MIN_M2]
        if rest:
            whole = sp._polygonal(unary_union(rest))
            records.append({"geometry": json.loads(json.dumps(mapping(whole))), "properties": {
                "town": m.town, "county": COUNTIES[by_name[m.town]["properties"]["COUNTY"]],
                "beyond": True, "word": m.word, "wards": m.wards, "drawnFrom": m.drawn_from,
                "_area": round(_m2(whole) / 1000.0)}})
        drawn[m.town] = True
        layers[m.town] = {"layer": m.layer, "records": len(got),
                          "layer_edited": meta.get("layer_edited")}
    for name, rec in sorted(by_name.items()):
        if name in drawn:
            continue
        p = rec["properties"]
        records.append({"geometry": rec["geometry"], "properties": {
            "town": name, "county": COUNTIES[p["COUNTY"]], "ut": p.get("LSADC") == UT,
            "_area": round((float(p.get("AREALAND") or 0) + float(p.get("AREAWATER") or 0))
                           / 1000.0)}})
    return records, {"layer_edited": None, "item": None, "layers": layers}


def read(props):
    town = props["town"]
    if props.get("beyond"):
        return {"key": slug(town + " beyond the ward map"), "label": town, "town": town,
                "county": props["county"], "beyond": "%d %ss" % (props["wards"],
                                                                 props["word"].lower()),
                "drawnFrom": props["drawnFrom"]}
    if props.get("ward"):
        ward = "%s %s" % (props["word"], props["ward"])
        out = {"key": slug(town + " " + ward), "label": "%s %s" % (town, ward), "town": town,
               "county": props["county"], "ward": ward, "wards": props["wards"],
               "drawnFrom": props["drawnFrom"]}
        if town == "Portland":
            out["precincts"] = True
        return out
    out = {"key": slug(town), "label": town, "town": town, "county": props["county"]}
    if props.get("ut"):
        out["ut"] = True
    elif town in SPLIT:
        word, n = SPLIT[town]
        out["split"] = "%d %ss" % (n, word.lower())
    return out


def covers_the_counties(feats):
    """Every populated block's internal point in the six counties lands in
    exactly one district; each drawn ward's 2020 population is printed."""
    if any(f.get("geometry") is None for f in feats):
        return
    index = psb.Index(feats)
    label = {f["properties"]["key"]: f["properties"] for f in feats}
    total = missed = two = people = 0
    per_ward, where_missed = {}, {}
    for fips in sorted(COUNTIES):
        with open(os.path.join(POPULATION, "23%s.json" % fips), encoding="utf-8") as fh:
            pts = json.load(fh)["points"]
        for lng, lat, pop in pts:
            hits = index.at((lng, lat))
            total += 1
            people += pop
            if not hits:
                missed += 1
                where_missed[COUNTIES[fips]] = where_missed.get(COUNTIES[fips], 0) + 1
                continue
            if len(hits) > 1:
                two += 1
            p = label[hits[0]]
            if p.get("ward"):
                per_ward[p["key"]] = per_ward.get(p["key"], 0) + pop
    if two:
        psb.fail(SPEC, "%d of %d populated blocks' points land in two voting districts"
                 % (two, total))
    if missed > COVER_MAX_MISSED:
        psb.fail(SPEC, "%d of %d populated blocks' points land in no voting district (%s); "
                 "the builder allows %d" % (missed, total, ", ".join(
                     "%s %d" % kv for kv in sorted(where_missed.items())), COVER_MAX_MISSED))
    towns = {}
    for key, pop in per_ward.items():
        towns.setdefault(label[key]["town"], []).append((label[key]["ward"], pop))
    print("coverage: all %d populated blocks (%d people) in one district each; 2020 people "
          "per ward: %s" % (total, people, "; ".join(
              "%s %s" % (t, ", ".join("%s %d" % w for w in sorted(
                  ws, key=lambda w: int(w[0].split()[-1]))))
              for t, ws in sorted(towns.items()))))


SPEC = psb.Spec(
    tag="me",
    label="build_me_voting_districts",
    layer=COUSUBS,
    user_agent="districtry/1.0 (+https://districtry.com/me/)",
    out_fields=TOWN_FIELDS,
    expect=166,
    expect_groups=138,
    read=read,
    out_file="me-voting-districts.json",
    group="town",
    group_nouns=("town or city", "towns and cities"),
    card_noun="voting district card",
    interval="4",
    measure_field="_area",
    extra_check=covers_the_counties,
    fetcher=fetch_all,
    card_claims=(
        "the Census Bureau's 2020 voting districts",
        "votes as one district",
    ),
    # each ward point is the one the place's own map puts in that ward,
    # queried on its server on 2026-11-30; each town named by TIGERweb then
    inside=(
        (-70.27387, 43.65185, "portland-district-2", "Portland's map: District 2"),
        (-70.20598, 44.09443, "lewiston-ward-5", "Lewiston's map: Ward 5"),
        (-70.28386, 44.08362, "auburn-ward-3", "Auburn's map: Ward 3"),
        (-69.96612, 43.91250, "brunswick-district-6", "Brunswick's map: District 6"),
        (-70.35979, 43.66088, "westbrook-ward-2", "Westbrook's map: Ward 2"),
        (-70.12000, 43.97000, "durham", "Durham, a town that votes as one district"),
        (-69.78000, 44.31000, "augusta", "Augusta, which votes by ward and is not drawn"),
    ),
    outside=(
        (-70.55000, 44.25000, "Paris, in Oxford County"),
        (-69.20000, 44.80000, "Plymouth, in Penobscot County"),
    ),
)

if __name__ == "__main__":
    psb.main(SPEC, __doc__)
