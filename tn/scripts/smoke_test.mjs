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
const POINT = "36.16590,-86.78440"; // the State Capitol, Nashville, Davidson County
const OFFLINE = ["county", "us-house", "tn-senate", "tn-house", "county-commissioner", "voting-precinct", "tn-judicial-district"];
const EXPECT_DISTRICT = { "county": "Davidson County", "us-house": "7", "tn-senate": "21", "tn-house": "51", "county-commissioner": "19", "voting-precinct": "Precinct 19-4", "tn-judicial-district": "20" };
const NEGATIVE_POINT = "34.90000,-86.60000"; // near Hazel Green, Madison County, ALABAMA, about 11 km south of the state line — outside Tennessee, and inside permalink_gate (minLat 34.80) so the app answers the click and every shipped layer correctly returns nothing. Measured 2026-10-10: TIGERweb's state layer names Alabama at this point (control: the Capitol anchor returns Tennessee). ALABAMA'S OUTLINE HAS COVERED THIS POINT SINCE THE CHANGE THAT PUBLISHED ALABAMA (batch 3 of the state-level launch, written 2026-11-12), AND THE POINT STAYS: measured that day on a 0.05-degree grid, no ground in this app's gate lies more than 2 km from every outline in fleet-outlines.json, because all eight of Tennessee's neighbours are served. It is still outside Tennessee and outside every shipped boundary file, which is all the checks that boot on it or select it ask, and a selection the app makes itself never leaves; the click that had to stay here (Huntsville) became an Alabama routing case in the same change, as Kentucky's did once Ohio was live. ALABAMA WAS CHOSEN on 2026-10-10 because no instance served it and none was planned next: Arkansas and Mississippi, both on the next-states list then, were passed over so this point would not have to move when either went live.
const APP_NAME = "districtry Tennessee";
const EXPECT_LAYERS = 19;
// ==== GENERATED:END smoke-config ====
// Fork-specific smoke-test constants (the reference repo hoists its own set
// here). The template's CHI-scenario checks are dropped at build time, so the
// GAP_PROBE / MOVE_POINT / STRAGGLER_* names below are contract stubs — the
// span's consumers keep the names resolvable; grow real fixtures (and restore
// the corresponding checks from the reference repo's smoke_test.mjs) as this
// fork ships the layers they exercise.
const EXPORTS_NAME = "TennesseeExplorer";
const PORTAL_HOST = "data.invalid"; // must stay a non-empty hostname: an empty string would abort every request
// Geocoder type-ahead fixture: RAW carries an embedded unit the app's cleaner
// must strip to CLEANED; the Photon STUB answers only CLEANED, so the check
// proves the strip-and-retry path with no live network.
const GEOCODER_QUERY_RAW = "16 W Jones St Suite 200, Capital City";
const GEOCODER_UNIT_FRAGMENT = "Suite 200";
const GEOCODER_QUERY_CLEANED = "16 W Jones St, Capital City";
const GEOCODER_STUB_FEATURE = {
  type: "Feature",
  geometry: { type: "Point", coordinates: [-86.7844, 36.1659] },
  properties: {
    // the typed number: an answer without it shows the street instead of
    // a row (ENGINE geocoder-search runAddressSearch)
    housenumber: "16",
    street: "W Jones St",
    city: "Capital City",
    state: "Tennessee",
    postcode: "00000"
  }
};
// Contract stubs (their consuming checks are reference-fork scenarios,
// dropped from this template's body):
const GAP_PROBE = { county: "statewide", label: "Statewide", lat: 36.1659, lng: -86.7844 };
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
  //     TENNESSEE BORDERS EIGHT LIVE INSTANCES, ALL OF ITS NEIGHBOURS, so
  //     every case here is the routing half. Kentucky, North Carolina,
  //     Arkansas (live since 2026-10-15) and Mississippi (live since
  //     2026-10-16) are covered, and Missouri, Virginia, Georgia and Alabama
  //     since their go-lives, so a point just over any of those lines must
  //     open that app. Huntsville, Alabama was the click that had to stay
  //     HERE (1a2-ii) until Alabama's go-live (batch 3 of the state-level
  //     launch) made it a case: it is about 30 km south of the state line and
  //     inside Alabama's outline in fleet-outlines.json and no other. The
  //     stays-here check went with it, because measured the same day on a
  //     0.05-degree grid no ground in this app's gate lies more than 2 km
  //     from every outline, as Kentucky's had found once Ohio was live; the
  //     negative point stays in Alabama, since every check that uses it
  //     boots or selects it here and none clicks it. Dalton, Georgia joined as a case in the change
  //     that published Georgia: it is the OUTSIDE anchor this app's own outline
  //     builder already holds outside Tennessee, about 24 km south of the state
  //     line, and is inside Georgia's outline in fleet-outlines.json and no
  //     other. Abingdon, Virginia joined as a
  //     case in the change that published Virginia: it is the OUTSIDE anchor
  //     this app's own outline builder already holds outside Tennessee, about
  //     13 km north of the state line, and is inside Virginia's outline in
  //     fleet-outlines.json and no other. Southaven joined as a case in the
  //     change that published Mississippi: it sits about 2.6 km south of this app's own outline,
  //     inside Mississippi's outline in fleet-outlines.json and no other. This
  //     instance answers its own side from the coverage rings the wash
  //     retained — no fetch. Chicago proves the file is still read for ground
  //     nowhere near this state.
  {
    const cases = [
      { name: "Chicago", lat: 41.8825, lng: -87.6285, want: "https://districtry.com/il/" },
      { name: "Bowling Green, Kentucky", lat: 36.9685, lng: -86.4808, want: "https://districtry.com/ky/" },
      { name: "Murphy, North Carolina", lat: 35.0876, lng: -84.0213, want: "https://districtry.com/nc/" },
      { name: "West Memphis, Arkansas", lat: 35.1465, lng: -90.1845, want: "https://districtry.com/ar/" },
      { name: "Southaven, Mississippi", lat: 34.9690, lng: -90.0130, want: "https://districtry.com/ms/" },
      { name: "Abingdon, Virginia", lat: 36.7098, lng: -81.9773, want: "https://districtry.com/va/" },
      { name: "Dalton, Georgia", lat: 34.7698, lng: -84.9702, want: "https://districtry.com/ga/" },
      { name: "Huntsville, Alabama", lat: 34.7304, lng: -86.5861, want: "https://districtry.com/al/" },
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
      check(`a click on ${c.name} from Tennessee opens ${c.want} with the point`, !!went, went || page.url());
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
    // 2a. A COMMISSIONER'S OWN NUMBERS RIDE THE PERSON ROW, as the county's
    //     page prints them, since Adam's ruling of 2026-10-17 ("if the
    //     official government source uses personal phone numbers, we publish
    //     those"). The numbers expected are read from the shipped roster for
    //     the anchor's own district, so a weekly refresh that changes them
    //     changes what is expected; a district whose members carry none is
    //     reported, never passed as a check. The card shows numbers with
    //     no-break hyphens, folded back before comparing.
    {
      const id = "county-commissioner";
      const want = await page.evaluate(async (d) => {
        const r = await fetch("data/app/tn-commissioners.json").then((x) => x.json());
        const county = r["47037"] || {};
        const out = [];
        ((county.districts || {})[d] || []).forEach((m) => {
          if (m.phone) out.push(String(m.phone));
          (m.phonesExtra || []).forEach((p) => out.push(String(p)));
        });
        return out;
      }, EXPECT_DISTRICT[id]);
      const info = await cardText(page, id);
      const text = (info.text || "").replace(/\u2011/g, "-");
      if (!want.length) {
        console.log(`  SKIP  ${id} member's own number — the anchor district's members print none`);
      } else {
        const missing = want.filter((p) => !text.includes(p));
        check(`${id} card shows every number the county prints for the anchor district`,
          !info.error && missing.length === 0,
          missing.length ? `${missing.length} of ${want.length} missing in: ${text.slice(0, 160)}` : `${want.length} shown`);
      }
    }
    // 2a'. THE JUDICIAL CARD NAMES THE ANCHOR DISTRICT'S JUDGES from the
    //      shipped file (read once by hand), with the date it was read.
    //      The names sit behind a closed expander, so this reads textContent.
    {
      const id = "tn-judicial-district";
      await cardText(page, id);
      const got = await page.evaluate(async (d) => {
        const r = await fetch("data/app/tn-trial-judges.json").then((x) => x.json());
        const names = ((r[d] || {}).judges || []).map((j) => String(j.name));
        const el = document.getElementById("card-tn-judicial-district");
        const text = el ? el.textContent : "";
        return { names: names, missing: names.filter((n) => !text.includes(n)),
          dated: /directory listed for the district on \d{1,2} [A-Z][a-z]+ \d{4}/.test(text) };
      }, EXPECT_DISTRICT[id]);
      check(`${id} card names every judge the file lists for District ${EXPECT_DISTRICT[id]}, with the read date`,
        got.names.length > 0 && got.missing.length === 0 && got.dated,
        `${got.names.length} listed, ${got.missing.length} missing, dated ${got.dated}`);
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


  // 2s. THE CENSUS'S "SCHOOL DISTRICT NOT DEFINED" RECORD IS NOT A DISTRICT
  //     (2026-11-10). TIGER files ground no school district covers under a
  //     placeholder named "School District Not Defined" (GEOID state + 99997),
  //     and until that day the unified card printed it as the reader's school
  //     district, lit it and offered to compare it. Here that ground is
  //     Shelby County beside the Mississippi River. The census host is refused, so the card can only answer from
  //     the shipped archive, which still carries the placeholder. The control
  //     point keeps the check honest: a pin button that is never drawn would
  //     pass the first half alone.
  {
    const SCHOOL_PLACEHOLDER = "35.27870,-90.13945";
    const SCHOOL_CONTROL = "36.16270,-86.78160";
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
            { NAME: "School District Not Defined", GEOID: "4799997" }),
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

  // 6. The USGS structures loader PAGES, and the second page reaches the card.
  //    fire-station is 1,830 points in Tennessee's envelope (measured
  //    2026-10-10) against a 2,000-record cap the service reports as HTTP 200 +
  //    exceededTransferLimit rather than an error — under the cap today, and
  //    170 stations from a single request silently dropping the rest while the
  //    nearest-3 card still looks correct at every point. That failure is
  //    invisible to the source manifest's count row, because returnCountOnly
  //    is not subject to maxRecordCount and answers the true count whatever
  //    the client does. This is the check that can see it.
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
      attributes: { NAME: `FAR STATION ${i}`, ADDRESS: "1 Far Rd", CITY: "Memphis", STATE: "TN", ZIPCODE: "38103" },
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
                              CITY: "Nashville", STATE: "TN", ZIPCODE: "37219" },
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
      /Nashville, TN/.test(text), text.slice(0, 140));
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
  //    ARCHIVES, and the stubs stay anyway: a case below exists in no
  //    archive (an affix no table carries), so each case refuses its
  //    layer's archive and the stub decides the card.
  //
  //    WHAT IS ACTUALLY WORTH TESTING IS THIS INSTANCE'S OWN CODE, and none of
  //    it is exercised by a live fetch that happens to work. Three claims, each
  //    written for Tennessee and each wrong in a way a reader would see:
  //
  //    (a) The municipality card states the style the Census records — a city
  //        or a town — and an affix the card does not know produces NO type
  //        row rather than an improvised one.
  //    (b) The three consolidated city-county governments say so, matched on
  //        both name shapes the Census uses ("... metropolitan government" and
  //        "Hartsville/Trousdale County"). The fixtures are the Census's own
  //        records for all three (GEOID, NAME, BASENAME, LSADC, FUNCSTAT, read
  //        2026-10-10).
  //    (c) All three school tilings answer, and an elementary or secondary
  //        card prints the grades in words, because the grade split is why a
  //        reader there has two districts.
  //    (d) A place above 25,000 names its mayor and every council seat from
  //        the roster, joined on the Census id the stub carries, with who
  //        elects each seat; a place outside the 28 says it names nobody.
  //        The roster is the shipped data/app file, so this also holds the
  //        join to it.
  {
    function esriPolygon(props) {
      return {
        attributes: props,
        geometry: { rings: [[[-87.5, 35.5], [-86, 35.5], [-86, 36.5], [-87.5, 36.5], [-87.5, 35.5]]] }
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

    const PLACES = "Places_CouSub_ConCity_SubMCD/MapServer/4";
    const cases = [
      {
        name: "a city names itself a city, and names its mayor and board",
        layer: "municipality", service: PLACES,
        props: { GEOID: "4727740", NAME: "Franklin city", BASENAME: "Franklin", STATE: "47", LSADC: "25", FUNCSTAT: "A" },
        want: [/Franklin city/, /Incorporated city/, /Ken Moore/, /Patrick Baggett/, /Alderman, Ward 4/,
          /elected by Ward 4/, /Alderman, At large/, /Greg Caesar/, /How the seats are elected/,
          /Read on/, /Which ward this point is in/],
        reject: [/consolidated/, /Incorporated town/, /Not named here/]
      },
      {
        name: "a town that elects every seat by the whole town says so",
        layer: "municipality", service: PLACES,
        props: { GEOID: "4769420", NAME: "Smyrna town", BASENAME: "Smyrna", STATE: "47", LSADC: "43", FUNCSTAT: "A" },
        want: [/Smyrna town/, /Incorporated town/, /Mary Esther Reed/, /Council, At large/,
          /elected by the whole town/, /All six council members are elected by the voters of the whole town/],
        reject: [/elected by (Ward|District)/, /this point is in/, /Not named here/, /Incorporated city/]
      },
      {
        name: "a city that ties seats to wards and elects them all citywide says so",
        layer: "municipality", service: PLACES,
        props: { GEOID: "4770580", NAME: "Spring Hill city", BASENAME: "Spring Hill", STATE: "47", LSADC: "25", FUNCSTAT: "A" },
        want: [/Spring Hill city/, /John Canepari/, /Alderman, Ward 1/, /elected by the whole city/,
          /each holds one of the two seats assigned to each of the city's four wards/],
        reject: [/elected by Ward/, /this point is in/, /Not named here/]
      },
      {
        name: "a town names itself a town, not a city, and names nobody",
        layer: "municipality", service: PLACES,
        props: { GEOID: "4753460", NAME: "Nolensville town", BASENAME: "Nolensville", STATE: "47", LSADC: "43", FUNCSTAT: "A" },
        want: [/Nolensville town/, /Incorporated town/, /Not named here/],
        reject: [/consolidated/, /Incorporated city/, /Mayor/]
      },
      {
        name: "an affix the card does not carry prints NO type row",
        layer: "municipality", service: PLACES,
        props: { GEOID: "4799999", NAME: "Nowhere village", BASENAME: "Nowhere", STATE: "47", LSADC: "47", FUNCSTAT: "A" },
        want: [/Nowhere village/],
        reject: [/Incorporated city/, /Incorporated town/, /consolidated/]
      },
      {
        name: "Nashville's metropolitan government says it is consolidated",
        layer: "municipality", service: PLACES,
        props: { GEOID: "4752006", NAME: "Nashville-Davidson metropolitan government (balance)", BASENAME: "Nashville-Davidson metropolitan government (balance)", STATE: "47", LSADC: "00", FUNCSTAT: "F" },
        want: [/Nashville-Davidson metropolitan government/, /consolidated city-county government/,
          /Freddie O'Connell/, /Angie Emery Henderson/, /Vice Mayor/, /elected by the whole county/,
          /named on the County Commission District card/],
        reject: [/Incorporated city/, /Incorporated town/, /Not named here/, /this point is in/]
      },
      {
        name: "Hartsville/Trousdale County says it is consolidated",
        layer: "municipality", service: PLACES,
        props: { GEOID: "4732742", NAME: "Hartsville/Trousdale County", BASENAME: "Hartsville/Trousdale County", STATE: "47", LSADC: "00", FUNCSTAT: "A" },
        want: [/Hartsville\/Trousdale County/, /consolidated city-county government/],
        reject: [/Incorporated city/, /Incorporated town/]
      },
      {
        name: "Lynchburg's metropolitan government says it is consolidated",
        layer: "municipality", service: PLACES,
        props: { GEOID: "4744382", NAME: "Lynchburg, Moore County metropolitan government", BASENAME: "Lynchburg, Moore County", STATE: "47", LSADC: "MG", FUNCSTAT: "A" },
        want: [/Lynchburg, Moore County metropolitan government/, /consolidated city-county government/],
        reject: [/Incorporated city/, /Incorporated town/]
      },
      {
        name: "the unified school district names the district",
        layer: "school-district-unified", service: "School/MapServer/0",
        props: { GEOID: "4703180", NAME: "Metropolitan Nashville Public School District", STATE: "47", LOGRADE: "PK", HIGRADE: "12" },
        want: [/Metropolitan Nashville Public School District/, /Pre-kindergarten to grade 12/, /A unified district/,
          /boards of the state's fourteen special school districts, and this district is not one of them/],
        reject: [/Board member/]
      },
      // A special school district names its board from the shipped roster
      // (tn/data/app/tn-special-school-boards.json), each member with the
      // district the page lists them under, and says where the names came
      // from; its footer links the district's own board page.
      {
        name: "a special school district names its board, each member with their district",
        layer: "school-district-unified", service: "School/MapServer/0",
        props: { GEOID: "4701400", NAME: "Gibson County School District", STATE: "47", LOGRADE: "PK", HIGRADE: "12" },
        want: [/Gibson County School District/, /Tom Lannom/, /Chairman/, /District 3/, /Richard Addo/,
          /As listed on Gibson County Special School District's own website/, /board of education/i],
        reject: [/Not named here/, /State school directory/]
      },
      {
        name: "the elementary school district prints its grades in words",
        layer: "school-district-elementary", service: "School/MapServer/2",
        props: { GEOID: "4701260", NAME: "Franklin Special School District", STATE: "47", LOGRADE: "PK", HIGRADE: "08" },
        want: [/Franklin Special School District/, /Pre-kindergarten to grade 8/, /Secondary\) card names/,
          /Robert Blair/, /Kevin Townsel/],
        reject: [/08/, /Not named here/]
      },
      {
        name: "the secondary school district names the county's district",
        layer: "school-district-secondary", service: "School/MapServer/1",
        props: { GEOID: "4747187", NAME: "Williamson County School District in Franklin", STATE: "47", LOGRADE: "09", HIGRADE: "12" },
        want: [/Williamson County School District in Franklin/, /Grade 9 to grade 12/, /Elementary\) card names/],
        reject: []
      },
      {
        name: "a grade code the card does not know prints NO grade row",
        layer: "school-district-unified", service: "School/MapServer/0",
        props: { GEOID: "4799998", NAME: "Example School District", STATE: "47", LOGRADE: "UG", HIGRADE: "12" },
        want: [/Example School District/],
        reject: [/Grades, as the Census/]
      },
      // The level-14 map. Every Tennessee subdivision is a civil district
      // ("District N", LSADC 28, FUNCSTAT N, all 855, measured 2026-10-15).
      // The card must title it "Civil District N" so neither it nor the hover
      // row reads as a commission district, say it has no government, name
      // its county from the app's own county file, and always say its number
      // is not a commission district's. A name TIGER writes in another shape
      // is shown as it stands, without that note, and a status code the card
      // does not carry prints no Government row.
      {
        name: "a civil district is titled as one and says it is not a commission district",
        layer: "county-subdivision", service: "Places_CouSub_ConCity_SubMCD/MapServer/1",
        props: { GEOID: "4703793458", NAME: "District 19", BASENAME: "19", STATE: "47", COUNTY: "037", LSADC: "28", FUNCSTAT: "N" },
        want: [/Civil District 19/, /Davidson County/, /no one is elected to run it/, /not to a county commission district/],
        reject: []
      },
      {
        name: "a civil district with a status code the card does not carry prints NO government row",
        layer: "county-subdivision", service: "Places_CouSub_ConCity_SubMCD/MapServer/1",
        props: { GEOID: "4703793458", NAME: "District 19", BASENAME: "19", STATE: "47", COUNTY: "037", LSADC: "28", FUNCSTAT: "A" },
        want: [/Civil District 19/, /not to a county commission district/],
        reject: [/Government/]
      },
      {
        name: "a subdivision name in another shape is shown as TIGER writes it",
        layer: "county-subdivision", service: "Places_CouSub_ConCity_SubMCD/MapServer/1",
        props: { GEOID: "4703799999", NAME: "Example CCD", BASENAME: "Example", STATE: "47", COUNTY: "037", LSADC: "22", FUNCSTAT: "S" },
        want: [/Example CCD/],
        reject: [/Civil District Example/, /Not a commission district/]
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
      const roster = JSON.parse(readFileSync(join(INSTANCE_DIR, "data/app/tn-city-councils.json"), "utf8"));
      const props = { GEOID: "4733280", NAME: "Hendersonville city", BASENAME: "Hendersonville", STATE: "47", LSADC: "25", FUNCSTAT: "A" };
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
  //    point query cannot be filtered server-side — and outside Tennessee it
  //    does not answer with nothing, it answers with a real neighbouring ZIP.
  //    Measured against the live service 2026-10-10: Bowling Green KY ->
  //    42101 and the worksheet's negative point in Alabama -> 35773, against
  //    the Capitol's correct 37219. So without a coverage test this card
  //    would present another state's ZIP code as this app's answer.
  //
  //    THE OUT-OF-STATE HALF IS THE ONE THAT DISCRIMINATES, and the stub is
  //    what makes it honest: it answers with 35773 — the ZIP the live service
  //    really does return at that point — so a regression that drops
  //    `coverage` renders that card and fails here. Stubbing an EMPTY answer
  //    would pass for the wrong reason. The in-state half is equally
  //    load-bearing: coverage fails OPEN, so a test that only asserted hiding
  //    would also pass on a layer that had stopped working altogether.
  //
  //    The negative point is the worksheet's own, in Madison County, Alabama —
  //    outside the county fabric's dissolve, which is what the coverage test
  //    reads.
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
          geometry: { rings: [[[-87.5, 34.5], [-86, 34.5], [-86, 36.5], [-87.5, 36.5], [-87.5, 34.5]]] }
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
          r.fulfill({ status: 200, contentType: "application/json", body: zctaBody("37219") }));
      });
      const info = await cardText(page, "zip-code");
      check("zip-code answers inside Tennessee (coverage fails open, so this half matters)",
        !info.error && /37219/.test(info.text || ""),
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
          r.fulfill({ status: 200, contentType: "application/json", body: zctaBody("35773") }));
      });
      const hidden = await page
        .waitForFunction(() => {
          const box = document.getElementById("toggle-zip-code");
          const block = box && box.closest(".layer-block");
          return block && block.hidden === true;
        }, null, { timeout: QUERY_TIMEOUT })
        .then(() => true, () => false);
      const info = await cardText(page, "zip-code");
      const leaked = /35773/.test(info.text || "");
      const stillOn = await page.evaluate(
        (n) => window[n].state.layersOn["zip-code"] === true, EXPORTS_NAME);
      check("zip-code hides outside Tennessee rather than naming an Alabama ZIP",
        hidden && !leaked && stillOn,
        `hidden=${hidden} leaked=${leaked} layersOn=${stillOn} text=${(info.text || "").slice(0, 90)}`);
      await context.close();
    }
  }

  // county-commissioner NAMES THE DISTRICT'S SEATS FROM THE ROSTER, and says
  // so when it cannot. The roster is stubbed so this holds the CARD to a
  // fixture rather than to whichever names this week's refresh shipped: one
  // district with a named seat carrying a seat label, a role and two
  // telephone numbers (the second with the county's own label, which the
  // card must print, since Adam's ruling of 2026-10-17 that a number a
  // government prints beside an official ships), a vacancy the
  // county states, and a countywide member, which must render under its own
  // label, and the county's own name for a district the state numbers
  // (Dyer letters its districts), beside the state's number. The second half
  // stubs an empty roster and requires the not-named
  // sentence, because a card that names nobody must still say why, and a
  // third stubs a seat the county counts filled without naming its holder.
  {
    const roster = {
      "47037": {
        county: "Davidson County", seatTitle: "Council Member", bodyName: "Metro Council",
        sourceUrl: "https://www.nashville.gov/departments/council/districts",
        readAt: "2026-10-11", seats: 3, domains: ["nashville.gov"],
        districts: { "19": [
          { name: "Fixture Member", seat: "A", role: "Chair", email: "fixture@nashville.gov",
            phone: "615-555-0100", phonesExtra: ["cell 615-555-0199"] },
          { vacant: true, seat: "B" }
        ] },
        districtLabels: { "19": "District S" },
        atLarge: [{ name: "Fixture Countywide" }]
      }
    };
    for (const [label, body, want, wantNot] of [
      ["names the district's seats, a stated vacancy and the countywide members",
       roster,
       [/Fixture Member/, /Council Member/, /Seat A/, /Chair/, /Seat B/, /Vacant/,
        /615-555-0100/, /cell 615-555-0199/,
        /elects 2 members: 1 named above and 1 seat empty\./,
        /Elected countywide/i, /Fixture Countywide/, /read 11 October 2026/,
        /District S\. The state's map numbers it District 19\./],
       /Not named here yet/],
      ["says it names nobody where the roster has not reached the county",
       {}, [/Not named here yet/], /Fixture/],
      // a seat the county counts as filled without naming its holder (Henry,
      // 2026-12-18) is "Not listed", never "Vacant"
      ["prints a seat the county counts filled but does not name as not listed",
       { "47037": Object.assign({}, roster["47037"], { districts: { "19": [
         { name: "Fixture Member" }, { unnamed: true }] } }) },
       [/Fixture Member/, /Not listed\. The county's own page counts this seat as filled/,
        /elects 2 members: 1 named above and 1 seat not listed\./],
       /Vacant/]
    ]) {
      const context = await browser.newContext({ serviceWorkers: "block" });
      const page = await booted(context, `${BASE}#point=${POINT}&layers=county-commissioner`, async (p) => {
        await p.route("**/data/app/tn-commissioners.json", (r) =>
          r.fulfill({ status: 200, contentType: "application/json", body: JSON.stringify(body) }));
      });
      const info = await cardText(page, "county-commissioner");
      // the card prints a number's hyphens as U+2011 so it never breaks
      // across a line; fold them back before comparing
      const text = (info.text || "").replace(/\u2011/g, "-");
      const missing = want.filter((re) => !re.test(text)).map(String);
      check(`county-commissioner ${label}`,
        !info.error && missing.length === 0 && !wantNot.test(text),
        missing.length ? `missing ${missing.join(" ")} in: ${text.slice(0, 160)}` : text.slice(0, 120));
      await context.close();
    }
  }
  // ---- Tribal Government. The Tennessee part of the Mississippi Choctaw
  // trust land near Henning names the nation, its seat in Mississippi and its
  // Tribal Chief and Council from the nation's own page; a point off tribal
  // land is told so in the layer's own words. The point is shapely's
  // representative point of the shipped land clipped to the state outline
  // (2026-10-15).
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
    const c = await at("35.67906,-89.59052");
    check("the trust land near Henning names the nation, its seat and its Tribal Chief and Council",
          c.by("Tribal government") === "Mississippi Band of Choctaw Indians" &&
          c.by("Seat of government") === "Choctaw, MS" &&
          c.by("Land") === "Mississippi Choctaw Off-Reservation Trust Land" &&
          c.by("Population").indexOf("about 4% of it lies in Tennessee") !== -1 &&
          c.text.indexOf("Cyrus Ben") !== -1 &&
          c.text.indexOf("From the nation's own council page") !== -1 &&
          !c.by("Why no names"),
          JSON.stringify(c.text.slice(0, 200)));
    const off = await at(POINT);
    check("a point off tribal land is told so in the layer's own words",
          off.text.indexOf("not on tribal land") !== -1 && off.text.indexOf("1 tribal area") !== -1,
          JSON.stringify(off.text.slice(0, 120)));
    await context.close();
  }

  // ---- City Council District, drawn for the eleven cities above 25,000
  // people that elect by district or ward and publish a map that can be
  // drawn, and answered from the shipped files alone, so nothing here is
  // stubbed. In Clarksville, Franklin, Jackson, Chattanooga and
  // Hendersonville it names the members that district or ward elects and no
  // others, in the city's own word for the unit, and in the last two it says
  // whose copy of the city's map it is drawn from; in Memphis, where a point lies in a district and a super district,
  // it names the district's member and the super district's three under
  // their own labels and nobody else; in Knoxville, whose districts are not
  // drawn, in Murfreesboro, which elects every seat by the whole city, and
  // at the State Capitol, whose council districts are the County Commission
  // District layer's, there is nothing to answer and the card says why.
  // Each district point is one the ward builder's own anchors hold, and the
  // other three are inside the Census outline of the city named (TIGERweb,
  // read 2026-10-16); the Knoxville point is also one of the ward builder's
  // points that must fall in no district.
  for (const c of [
    { name: "Clarksville", point: "36.52980,-87.35950",
      want: [/Ward 6\b/, /Clarksville City Council/, /Wanda Smith/, /Council, Ward 6/, /elected by Ward 6/,
        /The mayor\. The City or Town card names the mayor\./, /Clarksville and Montgomery County's shared GIS/,
        /within 4 metres/],
      reject: [/Brian Zacharias/, /Keri Lovato/, /Joe Pitts/, /elected by District/] },
    { name: "Franklin", point: "35.92510,-86.86890",
      want: [/Ward 4\b/, /Franklin Board of Mayor and Aldermen/, /Patrick Baggett/, /Alderman, Ward 4/,
        /elected by Ward 4/, /The mayor and four aldermen/, /the City of Franklin's own map/],
      reject: [/Beverly Burger/, /Greg Caesar/, /Ken Moore/] },
    { name: "Jackson", point: "35.61450,-88.81390",
      want: [/District 2\b/, /Jackson City Council/, /Johnny Lee Dodd/, /elected by District 2/,
        /Plan A, effective May 2023/],
      reject: [/elected by Ward/, /J\.P\. Stovall/, /Scott Conger/] },
    { name: "Memphis", point: "35.14950,-90.04900",
      want: [/District 7\b/, /Memphis City Council/, /Michalyn Easter-Thomas/, /elected by District 7/,
        /Super District 8\b/, /JB Smiley, Jr\./, /Janika White/, /Yolanda Cooper-Sutton/,
        /elected by Super District 8/, /The mayor\. The City or Town card names the mayor\./,
        /Ordinance 5870/],
      reject: [/Rhonda Logan/, /Chase Carlisle/, /Jeff Warren/, /Paul Young/, /not in a council district/] },
    { name: "Chattanooga", point: "35.13527,-85.21281",
      want: [/District 3\b/, /Chattanooga City Council/, /Jeff Davis/, /elected by District 3/,
        /a copy the City of Chattanooga publishes of its own map/, /within 4 metres/],
      reject: [/Chip Henderson/, /Jenny Hill/, /Ron Elliott/, /elected by Ward/] },
    { name: "Hendersonville", point: "36.31271,-86.59601",
      want: [/Ward 2\b/, /Hendersonville Board of Mayor and Aldermen/, /Don Ward/, /Michael Martin/,
        /Alderman, Ward 2/, /elected by Ward 2/, /Sumner County's copy of the City of Hendersonville's map/],
      reject: [/Mark Burgdorf/, /Terri Goodwin/, /Eddie Roberson/, /elected by District/] },
    { name: "Knoxville", point: "35.96060,-83.92070",
      want: [/not in a council district or ward this map draws/, /Knoxville and Lebanon elect by district or ward too/],
      reject: [/Knoxville City Council/] },
    { name: "Murfreesboro", point: "35.84590,-86.39200",
      want: [/not in a council district or ward this map draws/, /names the mayor and council of all 28/],
      reject: [/Murfreesboro City Council/] },
    { name: "the State Capitol", point: POINT,
      want: [/not in a council district or ward this map draws/,
        /Nashville's council districts are on the County Commission District layer/],
      reject: [/Metropolitan Council/] },
  ]) {
    const context = await browser.newContext({ serviceWorkers: "block" });
    const page = await booted(context, `${BASE}#point=${c.point}&layers=city-ward`);
    const info = await cardText(page, "city-ward");
    const text = info.text || "";
    const missing = c.want.filter((re) => !re.test(text));
    const present = c.reject.filter((re) => re.test(text));
    check(`city-ward card at ${c.name} names only what that district elects, in the city's own word`,
      !info.error && missing.length === 0 && present.length === 0,
      `missing=${missing} unwanted=${present} text=${noContacts(text).slice(0, 200)}`);
    await context.close();
  }

  // School board districts come from two files: the Comptroller's map for
  // eighteen counties, and the commission districts 38 counties' boards are
  // elected from (tn/scripts/build_tn_school_board_from_commission.py). One
  // point in each kind, one county joined from several commission districts,
  // and one county drawn by neither, whose card must say so.
  for (const c of [
    { name: "Maryville (Blount, the Comptroller's map)", point: "35.75650,-83.97050",
      want: [/District 5\b/, /Blount County board of education/, /within 4 metres/],
      reject: [/county commission's districts/] },
    { name: "Chattanooga (Hamilton, one for one)", point: "35.04560,-85.30970",
      want: [/District 4\b/, /Hamilton County board of education/,
        /The Private Acts of 2022, Chapter 50, say Hamilton County's school board districts are the county commission's districts\./,
        /within 20 metres/, /may not vote for this board/],
      reject: [/within 4 metres/] },
    { name: "Murfreesboro (Rutherford, three commission districts)", point: "35.84560,-86.39030",
      want: [/District 5\b/, /Rutherford County board of education/,
        /this one is the commission's Districts 17, 18 and 21\./],
      reject: [/within 4 metres/] },
    { name: "Greeneville (Greene, not drawn)", point: "36.16320,-82.83100",
      want: [/not in one of the school board districts this map draws/,
        /Rhea, Rutherford, Sequatchie, Smith, Tipton, Warren, Wayne, Weakley and Williamson/],
      reject: [/Greene County board of education/] },
  ]) {
    const context = await browser.newContext({ serviceWorkers: "block" });
    const page = await booted(context, `${BASE}#point=${c.point}&layers=school-board-district`);
    const info = await cardText(page, "school-board-district");
    const text = info.text || "";
    const missing = c.want.filter((re) => !re.test(text));
    const present = c.reject.filter((re) => re.test(text));
    check(`school-board-district card at ${c.name} says where its lines come from`,
      !info.error && missing.length === 0 && present.length === 0,
      `missing=${missing} unwanted=${present} text=${text.slice(0, 300)}`);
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
