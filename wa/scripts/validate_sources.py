#!/usr/bin/env python3
"""
Source freshness gate for the app's data layers.

Why this exists: unlike the roster scrapers (which re-pull the same page every
week), several layers point at a *specific* upstream dataset that the publisher
silently supersedes with a new one:

  * Socrata portal datasets can be versioned by year. The reference fork's CPS
    attendance-boundary layers, for example, are published fresh every school
    year under a BRAND NEW dataset id (…SY2526 → …SY2627), so the id hardcoded
    in index.html keeps returning last year's boundaries long after a newer one
    exists. Nothing errors; the data just quietly goes stale. Washington's
    instance reads no Socrata portal, so that list is empty here.
  * Pre-built boundary layers were downloaded at build time from Census
    TIGERweb: the congressional map (layer 0, the map drawn after the 2020
    census and first used in 2022) and the 49 legislative districts both
    chambers are elected from (the 2026 state legislative layers). The check
    there is provenance: is the source we cite still reachable, and is it
    still the map the shipped file was drawn from.

This script does NOT edit index.html or any data file — swapping a dataset id
is a judgement call (the "newer" dataset may have a different schema), so, like
the roster workflows, it surfaces drift for a human instead of auto-applying it.

What it checks (findings carry a severity — FAIL, WARN, or OK):
  1. Manifest ↔ app coherence: every dataset id / data file the manifest knows
     about is still referenced in index.html (guards this file drifting from the
     app it validates).                                                   [FAIL]
  2. Socrata datasets: each id still resolves and still carries the stable part
     of its expected name (a rename usually means it was replaced).       [FAIL]
     For year-versioned datasets, the portal catalog is searched for a newer
     edition than the one in use.                                         [WARN]
  3. Provenance: the cited source URL is reachable and the built data/app file
     is present.                                           [WARN / FAIL if gone]
  4. Live service endpoints (Census TIGERweb, the USGS National Map):
     answering for Washington, with a count at or above its floor.        [WARN]
  5. The congressional map: congress-districts.json is TIGERweb layer 0 (the
     120th Congress), which in Washington is the same map as layer 4 (the
     119th): the map drawn after the 2020 census, first used in 2022.
     It is right until noon on 3 January 2029. From 1 December 2028 this check
     says so every month; it also says so if either layer is renamed, since
     the builder would then refuse to rebuild.                            [WARN]
  6. The legislative map: TIGERweb's 2026 state legislative layers (layer 1,
     which is drawn, and layer 2, its twin) still carry the names the builder
     refuses a rebuild on, so a rolled vintage is
     read by a person a month after it appears rather than on the day
     somebody rebuilds.                                                   [WARN]

Exit status: 0 when nothing needs a human (OK or WARN only), 1 on any FAIL.
Newer-edition detection is deliberately WARN, not FAIL — the current dataset
still works and a person decides whether/when to migrate. The scheduled
workflow (.github/workflows/wa-validate-sources.yml) opens an issue on WARN or
FAIL so drift is never silent, without turning the build red.

Usage:
    python3 wa/scripts/validate_sources.py                 # human-readable report
    python3 wa/scripts/validate_sources.py --report r.md   # also write markdown
    python3 wa/scripts/validate_sources.py --status-file s.txt   # ok|warn|fail
    python3 wa/scripts/validate_sources.py --offline       # manifest↔app checks only
"""

import argparse
import datetime
import os
import re
import sys
_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(_HERE)),
                                "scripts"))
from scraper_common import require_robots_once  # noqa: E402  (FLEET_SHARED)

try:
    import requests
except ImportError:  # pragma: no cover - requests is pinned in requirements.txt
    requests = None

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INDEX_HTML = os.path.join(REPO_ROOT, "index.html")
APP_DATA_DIR = os.path.join(REPO_ROOT, "data", "app")

HTTP_TIMEOUT = 25

# The freshness gate's source manifest for the Washington instance. Every
# layer this instance adds gets its rows here in the same change (CLAUDE.md's
# conventions; the reference repo's validate_sources.py shows a mature
# manifest's full shape, including year-search patterns and the `blocked`
# inversion).
SOCRATA_DOMAIN = "data.invalid"  # this instance reads no Socrata portal
CATALOG_API = "https://api.us.socrata.com/api/catalog/v1"

