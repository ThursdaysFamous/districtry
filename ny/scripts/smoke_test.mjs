// Headless boot + behaviour smoke test, run in CI on every pull request
// (.github/workflows/smoke-test.yml). Serves the real index.html and drives it
// in Chromium via Playwright.
//
// THREAD 1 scope (METRO_EXPANSION_PLAYBOOK §8/§10): five layers are registered —
// Neighborhood, ZIP, Borough, Judicial District, Municipal Court. The three
// offline anchors (borough / judicial-district / municipal-court) ship as
// same-origin data/app/*.json, so this test classifies a known point against
// them without depending on any third-party API being up in CI. It also
// exercises the NYC water-click honesty rule (a mid-river click resolves to no
// borough) and per-layer failure isolation. EXPECT_LAYERS climbs to 24 by
// Thread 6; the neighborhood/ZIP layers are live-Socrata and are deliberately
// NOT asserted as ground truth (flaky/throttled in CI).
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
// ("L is not defined"). The repo-root scripts/vendor_leaflet.sh populates this dir via curl,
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

// Disk reads are anchored to THIS SCRIPT, never to the process CWD. While each
// instance was its own repo, "data/app/…" was correct because you ran the smoke
// test from that repo's root. They are folders under one root now, and a bare
// relative read silently resolves against whatever directory you happen to be
// in — which is how the SF run died on `ENOENT: data/app/coverage-gaps.json`
// while the app itself booted fine. Anchoring costs one line and cannot drift.
const INSTANCE_DIR = dirname(dirname(fileURLToPath(import.meta.url)));

const BASE = process.env.BASE_URL || "http://localhost:8000/";
// ==== GENERATED:BEGIN smoke-config ====
const POINT = "42.65203,-73.75731"; // Downtown Albany — measured inside the City of Albany, Albany County
const OFFLINE = ["judicial-district", "county", "nys-school-district", "municipality"];
const EXPECT_DISTRICT = { "judicial-district": "3", "county": "Albany", "nys-school-district": "ALBANY", "municipality": "Albany" };
const NEGATIVE_POINT = "41.76370,-72.68510"; // Downtown Hartford, Connecticut — outside New York State and 66 km from the nearest geometry this instance ships. NOT a water point: the county, school-district, cities-towns, villages and three legislative files are all water-inclusive off Long Island and in Lake Ontario, so a mid-Sound or mid-lake click is positive, not negative. Connecticut's app has covered this point since batch 3 of the state-level launch went live (2026-11-12), and the point stays: every check that uses it boots or selects it in this app and none clicks it, and a selection the app makes itself never leaves.
const APP_NAME = "districtry New York";
const EXPECT_LAYERS = 40; // Threads 1–4: full roster (+ council, community-district, congress, state senate/assembly, election-district, borough-president, district-attorney) + 3 amenity nearest-point layers (post-office, library, early-voting)
// ==== GENERATED:END smoke-config ====
const POINT2 = "40.69354,-73.98963"; // Brooklyn Borough Hall (Brooklyn) — the re-classify hop stays fork test code
// THE CITY GROUND TRUTH SURVIVES THE GO-LIVE AS FORK TEST CODE. The worksheet's
// anchor_point moved upstate to Albany, because every statewide layer has to be
// ground-truthed somewhere the city-only layers are coverage-hidden, and the
// generator emits ONE anchor_point evaluated against every anchors[] row. That
// retires borough, municipal-court and the Manhattan/1 -> Brooklyn/2 hop from
// the GENERATED block — it does not retire the checks, which keep their own
// literals here exactly as POINT2 already did.
const NYC_POINT = "40.71274,-74.00602"; // New York City Hall (Manhattan)
// The water-click honesty rule is about a point INSIDE the map's reach that is
// in no district, so it keeps the Hudson literal. NEGATIVE_POINT is now
// Hartford, Connecticut — 66 km outside the state, which proves something else
// and is asserted separately below.
// MOVED 2026-11-11, AT NEW JERSEY'S GO-LIVE, from 40.72000,-74.04000, which is
// in New Jersey's waters: once New Jersey's app answered there, a reader's
// click at the old point was handed to it, so it was no longer "a point a
// reader can actually click on this map" (a permalink still selected it here,
// so the check below would have passed for the wrong reason). This one is in
// the Hudson on the New York side of the state line, measured that day inside
// ny-state-outline.json and fleet-outlines.json's New York entry, about 230 m
// outside New Jersey's and about 250 m off Manhattan's shore in
// borough-boundaries.json.
const HUDSON_POINT = "40.72000,-74.01930"; // Hudson River, New York waters
const BOOT_TIMEOUT = 45000; // Leaflet CDN + first paint on a cold CI runner
const QUERY_TIMEOUT = 25000;

const failures = [];
function check(name, ok, detail) {
  console.log(`  ${ok ? "PASS" : "FAIL"}  ${name}${detail ? "  — " + detail : ""}`);
  if (!ok) failures.push(name);
}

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
  await page.waitForFunction(() => !!window.NycExplorer, null, { timeout: BOOT_TIMEOUT });
  return page;
}

