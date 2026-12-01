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
const POINT = "35.49230,-97.50340"; // the State Capitol, Oklahoma City, Oklahoma County
const OFFLINE = ["county", "us-house", "ok-senate", "ok-house", "ok-judicial-district"];
const EXPECT_DISTRICT = { "county": "Oklahoma County", "us-house": "5", "ok-senate": "48", "ok-house": "99", "ok-judicial-district": "7" };
const NEGATIVE_POINT = "34.40000,-103.12000"; // Curry County, NEW MEXICO, about 7 km west of the Texas line south of the panhandle — outside Oklahoma and inside permalink_gate (minLng -103.15), so the app answers a selection there and every shipped layer correctly returns nothing. Measured 2026-11-11: TIGERweb's state and county layers name New Mexico and Curry County here (control: the State Capitol returns Oklahoma and Oklahoma County). It is on land rather than on the Red River, whose channel the county fabric could place on either side. THIS POINT WAS NEAR GAINESVILLE, COOKE COUNTY, TEXAS (33.65, -97.15) until the change that published Texas (batch 2 of the state-level launch). NEW MEXICO'S OUTLINE HAS COVERED THIS ONE SINCE THE CHANGE THAT PUBLISHED NEW MEXICO (batch 4, written 2026-11-12), which found it inside New Mexico's outline in fleet-outlines.json and no other, AND THE POINT STAYS: measured that day on a 0.05-degree grid, no ground in this app's gate lies more than 2 km from every outline in fleet-outlines.json, so there is nowhere left to move it to. It is still outside Oklahoma and outside every shipped boundary file, which is all the checks that boot on it or select it ask, and a selection the app makes itself never leaves; the click that had to stay here became a New Mexico routing case in the same change, and the click-stays-here check went with it, the way Kentucky's and Tennessee's points stayed put once every neighbour was served.
const APP_NAME = "districtry Oklahoma";
const EXPECT_LAYERS = 17;
// ==== GENERATED:END smoke-config ====
// Fork-specific smoke-test constants (the reference repo hoists its own set
// here). The template's CHI-scenario checks are dropped at build time, so the
// GAP_PROBE / MOVE_POINT / STRAGGLER_* names below are contract stubs — the
// span's consumers keep the names resolvable; grow real fixtures (and restore
// the corresponding checks from the reference repo's smoke_test.mjs) as this
// fork ships the layers they exercise.
const EXPORTS_NAME = "OklahomaExplorer";
const PORTAL_HOST = "data.invalid"; // must stay a non-empty hostname: an empty string would abort every request
// Geocoder type-ahead fixture: RAW carries an embedded unit the app's cleaner
// must strip to CLEANED; the Photon STUB answers only CLEANED, so the check
// proves the strip-and-retry path with no live network.
const GEOCODER_QUERY_RAW = "16 W Jones St Suite 200, Capital City";
const GEOCODER_UNIT_FRAGMENT = "Suite 200";
const GEOCODER_QUERY_CLEANED = "16 W Jones St, Capital City";
const GEOCODER_STUB_FEATURE = {
  type: "Feature",
  geometry: { type: "Point", coordinates: [-97.5034, 35.4923] },
  properties: {
    // the typed number: an answer without it shows the street instead of
    // a row (ENGINE geocoder-search runAddressSearch)
    housenumber: "16",
    street: "W Jones St",
    city: "Capital City",
    state: "Oklahoma",
    postcode: "00000"
  }
};
// Contract stubs (their consuming checks are reference-fork scenarios,
// dropped from this template's body):
const GAP_PROBE = { county: "statewide", label: "Statewide", lat: 35.4923, lng: -97.5034 };
const MOVE_POINT = { lat: 0, lng: 0, district: "0" };
const STRAGGLER_FILE = "data/app/state-counties.json";
const STRAGGLER_POINT = "0,0";
// Layers expected to HIDE (not merely report no district) at NEGATIVE_POINT.
// The starter layers declare no coverage() test, so none hide — they all take
// the honest "no district here" branch instead.
const NEGATIVE_HIDDEN = [];
const BOOT_TIMEOUT = 45000; // Leaflet CDN + first paint on a cold CI runner
const QUERY_TIMEOUT = 25000;

const failures = [];
function check(name, ok, detail) {
  console.log(`  ${ok ? "PASS" : "FAIL"}  ${name}${detail ? "  — " + detail : ""}`);
  if (!ok) failures.push(name);
}

