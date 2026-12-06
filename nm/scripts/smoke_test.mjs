// Headless boot + behaviour smoke test, run in CI on every pull request
// (.github/workflows/smoke-test.yml). Serves the real index.html and drives it
// in Chromium via Playwright — the check the README's "Validation" section
// describes and that OPTIMIZATION_PLAYBOOK item 5 asked to actually commit.
//
// It deliberately depends only on the app shell (Leaflet from its CDN) and the
// same-origin data/app/*.json files — never on the live district APIs, which
// are flaky/blocked in CI. The four same-origin anchors (County, U.S. House,
// New Mexico Senate and House) are the deterministic ground truth,
// and every live service a check needs is stubbed.
//
// Run locally against a static server:
//     python3 -m http.server 8000 &
//     npm install playwright && BASE_URL=http://localhost:8000/nm/ node nm/scripts/smoke_test.mjs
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
const POINT = "35.68226,-105.93964"; // New Mexico State Capitol, 490 Old Santa Fe Trail, Santa Fe, Santa Fe County
const OFFLINE = ["county", "us-house", "nm-senate", "nm-house", "nm-judicial-district", "voting-precinct"];
const EXPECT_DISTRICT = { "county": "Santa Fe County", "us-house": "3", "nm-senate": "25", "nm-house": "47", "nm-judicial-district": "1st Judicial District", "voting-precinct": "Precinct 36" };
const NEGATIVE_POINT = "31.25000,-108.60000"; // Sonora, Mexico, just south of New Mexico's bootheel — outside New Mexico and outside every other instance in the fleet, and inside permalink_gate so the app answers the click and every shipped layer correctly returns nothing. Measured 2026-11-12: TIGERweb's state layer names no state here, because it is in Mexico (control: the New Mexico State Capitol returns New Mexico), none of the state's shipped boundary files contains it, and no outline in fleet-outlines.json does, nor any outline in the change that opens the last thirteen states. IT IS IN MEXICO, SO NO NEIGHBOUR'S GO-LIVE MOVES IT.
const APP_NAME = "districtry New Mexico";
const EXPECT_LAYERS = 18;
// ==== GENERATED:END smoke-config ====
// Instance constants this file owns (the worksheet emits the block above).
const EXPORTS_NAME = "NewMexicoExplorer";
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
  geometry: { type: "Point", coordinates: [-105.93964, 35.68226] },
  properties: {
    // the typed number: an answer without it shows the street instead of
    // a row (ENGINE geocoder-search runAddressSearch)
    housenumber: "16",
    street: "W Jones St",
    city: "Capital City",
    state: "New Mexico",
    postcode: "00000"
  }
};
// Contract stubs (their consuming checks are reference-fork scenarios,
// dropped from this instance's body):
const GAP_PROBE = { county: "statewide", label: "Statewide", lat: 35.68226, lng: -105.93964 };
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
// A point inside a feature: of a 19 x 19 grid over its box, the point nearest
// the box's middle that propsAt places in it (a county's middle can fall
// outside its own outline).
function pointIn(feature) {
  const fc = { features: [feature] };
  const g = feature.geometry;
  const coords = g.coordinates.flat(g.type === "Polygon" ? 1 : 2);
  const box = coords.reduce(([x0, x1, y0, y1], [x, y]) =>
    [Math.min(x0, x), Math.max(x1, x), Math.min(y0, y), Math.max(y1, y)],
  [Infinity, -Infinity, Infinity, -Infinity]);
  let best = null, bestD = Infinity;
  for (let i = 1; i < 20; i++) {
    for (let j = 1; j < 20; j++) {
      const p = `${(box[2] + (box[3] - box[2]) * j / 20).toFixed(5)},` +
        `${(box[0] + (box[1] - box[0]) * i / 20).toFixed(5)}`;
      const d = (i - 10) ** 2 + (j - 10) ** 2;
      if (d < bestD && propsAt(fc, p).length) { best = p; bestD = d; }
    }
  }
  return best;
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
      ["490 Old Santa Fe Trail, Santa Fe, NM 87501", "490 Old Santa Fe Trail, Santa Fe, NM 87501"], // NM state code — never strip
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
  //     ALL FIVE OF NEW MEXICO'S NEIGHBOURS ARE LIVE WHOLE-STATE APPS:
  //     Arizona, Colorado, Oklahoma, Texas and Utah. A click at each capitol
  //     must open that app. Each point sits inside its app's outline in
  //     fleet-outlines.json, which this check is what measures. This instance
  //     answers its own side from the state outline the wash retained, with no
  //     fetch.
  //
  //     The negative point, in Sonora, Mexico, just south of the bootheel, is
  //     outside every outline in the fleet and carries the stays-here half
  //     (1a2-ii); no state's go-live can move it.
  {
    const cases = [
      { name: "the Arizona State Capitol", lat: 33.4481, lng: -112.097, want: "https://districtry.com/az/" },
      { name: "the Colorado State Capitol", lat: 39.73924, lng: -104.9848, want: "https://districtry.com/co/" },
      { name: "the Oklahoma State Capitol", lat: 35.4922, lng: -97.5034, want: "https://districtry.com/ok/" },
      { name: "the Texas State Capitol", lat: 30.2747, lng: -97.7404, want: "https://districtry.com/tx/" },
      { name: "the Utah State Capitol", lat: 40.77749, lng: -111.888, want: "https://districtry.com/ut/" },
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
      check(`a click on ${c.name} from New Mexico opens ${c.want} with the point`, !!went, went || page.url());
      await context.close();
    }
  }

  // 1a2-ii. The half that keeps 1a2 honest: the negative point, in Sonora, Mexico, just south of the bootheel,
  //     is outside every outline in the fleet, so the click must stay HERE. A route to a sibling would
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
    check("a click at the negative point, outside every app's outline, stays in this app",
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
          links: el ? Array.from(el.querySelectorAll("a[href]")).map((a) => a.href) : [],
        };
      }, cid);
    }
    // A seat is a flat member record, or { seats, members } where a chamber
    // states every district in the several-member shape; each member named
    // must be on the card, with whatever of the office, the telephone, the
    // member's page and the e-mail address the roster carries for them.
    const seatMembers = (rec) => Array.isArray(rec.members) ? rec.members : [rec];
    const digits = (v) => String(v || "").replace(/\D/g, "");
    const memberOk = (m, text, dom, needParty) =>
      !!m.name && text.includes(m.name) &&
      (needParty ? !!m.party && text.toLowerCase().includes(String(m.party).toLowerCase())
        : !m.party && !/\b(Republican|Democrat(ic)?)\b/.test(text)) &&
      (!(m.capitolOffice || [])[0] || dom.all.includes(m.capitolOffice[0])) &&
      (!digits(m.phone) || digits(dom.all).includes(digits(m.phone).slice(-7))) &&
      (!m.url || dom.links.includes(new URL(m.url).href)) &&
      (!m.email || dom.mailto.includes(String(m.email).toLowerCase()));
    for (const [id, file, who, needParty] of [
      ["us-house", "congress-roster.json", "representative", true],
      ["nm-senate", "nm-senate-members.json", "senator", true],
      ["nm-house", "nm-house-members.json", "representative", true],
    ]) {
      // an at-large seat is keyed "0" in the congress roster, while the card
      // and EXPECT_DISTRICT name it "Congressional District (at Large)"
      const key = id === "us-house" && /at large/i.test(EXPECT_DISTRICT[id]) ? "0" : EXPECT_DISTRICT[id];
      const rec = shipped(file)[key] || {};
      const info = await cardText(page, id);
      const dom = await cardDom(id);
      const ms = seatMembers(rec);
      check(`${id} card names the ${who}${ms.length > 1 ? "s" : ""}, ${needParty ? "the party" : "no party"}, and what the roster carries for ${ms.length > 1 ? "each" : "them"}`,
        !info.error && ms.length > 0 && ms.every((m) => memberOk(m, info.text, dom, needParty)),
        `names=${ms.map((m) => m.name).join("; ")} mailto=${JSON.stringify(dom.mailto)} ${info.text.slice(0, 90)}`);
    }
    await context.close();
  }

  // 2a2. A ROSTER THAT FAILS TO LOAD NAMES NOBODY, while the district still
  //     classifies: the chamber factory degrades to the district number and
  //     the chamber's own member list rather than inventing a name.
  {
    const id = "nm-house";
    const rec = shipped("nm-house-members.json")[EXPECT_DISTRICT[id]] || {};
    const names = (Array.isArray(rec.members) ? rec.members : [rec]).map((m) => m.name).filter(Boolean);
    const context = await browser.newContext({ serviceWorkers: "block" });
    const page = await booted(context, `${BASE}#point=${POINT}&layers=${id}`, async (p) => {
      await p.route("**/data/app/nm-house-members.json", (r) => r.fulfill({ status: 503, body: "down" }));
    });
    const info = await cardText(page, id);
    const text = info.text || "";
    check("nm-house still classifies and names nobody when its roster fails",
      !info.error && text.includes(EXPECT_DISTRICT[id]) &&
        names.length > 0 && names.every((n) => !text.includes(n)),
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
  //    fire-station is 692 points in New Mexico's envelope (measured
  //    2026-11-12), under the 2,000-record cap the service reports as HTTP 200
  //    + exceededTransferLimit rather than an error, so more stations would put
  //    the rest on a second page. A loader that lost the pager would then drop
  //    real stations without a word while the nearest-3 card looked correct
  //    near whichever stations page one held. The source manifest's count row
  //    cannot see that, because returnCountOnly is not subject to
  //    maxRecordCount and answers the true count whatever the client does. This
  //    is the check that can.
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
      attributes: { NAME: `FAR STATION ${i}`, ADDRESS: "1 Far Rd", CITY: "Farmington", STATE: "NM", ZIPCODE: "87401" },
      geometry: { x: -108.2187, y: 36.7281 },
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
                              CITY: "Santa Fe", STATE: "NM", ZIPCODE: "87501" },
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
      /Santa Fe, NM/.test(text), text.slice(0, 140));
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
  //    wrong in a way a reader would see: (a) the City, Town or Village card
  //    states the kind the Census records for an incorporated place, and an
  //    affix the card does not know produces NO type row rather than an
  //    improvised one; (b) a place the Census records as an inactive government
  //    says so and says who governs there, rather than calling it a
  //    general-purpose local government; (c) the school district cards name the
  //    district. A point outside every incorporated place is held in 7c
  //    instead, against the shipped archive, because an empty stub answer is
  //    not what the service sends.
  {
    // a ring around the State Capitol, the point every case selects
    const RING = [[-106.19, 35.43], [-105.69, 35.43], [-105.69, 35.93], [-106.19, 35.93], [-106.19, 35.43]];
    function esriBody(props) {
      return JSON.stringify({
        geometryType: "esriGeometryPolygon",
        spatialReference: { wkid: 4326 },
        fields: Object.keys(props || {}).map((n) => ({ name: n, type: "esriFieldTypeString", alias: n })),
        features: props ? [{ attributes: props, geometry: { rings: [RING] } }] : []
      });
    }
    const PLACES = "Places_CouSub_ConCity_SubMCD/MapServer/4";
    const COUSUB = "Places_CouSub_ConCity_SubMCD/MapServer/1";
    const cases = [
      {
        name: "a city names itself an incorporated city",
        layer: "municipality", service: PLACES,
        props: { GEOID: "3570500", NAME: "Santa Fe city", BASENAME: "Santa Fe", STATE: "35", LSADC: "25", FUNCSTAT: "A" },
        want: [/Santa Fe city/, /Incorporated city — a general-purpose local government over this point, alongside the county/,
          /Mayor/, /Councilor, District 1/, /How the seats are elected/, /elected by the whole city/],
        reject: [/inactive government/, /Not named here/]
      },
      {
        name: "a town names itself an incorporated town",
        layer: "municipality", service: PLACES,
        props: { GEOID: "3506970", NAME: "Bernalillo town", BASENAME: "Bernalillo", STATE: "35", LSADC: "43", FUNCSTAT: "A" },
        want: [/Bernalillo town/, /Incorporated town — a general-purpose local government/, /Not named here/],
        reject: [/Incorporated city/]
      },
      {
        name: "a village names itself an incorporated village",
        layer: "municipality", service: PLACES,
        props: { GEOID: "3503400", NAME: "Angel Fire village", BASENAME: "Angel Fire", STATE: "35", LSADC: "47", FUNCSTAT: "A" },
        want: [/Angel Fire village/, /Incorporated village — a general-purpose local government/, /Not named here/],
        reject: [/Incorporated city/, /Incorporated town/]
      },
      {
        name: "an inactive town says it is not a working government and who governs there",
        layer: "municipality", service: PLACES,
        props: { GEOID: "3599997", NAME: "Example town", BASENAME: "Example", STATE: "35", LSADC: "43", FUNCSTAT: "I" },
        want: [/Example town/, /records this town as an inactive government/, /The county governs here/],
        reject: [/a general-purpose local government over this point/]
      },
      {
        name: "an affix the card does not carry prints NO type row",
        layer: "municipality", service: PLACES,
        props: { GEOID: "3599999", NAME: "Nowhere borough", BASENAME: "Nowhere", STATE: "35", LSADC: "21", FUNCSTAT: "A" },
        want: [/Nowhere borough/, /Not named here/,
          /Albuquerque, Las Cruces, Rio Rancho, Santa Fe,\s+Roswell, Farmington, Hobbs, Clovis, Carlsbad and Alamogordo/],
        reject: [/local government over this point/]
      },
      {
        name: "the unified school district card names the district",
        layer: "school-district-unified", service: "School/MapServer/0",
        props: { GEOID: "3502370", NAME: "Santa Fe Public Schools", STATE: "35", LOGRADE: "PK", HIGRADE: "12" },
        want: [/Santa Fe Public Schools/],
        reject: []
      },
      {
        name: "a census county division names itself and its county and says no one is elected from it",
        layer: "county-subdivision", service: COUSUB,
        props: { GEOID: "3504992820", NAME: "Santa Fe CCD", BASENAME: "Santa Fe", STATE: "35", COUNTY: "049", LSADC: "22", FUNCSTAT: "S" },
        want: [/Santa Fe/, /Santa Fe County/, /no one is elected from it/, /no township governments/, /outside a city, town or village the county governs/],
        reject: [/Santa Fe CCD/]
      },
      {
        name: "a subdivision the Census records as nonfunctioning says so",
        layer: "county-subdivision", service: COUSUB,
        props: { GEOID: "3504992820", NAME: "Santa Fe CCD", BASENAME: "Santa Fe", STATE: "35", COUNTY: "049", LSADC: "22", FUNCSTAT: "N" },
        want: [/Santa Fe/, /no functioning government/],
        reject: [/draws/]
      },
      {
        name: "a status code the card does not carry prints NO government row",
        layer: "county-subdivision", service: COUSUB,
        props: { GEOID: "3504992820", NAME: "Santa Fe CCD", BASENAME: "Santa Fe", STATE: "35", COUNTY: "049", LSADC: "22", FUNCSTAT: "A" },
        want: [/Santa Fe/, /Santa Fe County/],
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
  //     quietly sending every click to the Census. the State Capitol is in
  //     Santa Fe city, Santa Fe Public Schools (TIGERweb, read 2026-11-12,
  //     which the archives are mirrored from); a card with no answer there
  //     must be empty.
  {
    const layers = "municipality,school-district-unified";
    for (const at of [
      { name: "the State Capitol", point: POINT, muni: /Santa Fe city/, uni: /Santa Fe Public Schools/ },
    ]) {
      const context = await browser.newContext({ serviceWorkers: "block" });
      const census = [];
      const page = await booted(context, `${BASE}#point=${at.point}&layers=${layers}`, async (p) => {
        await p.route("**/tigerweb.geo.census.gov/**", (r) => { census.push(r.request().url()); r.abort(); });
      });
      const muni = await cardText(page, "municipality");
      check(`the municipality archive answers at ${at.name} with no Census request`,
        !muni.error && (at.muni ? at.muni.test(muni.text) : muni.empty) &&
          census.every((u) => !/Places_CouSub_ConCity_SubMCD/.test(u)),
        `census=${census.length} ${muni.text.slice(0, 120)}`);
      const cards = {
        uni: await cardText(page, "school-district-unified"),
      };
      const schoolOk = Object.keys(cards).every((k) => {
        const c = cards[k];
        return !c.error && (at[k] ? at[k].test(c.text) : c.empty);
      });
      check(`the school district archive${Object.keys(cards).length > 1 ? "s answer" : " answers"} at ${at.name} with no Census request`,
        schoolOk && census.every((u) => !/School\/MapServer/.test(u)),
        `census=${census.length} ` + Object.keys(cards).map((k) => `${k}: ${cards[k].text.slice(0, 50)}`).join(" | "));
      await context.close();
    }
  }

  // 7c. MOST OF NEW MEXICO IS IN NO INCORPORATED PLACE, AND THE CARD SAYS
  //     SO. A point in Lincoln County (33.50000, -105.00000) is outside
  //     every incorporated place (TIGERweb's layer 4 answered no place there
  //     on 2026-11-12, and Santa Fe city at the Capitol, the control), so
  //     the archive answers nothing there and the card must say the point is
  //     outside every one and who governs it, rather than name a nearby
  //     place or read as a failed lookup. The Census is unreachable, so the
  //     archive is what answers.
  {
    const NO_PLACE = "33.50000,-105.00000";
    const context = await browser.newContext({ serviceWorkers: "block" });
    const census = [];
    const page = await booted(context, `${BASE}#point=${NO_PLACE}&layers=municipality`, async (p) => {
      await p.route("**/tigerweb.geo.census.gov/**", (r) => { census.push(r.request().url()); r.abort(); });
    });
    const muni = await cardText(page, "municipality");
    check("a point in Lincoln County says it is in no incorporated place and who governs it",
      !muni.error && muni.empty && /This point is not in any city, town or village/.test(muni.text) && /the county is the general-purpose local government there/.test(muni.text) &&
        census.every((u) => !/Places_CouSub_ConCity_SubMCD/.test(u)),
      `census=${census.length} ${muni.text.slice(0, 120)}`);
    await context.close();
  }


  // 7e. THE COUNTY SUBDIVISION ARCHIVE ANSWERS, WITH THE CENSUS
  //     UNREACHABLE. The State Capitol is in Santa Fe CCD, Santa Fe County
  //     (TIGERweb's layer 1, read 2026-11-27, which the archive is mirrored
  //     from). An archive that stopped being read would send the click to
  //     the Census, which this check refuses.
  {
    for (const [where, point, want] of [
      ["the State Capitol", POINT, [/Santa Fe/, /Santa Fe County/, /no one is elected from it/]]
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
  //    85607 (an Arizona ZIP (Douglas)) whatever point is asked, so a
  //    regression that drops `coverage` shows the block AND renders that ZIP at
  //    the negative point, which is the harm a reader would see. The in-state
  //    half is equally load-bearing: coverage fails OPEN, so a test that only
  //    asserted hiding would also pass on a layer that had stopped working
  //    altogether. Each half refuses the archive first, so the live path is
  //    the one tested.
  //
  //    The negative point is the worksheet's own, in Sonora, Mexico, just south
  //    of the bootheel, outside the state outline, which is what the coverage
  //    test reads.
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
          geometry: { rings: [[[-109.1, 30.8], [-105.4, 30.8], [-105.4, 36.2], [-109.1, 36.2], [-109.1, 30.8]]] }
        }]
      });
    }

    // in state: the layer answers, and answers from the stub
    {
      const context = await browser.newContext({ serviceWorkers: "block" });
      const page = await booted(context, `${BASE}#point=${POINT}&layers=zip-code`, async (p) => {
        await p.route("**/data/app/tiles/zip-code.pmtiles", (r) => r.abort());
        await p.route(`**/${ZCTA}/query**`, (r) =>
          r.fulfill({ status: 200, contentType: "application/json", body: zctaBody("87501") }));
      });
      const info = await cardText(page, "zip-code");
      check("zip-code answers inside New Mexico (coverage fails open, so this half matters)",
        !info.error && /87501/.test(info.text || ""),
        (info.text || "").slice(0, 90));
      await context.close();
    }

    // out of state: the layer HIDES, and the stubbed ZIP never renders
    {
      const context = await browser.newContext({ serviceWorkers: "block" });
      const page = await booted(context, `${BASE}#point=${NEGATIVE_POINT}&layers=zip-code`, async (p) => {
        await p.route("**/data/app/tiles/zip-code.pmtiles", (r) => r.abort());
        await p.route(`**/${ZCTA}/query**`, (r) =>
          r.fulfill({ status: 200, contentType: "application/json", body: zctaBody("85607") }));
      });
      const hidden = await page
        .waitForFunction(() => {
          const box = document.getElementById("toggle-zip-code");
          const block = box && box.closest(".layer-block");
          return block && block.hidden === true;
        }, null, { timeout: QUERY_TIMEOUT })
        .then(() => true, () => false);
      const info = await cardText(page, "zip-code");
      const leaked = /85607/.test(info.text || "");
      const stillOn = await page.evaluate(
        (n) => window[n].state.layersOn["zip-code"] === true, EXPORTS_NAME);
      check("zip-code hides outside New Mexico rather than naming an Arizona ZIP (Douglas)",
        hidden && !leaked && stillOn,
        `hidden=${hidden} leaked=${leaked} layersOn=${stillOn} text=${(info.text || "").slice(0, 90)}`);
      await context.close();
    }
  }

  // 9. THE COUNTY CARD NAMES THE BOARD OF COUNTY COMMISSIONERS, and the County
  //    Commission District card names the Capitol's district and its
  //    commissioner. Which county and district hold the Capitol, and who is
  //    named, are read from the shipped files, so the fixture moves with a
  //    rebuild. The card must say where the names come from, mark a seat whose
  //    term ends this year, and say who takes office on January 1, 2027.
  {
    const counties = shipped("state-counties.json");
    const at = propsAt(counties, POINT)[0] || {};
    const boards = shipped("nm-county-commissioners.json");
    const board = boards[String(at.GEOID)] || { seats: [] };
    const context = await browser.newContext({ serviceWorkers: "block" });
    const page = await booted(context, `${BASE}#point=${POINT}&layers=county,county-commissioner`);
    const info = await cardText(page, "county");
    const text = info.text || "";
    const names = board.seats.map((s) => s.name);
    const want = [/the Secretary of State's election records/, /appointed in their place/,
      /term ends December 31, 2026/, /From January 1, 2027/];
    const missing = want.filter((re) => !re.test(text)).concat(names.filter((n) => !text.includes(n)));
    check("the County card at the Capitol names the county and every commissioner on its board",
      !info.error && !!at.NAME && text.includes(at.NAME) && names.length >= 3 && missing.length === 0,
      `file=${at.NAME} seats=${names.length} missing=${missing} text=${text.slice(0, 120)}`);
    const district = propsAt(shipped("nm-commission-districts.json"), POINT)[0] || {};
    const mine = board.seats.find((s) => s.seat === `District ${district.seat}`) || {};
    const dinfo = await cardText(page, "county-commissioner");
    const dtext = dinfo.text || "";
    check("the County Commission District card at the Capitol names its district and commissioner",
      !dinfo.error && !!district.label && dtext.includes(district.label) && !!mine.name &&
        dtext.includes(mine.name) && /drawn here to within 4 metres/.test(dtext),
      `district=${district.label} commissioner=${mine.name} text=${dtext.slice(0, 120)}`);
    await context.close();
  }

  // 9c. A SEAT HELD BY AN APPOINTEE. The first seat the shipped file marks
  //     appointed (scripts/county_appointees.py) is opened at a point inside
  //     its county, and the County card must name the appointee and mark the
  //     seat appointed, with the date where the file carries one. Read from
  //     the file, so the fixture moves with a rebuild; a file with no
  //     appointee has nothing to show here.
  {
    const counties = shipped("state-counties.json");
    const boards = shipped("nm-county-commissioners.json");
    const [geoid, seat] = Object.entries(boards).filter(([g]) => !g.startsWith("_"))
      .flatMap(([g, b]) => (b.seats || []).filter((s) => s.source).map((s) => [g, s]))[0] || [];
    if (!seat) {
      check("no seat in the shipped file is held by an appointee, so no card shows one", true, "");
    } else {
      const feature = counties.features.find((f) => f.properties.GEOID === geoid);
      const point = feature && pointIn(feature);
      const context = await browser.newContext({ serviceWorkers: "block" });
      const page = await booted(context, `${BASE}#point=${point}&layers=county`);
      const info = await cardText(page, "county");
      const text = plain(info.text);
      const mark = seat.appointed ? `appointed ${longDate(seat.appointed)}` : "appointed";
      check(`the County card in ${boards[geoid].county} names ${seat.name}, appointed to ${seat.seat}, and marks the seat appointed`,
        !info.error && !!point && text.includes(seat.name) && text.includes(mark) &&
          /A seat marked appointed/.test(text),
        `point=${point} mark=${mark} text=${text.slice(0, 200)}`);
      await context.close();
    }
  }

  // 10. TRIBAL GOVERNMENT. The nation, its seat and the land expected are
  //     read from the shipped file at the point, so a rebuild moves the
  //     expectation with the file; what is asserted is that each card agrees
  //     with it, and with where each name and seat came from.
  //       - The Fort Sill Apache Indian Reservation, 0.121 km² in Luna County,
  //         names a tribe the Bureau of Indian Affairs seats at Apache,
  //         Oklahoma, and links its site.
  //       - Nambe Pueblo takes the town the Bureau gives, Santa Fe, and the
  //         Bureau lists no site for the pueblo, so the card links nothing.
  //       - The New Mexico part of the Navajo Nation Reservation names a
  //         nation seated in Arizona and the 54 chapters the Census draws on
  //         its ground here, and names the nation's whole council.
  //       - The Capitol is on no tribal land, and the card says so in the
  //         layer's own words.
  //     Each point is the pole of inaccessibility of the largest part of the
  //     piece inside this app's coverage outline, as the shipped files draw
  //     them (shapely polylabel, 2026-11-13): 141 m, 3.3 km and 34.8 km from its edge.
  {
    const areas = shipped("tribal-areas.json");
    const councils = shipped("tribal-councils.json");
    const FORT_SILL = "32.24134,-107.42220";
    const NAMBE = "35.88465,-105.95435";
    const NAVAJO = "36.25684,-108.65850";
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
      return { text: card.text || "", error: card.error, link, labels: fields.map((f) => f.label),
               by: (l) => (fields.find((f) => f.label === l) || {}).value || "" };
    };

    {
      const land = propsAt(areas, FORT_SILL);
      const p = land[0] || {};
      const c = await at(FORT_SILL);
      check("the Fort Sill Apache Indian Reservation names a tribe seated in Oklahoma and links its site",
        land.length === 1 && !c.error &&
          c.by("Tribal government") === p.nation && p.nation === "Fort Sill Apache Tribe of Oklahoma" &&
          c.by("Land") === "Fort Sill Apache Indian Reservation" &&
          c.by("Seat of government") === "Apache, OK" &&
          c.labels.indexOf("Recognized by") === -1 &&
          !!p.url && c.link.text === p.nation + " (official)" && c.link.href === p.url &&
          c.by("Why no names") === p.rosterWhy && p.rosterWhy.indexOf("Not carried yet") !== -1,
        `land here=${land.length} link=${JSON.stringify(c.link)} labels=${JSON.stringify(c.labels)} ${JSON.stringify(c.text.slice(0, 160))}`);
    }

    {
      const land = propsAt(areas, NAMBE);
      const p = land[0] || {};
      const c = await at(NAMBE);
      check("Nambe Pueblo takes the Bureau's town, Santa Fe, links nothing, and says why it names nobody",
        land.length === 1 && !c.error &&
          c.by("Tribal government") === p.nation && p.nation === "Pueblo of Nambe, New Mexico" &&
          c.by("Land") === "Nambe Pueblo" &&
          c.by("Seat of government") === "Santa Fe, NM" &&
          c.labels.indexOf("Recognized by") === -1 &&
          p.url === null && c.link.text === "" && !c.text.includes("(official)") &&
          c.by("Why no names") === p.rosterWhy && p.rosterWhy.indexOf("no site of the nation's own") !== -1,
        `land here=${land.length} link=${JSON.stringify(c.link)} labels=${JSON.stringify(c.labels)} ${JSON.stringify(c.text.slice(0, 160))}`);
    }

    {
      const land = propsAt(areas, NAVAJO);
      const p = land[0] || {};
      const council = (councils[p.aiannh] || {}).roster || [];
      const c = await at(NAVAJO);
      check("the New Mexico part of the Navajo Nation Reservation names a nation seated in Arizona and its 54 chapters there, and names its whole council",
        land.length === 1 && !c.error &&
          council.length > 0 && council.every((m) => c.text.includes(m.name)) &&
          c.text.includes("From the nation's own council page") &&
          c.text.includes("Where these names come from") && !c.by("Why no names") &&
          c.by("Tribal government") === p.nation && p.nation === "Navajo Nation, Arizona, New Mexico & Utah" &&
          c.by("Land") === "Navajo Nation Reservation" &&
          c.by("Seat of government") === "Window Rock, AZ" &&
          c.labels.indexOf("Recognized by") === -1 &&
          !!p.url && c.link.text === p.nation + " (official)" && c.link.href === p.url &&
          p.shareInState < 1 &&
          c.by("Population") === p.populationNote &&
          p.populationNote.indexOf("lies in New Mexico") !== -1 &&
          (p.districts || []).length === 54 &&
          c.by("Districts drawn here") === p.districtsNote &&
          (p.districts || []).every((d) => p.districtsNote.indexOf(d) !== -1),
        `land here=${land.length} link=${JSON.stringify(c.link)} labels=${JSON.stringify(c.labels)} ${JSON.stringify(c.text.slice(0, 160))}`);
    }

    {
      const off = await at(POINT);
      check("a point off tribal land is told so in the layer's own words",
        propsAt(areas, POINT).length === 0 &&
          off.text.indexOf("not on tribal land") !== -1 && off.text.indexOf("37 tribal areas") !== -1,
        JSON.stringify(off.text.slice(0, 120)));
    }
  }
  // 11. THE TEN CITIES OF 25,000 PEOPLE OR MORE NAME THEIR MAYOR AND COUNCIL,
  //     AND THE DISTRICTS OR WARDS OF EIGHT OF THEM ARE DRAWN
  //     (nm-city-councils.json and nm-city-wards.json, since 2026-11-28). The
  //     district at each point and every name are read from the shipped
  //     files, so the fixture moves with a rebuild. Each district point is
  //     800 m or more inside its district on the map it is drawn from
  //     (city_ward_maps --check holds it there).
  //       - The City card at the Capitol, in Santa Fe, names the mayor and all
  //         8 councilors and says the City Council District layer draws the
  //         city's districts; in Albuquerque it names all 10; in Las Cruces it
  //         names all 7, says the page was read once by hand and that this app
  //         does not draw the city's districts yet; in Farmington it names
  //         all 5 and says the same of its districts.
  //       - The district card in each of the eight drawn cities names the
  //         district's own members alone (one, or two where the city elects
  //         two per district) and says the whole city elects the mayor; in
  //         Rio Rancho's District 2, which the city's page shows vacant, it
  //         says the seat is vacant.
  //       - In South Valley, which no city governs, no district is drawn, and
  //         the card says which cities it draws.
  {
    const wards = shipped("nm-city-wards.json");
    const councils = shipped("nm-city-councils.json");
    const ALBUQUERQUE = "35.12620,-106.71228";
    const RIO_RANCHO = "35.30323,-106.69890";
    const SANTA_FE = "35.62171,-106.06461";
    const ROSWELL = "33.36756,-104.53993";
    const HOBBS = "32.75937,-103.21242";
    const CLOVIS = "34.51934,-103.16534";
    const CARLSBAD = "32.43319,-104.26821";
    const ALAMOGORDO = "32.89764,-105.92616";
    const LAS_CRUCES = "32.32644,-106.78970";
    const FARMINGTON = "36.75383,-108.18053";
    const SOUTH_VALLEY = "35.00862,-106.68222";
    const namesOf = (rec) => (rec || { seats: [] }).seats.filter((s) => s.name).map((s) => s.name);
    const cities = [
      { point: POINT, geoid: "3570500", word: "Santa Fe city", count: 9,
        want: [/City Council District layer draws Santa Fe's districts/, /Councilor, District 1/,
          /elected by District 1/, /elected by the whole city/], reject: [/read once by hand/] },
      { point: ALBUQUERQUE, geoid: "3502000", word: "Albuquerque city", count: 10,
        want: [/City Council District layer draws Albuquerque's districts/, /Councilor, District 9/],
        reject: [/read once by hand/] },
      { point: LAS_CRUCES, geoid: "3539380", word: "Las Cruces city", count: 7,
        want: [/read once by hand in a web browser/, /does not draw Las Cruces's districts yet/],
        reject: [/City Council District layer draws/] },
      { point: FARMINGTON, geoid: "3525800", word: "Farmington city", count: 5,
        want: [/does not draw Farmington's districts yet/],
        reject: [/read once by hand/, /City Council District layer draws/] }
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
          c.want.every((re) => re.test(text)) && !c.reject.some((re) => re.test(text)) &&
          !/Not named here/.test(text),
        `names=${names.length} missing=${missing} text=${text.slice(0, 200)}`);
      await context.close();
    }

    const cases = [
      { point: ALBUQUERQUE, geoid: "3502000", label: "District 1", word: "Albuquerque", members: 1 },
      { point: RIO_RANCHO, geoid: "3563460", label: "District 2", word: "Rio Rancho", members: 1, vacant: true },
      { point: SANTA_FE, geoid: "3570500", label: "District 3", word: "Santa Fe", members: 2 },
      { point: ROSWELL, geoid: "3564930", label: "Ward 4", word: "Roswell", members: 2 },
      { point: HOBBS, geoid: "3532520", label: "District 5", word: "Hobbs", members: 1 },
      { point: CLOVIS, geoid: "3516420", label: "District 1", word: "Clovis", members: 2 },
      { point: CARLSBAD, geoid: "3512150", label: "District 2", word: "Carlsbad", members: 2 },
      { point: ALAMOGORDO, geoid: "3501780", label: "District 3", word: "Alamogordo", members: 1 }
    ];
    for (const c of cases) {
      const rec = councils[c.geoid] || { seats: [] };
      const hits = propsAt(wards, c.point);
      const unit = hits[0] || {};
      const mine = rec.seats.filter((s) => s.byWard && s.ward === unit.ward);
      const own = mine.filter((s) => s.name).map((s) => s.name);
      const vacant = mine.filter((s) => s.vacant).length;
      const others = rec.seats.filter((s) => s.byWard && s.ward !== unit.ward && s.name).map((s) => s.name);
      const context = await browser.newContext({ serviceWorkers: "block" });
      const page = await booted(context, `${BASE}#point=${c.point}&layers=city-ward`);
      const info = await cardText(page, "city-ward");
      const text = info.text || "";
      check(`the City Council District card in ${c.word} names ${unit.label || "?"} and its own ${c.members === 1 ? "member" : "members"} alone`,
        !info.error && hits.length === 1 && unit.label === c.label && unit.geoid === c.geoid &&
          mine.length === c.members && vacant === (c.vacant ? 1 : 0) &&
          own.every((n) => text.includes(n)) && !others.some((n) => text.includes(n)) &&
          (!c.vacant || /Vacant[\s\S]*own page shows this seat as vacant/.test(text)) &&
          /Elected by the whole city\s*The mayor\./.test(text) &&
          !!unit.drawnFrom && unit.drawnFrom.includes(c.word) && text.includes(unit.drawnFrom),
        `unit=${unit.label} own=${own} vacant=${vacant} text=${text.slice(0, 200)}`);
      await context.close();
    }

    const context = await browser.newContext({ serviceWorkers: "block" });
    const page = await booted(context, `${BASE}#point=${SOUTH_VALLEY}&layers=city-ward`);
    const none = await cardText(page, "city-ward");
    check("a point in South Valley is in no drawn district, and the card says which cities it draws",
      propsAt(wards, SOUTH_VALLEY).length === 0 && propsAt(wards, LAS_CRUCES).length === 0 &&
        propsAt(wards, FARMINGTON).length === 0 && !none.error &&
        /not in a council district this map draws/.test(none.text || "") &&
        /Albuquerque, Rio Rancho, Santa Fe, Hobbs, Clovis, Carlsbad and\s+Alamogordo and the wards of Roswell/.test(none.text || "") &&
        /Las Cruces and Farmington\s+included/.test(none.text || ""),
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
