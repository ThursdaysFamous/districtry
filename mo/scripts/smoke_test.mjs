// Headless boot + behaviour smoke test, run in CI on every pull request
// (.github/workflows/smoke-test.yml). Serves the real index.html and drives it
// in Chromium via Playwright — the check the README's "Validation" section
// describes and that OPTIMIZATION_PLAYBOOK item 5 asked to actually commit.
//
// It deliberately depends only on the app shell (Leaflet from its CDN) and the
// same-origin data/app/*.json files — never on the live district APIs, which
// are flaky/blocked in CI. The four same-origin anchors (County, U.S. House,
// Missouri Senate and Missouri House) are the deterministic ground truth,
// and every live service a check needs is stubbed.
//
// Run locally against a static server:
//     python3 -m http.server 8000 &
//     npm install playwright && BASE_URL=http://localhost:8000/mo/ node mo/scripts/smoke_test.mjs
// Configure the URL with BASE_URL (default http://localhost:8000/).

import { chromium } from "playwright";
import { readFileSync, existsSync } from "fs";
import { fileURLToPath } from "url";
import { dirname, join } from "path";
import { stubBasemap } from "../../scripts/basemap_stub.mjs";

// Vendored Leaflet fallback for sandboxed environments (e.g. Claude Code web),
// where the browser (Chromium) cannot reach cdnjs.cloudflare.com — it does not
// use the agent HTTPS proxy, so the request resets and the app never boots
// ("L is not defined"). scripts/vendor_leaflet.sh populates this dir via curl,
// which *can* reach the CDN through the proxy; when present we serve Leaflet
// same-origin below so the app boots. CI runs that script too. Absent,
// the browser loads Leaflet straight from the CDN exactly as before.
const VENDOR_DIR = join(dirname(fileURLToPath(import.meta.url)), "vendor", "leaflet");
const VENDORED_LEAFLET =
  existsSync(join(VENDOR_DIR, "leaflet.js")) && existsSync(join(VENDOR_DIR, "leaflet.css"))
    ? { js: readFileSync(join(VENDOR_DIR, "leaflet.js")), css: readFileSync(join(VENDOR_DIR, "leaflet.css")) }
    : null;
if (VENDORED_LEAFLET) console.log("  (serving Leaflet from scripts/vendor/leaflet, not the CDN)");
// MapLibre GL (the vector-basemap renderer) rides the same vendor dir: absent,
// the app's own raster fallback keeps the boot alive, so this one is optional
// where Leaflet's pair is required.
const VENDORED_MAPLIBRE = existsSync(join(VENDOR_DIR, "maplibre-gl.min.js"))
  ? { js: readFileSync(join(VENDOR_DIR, "maplibre-gl.min.js")) }
  : null;
if (VENDORED_MAPLIBRE) console.log("  (serving MapLibre GL from scripts/vendor/leaflet, not the CDN)");

// Every same-origin file this test reads resolves against the INSTANCE, not
// the process CWD — smoke-test.yml runs all four instances from the repo
// root, and a CWD-relative read silently resolves against whatever directory
// you happen to be in (the ENOENT the ca/ny imports hit at R3). Anchoring
// costs one line and cannot drift.
const INSTANCE_DIR = dirname(dirname(fileURLToPath(import.meta.url)));

const BASE = process.env.BASE_URL || "http://localhost:8000/";
// ==== GENERATED:BEGIN smoke-config ====
const POINT = "38.57910,-92.17290"; // Missouri State Capitol, 201 W. Capitol Avenue, Jefferson City, Cole County
const OFFLINE = ["county", "us-house", "mo-senate", "mo-house", "mo-judicial-circuit"];
const EXPECT_DISTRICT = { "county": "Cole County", "us-house": "3", "mo-senate": "6", "mo-house": "60", "mo-judicial-circuit": "19th Judicial Circuit" };
const NEGATIVE_POINT = "40.30000,-95.95000"; // Nemaha County, NEBRASKA, about 25 km from Missouri's outline and west of the Missouri River — outside Missouri and inside permalink_gate (maxLat 40.80, minLng -96.00), so the app answers a selection there and every shipped layer correctly returns nothing. Measured 2026-11-12: TIGERweb's state and county layers name Nebraska and Nemaha County (STATE 31) here (control: the State Capitol returns Missouri and Cole County). THIS POINT WAS IN FRANKLIN COUNTY, KANSAS (38.6156, -95.2678) UNTIL KANSAS'S GO-LIVE (batch 3 of the state-level launch), which made the old point a routing case. NEBRASKA'S OUTLINE HAS COVERED THIS ONE SINCE THE CHANGE THAT PUBLISHED NEBRASKA (batch 4, written 2026-11-12), which found it inside Nebraska's outline in fleet-outlines.json and no other, AND THE POINT STAYS: measured that day on a 0.05-degree grid, no ground in this app's gate lies more than 2 km from every outline in fleet-outlines.json, so there is nowhere left to move it to. It is still outside Missouri and outside every shipped boundary file, which is all the checks that boot on it or select it ask, and a selection the app makes itself never leaves; the click that had to stay here became a Nebraska routing case in the same change, and the click-stays-here check went with it, the way Kentucky's and Tennessee's points stayed put once every neighbour was served.
const APP_NAME = "districtry Missouri";
const EXPECT_LAYERS = 16;
// ==== GENERATED:END smoke-config ====
// Instance constants this file owns (the worksheet emits the block above).
const EXPORTS_NAME = "MissouriExplorer";
const PORTAL_HOST = "data.invalid"; // must stay a non-empty hostname: an empty string would abort every request
// Geocoder type-ahead fixture: RAW carries an embedded unit the app's cleaner
// must strip to CLEANED; the Photon STUB answers only CLEANED, so the check
// proves the strip-and-retry path with no live network. The address is the
// fleet's shared placeholder; only its position is this state's.
const GEOCODER_QUERY_RAW = "16 W Jones St Suite 200, Capital City";
const GEOCODER_UNIT_FRAGMENT = "Suite 200";
const GEOCODER_QUERY_CLEANED = "16 W Jones St, Capital City";
const GEOCODER_STUB_FEATURE = {
  type: "Feature",
  geometry: { type: "Point", coordinates: [-92.17290, 38.57910] },
  properties: {
    // the typed number: an answer without it shows the street instead of
    // a row (ENGINE geocoder-search runAddressSearch)
    housenumber: "16",
    street: "W Jones St",
    city: "Capital City",
    state: "Missouri",
    postcode: "00000"
  }
};
// Contract stubs (their consuming checks are reference-fork scenarios,
// dropped from this instance's body):
const GAP_PROBE = { county: "statewide", label: "Statewide", lat: 38.57910, lng: -92.17290 };
const MOVE_POINT = { lat: 0, lng: 0, district: "0" };
const STRAGGLER_FILE = "data/app/state-counties.json";
const STRAGGLER_POINT = "0,0";
// Layers expected to HIDE (not merely report no district) at NEGATIVE_POINT.
// Voting Precinct's coverage is inMissouri, so it hides in Nebraska; the
// anchors take the honest "no district here" branch instead.
const NEGATIVE_HIDDEN = ["voting-precinct"];
// Check 10's points: Christian's from its larger district's pole of
// inaccessibility, Henry's the one check 9 uses.
const CHRISTIAN_POINT = "36.95028,-93.04376";
const LAWRENCE_POINT = "36.99024,-93.67586";
const CASS_POINT = "38.7968,-94.45476";
// The pole of inaccessibility of Howard's Eastern District as the shipped
// file draws it (shapely polylabel, 2026-10-26), from the shapefile its
// Assessor sent.
const HOWARD_POINT = "39.10983,-92.59028";
// Salem, in Dent County, whose clerk's office listed the whole townships in each district.
const DENT_POINT = "37.60307,-91.48972";
// The pole of inaccessibility of St. Clair's Southern District as the
// shipped file draws it (shapely polylabel, 2026-10-28), from the township
// screenshot its clerk's office sent.
const ST_CLAIR_POINT = "37.94685,-93.68023";
// The pole of inaccessibility of Audrain's Eastern District as the shipped
// file draws it (shapely polylabel, 2026-10-28), from its clerk's precinct
// report.
const AUDRAIN_POINT = "39.20527,-91.73550";
// The pole of inaccessibility of New Madrid's Second District as the shipped
// file draws it (shapely polylabel, 2026-10-29), from the county's posted map
// of its 2020 blocks by district.
const NEW_MADRID_POINT = "36.48690,-89.63032";
// The pole of inaccessibility of Cape Girardeau's Second District as the
// shipped file draws it (shapely polylabel, 2026-10-30), the City of Cape
// Girardeau as the county's own city-limits layer draws it.
const CAPE_GIRARDEAU_POINT = "37.30892,-89.54767";
// The pole of inaccessibility of Douglas's District 1 as the shipped file
// draws it (shapely polylabel, 2026-10-30), from the township map its clerk
// sent.
const DOUGLAS_POINT = "36.98067,-92.75875";
// The pole of inaccessibility of Linn's District 2 as the shipped file draws
// it (shapely polylabel, 2026-10-30), from the township map its clerk sent.
const LINN_POINT = "39.93356,-93.25998";
// The pole of inaccessibility of Ste. Genevieve's Second District as the
// shipped file draws it (shapely polylabel, 2026-10-27), traced from the
// scan its clerk's office sent.
const STE_GENEVIEVE_POINT = "37.81431,-90.14644";
// The poles of inaccessibility of Bollinger's First District, traced in
// Lorance township from the plat-book page its clerk's office sent, and of
// Lewis's Northern and Livingston's Western Districts, whole townships from
// the maps their clerks' offices sent, as the shipped file draws them
// (shapely polylabel, 2026-11-18).
const BOLLINGER_POINT = "37.20400,-90.09584";
const LEWIS_POINT = "40.15735,-91.68940";
const LIVINGSTON_POINT = "39.69838,-93.67201";
// The pole of inaccessibility of Cedar's Northern District, Box, Cedar and
// Washington townships from the map the county sent, as the shipped file draws
// it (shapely polylabel, 2026-11-24); TIGERweb names Box township, Cedar
// County there (control: the State Capitol answers Jefferson township, Cole).
const CEDAR_POINT = "37.82582,-93.99197";
// The pole of inaccessibility of Grundy's First District inside Trenton
// township, the part its clerk lists as Trenton Wards 1 and 4, as the shipped
// file draws it (shapely polylabel, 2026-11-25); TIGERweb names Trenton
// township and the 2020 Trenton Ward 4 precinct there (control: the State
// Capitol answers Jefferson township, Cole).
const GRUNDY_POINT = "40.06156,-93.52863";
// The pole of inaccessibility of Pettis's Eastern District inside Sedalia
// township, the part the clerk's posted map colours East, as the shipped file
// draws it (shapely polylabel, 2026-12-01); TIGERweb names Sedalia township and
// the 2020 3rd Ward 3rd Precinct there (control: the State Capitol answers
// Jefferson township, Cole).
const PETTIS_POINT = "38.69634,-93.20143";
// The pole of inaccessibility of Johnson's Western District inside Warrensburg
// township, as the shipped file draws it (shapely polylabel, 2026-12-01), west
// of the city limits where the Elections Office's map shades it Western;
// TIGERweb names Warrensburg township and the 2020 Warrensburg Southwest
// precinct there (control: the State Capitol answers Jefferson township, Cole).
const JOHNSON_POINT = "38.72367,-93.76878";
// The pole of inaccessibility of Stoddard's Second District (Liberty and Elk
// townships), as the shipped file draws it (shapely polylabel, 2026-12-01);
// TIGERweb names Liberty township, county 207, there (control: the State
// Capitol answers Jefferson township, Cole).
const STODDARD_POINT = "36.71514,-89.99059";
// The pole of inaccessibility of Newton's Second District, as the shipped
// file draws it (shapely polylabel, 2026-12-01); TIGERweb names the 2020 West
// Neosho voting district, county 145, there, which the clerk's list puts in
// District #2 (control: the State Capitol answers JC-Ward 2 Precinct 1, Cole).
const NEWTON_POINT = "36.85547,-94.41457";
// The pole of inaccessibility of Dallas's Northern District, as the shipped
// file draws it (shapely polylabel, 2026-12-01); TIGERweb names the 2020 Grant
// voting district, county 059, there, which the county lists in the North
// (control: the State Capitol answers JC-Ward 2 Precinct 1, Cole).
const DALLAS_POINT = "37.77692,-93.05747";
// The pole of inaccessibility of Caldwell's Western District, as the shipped
// file draws it (shapely polylabel, 2026-12-01); TIGERweb names Mirabile
// township, county 025, there (control: the State Capitol answers Jefferson
// township, Cole).
const CALDWELL_POINT = "39.69817,-94.11754";
// The pole of inaccessibility of Lafayette's Southern District, as the shipped
// file draws it (shapely polylabel, 2026-12-01); TIGERweb names Washington
// township, county 107, there (same control).
const LAFAYETTE_POINT = "39.00798,-93.86542";
// The pole of inaccessibility of Pemiscot's First District, as the shipped
// file draws it (shapely polylabel, 2026-12-01); TIGERweb names the 2020
// Pascola voting district and Pascola township, county 155, there, which the
// clerk's list puts in District 1 (control: the State Capitol answers JC-Ward 2
// Precinct 1 and Jefferson township, Cole).
const PEMISCOT_POINT = "36.28215,-89.85711";
// The pole of inaccessibility of Callaway's Western District, as the shipped
// file draws it (shapely polylabel, 2026-12-01); TIGERweb names Summit
// township, county 027, there (control: the State Capitol answers Jefferson
// township, Cole).
const CALLAWAY_POINT = "38.66955,-92.13157";
// The pole of inaccessibility of Pike's Eastern District, as the shipped file
// draws it (shapely polylabel, 2026-12-02); TIGERweb names Prairieville
// township, county 163, there (control: the State Capitol answers Jefferson
// township, Cole).
const PIKE_POINT = "39.31273,-90.97509";
// The pole of inaccessibility of Washington's First District, as the shipped
// file draws it (shapely polylabel, 2026-12-02); TIGERweb names Richwoods
// township, county 221, there (same control).
const WASHINGTON_POINT = "38.08357,-90.83157";
// The pole of inaccessibility of Morgan's Western District inside Osage
// township, as the shipped file draws it (shapely polylabel, 2026-12-02), west
// of the red line on the scan; TIGERweb names Osage township, county 141, and
// the 2020 Laurie precinct there (control: the State Capitol answers Jefferson
// township and JC-Ward 2 Precinct 1, Cole).
const MORGAN_POINT = "38.22706,-92.7895";
// The pole of inaccessibility of Greene's First District, as the shipped file
// draws it (shapely polylabel, 2026-12-03); TIGERweb names Center No. 3
// township, county 077, there, and the county's own precinct layer answers
// 3rd Center, commission 1 (control: the State Capitol answers Jefferson
// township, Cole, and no record of the county's layer).
const GREENE_POINT = "37.2723,-93.45356";
// The pole of inaccessibility of the part of Osage's Washington township east
// of the straight line on its clerk's page, as the shipped file draws it
// (shapely polylabel, 2026-12-03), 66 pixels east of that line on the scan:
// the Eastern District. TIGERweb names Washington township, county 151, and
// the 2020 Freeburg precinct there (control: the State Capitol answers
// Jefferson township and JC-Ward 2 Precinct 1, Cole).
const OSAGE_POINT = "38.34328,-91.8481";
// The pole of inaccessibility of Moniteau's First District, as the shipped
// file draws it (shapely polylabel, 2026-12-04), green on its clerk's map;
// TIGERweb names Walker township, county 135, and the 2020 Walker West
// precinct there (control: the State Capitol answers Jefferson township and
// JC-Ward 2 Precinct 1, Cole).
const MONITEAU_POINT = "38.67847,-92.51717";
// The pole of inaccessibility of Adair's First District, as the shipped file
// draws it (shapely polylabel, 2026-12-07), in the part of precinct KV2 east
// of the map's line on its clerk's map; TIGERweb names Benton township,
// county 001, Kirksville city and the 2020 Southeast 2 precinct there
// (control: the State Capitol answers Jefferson township, Cole).
const ADAIR_POINT = "40.1816,-92.5678";
// Inside the Census's 2020 Marshall 4 precinct, the half of Marshall township
// Saline's clerk lists in the Northern District, 4.1 km from any edge.
const SALINE_POINT = "39.1534,-93.246";
// Perry's Second District, its pole of inaccessibility (shapely polylabel).
const PERRY_POINT = "37.67846,-89.69876";
// Iron's Western District and Scott's First District, each its pole of
// inaccessibility; both counties are drawn from SEMO GIS with no clerk's word.
const IRON_POINT = "37.66512,-91.07966";
const SCOTT_POINT = "36.98163,-89.65252";
const HENRY_POINT = "38.38256,-93.69450";
const BOOT_TIMEOUT = 45000; // Leaflet CDN + first paint on a cold CI runner
const QUERY_TIMEOUT = 25000;