// A council member's own e-mail address and numbers now ride the city cards,
// and a log names a city and a seat but never a member's contact, so the card
// text the city checks print has every number and address replaced first (the
// card prints a number with no-break hyphens, U+2011, so those count as well).
function noContacts(text) {
  return String(text)
    .replace(/[^\s<>"'(),;:@]+@[^\s<>"'(),;:@]+\.[A-Za-z]{2,}/g, "<e-mail>")
    .replace(/\(?\b\d{3}\)?[\s.\-\u2011]*\d{3}[\s.\-\u2011]*\d{4}\b/g, "<number>");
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
      // THE PURPLE EDGE (2026-10-13). This app's coverage is its whole ground,
      // so the glowing line is drawn along the coverage itself, as the apps
      // with a wider region band always drew theirs. Until that day this one
      // drew no line at all. The coverage key names it.
      const edge = await page.evaluate(() => {
        const pane = document.querySelector(".leaflet-pane.leaflet-scope-mask-pane");
        const sw = document.querySelector(".districtry-map-legend .dml-items .dml-glow");
        const label = sw && sw.parentElement.querySelector(".dml-label");
        return { line: !!(pane && pane.querySelector("path.dst-glow")), label: label ? label.textContent : null };
      });
      check("the wash draws the purple edge along the coverage, and the key names it",
        edge.line && !!edge.label, JSON.stringify(edge));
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
  //     ALL SIX OF OKLAHOMA'S NEIGHBOURS ARE COVERED: Missouri and Arkansas
  //     (2026-10-15) since their go-lives, Texas since batch 2 of the
  //     state-level launch, Kansas and Colorado since batch 3, and New Mexico
  //     since batch 4. Fort Smith, about 4 km over the Arkansas line, must
  //     open Arkansas's app; Wichita Falls, about 15 km south of the Red
  //     River, Texas's; and Curry County, New Mexico, the negative point,
  //     about 7 km west of the Texas line, New Mexico's. Curry County was the
  //     click that had to stay HERE until New Mexico's go-live made it a
  //     case, as Wichita Falls had been until Texas's; measured that day
  //     (2026-11-12) it lies inside New Mexico's outline in
  //     fleet-outlines.json and no other.
  //     The stays-here check (1a2-ii) went with it, because measured the
  //     same day on a 0.05-degree grid no ground in this app's gate lies
  //     more than 2 km from every outline in fleet-outlines.json; the
  //     negative point stays where it is, since every check that still
  //     uses it boots or selects it here and none clicks it.
  //     This instance answers its own side from the coverage rings the wash
  //     retained — no fetch. Chicago and Milwaukee prove the file is still
  //     read for ground far from here.
  {
    const cases = [
      { name: "Chicago", lat: 41.8825, lng: -87.6285, want: "https://districtry.com/il/" },
      { name: "Milwaukee", lat: 43.04, lng: -87.91, want: "https://districtry.com/wi/" },
      { name: "Fort Smith, Arkansas", lat: 35.3859, lng: -94.3985, want: "https://districtry.com/ar/" },
      { name: "Wichita Falls, Texas", lat: 33.9137, lng: -98.4934, want: "https://districtry.com/tx/" },
      { name: "Curry County, New Mexico", lat: 34.4, lng: -103.12, want: "https://districtry.com/nm/" },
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
      check(`a click on ${c.name} from Oklahoma opens ${c.want} with the point`, !!went, went || page.url());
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


  // 2c. A JUDICIAL DISTRICT WHOSE OFFICES HAVE DIFFERENT ELECTORATES. Most
  //     districts elect every district judge district-wide, which the ground-
  //     truth point (District 7, Oklahoma County) exercises; District 14 does
  //     not: nine offices are elected by Pawnee and Tulsa counties and five by
  //     Tulsa alone (the State Election Board's 2024 roster). So the card asks
  //     which county the point is in and says which offices that county votes
  //     for. Both counties are asserted, because a card that told Pawnee it
  //     votes for all fourteen would read just as plausibly. Same-origin files
  //     only, so no network.
  {
    const cases = [
      { name: "Pawnee", point: "36.33780,-96.80340",
        want: "Offices 1, 3, 5, 7, 9, 10, 12, 13 and 14, 9 of the district's 14 district judges." },
      { name: "Tulsa", point: "36.15400,-95.99280",
        want: "Every one of the district's 14 district judges." },
    ];
    for (const c of cases) {
      const context = await browser.newContext({ serviceWorkers: "block" });
      const page = await booted(context, `${BASE}#point=${c.point}&layers=ok-judicial-district`);
      const info = await cardText(page, "ok-judicial-district");
      const said = new RegExp(c.name + " County votes for", "i").test(info.text) &&
        info.text.includes(c.want);
      check(`ok-judicial-district tells ${c.name} County which District 14 offices it elects`,
        !info.error && /District 14\b/.test(info.text) && said, info.text.slice(0, 160));
      // The 14 judges sit behind a closed expander, so read textContent, not
      // innerText: one judge by name and one office changing hands in January.
      const bench = await page.evaluate(() =>
        (document.getElementById("card-ok-judicial-district") || {}).textContent || "");
      check(`ok-judicial-district names District 14's judges for ${c.name} County`,
        bench.includes("14 district judges") && bench.includes("Kurt Glassco") &&
          bench.includes("From January 2027: Loretta Radford, elected in 2026."),
        bench.slice(0, 160));
      await context.close();
    }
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
  //    fire-station is 1,411 points in Oklahoma (2,838 in the instance
  //    this test was written for) against a 2,000-record cap the service
  //    reports as HTTP 200 + exceededTransferLimit rather than an error, so a
  //    single request drops 838 real stations and the nearest-3 card looks
  //    correct at every point. That was proven by hand when the layer shipped
  //    and then by NOTHING: the source manifest's count row cannot see it,
  //    because returnCountOnly is not subject to maxRecordCount and answers the
  //    true count whatever the client does. This is the check that can.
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
      attributes: { NAME: `FAR STATION ${i}`, ADDRESS: "1 Far Rd", CITY: "Tulsa", STATE: "OK", ZIPCODE: "74103" },
      geometry: { x: -83.0458, y: 42.3314 },
    });
    const [lat, lng] = POINT.split(",").map(Number);
    const page = await booted(context, BASE, (p) =>
      p.route(/MapServer\/51\/query/, (route) => {
        const params = new URL(route.request().url()).searchParams;
        const offset = Number(params.get("resultOffset"));
        offsets.push(offset);
        fieldsAsked.push(params.get("outFields") || "");
        // ESRI JSON, not GeoJSON — the shape the app now asks for. Every
        // ArcGIS loader moved to f=json on 2026-09-05 because the GeoJSON
        // export unnests interior rings (engine/index.html/arcgis-loader.txt);
        // a stub still answering GeoJSON stops reproducing the contract. The
        // assertions are unchanged; only the wire format is.
        const body = offset === 0
          ? { exceededTransferLimit: true, features: [far(1), far(2), far(3)] }
          : { features: [{
                attributes: { NAME: "PAGE TWO STATION", ADDRESS: "2 Second Page Way",
                              CITY: "Oklahoma City", STATE: "OK", ZIPCODE: "73105" },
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
    // cardText returns {text, error, empty}, not a bare string.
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
    // broken. Asserting only the rendered line is GREEN FOR THE WRONG REASON —
    // this stub returns STATE whatever outFields asks for, so deleting STATE
    // from the app's request left the line check passing (measured, while
    // writing this). Asserting only the request would pass with a card that
    // never renders what it fetched.
    check("the app ASKS the service for STATE",
      fieldsAsked.every((f) => /\bSTATE\b/.test(f)),
      `outFields=${fieldsAsked[0] || "(none seen)"}`);
    check("a structure line RENDERS its state",
      /Oklahoma City, OK/.test(text), text.slice(0, 140));
    await context.close();
  }

  // 7. THE THREE LIVE TIGERWEB FABRIC CARDS, STUBBED — and stubbed on purpose
  //    rather than anchored. The worksheet's OFFLINE anchors are same-origin
  //    only, which is this test's own stated contract, and these three layers
  //    fetch the Census live: asserting a card against somebody else's server
  //    makes the test fail on their outage and on any network that intercepts
  //    TLS, which is how it failed here first (ERR_CERT_AUTHORITY_INVALID on
  //    tigerweb.geo.census.gov, with the same query answering 200 to curl
  //    through the agent proxy in the same minute).
  //
  //    SINCE 2026-10-17 THESE LAYERS ARE ANSWERED FROM SAME-ORIGIN TILE
  //    ARCHIVES, and the stubs stay anyway: several cases below exist in no
  //    archive (an affix no table carries, an inactive municipality), so
  //    each case refuses its layer's archive and the stub decides the card.
  //
  //    WHAT IS ACTUALLY WORTH TESTING IS THIS INSTANCE'S OWN CODE, and none of
  //    it is exercised by a live fetch that happens to work. Three claims, each
  //    written for Oklahoma and each wrong in a way a reader would see:
  //
  //    (a) The municipality card names a CITY and a TOWN separately, because
  //        Oklahoma's Title 11 makes them different forms of government, and
  //        an affix the card does not know produces NO type row rather than an
  //        improvised one.
  //    (b) A separate status row appears only for a FUNCSTAT I town. A missing
  //        status row would imply a working government where the Census
  //        records none.
  //    (c) Both school tilings answer, because the unified and elementary
  //        districts partition the state between them.
  //    (d) A city above 25,000 names its mayor and every council seat from
  //        the roster, joined on the Census id the stub carries, with who
  //        elects each seat: a ward's own voters, or the whole city, and for
  //        a mayor the council chose from its members, the ward that member
  //        holds. A place outside the 16 says it names nobody. The roster is
  //        the shipped data/app file, so this also holds the join to it.
  //        Each id and NAME is the Census's own (TIGERweb, read 2026-10-16).
  {
    function esriPolygon(props) {
      return {
        attributes: props,
        geometry: { rings: [[[-98, 35], [-97, 35], [-97, 36], [-98, 36], [-98, 35]]] }
      };
    }
    function esriBody(props) {
      return JSON.stringify({
        geometryType: "esriGeometryPolygon",
        spatialReference: { wkid: 4326 },
        fields: Object.keys(props).map((n) => ({ name: n, type: "esriFieldTypeString", alias: n })),
        features: [esriPolygon(props)]
      });
    }

    const cases = [
      {
        name: "a city below 25,000 names itself a city and names nobody",
        layer: "municipality",
        service: "Places_CouSub_ConCity_SubMCD/MapServer/4",
        props: { GEOID: "4000200", NAME: "Ada city", BASENAME: "Ada", STATE: "40", LSADC: "25", FUNCSTAT: "A" },
        want: [/Ada city/, /Incorporated city/, /Not named here/, /16 cities above 25,000/],
        reject: [/INACTIVE/, /Incorporated town/, /Mayor/]
      },
      {
        name: "a city names its mayor and council, and who elected each seat",
        layer: "municipality",
        service: "Places_CouSub_ConCity_SubMCD/MapServer/4",
        props: { GEOID: "4055000", NAME: "Oklahoma City city", BASENAME: "Oklahoma City", STATE: "40", LSADC: "25", FUNCSTAT: "A" },
        want: [/Oklahoma City city/, /Incorporated city/, /David Holt/, /Bradley Carter/, /Council, Ward 1/,
          /elected by Ward 1/, /elected by the whole city/, /How the seats are elected/, /Read on/,
          /As listed on Oklahoma City's own website/, /Which ward this point is in/],
        reject: [/INACTIVE/, /Not named here/]
      },
      {
        name: "a mayor the council chose keeps the ward the voters gave",
        layer: "municipality",
        service: "Places_CouSub_ConCity_SubMCD/MapServer/4",
        props: { GEOID: "4004450", NAME: "Bartlesville city", BASENAME: "Bartlesville", STATE: "40", LSADC: "25", FUNCSTAT: "A" },
        want: [/Bartlesville city/, /Jim Curd, Jr\./, /elected to the council by Ward 3/, /Tim Sherrick/,
          /The council chooses the mayor and vice mayor from among its members/, /Which ward this point is in/],
        reject: [/elected by the whole city/, /Not named here/]
      },
      {
        name: "a city that ties seats to wards and elects them all citywide says so",
        layer: "municipality",
        service: "Places_CouSub_ConCity_SubMCD/MapServer/4",
        props: { GEOID: "4009050", NAME: "Broken Arrow city", BASENAME: "Broken Arrow", STATE: "40", LSADC: "25", FUNCSTAT: "A" },
        want: [/Broken Arrow city/, /Debra Wimpee/, /Mayor, Ward 1/, /Council, Ward 2/,
          /Council, At large/, /elected by the voters of the whole city/],
        reject: [/elected by Ward/, /this point is in/, /Not named here/]
      },
      {
        name: "Tulsa's seats are districts and its members councilors",
        layer: "municipality",
        service: "Places_CouSub_ConCity_SubMCD/MapServer/4",
        props: { GEOID: "4075000", NAME: "Tulsa city", BASENAME: "Tulsa", STATE: "40", LSADC: "25", FUNCSTAT: "A" },
        want: [/Tulsa city/, /Monroe Nichols/, /Vanessa Hall-Harper/, /Councilor, District 1/,
          /elected by District 1/, /Which district this point is in/],
        reject: [/elected by Ward/, /Not named here/]
      },
      {
        name: "a city whose wards are drawn on the city's word points at them",
        layer: "municipality",
        service: "Places_CouSub_ConCity_SubMCD/MapServer/4",
        props: { GEOID: "4041850", NAME: "Lawton city", BASENAME: "Lawton", STATE: "40", LSADC: "25", FUNCSTAT: "A" },
        want: [/Lawton city/, /Stan Booker/, /elected by Ward 1/,
          /As listed on Lawton's own website\. Read on/, /Which ward this point is in/],
        reject: [/not drawn on this map yet/, /Not named here/]
      },
      {
        name: "a city whose website this app cannot read says where its names come from",
        layer: "municipality",
        service: "Places_CouSub_ConCity_SubMCD/MapServer/4",
        props: { GEOID: "4050050", NAME: "Muskogee city", BASENAME: "Muskogee", STATE: "40", LSADC: "25", FUNCSTAT: "A" },
        want: [/Muskogee city/, /Ryan Michael Lowe/, /Dale Boots/, /elected by Ward 2/,
          /Muskogee's website does not let this app read it/, /official results for February 10, 2026/,
          /not drawn on this map yet/, /This app does not draw Muskogee's wards yet/],
        reject: [/As listed on Muskogee's own website/, /layer draws Muskogee's wards/, /Not named here/]
      },
      {
        name: "a town names itself a town, not a city",
        layer: "municipality",
        service: "Places_CouSub_ConCity_SubMCD/MapServer/4",
        props: { GEOID: "4001000", NAME: "Arcadia town", BASENAME: "Arcadia", STATE: "40", LSADC: "43", FUNCSTAT: "A" },
        want: [/Arcadia town/, /Incorporated town/],
        reject: [/INACTIVE/, /Incorporated city/]
      },
      {
        name: "an affix the card does not carry prints NO type row",
        layer: "municipality",
        service: "Places_CouSub_ConCity_SubMCD/MapServer/4",
        props: { GEOID: "4099999", NAME: "Nowhere village", BASENAME: "Nowhere", STATE: "40", LSADC: "47", FUNCSTAT: "A" },
        want: [/Nowhere village/],
        reject: [/Incorporated city/, /Incorporated town/]
      },
      {
        name: "a FUNCSTAT I town says it is inactive",
        layer: "municipality",
        service: "Places_CouSub_ConCity_SubMCD/MapServer/4",
        props: { GEOID: "4099998", NAME: "Example town", BASENAME: "Example", STATE: "40", LSADC: "43", FUNCSTAT: "I" },
        want: [/Example town/, /INACTIVE/, /no government operating/],
        reject: []
      },
      {
        name: "the unified school district names the district",
        layer: "school-district-unified",
        service: "School/MapServer/0",
        props: { GEOID: "4022770", NAME: "Oklahoma City Public Schools", STATE: "40" },
        want: [/Oklahoma City Public Schools/],
        reject: []
      },
      {
        name: "the elementary school district names the district",
        layer: "school-district-elementary",
        service: "School/MapServer/2",
        props: { GEOID: "4000001", NAME: "Example Elementary School District", STATE: "40" },
        want: [/Example Elementary School District/],
        reject: []
      },
      // The level-14 map. Every Oklahoma subdivision is a census county
      // division (LSADC 22, FUNCSTAT S, measured 2026-10-15), so the card must
      // say no one is elected from it, name its county from the app's own
      // county file, and title it without TIGER's "CCD", since the card's
      // header already says Census County Division. A status code the card
      // does not carry prints no Government row rather than an improvised one.
      {
        name: "a census county division says no one is elected from it",
        layer: "county-subdivision",
        service: "Places_CouSub_ConCity_SubMCD/MapServer/1",
        props: { GEOID: "4010992426", NAME: "Oklahoma City Southwest CCD", BASENAME: "Oklahoma City Southwest", STATE: "40", COUNTY: "109", LSADC: "22", FUNCSTAT: "S" },
        want: [/Oklahoma City Southwest/, /Oklahoma County/, /no one is elected from it/, /no township governments/],
        reject: [/\bCCD\b/]
      },
      {
        name: "a subdivision the Census records as nonfunctioning says so",
        layer: "county-subdivision",
        service: "Places_CouSub_ConCity_SubMCD/MapServer/1",
        props: { GEOID: "4010992426", NAME: "Oklahoma City Southwest CCD", BASENAME: "Oklahoma City Southwest", STATE: "40", COUNTY: "109", LSADC: "22", FUNCSTAT: "N" },
        want: [/Oklahoma City Southwest/, /no functioning government/],
        reject: [/draws to report its counts/]
      },
      {
        name: "a status code the card does not carry prints NO government row",
        layer: "county-subdivision",
        service: "Places_CouSub_ConCity_SubMCD/MapServer/1",
        props: { GEOID: "4010992426", NAME: "Oklahoma City Southwest CCD", BASENAME: "Oklahoma City Southwest", STATE: "40", COUNTY: "109", LSADC: "22", FUNCSTAT: "A" },
        want: [/Oklahoma City Southwest/, /Oklahoma County/],
        reject: [/Government/]
      }
    ];

    for (const c of cases) {
      const context = await browser.newContext({ serviceWorkers: "block" });
      const page = await booted(context, `${BASE}#point=${POINT}&layers=${c.layer}`, async (p) => {
        // The layer is drawn and answered from a tile archive since 2026-10-17,
        // so the archive is refused here: the card then falls back to the
        // census loader, whose point query and whole-set download go to the
        // same service path, and this one route answers either with the same
        // feature (the archive-failure path il's smoke check 2d also holds).
        await p.route(`**/data/app/tiles/${c.layer}.pmtiles`, (r) => r.abort());
        await p.route(`**/${c.service}/query**`, (r) =>
          r.fulfill({ status: 200, contentType: "application/json", body: esriBody(c.props) }));
      });
      const info = await cardText(page, c.layer);
      const text = info.text || "";
      const missing = c.want.filter((re) => !re.test(text));
      const present = c.reject.filter((re) => re.test(text));
      check(c.name, !info.error && missing.length === 0 && present.length === 0,
        missing.length || present.length
          ? `missing=${missing} unwanted=${present} text=${noContacts(text).slice(0, 160)}`
          : noContacts(text).slice(0, 90));
      await context.close();
    }

    // (e) A member's own e-mail address and numbers reach that member's row
    //     as links. Where a city's page prints them beside one member, the
    //     seat carries them (scripts/city_councils.py, CONTACTS), and the
    //     build proved every one in the shipped file on the page its seat
    //     cites. The expected links are read from that file, so this check
    //     prints counts and never a value; a member the file gives nothing
    //     must show no link.
    {
      const roster = JSON.parse(readFileSync(join(INSTANCE_DIR, "data/app/ok-city-councils.json"), "utf8"));
      const props = { GEOID: "4023950", NAME: "Enid city", BASENAME: "Enid", STATE: "40", LSADC: "25", FUNCSTAT: "A" };
      const dial = (phone) => {
        // the engine's cardPhoneDial: the digits, stopping at an extension
        let s = String(phone);
        const m = /(^|[^A-Za-z])(?:ext(?:ension)?|x)[.:]?\s*\d/i.exec(s);
        if (m) s = s.slice(0, m.index + m[1].length);
        return "tel:" + s.replace(/[^\d+]/g, "");
      };
      const want = roster[props.GEOID].seats.filter((s) => s.name).map((s) => ({
        name: s.name,
        mails: s.email ? ["mailto:" + s.email] : [],
        tels: [s.phone].concat(s.phonesExtra || []).filter(Boolean).map(dial)
      }));
      const context = await browser.newContext({ serviceWorkers: "block" });
      const page = await booted(context, `${BASE}#point=${POINT}&layers=municipality`, async (p) => {
        // The municipality layer reads its tile archive before it asks the
        // Census, so the archive is refused and the stubbed query answers.
        await p.route("**/data/app/tiles/municipality.pmtiles", (r) => r.abort());
        await p.route("**/Places_CouSub_ConCity_SubMCD/MapServer/4/query**", (r) =>
          r.fulfill({ status: 200, contentType: "application/json", body: esriBody(props) }));
      });
      await cardText(page, "municipality");
      const rows = await page.evaluate(() =>
        Array.from(document.querySelectorAll("#card-municipality .card-person")).map((row) => ({
          name: (row.querySelector(".card-person-name") || {}).textContent || "",
          mails: Array.from(row.querySelectorAll('a[href^="mailto:"]')).map((a) => a.getAttribute("href")),
          tels: Array.from(row.querySelectorAll('a[href^="tel:"]')).map((a) => a.getAttribute("href"))
        })));
      const differ = want.filter((w) => {
        const row = rows.find((r) => r.name === w.name);
        return !row || JSON.stringify(row.mails) !== JSON.stringify(w.mails) ||
          JSON.stringify(row.tels) !== JSON.stringify(w.tels);
      }).length;
      const mails = want.filter((w) => w.mails.length).length;
      const tels = want.reduce((n, w) => n + w.tels.length, 0);
      check(`${props.BASENAME}'s members' own e-mail addresses and numbers are links on their own rows`,
        mails > 0 && tels > 0 && differ === 0,
        `${mails} e-mail links and ${tels} numbers across ${want.length} named members; ` +
        `${differ} rows differ from the shipped file`);
      await context.close();
    }
  }

  // 8. THE ZIP LAYER IS IN-STATE ONLY, AND THIS IS THE CHECK THAT PROVES IT.
  //    A ZCTA carries no STATE field, so this is the one layer here whose
  //    point query cannot be filtered server-side — and outside Oklahoma it
  //    does not answer with nothing, it answers with a real neighbouring ZIP.
  //    Measured against the live service 2026-10-09: Wichita Falls TX ->
  //    76301, Fort Smith AR -> 72903, against the Capitol's correct 73105. So
  //    without a coverage test this card would present another state's ZIP
  //    code as this app's answer.
  //
  //    THE OUT-OF-STATE HALF IS THE ONE THAT DISCRIMINATES, and the stub is
  //    what makes it honest: it answers with 76301 — a ZIP the live service
  //    really does return over the line — so a regression that drops
  //    `coverage` renders that card and fails here. Stubbing an EMPTY answer
  //    would pass for the wrong reason. The in-state half is equally
  //    load-bearing: coverage fails OPEN, so a test that only asserted hiding
  //    would also pass on a layer that had stopped working altogether.
  //
  //    The negative point is the worksheet's own, in Curry County, New Mexico
  //    (it was in Cooke County, Texas until Texas went live) — outside the
  //    county fabric's dissolve, which is what the coverage test reads. The
  //    stub still answers a Texas ZIP whatever point is asked.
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
          geometry: { rings: [[[-104, 33], [-96, 33], [-96, 36], [-104, 36], [-104, 33]]] }
        }]
      });
    }

    // in state: the layer answers, and answers from the stub
    {
      const context = await browser.newContext({ serviceWorkers: "block" });
      const page = await booted(context, `${BASE}#point=${POINT}&layers=zip-code`, async (p) => {
        // The layer is drawn and answered from a tile archive since 2026-10-17;
        // refusing it sends the card to the census loader, which this stub answers
        // (the archive-failure path il's smoke check 2d also holds).
        await p.route("**/data/app/tiles/zip-code.pmtiles", (r) => r.abort());
        await p.route(`**/${ZCTA}/query**`, (r) =>
          r.fulfill({ status: 200, contentType: "application/json", body: zctaBody("73105") }));
      });
      const info = await cardText(page, "zip-code");
      check("zip-code answers inside Oklahoma (coverage fails open, so this half matters)",
        !info.error && /73105/.test(info.text || ""),
        (info.text || "").slice(0, 90));
      await context.close();
    }

    // out of state: the layer HIDES, and the neighbouring ZIP never renders
    {
      const context = await browser.newContext({ serviceWorkers: "block" });
      const page = await booted(context, `${BASE}#point=${NEGATIVE_POINT}&layers=zip-code`, async (p) => {
        // The layer is drawn and answered from a tile archive since 2026-10-17;
        // refusing it sends the card to the census loader, which this stub answers
        // (the archive-failure path il's smoke check 2d also holds).
        await p.route("**/data/app/tiles/zip-code.pmtiles", (r) => r.abort());
        await p.route(`**/${ZCTA}/query**`, (r) =>
          r.fulfill({ status: 200, contentType: "application/json", body: zctaBody("76301") }));
      });
      const hidden = await page
        .waitForFunction(() => {
          const box = document.getElementById("toggle-zip-code");
          const block = box && box.closest(".layer-block");
          return block && block.hidden === true;
        }, null, { timeout: QUERY_TIMEOUT })
        .then(() => true, () => false);
      const info = await cardText(page, "zip-code");
      const leaked = /76301/.test(info.text || "");
      const stillOn = await page.evaluate(
        (n) => window[n].state.layersOn["zip-code"] === true, EXPORTS_NAME);
      check("zip-code hides outside Oklahoma rather than naming a Texas ZIP",
        hidden && !leaked && stillOn,
        `hidden=${hidden} leaked=${leaked} layersOn=${stillOn} text=${(info.text || "").slice(0, 90)}`);
      await context.close();
    }
  }

  // County commissioners (2026-10-11): the district from ODOT's map, the name
  // from the State Election Board's roster, dated. The Capitol sits in
  // Oklahoma County District 1, which the 2024 roster lists vacant, so the
  // anchor exercises the vacant path; Tulsa District 2 names its commissioner;
  // Beaver District 2 carries the note about the second copy of the map; and
  // the County card lists the whole board.
  {
    const context = await browser.newContext({ serviceWorkers: "block" });
    const at = async (pt, layers) => {
      const page = await booted(context, `${BASE}#point=${pt}&layers=${layers}`);
      const out = {};
      for (const id of layers.split(",")) out[id] = (await cardText(page, id)).text;
      return out;
    };
    const cap = await at(POINT, "county-commissioner,county");
    check("the Capitol is in Oklahoma County District 1, and the card says the roster listed it vacant",
          cap["county-commissioner"].indexOf("District 1") !== -1 &&
          cap["county-commissioner"].indexOf("Oklahoma County") !== -1 &&
          cap["county-commissioner"].indexOf("listed this seat as vacant") !== -1 &&
          cap["county-commissioner"].indexOf("November 5, 2024") !== -1,
          JSON.stringify(cap["county-commissioner"].slice(0, 300)));
    check("the County card lists Oklahoma County's whole board, the vacancy included",
          ["Brian Maughan", "Myles Davidson", "Vacant", "District 3"].every((n) => cap.county.indexOf(n) !== -1) &&
          // the card prints the number with non-breaking hyphens
          cap.county.replace(/\u2011/g, "-").indexOf("(405) 270-0082") !== -1,
          JSON.stringify(cap.county.slice(0, 300)));
    const tul = await at("36.1540,-95.9928", "county-commissioner");
    check("Tulsa County District 2 names its commissioner, dated to the roster, with no home town",
          tul["county-commissioner"].indexOf("Lonnie Sims") !== -1 &&
          tul["county-commissioner"].indexOf("Where this name comes from") !== -1 &&
          tul["county-commissioner"].indexOf("Two maps disagree") === -1,
          JSON.stringify(tul["county-commissioner"].slice(0, 300)));
    const bea = await at("36.8156,-100.5196", "county-commissioner");
    check("Beaver County District 2 says a second copy of the map draws the 1-2 line differently",
          bea["county-commissioner"].indexOf("C. J. Rose") !== -1 &&
          bea["county-commissioner"].indexOf("Two maps disagree near here") !== -1 &&
          bea["county-commissioner"].indexOf("University of Oklahoma") !== -1,
          JSON.stringify(bea["county-commissioner"].slice(0, 400)));
    await context.close();
  }

  // Tribal areas: Oklahoma draws its Census statistical areas, by Adam's
  // exception of 2026-10-10, and every such card says what they are. A shared
  // area names every nation on it, none first. Held at three real places and
  // at the Capitol, which lies outside every tribal area (2026-10-10).
  {
    const context = await browser.newContext({ serviceWorkers: "block" });
    const fieldsOf = (page) => page.$$eval("#card-tribal-government .card-field",
      (els) => els.map((e) => ({
        label: ((e.querySelector(".card-field-label") || {}).textContent || "").trim(),
        value: ((e.querySelector(".card-field-value") || {}).textContent || "").trim()
      })));
    const at = async (pt) => {
      const page = await booted(context, `${BASE}#point=${pt}&layers=tribal-government`);
      const card = await cardText(page, "tribal-government");
      const fields = await fieldsOf(page);
      return { text: card.text, by: (l) => (fields.find((f) => f.label === l) || {}).value || "" };
    };
    const t = await at("35.9154,-94.9700");
    check("Tahlequah names the Cherokee Nation, its seat, and says the area is the Census's, for counting people",
          t.by("Tribal government") === "Cherokee Nation" &&
          t.by("Seat of government") === "Tahlequah, OK" &&
          t.by("Land") === "Cherokee OTSA" &&
          t.by("What this area is").indexOf("count people") !== -1 &&
          t.by("What this area is").indexOf("not a legal boundary") !== -1 &&
          t.by("Why no names").indexOf("has not yet read") !== -1,
          JSON.stringify(t.text.slice(0, 300)));
    check("Tahlequah also lists the United Keetoowah Band, seated there in an area the Census names for the Cherokee Nation",
          t.text.indexOf("Also seated in this area") !== -1 &&
          t.text.indexOf("United Keetoowah Band of Cherokee Indians in Oklahoma") !== -1 &&
          t.text.indexOf("Delaware Tribe of Indians") !== -1,
          JSON.stringify(t.text.slice(-400)));
    const m = await at("35.4293,-96.3003");
    check("Okemah names the Muscogee (Creek) Nation and lists the three tribal towns seated in its area",
          m.by("Tribal government") === "The Muscogee (Creek) Nation" &&
          ["Thlopthlocco Tribal Town", "Kialegee Tribal Town", "Alabama-Quassarte Tribal Town"].every((n) => m.text.indexOf(n) !== -1),
          JSON.stringify(m.text.slice(-400)));
    const l = await at("34.6036,-98.3959");
    check("Lawton names all four nations of the shared area, each with its own seat, and no single seat",
          ["Kiowa", "Comanche Nation", "Apache Tribe of Oklahoma", "Fort Sill Apache"].every((n) => l.text.indexOf(n) !== -1) &&
          l.text.indexOf("4 nations share this area") !== -1 &&
          l.text.indexOf("Seat: Lawton") === -1 && l.text.indexOf("Seat: Elgin, OK") !== -1 &&
          l.by("Seat of government") === "",
          JSON.stringify(l.text.slice(0, 300)));
    const o = await at("36.6678,-96.3372");
    check("Pawhuska is on the Osage Reservation, which is not a statistical area",
          o.by("Tribal government") === "The Osage Nation" && o.by("What this area is") === "",
          JSON.stringify(o.text.slice(0, 200)));
    const off = await at(POINT);
    check("the Capitol is outside every tribal area and is told so in the layer's own words",
          off.text.indexOf("not on any tribal area the Census draws in Oklahoma") !== -1,
          JSON.stringify(off.text.slice(0, 120)));
    await context.close();
  }

  // ---- City Council District, drawn for the ten cities above 25,000
  // people whose wards elect their own members and are drawn, and answered
  // from the shipped files alone, so nothing here is stubbed. In Oklahoma
  // City, Tulsa, Moore, Enid and Lawton it names the member or members that
  // ward elects and no other, in the city's own word for the unit, and says
  // whose map the line comes from; in Bartlesville's Ward 3 it names the
  // mayor, the council having chosen that ward's member, and says nobody is
  // elected by the whole city there; in Edmond, which elects every seat
  // citywide, in Muskogee, whose wards are not drawn, and in Stillwater,
  // whose council has no wards, there is nothing to answer and the card says
  // why. The Oklahoma City point is the Capitol; the Tulsa, Moore, Enid and
  // Lawton points and the three outside points are the ward builder's own
  // anchors; the Bartlesville point is shapely's representative point of its
  // Ward 3 pulled in from the edge. Each lies inside the Census outline of
  // the city named (TIGERweb, read 2026-10-16; the Lawton and Muskogee points
  // 2026-10-21).
  for (const c of [
    { name: "Oklahoma City", point: POINT,
      want: [/Ward 7\b/, /Oklahoma City City Council/, /Camal Pennington/, /Council, Ward 7/,
        /elected by Ward 7/, /The mayor\. The City or Town card names the mayor\./,
        /the City of Oklahoma City's own map/, /within 4 metres/],
      reject: [/David Holt/, /JoBeth Hamon/, /Mark Stonecipher/, /elected by District/] },
    { name: "Tulsa", point: "36.09500,-95.94000",
      want: [/District 9\b/, /Tulsa City Council/, /Carol Bush/, /Councilor, District 9/,
        /elected by District 9/, /The mayor\./, /the City of Tulsa's own map/],
      reject: [/Monroe Nichols/, /Vanessa Hall-Harper/, /elected by Ward/] },
    { name: "Moore", point: "35.33000,-97.49000",
      want: [/Ward 3\b/, /Moore City Council/, /Sid Porter/, /Louie Williams/, /elected by Ward 3/,
        /the City of Moore's own map/],
      reject: [/Mark Hamm/, /Adam Webb/, /Melissa Hunt/] },
    { name: "Enid", point: "36.39560,-97.87840",
      want: [/Ward 5\b/, /Enid City Commission/, /Rob Stallings/, /Commissioner, Ward 5/,
        /elected by Ward 5/, /the City of Enid's own map/],
      reject: [/David Mason/, /Cheryl Patterson/] },
    { name: "Bartlesville's Ward 3", point: "36.72616,-95.96557",
      want: [/Ward 3\b/, /Bartlesville City Council/, /Jim Curd, Jr\./, /Mayor/, /elected to the council by Ward 3/,
        /The council chooses the mayor and vice mayor from among its members/],
      reject: [/Elected by the whole city/, /Tim Sherrick/, /Trevor Dorsey/] },
    { name: "Edmond", point: "35.65280,-97.47810",
      want: [/not in a council ward or district this map draws/, /Broken Arrow, Owasso, Jenks and Edmond/],
      reject: [/Edmond City Council/] },
    { name: "Lawton", point: "34.60360,-98.39590",
      want: [/Ward 5\b/, /Lawton City Council/, /Allan Hampton/, /elected by Ward 5/,
        /The mayor\./, /the City of Lawton's own map/],
      reject: [/Stan Booker/, /Lane Hooton/, /Randy Warren/, /not drawn yet/] },
    { name: "Muskogee", point: "35.74860,-95.37120",
      want: [/not in a council ward or district this map draws/, /Muskogee's wards are not drawn yet/],
      reject: [/Muskogee City Council/, /Lawton's/] },
    { name: "Stillwater", point: "36.11560,-97.05840",
      want: [/not in a council ward or district this map draws/, /Stillwater's council has no wards/,
        /names the mayor and council of all 16/],
      reject: [/Stillwater City Council/] },
  ]) {
    const context = await browser.newContext({ serviceWorkers: "block" });
    const page = await booted(context, `${BASE}#point=${c.point}&layers=city-ward`);
    const info = await cardText(page, "city-ward");
    const text = info.text || "";
    const missing = c.want.filter((re) => !re.test(text));
    const present = c.reject.filter((re) => re.test(text));
    check(`city-ward card at ${c.name} names only what that ward elects, in the city's own word`,
      !info.error && missing.length === 0 && present.length === 0,
      `missing=${missing} unwanted=${present} text=${noContacts(text).slice(0, 200)}`);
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
