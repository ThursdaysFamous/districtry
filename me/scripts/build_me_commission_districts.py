#!/usr/bin/env python3
"""
Build me/data/app/me-commission-districts.json: the districts Maine's county
commissioners are elected from, from the state's own map of them.

    python3 me/scripts/build_me_commission_districts.py            # fetch, check, write
    python3 me/scripts/build_me_commission_districts.py --check    # offline
    python3 me/scripts/build_me_commission_districts.py --watch    # has either layer changed?

The work is scripts/published_district_layers.py, which other builders share;
this file says where the layers are, how to read one record and what to expect.

WHAT IS DRAWN. Two feature layers the Maine Office of GIS publishes for the
Secretary of State (read 2026-12-02 with the districtry token; robots.txt on
services1.arcgis.com answers HTTP 403, read as no policy):
  * "Maine Voting Districts 2021 County Commissioners" (LAYER_2021), which its
    service describes as the authoritative layer of the districts established
    in 2021 in the redistricting that followed the 2020 census: 58 records,
    every county's districts numbered from 1 (field `district`), the county
    named in `county`. Franklin County's three are not drawn from it (below).
  * "Maine Voting Districts 2024 County Commissioners Update" (LAYER_2024),
    which its service describes as Franklin County's new district assignments,
    in effect from 5 November 2024: five records. The Secretary of State's
    cycle list records Franklin's commission as five districts from
    1 January 2025, which is the board the County card names.
Together: 60 districts in all 16 counties, each county's count equal to the
seats the County card's file names (me/data/app/me-county-commissioners.json),
which the build checks.

THE TOWN CHECK. Each seat in the County card's file lists the towns its last
race was tabulated in, whole (`towns`) or in part (`partOf`, a city split
between districts). The build reads the Census's town outlines (TIGERweb
county subdivisions, the layer me/scripts/build_me_voting_districts.py
reads), finds the 2020 populated blocks inside each (data/app/population),
and refuses to write if under 98% of a whole town's people fall in the
district with that seat's number, or none of a split town's do. People, not
outlines, because a coastal town's outline takes in open water the districts
leave out. A district numbered differently on the map than in the
tabulations would fail here, so a card cannot name another district's
commissioner. Names the tabulations spell for unorganized townships and
combined returns ("Hodgdon/Cary Twp") are read by their first town where
TIGER has it; the rest are counted and left out of the check.

THE TERMS. Both items read "Access: Public. Use: User assumes risk and
responsibility for determining the usability of this data for their
purposes." (licenseInfo, read 2026-12-02), credited to MaineIT GIS, the
Office of the Secretary of State and, for 2021, the Maine Legislature. No
ban on copying and no credit condition; the card names the source.
"""

import json
import os
import re
import sys
import types

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts"))
import published_district_layers as psb  # noqa: E402
import statewide_precincts as sp  # noqa: E402

BASE = "https://services1.arcgis.com/RbMX0mRVOFNTdLzd/ArcGIS/rest/services/"
LAYER_2021 = BASE + "MaineVotingDistricts2021CountyCommissioners/FeatureServer/0"
LAYER_2024 = BASE + "Maine_Voting_Districts_2024_County_Commissioners_Update/FeatureServer/19"
COUSUBS = ("https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/"
           "Places_CouSub_ConCity_SubMCD/MapServer/1")
USER_AGENT = "districtry/1.0 (+https://districtry.com/me/)"

# districts per county, read 2026-12-02; Franklin's from LAYER_2024
DISTRICTS = {
    "Androscoggin": 7, "Aroostook": 3, "Cumberland": 5, "Franklin": 5, "Hancock": 3,
    "Kennebec": 3, "Knox": 3, "Lincoln": 3, "Oxford": 3, "Penobscot": 3, "Piscataquis": 3,
    "Sagadahoc": 3, "Somerset": 5, "Waldo": 3, "Washington": 3, "York": 5,
}
FROM_2024 = "Franklin"
# Franklin's 2021 districts, superseded by LAYER_2024
SUPERSEDED = 3
ROSTER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "app",
                      "me-county-commissioners.json")
POPULATION = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "app",
                          "population")
# the least share of the tabulations' town mentions the town check must read;
# 432 of 534 matched TIGER's names on 2026-12-02 before the readings below
MIN_TOWNS_CHECKED = 0.85
# a whole town's people that must fall in its district: the state drew its
# districts from its own town lines, which a Census block point near a town
# line can sit just across
WHOLE_TOWN_SHARE = 0.98


def tidy(text):
    return " ".join(str(text).split()) if text is not None else ""


def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def _layer(url, fields, where="1=1"):
    return types.SimpleNamespace(
        label="build_me_commission_districts (%s)" % url.split("/services/")[1], layer=url,
        user_agent=USER_AGENT, out_fields=fields, where=where, page=None, pace=0.0,
        instance=SPEC.instance)


def fetch_all(spec, geometry=True):
    """The 2021 layer, then Franklin County's 2024 update, each record's
    county and number under one spelling."""
    old, meta_old = sp.fetch_layer(_layer(LAYER_2021, "district,county,Shape__Area"), geometry)
    new, meta_new = sp.fetch_layer(_layer(LAYER_2024, "district,COUNTY,Shape__Area"), geometry)
    for rec in old:
        p = rec["properties"]
        rec["properties"] = {"county": tidy(p.get("county")), "district": p.get("district"),
                             "Shape__Area": p.get("Shape__Area"), "edition": 2021}
    for rec in new:
        p = rec["properties"]
        rec["properties"] = {"county": tidy(p.get("COUNTY")), "district": p.get("district"),
                             "Shape__Area": p.get("Shape__Area"), "edition": 2024}
    return old + new, {"layer_edited": None, "item": None, "layers": {
        "2021": dict(meta_old, layer=LAYER_2021, records=len(old)),
        "2024": dict(meta_new, layer=LAYER_2024, records=len(new))}}


