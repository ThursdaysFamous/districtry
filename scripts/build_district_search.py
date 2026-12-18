#!/usr/bin/env python3
"""Build il/data/app/district-search.json, the index behind searching "33rd ward".

WHAT IT IS. The search box geocodes addresses. A reader who knows the name of
a district rather than an address in it ("33rd ward", "State Senate District
7") got nothing from a geocoder, and had to click around the map until the
right shape turned up. This file lets the app answer that locally: one Point
feature per district, placed at the spot inside it farthest from its edges,
with the district's extent beside it, so a search result can select a point
inside the district and frame the whole of it without downloading the layer
first.

TWO HALVES, TWO OWNERS.
  * The PHRASING is a person's: il/data/source/district-search-phrases.json
    names each layer and the official name of its districts with the number
    taken out ("Ward" for "Ward 33"). The layer's sidebar label is added from
    metro-worksheet.json, never retyped, so the two cannot disagree.
  * The DISTRICTS are this script's: read from the same sources the layers
    themselves load, so a redistricting reaches the index by a rebuild rather
    than by somebody editing a list of 50 wards.
The variants a reader types ("ward #33", "33rd ward") are derived by the app
from the phrase, not stored, so there is one rule for all of them.

NAMED LAYERS ("Galesburg school district", "Curie high school"). The three
statewide school-district layers (Census TIGER) and CPS's three attendance-
zone layers are named, not numbered, and their numbers repeat — 36 Illinois
unified districts are District 1 — so the app matches them by name (see
findNamedDistricts in engine/index.html/geocoder-search.txt). The phrase file
marks them `"match": "name"`. Each is fetched live as the app fetches it; a
district drawn as several features (a CPS school with a detached piece) is
one district keyed by its id, and two districts sharing a name inside one
layer (two Oak Grove School District 68s) each carry their county, looked up
from TIGER's county layer at the district's point.

COUNTY-DISPATCHED LAYERS ("Lake County Board District 3"). Illinois's county
board layer is ~60 counties, most fetched live from each county's own GIS by
loader code that exists only in il/index.html. Those districts are read
THROUGH THE APP: scripts/dump_layer_districts.mjs boots it headless and asks
window.ChiExplorer.layerDistricts for every county's features and the hover
identity the map prints for each. Every county has a District 3, so each of
these districts carries its county ("where": "Lake County") and a query must
name it. A county whose districts are named rather than numbered or lettered
(Menard's "Rock Creek") is recorded in SKIP and not indexed.

BUILD vs --check.
  Building needs the network (two layers are loaded live by the app: Chicago's
  wards from the City's portal and CPD's police districts from its ArcGIS
  org) and shapely, for the interior point (polylabel). It is an operator
  step, like the repo's other boundary builders.
  --check is the CI gate and is stdlib-only and offline. It does not recompute
  the points; it asserts the properties that matter, re-derived from the
  shipped boundary files on every run:
    - the phrasing section is exactly what the phrase file + worksheet give;
    - every layer named is one the app registers;
    - for each layer whose boundary ships in il/data/app, every district is
      present and nothing else is, each point lies INSIDE the district it
      names, and each extent matches that district's geometry;
    - for the two live layers, which cannot be re-read offline, the district
      set is complete and the app still loads the dataset this index was
      built from — so a source swap in index.html fails here instead of
      leaving the index describing a map the app no longer draws. The
      named school layers are held the same way; CPS rotates its dataset id
      every school year, so this is where a stale school index fails.

    - for a county-dispatched layer, every county the index names is one the
      app still dispatches (a county dropped from the map must not stay
      searchable); a county the app dispatches and the index lacks is PRINTED,
      not failed, because counties join weekly and a rebuild needs a browser.

THE OTHER 49 STATES (--national). Every other app ships the same file for
its U.S. House, state senate and state house districts, the layers every
state has, so its search box answers "State Senate District 12" and another
state's app can answer "Texas Senate District 12" by reading it (ENGINE
geocoder-search, findDistrictsAway). The phrasing is data/district-search-
national.json (one name per concept, a chamber's own name where it differs,
and the named chambers of Massachusetts, Vermont and New Hampshire); the
districts are read from each state's own shipped boundary files, so this
build is offline and needs only shapely. A district's id is the key its
roster uses (congress-roster.json, the chamber member files), so the
officeholder search can join a person to a district: "3", "35A", Alaska's
lettered Senate "I", "0" for an at-large seat, and a named district's own
name ("Third Middlesex", "Hillsborough 12"). --check re-derives every point,
extent and name from the boundary files, as it does for Illinois's.

CITY AND COUNTY DISTRICTS (--national, since 2026-12-03). Every layer an app
draws with ENGINE city-council-cards' registerCityWardLayer (the city council
districts of 26 states, and the county commission districts of Alabama,
Colorado, Nevada and Utah) is indexed too, read from the file that call loads,
so a new city in a ward file fails --check until the index is rebuilt. These
are matched by name ("Austin District 2", "Dale County District 4": the city
or county, then the district's own label, as the map's hover prints it), and
each id is the ward's own key, which the City card's roster join uses.
A city or county layer with a loader of its own (Georgia's, Tennessee's and
Missouri's county commissions, Iowa's per-city ward files, ...) is listed by
hand in the phrase file's `local` table: the files it reads, an id template
and a title template written to match its hover name.

Usage:
  python3 scripts/build_district_search.py            # rebuild Illinois (network, shapely, playwright)
  python3 scripts/build_district_search.py --national [tx fl ...]   # rebuild the other states (offline, shapely)
  python3 scripts/build_district_search.py --county-dump dump.json   # reuse a dump
  python3 scripts/build_district_search.py --check    # CI gate (offline, stdlib)
"""
import argparse
import json
import os
import re
import sys
import subprocess
import tempfile
import threading
import urllib.request
from datetime import date
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_county_status import ALL_COUNTIES, slug_of  # noqa: E402  (the county page slugs are the app's dispatch keys)
from scraper_common import require_robots_once  # noqa: E402  (FLEET_SHARED)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INSTANCE = os.path.join(ROOT, "il")
PHRASES = os.path.join(INSTANCE, "data", "source", "district-search-phrases.json")
OUT = os.path.join(INSTANCE, "data", "app", "district-search.json")
WORKSHEET = os.path.join(ROOT, "metro-worksheet.json")
INDEX_HTML = os.path.join(INSTANCE, "index.html")
UA = "districtry-district-search/1.0 (+https://districtry.com/il/)"

