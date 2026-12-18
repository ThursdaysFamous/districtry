// Headless boot + behaviour smoke test, run in CI on every pull request
// (.github/workflows/smoke-test.yml). Serves the real index.html and drives it
// in Chromium via Playwright — the check the README's "Validation" section
// describes and that OPTIMIZATION_PLAYBOOK item 5 asked to actually commit.
//
// It deliberately depends only on the app shell (Leaflet from its CDN) and the
// same-origin data/app/*.json files — never on the live district APIs, which
// are flaky/blocked in CI. The four same-origin anchors (County, U.S. House,
// Arizona Senate and House) are the deterministic ground truth,
// and every live service a check needs is stubbed.
//
// Run locally against a static server:
//     python3 -m http.server 8000 &
//     npm install playwright && BASE_URL=http://localhost:8000/az/ node az/scripts/smoke_test.mjs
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
// same-origin below so the app boots. Absent (production, GitHub Actions CI)
// the browser loads Leaflet straight from the CDN exactly as before.
const VENDOR_DIR = join(dirname(fileURLToPath(import.meta.url)), "vendor", "leaflet");
const VENDORED_LEAFLET =
  existsSync(join(VENDOR_DIR, "leaflet.js")) && existsSync(join(VENDOR_DIR, "leaflet.css"))
    ? { js: readFileSync(join(VENDOR_DIR, "leaflet.js")), css: readFileSync(join(VENDOR_DIR, "leaflet.css")) }
    : null;
if (VENDORED_LEAFLET) console.log("  (serving Leaflet from scripts/vendor/leaflet — CDN unreachable in this env)");
// MapLibre GL (the vector-basemap renderer) rides the same vendor dir: absent,
// the app's own raster fallback keeps the boot alive, so this one is optional
// where Leaflet's pair is required.
const VENDORED_MAPLIBRE = existsSync(join(VENDOR_DIR, "maplibre-gl.min.js"))
  ? { js: readFileSync(join(VENDOR_DIR, "maplibre-gl.min.js")) }
  : null;
if (VENDORED_MAPLIBRE) console.log("  (serving MapLibre GL from scripts/vendor/leaflet — CDN unreachable in this env)");

// Every same-origin file this test reads resolves against the INSTANCE, not
// the process CWD — smoke-test.yml runs all four instances from the repo
// root, and a CWD-relative read silently resolves against whatever directory
// you happen to be in (the ENOENT the ca/ny imports hit at R3). Anchoring
// costs one line and cannot drift.
const INSTANCE_DIR = dirname(dirname(fileURLToPath(import.meta.url)));