def read(props):
    county, num, edition = props.get("county"), props.get("district"), props.get("edition")
    if county not in DISTRICTS:
        psb.fail(SPEC, "a record names county %r, which the map did not carry on 2026-12-02"
                 % county)
    if (county == FROM_2024) != (edition == 2024):
        if edition == 2021:
            return None
        psb.fail(SPEC, "the 2024 update carries a record for %s; read it before building"
                 % county)
    if not isinstance(num, int) or not 1 <= num <= DISTRICTS[county]:
        psb.fail(SPEC, "%s: a record numbered %r, outside 1 to %d" % (county, num, DISTRICTS[county]))
    name = county + " County"
    return {"key": "%s-%d" % (slug(county), num), "county": name, "seat": num,
            "label": "%s Commissioner District %d" % (name, num)}


def every_district_once(feats):
    roster = json.load(open(ROSTER, encoding="utf-8"))
    seats = {c["county"]: sorted(s["seat"] for s in c["seats"])
             for g, c in roster.items() if not g.startswith("_")}
    for county, want in DISTRICTS.items():
        name = county + " County"
        got = sorted(f["properties"]["seat"] for f in feats if f["properties"]["county"] == name)
        if got != list(range(1, want + 1)):
            psb.fail(SPEC, "%s: districts %r on the map, expected 1 to %d" % (name, got, want))
        if seats.get(name) != ["District %d" % n for n in got]:
            psb.fail(SPEC, "%s: the map draws districts %r and the County card's file names "
                     "seats %r; the two must agree" % (name, got, seats.get(name)))
    # the town check reads TIGERweb, so it runs on a build only: --check stays
    # offline and --watch reads no geometry
    if not {"--check", "--watch"} & set(sys.argv) and all(f.get("geometry") for f in feats):
        town_check(feats, roster)


def town_name(raw):
    """The tabulation's town as TIGER's BASENAME spells it, or None."""
    name = re.sub(r"\s*\(.*?\)", "", raw).split("/")[0].strip()
    name = re.sub(r"\s+(Plt|Plantation|Twp|Township)$", "", name)
    return re.sub(r"^Saint\b", "St.", name)


def town_check(feats, roster):
    """Where people live, not where a town's outline reaches: a coastal
    town's Census outline takes in open water the districts leave out (Long
    Island's interior point lies in the bay, in another district's water,
    measured 2026-12-02), so each town is judged by the 2020 populated
    blocks inside its outline (data/app/population)."""
    from shapely.geometry import Point, shape  # noqa: PLC0415  (build-time only)
    from shapely.prepared import prep  # noqa: PLC0415
    towns, _ = sp.fetch_layer(_layer(COUSUBS, "GEOID,BASENAME,COUNTY", "STATE='23'"), True)
    outline = {}
    for rec in towns:
        p = rec["properties"]
        outline.setdefault((p["COUNTY"], p["BASENAME"]), []).append(prep(shape(rec["geometry"])))
    drawn = {(f["properties"]["county"], f["properties"]["seat"]): prep(shape(f["geometry"]))
             for f in feats}
    checked, unread, empty, wrong = 0, 0, 0, []
    for geoid, c in sorted(roster.items()):
        if geoid.startswith("_"):
            continue
        blocks = json.load(open(os.path.join(POPULATION, geoid + ".json"), encoding="utf-8"))
        points = [(Point(b[0], b[1]), b[2]) for b in blocks["points"]]
        for s in c["seats"]:
            district = drawn[(c["county"], int(s["seat"].split()[-1]))]
            for raw, whole in [(t, True) for t in s.get("towns") or []] + \
                              [(t, False) for t in s.get("partOf") or []]:
                parts = outline.get((geoid[2:], town_name(raw)))
                if not parts:
                    unread += 1
                    continue
                people = [(pt, n) for pt, n in points if any(p.contains(pt) for p in parts)]
                if not people:
                    empty += 1
                    continue
                checked += 1
                inside = sum(n for pt, n in people if district.contains(pt))
                total = sum(n for _, n in people)
                if (whole and inside < WHOLE_TOWN_SHARE * total) or (not whole and not inside):
                    wrong.append("%s %s: %s (%d of %d people inside)"
                                 % (c["county"], s["seat"], raw, inside, total))
    if wrong:
        psb.fail(SPEC, "%d town(s) the tabulations put in a district fall outside it on the "
                 "map: %s" % (len(wrong), "; ".join(wrong[:12])))
    if checked < MIN_TOWNS_CHECKED * (checked + unread + empty):
        psb.fail(SPEC, "the town check read %d of %d town mentions, under %d%%"
                 % (checked, checked + unread + empty, MIN_TOWNS_CHECKED * 100))
    print("  town check: %d town mentions inside their district by population, %d not read "
          "by name, %d with no populated block" % (checked, unread, empty))


SPEC = psb.Spec(
    tag="me",
    label="build_me_commission_districts",
    layer=LAYER_2021,
    user_agent=USER_AGENT,
    out_fields="district,county",
    expect=sum(DISTRICTS.values()),
    expect_groups=len(DISTRICTS),
    read=read,
    out_file="me-commission-districts.json",
    group="county",
    group_nouns=("county", "counties"),
    card_noun="county commissioner district card",
    interval="4",
    measure_field="Shape__Area",
    skipped_records=SUPERSEDED,
    required=("key", "county", "seat", "label"),
    extra_check=every_district_once,
    fetcher=fetch_all,
    card_claims=(
        "the state's map of county commissioner districts",
    ),
)

if __name__ == "__main__":
    psb.main(SPEC, __doc__)