# Where each layer's districts come from. "file" layers ship in il/data/app;
# "live" layers are fetched by the app at runtime, so the builder reads the
# same service and --check can only confirm completeness and the source.
# `key` returns a district's number as a canonical string ("009" -> "9"), or
# None for a feature that is not a numbered district (TIGER's Lake Michigan
# filler, "District not defined").
def _num(v):
    s = str(v if v is not None else "").strip()
    return str(int(s)) if s.isdigit() and int(s) > 0 else None

TIGER_SCHOOL = "https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/School/MapServer/%d/query"


def _tiger_school(layer_index):
    """A statewide TIGER school-district layer, read exactly as the app's
    tigerStatewideLoader reads it: STATE='17', keyed by GEOID, named by NAME.
    Census's own filler polygon ("School District Not Defined") is no district."""
    return {
        "named": True,
        "live": (TIGER_SCHOOL % layer_index) + "?where=STATE%3D%2717%27&outFields=GEOID,NAME&returnGeometry=true"
                "&outSR=4326&geometryPrecision=5&f=json",
        "format": "esri",
        "token": 'tigerStatewideLoader("School", %d,' % layer_index,
        "key": lambda p: str(p.get("GEOID") or "").strip() or None,
        "title": lambda p: str(p.get("NAME") or "").strip(),
        "exclude": lambda p: "not defined" in str(p.get("NAME") or "").lower(),
    }


# The name keys registerCpsZone reads, in its order; the card title-cases them.
CPS_NAME_KEYS = ["short_name", "school_nam", "school_nm", "school_name", "schoolname", "sch_name", "name"]


def card_title_case(text):
    """The app's cardTitleCase, so a result reads exactly as the card will:
    'NORTH-GRAND HS' -> 'North-grand HS', single letters and school types kept."""
    keep = {"ES", "MS", "HS", "PS", "IS", "NE", "NW", "SE", "SW", "IL", "NY", "CA", "US"}
    out = []
    for word in re.split(r"\s+", str(text).strip()):
        if len(word) < 2 or re.search(r"\d", word) or word in keep:
            out.append(word)
        else:
            out.append(word[0].upper() + word[1:].lower())
    return " ".join(out)


def _cps_zone(dataset):
    """A CPS attendance-zone layer: one zone per school, keyed by school_id
    (a school drawn as several polygons is one district), named as the card
    names it. The dataset id rotates each school year, so --check fails the
    day il/index.html loads a new one and this index still describes the old."""
    def title(p):
        for k in CPS_NAME_KEYS:
            if p.get(k):
                return card_title_case(p[k])
        return ""
    return {
        "named": True,
        "live": "https://data.cityofchicago.org/resource/%s.geojson?$limit=5000" % dataset,
        "format": "geojson",
        "token": '"%s"' % dataset,
        "key": lambda p: str(p.get("school_id") or "").strip() or None,
        "title": title,
    }


SOURCES = {
    "ward": {
        "live": "https://data.cityofchicago.org/resource/p293-wvbd.geojson?$limit=200",
        "format": "geojson",
        "token": "p293-wvbd",
        "key": lambda p: _num(p.get("ward")),
        "ids": [str(n) for n in range(1, 51)],
    },
    "police-district": {
        "live": ("https://services2.arcgis.com/t3tlzCPfmaQzSWAk/arcgis/rest/services/"
                 "Police_District_Boundary_View/FeatureServer/0/query"
                 "?where=1%3D1&outFields=DISTRICT&returnGeometry=true&outSR=4326&f=json"),
        "format": "esri",
        "token": "Police_District_Boundary_View",
        "key": lambda p: _num(p.get("DISTRICT")),
        "count": 22,
    },
    # Each of the 20 seats is named by the Board of Education as a number and
    # a letter (1A..10B), which the boundary carries as longName ("District
    # 2b") and the card prints. The boundary's own 1..20 is its row order and
    # is never shown or matched (internal_numbers in the phrase file).
    "school-board": {"file": "school-board-districts.json", "key": lambda p: _num(p.get("district")),
                     "alt": lambda p: _alt_label(p.get("longName"))},
    "congress": {"file": "congress-districts.json", "key": lambda p: _num(p.get("BASENAME"))},
    "il-senate": {"file": "il-senate-districts.json", "key": lambda p: _num(p.get("BASENAME"))},
    "il-house": {"file": "il-house-districts.json", "key": lambda p: _num(p.get("BASENAME"))},
    "il-supreme-court": {"file": "il-supreme-court-districts.json", "key": lambda p: _num(p.get("DISTRICTN"))},
    "ccbr": {"file": "ccbr-districts.json", "key": lambda p: _num(p.get("DISTRICTN"))},
    # Read through the app's own loaders (scripts/dump_layer_districts.mjs).
    # NAMED districts ("Galesburg Community Unit School District 205", CPS's
    # "Curie HS"). Their numbers repeat across the state — 36 unified districts
    # are District 1 — so they are matched by name in the app, not by number.
    # All six are fetched live, as the app fetches them; --check confirms the
    # set it recorded and that the app still loads the same source.
    "school-district-unified": _tiger_school(0),
    "school-district-secondary": _tiger_school(1),
    "school-district-elementary": _tiger_school(2),
    "cps-elementary": _cps_zone("x72b-38qv"),
    "cps-middle": _cps_zone("fyff-53xy"),
    "cps-high": _cps_zone("xg7c-d8rm"),
    "county-board": {
        "app_layer": True,
        "skip": {
            "menard": "its five commissioner districts are NAMED ('Rock Creek', "
                      "'South Petersburg'), not numbered or lettered, so 'District 3' "
                      "cannot name one; indexing them needs a name-search rule first",
        },
    },
}

COUNTY_NAME = {slug_of(n): n for n, _ in ALL_COUNTIES}


def _alt_label(value):
    """'District 2b' -> '2b'; None unless it is a number and one letter."""
    v = re.sub(r"^\s*district\s+", "", str(value or ""), flags=re.I).strip().lower()
    return v if re.fullmatch(r"[1-9][0-9]*[a-z]", v) else None


def alt_labels(lid, features):
    """{district id: its second name} for a layer whose source carries one.
    Every district must have one, and no two the same, or the build fails:
    a second name that names two districts, or only some, is a guess."""
    spec = SOURCES[lid]
    if "alt" not in spec:
        return {}
    out = {}
    for f in features:
        props = f.get("properties") or {}
        d, a = spec["key"](props), spec["alt"](props)
        if d is None:
            continue
        if a is None:
            raise SystemExit("build-district-search: %s %s has no second name in its source" % (lid, d))
        if out.get(d, a) != a:
            raise SystemExit("build-district-search: %s %s carries two second names" % (lid, d))
        out[d] = a
    if len(set(out.values())) != len(out):
        raise SystemExit("build-district-search: %s: two districts share a second name" % lid)
    return out


