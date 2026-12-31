// Headless boot + behaviour smoke test, run in CI on every pull request
// (.github/workflows/smoke-test.yml). Serves the real index.html and drives it
// in Chromium via Playwright — the check the README's "Validation" section
// describes and that OPTIMIZATION_PLAYBOOK item 5 asked to actually commit.
//
// It deliberately depends only on the app shell (Leaflet from its CDN) and the
// same-origin data/app/*.json files — never on the live district APIs, which
// are flaky/blocked in CI. The four same-origin anchors (County, U.S. House,
// Texas Senate and House) are the deterministic ground truth,
// and every live service a check needs is stubbed.
//
// Run locally against a static server:
//     python3 -m http.server 8000 &
//     npm install playwright && BASE_URL=http://localhost:8000/tx/ node tx/scripts/smoke_test.mjs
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
const POINT = "30.27467,-97.74035"; // Texas State Capitol, 1100 Congress Avenue, Austin, Travis County
const OFFLINE = ["county", "us-house", "tx-senate", "tx-house", "tx-court-of-appeals"];
const EXPECT_DISTRICT = { "county": "Travis County", "us-house": "37", "tx-senate": "14", "tx-house": "49", "tx-court-of-appeals": "3rd Court of Appeals District" };
const NEGATIVE_POINT = "28.50000,-101.50000"; // The Coahuila desert in Mexico, about 60 km south of the Rio Grande opposite Del Rio — outside Texas and outside every other instance in the fleet, and inside permalink_gate so the app answers the click and every shipped layer correctly returns nothing. Measured 2026-11-11: TIGERweb's state layer places it in no state (controls: the State Capitol returns Texas, and a point in Chihuahua returns no state), none of the state's shipped boundary files contains it, and no outline in fleet-outlines.json does. IT IS IN ANOTHER COUNTRY, SO NO NEIGHBOUR'S GO-LIVE MOVES IT.
const APP_NAME = "districtry Texas";
const EXPECT_LAYERS = 18;
// ==== GENERATED:END smoke-config ====
// Instance constants this file owns (the worksheet emits the block above).
const EXPORTS_NAME = "TexasExplorer";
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
  geometry: { type: "Point", coordinates: [-97.74035, 30.27467] },
  properties: {
    // the typed number: an answer without it shows the street instead of
    // a row (ENGINE geocoder-search runAddressSearch)
    housenumber: "16",
    street: "W Jones St",
    city: "Capital City",
    state: "Texas",
    postcode: "00000"
  }
};
// Contract stubs (their consuming checks are reference-fork scenarios,
// dropped from this instance's body):
const GAP_PROBE = { county: "statewide", label: "Statewide", lat: 30.27467, lng: -97.74035 };
const MOVE_POINT = { lat: 0, lng: 0, district: "0" };
const STRAGGLER_FILE = "data/app/state-counties.json";
const STRAGGLER_POINT = "0,0";
// Layers expected to HIDE (not merely report no district) at NEGATIVE_POINT.
// None of the four anchors declares a coverage() test, so none hide — they
// all take the honest "no district here" branch instead.
const NEGATIVE_HIDDEN = [];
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
  //     THREE OF TEXAS'S FOUR NEIGHBOURS ARE LIVE WHOLE-STATE APPS:
  //     Oklahoma, Arkansas and Louisiana. A click at each state's capitol
  //     must open that app, and Chicago proves the file is read beyond the
  //     neighbours. Each point was measured against fleet-outlines.json on
  //     2026-11-11 to sit inside its app's outline. This instance answers its
  //     own side from the state outline the wash retained, with no fetch.
  //
  //     A CLICK IN NEW MEXICO IS DELIBERATELY NOT A CASE. It is not served
  //     today, so a click there stays here; but the fleet is meant to reach
  //     every state, and a "stays here" case there would start failing the
  //     day New Mexico goes live, in a change that is about another state.
  //     The negative point, in Mexico, carries that half instead (1a2-ii).
  {
    const cases = [
      { name: "the Oklahoma State Capitol", lat: 35.4923, lng: -97.5033, want: "https://districtry.com/ok/" },
      { name: "the Arkansas State Capitol", lat: 34.7466, lng: -92.2890, want: "https://districtry.com/ar/" },
      { name: "the Louisiana State Capitol", lat: 30.4571, lng: -91.1874, want: "https://districtry.com/la/" },
      { name: "Chicago", lat: 41.8825, lng: -87.6285, want: "https://districtry.com/il/" },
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
      check(`a click on ${c.name} from Texas opens ${c.want} with the point`, !!went, went || page.url());
      await context.close();
    }
  }

  // 1a2-ii. The half that keeps 1a2 honest: the negative point, in
  //     Coahuila, Mexico, about 60 km south of the Rio Grande, is outside
  //     every outline in the fleet, so the click must stay HERE. A route to a sibling would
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
    check("a click in Coahuila, Mexico, outside every app's outline, stays in this app",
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

  // 1c. A DISTRICT BY NAME, answered from this app's own index of its U.S.
  //     House, Senate and House districts (scripts/build_district_search.py
  //     --national), with the state named as a reader in another app would
  //     name it, so the words every app hands over (#q=) resolve here alone.
  //     The district is selected, its layer comes on and its card names it,
  //     and the geocoder is never asked.
  {
    const context = await browser.newContext({ serviceWorkers: "block" });
    let geocoderCalls = 0;
    const page = await booted(context, `${BASE}#q=${encodeURIComponent("Texas Senate District 14")}`, async (p) => {
      await p.route("**/photon.komoot.io/**", (route) => {
        geocoderCalls += 1;
        route.fulfill({ status: 200, contentType: "application/json", body: JSON.stringify({ type: "FeatureCollection", features: [] }) });
      });
    });
    await page
      .waitForFunction(() => [...document.querySelectorAll(".card-id-pill")].some((e) => /District 14\b/.test(e.textContent)),
        null, { timeout: QUERY_TIMEOUT })
      .catch(() => {});
    const found = await page.evaluate(() => ({
      status: (document.getElementById("geo-status").textContent || "").trim(),
      on: !!(document.getElementById("toggle-tx-senate") || {}).checked,
      pills: [...document.querySelectorAll(".card-id-pill")].map((e) => e.textContent).filter(Boolean),
    }));
    check("a Senate district named with its state is selected and its layer turned on",
      /^Selected: State Senate District 14 \(/.test(found.status) && found.on, `status=${found.status.slice(0, 70)} on=${found.on}`);
    check("the searched Senate district's card names that district", found.pills.some((t) => /District 14\b/.test(t)),
      JSON.stringify(found.pills));
    check("a district name is never sent to the search geocoder", geocoderCalls === 0, `${geocoderCalls} Photon request(s)`);
    await context.close();
  }
  // ...and a city council district by its city and its own label, from the
  // ward file the City Council District layer draws (since 2026-12-03)
  {
    const context = await browser.newContext({ serviceWorkers: "block" });
    const page = await booted(context, `${BASE}#q=${encodeURIComponent("Austin District 2")}`);
    await page
      .waitForFunction(() => /^Selected: /.test(document.getElementById("geo-status").textContent || ""), null, { timeout: QUERY_TIMEOUT })
      .catch(() => {});
    const found = await page.evaluate(() => ({
      status: (document.getElementById("geo-status").textContent || "").trim(),
      on: !!(document.getElementById("toggle-city-ward") || {}).checked,
    }));
    check("a city council district named by its city is selected and its layer turned on",
      /^Selected: Austin District 2 \(City Council District\)/.test(found.status) && found.on,
      `status=${found.status.slice(0, 70)} on=${found.on}`);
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
    //     holds: the name, the party where the roster carries one (the Texas
    //     House prints no party for anyone, so its roster carries none and its
    //     card claims none), the office and, where the chamber prints one, the
    //     member's e-mail address, which must open as a mailto link.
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
    const memberOk = (m, text, dom, needParty) =>
      !!m.name && text.includes(m.name) &&
      (needParty ? !!m.party && text.toLowerCase().includes(String(m.party).toLowerCase())
        : !m.party && !/\b(Republican|Democrat(ic)?)\b/.test(text)) &&
      !!(m.capitolOffice || [])[0] && dom.all.includes(m.capitolOffice[0]) &&
      (!m.email || dom.mailto.includes(String(m.email).toLowerCase()));
    for (const [id, file, who, needParty] of [
      ["us-house", "congress-roster.json", "representative", true],
      ["tx-senate", "tx-senate-members.json", "senator", true],
      ["tx-house", "tx-house-members.json", "representative", false],
    ]) {
      const rec = shipped(file)[EXPECT_DISTRICT[id]] || {};
      const info = await cardText(page, id);
      const dom = await cardDom(id);
      // A seat the chamber's member list marks vacant (Senate 14 on
      // 2026-12-30) must say so in the chamber's words and name nobody else.
      if (rec.vacant) {
        const others = Object.values(shipped(file)).filter((r) => r.name && info.text.includes(r.name));
        check(`${id} says District ${EXPECT_DISTRICT[id]} is vacant, in the chamber's own words, and names nobody`,
          !info.error && /\bVacant\b/.test(info.text) && !!rec.vacantWhy && info.text.includes(rec.vacantWhy) && others.length === 0,
          `others=${others.slice(0, 2).map((r) => r.name)} ${info.text.slice(0, 140)}`);
        continue;
      }
      check(`${id} card names the ${who}, ${needParty ? "the party" : "no party"} and the office${rec.email ? ", and the e-mail address opens as a mailto link" : ""}`,
        !info.error && memberOk(rec, info.text, dom, needParty),
        `name=${rec.name} mailto=${JSON.stringify(dom.mailto)} ${info.text.slice(0, 90)}`);
    }
    await context.close();
  }

  // 2a2. A ROSTER THAT FAILS TO LOAD NAMES NOBODY, while the district still
  //     classifies: the chamber factory degrades to the district number and
  //     the chamber's own member list rather than inventing a name.
  {
    const id = "tx-house";
    const rec = shipped("tx-house-members.json")[EXPECT_DISTRICT[id]] || {};
    const context = await browser.newContext({ serviceWorkers: "block" });
    const page = await booted(context, `${BASE}#point=${POINT}&layers=${id}`, async (p) => {
      await p.route("**/data/app/tx-house-members.json", (r) => r.fulfill({ status: 503, body: "down" }));
    });
    const info = await cardText(page, id);
    const text = info.text || "";
    check("tx-house still classifies and names nobody when its roster fails",
      !info.error && new RegExp(`District ${EXPECT_DISTRICT[id]}\\b`).test(text) &&
        !!rec.name && !text.includes(rec.name),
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
  //    fire-station is 4,816 points in Texas's envelope (measured
  //    2026-11-11), well over the 2,000-record cap the service reports as
  //    HTTP 200 + exceededTransferLimit rather than an error, so here the
  //    pager is what puts most of the state's stations on the map at all. A
  //    loader that lost it would drop thousands of real stations while the
  //    nearest-3 card looked correct near whichever stations page one held. The source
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
      attributes: { NAME: `FAR STATION ${i}`, ADDRESS: "1 Far Rd", CITY: "Amarillo", STATE: "TX", ZIPCODE: "79101" },
      geometry: { x: -101.8313, y: 35.2220 },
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
                              CITY: "Austin", STATE: "TX", ZIPCODE: "78701" },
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
      /Austin, TX/.test(text), text.slice(0, 140));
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
  //    (a) The City card states the kind the Census records for an
  //        incorporated city or town, and an affix the card does not know
  //        produces NO type row rather than an improvised one.
  //    (b) A place the Census records as an inactive government (Mustang
  //        town, in Navarro County, measured 2026-11-11) says the county
  //        governs there rather than calling it a local government.
  //    (c) The school district card names the district.
  //    A point outside every city is held in 7c instead, against the shipped
  //    archive, because an empty stub answer is not what the service sends.
  {
    // a ring around the State Capitol, the point every case selects
    const RING = [[-98.0, 30.0], [-97.5, 30.0], [-97.5, 30.5], [-98.0, 30.5], [-98.0, 30.0]];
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
        // Lockhart and Woodloch are under 25,000, so the card names nobody
        // (section 12 holds the 119 that it names)
        props: { GEOID: "4843240", NAME: "Lockhart city", BASENAME: "Lockhart", STATE: "48", LSADC: "25", FUNCSTAT: "A" },
        want: [/Lockhart city/, /Incorporated city — a general-purpose local government over this point, alongside the county/, LOCAL, /this city is not one of them/],
        reject: [/inactive government/]
      },
      {
        name: "a town names itself an incorporated town",
        layer: "municipality", service: PLACES,
        props: { GEOID: "4880144", NAME: "Woodloch town", BASENAME: "Woodloch", STATE: "48", LSADC: "43", FUNCSTAT: "A" },
        want: [/Woodloch town/, /Incorporated town — a general-purpose local government/, LOCAL, /this town is not one of them/],
        reject: [/Incorporated city/]
      },
      {
        name: "an inactive town says the county governs there",
        layer: "municipality", service: PLACES,
        props: { GEOID: "4850184", NAME: "Mustang town", BASENAME: "Mustang", STATE: "48", LSADC: "43", FUNCSTAT: "I" },
        want: [/Mustang town/, /inactive government/, /The county governs here/],
        reject: [/a general-purpose local government over this point/]
      },
      {
        name: "an affix the card does not carry prints NO type row",
        layer: "municipality", service: PLACES,
        props: { GEOID: "4899999", NAME: "Nowhere borough", BASENAME: "Nowhere", STATE: "48", LSADC: "21", FUNCSTAT: "A" },
        want: [/Nowhere borough/],
        reject: [/local government over this point/]
      },
      {
        name: "the school district card names the district",
        layer: "school-district-unified", service: "School/MapServer/0",
        props: { GEOID: "4808940", NAME: "Austin Independent School District", STATE: "48" },
        want: [/Austin Independent School District/],
        reject: []
      },
      {
        name: "a census county division names itself and its county and says no one is elected from it",
        layer: "county-subdivision", service: COUSUB,
        props: { GEOID: "4845390165", NAME: "Austin CCD", BASENAME: "Austin", STATE: "48", COUNTY: "453", LSADC: "22", FUNCSTAT: "S" },
        want: [/Austin/, /Travis County/, /no one is elected from it/, /no township governments/, /outside a city, town or village the county governs/],
        reject: [/Austin CCD/]
      },
      {
        name: "a subdivision the Census records as nonfunctioning says so",
        layer: "county-subdivision", service: COUSUB,
        props: { GEOID: "4845390165", NAME: "Austin CCD", BASENAME: "Austin", STATE: "48", COUNTY: "453", LSADC: "22", FUNCSTAT: "N" },
        want: [/Austin/, /no functioning government/],
        reject: [/draws/]
      },
      {
        name: "a status code the card does not carry prints NO government row",
        layer: "county-subdivision", service: COUSUB,
        props: { GEOID: "4845390165", NAME: "Austin CCD", BASENAME: "Austin", STATE: "48", COUNTY: "453", LSADC: "22", FUNCSTAT: "A" },
        want: [/Austin/, /Travis County/],
        reject: [/Government/]
      }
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

  // 7b. THE ARCHIVES THEMSELVES ANSWER, WITH THE CENSUS UNREACHABLE. 7 holds
  //     the card code to a stub; this holds the shipped archives to the
  //     ground the cards are about, so an archive that stopped being read (a
  //     wrong path, a layer losing its tiles: line) fails here rather than
  //     quietly sending every click to the Census. Two places:
  //
  //     - the Capitol, in Austin and in the Austin Independent School
  //       District;
  //     - Vysehrad, in Lavaca County, the one ground in Texas TIGER splits
  //       into an elementary and a secondary district and no unified one
  //       (measured 2026-11-11, both at TIGER's own interior point
  //       29.43819,-97.02503), so a reader there must be told both districts
  //       and no unified one.
  {
    const context = await browser.newContext({ serviceWorkers: "block" });
    const census = [];
    const page = await booted(context, `${BASE}#point=${POINT}&layers=municipality,school-district-unified`, async (p) => {
      await p.route("**/tigerweb.geo.census.gov/**", (r) => { census.push(r.request().url()); r.abort(); });
    });
    const muni = await cardText(page, "municipality");
    const school = await cardText(page, "school-district-unified");
    check("the municipality archive answers at the Capitol with no Census request",
      !muni.error && /Austin city/.test(muni.text) && /Incorporated city/.test(muni.text) &&
        census.every((u) => !/Places_CouSub_ConCity_SubMCD/.test(u)),
      `census=${census.length} ${muni.text.slice(0, 90)}`);
    check("the school district archive answers at the Capitol with no Census request",
      !school.error && /Austin Independent School District/.test(school.text) &&
        census.every((u) => !/School\/MapServer/.test(u)),
      `census=${census.length} ${school.text.slice(0, 90)}`);
    await context.close();
  }
  {
    const VYSEHRAD = "29.43819,-97.02503";
    const ids = ["school-district-unified", "school-district-elementary", "school-district-secondary"];
    const context = await browser.newContext({ serviceWorkers: "block" });
    const census = [];
    const page = await booted(context, `${BASE}#point=${VYSEHRAD}&layers=${ids.join(",")}`, async (p) => {
      await p.route("**/tigerweb.geo.census.gov/**", (r) => { census.push(r.request().url()); r.abort(); });
    });
    const unified = await cardText(page, ids[0]);
    const elementary = await cardText(page, ids[1]);
    const secondary = await cardText(page, ids[2]);
    check("at Vysehrad the archives answer an elementary and a secondary district and no unified one",
      !unified.error && unified.empty &&
        !elementary.error && /Vysehrad Independent School District/.test(elementary.text) &&
        !secondary.error && /Hallettsville Independent School District/.test(secondary.text) &&
        census.every((u) => !/School\/MapServer/.test(u)),
      `census=${census.length} unified=${unified.text.slice(0, 60)} | elementary=${elementary.text.slice(0, 60)} | secondary=${secondary.text.slice(0, 60)}`);
    await context.close();
  }

  // 7c. MOST OF TEXAS IS IN NO CITY, AND THE CARD SAYS SO. Panther Junction,
  //     the park headquarters in Big Bend National Park, is outside every
  //     incorporated place, so the archive answers nothing there and the card
  //     must say the point is outside every city, town or village and that
  //     the county governs it, rather than name a nearby place or read as a
  //     failed lookup. The Census is unreachable, so the archive is what
  //     answers.
  {
    const PANTHER_JUNCTION = "29.32740,-103.20610";
    const context = await browser.newContext({ serviceWorkers: "block" });
    const census = [];
    const page = await booted(context, `${BASE}#point=${PANTHER_JUNCTION}&layers=municipality`, async (p) => {
      await p.route("**/tigerweb.geo.census.gov/**", (r) => { census.push(r.request().url()); r.abort(); });
    });
    const muni = await cardText(page, "municipality");
    check("a point in Big Bend National Park says it is in no city and the county governs it",
      !muni.error && muni.empty && /This point is not in any city, town or village/.test(muni.text) &&
        /the county is the general-purpose local government/.test(muni.text) &&
        census.every((u) => !/Places_CouSub_ConCity_SubMCD/.test(u)),
      `census=${census.length} ${muni.text.slice(0, 120)}`);
    await context.close();
  }


  // 7e. THE COUNTY SUBDIVISION ARCHIVE ANSWERS, WITH THE CENSUS
  //     UNREACHABLE. The State Capitol is in Austin CCD, Travis County
  //     (TIGERweb's layer 1, read 2026-11-27, which the archive is mirrored
  //     from). An archive that stopped being read would send the click to
  //     the Census, which this check refuses.
  {
    for (const [where, point, want] of [
      ["the State Capitol", POINT, [/Austin/, /Travis County/, /no one is elected from it/]]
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
  //    88220 (Carlsbad, New Mexico) whatever point is asked, so a regression
  //    that drops `coverage` shows the block AND renders a New Mexico ZIP at
  //    a point in Mexico, which is the harm a reader would see. The in-state
  //    half is equally load-bearing: coverage fails OPEN, so a test that only
  //    asserted hiding would also pass on a layer that had stopped working
  //    altogether. Each half refuses the archive first, so the live path is
  //    the one tested.
  //
  //    The negative point is the worksheet's own, in Coahuila, Mexico,
  //    outside the state outline, which is what the coverage test reads.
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
          geometry: { rings: [[[-102, 28], [-97, 28], [-97, 31], [-102, 31], [-102, 28]]] }
        }]
      });
    }

    // in state: the layer answers, and answers from the stub
    {
      const context = await browser.newContext({ serviceWorkers: "block" });
      const page = await booted(context, `${BASE}#point=${POINT}&layers=zip-code`, async (p) => {
        await p.route("**/data/app/tiles/zip-code.pmtiles", (r) => r.abort());
        await p.route(`**/${ZCTA}/query**`, (r) =>
          r.fulfill({ status: 200, contentType: "application/json", body: zctaBody("78701") }));
      });
      const info = await cardText(page, "zip-code");
      check("zip-code answers inside Texas (coverage fails open, so this half matters)",
        !info.error && /78701/.test(info.text || ""),
        (info.text || "").slice(0, 90));
      await context.close();
    }

    // out of state: the layer HIDES, and the stubbed ZIP never renders
    {
      const context = await browser.newContext({ serviceWorkers: "block" });
      const page = await booted(context, `${BASE}#point=${NEGATIVE_POINT}&layers=zip-code`, async (p) => {
        await p.route("**/data/app/tiles/zip-code.pmtiles", (r) => r.abort());
        await p.route(`**/${ZCTA}/query**`, (r) =>
          r.fulfill({ status: 200, contentType: "application/json", body: zctaBody("88220") }));
      });
      const hidden = await page
        .waitForFunction(() => {
          const box = document.getElementById("toggle-zip-code");
          const block = box && box.closest(".layer-block");
          return block && block.hidden === true;
        }, null, { timeout: QUERY_TIMEOUT })
        .then(() => true, () => false);
      const info = await cardText(page, "zip-code");
      const leaked = /88220/.test(info.text || "");
      const stillOn = await page.evaluate(
        (n) => window[n].state.layersOn["zip-code"] === true, EXPORTS_NAME);
      check("zip-code hides outside Texas rather than naming a New Mexico ZIP",
        hidden && !leaked && stillOn,
        `hidden=${hidden} leaked=${leaked} layersOn=${stillOn} text=${(info.text || "").slice(0, 90)}`);
      await context.close();
    }
  }

  // 9. THE COUNTY CARD NAMES THE COUNTY JUDGE AND, WHERE THE COUNTY'S OWN
  //    WEBSITE IS READ, THE FOUR COMMISSIONERS, AND SAYS WHO IT DOES NOT NAME.
  //    The judge comes from the state courts office's judicial directory
  //    (tx-county-officials.json), the commissioners from the county's own
  //    website (tx-county-commissioners.json); the county's other officers
  //    are not named (gap tx-county-officials). Which county holds the
  //    Capitol, who its judge and commissioners are and both dates are read
  //    from the shipped files, so the fixture moves with a rebuild and a
  //    weekly refresh.
  //      - At the Capitol the card names the court, the judge as County
  //        Judge and each commissioner under its seat, credits the
  //        directory's dated file and the county's own website with the date
  //        its names were first read, says the County Commissioner Precinct
  //        layer draws the county's precincts (or, if the shipped precinct
  //        file does not draw it, that it cannot say which commissioner
  //        represents the point), and links the directory's file and the
  //        county's page. The links sit outside the card body, so they are
  //        read from the layer's block.
  //      - In Montgomery County, which the precinct file does not draw, the
  //        card names the four and says it cannot say which represents the
  //        point.
  //      - A seat the directory lists as vacant reads "Vacant" and names
  //        nobody.
  //      - A commissioner's seat the county's own page lists as vacant
  //        (`vacant: true`, as Jeff Davis County's precinct 4 ships) reads
  //        "Vacant", names the other three, and the credit says the page
  //        lists one seat as vacant.
  //      - A county whose entry lists no county court says the directory
  //        lists no county judge, does not call the seat vacant, and still
  //        names the commissioners.
  //      - A county read once by hand (`readOnce`, as Bexar ships) says its
  //        names were read once on that date and does not promise a weekly
  //        look.
  //      - The commissioners' file refused: the judge is named and the card
  //        says the commissioners are not named here yet (and, in a county
  //        the precinct file draws, that the precinct layer draws it).
  //      - The judges' file refused: the commissioners are named and the card
  //        says the list of county judges did not load.
  //      - Both refused: the card still names the county and says the lists
  //        did not load.
  {
    const counties = shipped("state-counties.json");
    const roster = shipped("tx-county-officials.json");
    const commissioners = shipped("tx-county-commissioners.json");
    const precinctFile = shipped("tx-commissioner-precincts.json");
    const drawnCounties = new Set(precinctFile.features.map((f) => String(f.properties.geoid)));
    const at = propsAt(counties, POINT)[0] || {};
    const drawn = drawnCounties.has(String(at.GEOID));
    const rec = roster[String(at.GEOID)] || {};
    const seat = (rec.seats || [])[0] || {};
    const court = commissioners[String(at.GEOID)] || {};
    const names = (court.seats || []).map((s) => s.name);
    const named = (text) => names.length === 4 && names.every((n) => text.includes(n));
    const noneNamed = (text) => !names.some((n) => text.includes(n));
    const refuse = (file) => (page) =>
      page.route(`**/data/app/${file}`, (r) => r.fulfill({ status: 503, body: "" }));
    const cardAndLink = async (...routeFns) => {
      const context = await browser.newContext({ serviceWorkers: "block" });
      const page = await booted(context, `${BASE}#point=${POINT}&layers=county`, async (pg) => {
        for (const fn of routeFns) if (fn) await fn(pg);
      });
      const info = await cardText(page, "county");
      const links = await page.evaluate(() => {
        const el = document.getElementById("card-county");
        const block = el && el.closest(".layer-block");
        return block ? Array.from(block.querySelectorAll("a[href]")).map((a) => a.href) : [];
      });
      await context.close();
      return { info, text: info.text || "", links };
    };
    const withSeat = (change) => async (page) => {
      const copy = JSON.parse(JSON.stringify(roster));
      copy[String(at.GEOID)].seats = [Object.assign({ seat: "County Judge", countywide: true }, change)];
      await page.route("**/data/app/tx-county-officials.json", (r) =>
        r.fulfill({ status: 200, contentType: "application/json", body: JSON.stringify(copy) }));
    };

    {
      const { info, text, links } = await cardAndLink();
      const dated = longDate(rec.fileDate);
      const read = longDate(court.asOf);
      const want = [
        "County Judge", ...(court.seats || []).map((s) => s.seat),
        drawn ? `The County Commissioner Precinct layer draws ${at.NAME}'s precincts and names the commissioner for this point's precinct`
          : "cannot say which of the four represents this point",
        "Where the county judge's name comes from", "judicial directory",
        dated ? `in the file dated ${dated}` : "(no file date)",
        "A county judge who took office after that date is not shown here",
        "Where the commissioners' names come from",
        `Read from ${court.source || "(no source)"}`,
        read ? `first found these four names there on ${read}` : "(no read date)",
      ];
      const missing = want.filter((w) => !text.includes(w));
      check("the County card at the Capitol names the county judge and the four commissioners, credits the directory's dated file and the county's own website, and links both",
        !info.error && !!at.NAME && text.includes(at.NAME) && !!seat.name && text.includes(seat.name) &&
          named(text) && !text.includes("The rest of the commissioners court") &&
          text.toLowerCase().includes(String(rec.body || "(no body)").toLowerCase()) &&
          missing.length === 0 && !!rec.sourceUrl && links.includes(rec.sourceUrl) &&
          !!court.sourceUrl && links.includes(court.sourceUrl),
        `county=${at.NAME} judge=${seat.name} commissioners=${names.length} missing=${missing} ` +
          `links=${links.includes(rec.sourceUrl)}/${links.includes(court.sourceUrl)} text=${text.slice(0, 120)}`);
    }

    {
      const MONTGOMERY = "30.32927,-95.51467"; // build_tx_commissioner_precincts.py's own outside point
      const mc = propsAt(counties, MONTGOMERY)[0] || {};
      const mcCourt = commissioners[String(mc.GEOID)] || { seats: [] };
      const mcNames = mcCourt.seats.filter((s) => s.name).map((s) => s.name);
      const context = await browser.newContext({ serviceWorkers: "block" });
      const page = await booted(context, `${BASE}#point=${MONTGOMERY}&layers=county`);
      const info = await cardText(page, "county");
      const text = info.text || "";
      check("in Montgomery County, whose precincts are not drawn, the County card names the four and says it cannot say which represents the point",
        !info.error && mc.NAME === "Montgomery County" && !drawnCounties.has(String(mc.GEOID)) &&
          mcNames.length === 4 && mcNames.every((n) => text.includes(n)) &&
          text.includes("This app does not draw Montgomery County's commissioner precincts yet") &&
          !text.includes("The County Commissioner Precinct layer draws"),
        `county=${mc.NAME} names=${mcNames.length} text=${text.slice(0, 200)}`);
      await context.close();
    }

    {
      const { info, text } = await cardAndLink(withSeat({ vacant: true }));
      check("a county judge's seat the directory lists as vacant reads Vacant and names nobody",
        !info.error && text.includes("Vacant") && text.includes("County Judge") &&
          !(seat.name && text.includes(seat.name)) && !text.includes("lists no county judge"),
        `text=${text.slice(0, 200)}`);
    }

    {
      const vacated = (court.seats || [])[3] || {};
      const others = names.slice(0, 3);
      const { info, text } = await cardAndLink(async (page) => {
        const copy = JSON.parse(JSON.stringify(commissioners));
        copy[String(at.GEOID)].seats[3] = { seat: vacated.seat, number: 4, vacant: true };
        await page.route("**/data/app/tx-county-commissioners.json", (r) =>
          r.fulfill({ status: 200, contentType: "application/json", body: JSON.stringify(copy) }));
      });
      check("a commissioner's seat the county's page lists as vacant reads Vacant, names the other three and says the page lists it vacant",
        !info.error && others.length === 3 && others.every((n) => text.includes(n)) &&
          !!vacated.name && !text.includes(vacated.name) && !!vacated.seat && text.includes(vacated.seat) &&
          text.includes("Vacant") && text.includes("The page lists one seat as vacant") &&
          text.includes("first found these names there") && !text.includes("these four names"),
        `seat=${vacated.seat} text=${text.slice(0, 200)}`);
    }

    {
      const read = longDate(court.asOf);
      const { info, text } = await cardAndLink(async (page) => {
        const copy = JSON.parse(JSON.stringify(commissioners));
        copy[String(at.GEOID)].readOnce = true;
        await page.route("**/data/app/tx-county-commissioners.json", (r) =>
          r.fulfill({ status: 200, contentType: "application/json", body: JSON.stringify(copy) }));
      });
      check("a county whose commissioners were read once says so, with the date, and does not promise a weekly look",
        !info.error && named(text) && !!read &&
          text.includes(`these names were read there once, on ${read}`) &&
          text.includes("are not checked again every week") && !text.includes("again every week, so a"),
        `read=${read} text=${text.slice(0, 200)}`);
    }

    {
      const { info, text } = await cardAndLink(withSeat({ notListed: true }));
      check("a county the directory lists no county court for says so, does not call the seat vacant, and still names the commissioners",
        !info.error && text.includes("lists no county judge for this county") &&
          !text.includes("Vacant") && !(seat.name && text.includes(seat.name)) && named(text),
        `text=${text.slice(0, 200)}`);
    }

    {
      const { info, text } = await cardAndLink(refuse("tx-county-commissioners.json"));
      check("the County card names the judge and says the commissioners are not named when their file is refused",
        !info.error && !!seat.name && text.includes(seat.name) && noneNamed(text) &&
          text.includes("four members are commissioners") && text.includes("They are not named here yet") &&
          text.includes("Where this name comes from") &&
          text.includes("The County Commissioner Precinct layer draws this county's precincts") === drawn &&
          text.includes("this app does not draw this county's commissioner precincts") === !drawn,
        `text=${text.slice(0, 200)}`);
    }

    {
      const { info, text } = await cardAndLink(refuse("tx-county-officials.json"));
      check("the County card names the commissioners and says the list of county judges did not load when the judges' file is refused",
        !info.error && named(text) && !(seat.name && text.includes(seat.name)) &&
          text.includes("The list of county judges did not load"),
        `text=${text.slice(0, 200)}`);
    }

    {
      const { info, text } = await cardAndLink(refuse("tx-county-officials.json"), refuse("tx-county-commissioners.json"));
      check("the County card names the county and says the lists did not load when both rosters are refused",
        !info.error && !!at.NAME && text.includes(at.NAME) && noneNamed(text) &&
          text.includes("did not load, so no one is named here") && !(seat.name && text.includes(seat.name)),
        `text=${text.slice(0, 160)}`);
    }
  }

  // 9b. THE COUNTY COMMISSIONER PRECINCT LAYER DRAWS THIRTY COUNTIES
  //     (tx-commissioner-precincts.json, since 2026-12-06; eight more since
  //     2026-12-07, thirteen more since 2026-12-08). The precinct at
  //     each point, whose map it is and the commissioner's name are read from
  //     the shipped files, so the fixture moves with a rebuild and a weekly
  //     refresh of the names.
  //       - At the Capitol (Travis), and at build_tx_commissioner_precincts.py's
  //         own `inside` points for Harris, Dallas (which calls them
  //         districts), Bexar, Cameron, Smith (whose line is the City of
  //         Tyler's map) and Angelina (the Deep East Texas Council of
  //         Governments'), the card names the precinct and its own commissioner
  //         alone, and whose map the line is drawn from.
  //       - In Montgomery, Collin and Galveston counties, whose precincts are
  //         not drawn (the builder's `outside` points), and in Guadalupe County,
  //         whose published map was read and refused on 2026-12-07 (its
  //         representative point on the County layer's file), the layer hides
  //         and stays on.
  {
    const precincts = shipped("tx-commissioner-precincts.json");
    const commissioners = shipped("tx-county-commissioners.json");
    for (const point of [POINT, "29.81030,-95.30485", "32.83234,-96.67439", "29.31857,-98.63599",
                         "26.12387,-97.19331", "32.23899,-95.37794", "31.38526,-94.86574"]) {
      const hits = propsAt(precincts, point);
      const unit = hits[0] || {};
      const court = commissioners[String(unit.geoid)] || { seats: [] };
      const own = court.seats.filter((s) => String(s.number) === unit.ward && s.name).map((s) => s.name);
      const others = court.seats.filter((s) => String(s.number) !== unit.ward && s.name).map((s) => s.name);
      const word = unit.geoid === "48113" ? "District" : "Precinct";
      const context = await browser.newContext({ serviceWorkers: "block" });
      const page = await booted(context, `${BASE}#point=${point}&layers=county-commissioner`);
      const info = await cardText(page, "county-commissioner");
      const text = info.text || "";
      check(`the County Commissioner Precinct card at ${point} names ${unit.city || "?"} ${unit.label || "?"} and its own commissioner alone`,
        !info.error && hits.length === 1 && / County$/.test(unit.city || "") && own.length === 1 &&
          own.every((n) => text.includes(n)) && !others.some((n) => text.includes(n)) &&
          unit.label === `${word} ${unit.ward}` && text.includes(`Commissioner, ${unit.label}`) &&
          !!unit.drawnFrom && text.includes(unit.drawnFrom) && /drawn here to within 4 metres/.test(text),
        `unit=${unit.city} ${unit.label} own=${own} text=${text.slice(0, 200)}`);
      await context.close();
    }
    for (const [where, point] of [["in Montgomery County", "30.32927,-95.51467"],
                                  ["in Collin County", "33.19294,-96.56758"],
                                  ["in Galveston County", "29.33081,-94.88458"],
                                  ["in Guadalupe County", "29.61172,-97.96477"]]) {
      const context = await browser.newContext({ serviceWorkers: "block" });
      const page = await booted(context, `${BASE}#point=${point}&layers=county-commissioner`);
      const hidden = await page
        .waitForFunction(() => {
          const box = document.getElementById("toggle-county-commissioner");
          const block = box && box.closest(".layer-block");
          return block && block.hidden === true;
        }, null, { timeout: QUERY_TIMEOUT })
        .then(() => true, () => false);
      const stillOn = await page.evaluate(
        (n) => window[n].state.layersOn["county-commissioner"] === true, EXPORTS_NAME);
      check(`the County Commissioner Precinct layer hides ${where}, whose precincts are not drawn`,
        hidden && stillOn && propsAt(precincts, point).length === 0,
        `hidden=${hidden} layersOn=${stillOn}`);
      await context.close();
    }
  }

  // 10. TRIBAL GOVERNMENT. The nation, its seat, the land and the council
  //     expected are read from the shipped files at the point, so a weekly
  //     council refresh moves the expectation with the file; what is asserted
  //     is that each card agrees with them.
  //       - The Alabama-Coushatta Reservation names the tribe, its seat, the
  //         land, every member of the council its own page names, the date
  //         and page they come from, and says no council seat belongs to this
  //         land, because the Census draws no tribal district on it.
  //       - The Ysleta del Sur Pueblo's trust land names every member of the
  //         Pueblo's council, the Cacique among them, and links no official
  //         site, because the Bureau of Indian Affairs lists none. The link
  //         is read from the card's footer, which sits outside the card body,
  //         so the Alabama-Coushatta check asserts the footer link is there
  //         and this one cannot pass by reading the wrong element.
  //       - The councils file is refused: the land still answers, naming the
  //         tribe and nobody on its council.
  //       - The State Capitol is on no tribal land, and the card says so in
  //         the layer's own words.
  //     Each point is the pole of inaccessibility of the piece's largest part
  //     as the shipped file draws it (shapely polylabel, 2026-11-12), 1,371 m
  //     and 1,132 m from its edge.
  {
    const areas = shipped("tribal-areas.json");
    const councils = shipped("tribal-councils.json");
    const ALABAMA = "30.73237,-94.71761";
    const YSLETA = "31.91205,-106.00769";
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
      const link = await page.evaluate(() => {
        const el = document.getElementById("card-tribal-government");
        const a = el && el.closest(".layer-block") && el.closest(".layer-block").querySelector(".card-footer-link");
        return a ? a.textContent.trim() : "";
      });
      await context.close();
      return { text: card.text || "", error: card.error, link,
               by: (l) => (fields.find((f) => f.label === l) || {}).value || "" };
    };

    {
      const land = propsAt(areas, ALABAMA);
      const p = land[0] || {};
      const council = (councils[p.aiannh] || {}).roster || [];
      const c = await at(ALABAMA);
      check("the Alabama-Coushatta Reservation names the tribe, its seat, the land and its whole council, and where the names come from",
        land.length === 1 && council.length > 0 && !c.error &&
          c.by("Tribal government") === p.nation && p.nation === "Alabama-Coushatta Tribe of Texas" &&
          c.by("Seat of government") === "Livingston, TX" &&
          c.by("Land") === "Alabama-Coushatta Reservation" &&
          council.every((m) => c.text.includes(m.name)) &&
          c.text.includes("Council") && c.text.includes("From the nation's own council page") &&
          c.text.includes("Where these names come from") &&
          c.by("Districts drawn here").indexOf("no council seat") !== -1 && !c.by("Why no names") &&
          !!p.url && c.link === p.nation + " (official)",
        `land here=${land.length} council=${council.length} ${JSON.stringify(c.text.slice(0, 200))}`);
    }

    {
      const land = propsAt(areas, YSLETA);
      const p = land[0] || {};
      const council = (councils[p.aiannh] || {}).roster || [];
      const c = await at(YSLETA);
      check("the Ysleta del Sur Pueblo's trust land names the Pueblo's whole council, the Cacique among them, and links no official site",
        land.length === 1 && !c.error && p.url === null &&
          c.by("Tribal government") === "Ysleta del Sur Pueblo" &&
          c.by("Land") === "Ysleta del Sur Off-Reservation Trust Land" &&
          c.by("Seat of government") === "El Paso, TX" &&
          council.some((m) => m.role === "Cacique") &&
          council.every((m) => c.text.includes(m.name)) &&
          c.link === "" && !c.text.includes("(official)"),
        `land here=${land.length} council=${council.length} ${JSON.stringify(c.text.slice(0, 200))}`);
    }

    {
      const p = propsAt(areas, ALABAMA)[0] || {};
      const council = (councils[p.aiannh] || {}).roster || [];
      const c = await at(ALABAMA, async (pg) => {
        await pg.route("**/data/app/tribal-councils.json", (r) => r.fulfill({ status: 503, body: "down" }));
      });
      const named = council.filter((m) => c.text.includes(m.name)).map((m) => m.name);
      check("the Tribal Government card still names the tribe, and names nobody on its council, when the councils file fails",
        !c.error && c.by("Tribal government") === "Alabama-Coushatta Tribe of Texas" &&
          council.length > 0 && named.length === 0,
        `named=${named.slice(0, 2)} ${JSON.stringify(c.text.slice(0, 160))}`);
    }

    {
      const off = await at(POINT);
      check("a point off tribal land is told so in the layer's own words",
        propsAt(areas, POINT).length === 0 &&
          off.text.indexOf("not on tribal land") !== -1 && off.text.indexOf("6 tribal areas") !== -1,
        JSON.stringify(off.text.slice(0, 120)));
    }
  }

  // 11. THE COURT OF APPEALS DISTRICT CARD names each court's chief justice,
  //     read from the shipped roster, and the 15th's, whose district is the
  //     whole state. The State Capitol is in the 3rd alone; downtown Houston is
  //     in the 1st and 14th, which share their ten counties and draw each
  //     appeal at random; Greenville is in Hunt County, in the 5th and 6th.
  //     Each piece was measured in the drawn file.
  {
    const roster = shipped("tx-district-judges.json");
    const chief = (c) => (((roster[c] || {}).judges || []).find((s) => s.role === "Chief Justice") || {}).name;
    for (const [where, point, courts, want, refuse] of [
      ["the State Capitol", POINT, ["3"], [/3rd Court of Appeals District/, /Travis/], [/Two courts/]],
      ["downtown Houston", "29.76040,-95.36980", ["1", "14"],
        [/1st and 14th Court of Appeals Districts/, /drawn at random/], []],
      ["Greenville", "33.13840,-96.11080", ["5", "6"],
        [/5th and 6th Court of Appeals Districts/, /Hunt County/, /elect the justices of both/], []]
    ]) {
      const names = courts.concat(["15"]).map(chief);
      const context = await browser.newContext({ serviceWorkers: "block" });
      const page = await booted(context, `${BASE}#point=${point}&layers=tx-court-of-appeals`);
      const card = await cardText(page, "tx-court-of-appeals");
      const text = card.text || "";
      const missing = want.filter((re) => !re.test(text));
      const leaked = refuse.filter((re) => re.test(text));
      check(`the court of appeals card at ${where} names each court's chief justice and the 15th's`,
        !card.error && names.every((n) => n && text.includes(n)) && missing.length === 0 &&
          leaked.length === 0 && /Where the names come from/.test(text),
        `missing=${missing} leaked=${leaked} ${text.slice(0, 160)}`);
      await context.close();
    }
  }
  // 12. THE 119 CITIES AND TOWNS OF 25,000 PEOPLE OR MORE NAME THEIR MAYOR
  //     AND COUNCIL, AND 45 CITIES' DISTRICTS ARE DRAWN (tx-city-councils.json
  //     and tx-city-wards.json, since 2026-11-29). The district at each point
  //     and every name are read from the shipped files, so the fixture moves
  //     with a rebuild. Each city point is the Census's internal point of the
  //     place (TIGERweb, read 2026-11-29) or a point
  //     tx/scripts/build_tx_city_wards.py holds inside a district.
  //       - The City card at the State Capitol names Austin's mayor and ten
  //         district members and says the City Council District layer draws
  //         its districts; in Plano it names all 8, elected by the whole city;
  //         in Wichita Falls it names all 7, says this app does not draw its
  //         districts and that the page was read once by hand; in College
  //         Station it names 6 and says one seat is not named.
  //       - The district card names the district's own members alone and
  //         says the City card names the mayor; in Victoria, where a district
  //         and a super district hold the point, it names both members.
  //       - In Plano, Richardson and Mesquite no district is drawn, and the
  //         card says how many cities it draws.
  {
    const wards = shipped("tx-city-wards.json");
    const councils = shipped("tx-city-councils.json");
    const PLANO = "33.05077,-96.74794";
    const WICHITA_FALLS = "33.90665,-98.52585";
    const COLLEGE_STATION = "30.58516,-96.29636";
    const namesOf = (rec) => (rec || { seats: [] }).seats.filter((s) => s.name).map((s) => s.name);
    const cities = [
      { point: POINT, geoid: "4805000", word: "Austin", count: 11,
        want: [/The City Council District layer draws Austin's districts/, /elected by District/],
        reject: [/read once by hand/, /does not draw/, /Seats not named/, /Not named here/] },
      { point: PLANO, geoid: "4858016", word: "Plano", count: 8,
        want: [/elected by the whole city/],
        reject: [/read once by hand/, /City Council District layer draws/, /does not draw/, /Not named here/] },
      { point: WICHITA_FALLS, geoid: "4879000", word: "Wichita Falls", count: 7,
        want: [/This app does not draw Wichita Falls's districts/, /read once by hand in a web browser/],
        reject: [/City Council District layer draws/, /Not named here/] },
      { point: COLLEGE_STATION, geoid: "4815976", word: "College Station", count: 6,
        want: [/Seats not named/, /That is 1 of the 7 seats/],
        reject: [/read once by hand/, /City Council District layer draws/, /Not named here/] }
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
      { point: "29.63765,-95.45922", geoid: "4835000", labels: ["District K"], word: "Houston", members: 1,
        whole: "The mayor and five council members" },
      { point: "30.35630,-97.77793", geoid: "4805000", labels: ["District 10"], word: "Austin", members: 1 },
      { point: "32.66792,-96.90849", geoid: "4821628", labels: ["District 5"], word: "Duncanville", members: 1,
        whole: "The mayor and one councilmember" },
      { point: "28.83885,-96.96975", geoid: "4875428", labels: ["District 4", "Super District 6"], word: "Victoria", members: 2 }
    ];
    for (const c of cases) {
      const rec = councils[c.geoid] || { seats: [] };
      const hits = propsAt(wards, c.point);
      const units = hits.map((h) => String(h.ward));
      const mine = rec.seats.filter((s) => s.byWard && units.includes(String(s.ward)));
      const own = mine.filter((s) => s.name).map((s) => s.name);
      const others = rec.seats.filter((s) => !(s.byWard && units.includes(String(s.ward))) && s.name)
        .map((s) => s.name).filter((n) => !String(rec.how || "").includes(n));
      const context = await browser.newContext({ serviceWorkers: "block" });
      const page = await booted(context, `${BASE}#point=${c.point}&layers=city-ward`);
      const info = await cardText(page, "city-ward");
      const text = (info.text || "").replace(/\s+/g, " ");
      const unit = hits[0] || {};
      check(`the City Council District card in ${c.word} names ${c.labels.join(" and ")} and their own members alone`,
        !info.error && hits.length === c.labels.length &&
          c.labels.every((l) => hits.some((h) => h.label === l) && text.includes(l)) &&
          hits.every((h) => h.geoid === c.geoid) &&
          mine.length === c.members && own.length === c.members &&
          own.every((n) => text.includes(n)) && !others.some((n) => text.includes(n)) &&
          text.includes(c.whole || MAYOR) &&
          !!unit.drawnFrom && unit.drawnFrom.includes(c.word) && text.includes(unit.drawnFrom),
        `units=${units} own=${own} text=${text.slice(0, 200)}`);
      await context.close();
    }

    for (const [where, point] of [
      ["Plano, which elects every place at large", PLANO],
      ["Richardson, whose places the whole city elects", "32.97229,-96.70807"],
      ["Mesquite, whose districts are not drawn", "32.75955,-96.58416"]
    ]) {
      const context = await browser.newContext({ serviceWorkers: "block" });
      const page = await booted(context, `${BASE}#point=${point}&layers=city-ward`);
      const none = await cardText(page, "city-ward");
      check(`a point in ${where} is in no drawn district, and the card says how many cities it draws`,
        propsAt(wards, point).length === 0 && !none.error &&
          /not in a council district this map draws/.test(none.text || "") &&
          /45 Texas cities/.test(none.text || ""),
        (none.text || "").slice(0, 160));
      await context.close();
    }
  }
  // 13. EVERY VOTING PRECINCT IS DRAWN, FROM THE TEXAS LEGISLATIVE COUNCIL'S
  //     STATEWIDE FILE (tx-precincts.json and its tile archive, since
  //     2026-12-03). The precinct at each point is read from the shipped file,
  //     so the fixture moves with a rebuild.
  //       - At the State Capitol and in Houston the card names the precinct
  //         and its county, says a precinct elects no one, names the Council's
  //         file and how exact the line is, and links the Council's files.
  //       - At the negative point, in Mexico, no precinct is drawn.
  {
    const precincts = shipped("tx-precincts.json");
    for (const [where, point, county] of [
      ["at the State Capitol", POINT, "Travis County"],
      ["in Houston", "29.63765,-95.45922", "Harris County"]
    ]) {
      const hits = propsAt(precincts, point);
      const unit = hits[0] || {};
      const context = await browser.newContext({ serviceWorkers: "block" });
      const page = await booted(context, `${BASE}#point=${point}&layers=voting-precinct`);
      const info = await cardText(page, "voting-precinct");
      const text = (info.text || "").replace(/\s+/g, " ");
      // the footer link is a sibling of the card body, so cardText() never sees it
      const link = await page.evaluate(() => {
        const el = document.getElementById("card-voting-precinct");
        const block = el && el.closest(".layer-block");
        const a = block && block.querySelector(".card-footer-link");
        return a ? { text: a.textContent.trim(), href: a.getAttribute("href") || "" } : { text: "", href: "" };
      });
      check(`the Voting Precinct card ${where} names the precinct and county the shipped file puts there`,
        !info.error && hits.length === 1 && unit.county === county &&
          text.includes("Precinct " + unit.name) && text.includes(county) &&
          /No one to public office/.test(text) &&
          /its file for the 2026 primary election/.test(text) &&
          /drawn here to within 16 metres/.test(text) &&
          /The Council's precinct files/.test(link.text) && link.href.includes("data.capitol.texas.gov"),
        `hits=${hits.length} unit=${unit.key} link=${link.text} text=${text.slice(0, 200)}`);
      await context.close();
    }
    const context = await browser.newContext({ serviceWorkers: "block" });
    const page = await booted(context, `${BASE}#point=${NEGATIVE_POINT}&layers=voting-precinct`);
    const none = await cardText(page, "voting-precinct");
    check("at the negative point, in Mexico, no voting precinct is drawn",
      propsAt(precincts, NEGATIVE_POINT).length === 0 && !none.error &&
        /No voting precinct here/.test(none.text || ""),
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