// The app's rule for a shipped file: even-odd within a polygon, any part of a
// multipolygon. Used to read what the shipped files put at a point, so an
// expectation moves with a rebuild instead of being written down here.
function inRing(x, y, ring) {
  let inside = false;
  for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
    const [xi, yi] = ring[i], [xj, yj] = ring[j];
    if ((yi > y) !== (yj > y) && x < ((xj - xi) * (y - yi)) / (yj - yi) + xi) inside = !inside;
  }
  return inside;
}
function propsAt(fc, point) {
  const [lat, lng] = point.split(",").map(Number);
  return fc.features.filter((f) => {
    const g = f.geometry;
    const polys = g.type === "Polygon" ? [g.coordinates] : g.coordinates;
    return polys.some((rings) => rings.reduce((acc, ring) => acc !== inRing(lng, lat, ring), false));
  }).map((f) => f.properties);
}
function shipped(name) {
  return JSON.parse(readFileSync(join(INSTANCE_DIR, "data", "app", name), "utf8"));
}
// "2030-01-13" -> "January 13, 2030", the card's own date wording.
const MONTHS = ["January", "February", "March", "April", "May", "June", "July",
  "August", "September", "October", "November", "December"];
function longDate(iso) {
  const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(String(iso || ""));
  return m ? `${MONTHS[Number(m[2]) - 1]} ${Number(m[3])}, ${m[1]}` : null;
}
// A card writes a telephone with non-breaking hyphens (U+2011).
const plain = (s) => String(s || "").replace(/‑/g, "-");

const failures = [];
function check(name, ok, detail) {
  console.log(`  ${ok ? "PASS" : "FAIL"}  ${name}${detail ? "  — " + detail : ""}`);
  if (!ok) failures.push(name);
}

// Each check runs in its own context with service workers BLOCKED. The app's
// SW serves data/app/* cache-first and — critically — its requests are not
// interceptable by page.route, so an active SW would defeat the failure
// injection in check 3 (it did, flakily, on the first CI run). The SW is a
// delivery optimization, not what this behaviour test targets, so we take it
// out of the picture; the app's layer behaviour is identical without it.
async function booted(context, url, routeFn) {
  const page = await context.newPage();
  if (VENDORED_LEAFLET) {
    await page.route("**/cdnjs.cloudflare.com/**/leaflet.js", (r) =>
      r.fulfill({ status: 200, contentType: "application/javascript", body: VENDORED_LEAFLET.js }));
    await page.route("**/cdnjs.cloudflare.com/**/leaflet.css", (r) =>
      r.fulfill({ status: 200, contentType: "text/css", body: VENDORED_LEAFLET.css }));
  }
  if (VENDORED_MAPLIBRE) {
    await page.route("**/cdnjs.cloudflare.com/**/maplibre-gl.min.js", (r) =>
      r.fulfill({ status: 200, contentType: "application/javascript", body: VENDORED_MAPLIBRE.js }));
  }
  if (routeFn) await routeFn(page);
  await page.goto(url, { waitUntil: "domcontentloaded" });
  await page.waitForFunction((n) => !!window[n], EXPORTS_NAME, { timeout: BOOT_TIMEOUT });
  return page;
}

// Wait for a layer card to finish loading, then return its normalized text.
// Redesigned cards (docs/CARD_RENDER_API.md) render a .card-flush body and
// move the district identifier into the header pill (.card-id-pill), so
// completion accepts either card generation and the returned text prepends
// the pill — the "District N" assertions read the whole card, not just the
// body, exactly as a user does.
async function cardText(page, id) {
  await page
    .waitForFunction(
      (cid) => {
        const el = document.getElementById("card-" + cid);
        return el && !el.querySelector(".loading-row") &&
          (el.querySelector(".card-flush") ||
           el.classList.contains("state-compact") ||
           el.querySelector(".state-empty") ||
           el.classList.contains("state-empty") || el.classList.contains("state-error") || el.querySelector(".state-error"));
      },
      id,
      { timeout: QUERY_TIMEOUT }
    )
    .catch(() => {});
  return page.evaluate((cid) => {
    const el = document.getElementById("card-" + cid);
    if (!el) return { text: "(no card)", error: true, empty: false };
    const block = el.closest(".layer-block");
    const pill = block && block.querySelector(".card-id-pill:not([hidden])");
    // a compact (4b name-only) card renders its whole reader-visible content
    // into the block HEAD (.card-compact-value/-meta) and leaves the body
    // empty — read the head, or a compact layer's card reads as blank
    const compact = block
      ? Array.from(block.querySelectorAll(".card-compact-value, .card-compact-meta"))
          .map((n) => n.textContent).join(" ")
      : "";
    const text = (pill ? pill.textContent + " " : "") + (compact ? compact + " " : "") + el.innerText;
    return {
      text: text.replace(/\s+/g, " ").trim(),
      error: el.classList.contains("state-error") || !!el.querySelector(".state-error"),
      empty: el.classList.contains("state-empty") || !!el.querySelector(".state-empty"),
    };
  }, id);
}

