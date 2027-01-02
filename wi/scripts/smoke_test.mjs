// Headless boot + behaviour smoke test, run in CI on every pull request
// (.github/workflows/smoke-test.yml). Serves the real index.html and drives it
// in Chromium via Playwright — the check the README's "Validation" section
// describes and that OPTIMIZATION_PLAYBOOK item 5 asked to actually commit.
//
// It deliberately depends only on the app shell (Leaflet from its CDN) and the
// same-origin data/app/*.json files — never on the live district APIs, which
// are flaky/blocked in CI. The three no-API layers (school board, IL Supreme
// Court, Board of Review) are the deterministic ground truth.
//
// Run locally against a static server:
//     python3 -m http.server 8000 &
//     npm install playwright && node scripts/smoke_test.mjs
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
const POINT = "44.89804,-89.75782"; // inside Marathon County
const OFFLINE = ["county", "wi-circuit-court", "wi-court-of-appeals", "us-house", "school-district-unified", "wi-senate", "wi-assembly", "county-board", "wtcs-district"];
const EXPECT_DISTRICT = { "county": "Marathon County", "wi-circuit-court": "Marathon County Circuit Court", "wi-court-of-appeals": "Court of Appeals District III", "us-house": "7", "school-district-unified": "Marathon City School District", "wi-senate": "29", "wi-assembly": "86", "county-board": "35", "wtcs-district": "Northcentral Technical College District" };
const NEGATIVE_POINT = "47.39000,-92.97000"; // off the northwest corner of Wisconsin — outside the state and every starter layer. IT IS INSIDE MINNESOTA, AND IT CANNOT BE MOVED SOMEWHERE THAT IS NOBODY'S: sampling permalink_gate every 0.25 degrees and naming each point's state off TIGERweb, all 609 points land in a state and the 300 outside Wisconsin are Michigan (163), Minnesota (76), Iowa (47) and Illinois (14) — three of those are live instances today, so moving the point into one would break this test now rather than at Minnesota's go-live, and the Great Lakes are no refuge either (a control in open Lake Michigan returns Michigan). So the point stays. Until 2026-10-13 the checks that select it refused ../fleet-outlines.json, because the map then switched apps whenever its centre crossed into a sibling's state; panning no longer does that, so they refuse nothing. Wisconsin asserts nothing about fleet routing.
const APP_NAME = "districtry Wisconsin";
const EXPECT_LAYERS = 32;
// ==== GENERATED:END smoke-config ====
// Fork-specific smoke-test constants (the reference repo hoists its own set
// here). The template's CHI-scenario checks are dropped at build time, so the
// GAP_PROBE / MOVE_POINT / STRAGGLER_* names below are contract stubs — the
// span's consumers keep the names resolvable; grow real fixtures (and restore
// the corresponding checks from the reference repo's smoke_test.mjs) as this
// fork ships the layers they exercise.
const EXPORTS_NAME = "WisconsinExplorer";
const PORTAL_HOST = "data.invalid"; // must stay a non-empty hostname: an empty string would abort every request
// Geocoder type-ahead fixture: RAW carries an embedded unit the app's cleaner
// must strip to CLEANED; the Photon STUB answers only CLEANED, so the check
// proves the strip-and-retry path with no live network.
const GEOCODER_QUERY_RAW = "100 N Capitol Ave Suite 200, Capital City";
const GEOCODER_UNIT_FRAGMENT = "Suite 200";
const GEOCODER_QUERY_CLEANED = "100 N Capitol Ave, Capital City";
const GEOCODER_STUB_FEATURE = {
  type: "Feature",
  geometry: { type: "Point", coordinates: [-89.56, 44.90] },
  properties: {
    housenumber: "100",
    street: "N Capitol Ave",
    city: "Capital City",
    state: "Wisconsin",
    postcode: "00000"
  }
};
// Contract stubs (their consuming checks are reference-fork scenarios,
// dropped from this template's body):
const GAP_PROBE = { county: "statewide", label: "Statewide", lat: 44.90, lng: -89.56 };
const MOVE_POINT = { lat: 0, lng: 0, district: "0" };
const STRAGGLER_FILE = "data/app/state-counties.json";
const STRAGGLER_POINT = "0,0";
// Layers expected to HIDE (not merely report no district) at NEGATIVE_POINT.
// The starter layers declare no coverage() test, so they all take the honest
// "no district here" branch instead.
//
// ZIP CODE IS THE ONE THAT HIDES, and it is checked here rather than left to
// validate_sources.py BECAUSE THE TEST IS OFFLINE. A ZCTA has no state field,
// so the layer's query carries no STATE='55' filter and outside Wisconsin the live
// fallback answers a neighbouring state's ZIP code — on ground every other
// statewide card here correctly declines. What keeps that from reaching a
// reader is the layer's coverage() test, which reads the shipped state outline
// (same-origin, cache-first) and needs no third party at all, so the browser
// can prove it in both directions: hidden at the negative point (2b) and NOT
// hidden at the anchor (2a2). Both halves are needed — a hide test alone passes
// for a layer that is hidden everywhere.
const NEGATIVE_HIDDEN = ["zip-code"];
// The ids checked at the negative point: the offline anchors plus every
// coverage-declaring layer above, deduped in case one is already an anchor.
const NEGATIVE_IDS = OFFLINE.concat(NEGATIVE_HIDDEN.filter((id) => !OFFLINE.includes(id)));
const BOOT_TIMEOUT = 45000; // Leaflet CDN + first paint on a cold CI runner
const QUERY_TIMEOUT = 25000;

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
    // The coverage-band half selects NEGATIVE_POINT, which is in Minnesota,
    // and setSelectedPoint PANS there. Until 2026-10-13 that put the map's
    // centre in a sibling's state and the pan hand-off navigated away
    // mid-assertion (measured with Minnesota live), so this check refused
    // ../fleet-outlines.json; panning no longer switches apps, so it refuses
    // nothing.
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
    check("data gaps panel renders every recorded gap, grouped with honest counts",
      cold.items === expected && cold.groups.length >= 1 &&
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
    // THIS INSTANCE DOES PAINT A MIDDLE BAND, AND ITS BAND MEANS SOMETHING ELSE.
    // Wisconsin passes its state outline to drawOutOfScopeMask and declares
    // COVERAGE_KEY.region, so the three-way lede reaches it — but its band is
    // not Illinois's, where Illinois's key reads "Statewide layers only" — so the
    // engine reads those words from the config rather than asserting any of its
    // own. A first draft of that engine change hardcoded "only the statewide
    // layers answer there" and would have told a Wisconsin reader something
    // false; this instance is the reason it does not.
    //
    // CORRECTED 2026-09-26 (#1187), AND THE FIRST READING OF THIS BAND WAS
    // WRONG TOO. This comment used to quote Wisconsin's key as "District shown,
    // supervisor not named / The county doesn't publish who holds it" and
    // explain the band as where a county's districts are drawn and its
    // supervisors are not named. MEASURED, THAT IS TRUE OF NO WISCONSIN COUNTY:
    // all 72 publish their boards, county-board-members.json carries 1,591
    // seats with 1,574 named and every county names at least seven. The band is
    // the strip between the 72-county dissolve and the state outline -- 2,125
    // disjoint slivers, 0.0031% of the state, largest 0.218 km2, IoU 0.999937 --
    // a drafting difference between two files. So the engine change was right to
    // read the words from the config, and the words themselves were wrong; the
    // key now reads "The county outlines and the state boundary disagree here /
    // Two map files drawn at different detail -- every Wisconsin county is
    // covered". The part worth keeping is that a confident, specific and false
    // reading of this band survived a review and every gate, because a caption
    // is not an assertion.
    //
    // NO BAND PROBE POINT IS PINNED HERE, and that is a measurement rather than
    // an omission: Wisconsin's coverage ring and its state outline are separate
    // files that trace the same border, so the band is slivers along it — 3 of
    // 192,470 grid points, measured 2026-09-26. A fixture that thin is a fixture
    // that breaks on the next simplification, so what is asserted here is the
    // half that holds: at the negative point, outside the state altogether,
    // there is no band and the lede must say nothing answers there.
    //
    // IT WAITS FOR THE WASH FIRST, because a null coverage test correctly falls
    // through to wording that claims neither — which is what CI caught on this
    // check's first draft.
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

  // 2. The three no-API layers classify a known point against known ground
  //    truth, fetched from data/app/*.json. Two expected-value shapes: a
  //    NUMERIC expectation asserts the card's own "District N" token exactly
  //    (never a stray digit elsewhere in the card); a NAME expectation (a
  //    state-template fork's county or school-district anchor, whose card
  //    honestly prints an identity rather than a number) asserts the card
  //    names that identity verbatim.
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
    await context.close();
  }

  // 2a1. THE ANCHOR TOWN'S CLERK SHOWS BOTH NUMBERS THE DIRECTORY PRINTS.
  //      The anchor is in the Town of Marathon, county subdivision 5507349075;
  //      no incorporated place holds it (TIGERweb, 2026-10-17, with
  //      Caledonia's interior point as the control). That town's clerk record
  //      carries the Elections Commission's Phone 2, which ships since Adam's
  //      ruling of 2026-10-17 ("if the official government source uses
  //      personal phone numbers, we publish those"). The numbers expected are
  //      read from the shipped file, so a new edition of the directory changes
  //      what is expected; a record carrying no second number is reported,
  //      never passed as a check. The card shows numbers with no-break
  //      hyphens, folded back before comparing.
  {
    const context = await browser.newContext({ serviceWorkers: "block" });
    const page = await booted(context, `${BASE}#point=${POINT}&layers=county,county-subdivision`);
    const want = await page.evaluate(async () => {
      const r = await fetch("data/app/town-clerks-073.json").then((x) => x.json());
      const rec = r["5507349075"] || {};
      return [rec.phone].concat(rec.phonesExtra || []).filter(Boolean);
    });
    const info = await cardText(page, "county-subdivision");
    const text = (info.text || "").replace(/‑/g, "-");
    if (want.length < 2) {
      console.log("  SKIP  county-subdivision clerk's second number — the anchor town's clerk record carries none");
    } else {
      const missing = want.filter((n) => !text.includes(n));
      check("the anchor town's clerk shows both numbers the Elections Commission prints",
        !info.error && missing.length === 0,
        `${missing.length} of ${want.length} missing; card ${text.slice(0, 160)}`);
    }
    await context.close();
  }

  // 2a2. THE OTHER HALF OF THE ZIP COVERAGE CHECK IN 2b. A hide test alone
  //      passes for a layer that is hidden everywhere, which would be a ZIP
  //      toggle no reader ever sees — so the anchor must show the same layer
  //      VISIBLE. Both halves read only the shipped state outline, with the
  //      census host refused, so neither depends on a government server being
  //      up.
  {
    const context = await browser.newContext({ serviceWorkers: "block" });
    const page = await booted(context, `${BASE}#point=${POINT}&layers=${NEGATIVE_HIDDEN.join(",")}`, async (p) => {
      await p.route("**tigerweb.geo.census.gov/**", (r) => r.abort());
    });
    for (const id of NEGATIVE_HIDDEN) {
      const visible = await page
        .waitForFunction((cid) => {
          const box = document.getElementById("toggle-" + cid);
          const block = box && box.closest(".layer-block");
          return !!block && block.hidden === false;
        }, id, { timeout: QUERY_TIMEOUT })
        .then(() => true, () => false);
      check(`${id} is in coverage at the Marathon County anchor (not hidden)`, visible, `visible=${visible}`);
    }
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
    const page = await booted(context, `${BASE}#point=${NEGATIVE_POINT}&layers=${NEGATIVE_IDS.join(",")}`, async (p) => {
      await p.route(`**${PORTAL_HOST}**`, (r) => r.abort());
      // And the census host, for the ZIP layer in NEGATIVE_IDS. Its coverage
      // test reads the shipped state outline and never the census, so the hide
      // verdict is identical either way — aborting it is what keeps this
      // check's verdict independent of whether a runner can reach TIGERweb.
      await p.route("**tigerweb.geo.census.gov/**", (r) => r.abort());
    });
    for (const id of NEGATIVE_IDS) {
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


  // 2t. SCHOOL DISTRICTS ARE DRAWN AND ANSWERED FROM VECTOR TILES (engine
  //     tile-overlay block; docs/OPTIMIZATION_PLAYBOOK.md §10, phase 4). The
  //     layer's whole GeoJSON file, 2.3 MB gzipped, is refused here, so the
  //     card can only answer from the tile under the point, and the district
  //     can only be lit on the tile canvas. Where the vector basemap booted,
  //     that canvas must exist; where it did not, the layer falls back to the
  //     file and this check asks only for the card.
  {
    const context = await browser.newContext({ serviceWorkers: "block" });
    let wholeFile = 0;
    const page = await booted(context, `${BASE}#point=${POINT}&layers=school-district-unified`, (p) =>
      p.route("**/data/app/school-districts-unified.json", (r) => { wholeFile++; return r.abort(); }));
    const info = await cardText(page, "school-district-unified");
    const vector = await page.evaluate((n) => window[n].basemap().vector, EXPORTS_NAME);
    const lit = await page
      .waitForFunction((n) => { const s = window[n].layerLoadState("school-district-unified"); return s && s.highlight; },
        EXPORTS_NAME, { timeout: QUERY_TIMEOUT })
      .then(() => true, () => false);
    const canvas = await page.evaluate(() => !!document.querySelector(".leaflet-dstTileOverlays-pane canvas"));
    check(
      "school districts answer from tiles with the whole file refused, and are lit on the tile canvas",
      !info.error && info.text.includes(EXPECT_DISTRICT["school-district-unified"]) &&
        (!vector || (lit && canvas && wholeFile === 0)),
      JSON.stringify({ card: info.text.slice(0, 60), vector, lit, canvas, wholeFileRequests: wholeFile })
    );
    await context.close();
  }

  // 2s. THE CENSUS'S "SCHOOL DISTRICT NOT DEFINED" RECORD IS NOT A DISTRICT
  //     (2026-11-10). TIGER files ground no school district covers under a
  //     placeholder named "School District Not Defined" (GEOID state + 99997),
  //     and until that day the unified card printed it as the reader's school
  //     district, lit it and offered to compare it. Here that ground is
  //     the placeholder in Ashland County. The census host is refused, so the card can only answer from
  //     the shipped archive, which still carries the placeholder. The control
  //     point keeps the check honest: a pin button that is never drawn would
  //     pass the first half alone.
  {
    const SCHOOL_PLACEHOLDER = "46.93758,-90.58237";
    const SCHOOL_CONTROL = "43.07470,-89.38420";
    const read = async (pt) => {
      const context = await browser.newContext({ serviceWorkers: "block" });
      const page = await booted(context, `${BASE}#point=${pt}&layers=school-district-unified`, (p) =>
        p.route("**tigerweb.geo.census.gov/**", (r) => r.abort()));
      const info = await cardText(page, "school-district-unified");
      await page.waitForTimeout(1000);
      const res = await page.evaluate((n) => {
        const box = document.getElementById("toggle-school-district-unified");
        const block = box && box.closest(".layer-block");
        const s = window[n].layerLoadState("school-district-unified");
        return {
          pin: !!(block && block.querySelector(".pin-parent-btn")),
          lit: !!(s && s.highlight),
          vector: window[n].basemap().vector,
          hover: window[n].hoverValueFor("school-district-unified",
            { NAME: "School District Not Defined", GEOID: "5599997" }),
        };
      }, EXPORTS_NAME);
      await context.close();
      return Object.assign({ text: info.text, error: info.error }, res);
    };
    const ph = await read(SCHOOL_PLACEHOLDER);
    const ctrl = await read(SCHOOL_CONTROL);
    check(
      'the Census\'s "School District Not Defined" placeholder reads as no school district: not lit, not comparable, not named on hover',
      !ph.error && ph.text.includes("No school district defined here") && !ph.pin && !ph.lit &&
        ph.hover === "No school district defined" &&
        !ctrl.error && !ctrl.text.includes("No school district defined") && ctrl.pin,
      JSON.stringify({ placeholder: { text: ph.text.slice(0, 60), pin: ph.pin, lit: ph.lit, hover: ph.hover },
        control: { text: ctrl.text.slice(0, 60), pin: ctrl.pin } })
    );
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

  // ---- 8. A MULTI-MEMBER ALDERMANIC DISTRICT RENDERS EVERY MEMBER ----
  // wi-alderpersons.json holds `members[district]` as a LIST because fifteen
  // of the twenty-two municipalities measured in the 2026-09-06 sweep seat
  // more than one alderperson per district — Wautoma seats one, three and two.
  // EVERY municipality shipped today names exactly one, so no real point
  // exercises the list: a regression that rendered only the first member would
  // pass every other gate and every other check here, and would be found by a
  // reader in Wautoma rather than by CI. So the roster is DOCTORED in flight —
  // Madison's districts given two extra members each — and the card must show
  // all three, each badged, in the roster's own order.
  {
    const context = await browser.newContext({ serviceWorkers: "block" });
    // wi/scripts/ -> wi/, the same self-location VENDOR_DIR uses
    const roster = JSON.parse(readFileSync(
      join(dirname(dirname(fileURLToPath(import.meta.url))),
           "data", "app", "wi-alderpersons.json"), "utf8"));
    const madison = roster["48000"];
    for (const d of Object.keys(madison.members)) {
      madison.members[d] = madison.members[d].concat(
        [{ name: "Second Member" }, { name: "Third Member" }]);
    }
    const doctored = JSON.stringify(roster);
    const page = await booted(
      context,
      `${BASE}#point=43.07310,-89.40120&layers=aldermanic-district`,
      (p) => p.route("**/data/app/wi-alderpersons.json",
                     (r) => r.fulfill({ status: 200, contentType: "application/json",
                                        body: doctored })));
    await cardText(page, "aldermanic-district");
    const names = await page.$$eval("#card-aldermanic-district .card-person-name",
                                    (els) => els.map((e) => e.textContent.trim()));
    const badges = await page.$$eval("#card-aldermanic-district .card-badge",
                                     (els) => els.map((e) => e.textContent.trim()));
    const ok = names.length === 3 &&
               names[1] === "Second Member" && names[2] === "Third Member" &&
               badges.filter((b) => b === "Alderperson").length === 3;
    check("a multi-member aldermanic district renders every member",
          ok, `rows=${names.length} ${JSON.stringify(names)}`);
    await context.close();
  }

  // ---- 8b. A CITY'S OWN DISTRICT NUMBER, AND ONLY WHERE A CITY HAS STATED IT ----
  // The state's ward filing keys three cities' districts somewhere other than 1
  // upward — Waupaca 41-45, Manawa 11-13, Weyauwega 51-53 — and the card printed
  // the filed number, so a reader in Waupaca was told they live in Aldermanic
  // District 41 when their council calls it District 1. index.html's
  // ALDER_DISTRICT_LABELS renames those three and leaves ALDERID alone, which is
  // a label change no static gate can see: validate_index.py holds the table to
  // the shipped filing in both directions, and what a reader is actually told is
  // assembled in the browser from that table plus the feature under the point.
  //
  // MARION IS THE SECOND HALF, and it tests the one thing the label table cannot
  // do alone. The city straddles the Waupaca-Shawano line and the state files
  // its Shawano ward as 01 and its Waupaca wards as 21-23; until 2026-10-07 the
  // map drew that as four districts. Waupaca County's directory and April 2026
  // sample ballot say three, with ward 4 (the Shawano part) in District 1, so
  // the aldermanic builder's LOCAL_RECODE merges it into 21 and the table
  // prints 21-23 as 1-3. So a point in the old Shawano piece and a point in the
  // Waupaca part of District 1 must both say District 1, and neither may print
  // the filed 21 — a rebuild that lost the merge would put the Shawano point in
  // a district labelled 1 by parseInt with the right number and the wrong
  // shape, which is why the District 2 point is asserted too.
  //
  // All four points are interior points of the shipped polygons, each confirmed
  // to lie inside exactly one district of the whole layer (Waupaca 2026-10-01,
  // Marion 2026-10-07).
  {
    const context = await browser.newContext({ serviceWorkers: "block" });
    const page = await booted(
      context, `${BASE}#point=44.34511,-89.13521&layers=aldermanic-district`);
    // THE PILL HANGS ON THE .layer-block, NOT INSIDE THE CARD, which is why
    // this reads cardText's own text: it prepends the pill exactly as a reader
    // sees it, and a $eval scoped to #card-... returns an empty string.
    const waupaca = (await cardText(page, "aldermanic-district")).text;
    const pill = waupaca;
    const relabelled = /Aldermanic District 1\b/.test(pill) &&
                       pill.indexOf("41") === -1 &&
                       /Waupaca/.test(pill);
    await context.close();

    const marion = {};
    for (const [label, pt] of [["d1", "44.67229,-88.88770"],
                               ["shawano", "44.68585,-88.90213"],
                               ["d2", "44.67636,-88.90215"]]) {
      const ctx = await browser.newContext({ serviceWorkers: "block" });
      const pg = await booted(ctx, `${BASE}#point=${pt}&layers=aldermanic-district`);
      marion[label] = (await cardText(pg, "aldermanic-district")).text;
      await ctx.close();
    }
    const marionOk =
      /Marion/.test(marion.d1) && /Aldermanic District 1\b/.test(marion.d1) &&
      /Aldermanic District 1\b/.test(marion.shawano) &&
      /Aldermanic District 2\b/.test(marion.d2) &&
      !/Aldermanic District (01|21|22|23)\b/.test(marion.d1 + marion.shawano + marion.d2);

    check("a city's own district number is printed where its publisher stated it, and Marion draws three districts",
          relabelled && marionOk,
          `waupaca=${JSON.stringify(pill.slice(0, 60))} ` +
          `marion=${JSON.stringify([marion.d1, marion.shawano, marion.d2].map(t => t.slice(0, 50)))}`);
  }

  // ---- 9. A DISTRICT THAT IS A SEAT SHORT SAYS SO ----
  // Oconomowoc seats two alderpersons per district, names seven people and its
  // own directory prints `Vacanct` for District 1's other seat, so the roster
  // carries vacantSeats and the card must state the shortfall. Rendering the one
  // name alone is indistinguishable from a district that seats one, which is the
  // same concealment the list schema was built to end, one level down.
  //
  // DOCTORED, not read from Oconomowoc's own row, for the reason check 8 gives
  // and one more: the day the city fills that seat the vacancy correctly
  // disappears from the file, and a check anchored on it would fail on a real
  // change in the world. This one tests the CARD.
  {
    const context = await browser.newContext({ serviceWorkers: "block" });
    const roster = JSON.parse(readFileSync(
      join(dirname(dirname(fileURLToPath(import.meta.url))),
           "data", "app", "wi-alderpersons.json"), "utf8"));
    const madison = roster["48000"];
    madison.vacantSeats = {};
    for (const d of Object.keys(madison.members)) madison.vacantSeats[d] = 1;
    const doctored = JSON.stringify(roster);
    const page = await booted(
      context,
      `${BASE}#point=43.07310,-89.40120&layers=aldermanic-district`,
      (p) => p.route("**/data/app/wi-alderpersons.json",
                     (r) => r.fulfill({ status: 200, contentType: "application/json",
                                        body: doctored })));
    await cardText(page, "aldermanic-district");
    const fields = await page.$$eval("#card-aldermanic-district .card-field",
      (els) => els.map((e) => ({
        label: (e.querySelector(".card-field-label") || {}).textContent || "",
        value: (e.querySelector(".card-field-value") || {}).textContent || ""
      })));
    const names = await page.$$eval("#card-aldermanic-district .card-person-name",
                                    (els) => els.map((e) => e.textContent.trim()));
    const seatRow = fields.find((f) => f.label.trim() === "Seats");
    const ok = names.length === 1 && !!seatRow &&
               seatRow.value.indexOf("1 of 2 seats named") !== -1 &&
               seatRow.value.indexOf("lists the other as vacant") !== -1;
    check("a district with a vacant seat names the member and states the shortfall",
          ok, `rows=${names.length} seats=${JSON.stringify(seatRow || null)}`);
    await context.close();
  }

  // ---- 10. AN AT-LARGE GOVERNING BODY IS NAMED, AND SAYS IT HAS NO DISTRICT ----
  // Caledonia's village board is elected by the whole village, so its members
  // carry a SEAT number (Trustee 1 to Trustee 6) and no district. A card that
  // printed those numbers without saying so would read as six districts the
  // village does not have, which is the one thing this block exists to prevent —
  // so the sentence is asserted, not just the names.
  //
  // READ FROM THE SHIPPED ROSTER AND NOT DOCTORED, unlike checks 8 and 9: those
  // test a card shape no municipality currently publishes, while this tests that
  // a shipped at-large roster reaches a reader at a real point inside the real
  // village. The point is the Census's own interior point for place 5511950,
  // confirmed against TIGERweb's Places layer in both directions (2026-10-01).
  // The ASSERTION is the block's wording and the absence of a district claim, so
  // it survives an April election changing every name.
  {
    const context = await browser.newContext({ serviceWorkers: "block" });
    const page = await booted(
      context, `${BASE}#point=42.79994,-87.85270&layers=municipality`);
    await cardText(page, "municipality");
    const labels = await page.$$eval("#card-municipality .card-section-label",
                                     (els) => els.map((e) => e.textContent.trim()));
    const fields = await page.$$eval("#card-municipality .card-field",
      (els) => els.map((e) => ({
        label: (e.querySelector(".card-field-label") || {}).textContent || "",
        value: (e.querySelector(".card-field-value") || {}).textContent || ""
      })));
    const badges = await page.$$eval("#card-municipality .card-badge",
                                     (els) => els.map((e) => e.textContent.trim()));
    const heading = labels.find((l) => /elected at large$/.test(l));
    const how = fields.find((f) => f.label.trim() === "How they are elected");
    const seatBadge = badges.some((b) => /^Trustee \d+$/.test(b));
    const presBadge = badges.indexOf("Village President") !== -1;
    const ok = !!heading && /^7 members,/.test(heading) && !!how &&
               how.value.indexOf("seats rather than districts") !== -1 &&
               how.value.indexOf("no district to draw") !== -1 &&
               seatBadge && presBadge;
    check("an at-large village board is named and the card says it has no districts",
          ok, `heading=${JSON.stringify(heading || null)} seatBadge=${seatBadge} ` +
              `president=${presBadge} how=${JSON.stringify((how || {}).value || null)}`);
    await context.close();
  }

  // ---- 10b. A BOARD THE CITY DOES NOT CALL AT LARGE IS NOT LABELLED SO ----
  // Fond du Lac's council page describes seven members and gives none a
  // district, but never says how the seats are elected, so its roster carries
  // `atLarge: false` and the city's own description. The card must print that
  // description and must NOT head the block "elected at large". Read from the
  // shipped roster at a point in downtown Fond du Lac (2026-10-15); the
  // assertion is the wording, so it survives an April election.
  {
    const context = await browser.newContext({ serviceWorkers: "block" });
    const page = await booted(
      context, `${BASE}#point=43.77300,-88.44700&layers=municipality`);
    await cardText(page, "municipality");
    const labels = await page.$$eval("#card-municipality .card-section-label",
                                     (els) => els.map((e) => e.textContent.trim()));
    const fields = await page.$$eval("#card-municipality .card-field",
      (els) => els.map((e) => ({
        label: (e.querySelector(".card-field-label") || {}).textContent || "",
        value: (e.querySelector(".card-field-value") || {}).textContent || ""
      })));
    const heading = labels.find((l) => /^\d+ members/.test(l));
    const how = fields.find((f) => f.label.trim() === "How they are elected");
    const ok = heading === "7 members" && !!how &&
               how.value.indexOf("do not say whether the seats are elected at large") !== -1;
    check("a board whose city does not say it is at large is not labelled at large",
          ok, `heading=${JSON.stringify(heading || null)} ` +
              `how=${JSON.stringify((how || {}).value || null)}`);
    await context.close();
  }
  // ---- 10c. A TOWN'S CARD NAMES ITS BOARD, OR SAYS WHY IT CANNOT ----
  // wi-town-boards.json is a network-first file the County Subdivision card
  // merges onto the TIGER town it already answered with, so only a browser can
  // prove the board reaches the card. Two towns, read from the shipped file at
  // each town's Census interior point (TIGERweb, 2026-10-15): the Town of
  // Beaver, in Clark County, whose directory names its board, and the Town of
  // Vienna, in Dane County, which publishes no list. The assertions are the
  // roles, the dated source line and the sentence, never a name, so an April
  // election changes nothing here.
  {
    const context = await browser.newContext({ serviceWorkers: "block" });
    const page = await booted(
      context, `${BASE}#point=44.81032,-90.50011&layers=county,county-subdivision`);
    await cardText(page, "county-subdivision");
    const labels = await page.$$eval("#card-county-subdivision .card-section-label",
                                     (els) => els.map((e) => e.textContent.trim()));
    const badges = await page.$$eval("#card-county-subdivision .card-badge",
                                     (els) => els.map((e) => e.textContent.trim()));
    const asOf = await page.$$eval("#card-county-subdivision .card-linkrow",
      (els) => els.map((e) => ({
        title: ((e.querySelector(".card-linkrow-title") || {}).textContent || "").trim(),
        note: ((e.querySelector(".card-linkrow-note") || {}).textContent || "").trim(),
        links: Array.from(e.querySelectorAll("a")).length
      })).find((r) => r.title === "As of") || null);
    const chair = badges.filter((b) => b === "Chairperson").length === 1;
    const supv = badges.filter((b) => /^Supervisor/.test(b)).length >= 2;
    const ok = labels.indexOf("Town board") !== -1 && chair && supv && !!asOf &&
               asOf.note.indexOf("Clark County's list of town officials") === 0 &&
               /read \d{4}-\d{2}-\d{2}\.$/.test(asOf.note) && asOf.links === 1;
    check("a town's card names its board from the county's list, dated",
          ok, `labels=${JSON.stringify(labels)} badges=${JSON.stringify(badges)} ` +
              `asOf=${JSON.stringify(asOf)}`);

    // ...and each member's telephone numbers as the county prints them, which
    // ship since Adam's ruling of 2026-10-17. The numbers expected are read
    // from the shipped file's record for the Town of Beaver (GEOID
    // 5501905750, the town the point above is in), so a weekly refresh that
    // changes them changes what is expected; a board carrying none is
    // reported, never passed. The card writes hyphens as U+2011, folded back
    // before comparing, and a failure prints counts, not the numbers.
    const wantNumbers = await page.evaluate(async () => {
      const r = await fetch("data/app/wi-town-boards.json").then((x) => x.json());
      const out = [];
      ((r["5501905750"] || {}).board || []).forEach((p) => {
        [p.phone].concat(p.phonesExtra || []).forEach((n) => { if (n) out.push(n); });
      });
      return out;
    });
    const shown = ((await cardText(page, "county-subdivision")).text || "")
      .replace(/\u2011/g, "-");
    if (!wantNumbers.length) {
      console.log("  SKIP  town board members' own numbers — the Town of Beaver's " +
                  "board carries none in the shipped file");
    } else {
      const missing = wantNumbers.filter((n) => !shown.includes(n));
      check("a town's card shows each board member's number the county prints",
            missing.length === 0,
            `${wantNumbers.length} numbers in the file, ${missing.length} not on the card`);
    }

    // ...and the one e-mail address the county prints beside a member, which
    // ships since Adam's choice of 2026-10-17 ("E-mails too") as that
    // member's "Email" link. Beaver's members carry none, so this is the Town
    // of Thorp, also in Clark County (GEOID 5501979650), at its Census
    // interior point (TIGERweb, 2026-10-17; the same query gives Beaver the
    // point above). The addresses expected are read from the shipped file's
    // record for that town, so a refresh moves them; a board carrying none is
    // reported, never passed, and a failure prints counts, not the addresses.
    const mailPage = await booted(
      context, `${BASE}#point=44.99591,-90.87056&layers=county,county-subdivision`);
    await cardText(mailPage, "county-subdivision");
    const wantEmails = await mailPage.evaluate(async () => {
      const r = await fetch("data/app/wi-town-boards.json").then((x) => x.json());
      return ((r["5501979650"] || {}).board || []).map((p) => p.email).filter(Boolean);
    });
    const mailtos = await mailPage.$$eval("#card-county-subdivision a[href^='mailto:']",
      (els) => els.map((e) => e.getAttribute("href").slice("mailto:".length)));
    if (!wantEmails.length) {
      console.log("  SKIP  town board members' e-mail addresses — the Town of " +
                  "Thorp's board carries none in the shipped file");
    } else {
      const missingMail = wantEmails.filter((e) => mailtos.indexOf(e) === -1);
      check("a town's card links each board member's e-mail the county prints",
            missingMail.length === 0,
            `${wantEmails.length} addresses in the file, ${missingMail.length} not linked on the card`);
    }

    const none = await booted(
      context, `${BASE}#point=43.24830,-89.42913&layers=county,county-subdivision`);
    await cardText(none, "county-subdivision");
    const noneLabels = await none.$$eval("#card-county-subdivision .card-section-label",
                                         (els) => els.map((e) => e.textContent.trim()));
    const values = await none.$$eval("#card-county-subdivision .card-field-value",
                                     (els) => els.map((e) => e.textContent.trim()));
    const noneBadges = await none.$$eval("#card-county-subdivision .card-badge",
                                         (els) => els.map((e) => e.textContent.trim()));
    const said = values.some((v) => v.indexOf(
      "Dane County does not publish a list of who sits on its town boards.") === 0);
    const okNone = noneLabels.indexOf("Town board") !== -1 && said &&
                   !noneBadges.some((b) => b === "Chairperson");
    check("a town in a county with no list says so and names no board",
          okNone, `labels=${JSON.stringify(noneLabels)} values=${JSON.stringify(values)}`);
    await context.close();
  }
  // ---- 1x. The Tribal Government card names the nation, its seat and its
  // council. The council is what this check exists for: it lives in a SEPARATE
  // file (data/app/tribal-councils.json, network-first) that the layer's loader
  // merges onto the cache-first land, so nothing static can prove the merge
  // happened and the people block rendered — a loader that dropped the merge
  // would leave a correct-looking card naming nobody. Menominee is read from
  // the nation's own page; the assertions are on the SHAPE (a "Council" block,
  // a dated note, the head of the government listed first, a link to the
  // nation's page) and never on a name, so a council election changes nothing
  // here. The point is shapely's representative point for the shipped
  // reservation, verified interior against the file's own even-odd reading
  // (2026-10-01). Michigan's own check covers the blocked case.
  {
    const context = await browser.newContext({ serviceWorkers: "block" });
    const page = await booted(
      context, `${BASE}#point=44.98686,-88.73481&layers=tribal-government`);
    const card = await cardText(page, "tribal-government");
    const fields = await page.$$eval("#card-tribal-government .card-field",
      (els) => els.map((e) => ({
        label: ((e.querySelector(".card-field-label") || {}).textContent || "").trim(),
        value: ((e.querySelector(".card-field-value") || {}).textContent || "").trim()
      })));
    const by = (l) => (fields.find((f) => f.label === l) || {}).value || "";
    const nation = card.text.indexOf("Menominee Indian Tribe of Wisconsin") !== -1;
    const land = by("Land") === "Menominee Reservation";
    const seat = by("Seat of government") === "Keshena, WI";
    const council = await page.$$eval("#card-tribal-government .card-intro, " +
      "#card-tribal-government .card-person-line, #card-tribal-government .card-linkrow a",
      (els) => els.map((e) => ({
        cls: e.className,
        name: ((e.querySelector(".card-person-name") || {}).textContent || "").trim(),
        badge: ((e.querySelector(".card-badge") || {}).textContent || "").trim(),
        title: ((e.querySelector(".card-intro-title") || {}).textContent || "").trim(),
        note: ((e.querySelector(".card-intro-note") || {}).textContent || "").trim(),
        href: e.getAttribute("href") || ""
      })));
    const intro = council.find((c) => c.title === "Council") || {};
    const people = council.filter((c) => /card-person-line/.test(c.cls) && c.name);
    const link = council.find((c) => /menominee-nsn\.gov/.test(c.href));
    const noteOk = /own council page/.test(intro.note || "") &&
                   /\d{4}-\d{2}-\d{2}/.test(intro.note || "");
    // the head of the government first, whatever order the page lists it in
    const headFirst = people.length > 0 && /^chair/i.test(people[0].badge);
    const noWhy = by("Why no names") === "";
    const ok = nation && land && seat && noteOk && people.length >= 5 &&
               headFirst && !!link && noWhy;
    check("the Tribal Government card names the nation, its seat and its council",
          ok, `nation=${nation} land=${JSON.stringify(by("Land"))} ` +
              `seat=${JSON.stringify(by("Seat of government"))} ` +
              `note=${JSON.stringify((intro.note || "").slice(0, 80))} ` +
              `people=${people.length} first=${JSON.stringify((people[0] || {}).badge)} ` +
              `link=${!!link} why=${JSON.stringify(by("Why no names").slice(0, 60))}`);

    // and a point off tribal land says so in the layer's own words rather than
    // the generic "not inside any district", which would read as a lookup that
    // failed instead of a fact about the place
    const page2 = await booted(
      context, `${BASE}#point=${POINT}&layers=tribal-government`);
    const off = await cardText(page2, "tribal-government");
    const offOk = off.text.indexOf("not on tribal land") !== -1 &&
                  off.text.indexOf("21 tribal areas") !== -1;
    check("a point off tribal land is told so in the layer's own words",
          offOk, JSON.stringify(off.text.slice(0, 120)));
    await context.close();
  }
  // ---- 1y. THE NEXT-ELECTION BLOCK IN AN APP WITH NO ELECTIONS SECTION ----
  // (engine next-election, scripts/build_election_notices.py). The block names
  // the next election at the selected point under the Elections heading.
  // Wisconsin has no layer in that group, so its list has no such section of
  // its own: with no election ahead the block must draw nothing, and once the
  // calendar names one the block has to make the section itself, at the head
  // of the list, and take it away again when no election is ahead. Wisconsin
  // registers its own calendar (since 2027-01-02), so the check swaps in a
  // fixture calendar holding only a past election first. Illinois's check 1x3 holds the block's words, links and
  // counts; this holds the one branch Illinois cannot reach, which every app
  // with no election layer takes the day it gets a calendar. The fixture is
  // dated in 2999 and 2001 so the check does not expire with a real election.
  {
    const context = await browser.newContext({ serviceWorkers: "block" });
    const page = await booted(
      context, `${BASE}#point=${POINT}&layers=tribal-government`);
    await cardText(page, "tribal-government");
    const read = () => page.evaluate((ns) => {
      const root = document.getElementById("groups-root");
      const section = document.querySelector(".group-elections");
      const block = document.getElementById("next-election");
      const heading = section && section.querySelector(".group-heading");
      return {
        registered: !!window[ns].nextElection(),
        section: !!section,
        sectionShown: !!section && !section.hidden && section.getClientRects().length > 0,
        first: !!section && root.firstElementChild === section,
        heading: heading ? heading.textContent.trim() : null,
        underHeading: !!block && !!heading && block.previousElementSibling === heading,
        blockShown: !!block && !block.hidden && block.getClientRects().length > 0,
        text: block ? block.textContent.replace(/\s+/g, " ").trim() : null,
        blocks: document.querySelectorAll(".next-election").length,
      };
    }, EXPORTS_NAME);
    const election = (id, date) => ({ id, date, timeZone: "America/Chicago",
      area: "here", title: "Fixture election " + id, when: "the day of " + id,
      text: "Sentence of " + id + ".", links: [] });
    const register = (calendar) => page.evaluate(({ ns, calendar }) => {
      window[ns].nextElection({ calendar, areas: { here: () => true } });
    }, { ns: EXPORTS_NAME, calendar });

    check("the app registers its own election calendar", (await read()).registered);
    await register([election("past", "2001-01-01")]);
    await page.waitForFunction(() => {
      const s = document.querySelector(".group-elections");
      return !s || s.hidden;
    }, null, { timeout: QUERY_TIMEOUT }).catch(() => {});
    const bare = await read();
    check("with no election ahead, an app with no Elections layer draws no next-election block and no Elections section",
          !bare.blockShown && !bare.sectionShown, JSON.stringify(bare));

    await register([election("ahead", "2999-01-01"), election("past", "2001-01-01")]);
    await page.waitForFunction(() => {
      const el = document.getElementById("next-election");
      return el && !el.hidden;
    }, null, { timeout: QUERY_TIMEOUT }).catch(() => {});
    const named = await read();
    check("once it names an election, the block makes the Elections section at the head of the list",
          named.sectionShown && named.first && named.heading === "Elections" &&
          named.underHeading && named.blockShown && named.blocks === 1 &&
          named.text.indexOf("Fixture election ahead") !== -1 &&
          named.text.indexOf("Fixture election past") === -1,
          JSON.stringify(named));

    await register([election("past", "2001-01-01")]);
    await page.waitForFunction(() => {
      const s = document.querySelector(".group-elections");
      return !s || s.hidden;
    }, null, { timeout: QUERY_TIMEOUT }).catch(() => {});
    const gone = await read();
    check("with no election ahead, the block and the section it made are not shown",
          !gone.blockShown && !gone.sectionShown, JSON.stringify(gone));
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