# Socrata dataset ids the app hardcodes (none).
SOCRATA = []

LEGISLATIVE = "https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/Legislative/MapServer"
STATE_COUNTY = "https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/State_County/MapServer/1"

# Same-origin data/app files and the upstream source each was built from.
PROVENANCE = [
    {
        "layer": "voting-precinct",
        "app_file": "wa-precincts.json",
        "source_url": "https://www.sos.wa.gov/sites/default/files/2026-10/Statewide_Precincts_2026General_0.zip",
        "note": "Every Washington precinct with a shape, from the Secretary of State's statewide precinct file for the 2026 general election on the Precinct Shapefiles page; pre-built by wa/scripts/build_wa_precincts.py through scripts/statewide_precincts.py, whose --watch reads the listing and the file and compares them with the fingerprint recorded when the shipped file was built (quarterly row in wa/WATCH.md).",
    },
    {
        "layer": "us-house",
        "app_file": "congress-districts.json",
        "source_url": LEGISLATIVE + "/0",
        "note": (
            "10 congressional districts pre-built from TIGERweb's layer 0, the "
            "120th Congress's map, by wa/scripts/build_legislative_boundaries.py. "
            "In Washington it is the same map as layer 4, the 119th Congress's "
            "(the builder holds every district's intersection-over-union at "
            "0.9999 or more, measured 2026-11-11): the map drawn after the 2020 "
            "census. Check 5 below says when the map has to be re-read."
        ),
    },
    {
        "layer": "us-house",
        "app_file": "congress-roster.json",
        "source_url": "https://unitedstates.github.io/congress-legislators/legislators-current.json",
        "note": "Delegation roster from the public-domain congress-legislators project; refreshed weekly by update-wa-congress-roster.yml.",
    },
    {
        "layer": "wa-senate, wa-house",
        "app_file": "wa-legislative-districts.json",
        "source_url": LEGISLATIVE + "/1",
        "note": (
            "49 legislative districts pre-built from TIGERweb's 2026 state "
            "legislative layer (upper chamber) by the same builder. Washington "
            "elects one senator and two representatives from each of the same "
            "49 districts, so this one file serves both chambers' layers; the "
            "builder refuses unless layer 2 (lower chamber) carries the same 49 "
            "districts. Check 6 below watches both layers' names."
        ),
    },
    {
        "layer": "wa-senate",
        "app_file": "wa-senate-members.json",
        "source_url": "https://leg.wa.gov/legislators/",
        "note": (
            "The Legislature's own member list and each senator's own page; "
            "rebuilt weekly by wa/scripts/build_wa_legislature_roster.py."
        ),
    },
    {
        "layer": "wa-house",
        "app_file": "wa-house-members.json",
        "source_url": "https://leg.wa.gov/legislators/",
        "note": (
            "The same member list and each representative's own page, read by "
            "the same builder; each district's record lists its two "
            "representatives by position, and a district the list gives fewer "
            "is shipped as a short record with the date it was read."
        ),
    },
    {
        "layer": "county",
        "app_file": "state-counties.json",
        "source_url": STATE_COUNTY,
        "note": (
            "The 39 counties pre-built from TIGERweb by "
            "wa/scripts/build_state_counties.py (Douglas-Peucker at 5 m, held "
            "to an 8 m fidelity ceiling)."
        ),
    },
    {
        "layer": "county",
        "app_file": "metro-outline.json",
        "source_url": STATE_COUNTY,
        "note": (
            "The state outline for the coverage wash, dissolved from the 39 "
            "counties by wa/scripts/build_metro_outline.py. "
            "Its --check is offline and holds the shipped file to one INSIDE "
            "anchor per county plus OUTSIDE anchors over the state line."
        ),
    },
    {
        "layer": "wa-superior-court",
        "app_file": "wa-judicial-districts.json",
        "source_url": "https://www.courts.wa.gov/court_dir/?fa=court_dir.judicialdistricts",
        "note": "Washington's 32 superior courts, dissolved from the 39 counties by scripts/build_state_courts.py from the Judicial Districts Reference List (excerpt in wa/data/source/courts/wa-courts.txt, read 2026-11-27).",
    },
    {
        "layer": "wa-superior-court",
        "app_file": "wa-district-judges.json",
        "source_url": "https://www.courts.wa.gov/court_dir/",
        "note": "The superior court judges of each court, read from its counties' Court Directory pages by scripts/build_state_courts.py --fetch wa, which stops if counties sharing a court disagree or a court lists more judges than RCW 2.08.061 to 2.08.065 allow. The monthly re-read is a row in wa/WATCH.md.",
    },
    {
        "layer": "city-ward",
        "app_file": "wa-city-wards.json",
        "source_url": "https://services.arcgis.com/ZOyb2t4B0UYuYNYH/arcgis/rest/services/Seattle_City_Council_Districts_including_Water/FeatureServer/1",
        "note": "Seattle's 7 council districts from the city's own layer on ArcGIS Online (the layer that includes water, so houseboats and piers are in a district), pre-built by wa/scripts/build_wa_city_wards.py through scripts/city_ward_maps.py, which takes the cities to draw from wa/data/source/wa-city-council-seats.json; the quarterly --watch row in wa/WATCH.md compares each map with the fingerprint recorded when the shipped file was built.",
    },
    {
        "layer": "city-ward",
        "app_file": "wa-city-wards.json",
        "source_url": "https://services3.arcgis.com/SCwJH1pD8WSn5T5y/arcgis/rest/services/City_Council_Districts/FeatureServer/0",
        "note": "Tacoma's 5 council districts from the city's own layer on ArcGIS Online, pre-built by the same builder into the same file.",
    },
    {
        "layer": "city-ward",
        "app_file": "wa-city-wards.json",
        "source_url": "https://services6.arcgis.com/z6WYi9VRHfgwgtyW/arcgis/rest/services/Everett_City_Council_Districts/FeatureServer/0",
        "note": "Everett's 5 council districts from Snohomish County's layer on ArcGIS Online (the county runs Everett's elections), pre-built by the same builder into the same file.",
    },
    {
        "layer": "city-ward",
        "app_file": "wa-city-wards.json",
        "source_url": "https://gis.pasco-wa.gov/gs/rest/services/Citybase_Published_Layers/Council_Districts/FeatureServer/11",
        "note": "Pasco's 6 council districts from the city's own map server (the at-large record left out), pre-built by the same builder into the same file.",
    },
    {
        "layer": "city-ward",
        "app_file": "wa-city-wards.json",
        "source_url": "https://services8.arcgis.com/5K6vnOH0GkPyJs6A/arcgis/rest/services/P_Council/FeatureServer/0",
        "note": "Puyallup's 3 council districts from the city's own layer on ArcGIS Online, pre-built by the same builder into the same file.",
    },
    {
        "layer": "city-ward",
        "app_file": "wa-city-wards.json",
        "source_url": "https://services6.arcgis.com/qt3UCV9x5kB4CwRA/arcgis/rest/services/City_Council_Outlines/FeatureServer/0",
        "note": "Bremerton's 7 council districts from Kitsap County's layer on ArcGIS Online (the county runs Bremerton's elections), pre-built by the same builder into the same file.",
    },
    {
        "layer": "city-ward",
        "app_file": "wa-city-wards.json",
        "source_url": "https://services.arcgis.com/3PDwyTturHqnGCu0/arcgis/rest/services/City_Council/FeatureServer/2",
        "note": "Spokane's 3 council districts from the city's own layer on ArcGIS Online, pre-built by the same builder into the same file.",
    },
    {
        "layer": "city-ward",
        "app_file": "wa-city-wards.json",
        "source_url": "https://services7.arcgis.com/Tg1NKl9jSAarBGJc/arcgis/rest/services/Council_Wards/FeatureServer/12",
        "note": "Pullman's 3 council wards from the city's own layer on ArcGIS Online, pre-built by the same builder into the same file.",
    },
]