def district_token(value):
    """A county district's hover identity as the id a reader types: '3' and
    'District 3' -> '3', 'c' -> 'C'. None when it is neither (a named district)."""
    v = re.sub(r"^\s*district\s+", "", str(value or ""), flags=re.I).strip()
    if v.isdigit() and int(v) > 0:
        return str(int(v))
    if re.fullmatch(r"[A-Za-z]", v):
        return v.upper()
    return None

DIGITS = 5            # ~1 m; the point only has to land inside a district
BBOX_TOLERANCE = 2e-5  # rounding slack when --check re-derives an extent


def normalize_phrase(text):
    """The same normalisation the app applies to a query: lower case, every run
    of non-alphanumerics one space. 'U.S. House District' -> 'u s house district'."""
    return " ".join(re.sub(r"[^a-z0-9]+", " ", text.lower()).split())


def load_json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def worksheet_labels():
    w = load_json(WORKSHEET)
    return {l["id"]: l.get("label") or l["id"] for l in w["layers"]}


def phrase_layers():
    """The emitted `layers` section, derived from the phrase file + worksheet."""
    src = load_json(PHRASES)
    labels = worksheet_labels()
    out, problems = {}, []
    for entry in src["layers"]:
        lid, name = entry["layer"], entry["name"].strip()
        if lid not in labels:
            problems.append("%s: not a layer metro-worksheet.json registers" % lid)
            continue
        if lid not in SOURCES:
            problems.append("%s: no district source in SOURCES — say where its districts come from" % lid)
            continue
        if lid in out:
            problems.append("%s: named twice in the phrase file" % lid)
            continue
        phrases = []
        for p in [name, labels[lid]] + list(entry.get("aliases") or []):
            n = normalize_phrase(p)
            if n and n not in phrases:
                phrases.append(n)
        out[lid] = {"name": name, "label": labels[lid], "phrases": phrases}
        # a SECOND NAME for each district (number and letter, "2b"): its own
        # phrases, which match only that name, never the flat number, so
        # "school board 4" alone never reads as a second name
        if entry.get("alt_name"):
            if "alt" not in SOURCES[lid]:
                problems.append("%s: alt_name given but the builder reads no second name for it" % lid)
            alt = []
            # where the number is internal the second name IS the district's
            # name, so the layer's own phrases name it ("school board district
            # 2b") and alt_name alone ("district") is never a phrase — a bare
            # "district 2b" stays unmatched like every bare "district N"
            first = phrases if entry.get("internal_numbers") else [entry["alt_name"]]
            for p in list(first) + list(entry.get("alt_aliases") or []):
                n = normalize_phrase(p)
                if n and n not in alt:
                    alt.append(n)
            out[lid]["alt_name"] = entry["alt_name"].strip()
            out[lid]["alt_phrases"] = alt
            # THE NUMBER IS INTERNAL: the second name is the only name a
            # reader is shown ("School Board District 2b"), the layer's own
            # number is never matched, and a bare number after the layer's
            # phrases names every district whose second name starts with it —
            # the Board's "District 4" is the pair 4a + 4b
            if entry.get("internal_numbers"):
                out[lid]["alt_title"] = "%s %s" % (re.sub(r"(?i)\s*district$", "", name), entry["alt_name"].strip())
        elif entry.get("internal_numbers"):
            problems.append("%s: internal_numbers needs an alt_name to show instead" % lid)
        elif "alt" in SOURCES[lid]:
            problems.append("%s: the builder reads a second name for it, the phrase file gives no alt_name" % lid)
        # a layer whose districts belong to one city names it, so a result for
        # Chicago's Ward 3 never reads as a suburb's Ward 3
        if entry.get("where"):
            out[lid]["where"] = entry["where"].strip()
        # a NAMED layer is matched by each district's own name, not a number
        if bool(entry.get("match") == "name") != bool(SOURCES[lid].get("named")):
            problems.append("%s: the phrase file says match %r, the builder reads it as %s"
                            % (lid, entry.get("match"), "named" if SOURCES[lid].get("named") else "numbered"))
        if SOURCES[lid].get("named"):
            out[lid]["match"] = "name"
        # a county-dispatched layer: every district carries its own county,
        # which the query must name ("Lake County Board District 3")
        if SOURCES.get(lid, {}).get("app_layer"):
            out[lid]["where_per_district"] = True
    # one phrase must never name two layers, or "house district 5" would be a
    # coin toss rather than a list — the app shows every layer that matches,
    # but a phrase OWNED twice is a phrase file mistake
    owner = {}
    for lid, spec in out.items():
        for p in spec["phrases"] + spec.get("alt_phrases", []):
            if p in owner and owner[p] != lid:
                problems.append("phrase %r is claimed by both %s and %s" % (p, owner[p], lid))
            owner[p] = lid
    return out, problems


# ---------- geometry helpers (stdlib) ----------
def rings_of(geom):
    """Every ring of a GeoJSON Polygon/MultiPolygon, flattened. Point-in-polygon
    below is EVEN-ODD over all rings of a district, which is correct whatever
    the nesting — the property that makes an Esri ring list safe to read here."""
    if not geom:
        return []
    if geom["type"] == "Polygon":
        return list(geom["coordinates"])
    if geom["type"] == "MultiPolygon":
        return [r for poly in geom["coordinates"] for r in poly]
    return []


def point_in_rings(x, y, rings):
    inside = False
    for ring in rings:
        j = len(ring) - 1
        for i in range(len(ring)):
            xi, yi = ring[i][0], ring[i][1]
            xj, yj = ring[j][0], ring[j][1]
            if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
                inside = not inside
            j = i
    return inside


def bbox_of(rings):
    xs = [p[0] for r in rings for p in r]
    ys = [p[1] for r in rings for p in r]
    return [min(xs), min(ys), max(xs), max(ys)]


def group_districts(features, key):
    """{district id: [rings...]} — a district drawn as more than one feature is
    the union of its features' rings, so a source that splits one never
    produces two results for it."""
    groups = {}
    for f in features:
        d = key(f.get("properties") or {})
        if d is None:
            continue
        groups.setdefault(d, []).extend(rings_of(f.get("geometry")))
    return groups


# ---------- build (network + shapely) ----------
def fetch(url):
    headers = {"User-Agent": UA, "Accept": "application/json"}
    require_robots_once(url, UA, headers=headers,
                        label="il-build-district-search")
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=120) as resp:
        return json.loads(resp.read().decode("utf-8"))


def esri_to_features(data):
    out = []
    for f in data.get("features", []):
        rings = (f.get("geometry") or {}).get("rings") or []
        out.append({"properties": f.get("attributes") or {},
                    "geometry": {"type": "Polygon", "coordinates": rings}})
    return out


