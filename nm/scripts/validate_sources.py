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
    exists. Nothing errors; the data just quietly goes stale. New Mexico's
    instance reads no Socrata portal, so that list is empty here.
  * Pre-built boundary layers were downloaded at build time from Census
    TIGERweb: the congressional map (layer 0, the 120th Congress's) and both
    chambers' maps (the 2026 state legislative layers). The check there
    is provenance: is the source we cite still reachable, and is it still the
    map the shipped file was drawn from.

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
     answering for New Mexico, with a count at or above its floor.      [WARN]
  5. The congressional map: congress-districts.json is TIGERweb layer 0 (the
     120th Congress), which in New Mexico is the same map as layer 4 (the
     119th), measured 2026-11-12.
     It is right until noon on 3 January 2029. From 1 December 2028 this check
     says so every month; it also says so if either layer is renamed, since
     the builder would then refuse to rebuild.                            [WARN]
  6. The two chambers' maps: TIGERweb's 2026 state legislative layers still
     carry the names the builder refuses a rebuild on, so a rolled vintage is
     read by a person a month after it appears rather than on the day
     somebody rebuilds.                                                   [WARN]

Exit status: 0 when nothing needs a human (OK or WARN only), 1 on any FAIL.
Newer-edition detection is deliberately WARN, not FAIL — the current dataset
still works and a person decides whether/when to migrate. The scheduled
workflow (.github/workflows/nm-validate-sources.yml) opens an issue on WARN or
FAIL so drift is never silent, without turning the build red.

Usage:
    python3 nm/scripts/validate_sources.py                 # human-readable report
    python3 nm/scripts/validate_sources.py --report r.md   # also write markdown
    python3 nm/scripts/validate_sources.py --status-file s.txt   # ok|warn|fail
    python3 nm/scripts/validate_sources.py --offline       # manifest↔app checks only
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

# The freshness gate's source manifest for the New Mexico instance. Every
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
        "app_file": "nm-precincts.json",
        "source_url": "https://edacarcweb.unm.edu/arcgis/rest/services/SOS/NMSOS_Political/MapServer/0",
        "note": "Every New Mexico precinct, from the Voting Precinct layer of the Secretary of State's NMSOS_Political map service, run by the Earth Data Analysis Center at the University of New Mexico; pre-built by nm/scripts/build_nm_precincts.py through scripts/statewide_precincts.py, whose --watch compares the live layer with the fingerprint recorded when the shipped file was built (quarterly row in nm/WATCH.md).",
    },
    {
        "layer": "conservation-district",
        "app_file": "nm-conservation-districts.json",
        "source_url": "https://edacarcweb.unm.edu/arcgis/rest/services/SOS/NMSOS_Special/MapServer/20",
        "note": "New Mexico's 47 soil and water conservation districts from layer 20 of the Secretary of State's map of special districts (NMSOS_Special), pre-built by nm/scripts/build_nm_conservation_districts.py through scripts/published_district_layers.py, whose --watch compares the live layer with the fingerprint recorded when the shipped file was built (quarterly row in nm/WATCH.md). The map still calls Central Tri-County by its old name, Edgewood; the builder renames it.",
    },
    {
        "layer": "conservation-district",
        "app_file": "nm-conservation-supervisors.json",
        "source_url": "https://electionresults.sos.nm.gov/resultsCSV.aspx?text=All&type=STATE&map=CTY&eid=2897",
        "note": "Each district's elected supervisors from the Secretary of State's official results of the 2025 regular local election (this export) and the 2023 one (eid 2858), with their recounts (2899, 2860), read by nm/scripts/build_nm_conservation_supervisors.py, whose --watch fetches the four exports again and names the election whose conservation races changed (row in nm/WATCH.md after each regular local election).",
    },
    {
        "layer": "special-district",
        "app_file": "nm-special-districts.json",
        "source_url": "https://edacarcweb.unm.edu/arcgis/rest/services/SOS/NMSOS_Special/MapServer",
        "note": "New Mexico's 31 elected special districts other than the conservation districts, from 31 layers of the Secretary of State's map of special districts (NMSOS_Special: layers 1 to 4, 6, 7, 9 to 14, 17, 22 to 31, 33 to 37, 40, 42 and 43), pre-built by nm/scripts/build_nm_special_districts.py through scripts/published_district_layers.py, whose --watch compares the live layers with the fingerprint recorded when the shipped file was built (quarterly row in nm/WATCH.md).",
    },
    {
        "layer": "special-district",
        "app_file": "nm-special-district-boards.json",
        "source_url": "https://www.sos.nm.gov/wp-content/uploads/2025/08/FinalProclamation_2025_English.pdf",
        "note": "Each board's elected members from the Secretary of State's official results of the 2023 and 2025 regular local elections (eid 2858 and 2897, with their recounts 2860 and 2899), with this proclamation of the 2025 election for which seats were on that ballot, read by nm/scripts/build_nm_special_district_boards.py, whose --watch fetches the four exports again and names the election whose special district races changed (row in nm/WATCH.md after each regular local election).",
    },
    {
        "layer": "county-commissioner",
        "app_file": "nm-commission-districts.json",
        "source_url": "https://edacarcweb.unm.edu/arcgis/rest/services/SOS/NMSOS_Political/MapServer/4",
        "note": "The districts county commissioners are elected from, from layer 4 of the Secretary of State's map of political districts (NMSOS_Political), 101 districts in the 23 counties whose map matches the board that sits, pre-built by nm/scripts/build_nm_commission_districts.py through scripts/published_district_layers.py, whose --watch compares the live layer with the fingerprint recorded when the shipped file was built (quarterly row in nm/WATCH.md).",
    },
    {
        "layer": "county",
        "app_file": "nm-county-commissioners.json",
        "source_url": "https://electionstats.sos.nm.gov/",
        "note": "Every county's board of county commissioners (Los Alamos's county council), each member the winner of the seat's most recent general election, 2022 or 2024, from the Secretary of State's Election Statistics Data Hub (its CSV download of office 36, County Commissioner), with the official results of the 3 November 2026 general (eid 2917) marking the seats that change on 1 January 2027, read by nm/scripts/build_nm_county_commissioners.py (row in nm/WATCH.md for 1 January 2027 and after each general election).",
    },
    {
        "layer": "us-house",
        "app_file": "congress-districts.json",
        "source_url": LEGISLATIVE + "/0",
        "note": (
            "3 congressional districts pre-built from TIGERweb's layer 0, the "
            "120th Congress's map, by nm/scripts/build_legislative_boundaries.py. "
            "In New Mexico it is the same map as layer 4, the 119th Congress's "
            "(every district's intersection-over-union 1.0, measured "
            "2026-11-12), so it is right before and after 3 January 2027. "
            "Check 5 below says when the map has to be re-read."
        ),
    },
    {
        "layer": "us-house",
        "app_file": "congress-roster.json",
        "source_url": "https://unitedstates.github.io/congress-legislators/legislators-current.json",
        "note": "Delegation roster from the public-domain congress-legislators project; refreshed weekly by update-nm-congress-roster.yml.",
    },
    {
        "layer": "nm-senate",
        "app_file": "nm-senate-districts.json",
        "source_url": LEGISLATIVE + "/1",
        "note": "42 Senate districts pre-built from TIGERweb's 2026 state legislative layer (upper chamber) by the same builder, simplified on their own; check 6 below watches the layer's name.",
    },
    {
        "layer": "nm-house",
        "app_file": "nm-house-districts.json",
        "source_url": LEGISLATIVE + "/2",
        "note": "70 House districts pre-built from TIGERweb's 2026 state legislative layer (lower chamber) by the same builder, simplified on their own.",
    },
    {
        "layer": "nm-senate",
        "app_file": "nm-senate-members.json",
        "source_url": "https://www.nmlegis.gov/Members/Legislator_List?T=S",
        "note": "The Legislature's own Senate list and each senator's page at nmlegis.gov; rebuilt weekly by nm/scripts/build_nm_legislature_roster.py.",
    },
    {
        "layer": "nm-house",
        "app_file": "nm-house-members.json",
        "source_url": "https://www.nmlegis.gov/Members/Legislator_List?T=R",
        "note": "The Legislature's own House list and each representative's page, read by the same builder; a district the list does not carry gets a record naming nobody.",
    },
    {
        "layer": "county",
        "app_file": "state-counties.json",
        "source_url": STATE_COUNTY,
        "note": "The 33 counties pre-built from TIGERweb by nm/scripts/build_state_counties.py (Douglas-Peucker at 5 m, held to an 8 m fidelity ceiling).",
    },
    {
        "layer": "county",
        "app_file": "metro-outline.json",
        "source_url": STATE_COUNTY,
        "note": "The state outline for the coverage wash, dissolved from the 33 counties by nm/scripts/build_metro_outline.py. Its --check is offline and holds the shipped file to one INSIDE anchor per county plus OUTSIDE anchors over the state line.",
    },
    {
        "layer": "nm-judicial-district",
        "app_file": "nm-judicial-districts.json",
        "source_url": "https://nmcourts.gov/courts-by-district/",
        "note": "New Mexico's 13 judicial districts, dissolved from the 33 counties by scripts/build_state_courts.py from the Judicial Branch's Courts by District page (excerpt in nm/data/source/courts/nm-courts.txt, read 2026-11-27).",
    },
    {
        "layer": "nm-judicial-district",
        "app_file": "nm-district-judges.json",
        "source_url": "https://nmcourts.gov/resources/judicial-terms-and-retention-schedule/",
        "note": "The district judges of each district, read from the District Court Staggered Terms list (a PDF linked from the Judicial Terms and Retention Schedule page) by scripts/build_state_courts.py --fetch nm, which stops unless each district's divisions run from 1 with none skipped; a vacant division is listed as vacant. The monthly re-read is a row in nm/WATCH.md.",
    },
    {
        "layer": "city-ward",
        "app_file": "nm-city-wards.json",
        "source_url": "https://plagisweb.cabq.gov/agismaps/rest/services/agis/City_Council_Districts/FeatureServer/0",
        "note": "Albuquerque's 9 council districts from the city's own map server, pre-built by nm/scripts/build_nm_city_wards.py through scripts/city_ward_maps.py, which takes the cities to draw from nm/data/source/nm-city-council-seats.json; the quarterly --watch row in nm/WATCH.md compares each map's fingerprint recorded at the build. The names on the cards come from the city's own pages, and nm/scripts/build_nm_city_councils.py is what notices one of those changing.",
    },
    {
        "layer": "city-ward",
        "app_file": "nm-city-wards.json",
        "source_url": "https://services2.arcgis.com/KQGAxSQd2SGmmuxN/arcgis/rest/services/E1_Districts_for_Lookup/FeatureServer/1",
        "note": "Rio Rancho's 6 council districts from the city GIS office's layer on ArcGIS Online, pre-built by the same builder into the same file.",
    },
    {
        "layer": "city-ward",
        "app_file": "nm-city-wards.json",
        "source_url": "https://gis.santafenm.gov/server/rest/services/Who_is_My_Councilor_MIL1/MapServer/7",
        "note": "Santa Fe's 4 council districts from the city's own map server, pre-built by the same builder into the same file.",
    },
    {
        "layer": "city-ward",
        "app_file": "nm-city-wards.json",
        "source_url": "https://services6.arcgis.com/I7MpuerrA39ZTFsX/arcgis/rest/services/City_of_Roswell_Political_Boundaries/FeatureServer/3",
        "note": "Roswell's 5 wards from the city's own layer on ArcGIS Online, pre-built by the same builder into the same file.",
    },
    {
        "layer": "city-ward",
        "app_file": "nm-city-wards.json",
        "source_url": "https://services2.arcgis.com/cs2FQW0DKPgoFXGy/arcgis/rest/services/City_Commission_Districts_gdb/FeatureServer/0",
        "note": "Hobbs' 6 commission districts from the city's own layer on ArcGIS Online, pre-built by the same builder into the same file.",
    },
    {
        "layer": "city-ward",
        "app_file": "nm-city-wards.json",
        "source_url": "https://services1.arcgis.com/CZidbxjza1rSdynU/arcgis/rest/services/City_Commission_Zones/FeatureServer/0",
        "note": "Clovis' 4 commission districts from the city's own layer on ArcGIS Online, pre-built by the same builder into the same file.",
    },
    {
        "layer": "city-ward",
        "app_file": "nm-city-wards.json",
        "source_url": "https://services1.arcgis.com/4ii5mmz1d3LIlzwY/arcgis/rest/services/Council_Wards/FeatureServer/0",
        "note": "Carlsbad's 4 council districts from the layer of the district map the city's Elected Officials page links to, pre-built by the same builder into the same file.",
    },
    {
        "layer": "city-ward",
        "app_file": "nm-city-wards.json",
        "source_url": "https://services1.arcgis.com/tZhkGVr1gXGPSz0S/arcgis/rest/services/Administrative_base/FeatureServer/5",
        "note": "Alamogordo's 6 commission districts from the city's own layer on ArcGIS Online, pre-built by the same builder into the same file.",
    },
]