# Washington's envelope, as index.html writes it for the ZIP layer
# (WA_BBOX_ENVELOPE, Esri's {xmin,...} form) and for the USGS layers
# (METRO_BBOX, generated from the worksheet's metro_bbox). The ZIP envelope is
# a little wider than the state's box, so the two carry different numbers;
# each row is counted over the literal its loader reads, and check 1 fails
# when either moves.
ZIP_ENVELOPE_LITERAL = "xmin: -124.9, ymin: 45.49, xmax: -116.86, ymax: 49.06"
USGS_ENVELOPE_LITERAL = "minLng: -124.85, minLat: 45.54, maxLng: -116.91, maxLat: 49.01"
_ENVELOPE_TAIL = "&geometryType=esriGeometryEnvelope&inSR=4326&spatialRel=esriSpatialRelIntersects"
ZIP_ENVELOPE_QUERY = "&geometry=-124.9%2C45.49%2C-116.86%2C49.06" + _ENVELOPE_TAIL
ENVELOPE_QUERY = "&geometry=-124.85%2C45.54%2C-116.91%2C49.01" + _ENVELOPE_TAIL

ENDPOINTS = [
    # The live layers -- no builder, no committed data/app file of their own
    # (the census layers are drawn from tile archives mirrored by
    # scripts/mirror_tiger_tiles.py, whose weekly job watches the data) -- so
    # what this list watches is the endpoint still ANSWERING FOR WASHINGTON:
    # a returnCountOnly query per layer, so a service moved, renamed or
    # silently emptied for this state surfaces as a WARN instead of as cards
    # that quietly stop resolving.
    #
    # The counts below are measured 2026-11-11 and are RECORDED, not asserted:
    # this validator reports, it never edits the app. Incorporated places 281
    # (212 cities, 69 towns) · unified school districts 295. TIGERweb's
    # secondary and elementary layers carry nothing for Washington, so they
    # are neither drawn nor watched.
    {
        "layer": "municipality",
        "url": "https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/Places_CouSub_ConCity_SubMCD/MapServer/4/query?where=STATE%3D%2753%27&returnCountOnly=true&f=json",
        "min_count": 275,  # 281 measured 2026-11-11; a new city is incorporated rarely and a lost one is news
    },
    {
        "layer": "school-district-unified",
        "url": "https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/School/MapServer/0/query?where=STATE%3D%2753%27&returnCountOnly=true&f=json",
        "min_count": 285,   # 295 measured 2026-11-11; districts merge now and then
    },
    # USGS structures, counted rather than fetched, because the count is the
    # thing at risk: the service caps a response at 2,000 records and says so
    # with HTTP 200 + exceededTransferLimit rather than an error. min_count is
    # what makes each row a real tripwire rather than a ping.
    #
    # returnCountOnly IS NOT SUBJECT TO maxRecordCount, so none of these rows can
    # see the client truncating. What catches a broken pager is the browser gate
    # -- wa/scripts/smoke_test.mjs asserts the loader makes more than one
    # request and that the second page's station reaches the card.
    # Washington's three layers are all under the cap, measured 2026-11-11, and
    # are paged anyway.
    #
    # Counted over the app's own envelope (METRO_BBOX), which reaches into
    # Oregon, Idaho and British Columbia where the border is not straight, so
    # these are the counts the app downloads rather than the state's exact
    # totals.
    {
        "layer": "post-office",
        "url": ("https://carto.nationalmap.gov/arcgis/rest/services/structures/MapServer/38/query"
                "?where=1%3D1" + ENVELOPE_QUERY + "&returnCountOnly=true&f=json"),
        "min_count": 525,  # 585 measured 2026-11-11
        "envelope": USGS_ENVELOPE_LITERAL,
    },
    {
        "layer": "fire-station",
        "url": ("https://carto.nationalmap.gov/arcgis/rest/services/structures/MapServer/51/query"
                "?where=1%3D1" + ENVELOPE_QUERY + "&returnCountOnly=true&f=json"),
        "min_count": 1260,  # 1,403 measured 2026-11-11
        "envelope": USGS_ENVELOPE_LITERAL,
    },
    {
        "layer": "police-station",
        "url": ("https://carto.nationalmap.gov/arcgis/rest/services/structures/MapServer/53/query"
                "?where=1%3D1" + ENVELOPE_QUERY + "&returnCountOnly=true&f=json"),
        "min_count": 285,  # 318 measured 2026-11-11
        "envelope": USGS_ENVELOPE_LITERAL,
    },
    # ZCTAs carry NO STATE field, so this one is counted by ENVELOPE, in Esri's
    # own comma form -- the {minLng,...} shape makes TIGERweb answer HTTP 200
    # with a JSON error envelope. min_count is what makes this a real check
    # rather than a reachability ping. The envelope is the app's own
    # (WA_BBOX_ENVELOPE in index.html).
    {
        "layer": "zip-code",
        "url": ("https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/PUMA_TAD_TAZ_UGA_ZCTA/MapServer/11/query"
                "?where=1%3D1" + ZIP_ENVELOPE_QUERY + "&returnCountOnly=true&f=json"),
        "min_count": 700,  # 740 measured 2026-11-11, over the envelope rather than the state (606 inside or reaching into it)
        "envelope": ZIP_ENVELOPE_LITERAL,
    },
]

