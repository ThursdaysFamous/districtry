// Headless boot + behaviour smoke test, run in CI on every pull request
// (.github/workflows/smoke-test.yml). Serves the real index.html and drives it
// in Chromium via Playwright — the check the README's "Validation" section
// describes and that OPTIMIZATION_PLAYBOOK item 5 asked to actually commit.
//
// It deliberately depends only on the app shell (Leaflet from its CDN) and the
// same-origin data/app/*.json files — never on the live district APIs, which
// are flaky/blocked in CI. The four same-origin anchors (County, U.S. House,
// Florida Senate and House) are the deterministic ground truth,
// and every live service a check needs is stubbed.
//
// Run locally against a static server:
//     python3 -m http.server 8000 &
//     npm install playwright && BASE_URL=http://localhost:8000/fl/ node fl/scripts/smoke_test.mjs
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
const POINT = "30.43817,-84.28164"; // Florida State Capitol, 400 South Monroe Street, Tallahassee, Leon County
const OFFLINE = ["county", "us-house", "fl-senate", "fl-house", "fl-judicial-circuit", "voting-precinct"];
const EXPECT_DISTRICT = { "county": "Leon County", "us-house": "2", "fl-senate": "3", "fl-house": "9", "fl-judicial-circuit": "2nd Judicial Circuit", "voting-precinct": "Precinct 5103" };
const NEGATIVE_POINT = "27.00000,-85.50000"; // Open water in the Gulf, about 200 km west of Sarasota — outside Florida and outside every other instance in the fleet, and inside permalink_gate so the app answers the click and every shipped layer correctly returns nothing. Measured 2026-11-11: TIGERweb's state layer places it in no state and its ZCTA layer in no ZIP code (controls: the State Capitol returns Florida and ZIP code 32399, and a point in Havana returns no state), none of the state's shipped boundary files contains it, and none of the 25 outlines in fleet-outlines.json does. IT IS FAR OUT TO SEA, SO NO NEIGHBOUR'S GO-LIVE MOVES IT.
const APP_NAME = "districtry Florida";
const EXPECT_LAYERS = 16;
// ==== GENERATED:END smoke-config ====
// Instance constants this file owns (the worksheet emits the block above).
const EXPORTS_NAME = "FloridaExplorer";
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
  geometry: { type: "Point", coordinates: [-84.28164, 30.43817] },
  properties: {
    // the typed number: an answer without it shows the street instead of
    // a row (ENGINE geocoder-search runAddressSearch)
    housenumber: "16",
    street: "W Jones St",
    city: "Capital City",
    state: "Florida",
    postcode: "00000"
  }
};
// Contract stubs (their consuming checks are reference-fork scenarios,
// dropped from this instance's body):
const GAP_PROBE = { county: "statewide", label: "Statewide", lat: 30.43817, lng: -84.28164 };
const MOVE_POINT = { lat: 0, lng: 0, district: "0" };
const STRAGGLER_FILE = "data/app/state-counties.json";
const STRAGGLER_POINT = "0,0";
// Layers expected to HIDE (not merely report no district) at NEGATIVE_POINT.
// Voting Precinct's coverage is inFlorida, so it hides over the Gulf; the
// other anchors declare no coverage() test and take the honest "no district
// here" branch instead.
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
  //     ONE OF FLORIDA'S TWO NEIGHBOURS IS A LIVE WHOLE-STATE APP: Georgia.
  //     A click at its capitol must open that app, and Louisiana and Chicago
  //     prove the file is read beyond the neighbours. Each point sits inside
  //     its app's outline in fleet-outlines.json, which this check is what
  //     measures. This instance answers its own side from the state outline
  //     the wash retained, with no fetch.
  //
  //     DOTHAN, ALABAMA JOINED AS A CASE in the change that published Alabama
  //     (batch 3 of the state-level launch): until then a click in Alabama
  //     stayed here and was deliberately not a case. Measured against
  //     fleet-outlines.json on 2026-11-12, Dothan lies inside Alabama's
  //     outline and no other, about 25 km from this app's. The negative
  //     point, in the Gulf, carries the stays-here half (1a2-ii), and no
  //     go-live can move it.
  {
    const cases = [
      { name: "the Georgia State Capitol", lat: 33.7490, lng: -84.3880, want: "https://districtry.com/ga/" },
      { name: "the Louisiana State Capitol", lat: 30.4571, lng: -91.1874, want: "https://districtry.com/la/" },
      { name: "Chicago", lat: 41.8825, lng: -87.6285, want: "https://districtry.com/il/" },
      { name: "Dothan, Alabama", lat: 31.2232, lng: -85.3905, want: "https://districtry.com/al/" },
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
      check(`a click on ${c.name} from Florida opens ${c.want} with the point`, !!went, went || page.url());
      await context.close();
    }
  }

  // 1a2-ii. The half that keeps 1a2 honest: the negative point, in the
  //     Gulf of Mexico about 200 km west of Sarasota, is outside every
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
    check("a click in the Gulf, outside every app's outline, stays in this app",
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
    //     holds: the name, the party (both chambers print one for every
    //     member), the office and, where the chamber prints one (the Senate
    //     does for most senators, the House for nobody), the member's e-mail
    //     address, which must open as a mailto link.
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
      ["fl-senate", "fl-senate-members.json", "senator", true],
      ["fl-house", "fl-house-members.json", "representative", true],
    ]) {
      const rec = shipped(file)[EXPECT_DISTRICT[id]] || {};
      const info = await cardText(page, id);
      const dom = await cardDom(id);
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
    const id = "fl-house";
    const rec = shipped("fl-house-members.json")[EXPECT_DISTRICT[id]] || {};
    const context = await browser.newContext({ serviceWorkers: "block" });
    const page = await booted(context, `${BASE}#point=${POINT}&layers=${id}`, async (p) => {
      await p.route("**/data/app/fl-house-members.json", (r) => r.fulfill({ status: 503, body: "down" }));
    });
    const info = await cardText(page, id);
    const text = info.text || "";
    check("fl-house still classifies and names nobody when its roster fails",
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
  //    fire-station is 1,858 points in Florida's envelope (measured
  //    2026-11-11), within 142 of the 2,000-record cap the service reports as
  //    HTTP 200 + exceededTransferLimit rather than an error, so a few more
  //    stations would put the rest on a second page. A loader that lost the
  //    pager would then drop real stations without a word while the nearest-3
  //    card looked correct near whichever stations page one held. The source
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
      attributes: { NAME: `FAR STATION ${i}`, ADDRESS: "1 Far Rd", CITY: "Pensacola", STATE: "FL", ZIPCODE: "32502" },
      geometry: { x: -87.2169, y: 30.4213 },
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
                              CITY: "Tallahassee", STATE: "FL", ZIPCODE: "32399" },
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
      /Tallahassee, FL/.test(text), text.slice(0, 140));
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
  //    (b) A place the Census records as an inactive government says the
  //        county governs there rather than calling it a local government. No
  //        Florida place is recorded inactive (all 411 active, measured
  //        2026-11-11), so this case is a stub of what the card does if the
  //        Census ever records one.
  //    (c) The school district card names the district.
  //    A point outside every city is held in 7c instead, against the shipped
  //    archive, because an empty stub answer is not what the service sends.
  {
    // a ring around the State Capitol, the point every case selects
    const RING = [[-84.5, 30.2], [-84.0, 30.2], [-84.0, 30.7], [-84.5, 30.7], [-84.5, 30.2]];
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
        // Quincy, Havana and the two made-up places are under 25,000, so the
        // card names nobody (section 11 holds the 103 that it names)
        props: { GEOID: "1259325", NAME: "Quincy city", BASENAME: "Quincy", STATE: "12", LSADC: "25", FUNCSTAT: "A" },
        want: [/Quincy city/, /Incorporated city — a general-purpose local government over this point, alongside the county/, LOCAL, /this city is not one of them/],
        reject: [/inactive government/]
      },
      {
        name: "a town names itself an incorporated town",
        layer: "municipality", service: PLACES,
        props: { GEOID: "1229000", NAME: "Havana town", BASENAME: "Havana", STATE: "12", LSADC: "43", FUNCSTAT: "A" },
        want: [/Havana town/, /Incorporated town — a general-purpose local government/, LOCAL, /this town is not one of them/],
        reject: [/Incorporated city/]
      },
      {
        name: "a village names itself an incorporated village",
        layer: "municipality", service: PLACES,
        props: { GEOID: "1299998", NAME: "Example village", BASENAME: "Example", STATE: "12", LSADC: "47", FUNCSTAT: "A" },
        want: [/Example village/, /Incorporated village — a general-purpose local government/, LOCAL, /this village is not one of them/],
        reject: [/Incorporated city/, /Incorporated town/]
      },
      {
        name: "an inactive town says the county governs there",
        layer: "municipality", service: PLACES,
        props: { GEOID: "1299997", NAME: "Example town", BASENAME: "Example", STATE: "12", LSADC: "43", FUNCSTAT: "I" },
        want: [/Example town/, /inactive government/, /The county governs here/],
        reject: [/a general-purpose local government over this point/]
      },
      {
        name: "an affix the card does not carry prints NO type row",
        layer: "municipality", service: PLACES,
        props: { GEOID: "1299999", NAME: "Nowhere borough", BASENAME: "Nowhere", STATE: "12", LSADC: "21", FUNCSTAT: "A" },
        want: [/Nowhere borough/],
        reject: [/local government over this point/]
      },
      {
        name: "the school district card names the district",
        layer: "school-district-unified", service: "School/MapServer/0",
        props: { GEOID: "1201110", NAME: "Leon County School District", STATE: "12" },
        want: [/Leon County School District/],
        reject: []
      },
      {
        name: "a census county division names itself and its county and says no one is elected from it",
        layer: "county-subdivision", service: COUSUB,
        props: { GEOID: "1207393295", NAME: "Tallahassee Central CCD", BASENAME: "Tallahassee Central", STATE: "12", COUNTY: "073", LSADC: "22", FUNCSTAT: "S" },
        want: [/Tallahassee Central/, /Leon County/, /no one is elected from it/, /no township governments/, /outside a city, town or village the county governs/],
        reject: [/Tallahassee Central CCD/]
      },
      {
        name: "a subdivision the Census records as nonfunctioning says so",
        layer: "county-subdivision", service: COUSUB,
        props: { GEOID: "1207393295", NAME: "Tallahassee Central CCD", BASENAME: "Tallahassee Central", STATE: "12", COUNTY: "073", LSADC: "22", FUNCSTAT: "N" },
        want: [/Tallahassee Central/, /no functioning government/],
        reject: [/draws/]
      },
      {
        name: "a status code the card does not carry prints NO government row",
        layer: "county-subdivision", service: COUSUB,
        props: { GEOID: "1207393295", NAME: "Tallahassee Central CCD", BASENAME: "Tallahassee Central", STATE: "12", COUNTY: "073", LSADC: "22", FUNCSTAT: "A" },
        want: [/Tallahassee Central/, /Leon County/],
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
  //     quietly sending every click to the Census. The Capitol is in
  //     Tallahassee and in the Leon County School District. Florida has no
  //     elementary or secondary districts, so those two layers are not drawn
  //     and there is no split ground to hold.
  {
    const context = await browser.newContext({ serviceWorkers: "block" });
    const census = [];
    const page = await booted(context, `${BASE}#point=${POINT}&layers=municipality,school-district-unified`, async (p) => {
      await p.route("**/tigerweb.geo.census.gov/**", (r) => { census.push(r.request().url()); r.abort(); });
    });
    const muni = await cardText(page, "municipality");
    const school = await cardText(page, "school-district-unified");
    check("the municipality archive answers at the Capitol with no Census request",
      !muni.error && /Tallahassee city/.test(muni.text) && /Incorporated city/.test(muni.text) &&
        census.every((u) => !/Places_CouSub_ConCity_SubMCD/.test(u)),
      `census=${census.length} ${muni.text.slice(0, 90)}`);
    check("the school district archive answers at the Capitol with no Census request",
      !school.error && /Leon County School District/.test(school.text) &&
        census.every((u) => !/School\/MapServer/.test(u)),
      `census=${census.length} ${school.text.slice(0, 90)}`);
    await context.close();
  }

  // 7c. MOST OF FLORIDA IS IN NO CITY, AND THE CARD SAYS SO. A point in the
  //     Apalachicola National Forest, in Liberty County (30.25, -84.65), is
  //     outside every incorporated place (TIGERweb's layer 4 answered no
  //     place there on 2026-11-11, and Tallahassee city at the Capitol, the
  //     control), so the archive answers nothing there and the card
  //     must say the point is outside every city, town or village and that
  //     the county governs it, rather than name a nearby place or read as a
  //     failed lookup. The Census is unreachable, so the archive is what
  //     answers.
  {
    const NATIONAL_FOREST = "30.25000,-84.65000";
    const context = await browser.newContext({ serviceWorkers: "block" });
    const census = [];
    const page = await booted(context, `${BASE}#point=${NATIONAL_FOREST}&layers=municipality`, async (p) => {
      await p.route("**/tigerweb.geo.census.gov/**", (r) => { census.push(r.request().url()); r.abort(); });
    });
    const muni = await cardText(page, "municipality");
    check("a point in the Apalachicola National Forest says it is in no city and the county governs it",
      !muni.error && muni.empty && /This point is not in any city, town or village/.test(muni.text) &&
        /the county is the general-purpose local government/.test(muni.text) &&
        census.every((u) => !/Places_CouSub_ConCity_SubMCD/.test(u)),
      `census=${census.length} ${muni.text.slice(0, 120)}`);
    await context.close();
  }


  // 7e. THE COUNTY SUBDIVISION ARCHIVE ANSWERS, WITH THE CENSUS
  //     UNREACHABLE. The State Capitol is in Tallahassee Central CCD, Leon
  //     County (TIGERweb's layer 1, read 2026-11-27, which the archive is
  //     mirrored from). An archive that stopped being read would send the
  //     click to the Census, which this check refuses.
  {
    for (const [where, point, want] of [
      ["the State Capitol", POINT, [/Tallahassee Central/, /Leon County/, /no one is elected from it/]]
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

  // 7f. THE JUDICIAL CIRCUIT CARD NAMES A CIRCUIT'S JUDGES WHERE ITS SITE IS
  //     READ, AND SAYS WHY WHERE IT IS NOT. The State Capitol is in the 2nd
  //     Judicial Circuit, whose chief judge the circuit's own page names; a
  //     point in downtown Tampa is in the 13th, whose list does not say which
  //     court each judge sits on, so the card names nobody, gives the reason,
  //     and prints no "Where the names come from" line.
  {
    for (const [where, point, want, refuse] of [
      ["the State Capitol", POINT, [/2nd Judicial Circuit/, /Frank Allman/, /Where the names come from/], []],
      ["downtown Tampa", "27.95060,-82.45720", [/13th Judicial Circuit/, /Thirteenth Circuit's list of judges/],
        // the section label renders in capitals; the prose says "circuit judges"
        [/Where the names come from/, /CIRCUIT JUDGES/]]
    ]) {
      const context = await browser.newContext({ serviceWorkers: "block" });
      const page = await booted(context, `${BASE}#point=${point}&layers=fl-judicial-circuit`);
      const card = await cardText(page, "fl-judicial-circuit");
      const text = card.text || "";
      const missing = want.filter((re) => !re.test(text));
      const leaked = refuse.filter((re) => re.test(text));
      check(`the judicial circuit card at ${where} says what its circuit's source allows`,
        !card.error && missing.length === 0 && leaked.length === 0,
        `missing=${missing} leaked=${leaked} ${text.slice(0, 160)}`);
      await context.close();
    }
  }

  // 8. THE ZIP LAYER IS IN-STATE ONLY, AND THIS IS THE CHECK THAT PROVES IT.
  //    A ZCTA carries no STATE field, so this is the one layer here whose
  //    point query cannot be filtered server-side — and over a land border it
  //    does not answer with nothing, it answers with a real neighbouring ZIP.
  //
  //    THE OUT-OF-STATE HALF IS THE ONE THAT DISCRIMINATES. The stub answers
  //    36602 (Mobile, Alabama) whatever point is asked, so a regression that
  //    drops `coverage` shows the block AND renders an Alabama ZIP at a point
  //    in the Gulf, which is the harm a reader would see. The in-state
  //    half is equally load-bearing: coverage fails OPEN, so a test that only
  //    asserted hiding would also pass on a layer that had stopped working
  //    altogether. Each half refuses the archive first, so the live path is
  //    the one tested.
  //
  //    The negative point is the worksheet's own, in the Gulf of Mexico,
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
          geometry: { rings: [[[-86, 26.5], [-84, 26.5], [-84, 31], [-86, 31], [-86, 26.5]]] }
        }]
      });
    }

    // in state: the layer answers, and answers from the stub
    {
      const context = await browser.newContext({ serviceWorkers: "block" });
      const page = await booted(context, `${BASE}#point=${POINT}&layers=zip-code`, async (p) => {
        await p.route("**/data/app/tiles/zip-code.pmtiles", (r) => r.abort());
        await p.route(`**/${ZCTA}/query**`, (r) =>
          r.fulfill({ status: 200, contentType: "application/json", body: zctaBody("32399") }));
      });
      const info = await cardText(page, "zip-code");
      check("zip-code answers inside Florida (coverage fails open, so this half matters)",
        !info.error && /32399/.test(info.text || ""),
        (info.text || "").slice(0, 90));
      await context.close();
    }

    // out of state: the layer HIDES, and the stubbed ZIP never renders
    {
      const context = await browser.newContext({ serviceWorkers: "block" });
      const page = await booted(context, `${BASE}#point=${NEGATIVE_POINT}&layers=zip-code`, async (p) => {
        await p.route("**/data/app/tiles/zip-code.pmtiles", (r) => r.abort());
        await p.route(`**/${ZCTA}/query**`, (r) =>
          r.fulfill({ status: 200, contentType: "application/json", body: zctaBody("36602") }));
      });
      const hidden = await page
        .waitForFunction(() => {
          const box = document.getElementById("toggle-zip-code");
          const block = box && box.closest(".layer-block");
          return block && block.hidden === true;
        }, null, { timeout: QUERY_TIMEOUT })
        .then(() => true, () => false);
      const info = await cardText(page, "zip-code");
      const leaked = /36602/.test(info.text || "");
      const stillOn = await page.evaluate(
        (n) => window[n].state.layersOn["zip-code"] === true, EXPORTS_NAME);
      check("zip-code hides outside Florida rather than naming an Alabama ZIP",
        hidden && !leaked && stillOn,
        `hidden=${hidden} leaked=${leaked} layersOn=${stillOn} text=${(info.text || "").slice(0, 90)}`);
      await context.close();
    }
  }

  // 9. THE COUNTY CARD NAMES EACH COUNTY'S BOARD SEAT BY SEAT FROM THE
  //    SHIPPED FILE (fl-county-commissioners.json, through the shared council
  //    card since 2026-12-06). Every name is read from the shipped roster for
  //    the county the shipped county file puts the point in, so the fixture
  //    moves with a rebuild.
  //      - At the Capitol (Leon): every commissioner, each district seat's
  //        voters, the election calendar, and that the County Commission
  //        District layer draws the districts.
  //      - At Jacksonville's City Hall (Duval): Jacksonville's mayor and all
  //        19 council members from the City card's roster, that the
  //        governments are consolidated, and that the City Council District
  //        layer draws the districts; no statewide calendar.
  //      - In Lee County, read by hand and elected by the whole county: that
  //        it was read by hand, and no district's voters.
  //      - In Palm Beach County, whose districts are not drawn: that the app
  //        does not draw them.
  //      - In Orange County: the mayor and commissioners sworn in on
  //        8 December 2026, and that its page names no one for District 3.
  //      - In Baker County: nobody, and why.
  {
    const counties = shipped("state-counties.json");
    const roster = shipped("fl-county-commissioners.json") || {};
    const cityRoster = shipped("fl-city-councils.json") || {};
    const JAX = "30.32640,-81.65950"; // Jacksonville City Hall, 117 West Duval Street
    const cases = [
      { name: "the County card at the Capitol names Leon County's commissioners, each district seat's voters, and says the layer draws them",
        point: POINT, board: (g) => roster[g],
        want: [/Commissioner, District 1/, /elected by District 1/, /Commissioner, At large/, /section 100\.041/,
          /The County Commission District layer draws Leon County's districts/],
        reject: [/does not draw/, /consolidated/] },
      { name: "Duval's County card names Jacksonville's mayor and City Council from the City card's roster",
        point: JAX, board: () => cityRoster["1235000"],
        want: [/consolidated with the City of Jacksonville's/, /Jacksonville City Council/i,
          /The City Council District layer draws Jacksonville's districts/],
        reject: [/section 100\.041/, /does not draw/] },
      { name: "Lee County's card says its page was read by hand, and that the whole county elects each seat",
        point: "26.64060,-81.87230", board: (g) => roster[g],
        want: [/read once by hand in a web browser/, /elected by the whole county/, /section 100\.041/],
        reject: [/elected by District/, /layer draws/] },
      { name: "Palm Beach County's card says the app does not draw its districts",
        point: "26.64429,-80.43360", board: (g) => roster[g],
        want: [/Commissioner, District 1/, /does not draw Palm Beach County's districts/],
        reject: [/layer draws/] },
      { name: "Orange County's card names the board sworn in on 8 December 2026, and says its page names no one for District 3",
        point: "28.53830,-81.37920", board: (g) => roster[g],
        want: [/Mayor elected by the whole county/, /Commissioner, District 8/, /names no one for District 3/],
        reject: [/Not named here yet/] },
    ];
    for (const c of cases) {
      const at = propsAt(counties, c.point)[0] || {};
      const board = c.board(String(at.GEOID)) || { seats: [] };
      const names = board.seats.filter((s) => s.name).map((s) => s.name);
      const context = await browser.newContext({ serviceWorkers: "block" });
      const page = await booted(context, `${BASE}#point=${c.point}&layers=county`);
      const info = await cardText(page, "county");
      const text = info.text || "";
      const missing = c.want.filter((re) => !re.test(text)).concat(names.filter((n) => !text.includes(n)));
      const present = c.reject.filter((re) => re.test(text));
      check(c.name, !info.error && !!at.NAME && text.includes(at.NAME) && names.length >= 5 &&
        missing.length === 0 && present.length === 0,
        `file=${at.NAME} people=${names.length} missing=${missing} unwanted=${present} text=${text.slice(0, 160)}`);
      await context.close();
    }
    for (const [name, point, county, why] of [
      ["Baker County's card names nobody and says why", "30.28190,-82.12180", "Baker County", /verify you are human/],
    ]) {
      const at = propsAt(counties, point)[0] || {};
      const board = roster[String(at.GEOID)] || { seats: [] };
      const context = await browser.newContext({ serviceWorkers: "block" });
      const page = await booted(context, `${BASE}#point=${point}&layers=county`);
      const info = await cardText(page, "county");
      const text = info.text || "";
      check(name,
        !info.error && at.NAME === county && text.includes(county) && board.seats.length > 0 &&
          board.seats.every((s) => s.unnamed) && /Who holds the seats/.test(text) && why.test(text) &&
          !/Commissioner, District/.test(text),
        `file=${at.NAME} text=${text.slice(0, 160)}`);
      await context.close();
    }
    // a roster that fails to load leaves the card standing and says so
    const context = await browser.newContext({ serviceWorkers: "block" });
    const page = await booted(context, `${BASE}#point=${POINT}&layers=county`, async (p) => {
      await p.route("**/data/app/fl-county-commissioners.json", (r) => r.fulfill({ status: 503, body: "down" }));
    });
    const info = await cardText(page, "county");
    const text = info.text || "";
    check("the County card still names the county, and names nobody, when the commissioners file fails",
      !info.error && /Leon County/.test(text) && /did not load, so no name is shown/.test(text) && !/Commissioner, District/.test(text),
      `text=${text.slice(0, 160)}`);
    await context.close();
  }

  // 9b. THE COUNTY COMMISSION DISTRICT LAYER DRAWS EIGHT COUNTIES
  //     (fl-commission-districts.json, since 2026-12-06). The district at each
  //     point, whose map it is and the commissioner's name are read from the
  //     shipped files, so the fixture moves with a rebuild.
  //       - At the Capitol (Leon), and at build_fl_commission_districts.py's
  //         own `inside` points for Miami-Dade, Hillsborough (Districts 1 to
  //         4 only), Pinellas (4 to 7 only) and Volusia, the card names the
  //         district and its own commissioner alone, and whose map the line
  //         is drawn from.
  //       - In Palm Beach and Orange counties, whose districts are not drawn,
  //         and in Jacksonville, whose council districts are the City Council
  //         District layer's, the layer hides and stays on.
  {
    const districts = shipped("fl-commission-districts.json");
    const roster = shipped("fl-county-commissioners.json");
    for (const point of [POINT, "25.93470,-80.25425", "27.92789,-82.49253", "28.07108,-82.74866",
                         "29.14233,-81.39969"]) {
      const hits = propsAt(districts, point);
      const unit = hits[0] || {};
      const board = roster[String(unit.geoid)] || { seats: [] };
      const own = board.seats.filter((s) => s.byWard && s.ward === unit.ward && s.name).map((s) => s.name);
      const others = board.seats.filter((s) => s.byWard && s.ward !== unit.ward && s.name).map((s) => s.name);
      const context = await browser.newContext({ serviceWorkers: "block" });
      const page = await booted(context, `${BASE}#point=${point}&layers=county-commissioner`);
      const info = await cardText(page, "county-commissioner");
      const text = info.text || "";
      check(`the County Commission District card at ${point} names ${unit.city || "?"} ${unit.label || "?"} and its own commissioner alone`,
        !info.error && hits.length === 1 && / County$/.test(unit.city || "") && own.length === 1 &&
          own.every((n) => text.includes(n)) && !others.some((n) => text.includes(n)) &&
          text.includes(unit.label) && !!unit.drawnFrom && text.includes(unit.drawnFrom) &&
          /drawn here to within 4 metres/.test(text),
        `unit=${unit.city} ${unit.label} own=${own} text=${text.slice(0, 200)}`);
      await context.close();
    }
    for (const [where, point] of [["in Palm Beach County, whose districts are not drawn", "26.64429,-80.43360"],
                                  ["in Orange County, whose districts are not drawn", "28.56659,-81.29516"],
                                  ["in Jacksonville, whose council districts the City Council District layer draws", "30.32640,-81.65950"]]) {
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
      check(`the County Commission District layer hides ${where}`,
        hidden && stillOn && propsAt(districts, point).length === 0,
        `hidden=${hidden} layersOn=${stillOn}`);
      await context.close();
    }
  }

  // 10. TRIBAL GOVERNMENT. The nation, its seat, the land and the council
  //     expected are read from the shipped files at the point, so a weekly
  //     council refresh moves the expectation with the file; what is asserted
  //     is that each card agrees with them.
  //       - The Big Cypress Reservation names the Seminole Tribe of Florida,
  //         its seat in Hollywood, the land, every member of the council its
  //         own page names with the reservation each council member
  //         represents beside the name, and where the names come from.
  //       - The Hollywood Reservation names the same council: the tribe has
  //         one council for all its land.
  //       - The Miccosukee Reservation names nobody and says why: the tribe's
  //         site, read once by hand in a web browser on 2026-11-25, is its
  //         casino and resort site and gives nothing of its government.
  //       - The councils file is refused: the land still answers, naming the
  //         tribe and nobody on its council.
  //       - The State Capitol is on no tribal land, and the card says so in
  //         the layer's own words.
  //     Each point is the pole of inaccessibility of the piece's largest part
  //     as the shipped file draws it (shapely polylabel, 2026-11-12), 424 m to
  //     6,037 m from its edge.
  {
    const areas = shipped("tribal-areas.json");
    const councils = shipped("tribal-councils.json");
    const BIG_CYPRESS = "26.29485,-80.86671";
    const HOLLYWOOD = "26.03965,-80.21088";
    const MICCOSUKEE = "26.20500,-80.82496";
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
      await context.close();
      return { text: card.text || "", error: card.error,
               by: (l) => (fields.find((f) => f.label === l) || {}).value || "" };
    };

    {
      const land = propsAt(areas, BIG_CYPRESS);
      const p = land[0] || {};
      const council = (councils[p.aiannh] || {}).roster || [];
      const withDistrict = council.filter((m) => m.district);
      const c = await at(BIG_CYPRESS);
      check("the Big Cypress Reservation names the Seminole Tribe, its seat, the land and its whole council with each member's reservation, and where the names come from",
        land.length === 1 && council.length > 0 && withDistrict.length > 0 && !c.error &&
          c.by("Tribal government") === p.nation && p.nation === "Seminole Tribe of Florida" &&
          c.by("Seat of government") === "Hollywood, FL" &&
          c.by("Land") === "Big Cypress Reservation" &&
          council.every((m) => c.text.includes(m.name)) &&
          withDistrict.every((m) => c.text.includes(m.district)) &&
          c.text.includes("From the nation's own council page") &&
          c.text.includes("Where these names come from") &&
          c.by("Districts drawn here").indexOf("beside their name") !== -1 && !c.by("Why no names"),
        `land here=${land.length} council=${council.length} ${JSON.stringify(c.text.slice(0, 200))}`);
    }

    {
      const big = propsAt(areas, BIG_CYPRESS)[0] || {};
      const land = propsAt(areas, HOLLYWOOD);
      const p = land[0] || {};
      const council = (councils[p.aiannh] || {}).roster || [];
      const c = await at(HOLLYWOOD);
      check("the Hollywood Reservation names the same Seminole council as Big Cypress",
        land.length === 1 && !c.error && c.by("Land") === "Hollywood Reservation" &&
          council.length > 0 &&
          JSON.stringify(council) === JSON.stringify((councils[big.aiannh] || {}).roster) &&
          council.every((m) => c.text.includes(m.name)),
        `land here=${land.length} council=${council.length} ${JSON.stringify(c.text.slice(0, 160))}`);
    }

    {
      const land = propsAt(areas, MICCOSUKEE);
      const p = land[0] || {};
      const c = await at(MICCOSUKEE);
      check("the Miccosukee Reservation names nobody and says the tribe's site, read by hand, gives nothing of its government",
        land.length === 1 && !councils[p.aiannh] && !c.error &&
          c.by("Tribal government") === "Miccosukee Tribe of Indians" &&
          c.by("Why no names") === p.rosterWhy &&
          p.rosterWhy.indexOf("read by hand in a web browser") !== -1 &&
          p.rosterWhy.indexOf("No name is carried") !== -1 &&
          !c.text.includes("From the nation's own council page"),
        `land here=${land.length} ${JSON.stringify(c.text.slice(0, 200))}`);
    }

    {
      const p = propsAt(areas, BIG_CYPRESS)[0] || {};
      const council = (councils[p.aiannh] || {}).roster || [];
      const c = await at(BIG_CYPRESS, async (pg) => {
        await pg.route("**/data/app/tribal-councils.json", (r) => r.fulfill({ status: 503, body: "down" }));
      });
      const named = council.filter((m) => c.text.includes(m.name)).map((m) => m.name);
      check("the Tribal Government card still names the tribe, and names nobody on its council, when the councils file fails",
        !c.error && c.by("Tribal government") === "Seminole Tribe of Florida" &&
          council.length > 0 && named.length === 0,
        `named=${named.slice(0, 2)} ${JSON.stringify(c.text.slice(0, 160))}`);
    }

    {
      const off = await at(POINT);
      check("a point off tribal land is told so in the layer's own words",
        propsAt(areas, POINT).length === 0 &&
          off.text.indexOf("not on tribal land") !== -1 && off.text.indexOf("11 tribal areas") !== -1,
        JSON.stringify(off.text.slice(0, 120)));
    }
  }
  // 11. THE 103 CITIES, TOWNS AND VILLAGES OF 25,000 PEOPLE OR MORE NAME
  //     THEIR MAYOR AND COUNCIL, AND 25 CITIES' DISTRICTS ARE DRAWN
  //     (fl-city-councils.json and fl-city-wards.json, since 2026-11-29;
  //     Jacksonville's since 2026-12-06).
  //     The district at each point and every name are read from the shipped
  //     files, so the fixture moves with a rebuild. Each city point is the
  //     Census's internal point of the place (TIGERweb, read 2026-11-29) or a
  //     point fl/scripts/build_fl_city_wards.py holds inside a district.
  //       - The City card at the State Capitol names Tallahassee's five
  //         commissioners, elected by the whole city; in Miami it names the
  //         mayor and all 5 district members and says the City Council
  //         District layer draws its districts; in Jacksonville it names all
  //         20 and says the layer draws its districts; in Wellington
  //         it names all 5 and says the page was read once by hand; in Boca
  //         Raton it names 4 and says one seat is not named.
  //       - The district card names the district's own members alone and
  //         says the City card names the mayor; in Fort Pierce, where each
  //         district elects two, it names both; in Jacksonville, at the
  //         point build_fl_city_wards.py holds inside District 1, the
  //         district's own member.
  //       - In Hialeah and St. Petersburg no district is drawn, and the card
  //         says how many cities it draws.
  {
    const wards = shipped("fl-city-wards.json");
    const councils = shipped("fl-city-councils.json");
    const MIAMI = "25.81232,-80.19967";
    const JACKSONVILLE = "30.33591,-81.66176";
    const WELLINGTON = "26.64900,-80.26721";
    const BOCA = "26.37081,-80.10256";
    const namesOf = (rec) => (rec || { seats: [] }).seats.filter((s) => s.name).map((s) => s.name);
    const cities = [
      { point: POINT, geoid: "1270600", word: "Tallahassee", count: 5,
        want: [/elected by the whole city/],
        reject: [/read once by hand/, /City Council District layer draws/, /does not draw/, /Not named here/] },
      { point: MIAMI, geoid: "1245000", word: "Miami", count: 6,
        want: [/The City Council District layer draws Miami's districts/, /elected by District 5/],
        reject: [/read once by hand/, /does not draw/, /Seats not named/, /Not named here/] },
      { point: JACKSONVILLE, geoid: "1235000", word: "Jacksonville", count: 20,
        want: [/The City Council District layer draws Jacksonville's districts/, /elected by District 1/],
        reject: [/read once by hand/, /does not draw/, /Not named here/] },
      { point: WELLINGTON, geoid: "1275812", word: "Wellington", count: 5,
        want: [/read once by hand in a web browser/],
        reject: [/City Council District layer draws/, /does not draw/, /Which/, /Not named here/] },
      { point: BOCA, geoid: "1207300", word: "Boca Raton", count: 4,
        want: [/Seats not named/, /That is 1 of the 5 seats/],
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
      { point: MIAMI, geoid: "1245000", label: "District 5", word: "Miami", members: 1 },
      { point: "26.10181,-80.14518", geoid: "1224000", label: "District 4", word: "Fort Lauderdale", members: 1 },
      { point: "29.20250,-81.04081", geoid: "1216525", label: "Zone 6", word: "Daytona Beach", members: 1 },
      { point: "24.55155,-81.79787", geoid: "1236550", label: "District 6", word: "Key West", members: 1 },
      { point: "25.93441,-80.22345", geoid: "1245060", label: "Residential Area 3", word: "Miami Gardens", members: 1,
        whole: "The mayor, the vice mayor and one council member" },
      { point: "27.38563,-80.40602", geoid: "1224300", label: "District 2", word: "Fort Pierce", members: 2 },
      { point: "30.35554,-81.58464", geoid: "1235000", label: "District 1", word: "Jacksonville", members: 1,
        whole: "The mayor and five council members" }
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
      check(`the City Council District card in ${c.word} names ${unit.label || "?"} and its own members alone`,
        !info.error && hits.length === 1 && unit.label === c.label && unit.geoid === c.geoid &&
          mine.length === c.members && own.length === c.members &&
          own.every((n) => text.includes(n)) && !others.some((n) => text.includes(n)) &&
          text.includes(c.whole || MAYOR) &&
          !!unit.drawnFrom && unit.drawnFrom.includes(c.word) && text.includes(unit.drawnFrom),
        `unit=${unit.label} own=${own} text=${text.slice(0, 200)}`);
      await context.close();
    }

    for (const [where, point] of [
      ["Hialeah, which elects its council at large", "25.86994,-80.30287"],
      ["St. Petersburg, whose districts the whole city elects", "27.76361,-82.64564"]
    ]) {
      const context = await browser.newContext({ serviceWorkers: "block" });
      const page = await booted(context, `${BASE}#point=${point}&layers=city-ward`);
      const none = await cardText(page, "city-ward");
      check(`a point in ${where} is in no drawn district, and the card says how many cities it draws`,
        propsAt(wards, point).length === 0 && !none.error &&
          /not in a council district this map draws/.test(none.text || "") &&
          /25 Florida cities/.test(none.text || ""),
        (none.text || "").slice(0, 160));
      await context.close();
    }
  }

  // 12. VOTING PRECINCT, DRAWN COUNTY BY COUNTY FROM EACH COUNTY'S OWN MAP
  //     (fl-precincts.json, since 2026-11-29):
  //       - In downtown Miami the card names the Miami-Dade precinct the
  //         shipped file puts there, by number (the county names none), whose
  //         map it is, the date the county last edited its layer, and links
  //         the state's precinct lookup.
  //       - In Daytona Beach the card names the Volusia precinct and the
  //         lettered part of it the county draws separately.
  //       - In Jacksonville, Duval County, no precinct is drawn, and the card
  //         says which counties the map draws.
  {
    const precincts = shipped("fl-precincts.json");
    // measured 2026-11-29 in state-counties.json: inside Miami-Dade's outline
    // 11.8 km from its edge, Volusia's 7.6 km and Duval's 16.2 km
    const MIAMI = "25.77520,-80.19600";
    const DAYTONA = "29.21080,-81.02280";
    const DUVAL = "30.33591,-81.66176";
    const hits = propsAt(precincts, MIAMI);
    const unit = hits[0] || {};
    let context = await browser.newContext({ serviceWorkers: "block" });
    let page = await booted(context, `${BASE}#point=${MIAMI}&layers=voting-precinct`);
    const info = await cardText(page, "voting-precinct");
    const text = (info.text || "").replace(/\s+/g, " ");
    // the footer link is a sibling of the card body, so cardText() never sees it
    const link = await page.evaluate(() => {
      const el = document.getElementById("card-voting-precinct");
      const block = el && el.closest(".layer-block");
      const a = block && block.querySelector(".card-footer-link");
      return a ? { text: a.textContent.trim(), href: a.getAttribute("href") || "" } : { text: "", href: "" };
    });
    check("the Voting Precinct card in downtown Miami names the Miami-Dade precinct the shipped file puts there",
      !info.error && hits.length === 1 && unit.countyFips === "12086" && !!unit.number &&
        text.includes("Precinct " + unit.number) && /Miami-Dade County's layer of its voting precincts/.test(text) &&
        /The county last edited its precinct layer on/.test(text) && /No one to public office/.test(text) &&
        /Find your precinct through your Supervisor of Elections/.test(link.text) &&
        link.href.includes("dos.fl.gov"),
      `unit=${unit.key} link=${link.text} text=${text.slice(0, 220)}`);
    await context.close();
    const part = propsAt(precincts, DAYTONA)[0] || {};
    context = await browser.newContext({ serviceWorkers: "block" });
    page = await booted(context, `${BASE}#point=${DAYTONA}&layers=voting-precinct`);
    const vol = await cardText(page, "voting-precinct");
    const vtext = (vol.text || "").replace(/\s+/g, " ");
    check("the Voting Precinct card in Daytona Beach names the Volusia precinct and the part of it the county letters",
      !vol.error && part.countyFips === "12127" && !!part.part && vtext.includes("Precinct " + part.number) &&
        vtext.includes("Part " + part.part + ", which the county numbers separately within the precinct.") &&
        /Volusia County's layer of its election precincts/.test(vtext),
      `unit=${part.key} text=${vtext.slice(0, 220)}`);
    await context.close();
    context = await browser.newContext({ serviceWorkers: "block" });
    page = await booted(context, `${BASE}#point=${DUVAL}&layers=voting-precinct`);
    const none = await cardText(page, "voting-precinct");
    check("a point in Jacksonville, Duval County, is in no drawn precinct, and the card says which counties the map draws",
      propsAt(precincts, DUVAL).length === 0 && !none.error &&
        /in no precinct this map draws/.test(none.text || "") &&
        /15 of Florida's 67 counties/.test(none.text || "") && /Supervisor of Elections/.test(none.text || ""),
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