# New Mexico's envelope, as index.html writes it for the ZIP layer
# (NM_BBOX_ENVELOPE, Esri's {xmin,...} form) and for the USGS layers
# (METRO_BBOX, generated from the worksheet's metro_bbox). The ZIP envelope is
# a little wider than the state's box, so the two carry different numbers;
# each row is counted over the literal its loader reads, and check 1 fails
# when either moves.
ZIP_ENVELOPE_LITERAL = "xmin: -109.12, ymin: 31.27, xmax: -102.94, ymax: 37.07"
USGS_ENVELOPE_LITERAL = "minLng: -109.07, minLat: 31.32, maxLng: -102.99, maxLat: 37.02"
_ENVELOPE_TAIL = "&geometryType=esriGeometryEnvelope&inSR=4326&spatialRel=esriSpatialRelIntersects"
ZIP_ENVELOPE_QUERY = "&geometry=-109.12%2C31.27%2C-102.94%2C37.07" + _ENVELOPE_TAIL
ENVELOPE_QUERY = "&geometry=-109.07%2C31.32%2C-102.99%2C37.02" + _ENVELOPE_TAIL

ENDPOINTS = [
    # The live layers -- no builder, no committed data/app file of their own
    # (the census layers are drawn from tile archives mirrored by
    # scripts/mirror_tiger_tiles.py, whose weekly job watches the data) -- so
    # what this list watches is the endpoint still ANSWERING FOR NEW MEXICO:
    # a returnCountOnly query per layer, so a service moved, renamed or
    # silently emptied for this state surfaces as a WARN instead of as cards
    # that quietly stop resolving. The municipality row counts TIGERweb's
    # incorporated places.
    #
    # The counts are measured 2026-11-12 and RECORDED, not asserted: this
    # validator reports, it never edits the app. Each floor is about 90% of
    # the measured count (the count itself where it is under 50).
    # TIGERweb's secondary and elementary school layers carry nothing for
    # New Mexico (measured 2026-11-12), so they are neither drawn nor watched: a row
    # whose count is zero on purpose cannot tell a drop from the status quo.
    #
    # returnCountOnly IS NOT SUBJECT TO maxRecordCount, so the USGS rows cannot
    # see the client truncating at the service's 2,000-record page. What
    # catches a broken pager is the browser gate. The USGS rows are counted
    # over the app's own envelope (METRO_BBOX), which reaches past the state
    # line, so these are the counts the app downloads rather than the state's
    # exact totals.
    {
        "layer": "municipality",
        "url": "https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/Places_CouSub_ConCity_SubMCD/MapServer/4/query?where=STATE%3D%2735%27&returnCountOnly=true&f=json",
        "min_count": 90,  # 105 measured 2026-11-12
    },
    {
        "layer": "school-district-unified",
        "url": "https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/School/MapServer/0/query?where=STATE%3D%2735%27&returnCountOnly=true&f=json",
        "min_count": 80,  # 89 measured 2026-11-12
    },
    {
        "layer": "post-office",
        "url": ("https://carto.nationalmap.gov/arcgis/rest/services/structures/MapServer/38/query"
                "?where=1%3D1" + ENVELOPE_QUERY + "&returnCountOnly=true&f=json"),
        "min_count": 315,  # 350 measured 2026-11-12
        "envelope": USGS_ENVELOPE_LITERAL,
    },
    {
        "layer": "fire-station",
        "url": ("https://carto.nationalmap.gov/arcgis/rest/services/structures/MapServer/51/query"
                "?where=1%3D1" + ENVELOPE_QUERY + "&returnCountOnly=true&f=json"),
        "min_count": 620,  # 692 measured 2026-11-12
        "envelope": USGS_ENVELOPE_LITERAL,
    },
    {
        "layer": "police-station",
        "url": ("https://carto.nationalmap.gov/arcgis/rest/services/structures/MapServer/53/query"
                "?where=1%3D1" + ENVELOPE_QUERY + "&returnCountOnly=true&f=json"),
        "min_count": 170,  # 192 measured 2026-11-12
        "envelope": USGS_ENVELOPE_LITERAL,
    },
    # ZCTAs carry NO STATE field, so this one is counted by ENVELOPE, in Esri's
    # own comma form -- the {minLng,...} shape makes TIGERweb answer HTTP 200
    # with a JSON error envelope. The envelope is the app's own
    # (NM_BBOX_ENVELOPE in index.html), which reaches over the state line, so
    # the count is larger than the state's own ZIP codes.
    {
        "layer": "zip-code",
        "url": ("https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/PUMA_TAD_TAZ_UGA_ZCTA/MapServer/11/query"
                "?where=1%3D1" + ZIP_ENVELOPE_QUERY + "&returnCountOnly=true&f=json"),
        "min_count": 425,  # 474 measured 2026-11-12, over the envelope
        "envelope": ZIP_ENVELOPE_LITERAL,
    },
]