# Check 5's dates and the two layers the congressional file is held to. The
# builder (wa/scripts/build_legislative_boundaries.py) holds the same names
# and dates, and refuses a rebuild once either stops being true.
CONGRESS_LAYERS = [
    (LEGISLATIVE + "/0?f=json", "120th Congressional Districts"),
    (LEGISLATIVE + "/4?f=json", "119th Congressional Districts"),
]
CONGRESS_SERVING_UNTIL = "2029-01-03"
CONGRESS_WARN_FROM = "2028-12-01"

# Check 6: the legislative map's TIGERweb layers, with the names the builder
# refuses a rebuild on (its LAYERS table and check_twin). Layer 1 is drawn for
# both chambers; layer 2 is the twin it is measured against.
CHAMBER_LAYERS = [
    {
        "layer": "wa-senate",
        "url": LEGISLATIVE + "/1?f=json",
        "name": "2026 State Legislative Districts - Upper",
    },
    {
        "layer": "wa-house",
        "url": LEGISLATIVE + "/2?f=json",
        "name": "2026 State Legislative Districts - Lower",
    },
]

FAIL, WARN, OK = "FAIL", "WARN", "OK"


class Findings(object):
    """Collects (severity, layer, message) rows and tracks the worst seen."""

    def __init__(self):
        self.rows = []

    def add(self, severity, layer, message):
        self.rows.append((severity, layer, message))

    def status(self):
        if any(s == FAIL for s, _, _ in self.rows):
            return "fail"
        if any(s == WARN for s, _, _ in self.rows):
            return "warn"
        return "ok"