def interior_point(rings):
    """The point of a district farthest from its edges (polylabel), found on the
    even-odd union of its rings so a hole stays a hole."""
    from shapely.geometry import Polygon
    from shapely.ops import polylabel
    shape = None
    for r in rings:
        if len(r) < 4:
            continue
        p = Polygon(r).buffer(0)
        shape = p if shape is None else shape.symmetric_difference(p)
    if shape is None or shape.is_empty:
        raise SystemExit("build-district-search: a district has no usable geometry")
    parts = list(getattr(shape, "geoms", [shape]))
    largest = max(parts, key=lambda g: g.area)
    pt = polylabel(largest, tolerance=1e-6)
    x, y = round(pt.x, DIGITS), round(pt.y, DIGITS)
    if not point_in_rings(x, y, rings):
        raise SystemExit("build-district-search: polylabel's point fell outside its own district after rounding")
    return [x, y]


def load_source(lid):
    spec = SOURCES[lid]
    if "file" in spec:
        return load_json(os.path.join(INSTANCE, "data", "app", spec["file"]))["features"]
    data = fetch(spec["live"])
    return esri_to_features(data) if spec["format"] == "esri" else data["features"]


def county_at(point):
    """The Illinois county holding a point, from TIGER's county layer — the
    same layer the app's County card reads."""
    url = ("https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/State_County/MapServer/1/query"
           "?geometry=%s,%s&geometryType=esriGeometryPoint&inSR=4326&spatialRel=esriSpatialRelIntersects"
           "&where=STATE%%3D%%2717%%27&outFields=NAME&returnGeometry=false&f=json" % (point[0], point[1]))
    feats = fetch(url).get("features") or []
    if len(feats) != 1:
        raise SystemExit("build-district-search: no single county at %s" % point)
    return feats[0]["attributes"]["NAME"]


def named_districts(lid):
    """({id: [rings]}, {id: name}) for a named layer. A district drawn as
    several features is one district, and they must agree on its name."""
    spec = SOURCES[lid]
    feats = load_source(lid)
    groups, titles = {}, {}
    for f in feats:
        p = f.get("properties") or {}
        if spec.get("exclude") and spec["exclude"](p):
            continue
        d, title = spec["key"](p), spec["title"](p)
        if not d or not title:
            raise SystemExit("build-district-search: %s has a feature with no id or no name (%r)" % (lid, p))
        if titles.setdefault(d, title) != title:
            raise SystemExit("build-district-search: %s %s is named both %r and %r" % (lid, d, titles[d], title))
        groups.setdefault(d, []).extend(rings_of(f.get("geometry")))
    if len(groups) < 10:
        raise SystemExit("build-district-search: %s returned %d district(s); refusing a partial index" % (lid, len(groups)))
    return groups, titles


def run_dump(layer_id):
    """Serve the repo on a free port, boot the app headless and dump the layer's
    districts through its own loaders (scripts/dump_layer_districts.mjs)."""
    handler = partial(SimpleHTTPRequestHandler, directory=ROOT)
    handler.log_message = lambda *a, **k: None
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as tmp:
            out = tmp.name
        env = dict(os.environ, BASE_URL="http://127.0.0.1:%d/il/" % server.server_address[1])
        subprocess.run(["node", os.path.join(ROOT, "scripts", "dump_layer_districts.mjs"), layer_id, out],
                       check=True, env=env, cwd=ROOT)
        return load_json(out)
    finally:
        server.shutdown()


def app_layer_districts(lid, dump):
    """{(county slug, district id): [rings]} for a county-dispatched layer,
    plus {slug: count} and the recorded skips. REFUSES a dump in which any
    county failed to load: a partial index would quietly drop counties."""
    spec = SOURCES[lid]
    if dump.get("layer") != lid:
        raise SystemExit("build-district-search: the dump is of %r, not %r" % (dump.get("layer"), lid))
    failed = [c["key"] for c in dump["counties"] if not c.get("ok")]
    if failed:
        raise SystemExit("build-district-search: %s — %d county source(s) failed to load (%s); refusing a "
                         "partial index. Re-run when they answer." % (lid, len(failed), ", ".join(failed)))
    groups, counts, skipped = {}, {}, {}
    for county in dump["counties"]:
        key = county["key"]
        if key in spec["skip"]:
            skipped[key] = spec["skip"][key]
            continue
        if key not in COUNTY_NAME:
            raise SystemExit("build-district-search: %s entry %r is not an Illinois county slug" % (lid, key))
        ids = [district_token(f["value"]) for f in county["features"]]
        if None in ids:
            bad = sorted({str(f["value"]) for f in county["features"] if district_token(f["value"]) is None})
            raise SystemExit("build-district-search: %s %s has districts that are neither numbered nor "
                             "lettered (%s) — index them by a new rule or record the county in SKIP"
                             % (lid, key, ", ".join(bad[:5])))
        for d, f in zip(ids, county["features"]):
            groups.setdefault((key, d), []).extend(rings_of(f["geometry"]))
        counts[key] = len(set(ids))
    for key in spec["skip"]:
        if key not in skipped:
            raise SystemExit("build-district-search: SKIP names %r, which the app no longer dispatches — "
                             "drop the entry" % key)
    return groups, counts, skipped


def district_name(layer_name, d, where=None, alt=None, alt_name=None, alt_title=None):
    """'Ward 33'; with a county, '<County> <layer name> <id>' — 'Lake' +
    'County Board District' + '3' is 'Lake County Board District 3'; with a
    second name, '<layer name> <id> · <alt name> <alt>'; and where the number
    is internal, the second name alone: 'School Board District 2b'."""
    if alt_title:
        if not alt:
            raise SystemExit("build-district-search: district %s has no second name, and its "
                             "layer shows nothing else" % d)
        return "%s %s" % (alt_title, alt)
    name = "%s %s %s" % (where, layer_name, d) if where else "%s %s" % (layer_name, d)
    return "%s \u00b7 %s %s" % (name, alt_name, alt) if alt else name


def district_sort_key(d):
    return (0, int(d), "") if d.isdigit() else (1, 0, d)