const browser = stubBasemap(await chromium.launch());
try {
  // 1. App boots and registers every layer.
  {
    const context = await browser.newContext({ serviceWorkers: "block" });
    const page = await booted(context, BASE);
    check(`app boots (window.${EXPORTS_NAME} exported)`, true);
    const n = await page.evaluate(
      () => document.querySelectorAll('input[type=checkbox][id^="toggle-"]').length
    );
    check(`${EXPECT_LAYERS} layers registered`, n === EXPECT_LAYERS, `found ${n}`);

    // Regression guard for the office-pin address cleaner (a recurring break
    // point — secondary-unit fragments packed into the street segment made the
    // geocode return nothing, silently dropping the map pin). Pure function,
    // run in-browser against a fixed table — no network, deterministic.
    const poiCases = [
      ["118 NORTH CLARK STREET ROOM 230 PEORIA, IL 61602", "118 NORTH CLARK STREET PEORIA, IL 61602"], // embedded Room
      ["105 SOUTH 5TH STREET SUITE 104 OREGON, IL 61061", "105 SOUTH 5TH STREET OREGON, IL 61061"],       // embedded Suite
      ["88-11 Sutphin Blvd #106, Jamaica, NY 11435", "88-11 Sutphin Blvd, Jamaica, NY 11435"],            // embedded #, dashed house no.
      ["851 Grand Concourse, Room 118, Bronx, NY 10451", "851 Grand Concourse, Bronx, NY 10451"],         // comma-part Room (must still work)
      ["#10 PUBLIC SQUARE BELLEVILLE, IL 62220", "#10 PUBLIC SQUARE BELLEVILLE, IL 62220"],               // leading # is a primary number — keep it
      ["200 S Biscayne Blvd, Miami, FL 33131", "200 S Biscayne Blvd, Miami, FL 33131"],                   // FL state code — never strip
      ["507 VERMONT STREET QUINCY, IL 62301", "507 VERMONT STREET QUINCY, IL 62301"],                     // no unit — untouched
      // The three shapes the numeric-only rules missed, measured across the
      // whole shipped roster corpus (8 of 37 unit-bearing addresses).
      ["115 WEST COURT STREET ROOM J PARIS, IL 61944", "115 WEST COURT STREET PARIS, IL 61944"],          // letter-only unit
      ["719 SOUTH BATAVIA AVENUE BUILDING B GENEVA, IL 60134", "719 SOUTH BATAVIA AVENUE GENEVA, IL 60134"], // letter-only Building
      ["1 SUPERMAN SQUARE, ROOM 2A PO BOX 429 METROPOLIS, IL 62960", "1 SUPERMAN SQUARE METROPOLIS, IL 62960"], // unit + PO box
      ["2S101 Harter Rd. (P.O. Box 83), Kaneville IL 60144", "2S101 Harter Rd., Kaneville IL 60144"],     // parenthesized PO box
      ["69 W. Washington St. - 6th Floor", "69 W. Washington St."],                                       // dash left by the removed floor
      // …and the guards those rules must not trip: a box-only address keeps its
      // box (it geocodes to nothing and the card honestly drops its pin, rather
      // than pinning a city centroid), and hyphens inside names survive.
      ["P.O. Box 429, Metropolis IL 62960", "P.O. Box 429, Metropolis IL 62960"],                         // no street — leave it alone
      ["100 Main St, Winston-Salem, NC 27101", "100 Main St, Winston-Salem, NC 27101"]                    // hyphenated city — never trimmed
    ];
    const poiResults = await page.evaluate(
      ({ cases, n }) => cases.map(([input]) => window[n].cleanPoiAddress(input)),
      { cases: poiCases, n: EXPORTS_NAME }
    );
    const poiBad = poiCases
      .map(([input, want], i) => ({ input, want, got: poiResults[i] }))
      .filter((r) => r.got !== r.want);
    check("cleanPoiAddress strips embedded units, keeps primary #/state",
      poiBad.length === 0,
      poiBad.length ? JSON.stringify(poiBad[0]) : `${poiCases.length}/${poiCases.length} cases`);

    await context.close();
  }

  // 1a. The Data gaps panel: the honest inventory of what the app cannot answer,
  //     and the source-submission path. Asserted here because the panel is the
  //     one surface whose whole job is to be accurate about absence — a silently
  //     empty or unfiltered list is worse than no panel at all. Same-origin data,
  //     so this needs no network.
  {
    const context = await browser.newContext({ serviceWorkers: "block" });
    const page = await booted(context, BASE);
    const shipped = JSON.parse(readFileSync(join(INSTANCE_DIR, "data/app/coverage-gaps.json"), "utf8"));
    const expected = Object.keys(shipped).length;

    async function openGaps() {
      await page.evaluate(() => { const m = document.getElementById("gaps-modal"); if (m) m.hidden = true; });
      await page.click("#gaps-btn");
      await page.waitForFunction(() => {
        const b = document.getElementById("gaps-body");
        return b && !/Loading/.test(b.textContent) && b.textContent.trim().length > 0;
      }, null, { timeout: QUERY_TIMEOUT }).catch(() => {});
      // Every gap lives inside a <details class="gaps-group">, so a section is
      // read as {label, count-as-rendered, items-actually-inside}. Counting the
      // items INSIDE each group rather than walking siblings is what makes this
      // fork-generic: a sibling with three gaps renders three small groups and
      // the reference fork renders four large ones, and both satisfy the same assertions.
      return page.evaluate(() => {
        const b = document.getElementById("gaps-body");
        const groups = Array.from(b.querySelectorAll(".gaps-group")).map((g) => ({
          label: (g.querySelector(".gaps-section-text") || {}).textContent || "",
          shown: Number((g.querySelector(".gaps-section-count") || {}).textContent),
          items: g.querySelectorAll(".gap-item").length,
        }));
        return {
          items: b.querySelectorAll(".gap-item").length,
          lede: (b.querySelector(".gaps-lede") || {}).textContent || "",
          groups,
          details: b.querySelectorAll(".gap-item .gap-more").length,
          hrefs: Array.from(b.querySelectorAll(".gap-suggest")).map((a) => a.getAttribute("href")),
        };
      });
    }

    const cold = await openGaps();
    // A fork can genuinely ship zero recorded gaps (this instance, at launch) —
    // the honest render is zero groups, not a forced placeholder group, so the
    // "at least one group" expectation only applies when gaps are expected.
    const groupsOk = expected === 0 ? cold.groups.length === 0 : cold.groups.length >= 1;
    check("data gaps panel renders every recorded gap, grouped with honest counts",
      cold.items === expected && groupsOk &&
      cold.groups.every((g) => g.label && g.shown === g.items) &&
      cold.groups.reduce((n, g) => n + g.items, 0) === expected,
      `${cold.items}/${expected} items in ${cold.groups.length} group(s): ` +
      JSON.stringify(cold.groups));
    // The panel's whole point is that a reader can scan it. Detail belongs
    // behind a disclosure, one per gap — this is the assertion that would fail
    // if a research note ever grew back into the card body.
    check("every gap keeps its detail behind a disclosure",
      cold.details === expected, `${cold.details}/${expected} disclosures`);
    check("every gap offers a prefilled source submission",
      cold.hrefs.length === expected &&
      cold.hrefs.every((h) => /template=source-submission\.yml/.test(h) && /[?&]gap_id=/.test(h)),
      `${cold.hrefs.length} links`);

    // ==== TEMPLATE:BEGIN smoke-coverage-band ====
    // THIS INSTANCE PAINTS A MIDDLE BAND SINCE 2026-10-26 (Adam: "Shade the map
    // like IL is currently"). The coverage ring is the counties whose county
    // commission district lines are drawn and the band is the rest of the
    // state, where every statewide layer and the County card still answer. The
    // gaps lede must name the band, with the words COVERAGE_KEY.region gives it,
    // at a point in an undrawn county, and must claim no band beyond the state
    // line. Asserted in a browser because the sentence is assembled at runtime
    // from a point test against geometry the wash fetched.
    //
    // BOTH HALVES WAIT FOR THE WASH TO PAINT. A null coverage test falls
    // through to wording that claims neither, so a point selected before the
    // wash has loaded asserts against the app's "we cannot tell yet" state. In
    // an app that declares a region the `dst-glow` line is created ONLY in the
    // branch that also retains the region polygons, so it is the exact signal.
    async function washPainted(needRegion) {
      return page.waitForFunction((wantGlow) => {
        const pane = document.querySelector(".leaflet-pane.leaflet-scope-mask-pane");
        if (!pane || !pane.querySelector("path")) return false;
        return wantGlow ? !!pane.querySelector("path.dst-glow") : true;
      }, needRegion, { timeout: QUERY_TIMEOUT }).then(() => true, () => false);
    }
    // Columbia, Boone County: inside Missouri, and Boone's commission lines
    // are not drawn (it is not in mo-commission-counties.json, which
    // validate_index.py holds the coverage ring to). TIGERweb names Boone
    // County and Columbia township here (control: the State Capitol answers
    // Cole County), measured 2026-12-03. It was Springfield, Greene County,
    // until Greene's districts were drawn that day.
    const BAND_PROBE = { region: "Missouri", label: "Columbia, Boone County",
                         label_says: "County commission districts not drawn yet",
                         lat: 38.9517, lng: -92.3341 };
    const ready = await washPainted(true);
    check(`the wash painted its region band, so the band wording can be read (${BAND_PROBE.region})`,
      ready, ready ? "scope-mask pane carries dst-glow" :
      "no dst-glow in the scope-mask pane — the region band never painted, so the " +
      "two checks below would assert against the app's unknown-coverage wording");
    await page.evaluate(({ n, lat, lng }) => window[n].setSelectedPoint(lat, lng),
      { n: EXPORTS_NAME, lat: BAND_PROBE.lat, lng: BAND_PROBE.lng });
    const band = await openGaps();
    check(`gaps lede names the coverage band (${BAND_PROBE.label})`,
      band.lede.indexOf("inside " + BAND_PROBE.region + ", outside the area this app covers in full") !== -1 &&
      band.lede.indexOf(BAND_PROBE.label_says) !== -1 &&
      !/nothing there can be answered yet/.test(band.lede),
      JSON.stringify(band.lede));
    if (await washPainted(false)) {
      await page.evaluate(({ n, p }) => window[n].setSelectedPoint(p[0], p[1]),
        { n: EXPORTS_NAME, p: NEGATIVE_POINT.split(",").map(Number) });
      const beyond = await openGaps();
      check("gaps lede claims no coverage band outside the state",
        /nothing there can be answered yet/.test(beyond.lede) &&
        !/covers in full/.test(beyond.lede), JSON.stringify(beyond.lede));
    } else {
      check("gaps lede claims no coverage band outside the state", false,
        "the wash never painted, so the panel's coverage test could only answer unknown");
    }
    // ==== TEMPLATE:END smoke-coverage-band ====

    await context.close();
  }

  // 1a-ii. The two "about the data" doors, which are chrome nothing else
  //     asserts. The gaps button moved out of the footer into the masthead so a
  //     reader meets the caveat before the answers; the sources page took over
  //     the footer's credit row and expanded it to one row per layer. Both are
  //     load-bearing honesty surfaces: a matrix silently missing a layer reads
  //     as "that layer has no source", and a gaps button nobody scrolls to is a
  //     caveat nobody reads. Static markup, so no network.
  {
    const context = await browser.newContext({ serviceWorkers: "block" });
    const page = await booted(context, BASE);

    const chrome = await page.evaluate(() => ({
      gapsInMasthead: !!document.querySelector("header.masthead #gaps-btn"),
      sourcesLinks: Array.from(document.querySelectorAll('a[href$="sources.html"]')).length,
    }));
    check("gaps button sits in the masthead, not the footer",
      chrome.gapsInMasthead, `inMasthead=${chrome.gapsInMasthead}`);

    // sources.html sends readers back with #gaps; that must land ON the panel.
    // Through booted(), not a bare newPage: the panel's handler is attached by
    // the app script, so a page that never boots would fail this for the wrong
    // reason (and does, in the sandbox where the Leaflet CDN is unreachable).
    const deep = await booted(context, new URL("#gaps", BASE).href);
    await deep.waitForFunction(() => {
      const m = document.getElementById("gaps-modal");
      return m && !m.hidden;
    }, null, { timeout: QUERY_TIMEOUT }).catch(() => {});
    const opened = await deep.evaluate(() => {
      const m = document.getElementById("gaps-modal");
      return !!m && !m.hidden;
    });
    check("#gaps deep link opens the gaps panel", opened, `open=${opened}`);
    await deep.close();
    await context.close();
  }

  // 1a2. A SELECTION GOES TO THE APP THAT ANSWERS THERE, decided by state
  //     outlines (ENGINE metro-portal + the root fleet-outlines.json) rather
  //     than by rectangles. The sibling apps are stubbed so a wrong route
  //     cannot leave for the real site — unstubbed, a wrong route navigates to
  //     the real districtry.com, fails in the sandbox and leaves page.url() on
  //     the app, which reads exactly like correct behaviour.
  //
  //     MISSOURI HAS EIGHT NEIGHBOURS, AND THE FLEET SERVES SEVEN OF THEM. A
  //     click a little way inside each live neighbour must open that
  //     neighbour's app: Bloomfield, Iowa; Carbondale, Illinois; Paducah,
  //     Kentucky; Union City, Tennessee; Jonesboro, Arkansas; Miami,
  //     Oklahoma; and, since Kansas's go-live (batch 3 of the state-level
  //     launch), Franklin County, Kansas, which was this app's negative point
  //     until that change put it inside Kansas's outline. Measured against
  //     fleet-outlines.json on 2026-10-21, the first six each lie inside their
  //     own state's outline and no other, 17.3, 26.4, 46.3, 22.2, 34.0 and
  //     23.0 km from this app's outline; the Kansas point was measured inside
  //     Kansas's outline and no other on 2026-11-12. This instance answers its
  //     own side from the state outline the wash retained, with no fetch,
  //     and since go-live the fleet file carries that outline too, which is
  //     asked first, so a point both draw stays here. Chicago proves the file
  //     is still read for ground far from here.
  //
  //     AND SINCE NEBRASKA'S GO-LIVE (batch 4 of the state-level launch) THE
  //     FLEET SERVES ALL EIGHT. The negative point, in Nemaha County,
  //     Nebraska, about 25 km from this app's outline, was the click that had
  //     to stay HERE until that change made it a case; measured that day
  //     (2026-11-12) it lies inside Nebraska's outline in fleet-outlines.json
  //     and no other.
  //     The stays-here check (1a2-ii) went with it, because measured the
  //     same day on a 0.05-degree grid no ground in this app's gate lies
  //     more than 2 km from every outline in fleet-outlines.json; the
  //     negative point stays where it is, since every check that still
  //     uses it boots or selects it here and none clicks it.
  {
    const cases = [
      { name: "Chicago", lat: 41.8825, lng: -87.6285, want: "https://districtry.com/il/" },
      { name: "Bloomfield, Iowa", lat: 40.7517, lng: -92.4149, want: "https://districtry.com/ia/" },
      { name: "Carbondale, Illinois", lat: 37.7273, lng: -89.2168, want: "https://districtry.com/il/" },
      { name: "Paducah, Kentucky", lat: 37.0834, lng: -88.6000, want: "https://districtry.com/ky/" },
      { name: "Union City, Tennessee", lat: 36.4243, lng: -89.0570, want: "https://districtry.com/tn/" },
      { name: "Jonesboro, Arkansas", lat: 35.8423, lng: -90.7043, want: "https://districtry.com/ar/" },
      { name: "Miami, Oklahoma", lat: 36.8745, lng: -94.8775, want: "https://districtry.com/ok/" },
      { name: "Franklin County, Kansas", lat: 38.6156, lng: -95.2678, want: "https://districtry.com/ks/" },
      { name: "Nemaha County, Nebraska", lat: 40.3, lng: -95.95, want: "https://districtry.com/ne/" },
    ];
    for (const c of cases) {
      const context = await browser.newContext({ serviceWorkers: "block" });
      const page = await booted(context, BASE, async (p) => {
        await p.route("https://districtry.com/**", (route) =>
          route.fulfill({ status: 200, contentType: "text/html", body: "<!doctype html><title>sibling</title>" }));
      });
      await page.evaluate(({ c, n }) => {
        window[n].map.fire("click", { latlng: window.L.latLng(c.lat, c.lng) });
      }, { c, n: EXPORTS_NAME });
      const went = await page.waitForURL((u) => u.href.startsWith(c.want + "#point="), { timeout: QUERY_TIMEOUT })
        .then(() => page.url(), () => null);
      check(`a click on ${c.name} from Missouri opens ${c.want} with the point`, !!went, went || page.url());
      await context.close();
    }
  }

  // 1b. The search box retries a zero-result query with the unit fragment
  //     stripped. Stubbed geocoder, so this is deterministic and needs no
  //     external network: the stub answers ONLY the cleaned form, which is what
  //     the real geocoder does for these queries. Guards two properties at once
  //     — the retry happens, and it does NOT fire when there is nothing to
  //     clean (the raw query must always get first crack, so a search that
  //     works today can never regress into a second round-trip).
  {
    const context = await browser.newContext({ serviceWorkers: "block" });
    const seen = [];
    const page = await booted(context, BASE, async (p) => {
      await p.route("**/photon.komoot.io/**", (route) => {
        const u = new URL(route.request().url());
        // the home-metro search carries bbox; the sibling-metro fallback is the
        // same host WITHOUT it — never conflate the two when counting requests
        seen.push({ q: u.searchParams.get("q"), bounded: u.searchParams.has("bbox") });
        const hit = u.searchParams.get("q") === GEOCODER_QUERY_CLEANED;
        route.fulfill({
          status: 200, contentType: "application/json",
          body: JSON.stringify({
            type: "FeatureCollection",
            features: hit ? [GEOCODER_STUB_FEATURE] : [],
          }),
        });
      });
    });

    // One page task, not fill()+press(): those are two Playwright actions with
    // real wall-clock between them, and when a loaded runner stretched that gap
    // past the input handler's 400ms debounce, the type-ahead fired its own
    // search ahead of Enter's — two bounded calls for one query, which the
    // exact counts below read as a retry (bounded=2 total=3 on main runs
    // 33029973722 and 33040783537). Dispatching input and submit in one
    // synchronous task still runs both app handlers — input arms the debounce,
    // submit cancels it and searches — but leaves the timer no gap to fire in.
    async function search(q) {
      await page.evaluate((query) => {
        const input = document.getElementById("geocode-input");
        input.value = query;
        input.dispatchEvent(new Event("input", { bubbles: true }));
        document.getElementById("geocode-form").requestSubmit();
      }, q);
    }

    await search(GEOCODER_QUERY_RAW);
    await page
      .waitForFunction(() => document.querySelectorAll("#geocode-results li").length > 0 ||
        /^Selected:/.test((document.getElementById("geo-status") || {}).textContent || ""),
        null, { timeout: QUERY_TIMEOUT })
      .catch(() => {});
    const rows = await page.$$eval("#geocode-results li", (ls) => ls.length);
    // one answer that is the house is selected at once (selectClearMatch),
    // which empties the list
    const selected = await page.$eval("#geo-status", (el) => /^Selected:/.test(el.textContent || ""));
    const bounded = seen.filter((c) => c.bounded);
    check("search box retries a unit-fragment miss with the cleaned address",
      bounded.length === 2 && bounded[0].q.includes(GEOCODER_UNIT_FRAGMENT) && bounded[1].q === GEOCODER_QUERY_CLEANED && (rows > 0 || selected),
      `calls=${JSON.stringify(bounded.map((c) => c.q))} rows=${rows} selected=${selected}`);

    seen.length = 0;
    await search("nowhere at all xyzzy");
    await page.waitForTimeout(2000);
    check("a query with nothing to clean is not retried",
      seen.filter((c) => c.bounded).length === 1,
      `bounded=${seen.filter((c) => c.bounded).length} total=${seen.length}`);

    await context.close();
  }

  // 2. The four same-origin anchors classify a known point against known
  //    ground truth, fetched from data/app/*.json. Two expected-value shapes:
  //    a NUMERIC expectation asserts the card's own "District N" token exactly
  //    (never a stray digit elsewhere in the card); a NAME expectation (the
  //    County anchor, whose card prints an identity rather than a number)
  //    asserts the card names that identity verbatim.
  {
    const context = await browser.newContext({ serviceWorkers: "block" });
    const page = await booted(context, `${BASE}#point=${POINT}&layers=${OFFLINE.join(",")}`);
    for (const id of OFFLINE) {
      const info = await cardText(page, id);
      const want = EXPECT_DISTRICT[id];
      const m = /District\s+(\S+)/i.exec(info.text);
      const got = m ? m[1] : null;
      const ok = /[^0-9]/.test(want) ? info.text.includes(want) : got === want;
      check(
        `${id} classifies point (District ${want})`,
        !info.error && ok,
        info.text.slice(0, 70)
      );
    }
    // 2a. EACH CHAMBER'S OWN PAGES NAME THE MEMBER, and the card carries what
    //     the state prints: the name, the party, the Capitol office and the
    //     member's e-mail address, which must open as a mailto link. The
    //     values expected are read from the shipped roster for each chamber's
    //     anchor district, so a weekly refresh that changes them changes what
    //     is expected. The office sits behind a closed disclosure, which
    //     innerText leaves out, so the office is read from textContent.
    for (const [id, file] of [["mo-senate", "mo-senate-members.json"], ["mo-house", "mo-house-members.json"]]) {
      const rec = shipped(file)[EXPECT_DISTRICT[id]] || {};
      const info = await cardText(page, id);
      const got = await page.evaluate((cid) => {
        const el = document.getElementById("card-" + cid);
        return {
          all: el ? el.textContent.replace(/\s+/g, " ") : "",
          mailto: el ? Array.from(el.querySelectorAll("a[href^='mailto:']")).map((a) => a.getAttribute("href")) : [],
        };
      }, id);
      const street = (rec.capitolOffice || [])[0] || null;
      const mailOk = !!rec.email && got.mailto.some((h) =>
        decodeURIComponent(h.slice(7)).toLowerCase() === String(rec.email).toLowerCase());
      check(`${id} card names the member, the party, the Capitol office and the e-mail address the state prints`,
        !info.error && !!rec.name && info.text.includes(rec.name) &&
          !!rec.party && info.text.toLowerCase().includes(String(rec.party).toLowerCase()) &&
          !!street && got.all.includes(street) && mailOk,
        `name=${rec.name} street=${street} mailto=${JSON.stringify(got.mailto)} ${info.text.slice(0, 80)}`);
    }
    await context.close();
  }

  // 2a2. A SEAT THE CHAMBER LISTS AS VACANT SAYS SO, in the chamber's words,
  //     and names nobody. Senate District 10 read vacant on 2026-10-21; the
  //     point is the shipped district's pole of inaccessibility (shapely
  //     polylabel), about 27.6 km from its nearest edge. Where a later refresh
  //     seats a senator there, the check asserts that senator is named
  //     instead, so a filled seat passes and a wrong name still fails.
  {
    const SD10 = "39.24005,-91.17335";
    const rec = shipped("mo-senate-members.json")["10"] || {};
    const context = await browser.newContext({ serviceWorkers: "block" });
    const page = await booted(context, `${BASE}#point=${SD10}&layers=mo-senate`);
    const info = await cardText(page, "mo-senate");
    const text = info.text || "";
    const others = Object.entries(shipped("mo-senate-members.json"))
      .filter(([d, r]) => d !== "10" && r.name && text.includes(r.name)).map(([, r]) => r.name);
    const ok = rec.vacant
      ? /\bVacant\b/.test(text) && !!rec.vacantWhy && text.includes(rec.vacantWhy)
      : !!rec.name && text.includes(rec.name);
    check(rec.vacant
        ? "mo-senate says District 10 is vacant, in the chamber's own words, and names nobody"
        : "mo-senate names District 10's senator now that the chamber lists one",
      !info.error && /District 10\b/.test(text) && ok && others.length === 0,
      `vacant=${!!rec.vacant} others=${others.slice(0, 2)} ${text.slice(0, 140)}`);
    await context.close();
  }

  // 2b. The negative ground-truth point (from the worksheet: a point outside
  //     every anchor layer). Anchors that declare a location-relevance test
  //     (mod.coverage — see NEGATIVE_HIDDEN above) HIDE there: the toggle
  //     block is suppressed, the query is skipped, and the layers= permalink
  //     is left intact (hide-only — state.layersOn is never mutated). Anchors
  //     without a coverage test keep the honest empty state — "no district
  //     here" as a statement of fact, not an error and not a wrong district.
  {
    const context = await browser.newContext({ serviceWorkers: "block" });
    // A fork's coverage fallback leg may consult a second dataset
    // (Socrata) after an ERSB miss. On a black-holed network (the sandboxed
    // dev env) that rejection is slow — through the loader's route retries —
    // which stalls the hide verdict past this check's wait. Abort it so the
    // fallback's own catch ("stand on the first tiling's verdict") runs
    // deterministically fast in every environment; the verdict here is
    // identical either way — the negative point is outside both tilings.
    const page = await booted(context, `${BASE}#point=${NEGATIVE_POINT}&layers=${OFFLINE.join(",")}`, async (p) => {
      await p.route(`**${PORTAL_HOST}**`, (r) => r.abort());
    });
    for (const id of OFFLINE) {
      if (NEGATIVE_HIDDEN.includes(id)) {
        const hidden = await page
          .waitForFunction((cid) => {
            const box = document.getElementById("toggle-" + cid);
            const block = box && box.closest(".layer-block");
            return block && block.hidden === true;
          }, id, { timeout: QUERY_TIMEOUT })
          .then(() => true, () => false);
        const hashKeepsLayer = await page.evaluate(
          ({ cid, n }) => window[n].permalinkState().layers.includes(cid), { cid: id, n: EXPORTS_NAME });
        // assert the invariant directly, not just its hash reflection: hide
        // must never mutate state.layersOn (that's what keeps permalinks and
        // reappear-on-return working)
        const stillOn = await page.evaluate(
          ({ cid, n }) => window[n].state.layersOn[cid] === true, { cid: id, n: EXPORTS_NAME });
        check(
          `${id} hides at the negative point (out of coverage, permalink intact)`,
          hidden && hashKeepsLayer && stillOn,
          `hidden=${hidden} permalink=${hashKeepsLayer} layersOn=${stillOn}`
        );
      } else {
        const info = await cardText(page, id);
        check(
          `${id} reports no district at the negative point`,
          info.empty && !info.error,
          info.text.slice(0, 70)
        );
      }
    }
    await context.close();
  }


  // 2e. Share control: the point chip carries ONE "Share" button whose popover
  //     serves the live campaign-tagged permalink, the embed snippet (tagged
  //     with its own source and pointed at the canonical deployment), and the
  //     coordinates — replacing the old Copy link / Embed pill pair. Headless
  //     desktop Chromium has no navigator.share, so this always exercises the
  //     popover path; Escape must close it.
  {
    const context = await browser.newContext({ serviceWorkers: "block" });
    const page = await booted(context, `${BASE}#point=${POINT}&layers=county`);
    await page.waitForFunction(() => !!document.querySelector("#point-chip .share-btn"), null, { timeout: QUERY_TIMEOUT });
    const res = await page.evaluate(() => {
      const btn = document.querySelector("#point-chip .share-btn");
      btn.click();
      const pop = document.querySelector("#point-chip .share-popover");
      if (!pop) return { opened: false };
      const url = pop.querySelector(".share-popover-url").value;
      const embed = pop.querySelector(".share-popover-embed").value;
      const coords = pop.querySelector(".share-popover-coords").textContent;
      // the values are built at open time, AFTER the click's syncUrlHash —
      // so location.hash here is exactly the hash both strings must carry
      // one layer is on, so it is the layer the link-preview page names
      // (scripts/build_share_pages.py) and the link goes through s/<code>/
      const sharedCode = (location.hash.match(/[#&]l=([^&,]+)/) || [])[1];
      const wantUrl = location.origin + location.pathname +
        (sharedCode ? "s/" + sharedCode + "/" : "") + "?ref=share" + location.hash;
      document.dispatchEvent(new KeyboardEvent("keydown", { key: "Escape", bubbles: true }));
      return {
        opened: true,
        urlOk: url === wantUrl,
        linkTagged: url.indexOf("?ref=share#") !== -1,
        embedTagged: embed.indexOf("?ref=embed#") !== -1,
        embedShape: embed.indexOf('<iframe src="') === 0 && embed.indexOf(location.hash) !== -1,
        embedCanonical: embed.indexOf(location.origin) === -1 || location.hostname !== "localhost",
        coordsOk: /^-?\d+\.\d{5}, -?\d+\.\d{5}$/.test(coords),
        closedOnEscape: !document.querySelector("#point-chip .share-popover"),
      };
    });
    check(
      "share popover serves tagged permalink + embed + coordinates",
      res.opened && res.urlOk && res.linkTagged && res.embedTagged &&
        res.embedShape && res.embedCanonical && res.coordsOk && res.closedOnEscape,
      JSON.stringify(res)
    );
    await context.close();
  }


  // 5. Base-map tile failure surfaces an honest, dismissible banner (R6 / item
  //    16), instead of a silently gray map. Fail the CARTO tile CDN and assert
  //    the banner appears, then that dismissing it hides it.
  {
    const context = await browser.newContext({ serviceWorkers: "block" });
    const page = await booted(context, BASE, (p) =>
      // regex, not a glob: the tile host is `a.basemaps.cartocdn.com` (a dot,
      // not a slash, before `basemaps`), which a `**/basemaps…` glob misses.
      p.route(/basemaps\.cartocdn\.com/, (r) => r.fulfill({ status: 503, body: "down" }))
    );
    await page
      .waitForFunction(() => {
        const el = document.getElementById("tile-banner");
        return el && !el.hidden;
      }, null, { timeout: QUERY_TIMEOUT })
      .catch(() => {});
    const shown = await page.evaluate(() => {
      const el = document.getElementById("tile-banner");
      return !!el && !el.hidden;
    });
    let hiddenAfterDismiss = null;
    if (shown) {
      await page.click("#tile-banner-dismiss");
      hiddenAfterDismiss = await page.evaluate(() => {
        const el = document.getElementById("tile-banner");
        return !!el && el.hidden;
      });
    }
    check("tile failure shows dismissible banner", shown && hiddenAfterDismiss === true, `shown=${shown} hiddenAfterDismiss=${hiddenAfterDismiss}`);
    await context.close();
  }

  // 6. The USGS structures loader PAGES, and the second page reaches the card.
  //    fire-station is 2,578 points in Missouri's envelope (measured
  //    2026-10-21), already past the 2,000-record cap the service reports as
  //    HTTP 200 + exceededTransferLimit rather than an error, so a single
  //    request would drop real stations and the nearest-3 card would look
  //    correct at every point. The source manifest's count row cannot see
  //    that, because returnCountOnly is not subject to maxRecordCount and
  //    answers the true count whatever the client does. This is the check that
  //    can.
  //
  //    The service is stubbed rather than called, so the assertion is about
  //    THIS APP'S control flow and cannot fail on somebody else's outage. Page
  //    one is far away and flagged as truncated; page two carries one station
  //    at the selected point. A single-request loader would request once, never
  //    see that station, and name a page-one station instead — so this fails
  //    for the right reason rather than merely counting requests.
  {
    const context = await browser.newContext({ serviceWorkers: "block" });
    const offsets = [];
    const fieldsAsked = [];
    const far = (i) => ({
      attributes: { NAME: `FAR STATION ${i}`, ADDRESS: "1 Far Rd", CITY: "Kirksville", STATE: "MO", ZIPCODE: "63501" },
      geometry: { x: -83.0458, y: 42.3314 },
    });
    const [lat, lng] = POINT.split(",").map(Number);
    const page = await booted(context, BASE, (p) =>
      p.route(/MapServer\/51\/query/, (route) => {
        const params = new URL(route.request().url()).searchParams;
        const offset = Number(params.get("resultOffset"));
        offsets.push(offset);
        fieldsAsked.push(params.get("outFields") || "");
        // ESRI JSON, not GeoJSON — the shape the app asks for. Every ArcGIS
        // loader moved to f=json on 2026-09-05 because the GeoJSON export
        // unnests interior rings (engine/index.html/arcgis-loader.txt).
        const body = offset === 0
          ? { exceededTransferLimit: true, features: [far(1), far(2), far(3)] }
          : { features: [{
                attributes: { NAME: "PAGE TWO STATION", ADDRESS: "2 Second Page Way",
                              CITY: "Jefferson City", STATE: "MO", ZIPCODE: "65101" },
                geometry: { x: lng, y: lat },
              }] };
        route.fulfill({ status: 200, contentType: "application/json", body: JSON.stringify(body) });
      })
    );
    await page.evaluate(({ pt, n }) => {
      const [la, ln] = pt.split(",").map(Number);
      window[n].setSelectedPoint(la, ln);
      const box = document.getElementById("toggle-fire-station");
      if (box && !box.checked) box.click();
    }, { pt: POINT, n: EXPORTS_NAME }).catch(() => {});
    let card = { text: "(card never resolved)" };
    try {
      card = await cardText(page, "fire-station");
    } catch (e) { /* keep the placeholder; the assertions below report it */ }
    const text = card.text || "";
    check("USGS structures loader pages past the record cap",
      offsets.length > 1, `requests at offsets [${offsets.join(", ")}]`);
    check("the second page's station reaches the card",
      /PAGE TWO STATION/.test(text), text.slice(0, 140));
    // TWO assertions, because either alone passes while the other half is
    // broken: this stub returns STATE whatever outFields asks for, so a check
    // of the rendered line alone stays green with STATE deleted from the
    // app's request, and a check of the request alone passes with a card that
    // never renders what it fetched.
    check("the app ASKS the service for STATE",
      fieldsAsked.every((f) => /\bSTATE\b/.test(f)),
      `outFields=${fieldsAsked[0] || "(none seen)"}`);
    check("a structure line RENDERS its state",
      /Jefferson City, MO/.test(text), text.slice(0, 140));
    await context.close();
  }

  // 7. THE LIVE TIGERWEB FABRIC CARDS, STUBBED — and stubbed on purpose rather
  //    than anchored. The worksheet's OFFLINE anchors are same-origin only,
  //    which is this test's own stated contract, and these layers fetch the
  //    Census live: asserting a card against somebody else's server makes the
  //    test fail on their outage and on any network that intercepts TLS.
  //
  //    SINCE 2026-10-26 THESE LAYERS ARE ANSWERED FROM SAME-ORIGIN TILE
  //    ARCHIVES (scripts/mirror_tiger_tiles.py), and the stubs stay anyway:
  //    several cases below exist in no archive (an affix no table carries),
  //    so each case refuses its layer's archive and the stub decides the
  //    card, through the archive-failure path il's smoke check 2d also holds.
  //
  //    WHAT IS WORTH TESTING IS THIS INSTANCE'S OWN CODE, and none of it is
  //    exercised by a live fetch that happens to work. Each claim below is
  //    wrong in a way a reader would see:
  //
  //    (a) The municipality card states the style the Census records — a
  //        CITY, a TOWN or a VILLAGE, Missouri's three — and an affix the card
  //        does not know produces NO type row rather than an improvised one.
  //    (b) A place the Census records as inactive (FUNCSTAT I, 11 of
  //        Missouri's 947, measured 2026-10-21) drops the type row, says what
  //        the Census records, and offers no mayor and council.
  //    (c) The City of St. Louis belongs to no county, so its card must not
  //        say "alongside the county", and it says the County card names its
  //        officials.
  //    (d) The township card says what each of the five functional statuses
  //        Missouri's 1,394 county subdivisions carry means, names the county
  //        from the app's own county file, and prints no Government row for a
  //        status it does not know.
  //    (e) The two school tilings partition the state, so each answers under
  //        its own label, and an elementary miss points at the unified card
  //        rather than saying no district is here.
  {
    function esriPolygon(props, ring) {
      return {
        attributes: props,
        geometry: { rings: [ring || [[-93.0, 38.0], [-91.5, 38.0], [-91.5, 39.0], [-93.0, 39.0], [-93.0, 38.0]]] }
      };
    }
    function esriBody(props, ring) {
      return JSON.stringify({
        geometryType: "esriGeometryPolygon",
        spatialReference: { wkid: 4326 },
        fields: Object.keys(props || {}).map((n) => ({ name: n, type: "esriFieldTypeString", alias: n })),
        features: props ? [esriPolygon(props, ring)] : []
      });
    }
    const PLACES = "Places_CouSub_ConCity_SubMCD/MapServer/4";
    const COUSUB = "Places_CouSub_ConCity_SubMCD/MapServer/1";
    const cases = [
      {
        name: "a city names itself a city, alongside the county, and names its mayor and council",
        layer: "municipality", service: PLACES,
        props: { GEOID: "2937000", NAME: "Jefferson City city", BASENAME: "Jefferson City", STATE: "29", LSADC: "25", FUNCSTAT: "A" },
        want: [/Jefferson City city/, /Incorporated city — a general-purpose local government over this point, alongside the county/,
          /Mayor/, /Councilmember, Ward 1/, /elected by Ward 1/, /How the seats are elected/],
        reject: [/Status/, /Incorporated town/, /Incorporated village/, /County card names/, /Not named here/]
      },
      {
        name: "a town names itself a town, not a city",
        layer: "municipality", service: PLACES,
        props: { GEOID: "2902044", NAME: "Arrow Rock town", BASENAME: "Arrow Rock", STATE: "29", LSADC: "43", FUNCSTAT: "A" },
        want: [/Arrow Rock town/, /Incorporated town/, /Not named here/,
          /Missouri's 27\s+cities of 25,000 people or more/],
        reject: [/Incorporated city/, /Incorporated village/]
      },
      {
        name: "a village names itself a village",
        layer: "municipality", service: PLACES,
        props: { GEOID: "2981016", NAME: "Wooldridge village", BASENAME: "Wooldridge", STATE: "29", LSADC: "47", FUNCSTAT: "A" },
        want: [/Wooldridge village/, /Incorporated village/],
        reject: [/Incorporated city/, /Incorporated town/]
      },
      {
        name: "an affix the card does not carry prints NO type row",
        layer: "municipality", service: PLACES,
        props: { GEOID: "2999999", NAME: "Nowhere borough", BASENAME: "Nowhere", STATE: "29", LSADC: "21", FUNCSTAT: "A" },
        want: [/Nowhere borough/],
        reject: [/Incorporated city/, /Incorporated town/, /Incorporated village/]
      },
      {
        name: "an inactive place drops its type row, says what the Census records, and offers no mayor",
        layer: "municipality", service: PLACES,
        props: { GEOID: "2940142", NAME: "Lakeside city", BASENAME: "Lakeside", STATE: "29", LSADC: "25", FUNCSTAT: "I" },
        want: [/Lakeside city/, /records this place's government as inactive/, /The county is the general-purpose local government here/],
        reject: [/Incorporated city/, /Not named here/, /Your mayor and council/]
      },
      {
        name: "the City of St. Louis says it belongs to no county, never alongside one, and that the County card names its officials",
        layer: "municipality", service: PLACES,
        props: { GEOID: "2965000", NAME: "St. Louis city", BASENAME: "St. Louis", STATE: "29", LSADC: "25", FUNCSTAT: "A" },
        want: [/St\. Louis city/, /Independent city — the City of St\. Louis belongs to no county/,
          /The city's other elected officials/, /The County card names them/, /Alderperson, Ward 1/,
          /President of the Board/],
        reject: [/alongside the county/, /Not named here/, /Status/]
      },
      {
        name: "a township in a county organized into townships is an active government of its own",
        layer: "county-subdivision", also: "county", service: COUSUB,
        props: { GEOID: "2901112736", NAME: "Central township", BASENAME: "Central", STATE: "29", COUNTY: "011", LSADC: "44", FUNCSTAT: "A" },
        want: [/Central township/, /Barton County/, /An active government of its own/, /This app does not name them yet/],
        reject: [/inactive/, /no government of its own/]
      },
      {
        name: "a partly consolidated township says so",
        layer: "county-subdivision", also: "county", service: COUSUB,
        props: { GEOID: "2901113897", NAME: "City township", BASENAME: "City", STATE: "29", COUNTY: "011", LSADC: "44", FUNCSTAT: "B" },
        want: [/City township/, /Barton County/, /partly consolidated with another government/],
        reject: [/An active government of its own/]
      },
      {
        name: "an inactive township says no government is operating",
        layer: "county-subdivision", also: "county", service: COUSUB,
        props: { GEOID: "2905712196", NAME: "Cedar township", BASENAME: "Cedar", STATE: "29", COUNTY: "057", LSADC: "44", FUNCSTAT: "I" },
        want: [/Cedar township/, /Dade County/, /None operating/, /records this township's government as inactive/],
        reject: [/An active government of its own/]
      },
      {
        name: "a township with no government says the county governs there",
        layer: "county-subdivision", also: "county", service: COUSUB,
        props: { GEOID: "2900104546", NAME: "Benton township", BASENAME: "Benton", STATE: "29", COUNTY: "001", LSADC: "44", FUNCSTAT: "N" },
        want: [/Benton township/, /Adair County/, /a legal area with no government of its own/, /the county governs here/],
        reject: [/An active government of its own/, /inactive/]
      },
      {
        name: "the City of St. Louis is not divided into townships",
        layer: "county-subdivision", also: "county", service: COUSUB,
        props: { GEOID: "2951065000", NAME: "St. Louis city", BASENAME: "St. Louis", STATE: "29", COUNTY: "510", LSADC: "25", FUNCSTAT: "F" },
        want: [/St\. Louis city/, /belongs to no county and is not divided into townships/],
        reject: [/no government of its own/, /An active government of its own/]
      },
      {
        name: "a township status the card does not carry prints NO Government row",
        layer: "county-subdivision", also: "county", service: COUSUB,
        props: { GEOID: "2900104546", NAME: "Benton township", BASENAME: "Benton", STATE: "29", COUNTY: "001", LSADC: "44", FUNCSTAT: "S" },
        want: [/Benton township/, /Adair County/],
        reject: [/Government/]
      },
      {
        name: "the unified school district card names the district",
        layer: "school-district-unified", service: "School/MapServer/0",
        props: { GEOID: "2916190", NAME: "Jefferson City Public Schools", STATE: "29" },
        want: [/Jefferson City Public Schools/],
        reject: [/elementary school districts rather than a unified one/]
      },
      {
        name: "the elementary school district card names the district",
        layer: "school-district-elementary", service: "School/MapServer/2",
        props: { GEOID: "2912720", NAME: "Gasconade C-4 School District", STATE: "29" },
        want: [/Gasconade C-4 School District/],
        reject: [/unified school district rather than an elementary one/]
      },
      {
        // The point query answers nothing and the whole set holds only a
        // district far from the point, which is what the real service does at
        // a point in a unified district: the card must point at the unified
        // card rather than say no school district is here.
        name: "an elementary miss points at the unified card",
        layer: "school-district-elementary", service: "School/MapServer/2",
        props: { GEOID: "2912720", NAME: "Gasconade C-4 School District", STATE: "29" },
        far: [[-91.9, 36.6], [-91.7, 36.6], [-91.7, 36.8], [-91.9, 36.8], [-91.9, 36.6]],
        want: [/in a unified school district rather than an elementary one/, /School District \(Unified\) card names it/],
        reject: [/Gasconade C-4 School District/]
      }
    ];

    for (const c of cases) {
      const context = await browser.newContext({ serviceWorkers: "block" });
      const layers = c.also ? `${c.also},${c.layer}` : c.layer;
      const page = await booted(context, `${BASE}#point=${POINT}&layers=${layers}`, async (p) => {
        await p.route(`**/data/app/tiles/${c.layer}.pmtiles`, (r) => r.abort());
        await p.route(`**/${c.service}/query**`, (r) => {
          const point = /esriGeometryPoint/.test(r.request().url());
          const body = c.far
            ? (point ? esriBody(null) : esriBody(c.props, c.far))
            : esriBody(c.props);
          r.fulfill({ status: 200, contentType: "application/json", body });
        });
      });
      const info = await cardText(page, c.layer);
      const text = info.text || "";
      const missing = c.want.filter((re) => !re.test(text));
      const present = c.reject.filter((re) => re.test(text));
      check(c.name, !info.error && missing.length === 0 && present.length === 0,
        missing.length || present.length
          ? `missing=${missing} unwanted=${present} text=${text.slice(0, 160)}`
          : text.slice(0, 90));
      await context.close();
    }
  }

  // 8. THE ZIP LAYER IS IN-STATE ONLY, AND THIS IS THE CHECK THAT PROVES IT.
  //    A ZCTA carries no STATE field, so this is the one layer here whose
  //    point query cannot be filtered server-side — and over a land border it
  //    does not answer with nothing, it answers with a real neighbouring ZIP.
  //    Measured against the live service 2026-10-21: Quincy, Illinois gives
  //    62301 and Fort Scott, Kansas 66701.
  //
  //    THE OUT-OF-STATE HALF IS THE ONE THAT DISCRIMINATES. The stub answers
  //    68305 (Auburn, Nebraska) whatever point is asked, so a regression that
  //    drops `coverage` shows the block AND renders a Nebraska ZIP here, which
  //    is the harm a reader would see. The in-state half is equally
  //    load-bearing: coverage fails OPEN, so a test that only asserted hiding
  //    would also pass on a layer that had stopped working altogether.
  //
  //    The negative point is the worksheet's own, in Nebraska and outside the
  //    state outline, which is what the coverage test reads. It was in Kansas
  //    until Kansas's go-live moved it, and this check moved with it; the stub
  //    ring was widened north to 40.5 then so it still holds both points.
  {
    const ZCTA = "PUMA_TAD_TAZ_UGA_ZCTA/MapServer/11";
    function zctaBody(zip) {
      return JSON.stringify({
        geometryType: "esriGeometryPolygon",
        spatialReference: { wkid: 4326 },
        fields: [{ name: "ZCTA5", type: "esriFieldTypeString", alias: "ZCTA5" }],
        features: [{
          attributes: { ZCTA5: zip },
          // a ring around BOTH probe points, so geometry never decides this
          geometry: { rings: [[[-96.5, 38], [-91, 38], [-91, 40.5], [-96.5, 40.5], [-96.5, 38]]] }
        }]
      });
    }

    // in state: the layer answers, and answers from the stub
    {
      const context = await browser.newContext({ serviceWorkers: "block" });
      const page = await booted(context, `${BASE}#point=${POINT}&layers=zip-code`, async (p) => {
        // the layer is answered from a tile archive since 2026-10-26; refusing it
        // sends the card to the census loader, which this stub answers
        await p.route("**/data/app/tiles/zip-code.pmtiles", (r) => r.abort());
        await p.route(`**/${ZCTA}/query**`, (r) =>
          r.fulfill({ status: 200, contentType: "application/json", body: zctaBody("65101") }));
      });
      const info = await cardText(page, "zip-code");
      check("zip-code answers inside Missouri (coverage fails open, so this half matters)",
        !info.error && /65101/.test(info.text || ""),
        (info.text || "").slice(0, 90));
      await context.close();
    }

    // out of state: the layer HIDES, and the stubbed ZIP never renders
    {
      const context = await browser.newContext({ serviceWorkers: "block" });
      const page = await booted(context, `${BASE}#point=${NEGATIVE_POINT}&layers=zip-code`, async (p) => {
        await p.route("**/data/app/tiles/zip-code.pmtiles", (r) => r.abort());
        await p.route(`**/${ZCTA}/query**`, (r) =>
          r.fulfill({ status: 200, contentType: "application/json", body: zctaBody("68305") }));
      });
      const hidden = await page
        .waitForFunction(() => {
          const box = document.getElementById("toggle-zip-code");
          const block = box && box.closest(".layer-block");
          return block && block.hidden === true;
        }, null, { timeout: QUERY_TIMEOUT })
        .then(() => true, () => false);
      const info = await cardText(page, "zip-code");
      const leaked = /68305/.test(info.text || "");
      const stillOn = await page.evaluate(
        (n) => window[n].state.layersOn["zip-code"] === true, EXPORTS_NAME);
      check("zip-code hides outside Missouri rather than naming a Nebraska ZIP",
        hidden && !leaked && stillOn,
        `hidden=${hidden} leaked=${leaked} layersOn=${stillOn} text=${(info.text || "").slice(0, 90)}`);
      await context.close();
    }
  }

  // 9. EVERY COUNTY'S OFFICIALS, on the County card. The names expected are
  //    read from the shipped roster (data/app/mo-county-officials.json) rather
  //    than written here, because the Secretary of State's next edition of
  //    the Missouri Roster changes them and a name in this file would fail a
  //    correct rebuild. Seven places, each for its own claim:
  //      - Cole, at the State Capitol: a county commission with a presiding
  //        commissioner and two district commissioners, the office the three
  //        share, the sentence sending the reader to the County Commission
  //        District layer (Cole's lines are drawn; in a county whose lines
  //        are not, the sentence says the app cannot yet tell which district
  //        commissioner represents the point), and the credit and link;
  //      - St. Louis County: a county executive first, then a seven-member
  //        council, with the e-mail address and telephone the roster prints
  //        beside each;
  //      - Jackson County: a nine-member legislature, and the county
  //        executive's office named with the reason no one is named for it
  //        (the recall the roster's edition predates);
  //      - the City of St. Louis: the mayor, the president of the Board of
  //        Aldermen, the sentence saying the roster names no ward alderman,
  //        and the one sending the reader to the City card and the City
  //        Council District layer, which name them;
  //      - Clay County: a seven-member commission;
  //      - St. Charles County: the council's own e-mail address, on the
  //        office block and on no member's row;
  //      - Henry County: an office the roster prints as vacant says Vacant.
  //    The points are poles of inaccessibility of each county as the shipped
  //    file draws it (shapely polylabel, 2026-10-21), 7 to 20 km from the
  //    nearest county line; Cole's is the State Capitol, 8 km inside it.
  {
    const roster = shipped("mo-county-officials.json");
    const drawnCommission = shipped("mo-commission-counties.json");
    const cases = [
      { point: POINT, geoid: "29051" },
      { point: "38.62140,-90.43781", geoid: "29189" },
      { point: "39.00899,-94.28434", geoid: "29095" },
      { point: "38.63635,-90.24007", geoid: "29510" },
      { point: "39.31909,-94.46437", geoid: "29047" },
      { point: "38.74051,-90.82706", geoid: "29183" },
      { point: "38.38256,-93.69450", geoid: "29083" },
    ];
    const BODY_WORDS = { commission: "commission", council: "council", legislature: "legislature", city: "Board" };
    for (const c of cases) {
      const o = roster[c.geoid];
      const context = await browser.newContext({ serviceWorkers: "block" });
      const page = await booted(context, `${BASE}#point=${c.point}&layers=county`);
      const info = await cardText(page, "county");
      const text = info.text || "";
      const shown = plain(text);
      const got = await page.evaluate((cid) => {
        const el = document.getElementById("card-" + cid);
        const block = el && el.closest(".layer-block");
        return {
          all: el ? el.textContent.replace(/\s+/g, " ") : "",
          mailto: el ? Array.from(el.querySelectorAll("a[href^='mailto:']"))
            .map((a) => decodeURIComponent(a.getAttribute("href").slice(7)).toLowerCase()) : [],
          officeMail: el ? Array.from(el.querySelectorAll(".card-office a[href^='mailto:']"))
            .map((a) => decodeURIComponent(a.getAttribute("href").slice(7)).toLowerCase()) : [],
          footer: block ? Array.from(block.querySelectorAll(".card-footer a[href]")).map((a) => a.href) : [],
        };
      }, "county");
      const seats = o.seats || [];
      const officers = o.officers || [];
      const exe = o.executive || null;
      const people = seats.concat(officers, exe && exe.name ? [exe] : []);
      const label = (p) => p.vacant ? "Vacant" : p.name;
      const unnamed = seats.filter((s) => !text.includes(label(s)) || !text.includes(s.seat)).map(label)
        .concat(officers.filter((p) => !text.includes(label(p)) || !text.includes(p.office)).map(label));
      // a fax shows as text after the telephone, never as a call link
      const unphoned = people.filter((p) => (p.phone && !shown.includes(p.phone)) ||
        (p.fax && !shown.includes("Fax " + p.fax))).map(label);
      const unmailed = people.filter((p) => p.email && !got.mailto.includes(String(p.email).toLowerCase())).map(label);
      // The title is a section label, which the card's stylesheet sets in
      // capitals, so it is read from the DOM's own text rather than innerText.
      const exeOk = !exe ? true
        : exe.name ? text.includes(exe.name) && got.all.includes(exe.title)
        : !!exe.notNamed && text.includes(exe.notNamed);
      const officeLabel = `The ${BODY_WORDS[o.kind]}'s office`;
      const officeOk = (o.boardAddress || o.boardPhone || o.boardFax || o.boardEmail)
        ? got.all.includes(officeLabel) && (!o.boardAddress || got.all.includes(o.boardAddress)) &&
            (!o.boardPhone || plain(got.all).includes(o.boardPhone)) &&
            (!o.boardFax || plain(got.all).includes("Fax " + o.boardFax)) &&
            (!o.boardEmail || got.officeMail.includes(o.boardEmail.toLowerCase()))
        : !/'s office/.test(got.all);
      const district = seats.filter((s) => !s.countywide);
      const whichOk = o.kind === "commission"
        ? (district.length === 2 && Object.prototype.hasOwnProperty.call(drawnCommission, c.geoid)
            ? text.includes("The County Commission District layer draws the line between them")
            : district.length === 2
            ? text.includes("This app does not have a map of the line between them yet")
            : text.includes("This app does not have a map of those districts yet, so it cannot say which of them represents this point."))
        : o.kind === "city"
          ? text.includes("the City Council District layer draws the wards") && (!o.bodyNote || text.includes(o.bodyNote))
          : text.includes("The county executive is elected by the whole county.") &&
              text.includes(`Each of the ${seats.length} members of the ${o.kind}`);
      const creditOk = /Where these names come from/i.test(text) &&
        text.includes(`read on ${longDate(o.read)}`) && got.footer.includes(o.sourceUrl);
      check(`the County card in ${o.county} names ${exe && exe.name ? "its " + exe.title + ", " : ""}every member of the ${o.body} and every other official the roster prints, with their own telephones and e-mail addresses and the roster's credit`,
        !info.error && text.includes(o.county) && seats.length > 0 && unnamed.length === 0 &&
          unphoned.length === 0 && unmailed.length === 0 && exeOk && officeOk && whichOk && creditOk,
        `unnamed=${unnamed.slice(0, 3)} unphoned=${unphoned.slice(0, 2)} unmailed=${unmailed.slice(0, 2)} ` +
          `exe=${exeOk} office=${officeOk} which=${whichOk} credit=${creditOk} ${text.slice(0, 100)}`);
      await context.close();
    }
  }

  // 9b. The roster is refused, and the County card must degrade to a sentence
  //    naming nobody while the county itself still classifies: a roster
  //    failure is not the layer's failure.
  {
    const cole = shipped("mo-county-officials.json")["29051"];
    const context = await browser.newContext({ serviceWorkers: "block" });
    const page = await booted(context, `${BASE}#point=${POINT}&layers=county`, async (p) => {
      await p.route("**/data/app/mo-county-officials.json", (r) => r.fulfill({ status: 503, body: "down" }));
    });
    const info = await cardText(page, "county");
    const text = info.text || "";
    const named = (cole.seats || []).concat(cole.officers || [])
      .filter((p) => p && p.name && text.includes(p.name)).map((p) => p.name);
    check("the County card degrades to naming nobody when the list of officials fails",
      !info.error && /Cole County/.test(text) && /did not load, so no one is named here/.test(text) &&
        named.length === 0,
      `named=${named.slice(0, 2)} text=${text.slice(0, 90)}`);
    await context.close();
  }

  // 10. THE COUNTY COMMISSION DISTRICT LAYER, drawn only in the counties whose
  //     own map viewer or download publishes the line
  //     (data/app/mo-commission-districts.json). The district, its
  //     commissioner and the presiding commissioner are all read from the
  //     shipped files, so a rebuild or a new roster moves the expectation.
  //       - Cole, at the State Capitol, drawn from MidMO GIS's download, and
  //         Christian, drawn from its map viewer, and Lawrence, drawn from
  //         whole TIGER townships and pointed to by its clerk, and Cass,
  //         drawn from the file its GIS office sent, and Howard, from the one
  //         its Assessor sent: the card names the district
  //         and its commissioner, the presiding commissioner, where the line
  //         comes from and that it has not been checked against the
  //         county's election records.
  //       - Henry, whose lines this app does not draw: the layer HIDES and
  //         stays switched on. This is the half that discriminates: without
  //         `coverage` the card would say no district is drawn there, about a
  //         county that has two.
  //       - The roster is refused: the district still answers and names
  //         nobody.
  //     Christian's point is the pole of inaccessibility of its larger
  //     district as the shipped file draws it, Lawrence's of its Eastern
  //     District and Cass's of its District 2 (shapely polylabel,
  //     2026-10-23), and Saline's lies in the split Marshall township;
  //     Henry's is check 9's.
  {
    const fc = shipped("mo-commission-districts.json");
    const roster = shipped("mo-county-officials.json");
    const drawn = shipped("mo-commission-counties.json");
    const seatOf = (p) => ((roster[p.countyfips] || {}).seats || []).find((s) => s.seat === p.seat) || {};
    const presidingOf = (p) => ((roster[p.countyfips] || {}).seats || []).find((s) => s.countywide) || {};
    for (const pt of [POINT, CHRISTIAN_POINT, LAWRENCE_POINT, CASS_POINT, HOWARD_POINT, DENT_POINT, ST_CLAIR_POINT, AUDRAIN_POINT, NEW_MADRID_POINT, CAPE_GIRARDEAU_POINT, DOUGLAS_POINT, LINN_POINT, STE_GENEVIEVE_POINT, BOLLINGER_POINT, LEWIS_POINT, LIVINGSTON_POINT, CEDAR_POINT, GRUNDY_POINT, PETTIS_POINT, JOHNSON_POINT, STODDARD_POINT, NEWTON_POINT, DALLAS_POINT, CALDWELL_POINT, LAFAYETTE_POINT, PEMISCOT_POINT, CALLAWAY_POINT, PIKE_POINT, WASHINGTON_POINT, MORGAN_POINT, GREENE_POINT, OSAGE_POINT, MONITEAU_POINT, ADAIR_POINT, SALINE_POINT, PERRY_POINT, IRON_POINT, SCOTT_POINT]) {
      const at = propsAt(fc, pt);
      const p = at[0] || {};
      const mine = seatOf(p), pres = presidingOf(p);
      const context = await browser.newContext({ serviceWorkers: "block" });
      const page = await booted(context, `${BASE}#point=${pt}&layers=county-commissioner`);
      const info = await cardText(page, "county-commissioner");
      const text = info.text || "";
      const whereOk = p.source === "cole" ? text.includes("MidMO GIS")
        : p.source === "townships" && (p.byPrecinct || p.byLine)
          ? (p.sentOn ? text.includes(`a map the county clerk's office sent to this app draws them on ${longDate(p.sentOn)}`)
            : text.includes(`clerk's own posted township map draws them, read on ${longDate(p.read)}`)) &&
            text.includes(p.byLine ? "inside the township the map's line cuts through, along a straight line carried on from the township line the map's line follows"
              : "inside a township the map splits, its 2020 voting precinct lines") &&
            !text.includes("made of whole townships") && !text.includes("clerk pointed this app")
        : p.source === "townships" && p.sentOn
          ? text.includes("made of whole townships") &&
            text.includes(`map the county clerk's office sent to this app draws them, each made of whole townships, drawn here from the Census Bureau's township lines on ${longDate(p.sentOn)}`)
        : p.source === "townships"
          ? text.includes("made of whole townships") &&
            text.includes(`clerk pointed this app to that map on ${longDate(p.pointedOn)}`)
          : p.source === "sent"
            ? text.includes(`own office sent them to this app on ${longDate(p.sentOn)}`)
          : p.source === "traced" && p.fromFile
            ? text.includes(`commission districts as a map the county clerk's office sent to this app draws them on ${longDate(p.sentOn)}`) &&
              text.includes("draws the line as a path, not a picture") && text.includes("a block can be on the wrong side") &&
              !text.includes("scanned") && !text.includes("by hand")
          : p.source === "traced"
            ? text.includes(`scanned map the county clerk's office sent to this app draws them on ${longDate(p.sentOn)}`) &&
              text.includes("traced the line by hand") && text.includes("a block can be on the wrong side")
          : p.source === "posted"
            ? text.includes("own posted map of the Census Bureau's 2020 blocks draws them") &&
              text.includes(`clerk pointed this app to that map on ${longDate(p.pointedOn)}`) &&
              text.includes("drawn here from the 2020 blocks the map puts in it")
          : p.source === "city"
            ? text.includes(`county clerk described them to this app on ${longDate(p.describedOn)}: the ${p.cityDistrict} is the City of ${p.city} and the other district is the rest of the county`) &&
              text.includes("city limits are drawn here from the county's own map at SEMO GIS") &&
              text.includes("annexes land") && !text.includes("clerk pointed this app")
          : p.source === "ballot"
            ? text.includes("own precinct layer records them, precinct by precinct") &&
              text.includes(`GIS office sent this app a map of the two districts on ${longDate(p.sentOn)}`) &&
              !text.includes("SEMO GIS") && !text.includes("clerk pointed this app")
          : p.source === "arcgis"
            ? text.includes(`${p.county}'s own map at SEMO GIS`) &&
              (p.pointedOn ? text.includes(`clerk pointed this app to that map on ${longDate(p.pointedOn)}`)
                : !text.includes("clerk pointed this app"))
          : p.source === "listed" && p.approximate
            ? text.includes(`commission districts as the county listed them, precinct by precinct on ${longDate(p.listedOn)}`) &&
              text.includes("2020 lines of the precincts the list puts in it") &&
              text.includes("This line is approximate: the county wrote that its own line is slightly different") &&
              !text.includes("may be older than the county's own")
          : p.source === "listed" && p.precinctsOnly
            ? text.includes(`county clerk listed them, precinct by precinct on ${longDate(p.listedOn)}`) &&
              text.includes("2020 lines of the precincts the list puts in it") &&
              text.includes("2020 and may be older than the county's own") && !text.includes("township")
          : p.source === "listed" && p.byStreet
            ? text.includes(`county clerk listed them, precinct by precinct on ${longDate(p.listedOn)}`) &&
              text.includes("on each side of the streets the clerk named") &&
              text.includes("2020 and may be older than the county's own")
          : p.source === "listed" && p.byPrecinct
            ? text.includes(`county clerk listed them, township by township and precinct by precinct on ${longDate(p.listedOn)}`) &&
              text.includes("2020 voting precinct lines")
          : p.source === "listed"
            ? text.includes(`clerk's office listed them, township by township on ${longDate(p.listedOn)}`) &&
              !text.includes("voting precinct lines")
          : text.includes(`${p.county}'s own map viewer`);
      check(`county-commissioner card in ${p.county || "a drawn county"} names the ${p.seat || "?"} and its commissioner, the presiding commissioner, and where the line comes from`,
        at.length === 1 && !!drawn[p.countyfips] && !info.error && !!mine.name && !!pres.name &&
          text.includes(p.seat) && text.includes(mine.name) && text.includes(pres.name) &&
          whereOk && (p.source === "sent" || p.source === "traced" || p.source === "listed" || (p.source === "townships" && p.sentOn) || text.includes(`read on ${longDate(p.read)}`)) &&
          (p.byStreet || p.precinctsOnly || p.approximate || p.source === "ballot" ? !/has not checked this line/.test(text)
            : /has not checked this line against the precinct records/.test(text)) &&
          /Where these names come from/.test(text),
        `districts here=${at.length} ${text.slice(0, 140)}`);
      await context.close();
    }
    {
      const context = await browser.newContext({ serviceWorkers: "block" });
      const page = await booted(context, `${BASE}#point=${HENRY_POINT}&layers=county-commissioner`);
      const hidden = await page
        .waitForFunction(() => {
          const box = document.getElementById("toggle-county-commissioner");
          const block = box && box.closest(".layer-block");
          return block && block.hidden === true;
        }, null, { timeout: QUERY_TIMEOUT })
        .then(() => true, () => false);
      const stillOn = await page.evaluate(
        (n) => window[n].state.layersOn["county-commissioner"] === true, EXPORTS_NAME);
      check("county-commissioner hides in Henry County, whose lines are not drawn, and stays switched on",
        propsAt(fc, HENRY_POINT).length === 0 && !drawn["29083"] && hidden && stillOn,
        `hidden=${hidden} layersOn=${stillOn}`);
      await context.close();
    }
    {
      const context = await browser.newContext({ serviceWorkers: "block" });
      const page = await booted(context, `${BASE}#point=${POINT}&layers=county-commissioner`, async (pg) => {
        await pg.route("**/data/app/mo-county-officials.json", (r) => r.fulfill({ status: 503, body: "down" }));
      });
      const info = await cardText(page, "county-commissioner");
      const text = info.text || "";
      const p = propsAt(fc, POINT)[0] || {};
      const cole = roster["29051"] || {};
      const named = (cole.seats || []).filter((s) => s.name && text.includes(s.name));
      check("county-commissioner still answers the district and names nobody when the list of officials fails",
        !info.error && !!p.seat && text.includes(p.seat) &&
          /did not load, so no one is named here/.test(text) && named.length === 0,
        `named=${named.length} ${text.slice(0, 100)}`);
      await context.close();
    }
  }

  // 11. THE JUDICIAL CIRCUIT CARD names the circuit, its counties and its
  //     presiding judge, read from the shipped roster. The State Capitol is in
  //     the 19th (Cole County); a point at the Gateway Arch, measured inside
  //     the city of St. Louis in state-counties.json, is in the 22nd, which is
  //     the city alone and must not be called a county.
  {
    const judges = shipped("mo-district-judges.json");
    for (const [where, point, unit, want, refuse] of [
      ["the State Capitol", POINT, "19", [/19th Judicial Circuit/, /Cole County/], []],
      ["the Gateway Arch", "38.62470,-90.18480", "22", [/22nd Judicial Circuit/, /The city of St\. Louis/],
        [/city County/]]
    ]) {
      const presiding = ((judges[unit] || {}).judges || []).find((s) => s.role === "Presiding Judge") || {};
      const context = await browser.newContext({ serviceWorkers: "block" });
      const page = await booted(context, `${BASE}#point=${point}&layers=mo-judicial-circuit`);
      const card = await cardText(page, "mo-judicial-circuit");
      const text = card.text || "";
      const missing = want.filter((re) => !re.test(text));
      const leaked = refuse.filter((re) => re.test(text));
      check(`the judicial circuit card at ${where} names its circuit, its ground and its presiding judge`,
        !card.error && !!presiding.name && text.includes(presiding.name) && missing.length === 0 &&
          leaked.length === 0 && /Where the names come from/.test(text),
        `missing=${missing} leaked=${leaked} ${text.slice(0, 160)}`);
      await context.close();
    }
  }
  // 12. THE 27 CITIES OF 25,000 PEOPLE OR MORE NAME THEIR MAYOR AND COUNCIL,
  //     AND NINETEEN CITIES' WARDS ARE DRAWN (mo-city-councils.json and
  //     mo-city-wards.json, since 2026-11-28). The ward at each point and
  //     every name are read from the shipped files, so the fixture moves with
  //     a rebuild. Each ward point is more than 400 m inside its ward on the
  //     map it is drawn from (city_ward_maps --check holds it there).
  //       - The City card at the Capitol, in Jefferson City, names the mayor
  //         and all 10 members and says the city's wards are not drawn; in
  //         St. Louis it names the mayor, the Board's president and all 14
  //         ward aldermen and says the City Council District layer draws the
  //         wards; in Kirkwood, whose whole city elects every seat, it names
  //         all 7, says the page was read once by hand and says nothing about
  //         wards; in Independence it prints District 1 as vacant; in Kansas
  //         City it names all 13 and says the page was read once by hand.
  //       - The ward card in St. Louis, Kansas City, Springfield, Liberty and
  //         Florissant names the ward's own members alone and says what the
  //         whole city elects.
  //       - In Kirkwood and in Mehlville no ward is drawn, and the card says
  //         which cities it draws.
  {
    const wards = shipped("mo-city-wards.json");
    const councils = shipped("mo-city-councils.json");
    const STL = "38.65679,-90.19764";
    const KC = "38.94034,-94.57703";
    const INDEPENDENCE = "39.05389,-94.42651";
    const KIRKWOOD = "38.57936,-90.42088";
    const MEHLVILLE = "38.50231,-90.31445";
    const namesOf = (rec) => (rec || { seats: [] }).seats.filter((s) => s.name).map((s) => s.name);
    const cities = [
      { point: POINT, geoid: "2937000", word: "Jefferson City city", count: 11,
        want: [/This app does not draw Jefferson City's wards yet/, /Councilmember, Ward 5/, /elected by Ward 5/],
        reject: [/read once by hand/, /City Council District layer draws/, /Not named here/] },
      { point: STL, geoid: "2965000", word: "St. Louis city", count: 16,
        want: [/City Council District layer draws St\. Louis's wards/, /President of the Board/,
          /Alderperson, Ward 14/, /elected by Ward 14/, /The County card names them/],
        reject: [/read once by hand/, /does not draw/, /Not named here/] },
      { point: KIRKWOOD, geoid: "2939044", word: "Kirkwood city", count: 7,
        want: [/read once by hand in a web browser/, /Council, At large/],
        reject: [/City Council District layer draws/, /does not draw/, /Not named here/] },
      { point: INDEPENDENCE, geoid: "2935000", word: "Independence city", count: 6,
        want: [/Vacant/, /Independence's own page shows this seat as vacant/, /Councilmember, District 1/,
          /City Council District layer draws Independence's districts/],
        reject: [/read once by hand/, /does not draw/, /Not named here/] },
      { point: KC, geoid: "2938000", word: "Kansas City city", count: 13,
        want: [/read once by hand in a web browser/, /Councilmember, At large, District 1/,
          /Councilmember, District 6/, /elected by District 6/],
        reject: [/does not draw/, /Not named here/] }
    ];
    for (const c of cities) {
      const names = namesOf(councils[c.geoid]);
      const context = await browser.newContext({ serviceWorkers: "block" });
      const page = await booted(context, `${BASE}#point=${c.point}&layers=municipality`);
      const info = await cardText(page, "municipality");
      const text = info.text || "";
      const missing = names.filter((n) => !text.includes(n));
      check(`the City card in ${c.word} names all ${names.length} of its officials as the shipped file lists them`,
        !info.error && names.length === c.count && missing.length === 0 && text.includes(c.word) &&
          /How the seats are elected/.test(text) && /Read on /.test(text) &&
          c.want.every((re) => re.test(text)) && !c.reject.some((re) => re.test(text)),
        `names=${names.length} missing=${missing} text=${text.slice(0, 200)}`);
      await context.close();
    }

    const cases = [
      { point: STL, geoid: "2965000", label: "Ward 14", word: "St. Louis", whole: "The mayor and one alderperson. The City card names them." },
      { point: KC, geoid: "2938000", label: "District 6", word: "Kansas City", whole: "The mayor and five councilmembers. The City card names them." },
      { point: "37.14321,-93.25893", geoid: "2970000", label: "Zone 4", word: "Springfield", whole: "The mayor and four council members. The City card names them." },
      { point: "39.21906,-94.40313", geoid: "2942032", label: "Ward 4", word: "Liberty", whole: "The mayor. The City card names the mayor." },
      { point: "38.80475,-90.29141", geoid: "2924778", label: "Ward 9", word: "Florissant", whole: "The mayor. The City card names the mayor." }
    ];
    for (const c of cases) {
      const rec = councils[c.geoid] || { seats: [] };
      const hits = propsAt(wards, c.point);
      const unit = hits[0] || {};
      // a seat tied to the ward is named on its card, whoever elects it
      // (Kansas City's at-large member for each district)
      const mine = rec.seats.filter((s) => s.ward === unit.ward);
      const own = mine.filter((s) => s.name).map((s) => s.name);
      const others = rec.seats.filter((s) => s.ward !== unit.ward && s.name).map((s) => s.name);
      const context = await browser.newContext({ serviceWorkers: "block" });
      const page = await booted(context, `${BASE}#point=${c.point}&layers=city-ward`);
      const info = await cardText(page, "city-ward");
      const text = (info.text || "").replace(/\s+/g, " ");
      check(`the City Council District card in ${c.word} names ${unit.label || "?"} and its own members alone`,
        !info.error && hits.length === 1 && unit.label === c.label && unit.geoid === c.geoid &&
          mine.length >= 1 && own.length === mine.length &&
          own.every((n) => text.includes(n)) && !others.some((n) => text.includes(n)) &&
          text.includes(c.whole) && !!unit.drawnFrom && unit.drawnFrom.includes(c.word) &&
          text.includes(unit.drawnFrom),
        `unit=${unit.label} own=${own} text=${text.slice(0, 200)}`);
      await context.close();
    }

    for (const [where, point] of [["Kirkwood", KIRKWOOD], ["Mehlville", MEHLVILLE]]) {
      const context = await browser.newContext({ serviceWorkers: "block" });
      const page = await booted(context, `${BASE}#point=${point}&layers=city-ward`);
      const none = await cardText(page, "city-ward");
      check(`a point in ${where} is in no drawn ward, and the card says which cities it draws`,
        propsAt(wards, point).length === 0 && !none.error &&
          /not in a council district or ward this map draws/.test(none.text || "") &&
          /those of 19 Missouri cities/.test(none.text || ""),
        (none.text || "").slice(0, 160));
      await context.close();
    }
  }
  // 13. VOTING PRECINCT, DRAWN COUNTY BY COUNTY (mo-precincts.json, since
  //     2026-11-29):
  //       - At a point in Greene County the card names the precinct the
  //         shipped file puts there, by number, whose map it is (the sample
  //         ballot map on the county's election website), the layer's date in
  //         the engine's "layer" wording, and links the Secretary of State's
  //         voter page.
  //       - At a point in Cole County no precinct is drawn (no precinct map
  //         was found), and the card says which counties the map draws.
  {
    const precincts = shipped("mo-precincts.json");
    // measured 2026-11-29 in state-counties.json: inside Greene's outline
    // 12.8 km from its edge (211 m inside voting district 9B, where the
    // sample ballot map's own layer also answers 9B), and inside Cole's 10.3 km
    const GREENE = "37.20900,-93.29230";
    const COLE = "38.50000,-92.28000";
    const hits = propsAt(precincts, GREENE);
    const unit = hits[0] || {};
    let context = await browser.newContext({ serviceWorkers: "block" });
    let page = await booted(context, `${BASE}#point=${GREENE}&layers=voting-precinct`);
    const info = await cardText(page, "voting-precinct");
    const text = (info.text || "").replace(/\s+/g, " ");
    // the footer link is a sibling of the card body, so cardText() never sees it
    const link = await page.evaluate(() => {
      const el = document.getElementById("card-voting-precinct");
      const block = el && el.closest(".layer-block");
      const a = block && block.querySelector(".card-footer-link");
      return a ? { text: a.textContent.trim(), href: a.getAttribute("href") || "" } : { text: "", href: "" };
    });
    check("the Voting Precinct card in Greene County names the precinct the shipped file puts there",
      !info.error && hits.length === 1 && unit.countyFips === "29077" && !!unit.number &&
        text.includes("Precinct " + unit.number) &&
        /sample ballot map on Greene County's election website/.test(text) &&
        /This layer was last edited on/.test(text) &&
        /No one to public office/.test(text) &&
        /Find your polling place, from the Secretary of State/.test(link.text) &&
        link.href.includes("sos.mo.gov"),
      `unit=${unit.key} link=${link.text} text=${text.slice(0, 220)}`);
    await context.close();
    context = await browser.newContext({ serviceWorkers: "block" });
    page = await booted(context, `${BASE}#point=${COLE}&layers=voting-precinct`);
    const none = await cardText(page, "voting-precinct");
    check("a point in Cole County is in no drawn precinct, and the card says which counties the map draws",
      propsAt(precincts, COLE).length === 0 && !none.error &&
        /in no precinct this map draws/.test(none.text || "") &&
        /10 of Missouri's 114 counties and the City of St. Louis/.test(none.text || "") &&
        /board of election commissioners/.test(none.text || ""),
      (none.text || "").slice(0, 160));
    await context.close();
  }
} finally {
  await browser.close();
}

if (failures.length) {
  console.error(`\n${failures.length} smoke check(s) failed: ${failures.join(", ")}`);
  process.exit(1);
}
console.log("\nAll smoke checks passed.");