def http_get(url, want_json=True, params=None):
    """GET with a sane UA; returns (ok, payload_or_error). Never raises."""
    if requests is None:
        return False, "requests not installed"
    ua = "districtry source validator (+https://districtry.com/wa/)"
    try:
        require_robots_once(url, ua, headers={"User-Agent": ua},
                            label="wa-validate-sources")
    except SystemExit:
        # require_robots_once has printed why and exits on a refusal or an
        # unreadable policy. Here that is one source's finding rather than the
        # end of the run, and nothing is fetched from the host either way.
        return False, "robots.txt refuses this client or could not be read (the reason is printed above); nothing fetched"
    try:
        resp = requests.get(
            url,
            params=params,
            timeout=HTTP_TIMEOUT,
            headers={"User-Agent": ua},
        )
    except Exception as e:  # network/TLS/proxy errors are a finding, not a crash
        return False, "request failed: %s" % e
    if resp.status_code >= 400:
        return False, "HTTP %d" % resp.status_code
    # 202 is never a real document. "Accepted" means the request was taken for
    # later processing, and the bot-management fronts in front of several
    # government sites use it for their interstitial. Treat it as unreachable
    # and say why, so the two signals agree.
    if resp.status_code == 202:
        return False, "HTTP 202 — bot-management interstitial, not the document"
    if not want_json:
        return True, resp
    try:
        return True, resp.json()
    except ValueError as e:
        return False, "non-JSON response: %s" % e