def build(county_dump=None):
    layers, problems = phrase_layers()
    if problems:
        raise SystemExit("build-district-search: " + "; ".join(problems))
    features, live = [], {}
    for lid in layers:
        spec = SOURCES[lid]
        if spec.get("named"):
            groups, titles = named_districts(lid)
            seen = {}
            for d in titles:
                seen[titles[d]] = seen.get(titles[d], 0) + 1
            for d in sorted(groups, key=lambda k: (titles[k].lower(), k)):
                rings = groups[d]
                point = interior_point(rings)
                props = {"layer": lid, "id": d, "name": titles[d],
                         "bbox": [round(v, DIGITS) for v in bbox_of(rings)]}
                # two districts of one name (there are two Oak Grove School
                # District 68s) would be two identical rows, so each says
                # which county it is in
                if seen[titles[d]] > 1:
                    props["where"] = county_at(point)
                features.append({"type": "Feature", "geometry": {"type": "Point", "coordinates": point},
                                 "properties": props})
            live[lid] = {"source": spec["token"], "fetched": date.today().isoformat(), "ids": sorted(groups)}
            print("build-district-search: %-26s %3d district(s) (live, by name)" % (lid, len(groups)))
            continue
        if spec.get("app_layer"):
            dump = load_json(county_dump) if county_dump else run_dump(lid)
            groups, counts, skipped = app_layer_districts(lid, dump)
            for (key, d) in sorted(groups, key=lambda kd: (kd[0], district_sort_key(kd[1]))):
                rings = groups[(key, d)]
                where = COUNTY_NAME[key]
                features.append({
                    "type": "Feature",
                    "geometry": {"type": "Point", "coordinates": interior_point(rings)},
                    "properties": {"layer": lid, "id": d, "county": key, "where": where,
                                   "name": district_name(layers[lid]["name"], d, where),
                                   "bbox": [round(v, DIGITS) for v in bbox_of(rings)]},
                })
            live[lid] = {"source": "the app's own loaders (scripts/dump_layer_districts.mjs)",
                         "fetched": date.today().isoformat(), "counties": counts, "skipped": skipped}
            print("build-district-search: %-17s %3d district(s) in %d count%s (live, via the app); skipped %s"
                  % (lid, len(groups), len(counts), "y" if len(counts) == 1 else "ies", ", ".join(skipped) or "none"))
            continue
        source = load_source(lid)
        groups = group_districts(source, spec["key"])
        alts = alt_labels(lid, source)
        expect = spec.get("ids")
        if expect and sorted(groups, key=int) != expect:
            raise SystemExit("build-district-search: %s has districts %s, expected %s"
                             % (lid, sorted(groups, key=int), expect))
        if spec.get("count") and len(groups) != spec["count"]:
            raise SystemExit("build-district-search: %s has %d districts, expected %d"
                             % (lid, len(groups), spec["count"]))
        if "live" in spec:
            live[lid] = {"source": spec["token"], "fetched": date.today().isoformat(), "ids": sorted(groups, key=int)}
        for d in sorted(groups, key=int):
            rings = groups[d]
            bb = [round(v, DIGITS) for v in bbox_of(rings)]
            props = {"layer": lid, "id": d,
                     "name": district_name(layers[lid]["name"], d, alt=alts.get(d),
                                           alt_name=layers[lid].get("alt_name"),
                                           alt_title=layers[lid].get("alt_title")),
                     "bbox": bb}
            if d in alts:
                props["alt"] = alts[d]
            features.append({
                "type": "Feature",
                "geometry": {"type": "Point", "coordinates": interior_point(rings)},
                "properties": props,
            })
        print("build-district-search: %-17s %3d district(s)%s" % (lid, len(groups), " (live)" if lid in live else ""))
    return {
        "type": "FeatureCollection",
        "_about": "GENERATED by scripts/build_district_search.py from il/data/source/district-search-phrases.json and each layer's own boundary source. Never hand-edit; --check in CI fails on drift.",
        "layers": layers,
        "live": live,
        "features": features,
    }


def write(doc, out=None):
    """ONE DISTRICT PER LINE: compact on the wire (the app fetches this on a
    reader's first search) while a rebuild's diff still reads district by
    district. Everything but `features` is written indented."""
    head = {k: v for k, v in doc.items() if k != "features"}
    text = json.dumps(head, indent=1, ensure_ascii=False)
    lines = [json.dumps(f, ensure_ascii=False, separators=(",", ":")) for f in doc["features"]]
    body = text[:-2] + ',\n "features": [\n' + ",\n".join(lines) + "\n ]\n}\n"
    json.loads(body)  # the splice above must still be JSON
    with open(out or OUT, "w", encoding="utf-8") as fh:
        fh.write(body)


# ---------- check (offline, stdlib) ----------
def dispatch_keys(lid, index_html):
    """The entry keys of a county-dispatched layer, read from its own
    registerCountyLayer block in il/index.html (the block runs to the next one)."""
    i = index_html.find('id: "%s"' % lid)
    if i < 0:
        return None
    j = index_html.find("registerCountyLayer({", i)
    return set(re.findall(r'\bkey:\s*"([a-z-]+)"', index_html[i:j if j > 0 else len(index_html)]))


def check_app_layer(lid, feats, doc, index_html):
    fails = []
    src = SOURCES[lid]
    keys = dispatch_keys(lid, index_html)
    if not keys:
        return ["%s: no registerCountyLayer block found in il/index.html" % lid]
    rec = (doc.get("live") or {}).get(lid) or {}
    indexed = {f["properties"].get("county") for f in feats}
    gone = sorted(indexed - keys)
    if gone:
        fails.append("%s: the index still names %s, which the app no longer dispatches — rebuild, or a "
                     "reader is sent to a district the map does not draw" % (lid, ", ".join(gone)))
    for key in src["skip"]:
        if key not in keys:
            fails.append("%s: SKIP names %r, which the app no longer dispatches" % (lid, key))
        if key in indexed:
            fails.append("%s: %r is both skipped and indexed" % (lid, key))
    counts = {}
    for f in feats:
        counts[f["properties"]["county"]] = counts.get(f["properties"]["county"], 0) + 1
    if counts != rec.get("counties"):
        fails.append("%s: the per-county district counts disagree with the ones recorded at build" % lid)
    missing = sorted(keys - indexed - set(src["skip"]))
    if missing:
        # NOT a failure: counties join weekly and a rebuild needs a browser.
        print("build-district-search: NOTE — %s: %d dispatched count%s not yet searchable by name (%s); "
              "run the builder to add them" % (lid, len(missing), "y" if len(missing) == 1 else "ies", ", ".join(missing)))
    return fails