const BASE = process.env.BASE_URL || "http://localhost:8000/";
// ==== GENERATED:BEGIN smoke-config ====
const POINT = "33.44812,-112.09699"; // Arizona State Capitol, 1700 West Washington Street, Phoenix
const OFFLINE = ["county", "us-house", "az-senate", "az-house", "voting-precinct"];
const EXPECT_DISTRICT = { "county": "Maricopa County", "us-house": "3", "az-senate": "11", "az-house": "11", "voting-precinct": "Precinct 0572 Washington" };
const NEGATIVE_POINT = "31.00000,-111.50000"; // Sonora, Mexico, about 37 km south of the Arizona line between Nogales and Sasabe — outside Arizona and outside every other instance in the fleet, and inside permalink_gate (minLat 30.90) so the app answers the click and every shipped layer correctly returns nothing. Measured 2026-11-10: TIGERweb's state layer names no state here (controls: the State Capitol and Tucson's city hall return Arizona, and a point in the open Pacific returns no state), none of the state's shipped boundary files contains it, and no outline in fleet-outlines.json does. MEXICO BECAUSE NO INSTANCE WILL EVER SERVE IT: every U.S. neighbour of Arizona is in a later batch of the state-level launch, and a point on any of them would have to move the day that neighbour goes live.
const APP_NAME = "districtry Arizona";
const EXPECT_LAYERS = 17;
// ==== GENERATED:END smoke-config ====
// Instance constants this file owns (the worksheet emits the block above).
const EXPORTS_NAME = "ArizonaExplorer";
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
  geometry: { type: "Point", coordinates: [-112.09699, 33.44812] },
  properties: {
    // the typed number: an answer without it shows the street instead of
    // a row (ENGINE geocoder-search runAddressSearch)
    housenumber: "16",
    street: "W Jones St",
    city: "Capital City",
    state: "Arizona",
    postcode: "00000"
  }
};
// Contract stubs (their consuming checks are reference-fork scenarios,
// dropped from this instance's body):
const GAP_PROBE = { county: "statewide", label: "Statewide", lat: 33.44812, lng: -112.09699 };
const MOVE_POINT = { lat: 0, lng: 0, district: "0" };
const STRAGGLER_FILE = "data/app/state-counties.json";
const STRAGGLER_POINT = "0,0";
// Layers expected to HIDE (not merely report no district) at NEGATIVE_POINT.
// Voting Precinct declares coverage: inArizona, so it hides in Sonora; the
// other four anchors declare none and take the honest "no district here"
// branch instead.
const NEGATIVE_HIDDEN = ["voting-precinct"];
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
    // THIS INSTANCE PAINTS NO MIDDLE BAND, AND THAT IS THE CLAIM ASSERTED HERE.
    // The gaps lede answers three ways since 2026-09-26 — inside the covered
    // area, inside a wider region whose own key says what still answers there,
    // or outside both — and the middle answer exists only where the app hands
    // drawOutOfScopeMask a region geometry. This one hands it none, so the wash
    // has two bands and the lede must keep saying "nothing there can be
    // answered yet" beyond the covered area. Asserted rather than assumed
    // because the engine block is one shared copy: a change that started
    // retaining a region unconditionally would have this app claiming something
    // answers where nothing does, and nothing static could see it — the
    // sentence is assembled at runtime from a point test.
    //
    // IT WAITS FOR THE WASH FIRST. A null coverage test correctly falls through
    // to wording that claims neither, so a point selected before the wash has
    // loaded asserts against the app's "we cannot tell yet" state — which is
    // what CI caught on this check's first draft.
    async function washPainted() {
      return page.waitForFunction(() => {
        const pane = document.querySelector(".leaflet-pane.leaflet-scope-mask-pane");
        return !!(pane && pane.querySelector("path"));
      }, null, { timeout: QUERY_TIMEOUT }).then(() => true, () => false);
    }
    if (await washPainted()) {
      await page.evaluate(({ n, p }) => window[n].setSelectedPoint(p[0], p[1]),
        { n: EXPORTS_NAME, p: NEGATIVE_POINT.split(",").map(Number) });
      const beyond = await openGaps();
      check("gaps lede claims no coverage band at the negative point",
        /nothing there can be answered yet/.test(beyond.lede) &&
        !/covers in full/.test(beyond.lede), JSON.stringify(beyond.lede));
    } else {
      check("gaps lede claims no coverage band at the negative point", false,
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
  //     NONE OF ARIZONA'S U.S. NEIGHBOURS IS A LIVE WHOLE-STATE APP. California
  //     is served only for San Francisco, Nevada opens in this same batch, and
  //     Utah, New Mexico and Colorado (which meets Arizona at one corner) not
  //     at all. So the cases are ground far from here, which proves
  //     fleet-outlines.json is still read: Chicago, and San Francisco City
  //     Hall, which must open the city app, measured against
  //     fleet-outlines.json on 2026-11-10 to sit inside its outline. This
  //     instance answers its own side from the state outline the wash
  //     retained, with no fetch.
  //
  //     A CLICK IN A NEIGHBOURING STATE IS DELIBERATELY NOT A CASE. None is
  //     served today, so a click there stays here; but the fleet is meant to
  //     reach every state, and a "stays here" case in any of them would start
  //     failing the day it goes live, in a change that is about another
  //     state. The negative point carries that half instead (1a2-ii), and it
  //     is in Mexico so that no go-live ever has to move it.
  {
    const cases = [
      { name: "Chicago", lat: 41.8825, lng: -87.6285, want: "https://districtry.com/il/" },
      { name: "San Francisco City Hall", lat: 37.7793, lng: -122.4193, want: "https://districtry.com/ca/" },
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
      check(`a click on ${c.name} from Arizona opens ${c.want} with the point`, !!went, went || page.url());
      await context.close();
    }
  }

  // 1a2-ii. The half that keeps 1a2 honest: the negative point, in Sonora,
  //     Mexico, about 37 km south of the Arizona line, is outside every
  //     outline in the fleet, so the click must stay HERE. A route to a sibling would
  //     be the same lie pointing the other way, and the stub makes it visible:
  //     if the app navigated, the URL would be the stubbed sibling rather than
  //     this app.
  {
    const context = await browser.newContext({ serviceWorkers: "block" });
    const page = await booted(context, BASE, async (p) => {
      await p.route("https://districtry.com/**", (route) =>
        route.fulfill({ status: 200, contentType: "text/html", body: "<!doctype html><title>sibling</title>" }));
    });
    await page.evaluate(({ n, pt }) => {
      const [la, ln] = pt.split(",").map(Number);
      window[n].map.fire("click", { latlng: window.L.latLng(la, ln) });
    }, { n: EXPORTS_NAME, pt: NEGATIVE_POINT });
    await page.waitForTimeout(3000);
    const url = page.url();
    // Still under BASE means still this app. Asking instead for the URL NOT to
    // name one of a list of sibling tags needs a new entry each time a state
    // goes live, and the one it lacked would read as staying here.
    check("a click in Sonora, Mexico, outside every app's outline, stays in this app",
      url.startsWith(BASE), url);
    await context.close();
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
    // 2a. EACH ROSTER NAMES THE MEMBER, and the card carries what the roster
    //     holds: the name, the party, the office and, where the chamber prints
    //     one, the member's e-mail address, which must open as a mailto link.
    //     The values expected are read from the shipped roster for each
    //     anchor district, so a weekly refresh that changes them changes what
    //     is expected. An office can sit behind a closed disclosure, which
    //     innerText leaves out, so the office is read from textContent.
    async function cardDom(cid) {
      return page.evaluate((id) => {
        const el = document.getElementById("card-" + id);
        return {
          all: el ? el.textContent.replace(/\s+/g, " ") : "",
          mailto: el ? Array.from(el.querySelectorAll("a[href^='mailto:']"))
            .map((a) => decodeURIComponent(a.getAttribute("href").slice(7)).toLowerCase()) : [],
        };
      }, cid);
    }
    const memberOk = (m, text, dom) =>
      !!m.name && text.includes(m.name) &&
      !!m.party && text.toLowerCase().includes(String(m.party).toLowerCase()) &&
      !!(m.capitolOffice || [])[0] && dom.all.includes(m.capitolOffice[0]) &&
      (!m.email || dom.mailto.includes(String(m.email).toLowerCase()));
    for (const [id, file, who] of [
      ["us-house", "congress-roster.json", "representative"],
      ["az-senate", "az-senate-members.json", "senator"],
    ]) {
      const rec = shipped(file)[EXPECT_DISTRICT[id]] || {};
      const info = await cardText(page, id);
      const dom = await cardDom(id);
      check(`${id} card names the ${who}, the party and the office${rec.email ? ", and the e-mail address opens as a mailto link" : ""}`,
        !info.error && memberOk(rec, info.text, dom),
        `name=${rec.name} mailto=${JSON.stringify(dom.mailto)} ${info.text.slice(0, 90)}`);
    }
    // 2a-ii. A HOUSE DISTRICT ELECTS TWO REPRESENTATIVES, AND THE CARD NAMES
    //     BOTH. The roster keys each district to { seats, members } (engine
    //     chamber-factory seatMembers), so the card must carry every listed
    //     member with their party, office and mailto link, and the line saying
    //     how many the district elects, or a reader shown two names cannot
    //     tell that both represent the point clicked. A card that took the
    //     record for one member would name nobody, so each half fails for the
    //     right reason.
    {
      const id = "az-house";
      const rec = shipped("az-house-members.json")[EXPECT_DISTRICT[id]] || {};
      const members = rec.members || [];
      const info = await cardText(page, id);
      const dom = await cardDom(id);
      check(`${id} card names all ${rec.seats} representatives the district elects, each with party, office and e-mail`,
        !info.error && rec.seats === 2 && members.length === 2 &&
          members.every((m) => memberOk(m, info.text, dom)) &&
          /This district elects two representatives, and each represents every point in it/.test(info.text),
        `names=${members.map((m) => m.name)} mailto=${JSON.stringify(dom.mailto)} ${info.text.slice(0, 120)}`);
    }
    await context.close();
  }

  // 2a2. A ROSTER THAT FAILS TO LOAD NAMES NOBODY, while the district still
  //     classifies: the chamber factory degrades to the district number and
  //     the chamber's own member list rather than inventing a name.
  {
    const id = "az-house";
    const rec = shipped("az-house-members.json")[EXPECT_DISTRICT[id]] || {};
    const names = (rec.members || []).map((m) => m.name).filter(Boolean);
    const context = await browser.newContext({ serviceWorkers: "block" });
    const page = await booted(context, `${BASE}#point=${POINT}&layers=${id}`, async (p) => {
      await p.route("**/data/app/az-house-members.json", (r) => r.fulfill({ status: 503, body: "down" }));
    });
    const info = await cardText(page, id);
    const text = info.text || "";
    check("az-house still classifies and names nobody when its roster fails",
      !info.error && new RegExp(`District ${EXPECT_DISTRICT[id]}\\b`).test(text) &&
        names.length === 2 && names.every((n) => !text.includes(n)),
      text.slice(0, 120));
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
  //     coordinates. Headless desktop Chromium has no navigator.share, so this
  //     always exercises the popover path; Escape must close it.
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


  // 5. Base-map tile failure surfaces an honest, dismissible banner, instead
  //    of a silently gray map. Fail the CARTO tile CDN and assert the banner
  //    appears, then that dismissing it hides it.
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
  //    fire-station is 616 points in Arizona's envelope (measured 2026-11-10),
  //    under the 2,000-record cap the service reports as HTTP 200 +
  //    exceededTransferLimit rather than an error, and the loader pages anyway
  //    so that stops being a fact anyone has to re-check. A loader that lost
  //    its pager would drop real stations the day a layer crossed the cap,
  //    while the nearest-3 card looked correct at most points. The source
  //    manifest's count row cannot see that, because returnCountOnly is not
  //    subject to maxRecordCount and answers the true count whatever the
  //    client does. This is the check that can.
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
      attributes: { NAME: `FAR STATION ${i}`, ADDRESS: "1 Far Rd", CITY: "Flagstaff", STATE: "AZ", ZIPCODE: "86001" },
      geometry: { x: -111.6513, y: 35.1983 },
    });
    const [lat, lng] = POINT.split(",").map(Number);
    const page = await booted(context, BASE, (p) =>
      p.route(/MapServer\/51\/query/, (route) => {
        const params = new URL(route.request().url()).searchParams;
        const offset = Number(params.get("resultOffset"));
        offsets.push(offset);
        fieldsAsked.push(params.get("outFields") || "");
        // ESRI JSON, not GeoJSON — the shape the app asks for (every ArcGIS
        // loader asks for f=json, engine/index.html/arcgis-loader.txt).
        const body = offset === 0
          ? { exceededTransferLimit: true, features: [far(1), far(2), far(3)] }
          : { features: [{
                attributes: { NAME: "PAGE TWO STATION", ADDRESS: "2 Second Page Way",
                              CITY: "Phoenix", STATE: "AZ", ZIPCODE: "85007" },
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
      /Phoenix, AZ/.test(text), text.slice(0, 140));
    await context.close();
  }

  // 7. THE TIGERWEB FABRIC CARDS, STUBBED — and stubbed on purpose rather
  //    than anchored. The worksheet's OFFLINE anchors are same-origin only,
  //    which is this test's own stated contract.
  //
  //    THESE LAYERS ARE ANSWERED FROM SAME-ORIGIN TILE ARCHIVES
  //    (scripts/mirror_tiger_tiles.py), and the stubs stay anyway: several
  //    cases below exist in no archive (an affix no table carries), so each
  //    case refuses its layer's archive and the stub decides the card, through
  //    the archive-failure path.
  //
  //    WHAT IS WORTH TESTING IS THIS INSTANCE'S OWN CODE. Each claim below is
  //    wrong in a way a reader would see:
  //
  //    (a) The City or Town card states the kind the Census records for an
  //        incorporated city or town, and an affix the card does not know
  //        produces NO type row rather than an improvised one.
  //    (b) The school district cards name the district and the grades the
  //        Census records for it.
  //    (c) The Census's "School District Not Defined" record (a GEOID ending
  //        99997) is a placeholder for ground in no school district, and the
  //        card must say no district is defined there rather than print it as
  //        a unified district running every grade.
  //    A point outside every city is held in 7b instead, against the shipped
  //    archive, because an empty stub answer is not what the service sends.
  {
    // a ring around the State Capitol, the point every case selects
    const RING = [[-112.5, 33.2], [-111.7, 33.2], [-111.7, 33.7], [-112.5, 33.7], [-112.5, 33.2]];
    function esriBody(props) {
      return JSON.stringify({
        geometryType: "esriGeometryPolygon",
        spatialReference: { wkid: 4326 },
        fields: Object.keys(props || {}).map((n) => ({ name: n, type: "esriFieldTypeString", alias: n })),
        features: props ? [{ attributes: props, geometry: { rings: [RING] } }] : []
      });
    }
    const PLACES = "Places_CouSub_ConCity_SubMCD/MapServer/4";
    const LOCAL = /Not named here/;
    const COUSUB = "Places_CouSub_ConCity_SubMCD/MapServer/1";
    const cases = [
      {
        name: "a city names itself an incorporated city",
        layer: "municipality", service: PLACES,
        // Sedona and Payson are under 25,000, so the card names nobody (section 11 holds the 31 that it names)
        props: { GEOID: "0465350", NAME: "Sedona city", BASENAME: "Sedona", STATE: "04", LSADC: "25", FUNCSTAT: "A" },
        want: [/Sedona city/, /Incorporated city — a general-purpose local government over this point, alongside the county/, LOCAL, /this city is not one of them/],
        reject: [/Incorporated town/]
      },
      {
        name: "a town names itself an incorporated town",
        layer: "municipality", service: PLACES,
        props: { GEOID: "0453700", NAME: "Payson town", BASENAME: "Payson", STATE: "04", LSADC: "43", FUNCSTAT: "A" },
        want: [/Payson town/, /Incorporated town — a general-purpose local government over this point, alongside the county/, LOCAL, /this town is not one of them/],
        reject: [/Incorporated city/]
      },
      {
        name: "an affix the card does not carry prints NO type row",
        layer: "municipality", service: PLACES,
        props: { GEOID: "0499999", NAME: "Nowhere village", BASENAME: "Nowhere", STATE: "04", LSADC: "47", FUNCSTAT: "A" },
        want: [/Nowhere village/],
        reject: [/local government over this point/]
      },
      {
        name: "the unified school district card names the district and its grades",
        layer: "school-district-unified", service: "School/MapServer/0",
        props: { GEOID: "0408800", NAME: "Tucson Unified District", STATE: "04", LOGRADE: "PK", HIGRADE: "12" },
        want: [/Tucson Unified District/, /Pre-kindergarten to grade 12/, /runs every grade/],
        reject: [/No school district defined here/]
      },
      {
        name: "the secondary school district card names the union high school district",
        layer: "school-district-secondary", service: "School/MapServer/1",
        props: { GEOID: "0406330", NAME: "Phoenix Union High School District", STATE: "04", LOGRADE: "09", HIGRADE: "12" },
        want: [/Phoenix Union High School District/, /Grade 9 to grade 12/, /union high school district, which runs the high school/],
        reject: []
      },
      {
        name: "the Census's School District Not Defined placeholder is named as no district",
        layer: "school-district-unified", service: "School/MapServer/0",
        props: { GEOID: "0499997", NAME: "School District Not Defined", STATE: "04", LOGRADE: "PK", HIGRADE: "12" },
        want: [/No school district defined here/, /a placeholder and not a district/],
        reject: [/runs every grade/, /Pre-kindergarten to grade 12/, /Your governing board/]
      },
      {
        name: "a census county division names itself and its county and says no one is elected from it",
        layer: "county-subdivision", service: COUSUB,
        props: { GEOID: "0401392601", NAME: "Phoenix CCD", BASENAME: "Phoenix", STATE: "04", COUNTY: "013", LSADC: "22", FUNCSTAT: "S" },
        want: [/Phoenix/, /Maricopa County/, /no one is elected from it/, /no township governments/, /outside a city or town the county governs/],
        reject: [/Phoenix CCD/]
      },
      {
        name: "a subdivision the Census records as nonfunctioning says so",
        layer: "county-subdivision", service: COUSUB,
        props: { GEOID: "0401392601", NAME: "Phoenix CCD", BASENAME: "Phoenix", STATE: "04", COUNTY: "013", LSADC: "22", FUNCSTAT: "N" },
        want: [/Phoenix/, /no functioning government/],
        reject: [/draws/]
      },
      {
        name: "a status code the card does not carry prints NO government row",
        layer: "county-subdivision", service: COUSUB,
        props: { GEOID: "0401392601", NAME: "Phoenix CCD", BASENAME: "Phoenix", STATE: "04", COUNTY: "013", LSADC: "22", FUNCSTAT: "A" },
        want: [/Phoenix/, /Maricopa County/],
        reject: [/Government/]
      },
    ];

    for (const c of cases) {
      const context = await browser.newContext({ serviceWorkers: "block" });
      const page = await booted(context, `${BASE}#point=${POINT}&layers=${c.layer}`, async (p) => {
        await p.route(`**/data/app/tiles/${c.layer}.pmtiles`, (r) => r.abort());
        await p.route(`**/${c.service}/query**`, (r) =>
          r.fulfill({ status: 200, contentType: "application/json", body: esriBody(c.props) }));
      });
      const info = await cardText(page, c.layer);
      const text = info.text || "";
      const missing = c.want.filter((re) => !re.test(text));
      const present = c.reject.filter((re) => re.test(text));
      check(c.name, !info.error && (!c.empty || info.empty) && missing.length === 0 && present.length === 0,
        missing.length || present.length
          ? `missing=${missing} unwanted=${present} text=${text.slice(0, 160)}`
          : text.slice(0, 90));
      await context.close();
    }
  }

  // 7b. THE ARCHIVES THEMSELVES ANSWER AT THE CAPITOL, WITH THE CENSUS
  //     UNREACHABLE. 7 holds the card code to a stub; this holds the shipped
  //     archives to the ground the card is about, so an archive that stopped
  //     being read (a wrong path, a layer losing its tiles: line) fails here
  //     rather than quietly sending every click to the Census. The names are
  //     what the committed archives hold at the point (decoded 2026-11-10).
  {
    const context = await browser.newContext({ serviceWorkers: "block" });
    const census = [];
    const layers = "municipality,school-district-unified,school-district-elementary,school-district-secondary";
    const page = await booted(context, `${BASE}#point=${POINT}&layers=${layers}`, async (p) => {
      await p.route("**/tigerweb.geo.census.gov/**", (r) => { census.push(r.request().url()); r.abort(); });
    });
    const muni = await cardText(page, "municipality");
    const unified = await cardText(page, "school-district-unified");
    const elementary = await cardText(page, "school-district-elementary");
    const secondary = await cardText(page, "school-district-secondary");
    check("the municipality archive answers at the Capitol with no Census request",
      !muni.error && /Phoenix city/.test(muni.text) && /Incorporated city/.test(muni.text) &&
        census.every((u) => !/Places_CouSub_ConCity_SubMCD/.test(u)),
      `census=${census.length} ${muni.text.slice(0, 90)}`);
    // The Capitol is in an elementary district and a union high school
    // district, so the unified layer answers nothing there and says the
    // elementary card names the district.
    check("the school district archives answer at the Capitol with no Census request",
      !elementary.error && /Phoenix Elementary District/.test(elementary.text) &&
        !secondary.error && /Phoenix Union High School District/.test(secondary.text) &&
        !unified.error && unified.empty && /The School District \(Elementary\) card names it/.test(unified.text) &&
        census.every((u) => !/School\/MapServer/.test(u)),
      `census=${census.length} ${elementary.text.slice(0, 60)} | ${secondary.text.slice(0, 60)} | ${unified.text.slice(0, 60)}`);
    await context.close();
  }

  // 7c. MOST OF ARIZONA IS IN NO CITY OR TOWN, AND THE CARD SAYS SO. Sun
  //     City, a retirement community of about 39,000 people north-west of
  //     Phoenix, is an unincorporated census-designated place, so the
  //     archive answers nothing there and the card must say the point is
  //     outside every city and town and that the county governs it, rather
  //     than name a nearby city or read as a failed lookup. Sun City is also
  //     in the Census's "School District Not Defined" placeholder (it has no
  //     elementary district of its own), so the unified card must say no
  //     district is defined there, read from the shipped archive rather than
  //     a stub. The Census is unreachable, so the archives are what answer.
  {
    const SUN_CITY = "33.59750,-112.27180";
    const context = await browser.newContext({ serviceWorkers: "block" });
    const census = [];
    const page = await booted(context, `${BASE}#point=${SUN_CITY}&layers=municipality,school-district-unified`, async (p) => {
      await p.route("**/tigerweb.geo.census.gov/**", (r) => { census.push(r.request().url()); r.abort(); });
    });
    const muni = await cardText(page, "municipality");
    const school = await cardText(page, "school-district-unified");
    check("a point in Sun City says it is in no city or town and the county governs it",
      !muni.error && muni.empty && /This point is not in any city or town/.test(muni.text) &&
        /the county is the general-purpose local government/.test(muni.text) &&
        census.every((u) => !/Places_CouSub_ConCity_SubMCD/.test(u)),
      `census=${census.length} ${muni.text.slice(0, 120)}`);
    check("the unified archive's placeholder at Sun City reads as no school district",
      !school.error && /No school district defined here/.test(school.text) &&
        !/runs every grade/.test(school.text) &&
        census.every((u) => !/School\/MapServer/.test(u)),
      `census=${census.length} ${school.text.slice(0, 120)}`);
    await context.close();
  }


  // 7d. THE CENSUS'S "SCHOOL DISTRICT NOT DEFINED" RECORD IS NOT LIT, NOT
  //     COMPARABLE AND NOT NAMED ON HOVER (2026-11-11, the fix Illinois's
  //     smoke check 2s holds). The card already says no district is defined
  //     there; this holds the rest of the page to it. The point is
  //     Sun City, which is land in the Census's GEOID 0499997. The census host is refused, so the card answers from the
  //     shipped archive, which still carries the placeholder. The control is
  //     downtown Tucson, in the Tucson Unified District (the Capitol is in an elementary district, so the unified layer answers nothing there), and it keeps the check honest: a pin button that is
  //     never drawn would pass the first half alone.
  //     Both points read off TIGERweb's School layer 0 on 2026-11-11: Sun City answers 0499997 and Tucson 0408800, Tucson Unified District.
  {
    const SCHOOL_PLACEHOLDER = "33.59750,-112.27180";
    const SCHOOL_CONTROL = "32.22170,-110.92650";
    const read = async (pt) => {
      const context = await browser.newContext({ serviceWorkers: "block" });
      const page = await booted(context, `${BASE}#point=${pt}&layers=school-district-unified`, async (p) => {
        await p.route("**/tigerweb.geo.census.gov/**", (r) => r.abort());
      });
      const info = await cardText(page, "school-district-unified");
      await page.waitForTimeout(1000);
      const res = await page.evaluate((n) => {
        const box = document.getElementById("toggle-school-district-unified");
        const block = box && box.closest(".layer-block");
        const s = window[n].layerLoadState("school-district-unified");
        return {
          pin: !!(block && block.querySelector(".pin-parent-btn")),
          lit: !!(s && s.highlight),
          hover: window[n].hoverValueFor("school-district-unified",
            { NAME: "School District Not Defined", GEOID: "0499997" }),
        };
      }, EXPORTS_NAME);
      await context.close();
      return Object.assign({ text: info.text || "", error: info.error }, res);
    };
    const ph = await read(SCHOOL_PLACEHOLDER);
    const ctrl = await read(SCHOOL_CONTROL);
    check(
      'the Census\'s "School District Not Defined" placeholder reads as no school district: not lit, not comparable, not named on hover',
      !ph.error && /No school district defined here/.test(ph.text) && !ph.pin && !ph.lit &&
        ph.hover === "No school district defined" &&
        !ctrl.error && !/No school district defined here/.test(ctrl.text) && ctrl.pin,
      JSON.stringify({ placeholder: { text: ph.text.slice(0, 60), pin: ph.pin, lit: ph.lit, hover: ph.hover },
        control: { text: ctrl.text.slice(0, 60), pin: ctrl.pin } })
    );
  }

  // 7e. THE COUNTY SUBDIVISION ARCHIVE ANSWERS, WITH THE CENSUS
  //     UNREACHABLE. The State Capitol is in Phoenix CCD, Maricopa County
  //     (TIGERweb's layer 1, read 2026-11-27, which the archive is mirrored
  //     from). An archive that stopped being read would send the click to
  //     the Census, which this check refuses.
  {
    for (const [where, point, want] of [
      ["the State Capitol", POINT, [/Phoenix/, /Maricopa County/, /no one is elected from it/]]
    ]) {
      const context = await browser.newContext({ serviceWorkers: "block" });
      const census = [];
      const page = await booted(context, `${BASE}#point=${point}&layers=county-subdivision`, async (p) => {
        await p.route("**/tigerweb.geo.census.gov/**", (r) => { census.push(r.request().url()); r.abort(); });
      });
      const card = await cardText(page, "county-subdivision");
      const text = card.text || "";
      const missing = want.filter((re) => !re.test(text));
      check(`the county subdivision archive answers at ${where} with no Census request`,
        !card.error && missing.length === 0 && census.every((u) => !/Places_CouSub_ConCity_SubMCD/.test(u)),
        `census=${census.length} missing=${missing} ${text.slice(0, 120)}`);
      await context.close();
    }
  }

  // 8. THE ZIP LAYER IS IN-STATE ONLY, AND THIS IS THE CHECK THAT PROVES IT.
  //    A ZCTA carries no STATE field, so this is the one layer here whose
  //    point query cannot be filtered server-side — and over a land border it
  //    does not answer with nothing, it answers with a real neighbouring ZIP.
  //
  //    THE OUT-OF-STATE HALF IS THE ONE THAT DISCRIMINATES. The stub answers
  //    85621 (Nogales, Arizona) whatever point is asked, so a regression that
  //    drops `coverage` shows the block AND renders an Arizona ZIP in Mexico,
  //    which is the harm a reader would see. The in-state half is equally
  //    load-bearing: coverage fails OPEN, so a test that only asserted hiding
  //    would also pass on a layer that had stopped working altogether. Each
  //    half refuses the archive first, so the live path is the one tested.
  //
  //    The negative point is the worksheet's own, in Sonora, Mexico, outside
  //    the state outline, which is what the coverage test reads.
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
          geometry: { rings: [[[-113, 30.5], [-111, 30.5], [-111, 34], [-113, 34], [-113, 30.5]]] }
        }]
      });
    }

    // in state: the layer answers, and answers from the stub
    {
      const context = await browser.newContext({ serviceWorkers: "block" });
      const page = await booted(context, `${BASE}#point=${POINT}&layers=zip-code`, async (p) => {
        await p.route("**/data/app/tiles/zip-code.pmtiles", (r) => r.abort());
        await p.route(`**/${ZCTA}/query**`, (r) =>
          r.fulfill({ status: 200, contentType: "application/json", body: zctaBody("85007") }));
      });
      const info = await cardText(page, "zip-code");
      check("zip-code answers inside Arizona (coverage fails open, so this half matters)",
        !info.error && /85007/.test(info.text || ""),
        (info.text || "").slice(0, 90));
      await context.close();
    }

    // out of state: the layer HIDES, and the stubbed ZIP never renders
    {
      const context = await browser.newContext({ serviceWorkers: "block" });
      const page = await booted(context, `${BASE}#point=${NEGATIVE_POINT}&layers=zip-code`, async (p) => {
        await p.route("**/data/app/tiles/zip-code.pmtiles", (r) => r.abort());
        await p.route(`**/${ZCTA}/query**`, (r) =>
          r.fulfill({ status: 200, contentType: "application/json", body: zctaBody("85621") }));
      });
      const hidden = await page
        .waitForFunction(() => {
          const box = document.getElementById("toggle-zip-code");
          const block = box && box.closest(".layer-block");
          return block && block.hidden === true;
        }, null, { timeout: QUERY_TIMEOUT })
        .then(() => true, () => false);
      const info = await cardText(page, "zip-code");
      const leaked = /85621/.test(info.text || "");
      const stillOn = await page.evaluate(
        (n) => window[n].state.layersOn["zip-code"] === true, EXPORTS_NAME);
      check("zip-code hides outside Arizona rather than naming a ZIP over the line",
        hidden && !leaked && stillOn,
        `hidden=${hidden} leaked=${leaked} layersOn=${stillOn} text=${(info.text || "").slice(0, 90)}`);
      await context.close();
    }
  }

  // 9. THE COUNTY CARD NAMES EACH COUNTY'S SUPERVISORS SEAT BY SEAT FROM THE
  //    SHIPPED FILE (az-county-supervisors.json, through the shared council
  //    card since 2026-12-06). Every name is read from the shipped roster for
  //    the county the shipped county file puts the point in, so the fixture
  //    moves with a rebuild.
  //      - At the Capitol (Maricopa) and Tucson City Hall (Pima): every
  //        supervisor, each seat's district and who elects it, and that the
  //        County Supervisor District layer draws the districts.
  //      - In Flagstaff (Coconino), whose page was read by hand: that it was.
  //      - In Nogales (Santa Cruz), whose districts are not drawn: that the
  //        app does not draw them.
  //      - In Clifton (Greenlee), whose page names no districts: the three
  //        names and no district's voters.
  //      - In Parker (La Paz): nobody, and why.
  {
    const counties = shipped("state-counties.json");
    const roster = shipped("az-county-supervisors.json") || {};
    const TUCSON = "32.22170,-110.92650"; // Tucson City Hall, 255 West Alameda Street
    const drawn = [/Supervisor, District 1/, /elected by District 5/, /11-213/,
      /The County Supervisor District layer draws/, /November 2028/];
    const cases = [
      { name: "the County card at the Capitol names Maricopa County's supervisors, each seat's district, and says the layer draws them",
        point: POINT, want: drawn, reject: [/does not draw/] },
      { name: "the County card at Tucson City Hall names Pima County's supervisors, each seat's district",
        point: TUCSON, want: drawn, reject: [/does not draw/] },
      { name: "Coconino County's card says its page was read once by hand",
        point: "35.19830,-111.65130", want: drawn.concat([/read once by hand in a web browser/]), reject: [] },
      { name: "Santa Cruz County's card says the app does not draw its districts",
        point: "31.34040,-110.93430", want: [/Supervisor, District 1/, /does not draw Santa Cruz County's districts/],
        reject: [/layer draws/] },
      { name: "Greenlee County's card names its three supervisors and no district",
        point: "33.05090,-109.29620", want: [/does not say which district each supervisor holds/],
        reject: [/elected by District/, /District 1/] },
    ];
    for (const c of cases) {
      const at = propsAt(counties, c.point)[0] || {};
      const board = roster[String(at.GEOID)] || { seats: [] };
      const names = board.seats.filter((s) => s.name).map((s) => s.name);
      const context = await browser.newContext({ serviceWorkers: "block" });
      const page = await booted(context, `${BASE}#point=${c.point}&layers=county`);
      const info = await cardText(page, "county");
      const text = info.text || "";
      const missing = c.want.filter((re) => !re.test(text)).concat(names.filter((n) => !text.includes(n)));
      const present = c.reject.filter((re) => re.test(text));
      check(c.name, !info.error && !!at.NAME && text.includes(at.NAME) && names.length >= 3 &&
        missing.length === 0 && present.length === 0,
        `file=${at.NAME} people=${names.length} missing=${missing} unwanted=${present} text=${text.slice(0, 160)}`);
      await context.close();
    }
    {
      const point = "34.15000,-114.28910"; // Parker, La Paz County
      const at = propsAt(counties, point)[0] || {};
      const board = roster[String(at.GEOID)] || { seats: [] };
      const context = await browser.newContext({ serviceWorkers: "block" });
      const page = await booted(context, `${BASE}#point=${point}&layers=county`);
      const info = await cardText(page, "county");
      const text = info.text || "";
      check("La Paz County's card names nobody and says why",
        !info.error && at.NAME === "La Paz County" && text.includes(at.NAME) &&
          board.seats.length > 0 && board.seats.every((s) => s.unnamed) &&
          /offering the domain for sale/.test(text) && !/Supervisor, /.test(text),
        `file=${at.NAME} text=${text.slice(0, 160)}`);
      await context.close();
    }
    // a roster that fails to load leaves the card standing and says so
    const context = await browser.newContext({ serviceWorkers: "block" });
    const page = await booted(context, `${BASE}#point=${POINT}&layers=county`, async (p) => {
      await p.route("**/data/app/az-county-supervisors.json", (r) => r.fulfill({ status: 503, body: "down" }));
    });
    const info = await cardText(page, "county");
    const text = info.text || "";
    check("the County card still names the county, and names nobody, when the supervisors file fails",
      !info.error && /Maricopa County/.test(text) && /did not load, so no name is shown/.test(text) && !/Supervisor, District/.test(text),
      `text=${text.slice(0, 160)}`);
    await context.close();
  }

  // 9b. THE COUNTY SUPERVISOR DISTRICT LAYER DRAWS NINE COUNTIES
  //     (az-supervisor-districts.json, since 2026-12-06). The district at each
  //     point, whose map it is and the supervisor's name are read from the
  //     shipped files, so the fixture moves with a rebuild.
  //       - At the Capitol, in Tucson and in Flagstaff, and at
  //         build_az_supervisor_districts.py's own `inside` points for Navajo
  //         (whose map's licence asks for credit) and Yavapai, the card names
  //         the district and its own supervisor alone, and whose map the line
  //         is drawn from.
  //       - In Nogales (Santa Cruz) and St. Johns (Apache), whose districts are
  //         not drawn, the layer hides and stays on.
  {
    const districts = shipped("az-supervisor-districts.json");
    const roster = shipped("az-county-supervisors.json");
    for (const point of [POINT, "32.22170,-110.92650", "35.19830,-111.65130", "35.98087,-110.64216",
                         "34.32470,-112.85557"]) {
      const hits = propsAt(districts, point);
      const unit = hits[0] || {};
      const board = roster[String(unit.geoid)] || { seats: [] };
      const own = board.seats.filter((s) => s.byWard && s.ward === unit.ward && s.name).map((s) => s.name);
      const others = board.seats.filter((s) => s.byWard && s.ward !== unit.ward && s.name).map((s) => s.name);
      const context = await browser.newContext({ serviceWorkers: "block" });
      const page = await booted(context, `${BASE}#point=${point}&layers=county-supervisor`);
      const info = await cardText(page, "county-supervisor");
      const text = info.text || "";
      check(`the County Supervisor District card at ${point} names ${unit.city || "?"} ${unit.label || "?"} and its own supervisor alone`,
        !info.error && hits.length === 1 && / County$/.test(unit.city || "") && own.length === 1 &&
          own.every((n) => text.includes(n)) && !others.some((n) => text.includes(n)) &&
          text.includes(unit.label) && !!unit.drawnFrom && text.includes(unit.drawnFrom) &&
          /drawn here to within 4 metres/.test(text),
        `unit=${unit.city} ${unit.label} own=${own} text=${text.slice(0, 200)}`);
      await context.close();
    }
    for (const [where, point] of [["in Nogales, in Santa Cruz County, whose districts are not drawn", "31.34040,-110.93430"],
                                  ["in St. Johns, in Apache County, whose districts are not drawn", "34.50580,-109.36090"]]) {
      const context = await browser.newContext({ serviceWorkers: "block" });
      const page = await booted(context, `${BASE}#point=${point}&layers=county-supervisor`);
      const hidden = await page
        .waitForFunction(() => {
          const box = document.getElementById("toggle-county-supervisor");
          const block = box && box.closest(".layer-block");
          return block && block.hidden === true;
        }, null, { timeout: QUERY_TIMEOUT })
        .then(() => true, () => false);
      const stillOn = await page.evaluate(
        (n) => window[n].state.layersOn["county-supervisor"] === true, EXPORTS_NAME);
      check(`the County Supervisor District layer hides ${where}`,
        hidden && stillOn && propsAt(districts, point).length === 0,
        `hidden=${hidden} layersOn=${stillOn}`);
      await context.close();
    }
  }

  // 10. TRIBAL GOVERNMENT. The nation, its seat and the land expected are
  //     read from the shipped file at the point, so a rebuild moves the
  //     expectation with the file; what is asserted is that each card agrees
  //     with it.
  //       - The Navajo Nation Reservation names the nation, its seat and the
  //         land, links the nation's own site, lists the chapters the Census
  //         draws on it, and names the whole council from the councils file;
  //         when that file fails the card still names the nation and names
  //         nobody on its council.
  //       - The Arizona part of the Zuni Reservation names a nation seated in
  //         New Mexico and links its site, which the Bureau of Indian Affairs
  //         writes as a bare host ("www.ashiwi.org") and the card links only
  //         because the builder gives it the http scheme.
  //       - The Arizona part of the Fort Yuma Indian Reservation names a
  //         nation seated in California.
  //       - The Hopi Reservation links no official site, because the Bureau
  //         lists none, and names the council its own page lists, which leaves
  //         out one of the 22 village representatives; by Adam's ruling of
  //         2026-11-13 ("carry") a council missing one seat is carried, and
  //         the card says which seat is not named.
  //       - The Capitol is on no tribal land, and the card says so in the
  //         layer's own words.
  //     Each point is the pole of inaccessibility of the largest part of the
  //     piece inside this app's state outline, as the shipped files draw them
  //     (shapely polylabel, 2026-11-12): 53.9 km, 2.5 km, 676 m and 26.3 km
  //     from its edge.
  {
    const areas = shipped("tribal-areas.json");
    const councils = shipped("tribal-councils.json");
    const NAVAJO = "36.39695,-109.64718";
    const ZUNI = "34.63709,-109.57341";
    const FORT_YUMA = "32.72748,-114.60215";
    const HOPI = "35.77627,-110.64097";
    const fieldsOf = (page) => page.$$eval("#card-tribal-government .card-field",
      (els) => els.map((e) => ({
        label: ((e.querySelector(".card-field-label") || {}).textContent || "").trim(),
        value: ((e.querySelector(".card-field-value") || {}).textContent || "").trim()
      })));
    const at = async (pt, routeFn) => {
      const context = await browser.newContext({ serviceWorkers: "block" });
      const page = await booted(context, `${BASE}#point=${pt}&layers=tribal-government`, routeFn);
      const card = await cardText(page, "tribal-government");
      const fields = await fieldsOf(page);
      // The "(official)" link is the card's footer, a sibling of the card body,
      // so cardText() never sees it; read it from the footer itself.
      const link = await page.evaluate(() => {
        const el = document.getElementById("card-tribal-government");
        const block = el && el.closest(".layer-block");
        const a = block && block.querySelector(".card-footer-link");
        return a ? { text: a.textContent.trim(), href: a.getAttribute("href") || "" } : { text: "", href: "" };
      });
      await context.close();
      return { text: card.text || "", error: card.error, link,
               by: (l) => (fields.find((f) => f.label === l) || {}).value || "" };
    };

    {
      const land = propsAt(areas, NAVAJO);
      const p = land[0] || {};
      const council = (councils[p.aiannh] || {}).roster || [];
      const c = await at(NAVAJO);
      check("the Navajo Nation Reservation names the nation, its seat and the land, links its site, lists its chapters, and names its whole council",
        land.length === 1 && !c.error &&
          c.by("Tribal government") === p.nation && p.nation === "Navajo Nation, Arizona, New Mexico & Utah" &&
          c.by("Seat of government") === "Window Rock, AZ" &&
          c.by("Land") === "Navajo Nation Reservation" &&
          !!p.url && c.link.text === p.nation + " (official)" && c.link.href === p.url &&
          (p.districts || []).length > 0 && c.by("Districts drawn here") === p.districtsNote &&
          council.length > 0 && council.every((m) => c.text.includes(m.name)) &&
          c.text.includes("From the nation's own council page") &&
          c.text.includes("Where these names come from") && !c.by("Why no names"),
        `land here=${land.length} link=${JSON.stringify(c.link)} why=${JSON.stringify(c.by("Why no names").slice(0, 80))}`);
    }

    {
      const p = propsAt(areas, NAVAJO)[0] || {};
      const council = (councils[p.aiannh] || {}).roster || [];
      const c = await at(NAVAJO, async (pg) => {
        await pg.route("**/data/app/tribal-councils.json", (r) => r.fulfill({ status: 503, body: "down" }));
      });
      const named = council.filter((m) => c.text.includes(m.name)).map((m) => m.name);
      check("the Tribal Government card still names the nation, and names nobody on its council, when the councils file fails",
        !c.error && c.by("Tribal government") === "Navajo Nation, Arizona, New Mexico & Utah" &&
          council.length > 0 && named.length === 0,
        `named=${named.slice(0, 2)} ${JSON.stringify(c.text.slice(0, 160))}`);
    }

    {
      const land = propsAt(areas, ZUNI);
      const p = land[0] || {};
      const c = await at(ZUNI);
      check("the Arizona part of the Zuni Reservation names a nation seated in New Mexico and links the site the Bureau writes as a bare host",
        land.length === 1 && !c.error &&
          c.by("Tribal government") === "Zuni Tribe of the Zuni Reservation, New Mexico" &&
          c.by("Seat of government") === "Zuni, NM" &&
          c.by("Land") === "Zuni Reservation" && p.shareInState < 1 &&
          p.url === "http://www.ashiwi.org" && c.link.href === "http://www.ashiwi.org",
        `land here=${land.length} link=${JSON.stringify(c.link)} ${JSON.stringify(c.text.slice(0, 200))}`);
    }

    {
      const land = propsAt(areas, FORT_YUMA);
      const p = land[0] || {};
      const c = await at(FORT_YUMA);
      check("the Arizona part of the Fort Yuma Indian Reservation names a nation seated in California",
        land.length === 1 && !c.error &&
          c.by("Tribal government") === "Quechan Tribe of the Fort Yuma Indian Reservation, California & Arizona" &&
          c.by("Seat of government") === "Winterhaven, CA" &&
          c.by("Land") === "Fort Yuma Indian Reservation" && p.shareInState < 1,
        `land here=${land.length} ${JSON.stringify(c.text.slice(0, 200))}`);
    }

    {
      const land = propsAt(areas, HOPI);
      const p = land[0] || {};
      const council = (councils[p.aiannh] || {}).roster || [];
      const c = await at(HOPI);
      check("the Hopi Reservation links no official site, because the Bureau lists none, names the council its page lists, and says one representative is not named",
        land.length === 1 && !c.error && p.url === null &&
          c.by("Tribal government") === "Hopi Tribe of Arizona" &&
          council.length === 26 && council.every((m) => c.text.includes(m.name)) &&
          c.text.includes("of whom it names 21, so one representative is not named here.") &&
          !c.by("Why no names") && c.link.text === "" && !c.text.includes("(official)"),
        `land here=${land.length} council=${council.length} link=${JSON.stringify(c.link)} ${JSON.stringify(c.text.slice(0, 200))}`);
    }

    {
      const off = await at(POINT);
      check("a point off tribal land is told so in the layer's own words",
        propsAt(areas, POINT).length === 0 &&
          off.text.indexOf("not on tribal land") !== -1 && off.text.indexOf("28 tribal areas") !== -1,
        JSON.stringify(off.text.slice(0, 120)));
    }
  }
  // 11. THE 31 CITIES AND TOWNS OF 25,000 PEOPLE OR MORE NAME THEIR MAYOR
  //     AND COUNCIL, AND SIX CITIES' COUNCIL DISTRICTS ARE DRAWN
  //     (az-city-councils.json and az-city-wards.json, since 2026-11-28).
  //     The district at each point and every name are read from the shipped
  //     files, so the fixture moves with a rebuild. Each city point is the
  //     Census's internal point of the place (TIGERweb, read 2026-11-28);
  //     each district point is one az/scripts/build_az_city_wards.py holds
  //     inside its district.
  //       - The City card at the State Capitol names Phoenix's mayor and all
  //         8 district members and says the City Council District layer
  //         draws its districts; in Tucson it names all 7, says the whole
  //         city elects each ward's member and says nothing about districts;
  //         in Gilbert it names all 7 and says the page was read once by
  //         hand; in Chandler it names all 7, elected by the whole city; in
  //         Sahuarita it names 6 and says one seat is not named.
  //       - The district card in each of the six drawn cities names the
  //         district's own member alone and says the whole city elects the
  //         mayor.
  //       - At a county island inside Glendale's outer line, in Tucson and in
  //         Chandler no district is drawn, and the card says which cities it
  //         draws.
  {
    const wards = shipped("az-city-wards.json");
    const councils = shipped("az-city-councils.json");
    const TUCSON = "32.15283,-110.87075";
    const GILBERT = "33.31300,-111.74242";
    const CHANDLER = "33.28277,-111.85182";
    const SAHUARITA = "31.93224,-110.96540";
    const namesOf = (rec) => (rec || { seats: [] }).seats.filter((s) => s.name).map((s) => s.name);
    const cities = [
      { point: POINT, geoid: "0455000", word: "Phoenix", count: 9,
        want: [/The City Council District layer draws Phoenix's districts/, /Council, District 7/,
          /elected by District 7/],
        reject: [/read once by hand/, /does not draw/, /Seats not named/, /Not named here/] },
      { point: TUCSON, geoid: "0477000", word: "Tucson", count: 7,
        want: [/Council, Ward 2/, /elected by the whole city/, /elected at large in the general election/],
        reject: [/read once by hand/, /City Council District layer draws/, /does not draw/,
          /Which ward/, /Not named here/] },
      { point: GILBERT, geoid: "0427400", word: "Gilbert", count: 7,
        want: [/read once by hand in a web browser/, /Council, At large/],
        reject: [/City Council District layer draws/, /does not draw/, /Which/, /Not named here/] },
      { point: CHANDLER, geoid: "0412000", word: "Chandler", count: 7,
        want: [/Council, At large/, /Vice Mayor/, /elected by the whole city/],
        reject: [/read once by hand/, /City Council District layer draws/, /Which/, /Not named here/] },
      { point: SAHUARITA, geoid: "0462140", word: "Sahuarita", count: 6,
        want: [/Seats not named/, /That is 1 of the 7 seats/],
        reject: [/read once by hand/, /City Council District layer draws/, /Which/, /Not named here/] }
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

    const MAYOR = "The mayor. The City card names the mayor.";
    const cases = [
      { point: "33.73343,-112.16262", geoid: "0455000", label: "District 1", word: "Phoenix" },
      { point: "33.44477,-111.79664", geoid: "0446000", label: "District 1", word: "Mesa" },
      { point: "33.57267,-112.18598", geoid: "0427820", label: "Barrel District", word: "Glendale" },
      { point: "33.58576,-112.21593", geoid: "0454050", label: "District 5", word: "Peoria" },
      { point: "33.72543,-112.44482", geoid: "0471510", label: "District 1", word: "Surprise" },
      { point: "33.41070,-112.65154", geoid: "0407940", label: "District 1", word: "Buckeye" }
    ];
    for (const c of cases) {
      const rec = councils[c.geoid] || { seats: [] };
      const hits = propsAt(wards, c.point);
      const unit = hits[0] || {};
      const mine = rec.seats.filter((s) => s.byWard && s.ward === unit.ward);
      const own = mine.filter((s) => s.name).map((s) => s.name);
      const others = rec.seats.filter((s) => !(s.byWard && s.ward === unit.ward) && s.name)
        .map((s) => s.name).filter((n) => !String(rec.how || "").includes(n));
      const context = await browser.newContext({ serviceWorkers: "block" });
      const page = await booted(context, `${BASE}#point=${c.point}&layers=city-ward`);
      const info = await cardText(page, "city-ward");
      const text = (info.text || "").replace(/\s+/g, " ");
      check(`the City Council District card in ${c.word} names ${unit.label || "?"} and its own member alone`,
        !info.error && hits.length === 1 && unit.label === c.label && unit.geoid === c.geoid &&
          mine.length === 1 && own.length === 1 &&
          own.every((n) => text.includes(n)) && !others.some((n) => text.includes(n)) &&
          text.includes(MAYOR) &&
          !!unit.drawnFrom && unit.drawnFrom.includes(c.word) && text.includes(unit.drawnFrom),
        `unit=${unit.label} own=${own} text=${text.slice(0, 200)}`);
      await context.close();
    }

    for (const [where, point] of [
      ["a county island inside Glendale's outer line", "33.52229,-112.33565"],
      ["Tucson", TUCSON], ["Chandler", CHANDLER]
    ]) {
      const context = await browser.newContext({ serviceWorkers: "block" });
      const page = await booted(context, `${BASE}#point=${point}&layers=city-ward`);
      const none = await cardText(page, "city-ward");
      check(`a point in ${where} is in no drawn district, and the card says which cities it draws`,
        propsAt(wards, point).length === 0 && !none.error &&
          /not in a council district this map draws/.test(none.text || "") &&
          /6 Arizona cities/.test(none.text || ""),
        (none.text || "").slice(0, 160));
      await context.close();
    }
  }

  // 12. Voting Precinct, drawn county by county from each county's own map:
  //       - In Tucson the card names the Pima precinct the shipped file puts
  //         there, by number (Pima names none), whose map it is and the date
  //         the county last edited that precinct.
  //       - In Casa Grande, Pinal County, no precinct is drawn, and the card
  //         says which counties the map draws and that no map was found for
  //         Pinal.
  {
    const precincts = shipped("az-precincts.json");
    const TUCSON = "32.22170,-110.92650"; // Tucson City Hall, 255 West Alameda Street, Pima County
    // measured 2026-11-29: inside Pinal County's outline in state-counties.json, 36 km from its edge
    const CASA_GRANDE = "32.87950,-111.75740";
    const hits = propsAt(precincts, TUCSON);
    const unit = hits[0] || {};
    let context = await browser.newContext({ serviceWorkers: "block" });
    let page = await booted(context, `${BASE}#point=${TUCSON}&layers=voting-precinct`);
    const info = await cardText(page, "voting-precinct");
    const text = (info.text || "").replace(/\s+/g, " ");
    check("the Voting Precinct card in Tucson names the Pima precinct the shipped file puts there",
      !info.error && hits.length === 1 && unit.countyFips === "04019" && !!unit.number &&
        text.includes("Precinct " + unit.number) && /Pima County's open data/.test(text) &&
        /The county last edited this precinct's line on/.test(text) && /No one to public office/.test(text),
      `unit=${unit.key} text=${text.slice(0, 200)}`);
    await context.close();
    context = await browser.newContext({ serviceWorkers: "block" });
    page = await booted(context, `${BASE}#point=${CASA_GRANDE}&layers=voting-precinct`);
    const none = await cardText(page, "voting-precinct");
    check("a point in Casa Grande, Pinal County, is in no drawn precinct, and the card says which counties the map draws",
      propsAt(precincts, CASA_GRANDE).length === 0 && !none.error &&
        /in no precinct this map draws/.test(none.text || "") &&
        /10 of Arizona's 15 counties/.test(none.text || "") && /Pinal/.test(none.text || ""),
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