# Check 5's dates and the layers the congressional file is held to. The
# builder (nm/scripts/build_legislative_boundaries.py) holds the same names
# and dates, and refuses a rebuild once either stops being true.
CONGRESS_LAYERS = [
    (LEGISLATIVE + "/0?f=json", "120th Congressional Districts"),
    (LEGISLATIVE + "/4?f=json", "119th Congressional Districts"),
]
CONGRESS_SERVING_UNTIL = "2029-01-03"
CONGRESS_WARN_FROM = "2028-12-01"

# Check 6: the chambers' TIGERweb layers, with the names the builder refuses a
# rebuild on (its LAYERS table and check_serving_map).
CHAMBER_LAYERS = [
    {
        "layer": "nm-senate",
        "url": LEGISLATIVE + "/1?f=json",
        "name": "2026 State Legislative Districts - Upper",
    },
    {
        "layer": "nm-house",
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
    ua = "districtry source validator (+https://districtry.com/nm/)"
    try:
        require_robots_once(url, ua, headers={"User-Agent": ua},
                            label="nm-validate-sources")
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
                         "out of sync with the app (update nm/scripts/validate_sources.py)"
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
                     "the members elected on New Mexico's current map in 2026 left office at noon "
                     "on 3 January 2029: re-read which map the 2028 election used, rebuild "
                     "congress-districts.json from the TIGERweb layer that carries it, and "
                     "change the us-house entry in nm/scripts/build_legislative_boundaries.py "
                     "— nm/WATCH.md has the steps")
    elif today >= CONGRESS_WARN_FROM:
        findings.add(WARN, "us-house",
                     "the members elected on New Mexico's current map in 2026 leave office at noon "
                     "on 3 January 2029; congress-districts.json is right until then and must "
                     "be re-read that day — nm/WATCH.md has the steps")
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
                         "unchanged, but nm/scripts/build_legislative_boundaries.py would "
                         "refuse to rebuild it until its layer table names the layers that "
                         "carry the map in force" % (url, name, want))
        else:
            findings.add(OK, "us-house", "TIGERweb's layer %s is still %r" % (url, name))


# ---- check 6: the chambers' layers are still the plan in force -----------------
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
                         "unchanged, but nm/scripts/build_legislative_boundaries.py would "
                         "refuse to rebuild it: TIGERweb renumbers its layers when a "
                         "vintage rolls, so find the layer that carries the map in force "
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
              "`pip install -c nm/scripts/requirements.txt requests`", file=sys.stderr)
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