def check():
    fails = []
    if not os.path.exists(OUT):
        raise SystemExit("build-district-search: FAIL — %s is missing; run the builder" % os.path.relpath(OUT, ROOT))
    doc = load_json(OUT)
    layers, problems = phrase_layers()
    fails += problems
    if doc.get("layers") != layers:
        fails.append("the layers/phrases section is not what the phrase file and worksheet give — rebuild")
    index_html = open(INDEX_HTML, encoding="utf-8").read()
    by_layer = {}
    for f in doc.get("features", []):
        p = f.get("properties") or {}
        by_layer.setdefault(p.get("layer"), []).append(f)
    for lid in set(by_layer) - set(layers):
        fails.append("%s: districts in the index for a layer the phrase file does not name" % lid)
    checked = 0
    for lid, spec in layers.items():
        src = SOURCES[lid]
        feats = by_layer.get(lid, [])
        # a district is unique per layer, or per county in a county-dispatched one
        keyed = [(f["properties"].get("county"), f["properties"]["id"]) for f in feats]
        if len(set(keyed)) != len(keyed):
            fails.append("%s: a district is listed twice" % lid)
        ids = [f["properties"]["id"] for f in feats]
        for f in feats:
            p = f["properties"]
            where = p.get("where") if src.get("app_layer") else None
            if src.get("app_layer") and where != COUNTY_NAME.get(p.get("county")):
                fails.append("%s %s: where %r is not that county's name" % (lid, p.get("county"), where))
            if src.get("named"):
                if not str(p.get("name") or "").strip():
                    fails.append("%s %s: a named district with no name" % (lid, p["id"]))
                continue
            if p.get("name") != district_name(spec["name"], p["id"], where, p.get("alt"), spec.get("alt_name"), spec.get("alt_title")):
                fails.append("%s %s: name %r does not follow the phrase file" % (lid, p["id"], p.get("name")))
        if src.get("app_layer"):
            fails += check_app_layer(lid, feats, doc, index_html)
            continue
        if src.get("named"):
            # a name shared inside one layer must be told apart by its county
            shown = [(f["properties"]["name"], f["properties"].get("where")) for f in feats]
            names = [n for n, _ in shown]
            for n, w in shown:
                if names.count(n) > 1 and (not w or shown.count((n, w)) > 1):
                    fails.append("%s: %r names more than one district and %s tells them apart"
                                 % (lid, n, "no county" if not w else "the county %r no longer" % w))
            if src["token"] not in index_html:
                fails.append("%s: il/index.html no longer loads %s, the source this index was built from — "
                             "rebuild against the new one" % (lid, src["token"]))
            rec = (doc.get("live") or {}).get(lid) or {}
            if rec.get("source") != src["token"]:
                fails.append("%s: the index records source %r, the builder reads %r" % (lid, rec.get("source"), src["token"]))
            if sorted(ids) != rec.get("ids"):
                fails.append("%s: its districts disagree with the ids recorded at build" % lid)
            continue
        if "file" in src:
            if src["file"] not in index_html:
                fails.append("%s: il/index.html no longer loads %s" % (lid, src["file"]))
            source = load_json(os.path.join(INSTANCE, "data", "app", src["file"]))["features"]
            groups = group_districts(source, src["key"])
            alts = alt_labels(lid, source)
            got_alts = {f["properties"]["id"]: f["properties"]["alt"] for f in feats if "alt" in f["properties"]}
            if got_alts != alts:
                fails.append("%s: the second names in the index %s disagree with the boundary file's %s"
                             % (lid, sorted(got_alts.items()), sorted(alts.items())))
            if set(ids) != set(groups):
                fails.append("%s: index has %s, boundary file has %s" % (lid, sorted(set(ids) - set(groups), key=int) or "no extras", sorted(set(groups) - set(ids), key=int) or "nothing missing"))
            for f in feats:
                d = f["properties"]["id"]
                if d not in groups:
                    continue
                x, y = f["geometry"]["coordinates"]
                if not point_in_rings(x, y, groups[d]):
                    fails.append("%s %s: its point %s is not inside the district it names" % (lid, d, [x, y]))
                want = bbox_of(groups[d])
                got = f["properties"].get("bbox") or []
                if len(got) != 4 or any(abs(a - b) > BBOX_TOLERANCE for a, b in zip(got, want)):
                    fails.append("%s %s: extent %s does not match its geometry %s" % (lid, d, got, [round(v, DIGITS) for v in want]))
                checked += 1
        else:
            if src["token"] not in index_html:
                fails.append("%s: il/index.html no longer loads %s, the source this index was built from — rebuild against the new one" % (lid, src["token"]))
            rec = (doc.get("live") or {}).get(lid) or {}
            if rec.get("source") != src["token"]:
                fails.append("%s: the index records source %r, the builder reads %r" % (lid, rec.get("source"), src["token"]))
            if sorted(ids, key=int) != rec.get("ids"):
                fails.append("%s: its districts disagree with the ids recorded at build" % lid)
            if src.get("ids") and sorted(ids, key=int) != src["ids"]:
                fails.append("%s: expected districts %s" % (lid, src["ids"]))
            if src.get("count") and len(ids) != src["count"]:
                fails.append("%s: %d districts, expected %d" % (lid, len(ids), src["count"]))
    if fails:
        print("build-district-search: FAIL")
        for f in fails:
            print("  - " + f)
        return 1
    live = ", ".join("%s (%d%s, fetched %s)" % (k, len(v["ids"]) if "ids" in v else sum(v["counties"].values()),
                                                "" if "ids" in v else " in %d counties" % len(v["counties"]), v["fetched"])
                     for k, v in sorted((doc.get("live") or {}).items()))
    print("build-district-search: OK — %d district(s) across %d layer(s); %d re-derived from shipped boundaries "
          "(inside and extent verified); live layers complete: %s" % (len(doc["features"]), len(layers), checked, live))
    return 0


# ---------- the other 49 states: the national tier (offline) ----------
NATIONAL = os.path.join(ROOT, "data", "district-search-national.json")
LAYER_CONCEPTS = os.path.join(ROOT, "layer-concepts.json")
NATIONAL_CONCEPTS = ("us-house", "state-senate", "state-house")
INDEX_NAME = "district-search.json"


def national_states():
    """Every live app (its layer-concepts.json column) but those with a phrase
    file of their own, which is Illinois's."""
    tags = load_json(LAYER_CONCEPTS)["concepts"]["us-house"]
    return sorted(t for t in tags
                  if not os.path.exists(os.path.join(ROOT, t, "data", "source", "district-search-phrases.json")))


def state_worksheet(tag):
    path = os.path.join(ROOT, tag, "metro-worksheet.json")
    return load_json(path if os.path.exists(path) else WORKSHEET)


def national_boundary_file(tag, lid, concept):
    """The file the layer's own loader reads: congress-districts.json, the
    chamber's own file, or the one file a state's two chambers share."""
    if concept == "us-house":
        return "congress-districts.json"
    own = "%s-districts.json" % lid
    if os.path.exists(os.path.join(ROOT, tag, "data", "app", own)):
        return own
    return "%s-legislative-districts.json" % tag


WARD_CALL = re.compile(r"\bregisterCityWardLayer\(\{(.*?)\n  \}\);", re.S)