# ---- check 1: the manifest still matches what index.html actually uses -------
def check_manifest_matches_app(html, findings):
    for d in SOCRATA:
        if d["id"] not in html:
            findings.add(FAIL, d["layer"],
                         "dataset id %s not found in index.html — manifest is "
                         "out of sync with the app (update wa/scripts/validate_sources.py)"
                         % d["id"])
    for p in PROVENANCE:
        # A file the app addresses by a slug built at RUNTIME has no literal to
        # find — the same `dynamic_reference` exemption validate_index.py
        # grants. The entry names the suffix instead, and the drift check
        # looks for THAT: a card that stopped fetching the family at all
        # still fails here. (No such entries yet in this instance.)
        needle = p.get("app_file_pattern") or ("data/app/" + p["app_file"])
        if needle not in html:
            findings.add(FAIL, p["layer"],
                         "index.html no longer references %s — manifest drift"
                         % needle)
    for e in ENDPOINTS:
        # The envelope is the app's own, so a change to one side is drift.
        if e.get("envelope") and e["envelope"] not in html:
            findings.add(FAIL, e["layer"],
                         "index.html no longer carries the envelope this check counts "
                         "%s over (%s) — update the endpoint row with the app's new one"
                         % (e["layer"], e["envelope"]))


# ---- check 2: Socrata datasets resolve, keep their name, aren't superseded ---
def newest_edition(cfg):
    """Search the portal catalog for the newest edition matching cfg.

    Returns (id, name, year_int) for the highest `pattern` capture, or None if
    the search is unavailable / finds nothing usable.
    """
    ys = cfg["year_search"]
    ok, payload = http_get(CATALOG_API, params={
        "domains": SOCRATA_DOMAIN,
        "q": ys["query"],
        "only": "dataset,map,geospatial",
        "limit": 200,
    })
    if not ok or not isinstance(payload, dict):
        return None
    rx = re.compile(ys["pattern"])
    best = None
    for r in payload.get("results", []):
        res = r.get("resource", {})
        name = res.get("name", "")
        if cfg["name_contains"] not in name:
            continue
        m = rx.search(name)
        if not m:
            continue
        year = int(m.group(1))
        if best is None or year > best[2]:
            best = (res.get("id"), name, year)
    return best


def check_socrata(findings, offline):
    for cfg in SOCRATA:
        layer = cfg["layer"]
        if offline:
            continue
        ok, meta = http_get("https://%s/api/views/%s.json" % (SOCRATA_DOMAIN, cfg["id"]))
        if not ok:
            findings.add(FAIL, layer,
                         "dataset %s does not resolve on the portal (%s) — likely "
                         "retired or replaced" % (cfg["id"], meta))
            continue
        name = meta.get("name", "") if isinstance(meta, dict) else ""
        if cfg["name_contains"] not in name:
            findings.add(FAIL, layer,
                         "dataset %s is now named %r — expected it to contain %r; "
                         "the id may have been repurposed"
                         % (cfg["id"], name, cfg["name_contains"]))
            continue

        if "year_search" not in cfg:
            findings.add(OK, layer, "%s — %r" % (cfg["id"], name))
            continue

        # year-versioned: is a newer edition published?
        cur = re.search(cfg["year_search"]["pattern"], name)
        cur_year = int(cur.group(1)) if cur else None
        newest = newest_edition(cfg)
        if newest is None or cur_year is None:
            findings.add(OK, layer,
                         "%s — %r (newer-edition search unavailable)" % (cfg["id"], name))
        elif newest[2] > cur_year and newest[0] != cfg["id"]:
            findings.add(WARN, layer,
                         "in use: %s (%r). NEWER edition on the portal: %s (%r). "
                         "Review the newer dataset's schema, then update the id in index.html."
                         % (cfg["id"], name, newest[0], newest[1]))
        else:
            findings.add(OK, layer, "%s — %r (newest edition)" % (cfg["id"], name))