// Wait for a layer card to finish loading, then return its normalized text.
async function cardText(page, id) {
  await page
    .waitForFunction(
      (cid) => {
        const el = document.getElementById("card-" + cid);
        return el && !el.querySelector(".loading-row") &&
          (el.querySelector(".result-fields") || el.querySelector(".card-flush") ||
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
    // redesigned cards (engine-v1.0.10) carry the district identifier in the
    // header pill, outside the card body — read the card the way a user does
    const block = el.closest(".layer-block");
    const pill = block && block.querySelector(".card-id-pill:not([hidden])");
    const text = (pill ? pill.textContent + " " : "") + el.innerText;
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
    check("app boots (window.NycExplorer exported)", true);
    const n = await page.evaluate(
      () => document.querySelectorAll('input[type=checkbox][id^="toggle-"]').length
    );
    check(`${EXPECT_LAYERS} layers registered`, n === EXPECT_LAYERS, `found ${n}`);

    // THE APOSTROPHE RULE, asserted with no network call, because it is a pure
    // string function whose two halves pull in opposite directions and a later
    // edit can re-break one while the other still looks right. Measured across
    // the fleet's shipped data 2026-09-18: a single letter before an apostrophe
    // takes the capital (O'Brien, D'Arc, L'Anse), two or more do not (John's,
    // Children's), a digit before it is a possessive (D2's), and a leading
    // apostrophe opens a quote ('Tis). ST. JOHN'S CHURCH rendered
    // "St. John'S Church" until this was fixed.
    const tc = await page.evaluate(() => {
      const f = window.NycExplorer.toTitleCase;
      return [["ST. JOHN'S CHURCH", "St. John's Church"], ["O'BRIEN", "O'Brien"],
              ["LAND O'LAKES", "Land O'Lakes"], ["D'ANGELO", "D'Angelo"],
              ["VETERANS' HALL", "Veterans' Hall"], ["MCDONALD'S", "Mcdonald's"],
              ["D2'S BLOCK", "D2's Block"], ["'TIS", "'Tis"],
              ["J. LEO O'BRIEN SENIOR FACILITY", "J. Leo O'Brien Senior Facility"]]
        .map(([input, want]) => ({ input, want, got: f(input) }))
        .filter((r) => r.got !== r.want);
    });
    check("toTitleCase keeps O'Brien's capital and leaves John's alone",
      tc.length === 0,
      tc.length ? tc.map((r) => `${r.input} -> ${r.got} (want ${r.want})`).join("; ") : "9/9 cases");

    // THE OFFICE PIN TAKES ONLY AN ANSWER THAT IS THE ADDRESS, asserted with no
    // network call. The city's address search answers an office outside the city
    // with an address inside it, so until 2026-10-20 Senate 49's Watertown office
    // was pinned on Washington Avenue in Brooklyn. These are answers it gave that
    // day, as the app receives them: the address after cleanPoiAddress, and the
    // first answer's postalcode and housenumber.
    const fits = await page.evaluate(() => {
      const f = window.NycExplorer.poiAnswerFits;
      return [
        // outside the city, answered inside it: no pin
        ["317 Washington St., Watertown, NY 13601", { postalcode: "11205", housenumber: "317" }, false],
        ["700 White Plains Road, Scarsdale, NY 10583", { postalcode: "10473", housenumber: "700" }, false],
        // inside the city, answered on another street in another borough: no pin
        ["107 and 109 Avenue B, New York, NY 10009", { postalcode: "11411", housenumber: "109-107" }, false],
        // its own ZIP code: the pin stays
        ["250 Broadway, New York, NY 10007", { postalcode: "10007", housenumber: "250" }, true],
        // a building with a ZIP code of its own, answered with its street's: the pin stays
        ["Queens Borough Hall, 120-55 Queens Blvd, Kew Gardens, NY 11424", { postalcode: "11415", housenumber: "120-55" }, true],
        // no ZIP code in the address: taken as before
        ["254 East 4th Street", { postalcode: "10009", housenumber: "254" }, true],
      ].map(([address, props, want]) => ({ address, want, got: f(address, props) }))
        .filter((r) => r.got !== r.want);
    });
    check("an office pin is placed only where the answer is the office's own address",
      fits.length === 0,
      fits.length ? fits.map((r) => `${r.address} -> ${r.got} (want ${r.want})`).join("; ") : "6/6 cases");

    // AN OFFICE THE CITY'S SEARCH CANNOT PLACE IS ASKED ABOUT AT THE CENSUS
    // BUREAU, through districtry's lookup, and only then (poiGeocodeRequest,
    // from 2026-10-20). Both services are stubbed, so this holds the order of
    // the two lookups and which answer each case keeps, never what either
    // service says today. Watertown's two answers are the ones each gave for
    // Senate 49's office on 2026-10-20 (the city's search: Washington Avenue in
    // Brooklyn), and so are the Census Bureau's for Route 32, which names the
    // road "State Rte 32" and so is not the office's street.
    const pinAnswers = {
      "317 Washington St., Watertown, NY 13601": {
        geo: { features: [{ properties: { postalcode: "11205", housenumber: "317" }, geometry: { coordinates: [-73.965709, 40.689335] } }] },
        census: { matches: [{ address: "317 WASHINGTON ST, WATERTOWN, NY, 13601", lat: 43.971805849394, lng: -75.911299306989 }] },
        want: { lat: 43.971805849394, lng: -75.911299306989 }, censusAsked: 1 },
      "250 Broadway, New York, NY 10007": {
        geo: { features: [{ properties: { postalcode: "10007", housenumber: "250" }, geometry: { coordinates: [-74.007842, 40.712988] } }] },
        want: { lat: 40.712988, lng: -74.007842 }, censusAsked: 0 },
      "615 Route 32, Highland Mills, NY 10930": {
        geo: { features: [] },
        census: { matches: [{ address: "615 STATE RTE 32, HIGHLAND MILLS, NY, 10930", lat: 41.352669777191, lng: -74.122172428562 }] },
        want: null, censusAsked: 1 },
      // two matches that are both the house: no pin, since one would be a guess
      "12 Elm St., Albany, NY 12207": {
        geo: { features: [] },
        census: { matches: [{ address: "12 ELM ST, ALBANY, NY, 12207", lat: 42.64, lng: -73.76 },
                            { address: "12 ELM ST, ALBANY, NY, 12207", lat: 42.65, lng: -73.75 }] },
        want: null, censusAsked: 1 },
      // the lookup fails: no pin, and nothing thrown
      "14 Elm St., Albany, NY 12207": { geo: { features: [] }, censusStatus: 502, want: null, censusAsked: 1 },
      // the city's search fails: the request rejects, so the pin queue does not
      // keep the miss, and the Census Bureau is not asked
      "16 Elm St., Albany, NY 12207": { geoStatus: 500, want: "rejected", censusAsked: 0 },
    };
    const censusAsked = [];
    const cors = { "Access-Control-Allow-Origin": "*" };
    await page.route("**/geosearch.planninglabs.nyc/**", (route) => {
      const c = pinAnswers[new URL(route.request().url()).searchParams.get("text")];
      if (!c) return route.fulfill({ status: 404, headers: cors, body: "" });
      route.fulfill({ status: c.geoStatus || 200, headers: cors, contentType: "application/json",
        body: JSON.stringify(c.geo || {}) });
    });
    await page.route("**/lookup.districtry.com/**", (route) => {
      const a = new URL(route.request().url()).searchParams.get("a");
      censusAsked.push(a);
      const c = pinAnswers[a];
      route.fulfill({ status: (c && c.censusStatus) || 200, headers: cors, contentType: "application/json",
        body: JSON.stringify((c && c.census) || { matches: [] }) });
    });
    const pinGot = await page.evaluate(async (addresses) => {
      const out = {};
      for (const a of addresses) {
        out[a] = await window.NycExplorer.poiGeocodeRequest(a).then((m) => m, () => "rejected");
      }
      return out;
    }, Object.keys(pinAnswers));
    const pinWrong = Object.keys(pinAnswers).filter((a) => {
      const want = pinAnswers[a].want, got = pinGot[a];
      const same = want === null || want === "rejected" ? got === want
        : !!got && Math.abs(got.lat - want.lat) < 1e-9 && Math.abs(got.lng - want.lng) < 1e-9;
      return !same || censusAsked.filter((x) => x === a).length !== pinAnswers[a].censusAsked;
    });
    check("an office the city's search cannot place is asked about at the Census Bureau, and only then",
      pinWrong.length === 0,
      pinWrong.length ? pinWrong.map((a) => `${a} -> ${JSON.stringify(pinGot[a])}, Census asked ` +
        `${censusAsked.filter((x) => x === a).length}x`).join("; ") : `${Object.keys(pinAnswers).length}/${Object.keys(pinAnswers).length} cases`);
    await context.close();
  }

  // 1a. The Data gaps panel: the honest inventory of what this app cannot answer,
  //     and the source-submission path (engine block `coverage-gaps`, shipped in
  //     engine-v1.0.19). Asserted because the panel is the one surface whose whole
  //     job is to be accurate about absence — a silently empty or truncated list is
  //     worse than no panel at all. Same-origin data, so this needs no network.
  {
    const context = await browser.newContext({ serviceWorkers: "block" });
    const page = await booted(context, BASE);
    const shipped = JSON.parse(readFileSync(join(INSTANCE_DIR, "data/app/coverage-gaps.json"), "utf8"));
    const expected = Object.keys(shipped).length;
    // The COLD panel groups by kind, so its section count is the number of
    // distinct kinds in the shipped file — derived, never a constant. See the
    // note on the warm check below: that one asserted `sections.length === 1`
    // until 2026-09-18 and went red the moment the data grew a case its
    // comment had denied was possible. The cold check kept the same constant
    // and went red on 2026-09-19 for the same reason, when a `no-source` gap
    // (the Community Education Councils) joined three `data-quality` ones and
    // made it two sections. A count that is a function of the data is not an
    // invariant; what the panel owes a reader is that every gap is rendered
    // and every kind is accounted for.
    const expectedKinds = new Set(Object.values(shipped).map((g) => g.kind)).size;

    // The button lives in the masthead, not the footer (ported from the CHI
    // reference fork). Pinned here because nothing else can see it: the fence
    // system pins the block's BYTES, never its placement, so an engine bump or
    // a refactor could quietly drag it back to the footer and every existing
    // check — which clicks it by id — would still pass.
    check("gaps button sits in the masthead, not the footer",
      await page.evaluate(() => !!document.querySelector("header.masthead #gaps-btn")));
    // The submission link is built from REPO_ISSUES, which is METRO config — so a
    // copy-paste of Chicago's value would quietly send this fork's readers to the
    // wrong issue tracker. Assert the host, not just the template.
    const repoIssues = JSON.parse(readFileSync(join(INSTANCE_DIR, "metro-worksheet.json"), "utf8")).repo_issues;

    async function openGaps() {
      await page.evaluate(() => { const m = document.getElementById("gaps-modal"); if (m) m.hidden = true; });
      await page.click("#gaps-btn");
      await page.waitForFunction(() => {
        const b = document.getElementById("gaps-body");
        return b && !/Loading/.test(b.textContent) && b.textContent.trim().length > 0;
      }, null, { timeout: QUERY_TIMEOUT }).catch(() => {});
      return page.evaluate(() => {
        const b = document.getElementById("gaps-body");
        return {
          items: b.querySelectorAll(".gap-item").length,
          lede: (b.querySelector(".gaps-lede") || {}).textContent || "",
          sections: Array.from(b.querySelectorAll(".gaps-section-label")).map((e) => e.textContent),
          hrefs: Array.from(b.querySelectorAll(".gap-suggest")).map((a) => a.getAttribute("href")),
        };
      });
    }

    const cold = await openGaps();
    check("data gaps panel renders every recorded gap",
      cold.items === expected && cold.sections.length === expectedKinds,
      `${cold.items}/${expected} items, ${cold.sections.length}/${expectedKinds} section(s)`);
    check("every gap offers a prefilled submission to THIS fork's repo",
      cold.hrefs.length === expected &&
      cold.hrefs.every((h) => h.startsWith(repoIssues) &&
        /template=source-submission\.yml/.test(h) && /[?&]gap_id=/.test(h)),
      `${cold.hrefs.length} links -> ${repoIssues}`);

    // SELECTING A POINT MUST NOT DROP A GAP. That is the invariant, and the
    // thing a naive filter would break: the panel REGROUPS — the gaps naming
    // the clicked point's county lift into a "Where you clicked" section and
    // the rest stay grouped by kind — so the section COUNT is a function of
    // the data and never a property worth asserting.
    //
    // It was asserted anyway until 2026-09-18, as `sections.length === 1`,
    // under a comment reading "this fork ships no county outlines, so no gap
    // can be location-matched". That was false when it was written: `ny/`
    // ships five borough outlines, and all three gaps of the day named all
    // five boroughs, so every one matched City Hall and landed in a single
    // section. The check passed for a reason its own comment denied, and it
    // went red the moment a fourth gap arrived that correctly does NOT apply
    // at City Hall — the statewide election-district record, which is about
    // New York State outside the city.
    //
    // So this asserts what the panel actually owes a reader: every gap still
    // rendered, the clicked-point section present and holding the gaps that
    // name that borough, and the statewide-only gap NOT filed under where
    // they clicked.
    //
    // The clicked-section COUNT is a fixture of the gap records, not a
    // property of the panel, and it moved 3 -> 4 on 2026-09-26 when
    // `nyc-county-clerk-names` shipped naming Manhattan, Queens and Staten
    // Island — the three boroughs whose card names no County Clerk. City Hall
    // is in Manhattan, so it correctly matched.
    //
    // IT MOVED BACK TO 3 ON 2026-09-29, when those three cards started naming
    // a clerk from the city's own Green Book and that record was retired. Its
    // successor `nyc-bronx-county-clerk` names the Bronx alone — what is left
    // there is two publishers disagreeing about a named person, not an absence
    // — so City Hall correctly stops matching it. Update the number when a
    // record's `counties` changes; never widen the regex to stop it mattering,
    // which is the only way this check could go quiet.
    // NYC_POINT, not POINT: all three location-keyed gap records name the five
    // boroughs, so at the Albany anchor none is matched and the "Where you
    // clicked" section this asserts would not exist at all.
    await page.evaluate((p) => window.NycExplorer.setSelectedPoint(p[0], p[1]),
      NYC_POINT.split(",").map(Number));
    const warm = await openGaps();
    const clicked = warm.sections.filter((t) => /^Where you clicked/.test(t));
    check("selecting a point regroups the gaps without dropping one",
      warm.items === expected && clicked.length === 1 &&
      warm.sections.length > 1 && /Where you clicked3$/.test(clicked[0]),
      `${warm.items}/${expected} items, sections=${JSON.stringify(warm.sections)}`);

    // THE THREE BANDS OF THE WASH, IN THE PANEL'S OWN WORDS — and this instance
    // is the one where getting it wrong was worst. The lede answered two ways
    // until 2026-09-26: inside the covered area, or outside it, where it said
    // "nothing there can be answered yet". New York's covered area is the five
    // boroughs and its statewide tier answers in all 62 counties, so every
    // upstate reader — the whole state by area — was told nothing could be
    // answered where they clicked while the county, municipality, school
    // district, ZIP, congressional and both legislative cards answered it.
    //
    // Asserted in a browser because nothing static can see it: the sentence is
    // assembled at runtime from a point test against geometry the wash fetched,
    // so it appears in no generated diff and no --check. And asserted at BOTH
    // points, because the second keeps the first honest — the band sentence must
    // not appear in Connecticut, where the statewide layers genuinely do not
    // answer.
    //
    // BOTH WAIT FOR THE WASH TO PAINT. The panel's point tests read the rings
    // the wash retained, and a null from either falls through to wording that
    // claims neither, so selecting a point first asserts against the app's
    // "we cannot tell yet" state. CI caught exactly that on the first draft.
    // Any path in the scope-mask pane means the coverage rings were retained;
    // `dst-glow` is created only in the branch that also retains the region (in
    // an app that declares one, as this one does).
    async function washPainted(needRegion) {
      return page.waitForFunction((wantGlow) => {
        const pane = document.querySelector(".leaflet-pane.leaflet-scope-mask-pane");
        if (!pane || !pane.querySelector("path")) return false;
        return wantGlow ? !!pane.querySelector("path.dst-glow") : true;
      }, needRegion, { timeout: QUERY_TIMEOUT }).then(() => true, () => false);
    }
    const washReady = await washPainted(true);
    check("the wash painted its region band, so the band wording can be read",
      washReady, washReady ? "scope-mask pane carries dst-glow" :
      "no dst-glow in the scope-mask pane — the region band never painted");
    await page.evaluate((p) => window.NycExplorer.setSelectedPoint(p[0], p[1]),
      POINT.split(",").map(Number));
    const band = await openGaps();
    // The band's MEANING comes from this instance's own COVERAGE_KEY.region.label
    // rather than from a literal here, because it differs per instance —
    // Wisconsin's same band reads "District shown, supervisor not named".
    check("gaps lede names the coverage band upstate (statewide layers answer, city layers do not)",
      /inside New York, outside the area this app covers in full/.test(band.lede) &&
      band.lede.indexOf("Statewide layers only") !== -1 &&
      !/nothing there can be answered yet/.test(band.lede),
      JSON.stringify(band.lede));
    await page.evaluate((p) => window.NycExplorer.setSelectedPoint(p[0], p[1]),
      NEGATIVE_POINT.split(",").map(Number));
    const beyond = await openGaps();
    check("gaps lede claims no coverage band outside New York State",
      /nothing there can be answered yet/.test(beyond.lede) &&
      !/covers in full/.test(beyond.lede), JSON.stringify(beyond.lede));

    await context.close();
  }

  // 2. The four offline anchors classify the UPSTATE anchor point against known
  //    ground truth, fetched from data/app/*.json (no third-party API). This is
  //    the go-live's executable proof that the statewide tier answers outside
  //    New York City: judicial-district is the one city-era anchor that survived
  //    (it is 13 statewide districts now, not five boroughs), county and
  //    municipality are the statewide identity and tiling layers, and
  //    nys-school-district is the only check that the INVERSE coverage gate
  //    (outsideNycCoverage) actually un-hides a layer upstate.
  {
    const context = await browser.newContext({ serviceWorkers: "block" });
    const page = await booted(context, `${BASE}#point=${POINT}&layers=${OFFLINE.join(",")}`);

    const jud = await cardText(page, "judicial-district");
    // pill-aware since the fork's card pass: the identifier lives in the header
    // pill ("District 3"), which cardText prepends — the body no longer
    // repeats it (Handoff 3 §5b).
    check(`judicial-district classifies the anchor (District ${EXPECT_DISTRICT["judicial-district"]})`, !jud.error && new RegExp("District\\s*" + EXPECT_DISTRICT["judicial-district"] + "\\b").test(jud.text), jud.text.slice(0, 70));

    // Three of the four expectations contain the string "Albany", so each also
    // asserts a SECOND token from its own card. Cards are read by element id so
    // cross-card confusion is not possible, but a card that rendered only the
    // county name would otherwise satisfy the municipality check too.
    const county = await cardText(page, "county");
    check(`county classifies the anchor (${EXPECT_DISTRICT["county"]})`, !county.error && new RegExp(EXPECT_DISTRICT["county"]).test(county.text) && /Population/i.test(county.text), county.text.slice(0, 70));

    const sch = await cardText(page, "nys-school-district");
    check(`nys-school-district classifies the anchor (${EXPECT_DISTRICT["nys-school-district"]}) — the inverse coverage gate opens upstate`, !sch.error && new RegExp(EXPECT_DISTRICT["nys-school-district"]).test(sch.text), sch.text.slice(0, 70));

    const muniLayer = await cardText(page, "municipality");
    check(`municipality classifies the anchor (${EXPECT_DISTRICT["municipality"]})`, !muniLayer.error && new RegExp(EXPECT_DISTRICT["municipality"]).test(muniLayer.text) && /city/i.test(muniLayer.text), muniLayer.text.slice(0, 70));
    await context.close();
  }

  // 2a. BOTH SCHOOL-DISTRICT TIERS ANSWER AT ONE POINT, which is the check the
  //     original defect would have failed. New York's three central high school
  //     districts shipped inside the statewide school-district file until
  //     2026-09-26 and NO POINT RESOLVED TO ANY OF THEM: findFeatureContaining
  //     takes the FIRST containing feature in file order and they sat at indices
  //     649/659/660, behind their own components at 1, 3 and 32. Their outlines
  //     drew and their names hovered, so nothing on screen looked wrong.
  //
  //     Asserted at a point inside Elmont, which is inside Sewanhaka Central:
  //     the ordinary layer must name ELMONT and the upper layer must name
  //     Sewanhaka Central, at the SAME point. Either half alone would pass a
  //     tree where the split had silently collapsed back into one file — the
  //     lower card would still say ELMONT — so both are read together.
  //
  //     AND THE UPPER CARD MUST NOT PRINT A STATE EDUCATION CODE. Two of the
  //     three carry none and Valley Stream Central carries its own COMPONENT'S
  //     code, so a code row would print another district's identifier on one
  //     card in three; the layer ships no such field and this holds it to that.
  {
    const context = await browser.newContext({ serviceWorkers: "block" });
    const TIER_POINT = "40.70301,-73.70613";   // inside Elmont UFSD, inside Sewanhaka Central
    const page = await booted(context,
      `${BASE}#point=${TIER_POINT}&layers=nys-school-district,nys-central-hs-district`);

    const lower = await cardText(page, "nys-school-district");
    const upper = await cardText(page, "nys-central-hs-district");
    check("both school-district tiers answer one point (Elmont inside Sewanhaka Central)",
      !lower.error && !upper.error &&
      /ELMONT/i.test(lower.text) && /Sewanhaka Central/i.test(upper.text),
      `lower=${lower.text.slice(0, 40)} | upper=${upper.text.slice(0, 40)}`);
    check("the central high school district card prints no state education code",
      !/State education code/i.test(upper.text) && !/\b\d{12}\b/.test(upper.text),
      upper.text.slice(0, 80));
    await context.close();
  }

  // 2c. THE COUNTY TIER'S FIRST COUNTY. county-legislature is a dispatched
  //     concept with one entry today, so its two claims are that the entry
  //     ANSWERS inside Tompkins and that the layer is coverage-HIDDEN
  //     everywhere else. The second half is the one worth having: the layer's
  //     coverage is the OR of its entries' county tests, so a broken test would
  //     show a "County Legislature District" toggle to a reader in Albany or
  //     Brooklyn whose county has no legislature this app can answer for.
  //
  //     THE LEGISLATOR'S NAME IS NOT A LITERAL HERE. Pinning it would make this
  //     check go red the first time Tompkins holds an election, which is not a
  //     regression; pinning nothing would let a broken roster join pass. So the
  //     card's name is compared against the SHIPPED roster's own entry for the
  //     district the geometry answered — which proves the join and never goes
  //     stale. The district number IS a literal, because the plan is Census
  //     2020 geometry and moves only at a redistricting (ny/WATCH.md's row).
  {
    const context = await browser.newContext({ serviceWorkers: "block" });
    const ITHACA = "42.4425,-76.50046";          // the coverage ring's own INSIDE anchor
    const page = await booted(context, `${BASE}#point=${ITHACA}&layers=county-legislature`);
    const roster = JSON.parse(readFileSync(
      join(INSTANCE_DIR, "data/app/tompkins-legislature-members.json"), "utf8"));
    const leg = await cardText(page, "county-legislature");
    const expectName = roster["2"].members[0].name;
    check("county-legislature answers inside Tompkins (District 2) and names the body",
      !leg.error && /District\s*2\b/.test(leg.text) && /Tompkins County Legislature/.test(leg.text),
      leg.text.slice(0, 80));
    check("the card's legislator is the one the shipped roster names for that district",
      leg.text.includes(expectName), `${expectName} | ${leg.text.slice(0, 80)}`);
    check("the card credits the county's own GIS, which is the licence's Credits clause",
      /Tompkins County ITS GIS Division/.test(leg.text), leg.text.slice(-90));
    await context.close();
  }
  {
    // hidden where no county in the table covers the point: upstate outside
    // Tompkins, and inside the city, which has no county government at all.
    for (const [where, pt] of [["the upstate anchor, outside Tompkins", POINT],
                               ["New York City, which absorbed its counties", NYC_POINT]]) {
      const context = await browser.newContext({ serviceWorkers: "block" });
      const page = await booted(context, `${BASE}#point=${pt}&layers=county-legislature`);
      // the coverage test reads an outline file, so the block hides only once
      // that fetch answers; wait for it the way the ZIP check below does,
      // then read the state either way so a real failure still reports it
      await page.waitForFunction(() => {
        const card = document.getElementById("card-county-legislature");
        const block = card && card.closest(".layer-block");
        return !!block && block.hidden === true;
      }, null, { timeout: QUERY_TIMEOUT }).catch(() => {});
      const shown = await page.evaluate(() => {
        const card = document.getElementById("card-county-legislature");
        const block = card && card.closest(".layer-block");
        const toggle = document.querySelector('[data-layer="county-legislature"]');
        const visible = (el) => !!el && !el.hidden && el.offsetParent !== null;
        return { card: visible(block), toggle: visible(toggle) };
      });
      check(`county-legislature stays hidden at ${where}`,
        !shown.card && !shown.toggle, JSON.stringify(shown));
      await context.close();
    }
  }

  // 2d. THE SPECIAL-DISTRICT TIER'S FIRST COUNTY. fire-district and
  //     library-district are two dispatched concepts with one entry each, and
  //     they make the same two claims the county tier does: each ANSWERS inside
  //     Sullivan and each is coverage-HIDDEN everywhere else. The hidden half is
  //     again the one worth having, because a broken county test would show a
  //     "Fire District" toggle to a reader in Albany whose fire district this app
  //     cannot answer for at all.
  //
  //     THE DISTRICT NAMES ARE COMPARED AGAINST THE SHIPPED FILES rather than
  //     pinned as literals, for the Tompkins reason one step further on: a town
  //     can alter or dissolve a fire district at any time on petition, so a
  //     pinned name would go red on a real change that is not a regression,
  //     while pinning nothing would let a broken card pass. The POINT is a
  //     literal, because it is in the middle of Monticello.
  //
  //     IT ALSO ASSERTS WHO THE CARD NAMES, which is a claim about honesty
  //     rather than about plumbing. Nothing published names a Sullivan fire
  //     commissioner, so that card has to say so; a fire card that started
  //     naming people would mean a roster had been joined from somewhere, which
  //     is exactly the change a person should read first. The library card
  //     names the board the State Education Department sent (records request
  //     FL-CE-26/2223), compared against the shipped trustee file.
  {
    const MONTICELLO = "41.6553,-74.6896";       // the middle of Monticello, Sullivan County
    for (const [layer, file, label] of [
      ["fire-district", "data/app/sullivan-fire-districts.json", "fire"],
      ["library-district", "data/app/sullivan-library-districts.json", "library"]]) {
      const context = await browser.newContext({ serviceWorkers: "block" });
      const page = await booted(context, `${BASE}#point=${MONTICELLO}&layers=${layer}`);
      const card = await cardText(page, layer);
      const shipped = JSON.parse(readFileSync(join(INSTANCE_DIR, file), "utf8"));
      const named = shipped.features
        .map((f) => f.properties.name)
        .filter((name) => card.text.includes(name));
      check(`${layer} answers inside Sullivan County and names a district the shipped file carries`,
        !card.error && named.length === 1, `${named.join(", ") || "none"} | ${card.text.slice(0, 70)}`);
      if (label === "fire") {
        check(`the ${label}-district card names nobody, because nothing published names them`,
          /names none rather than guessing/.test(card.text), card.text.slice(-80));
      } else {
        const trustees = JSON.parse(readFileSync(join(INSTANCE_DIR, "data/app/ny-library-trustees.json"), "utf8"));
        const code = trustees.sullivan[named[0]];
        const board = (trustees.libraries[code] || {}).board || [];
        const shown = board.filter((p) => card.text.includes(p.name)).length;
        check(`the ${label}-district card names the State's list of its trustees, every one`,
          board.length > 0 && shown === board.length && /reported them to the New York State Library for 2025/.test(card.text),
          `${shown} of ${board.length} | ${card.text.slice(0, 90)}`);
      }
      check(`the ${label}-district card credits the county's own GIS`,
        /Sullivan County Real Property Services/.test(card.text), card.text.slice(-70));
      await context.close();
    }
  }
  {
    // THE SCHOOL-DISTRICT LIBRARIES. The upstate anchor is in the Albany City
    // School District, whose public library's trustees the district's voters
    // elect, so the library-district layer answers there with that board —
    // compared against the shipped file, never a pinned name.
    const context = await browser.newContext({ serviceWorkers: "block" });
    const page = await booted(context, `${BASE}#point=${POINT}&layers=library-district`);
    const card = await cardText(page, "library-district");
    const trustees = JSON.parse(readFileSync(join(INSTANCE_DIR, "data/app/ny-library-trustees.json"), "utf8"));
    const record = Object.values(trustees.libraries).find((r) => r.schoolDistrict && card.text.includes(r.name));
    const shown = record ? record.board.filter((p) => card.text.includes(p.name)).length : 0;
    check("library-district answers at the upstate anchor with its school-district library's board",
      !card.error && !!record && shown === record.board.length && /Elected by the voters of the school district/.test(card.text),
      `${record ? record.name : "no library"} ${shown} of ${record ? record.board.length : 0} | ${card.text.slice(0, 90)}`);
    await context.close();
  }
  {
    // hidden where no entry covers the point: fire-district at the upstate
    // anchor, which is in Albany County, and both inside the city.
    for (const layer of ["fire-district", "library-district"]) {
      for (const [where, pt] of [["the upstate anchor, outside Sullivan", POINT],
                                 ["New York City", NYC_POINT]]) {
        if (layer === "library-district" && pt === POINT) continue;   // answers there (above)
        const context = await browser.newContext({ serviceWorkers: "block" });
        const page = await booted(context, `${BASE}#point=${pt}&layers=${layer}`);
        // wait for the coverage test's outline fetch to answer before reading,
        // as above: measured on PR #1513, a busy runner read the library
        // card before it hid, {"card":true,"toggle":false}
        await page.waitForFunction((id) => {
          const card = document.getElementById("card-" + id);
          const block = card && card.closest(".layer-block");
          return !!block && block.hidden === true;
        }, layer, { timeout: QUERY_TIMEOUT }).catch(() => {});
        const shown = await page.evaluate((id) => {
          const card = document.getElementById("card-" + id);
          const block = card && card.closest(".layer-block");
          const toggle = document.querySelector('[data-layer="' + id + '"]');
          const visible = (el) => !!el && !el.hidden && el.offsetParent !== null;
          return { card: visible(block), toggle: visible(toggle) };
        }, layer);
        check(`${layer} stays hidden at ${where}`,
          !shown.card && !shown.toggle, JSON.stringify(shown));
        await context.close();
      }
    }
  }

  // 2b. THE CITY GROUND TRUTH, kept as fork test code at its own literal. These
  //     three layers are coverage-hidden at the upstate anchor, so they can only
  //     be asserted here — and they must still be asserted, because the go-live
  //     widens the app's reach and must not quietly cost the city its cards.
  {
    const context = await browser.newContext({ serviceWorkers: "block" });
    const page = await booted(context, `${BASE}#point=${NYC_POINT}&layers=borough,judicial-district,municipal-court`);

    const boro = await cardText(page, "borough");
    check("borough classifies City Hall (Manhattan)", !boro.error && /Manhattan/.test(boro.text) && /New York/.test(boro.text), boro.text.slice(0, 70));

    const judCity = await cardText(page, "judicial-district");
    check("judicial-district classifies City Hall (District 1)", !judCity.error && /District\s*1\b/.test(judCity.text), judCity.text.slice(0, 70));

    const muni = await cardText(page, "municipal-court");
    check("municipal-court classifies City Hall (Manhattan District 1)", !muni.error && /Manhattan Municipal Court District 1\b/.test(muni.text), muni.text.slice(0, 80));

    // Moving the selection re-classifies (P7 incremental-restyle fast path):
    // City Hall -> Brooklyn Borough Hall flips borough Manhattan->Brooklyn and
    // judicial district 1->2, and the matched-region highlight must move with it.
    const moved = await page.evaluate(async (p2) => {
      const [lat, lng] = p2.split(",").map(Number);
      window.NycExplorer.setSelectedPoint(lat, lng);
      const boroEl = document.getElementById("card-borough");
      const judEl = document.getElementById("card-judicial-district");
      // the district identifier lives in the header pill since the card
      // pass (Handoff 3 §5b) — read the whole block (header + body)
      const judBlock = judEl ? judEl.closest(".layer-block") : null;
      for (let i = 0; i < 100; i++) {
        if (boroEl && /Brooklyn/.test(boroEl.innerText) && judBlock && /District\s*2\b/.test(judBlock.innerText)) break;
        await new Promise((r) => setTimeout(r, 100));
      }
      return {
        boro: boroEl ? boroEl.innerText.replace(/\s+/g, " ").trim() : "(none)",
        jud: judBlock ? judBlock.innerText.replace(/\s+/g, " ").trim() : "(none)",
        // lit, read from the app: both layers are drawn from vector tiles
        // since phase 5, on a GL canvas with no SVG path to count
        highlights: ["borough", "judicial-district"].filter((id) => {
          const st = window.NycExplorer.layerLoadState(id);
          return st && st.highlight;
        }).length,
      };
    }, POINT2);
    check(
      "point move re-classifies (Manhattan/1 -> Brooklyn/2) and re-highlights",
      /Brooklyn/.test(moved.boro) && /District\s*2\b/.test(moved.jud) && moved.highlights >= 1,
      `boro=${moved.boro.slice(0, 30)} | jud=${moved.jud.slice(0, 60)} | highlights=${moved.highlights}`
    );
    await context.close();
  }

  // 2c. THE SEARCH BOX REACHES THE WHOLE STATE, which is the half of go-live a
  //     reader touches. Both providers are STUBBED: this asserts our own
  //     fall-through logic, and it also means the test makes no request to
  //     either third party — photon.komoot.io publishes `User-agent: * /
  //     Disallow: /`, which binds this project's own clients.
  //
  //     The order is the assertion. GeoSearch is authoritative inside the city
  //     and must answer alone there; Photon is bounded to METRO_BBOX and only
  //     runs when the city search finds nothing. Before go-live there was no
  //     second call at all, so an upstate address returned "nothing matched"
  //     while the map beneath it classified that point on fifteen layers.
  {
    const EMPTY = { features: [] };
    const ALBANY = { features: [{ geometry: { type: "Point", coordinates: [-73.75731, 42.65203] },
                                  properties: { housenumber: "24", street: "Eagle St", city: "Albany", state: "New York" } }] };
    const CITY = { features: [{ geometry: { type: "Point", coordinates: [-74.00602, 40.71274] },
                                properties: { name: "City Hall", housenumber: "1", street: "Centre St", borough: "Manhattan", locality: "New York" } }] };

    async function search(geoBody, photonBody) {
      const context = await browser.newContext({ serviceWorkers: "block" });
      const calls = [];
      const page = await booted(context, BASE, async (p) => {
        await p.route("**/geosearch.planninglabs.nyc/**", (r) => {
          calls.push("geosearch");
          r.fulfill({ status: 200, contentType: "application/json", body: JSON.stringify(geoBody) });
        });
        await p.route("**/photon.komoot.io/**", (r) => {
          calls.push("photon:" + new URL(r.request().url()).searchParams.get("bbox"));
          r.fulfill({ status: 200, contentType: "application/json", body: JSON.stringify(photonBody) });
        });
      });
      await page.fill("#geocode-input", "24 Eagle St Albany");
      await page.waitForFunction(() => document.querySelectorAll("#geocode-results li").length > 0,
        null, { timeout: QUERY_TIMEOUT }).catch(() => {});
      const rows = await page.evaluate(() =>
        [...document.querySelectorAll("#geocode-results li")].map((li) => li.innerText.replace(/\s+/g, " ").trim()));
      await context.close();
      return { calls, rows };
    }

    const upstate = await search(EMPTY, ALBANY);
    check("an upstate address falls through to the state-bounded provider",
      upstate.calls[0] === "geosearch" &&
      upstate.calls.some((c) => c.startsWith("photon:")) &&
      upstate.rows.some((r) => /Albany/.test(r)),
      `${upstate.calls.join(" -> ")} | ${upstate.rows[0] || "(no rows)"}`);

    // The bbox is what keeps a result inside the ground this app answers for.
    check("the state-bounded provider is bounded to METRO_BBOX",
      upstate.calls.some((c) => c === "photon:-79.82,40.43,-71.62,45.07"),
      upstate.calls.filter((c) => c.startsWith("photon:")).join(",") || "(no photon call)");

    const city = await search(CITY, ALBANY);
    check("a city address is answered by the city provider alone",
      city.calls.length === 1 && city.calls[0] === "geosearch" &&
      city.rows.some((r) => /Centre St/.test(r)),
      `${city.calls.join(" -> ")} | ${city.rows[0] || "(no rows)"}`);
    await Promise.resolve();
  }

  // ---- Election results: the card, the race menu and the legend, held to
  // the shipped files rather than to any count, because the numbers can move
  // until the Board of Elections certifies them. At City Hall the card names
  // the election district and its Assembly District, says unofficial while
  // the file is not certified, and offers exactly the races on this district's
  // ballot; the legend names the picked race and keys the five lead bands; an
  // Assembly race picked at City Hall becomes Brooklyn Borough Hall's own
  // Assembly race when the point moves there.
  {
    const idx = JSON.parse(readFileSync(join(INSTANCE_DIR, "data/app/election-results.json"), "utf8"));
    const ballotOf = (key) => {
      const part = JSON.parse(readFileSync(join(INSTANCE_DIR, "data/app/election-results",
        idx.parts[idx.precincts.indexOf(key)] + ".json"), "utf8"));
      return part.precincts[key].contests.map((r) => String(r[0]));
    };
    const onBallot = ballotOf("66072"); // AD 66 ED 72, City Hall's election district
    const firstOnBallot = idx.contests.find((c) => onBallot.includes(String(c.id)));
    const context = await browser.newContext({ serviceWorkers: "block" });
    const page = await booted(context, `${BASE}#point=${NYC_POINT}&layers=election-results`);
    await page.waitForFunction(() => {
      const c = document.getElementById("card-election-results");
      return c && c.querySelector(".election-table");
    }, null, { timeout: QUERY_TIMEOUT }).catch(() => {});
    const got = await page.evaluate(() => {
      const c = document.getElementById("card-election-results");
      const block = c && c.closest(".layer-block");
      const pill = block && block.querySelector(".card-id-pill");
      const sel = c && c.querySelector("select.election-select");
      const legend = document.querySelector(".election-legend");
      return {
        notice: ((c && c.querySelector(".election-notice")) || {}).textContent || "",
        pill: pill ? pill.textContent.trim() : "",
        options: sel ? Array.from(sel.options).map((o) => o.value) : [],
        legendShown: !!legend && !legend.hidden,
        legendRace: legend ? ((legend.querySelector(".election-legend-race") || {}).textContent || "") : "",
        legendSteps: legend ? legend.querySelectorAll(".election-legend-scale .election-legend-step").length : 0,
        rows: c ? c.querySelectorAll(".election-table tbody tr").length : 0,
        text: c ? c.textContent : "",
      };
    });
    const noticeOk = idx.certified ? got.notice.indexOf("certified") !== -1
      : got.notice.indexOf("Unofficial results") !== -1 &&
        got.notice.indexOf("Board of Elections in the City of New York") !== -1;
    const menuOk = got.options.length === onBallot.length && got.options.every((v) => onBallot.includes(v));
    check("the Election Results card says unofficial and lists exactly this election district's races",
          noticeOk && menuOk && got.pill === "Election District 72, Assembly District 66" &&
          got.rows === firstOnBallot.choices.length && got.text.indexOf("Across New York City's precincts") !== -1 &&
          got.text.indexOf("counted outside any precinct") === -1,
          `notice=${JSON.stringify(got.notice.slice(0, 60))} options=${got.options.length}/${onBallot.length} ` +
          `pill=${JSON.stringify(got.pill)} rows=${got.rows}`);
    check("the Election Results legend names the picked race and keys the five lead bands",
          got.legendShown && got.legendRace === firstOnBallot.name && got.legendSteps === 5,
          `shown=${got.legendShown} race=${JSON.stringify(got.legendRace)} steps=${got.legendSteps}`);
    const assemblyHere = idx.contests.find((c) => c.group === "state-assembly" && onBallot.includes(String(c.id)));
    await page.selectOption("#card-election-results select.election-select", String(assemblyHere.id));
    await page.waitForTimeout(300);
    const [blat, blng] = POINT2.split(",").map(Number); // Brooklyn Borough Hall
    await page.evaluate(([la, ln]) => window.NycExplorer.setSelectedPoint(la, ln), [blat, blng]);
    await page.waitForFunction((was) => {
      const pill = document.querySelector("#card-election-results")?.closest(".layer-block")?.querySelector(".card-id-pill");
      return pill && pill.textContent.trim() !== was && document.querySelector("#card-election-results .election-table");
    }, got.pill, { timeout: QUERY_TIMEOUT }).catch(() => {});
    const moved = await page.evaluate(() => ({
      pill: (document.querySelector("#card-election-results")?.closest(".layer-block")?.querySelector(".card-id-pill") || {}).textContent || "",
      value: (document.querySelector("#card-election-results select.election-select") || {}).value || "",
      race: (document.querySelector(".election-legend .election-legend-race") || {}).textContent || "",
    }));
    const assemblyThere = idx.contests.find((c) => c.group === "state-assembly" && c.id !== assemblyHere.id &&
      moved.value === String(c.id));
    check("an Assembly race picked at City Hall becomes Brooklyn Borough Hall's own Assembly race",
          !!assemblyThere && moved.race === assemblyThere.name && moved.pill === "Election District 10, Assembly District 52",
          `from=${assemblyHere.name} pill=${JSON.stringify(moved.pill)} picked=${moved.value} race=${JSON.stringify(moved.race)}`);
    await context.close();
  }

  // 3. The NYC water-click honesty rule, made executable: a point inside the
  //    map's reach but in no borough must show the honest no-result state,
  //    never snap to nearest. It keeps the HUDSON literal rather than following
  //    NEGATIVE_POINT, which at go-live moved 66 km outside the state — that is
  //    a different claim and is asserted separately below. The rule is about a
  //    point a reader can actually click on this map.
  {
    const context = await browser.newContext({ serviceWorkers: "block" });
    const page = await booted(context, `${BASE}#point=${HUDSON_POINT}&layers=borough`);
    const boro = await cardText(page, "borough");
    check("mid-river click resolves to no borough (honest empty state)", !boro.error && boro.empty, boro.text.slice(0, 70));
    await context.close();
  }

  // 3b. THE STATEWIDE NEGATIVE. The worksheet's negative point is outside New
  //     York State, and the layer it is asserted against is `county` rather than
  //     `borough`: the claim worth making after go-live is that the 62-county
  //     statewide fabric answers NOTHING outside the state, which a five-borough
  //     file could never have shown. validate_index's own negative-point check
  //     asserts the same point misses every shipped geometry file, not just this
  //     one.
  {
    const context = await browser.newContext({ serviceWorkers: "block" });
    const page = await booted(context, `${BASE}#point=${NEGATIVE_POINT}&layers=county`);
    const county = await cardText(page, "county");
    check("a point outside New York State resolves to no county (honest empty state)", !county.error && county.empty, county.text.slice(0, 70));
    await context.close();
  }

  // 3c. THE STATEWIDE ZIP LAYER HIDES OUTSIDE NEW YORK STATE, AND IS VISIBLE
  //     INSIDE IT. Both halves, because a hide test alone passes for a layer
  //     that is hidden everywhere. A ZCTA carries no state field, so this
  //     layer's envelope fetch and its point-first hook both answer for
  //     neighbouring states — measured in index.html's own loader comment,
  //     2,007 of the 3,833 the envelope returns are out of state — and its
  //     coverage test used to say only "not in the five boroughs", so a click
  //     in Hartford got Hartford's ZIP code from a New York app. The test now
  //     reads the shipped state outline and the borough fabric, both
  //     same-origin and already cached for other cards, so the census host is
  //     refused here and the verdict is the same either way.
  {
    const context = await browser.newContext({ serviceWorkers: "block" });
    const hiddenPage = await booted(context, `${BASE}#point=${NEGATIVE_POINT}&layers=nys-zip-code`, async (p) => {
      await p.route("**tigerweb.geo.census.gov/**", (r) => r.abort());
    });
    const hidden = await hiddenPage
      .waitForFunction(() => {
        const box = document.getElementById("toggle-nys-zip-code");
        const block = box && box.closest(".layer-block");
        return !!block && block.hidden === true;
      }, null, { timeout: QUERY_TIMEOUT })
      .then(() => true, () => false);
    // The invariant directly, not just its hash reflection: hiding must never
    // mutate state.layersOn, which is what keeps a layers= permalink intact and
    // makes the layer reappear when the point comes back into the state.
    const stillOn = await hiddenPage.evaluate(
      () => window.NycExplorer.state.layersOn["nys-zip-code"] === true);
    check("nys-zip-code hides outside New York State (permalink intact)",
      hidden && stillOn, `hidden=${hidden} layersOn=${stillOn}`);
    await context.close();
  }
  {
    const context = await browser.newContext({ serviceWorkers: "block" });
    const page = await booted(context, `${BASE}#point=${POINT}&layers=nys-zip-code`, async (p) => {
      await p.route("**tigerweb.geo.census.gov/**", (r) => r.abort());
    });
    const visible = await page
      .waitForFunction(() => {
        const box = document.getElementById("toggle-nys-zip-code");
        const block = box && box.closest(".layer-block");
        return !!block && block.hidden === false;
      }, null, { timeout: QUERY_TIMEOUT })
      .then(() => true, () => false);
    check("nys-zip-code is in coverage at the Albany anchor (not hidden)", visible, `visible=${visible}`);
    await context.close();
  }

  // 4. A failing data source degrades to that layer's error card + Retry, in
  //    isolation — the app's per-layer failure-isolation rule. Fail the borough
  //    anchor fetch; judicial-district (a different anchor file) still classifies.
  {
    const context = await browser.newContext({ serviceWorkers: "block" });
    const page = await booted(
      context,
      `${BASE}#point=${NYC_POINT}&layers=borough,judicial-district`,
      // the file AND the tile archive it is drawn from since phase 5: a card
      // whose tile read fails falls back to the file, so both must be down
      async (p) => {
        await p.route("**/data/app/borough-boundaries.json", (r) => r.fulfill({ status: 503, body: "down" }));
        await p.route("**/data/app/tiles/borough.pmtiles", (r) => r.fulfill({ status: 503, body: "down" }));
      }
    );
    await page
      .waitForFunction(
        () => {
          // both settled: the failing card errored AND the surviving one is
          // no longer loading — with tiles the error can come first
          const el = document.getElementById("card-borough");
          const other = document.getElementById("card-judicial-district");
          return el && el.classList.contains("state-error") &&
            other && !other.querySelector(".loading-row");
        },
        null,
        { timeout: QUERY_TIMEOUT }
      )
      .catch(() => {});
    const res = await page.evaluate(() => {
      const b = document.getElementById("card-borough");
      const j = document.getElementById("card-judicial-district");
      // pill-aware (Handoff 3 §5b): the identifier is in the block header pill
      const jBlock = j ? j.closest(".layer-block") : null;
      return {
        errored: !!b && b.classList.contains("state-error"),
        hasRetry: !!b && !!b.querySelector(".retry-btn"),
        otherOk: !!j && !j.classList.contains("state-error") && !!jBlock && /District\s*1\b/.test(jBlock.innerText),
      };
    });
    check("failed layer shows error card + Retry", res.errored && res.hasRetry);
    check("failure is isolated (other anchor still classifies)", res.otherOk);
    await context.close();
  }

  // 5. Base-map tile failure surfaces an honest, dismissible banner (R6),
  //    instead of a silently gray map. Pure engine behaviour, no layer data.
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
  // ---- Tribal Government. Allegany names the Seneca Nation's council from
  // the nation's own page; Poospatuck is the one nation New York recognizes
  // and the United States does not, so its card must say so and link the
  // state law that names it (Adam's ruling, 2026-10-10); Onondaga names
  // nobody and has to say why. Points are shapely's representative point for
  // each shipped area (2026-10-10). The President named is the one sni.org
  // shows: Tina Abrams, who followed J. Conrad Seneca (page read 2026-12-01).
  {
    const context = await browser.newContext({ serviceWorkers: "block" });
    const fieldsOf = (page) => page.$$eval("#card-tribal-government .card-field",
      (els) => els.map((e) => ({
        label: ((e.querySelector(".card-field-label") || {}).textContent || "").trim(),
        value: ((e.querySelector(".card-field-value") || {}).textContent || "").trim()
      })));
    const field = (fields, l) => (fields.find((f) => f.label === l) || {}).value || "";

    const page = await booted(
      context, `${BASE}#point=42.08548,-78.63468&layers=tribal-government`);
    const seneca = await cardText(page, "tribal-government");
    const f1 = await fieldsOf(page);
    check("Allegany names the Seneca Nation and its council from the nation's own page",
          seneca.text.indexOf("Seneca Nation of Indians") !== -1 &&
          field(f1, "Land") === "Allegany Reservation" &&
          seneca.text.indexOf("Tina Abrams") !== -1 &&
          seneca.text.indexOf("From the nation's own council page") !== -1 &&
          !field(f1, "Why no names"),
          JSON.stringify(seneca.text.slice(0, 200)));

    const page2 = await booted(
      context, `${BASE}#point=40.78917,-72.83166&layers=tribal-government`);
    const poos = await cardText(page2, "tribal-government");
    const f2 = await fieldsOf(page2);
    // the footer link sits beside the card body, not inside it
    const link = await page2.$$eval(
      "#card-tribal-government a, #card-tribal-government + .card-footer a",
      (as) => as.map((a) => a.href));
    check("Poospatuck names the nation as New York's law does and says only the state recognizes it",
          poos.text.indexOf("Poospatuck (Unkechauge) Indian Nation") !== -1 &&
          field(f2, "Recognized by").indexOf("not by the federal government") !== -1 &&
          !field(f2, "Seat of government") &&
          link.indexOf("https://legislation.nysenate.gov/pdf/laws/INDA10/") !== -1 &&
          /\d{4}-\d{2}-\d{2}/.test(field(f2, "Why no names")),
          JSON.stringify(f2).slice(0, 300) + " link " + link);

    const page3 = await booted(
      context, `${BASE}#point=42.94089,-76.15795&layers=tribal-government`);
    await cardText(page3, "tribal-government");
    const f3 = await fieldsOf(page3);
    check("Onondaga names the nation and says why no council member is named",
          field(f3, "Tribal government") === "Onondaga Nation" &&
          field(f3, "Why no names").indexOf("Clan Mother") !== -1,
          JSON.stringify(field(f3, "Why no names").slice(0, 120)));

    const page4 = await booted(
      context, `${BASE}#point=${POINT2}&layers=tribal-government`);
    const off = await cardText(page4, "tribal-government");
    check("a point off tribal land is told so in the layer's own words",
          off.text.indexOf("not on tribal land") !== -1 &&
          off.text.indexOf("11 tribal areas") !== -1,
          JSON.stringify(off.text.slice(0, 120)));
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