def ward_layers(tag):
    """[(layer id, file)] for every registerCityWardLayer call in the app."""
    html = open(os.path.join(ROOT, tag, "index.html"), encoding="utf-8").read()
    out = []
    for body in WARD_CALL.findall(html):
        lid = re.search(r'\bid: *"([^"]+)"', body)
        f = re.search(r'\bfile: *"data/app/([^"]+)"', body)
        name = None if f else re.search(r'\bfile: *([A-Za-z_$][\w$]*)', body)
        if name:
            # a file named once in a var, as Texas's precinct file is
            f = re.search(r'\bvar %s = "data/app/([^"]+)";' % re.escape(name.group(1)), html)
        if lid and f:
            out.append((lid.group(1), f.group(1)))
    return out


def national_layers(tag):
    """({layer id: spec}, {layer id: source}, problems) for one state."""
    src = load_json(NATIONAL)
    concepts = load_json(LAYER_CONCEPTS)["concepts"]
    labels = {l["id"]: l.get("label") or l["id"] for l in state_worksheet(tag)["layers"]}
    out, sources, problems = {}, {}, []
    for tag_ in src["states"]:
        if tag_ not in concepts["us-house"]:
            problems.append("%s: named in district-search-national.json but not a live app" % tag_)
    for concept in NATIONAL_CONCEPTS:
        lid = concepts[concept].get(tag)
        if not lid:
            continue
        if lid not in labels:
            problems.append("%s %s: not a layer %s/metro-worksheet.json registers" % (tag, lid, tag))
            continue
        entry = dict(src["concepts"][concept])
        entry.update(src["states"].get(tag, {}).get(concept, {}))
        if "aliases" in src["states"].get(tag, {}).get(concept, {}):
            entry["aliases"] = src["states"][tag][concept]["aliases"]
        name = entry["name"].strip()
        phrases = []
        for p in [name, labels[lid]] + list(entry.get("aliases") or []):
            n = normalize_phrase(p)
            if n and n not in phrases:
                phrases.append(n)
        out[lid] = {"name": name, "label": labels[lid], "phrases": phrases}
        if entry.get("match") == "name":
            out[lid]["match"] = "name"
        sources[lid] = {"file": national_boundary_file(tag, lid, concept), "key": entry.get("key", "BASENAME"),
                        "named": entry.get("match") == "name"}
    for lid, file in ward_layers(tag):
        if lid not in labels:
            problems.append("%s %s: not a layer %s/metro-worksheet.json registers" % (tag, lid, tag))
            continue
        out[lid] = {"name": labels[lid], "label": labels[lid], "phrases": [normalize_phrase(labels[lid])],
                    "match": "name"}
        sources[lid] = {"file": file, "key": "key", "ward": True}
    for lid, entry in sorted((src.get("local") or {}).get(tag, {}).items()):
        if lid not in labels or lid in out:
            problems.append("%s %s: a local entry for a layer the worksheet does not register, or that is "
                            "indexed already" % (tag, lid))
            continue
        out[lid] = {"name": labels[lid], "label": labels[lid], "phrases": [normalize_phrase(labels[lid])],
                    "match": "name"}
        sources[lid] = dict(entry, file=entry["files"][0], local=True)
    owner = {}
    for lid, spec in out.items():
        for p in spec["phrases"]:
            if p in owner and owner[p] != lid:
                problems.append("%s: phrase %r is claimed by both %s and %s" % (tag, p, owner[p], lid))
            owner[p] = lid
    return out, sources, problems


def national_id(value, named):
    """A district's id as its roster keys it: '003' -> '3', '35a' -> '35A',
    'I', '0' for TIGER's at-large seat, and a named district's own name with
    TIGER's zero padding taken off ('Belknap 01' -> 'Belknap 1'). None for
    TIGER's filler ('... not defined'). Anything else stops the build."""
    v = " ".join(str(value if value is not None else "").split())
    if not v or "not defined" in v.lower():
        return None
    if v.lower() == "congressional district (at large)":
        return "0"
    if named:
        return re.sub(r"\b0+(?=\d)", "", v)
    m = re.fullmatch(r"0*([1-9][0-9]*)([A-Za-z]?)", v)
    if m:
        return m.group(1) + m.group(2).upper()
    if re.fullmatch(r"[A-Za-z]", v):
        return v.upper()
    raise SystemExit("build-district-search: district %r is neither numbered, lettered nor at large — "
                     "mark its chamber `match: name` in district-search-national.json" % v)


def national_title(spec, d, props):
    """The name a result shows: '<name> <id>' for a numbered district, the
    at-large seat as such, a named district's own NAME from the file, and a
    city or county district as '<city> <label>' (its ward file's fields)."""
    if "__title" in props:
        return props["__title"]
    if "city" in props and "label" in props:
        return "%s %s" % (" ".join(str(props["city"]).split()), " ".join(str(props["label"]).split()))
    if spec.get("match") == "name":
        return re.sub(r"\b0+(?=\d)", "", " ".join(str(props.get("NAME") or d).split()))
    if d == "0":
        return "%s (at large)" % spec["name"]
    return "%s %s" % (spec["name"], d)


def add_rings(groups, d, rings):
    """Append a district's rings, leaving out a ring it already has: McKinley
    County's commission districts (nm) each repeat their polygon, which the app
    reads as one (pointInGeometry tests each polygon) but an even-odd union
    would cancel out."""
    have = groups.setdefault(d, [])
    seen = {tuple(map(tuple, r)) for r in have}
    for r in rings:
        k = tuple(map(tuple, r))
        if k not in seen:
            seen.add(k)
            have.append(r)


def local_fill(template, props, tag, lid):
    try:
        return " ".join(template.format_map({k: "" if v is None else str(v) for k, v in props.items()}).split())
    except KeyError as e:
        raise SystemExit("build-district-search: %s %s: a feature has no %s for the template %r"
                         % (tag, lid, e, template))


def national_groups(tag, lid, source):
    """({id: [rings]}, {id: title}) read from the shipped boundary file."""
    if source.get("local"):
        groups, props_of = {}, {}
        matches = lambda p, when: all(str(p.get(k)) == str(v) for k, v in when.items())
        for fn in source["files"]:
            fvars = (source.get("vars") or {}).get(fn, {})
            for f in load_json(os.path.join(ROOT, tag, "data", "app", fn))["features"]:
                p = f.get("properties") or {}
                if any(matches(p, w) for w in source.get("skip") or []):
                    continue
                p = dict(p, **{k: local_fill(v, p, tag, lid) for k, v in fvars.items()})
                d = local_fill(source["id"], p, tag, lid)
                template = next((t["title"] for t in source.get("titles") or [] if matches(p, t["when"])),
                                source["title"])
                title = local_fill(template, p, tag, lid) + "".join(
                    text for prop, text in (source.get("suffix") or {}).items() if p.get(prop) is True)
                if props_of.get(d, {"__title": title})["__title"] != title:
                    raise SystemExit("build-district-search: %s %s: id %r names two districts (%r, %r) — "
                                     "fix the id template" % (tag, lid, d, props_of[d]["__title"], title))
                add_rings(groups, d, rings_of(f.get("geometry")))
                props_of.setdefault(d, {"__title": title})
        return groups, props_of
    feats = load_json(os.path.join(ROOT, tag, "data", "app", source["file"]))["features"]
    groups, props_of = {}, {}
    for f in feats:
        p = f.get("properties") or {}
        if source.get("ward"):
            d = str(p.get("key") or "") or None
        else:
            d = national_id(p.get(source["key"]), source["named"])
        if d is None:
            continue
        add_rings(groups, d, rings_of(f.get("geometry")))
        props_of.setdefault(d, p)
    return groups, props_of