# ---- check 3: shapefile provenance reachable, built file present ------------
def check_provenance(findings, offline):
    for p in PROVENANCE:
        layer = p["layer"]
        fpath = os.path.join(APP_DATA_DIR, p["app_file"])
        if not os.path.exists(fpath):
            findings.add(FAIL, layer, "built data file data/app/%s is missing" % p["app_file"])
        if offline:
            continue
        ok, res = http_get(p["source_url"], want_json=False)
        blocked = p.get("blocked")
        if ok and blocked:
            # The block LIFTING is the news — see il/scripts/validate_sources.py
            # for the fuller rationale (the fleet-wide `blocked` inversion).
            findings.add(WARN, layer,
                         "source is REACHABLE again (%s) — its recorded block appears to "
                         "have LIFTED. Re-test the scraper; if it works, drop the "
                         "`blocked` flag on this entry so a future outage warns again. "
                         "Recorded block: %s" % (p["source_url"], blocked))
        elif ok:
            findings.add(OK, layer, "source reachable: %s — %s" % (p["source_url"], p["note"]))
        elif blocked:
            findings.add(OK, layer,
                         "unreachable AS EXPECTED (%s) — %s. %s"
                         % (res, blocked, p["source_url"]))
        else:
            findings.add(WARN, layer,
                         "source not reachable (%s): %s. Boundaries change ~once a "
                         "decade; verify the source still exists and re-download if redrawn. %s"
                         % (res, p["source_url"], p["note"]))


# ---- check 4: live endpoints reachable --------------------------------------
def check_endpoints(findings, offline):
    if offline:
        return
    for e in ENDPOINTS:
        # An entry carrying `min_count` is checked for CONTENT, not just
        # reachability, and the difference is the whole point of the flag.
        # HTTP STATUS CANNOT SEE AN ESRI ERROR ENVELOPE: a malformed query
        # answers 200 with {"error": {"code": 400}} and no rows, which every
        # status-based check reads as healthy. That is exactly how ia/ shipped
        # a dead ZIP overlay for weeks (#718) while its own source validator
        # reported the layer reachable — the endpoint it probed was the layer's
        # METADATA, which was reachable and always would be. A count query with
        # a floor is the smallest check that could actually have caught it.
        want_json = "min_count" in e
        ok, res = http_get(e["url"], want_json=want_json)
        if not ok:
            findings.add(WARN, e["layer"],
                         "endpoint not reachable (%s): %s — the service may have been "
                         "renamed or retired" % (res, e["url"]))
            continue
        if not want_json:
            findings.add(OK, e["layer"], "endpoint reachable")
            continue
        if isinstance(res, dict) and "error" in res:
            findings.add(FAIL, e["layer"],
                         "the query answered HTTP 200 with an Esri ERROR ENVELOPE "
                         "(%s) — the request is malformed or the service rejected "
                         "it, and nothing about the status code says so: %s"
                         % (res.get("error"), e["url"]))
            continue
        count = res.get("count") if isinstance(res, dict) else None
        if count is None:
            findings.add(FAIL, e["layer"],
                         "the count query returned no `count` field, so the layer "
                         "cannot be confirmed to be answering: %s" % e["url"])
        elif count < e["min_count"]:
            findings.add(WARN, e["layer"],
                         "the query returns %d features, below the floor of %d "
                         "recorded when the layer shipped — the source may have "
                         "moved, been re-scoped, or started truncating: %s"
                         % (count, e["min_count"], e["url"]))
        else:
            findings.add(OK, e["layer"], "endpoint answering — %d features" % count)


# ---- check 5: the congressional map is still the one the members sit for ----
def check_congress_map(findings, offline, today=None):
    today = today or datetime.date.today().isoformat()
    if today >= CONGRESS_SERVING_UNTIL:
        findings.add(WARN, "us-house",
                     "the members elected on Washington's 2022 map in 2026 left office at noon "
                     "on 3 January 2029: re-read which map the 2028 election used, rebuild "
                     "congress-districts.json from the TIGERweb layer that carries it, and "
                     "change the us-house entry in wa/scripts/build_legislative_boundaries.py "
                     "— wa/WATCH.md has the steps")
    elif today >= CONGRESS_WARN_FROM:
        findings.add(WARN, "us-house",
                     "the members elected on Washington's 2022 map in 2026 leave office at noon "
                     "on 3 January 2029; congress-districts.json is right until then and must "
                     "be re-read that day — wa/WATCH.md has the steps")
    if offline:
        return
    for url, want in CONGRESS_LAYERS:
        ok, res = http_get(url)
        if not ok:
            findings.add(WARN, "us-house", "TIGERweb's layer %s is not reachable (%s)" % (url, res))
            continue
        name = res.get("name", "") if isinstance(res, dict) else ""
        if name != want:
            findings.add(WARN, "us-house",
                         "TIGERweb's layer %s is now %r, not %r: the shipped file is "
                         "unchanged, but wa/scripts/build_legislative_boundaries.py would "
                         "refuse to rebuild it until its layer table names the layers that "
                         "carry the 2022 map" % (url, name, want))
        else:
            findings.add(OK, "us-house", "TIGERweb's layer %s is still %r" % (url, name))