def national_sort_key(d):
    m = re.match(r"(\d+)(.*)", d)
    return (0, int(m.group(1)), m.group(2)) if m else (1, 0, d.lower())


def build_national(tag):
    layers, sources, problems = national_layers(tag)
    if problems:
        raise SystemExit("build-district-search: " + "; ".join(problems))
    features = []
    for lid, spec in layers.items():
        groups, props_of = national_groups(tag, lid, sources[lid])
        if not groups:
            raise SystemExit("build-district-search: %s %s has no districts in %s" % (tag, lid, sources[lid]["file"]))
        titles = {d: national_title(spec, d, props_of[d]) for d in groups}
        if len(set(titles.values())) != len(titles):
            raise SystemExit("build-district-search: %s %s: two districts would show the same name" % (tag, lid))
        for d in sorted(groups, key=national_sort_key):
            rings = groups[d]
            features.append({"type": "Feature",
                             "geometry": {"type": "Point", "coordinates": interior_point(rings)},
                             "properties": {"layer": lid, "id": d, "name": titles[d],
                                            "bbox": [round(v, DIGITS) for v in bbox_of(rings)]}})
    return {
        "type": "FeatureCollection",
        "_about": "GENERATED by scripts/build_district_search.py --national from data/district-search-national.json and this state's own boundary files. Never hand-edit; --check in CI fails on drift.",
        "layers": layers,
        "features": features,
    }


def check_national(tag):
    """(fails, districts checked) for one state's index."""
    fails = []
    out = os.path.join(ROOT, tag, "data", "app", INDEX_NAME)
    if not os.path.exists(out):
        return ["%s: %s is missing; run the builder with --national %s" % (tag, os.path.relpath(out, ROOT), tag)], 0
    if (state_worksheet(tag).get("district_search") or {}).get("file") != INDEX_NAME:
        fails.append("%s: metro-worksheet.json has no district_search key naming %s, so the app never reads it"
                     % (tag, INDEX_NAME))
    doc = load_json(out)
    layers, sources, problems = national_layers(tag)
    fails += problems
    if doc.get("layers") != layers:
        fails.append("%s: the layers/phrases section is not what district-search-national.json and the "
                     "worksheet give — rebuild" % tag)
    index_html = open(os.path.join(ROOT, tag, "index.html"), encoding="utf-8").read()
    by_layer = {}
    for f in doc.get("features", []):
        by_layer.setdefault((f.get("properties") or {}).get("layer"), []).append(f)
    for lid in set(by_layer) - set(layers):
        fails.append("%s %s: districts in the index for a layer it does not name" % (tag, lid))
    checked = 0
    for lid, spec in layers.items():
        src = sources[lid]
        gone = [fn for fn in src.get("files") or [src["file"]] if fn not in index_html]
        if gone:
            fails.append("%s %s: %s/index.html no longer loads %s" % (tag, lid, tag, ", ".join(gone)))
            continue
        groups, props_of = national_groups(tag, lid, src)
        feats = by_layer.get(lid, [])
        ids = [f["properties"]["id"] for f in feats]
        if len(set(ids)) != len(ids):
            fails.append("%s %s: a district is listed twice" % (tag, lid))
        if set(ids) != set(groups):
            fails.append("%s %s: index has %s, boundary file has %s — rebuild"
                         % (tag, lid, sorted(set(ids) - set(groups)) or "no extras",
                            sorted(set(groups) - set(ids)) or "nothing missing"))
        for f in feats:
            d = f["properties"]["id"]
            if d not in groups:
                continue
            if f["properties"].get("name") != national_title(spec, d, props_of[d]):
                fails.append("%s %s %s: name %r does not follow the phrase file" % (tag, lid, d, f["properties"].get("name")))
            x, y = f["geometry"]["coordinates"]
            if not point_in_rings(x, y, groups[d]):
                fails.append("%s %s %s: its point %s is not inside the district it names" % (tag, lid, d, [x, y]))
            want = bbox_of(groups[d])
            got = f["properties"].get("bbox") or []
            if len(got) != 4 or any(abs(a - b) > BBOX_TOLERANCE for a, b in zip(got, want)):
                fails.append("%s %s %s: extent %s does not match its geometry" % (tag, lid, d, got))
            checked += 1
    return fails, checked


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true", help="offline CI gate; never writes")
    ap.add_argument("--county-dump", help="a dump_layer_districts.mjs output to use instead of running it")
    ap.add_argument("--national", nargs="*", metavar="TAG",
                    help="rebuild the other states' indexes (all of them, or the tags named) instead of Illinois's")
    args = ap.parse_args()
    if args.check:
        sys.exit(check() | check_all_national())
    if args.national is not None:
        tags = args.national or national_states()
        for tag in tags:
            if tag not in national_states():
                raise SystemExit("build-district-search: %r is not a state the national tier builds" % tag)
            doc = build_national(tag)
            write(doc, os.path.join(ROOT, tag, "data", "app", INDEX_NAME))
            print("build-district-search: wrote %s/data/app/%s (%d districts)" % (tag, INDEX_NAME, len(doc["features"])))
        sys.exit(check_all_national())
    doc = build(args.county_dump)
    write(doc)
    print("build-district-search: wrote %s (%d districts)" % (os.path.relpath(OUT, ROOT), len(doc["features"])))
    sys.exit(check())


def check_all_national():
    fails, checked, states = [], 0, national_states()
    for tag in states:
        f, n = check_national(tag)
        fails += f
        checked += n
    if fails:
        print("build-district-search: FAIL (national tier)")
        for f in fails:
            print("  - " + f)
        return 1
    print("build-district-search: OK — national tier: %d district(s) in %d state(s), each re-derived from "
          "its boundary file (inside, extent and name verified)" % (checked, len(states)))
    return 0


if __name__ == "__main__":
    main()