# ---- check 6: the legislative layers are still the 2026 vintage -----------
def check_chamber_maps(findings, offline):
    if offline:
        return
    for c in CHAMBER_LAYERS:
        ok, res = http_get(c["url"])
        if not ok:
            findings.add(WARN, c["layer"],
                         "TIGERweb's layer is not reachable (%s): %s" % (res, c["url"]))
            continue
        if not isinstance(res, dict) or "error" in res:
            findings.add(WARN, c["layer"],
                         "TIGERweb's layer answered an error (%s): %s"
                         % (res.get("error") if isinstance(res, dict) else res, c["url"]))
            continue
        name = res.get("name", "")
        if name != c["name"]:
            findings.add(WARN, c["layer"],
                         "TIGERweb's layer is now named %r, not %r. The shipped file is "
                         "unchanged, but wa/scripts/build_legislative_boundaries.py would "
                         "refuse to rebuild it: TIGERweb renumbers its layers when a "
                         "vintage rolls, so find the layer that carries the plan in force "
                         "before drawing anything. %s" % (name, c["name"], c["url"]))
        else:
            findings.add(OK, c["layer"], "TIGERweb's layer is still %r" % name)


def render(findings):
    order = {FAIL: 0, WARN: 1, OK: 2}
    rows = sorted(findings.rows, key=lambda r: (order[r[0]], r[1]))
    n_fail = sum(1 for s, _, _ in rows if s == FAIL)
    n_warn = sum(1 for s, _, _ in rows if s == WARN)
    n_ok = sum(1 for s, _, _ in rows if s == OK)
    lines = []
    lines.append("# Layer source validation")
    lines.append("")
    lines.append("**%d FAIL · %d WARN · %d OK**" % (n_fail, n_warn, n_ok))
    lines.append("")
    if n_fail or n_warn:
        lines.append("Sources below need a human look. Nothing is auto-changed — "
                     "review, then update `index.html` (dataset ids) or re-download the "
                     "boundary shapefile as needed.")
        lines.append("")
    for sev in (FAIL, WARN, OK):
        group = [r for r in rows if r[0] == sev]
        if not group:
            continue
        lines.append("## %s (%d)" % (sev, len(group)))
        for _, layer, msg in group:
            lines.append("- **%s** — %s" % (layer, msg))
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def main():
    ap = argparse.ArgumentParser(description="Validate the app's data-layer sources are current.")
    ap.add_argument("--report", metavar="PATH", help="write the markdown report to PATH (also printed to stdout)")
    ap.add_argument("--status-file", metavar="PATH", help="write ok|warn|fail to PATH (for CI)")
    ap.add_argument("--offline", action="store_true", help="run only the manifest↔index.html checks (no network)")
    args = ap.parse_args()

    if not os.path.exists(INDEX_HTML):
        print("validate_sources: FAIL — index.html not found at %s" % INDEX_HTML, file=sys.stderr)
        sys.exit(1)
    html = open(INDEX_HTML).read()

    if not args.offline and requests is None:
        print("validate_sources: requests not installed; run with --offline or "
              "`pip install -c wa/scripts/requirements.txt requests`", file=sys.stderr)
        sys.exit(1)

    findings = Findings()
    check_manifest_matches_app(html, findings)
    check_socrata(findings, args.offline)
    check_provenance(findings, args.offline)
    check_endpoints(findings, args.offline)
    check_congress_map(findings, args.offline)
    check_chamber_maps(findings, args.offline)

    report = render(findings)
    sys.stdout.write(report)
    if args.report:
        with open(args.report, "w") as f:
            f.write(report)

    status = findings.status()
    if args.status_file:
        with open(args.status_file, "w") as f:
            f.write(status)

    sys.exit(1 if status == "fail" else 0)


if __name__ == "__main__":
    main()
