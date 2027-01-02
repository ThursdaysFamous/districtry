// Behaviour gate for the root's GENERATED pages — the landing page (R4), its
// coverage map, and the fleet privacy page — run in CI by smoke-test.yml.
//
// WHY THIS IS A GATE AND NOT A SCRATCH SCRIPT. The pages themselves are
// generated and drift-checked by build_landing_page.py / build_coverage_map.py,
// which prove they match metros.json. That cannot prove they still WORK, and
// the parts that matter most are invisible to a diff: the forwarding guard, and
// (since the address-first redesign) the address box's routing.
//
// Before R2.3 the Illinois app served from this origin's root, so every share
// link and embed snippet it handed out was built from the root URL —
//
//   https://chidistricts.com/?utm_source=share&utm_medium=link#point=41.88,-87.63
//   <iframe src="https://chidistricts.com/?utm_source=embed&utm_medium=iframe#point=...">
//
// — and those live in other people's pages and bookmarks and cannot be recalled.
// The guard is what keeps them reaching the map instead of a page about
// Illinois. A regex typo or a changed FORWARD_TO would break every one of them
// silently, on a page that still looks perfect and still passes its drift
// check. So the forward is asserted here, in a real browser, both ways: an app
// link forwards with its query AND hash intact, and a plain visit does not.
//
//   node scripts/landing_test.mjs          # BASE_URL defaults to :8131
import { chromium, devices } from "playwright";
import { readFileSync, existsSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
import { stubBasemap } from "./basemap_stub.mjs";

const BASE = process.env.BASE_URL || "http://localhost:8131";
const HERE = dirname(fileURLToPath(import.meta.url));
// The expected tags come from metros.json rather than a literal. They were
// hardcoded as (il|nyc|sf) and went stale the moment R5 renamed the folders
// to ny/ and ca/ — the test failed on a correct change, which is the failure
// mode a gate must not have. metros.json is the same source the page is
// generated from, so the two can only disagree if the generator is wrong.
const FLEET = JSON.parse(readFileSync(
  join(HERE, "..", "metros.json"), "utf8")).metros;
const TAGS = FLEET.map((m) => m.tag).filter(Boolean);
// The host the site is served at, which the manifest's share target names.
const SITE_HOST = readFileSync(join(HERE, "..", "CNAME"), "utf8").trim();
const failures = [];
function check(name, ok, detail) {
  console.log(`  ${ok ? "PASS" : "FAIL"}  ${name}${detail ? "  — " + detail : ""}`);
  if (!ok) failures.push(name);
}

// The coverage map loads Leaflet from cdnjs, which the sandboxed dev
// environment cannot reach (see CLAUDE.md — Chromium does not use the agent
// proxy). scripts/vendor_leaflet.sh mirrors it via curl, which can; serve that
// copy same-origin when it is present, exactly as each instance's own
// smoke_test.mjs does. CI runs that script too; where the dir is absent the
// real CDN answers, this route never installs and nothing about the test changes.
const LEAFLET_VENDOR = join(HERE, "vendor", "leaflet");
async function serveVendoredLeaflet(page) {
  if (!existsSync(LEAFLET_VENDOR)) return false;
  await page.route("**/cdnjs.cloudflare.com/ajax/libs/leaflet/**", (route) => {
    const name = new URL(route.request().url()).pathname.split("/").pop();
    const path = join(LEAFLET_VENDOR, name);
    if (!existsSync(path)) return route.abort();
    route.fulfill({
      status: 200,
      contentType: name.endsWith(".css") ? "text/css" : "application/javascript",
      body: readFileSync(path),
    });
  });
  return true;
}

// One Photon response, shaped like the real thing. The address box is asserted
// against a STUB rather than the live geocoder for the same reason /il/ is
// stubbed below: a gate that needs photon.komoot.io to be up and to keep
// ranking a given address the same way is a gate that fails on someone else's
// schedule. What is under test is the ROUTING — bbox match, tie-break, the
// #point= handoff — not whether Photon can find a street.
function photonStub(features) {
  return (route) => route.fulfill({
    status: 200,
    contentType: "application/json",
    body: JSON.stringify({ type: "FeatureCollection", features }),
  });
}
function photonFeature(lat, lng) {
  return { type: "Feature", geometry: { type: "Point", coordinates: [lng, lat] }, properties: {} };
}

// Read an element's text, or null if it is not there. page.textContent()
// blocks for its full 30s timeout and then THROWS, which kills the run with an
// uncaught TimeoutError instead of reporting a failure — so a regression that
// removes an element takes the whole gate down and reports nothing about the
// checks after it. A gate should fail loudly on the thing that broke, not
// crash before it can say so.
async function textOrNull(page, selector) {
  return page.textContent(selector, { timeout: 2000 }).catch(() => null);
}

// The front page counts the visit itself, visit/first/front or
// visit/return/front, once per window as it opens (build_landing_page.py
// visit_count_script). Block 12 holds that; the blocks that hold what a reader
// PRESSES leave it out of their lists, which would otherwise begin with it.
function actionsInto(counted) {
  return (path) => { if (!/^visit\//.test(path)) counted.push(path); };
}

// A service worker's own requests reach Playwright only behind this flag, and
// block 9b counts the launcher worker's requests to prove a share never
// leaves the phone. Read at launch, so it is set here rather than in the job.
process.env.PW_EXPERIMENTAL_SERVICE_WORKER_NETWORK_EVENTS = "1";
const browser = stubBasemap(await chromium.launch());
// THE FRONT PAGE'S FIRST-VISIT TIP (build_landing_page.py FIRST_USE_FRONT_SCRIPT)
// is fixed to the foot of the screen on a first visit, over whatever a block
// below presses there, so every context marks it seen unless it asks for the
// tip with `firstUse: true`; block 11 is the one that does.
const FIRST_USE_FRONT_KEY = "districtry-first-use-front";
{
  const plainNewContext = browser.newContext.bind(browser);
  browser.newContext = async (opts = {}) => {
    const { firstUse, ...rest } = opts;
    const ctx = await plainNewContext(rest);
    if (!firstUse) {
      await ctx.addInitScript((k) => {
        try { localStorage.setItem(k, "1"); } catch (e) { /* storage blocked: no tip either */ }
      }, FIRST_USE_FRONT_KEY);
    }
    return ctx;
  };
}
try {
  // --- 1. a bare visit renders the landing page, and does NOT forward -------
  {
    const ctx = await browser.newContext({ serviceWorkers: "block" });
    const page = await ctx.newPage();
    await page.goto(BASE + "/", { waitUntil: "domcontentloaded" });
    await page.waitForTimeout(400);
    const url = page.url();
    check("bare / stays on the landing page", new URL(url).pathname === "/", url);

    const wordmark = await page.textContent(".wordmark").catch(() => null);
    check("wordmark renders", wordmark === "districtry", JSON.stringify(wordmark));

    // The state list under the coverage map: every state and DC, once each,
    // a link where a place answers and plain text where none does. It
    // replaced a row per live place plus a folded "not yet" list on
    // 2026-10-13, so it carries what both used to: the place's scope and its
    // layer count, and an honest account of the rest of the country.
    const states = await page.$$eval(".states li", (els) =>
      els.map((li) => {
        const a = li.querySelector("a.st");
        return {
          name: li.querySelector(".st-name")?.textContent?.trim(),
          href: a ? a.getAttribute("href") : null,
          part: !!(a && a.classList.contains("st-part")),
          scope: li.querySelector(".st-scope")?.textContent?.replace(/\s+/g, " ").trim(),
          n: li.querySelector(".st-n")?.textContent?.trim(),
          text: li.textContent.replace(/\s+/g, " ").trim(),
        };
      }));
    const linked = states.filter((s) => s.href);
    check("the state list names every state and DC once",
      states.length === 51 && new Set(states.map((s) => s.name)).size === 51,
      `${states.length} row(s), ${new Set(states.map((s) => s.name)).size} distinct`);
    check("every fleet place is linked exactly once",
      linked.length === FLEET.length &&
        FLEET.every((m) => linked.filter((l) => l.href === m.url).length === 1),
      JSON.stringify(linked.map((l) => l.href)) + " vs metros.json " + FLEET.length);
    check("Illinois row points at /il/",
      linked.some((p) => p.name === "Illinois" && /\/il\/$/.test(p.href)),
      linked.find((p) => p.name === "Illinois")?.href);
    // A layer count is the one number on this page a reader could act on, and
    // it is read from each instance's own worksheet — a row showing 0, blank
    // or NaN means the generator lost its grip on that file.
    check("every place states a positive layer count",
      linked.every((p) => /^\d+$/.test(p.n || "") && Number(p.n) > 0),
      JSON.stringify(linked.map((p) => p.n)));
    check("every place states its scope",
      linked.every((p) => (p.scope || "").length > 2),
      JSON.stringify(linked.map((p) => p.scope)));
    // A city instance sits on its STATE's row and says the city is all that
    // answers there. Reading as a covered state, or vanishing from the list
    // because a city is not a state, are the two ways to get this wrong, and
    // each would tell a reader elsewhere in that state something false.
    // San Francisco was that instance until California's app grew to the whole
    // state on 2026-11-11, so no city instance is live today: the check reads
    // nothing and says so rather than passing quietly, and it stays for the
    // next one. California's own row is held to the whole state instead.
    const cities = FLEET.filter((m) => !states.some((s) => s.name === m.landing_name));
    if (cities.length) {
      check("a city's row is its state's, and names the city",
        cities.every((m) => {
          const row = linked.find((l) => l.href === m.url);
          return row && row.part && row.name !== m.landing_name &&
            (row.scope || "").startsWith(m.landing_name + " only");
        }),
        JSON.stringify(cities.map((m) => linked.find((l) => l.href === m.url))));
    } else {
      console.log("  NOTE  no city instance is live, so the city-row check has nothing to read");
    }
    check("California's row is the whole state, since its app answers for it",
      linked.some((p) => p.name === "California" && /\/ca\/$/.test(p.href) && !p.part &&
        !/ only/.test(p.scope || "")),
      JSON.stringify(linked.find((p) => p.name === "California")));
    // An unlinked row is marked "not yet" by an empty square, which a screen
    // reader cannot see, so the words have to be there too.
    check("every state nobody covers says not yet",
      states.filter((s) => !s.href).every((s) => /not yet$/.test(s.text)),
      JSON.stringify(states.filter((s) => !s.href && !/not yet$/.test(s.text)).map((s) => s.name)));
    // The count above the list and the sentence under the address box are one
    // phrase from one function, and both must agree with the list itself.
    const nStates = linked.filter((l) => !l.part && l.name !== "District of Columbia").length;
    const countLine = (await textOrNull(page, ".cov-count strong") || "").replace(/\s+/g, " ").trim();
    const helpLine = (await textOrNull(page, ".search-help") || "").replace(/\s+/g, " ").trim();
    check("the count line counts the linked states",
      new RegExp("^" + nStates + " states? ").test(countLine) &&
        cities.every((m) => countLine.includes(m.landing_name)),
      JSON.stringify(countLine) + ` vs ${nStates} state row(s)`);
    check("the address box says the same count",
      helpLine.includes(countLine.replace(/\.$/, "")), JSON.stringify(helpLine));
    // On a screen wider than a phone the list is never folded and its toggle
    // is not drawn; section 1h holds the phone half.
    const wide = await page.evaluate(() => {
      const box = document.querySelector(".states-box");
      const t = document.querySelector(".states-toggle");
      return { open: !!(box && box.open), toggle: t ? getComputedStyle(t).display : null,
               shown: [...document.querySelectorAll(".states li")].filter((li) => li.checkVisibility()).length };
    });
    check("on a wide screen the state list is open with no toggle",
      wide.open && wide.toggle === "none" && wide.shown === 51, JSON.stringify(wide));

    // THE QUESTION ROWS ARE THE FRONT DOOR'S INTERNAL LINKS, and the whole
    // reason this block exists: the 2026-09-15 search audit found the root
    // linking none of them while /il/ward.html sat uncrawled. Regrouping them
    // by question in 2026-09-18 moved the question out of the link text, so
    // the chip now carries a place AND a topic — a link reading only
    // "Illinois" says nothing about where it points. Two chips alike means one
    // of them is unlabelled, which the generator refuses to emit; this asserts
    // it in the rendered page.
    const chips = await page.$$eval(".ask-chips a", (els) =>
      els.map((e) => ({ href: e.getAttribute("href"), text: e.textContent.replace(/\s+/g, " ").trim() })));
    check("the question rows link every question page",
      chips.length >= 20 && chips.every((c) => /^\/[a-z]{2}\/[a-z-]+\.html$/.test(c.href)),
      `${chips.length} chip(s): ` + JSON.stringify(chips.slice(0, 2)));
    check("no two question links read the same",
      new Set(chips.map((c) => c.text)).size === chips.length,
      JSON.stringify(chips.map((c) => c.text)));
    check("every question link names a place and a topic",
      chips.every((c) => /\S \u00b7 \S/.test(c.text)),
      JSON.stringify(chips.filter((c) => !/\S \u00b7 \S/.test(c.text)).map((c) => c.text)));
    // Each row's heading is the question; a chip with no heading above it is a
    // link a reader meets with no idea what it answers.
    const rows = await page.$$eval(".ask", (els) =>
      els.map((e) => ({ q: e.querySelector("h3")?.textContent?.trim(), n: e.querySelectorAll("a").length })));
    check("every question row has a heading and at least one place",
      rows.length > 3 && rows.every((r) => (r.q || "").length > 8 && r.n > 0),
      JSON.stringify(rows));

    // Barlow must actually be applied, not silently falling back to system-ui.
    const font = await page.evaluate(() =>
      getComputedStyle(document.querySelector(".wordmark")).fontFamily);
    check("wordmark uses Barlow Condensed", /Barlow Condensed/.test(font), font);
    const loaded = await page.evaluate(async () => {
      await document.fonts.ready;
      return [...document.fonts].filter((f) => f.status === "loaded").map((f) => f.family + " " + f.weight);
    });
    check("a self-hosted face actually loaded", loaded.length > 0, JSON.stringify(loaded));
    await ctx.close();
  }

  // --- 1b. the notice: the Google Play app, on Android only ----------------
  //
  // The front page's notice (NOTICE in build_landing_page.py) links Android
  // readers to districtry's app on Google Play (until 2026-11-08 it invited
  // them into the app's closed test). It ships hidden and the page's script
  // shows it, so the script is what is under test: shown in an Android
  // browser and nowhere else, never inside the Play app or an installed copy,
  // linking the Play listing with a referrer naming the front page, and
  // closed on request. It sits in the page's flow above the masthead and no longer
  // fades, so one that would not close would hold the address box down for
  // the whole visit. A close or a followed link is remembered (Adam,
  // 2026-10-20: a "no" stays closed) under the key the maps' own invitation
  // to the app uses, so an answer on either page keeps both closed, while a
  // reader who has only SEEN the maps' bar, or answered the old test
  // invitation, is still shown this one.
  {
    async function noticeOn(opts, path, init, initArg) {
      const ctx = await browser.newContext({ ...opts, serviceWorkers: "block" });
      const page = await ctx.newPage();
      if (init) await page.addInitScript(init, initArg);
      await page.goto(BASE + path, { waitUntil: "domcontentloaded" });
      await page.waitForTimeout(300);
      const shown = await page.isVisible("#notice").catch(() => false);
      return { ctx, page, shown };
    }
    const android = devices["Pixel 7"];
    {
      const { ctx, page, shown } = await noticeOn({}, "/");
      check("the notice is in the page", (await page.$("#notice")) !== null);
      check("a computer is not shown the Android invitation", !shown, String(shown));
      await ctx.close();
    }
    {
      const { ctx, shown } = await noticeOn(devices["iPhone 14"], "/");
      check("an iPhone is not shown the Android invitation", !shown, String(shown));
      await ctx.close();
    }
    {
      const { ctx, page, shown } = await noticeOn(android, "/");
      check("an Android phone is shown the invitation", shown, String(shown));
      if (shown) {
        const link = await page.$eval(".notice-cta a", (a) => {
          const r = a.getBoundingClientRect();
          return { href: a.getAttribute("href"), w: Math.round(r.width), h: Math.round(r.height) };
        }).catch(() => null);
        check("the invitation links the Play listing, with a referrer naming the front page",
          !!link && link.href === "https://play.google.com/store/apps/details?id=com.districtry.app&referrer=utm_source%3Ddistrictry.com%26utm_campaign%3Dfront-page", JSON.stringify(link));
        check("the invitation's link is at least a 24px target",
          !!link && link.w >= 24 && link.h >= 24, JSON.stringify(link));
        const close = await page.$eval("#notice-dismiss", (b) => {
          const r = b.getBoundingClientRect();
          return [Math.round(r.width), Math.round(r.height)];
        });
        check("the close button is at least a 24px target",
          close[0] >= 24 && close[1] >= 24, JSON.stringify(close));
        await page.click("#notice-dismiss");
        const after = await page.isVisible("#notice");
        check("closing the invitation hides it", !after, String(after));
        const kept = await page.evaluate(() => localStorage.getItem("districtry-install-invite"));
        check("closing the invitation is remembered under the maps' invitation key",
          kept === "app-answered", String(kept));
        await page.reload({ waitUntil: "domcontentloaded" });
        await page.waitForTimeout(300);
        const again = await page.isVisible("#notice");
        check("a closed invitation stays closed on the next visit", !again, String(again));
      }
      await ctx.close();
    }
    {
      const { ctx, page, shown } = await noticeOn(android, "/");
      // Google Play is stubbed: a test that needs a third party up fails on
      // somebody else's schedule.
      await ctx.route("**/play.google.com/**", (route) =>
        route.fulfill({ status: 200, contentType: "text/html", body: "<!doctype html><title>stub</title>" }));
      let kept = null;
      let again = null;
      if (shown) {
        await Promise.all([
          page.waitForURL(/play\.google\.com/, { timeout: 15000 }).catch(() => null),
          page.click(".notice-cta a"),
        ]);
        // read back on this site: the stub page is Google Play's origin
        await page.goto(BASE + "/", { waitUntil: "domcontentloaded" });
        kept = await page.evaluate(() => localStorage.getItem("districtry-install-invite"));
        await page.waitForTimeout(300);
        again = await page.isVisible("#notice");
      }
      check("following the invitation's link is remembered too, and it is not shown again",
        shown && kept === "app-answered" && again === false, JSON.stringify({ shown, kept, again }));
      await ctx.close();
    }
    for (const [stored, want, what] of [
      ["app-shown", true, "an Android phone that has only seen the maps' invitation is still shown this one"],
      ["app-answered", false, "an Android phone that closed or followed the maps' invitation is not shown this one"],
      ["test-answered", true, "an Android phone that answered the old test invitation is shown the published app"],
    ]) {
      const { ctx, shown } = await noticeOn(android, "/", (v) => {
        try { localStorage.setItem("districtry-install-invite", v); } catch (e) { /* reported by the check */ }
      }, stored);
      check(what, shown === want, String(shown));
      await ctx.close();
    }
    // Inside the Google Play app, which opens its first page with ref=play
    // (engine/shared/play-app.txt marks the window in the head).
    {
      const { ctx, shown } = await noticeOn(android, "/?ref=play");
      check("the Play app is not shown the invitation", !shown, String(shown));
      await ctx.close();
    }
    // An installed copy reports display-mode standalone, which Playwright
    // cannot emulate, so matchMedia is made to answer it.
    {
      const { ctx, shown } = await noticeOn(android, "/", () => {
        const real = window.matchMedia.bind(window);
        window.matchMedia = (q) => /display-mode:\s*standalone/.test(q)
          ? { matches: true, media: q, onchange: null,
              addListener() {}, removeListener() {}, addEventListener() {}, removeEventListener() {} }
          : real(q);
      });
      check("an installed copy is not shown the invitation", !shown, String(shown));
      await ctx.close();
    }
  }

  // --- 1c. the address box routes to the instance that covers the point ----
  //
  // This is the page's one genuinely interactive feature, and every part of it
  // is invisible to the drift check: the geocode call, the bbox test against
  // metros.json, and the #point= handoff. Photon is STUBBED (see photonStub
  // above) so what is measured is the routing and not a third party's ranking.
  //
  // Each instance is exercised from a point inside its OWN bbox, taken from
  // metros.json rather than typed here — so a bbox that is edited, or a metro
  // that is added, is covered without touching this file.
  //
  // UNCOVERED_POINT leads every stubbed response on purpose. The box is
  // documented to take the first result that falls inside a covered bbox, not
  // simply result #1, so ranking a miss above the hit is what proves the scan
  // happens at all. (It cannot, on its own, prove the bbox test EXISTS — every
  // probe point here is its own bbox's centre, so a build with the filter
  // deleted still lands correctly on the nearest-centre tie-break. Block 1d is
  // what catches that, which is why its instance stubs matter.)
  // San Juan, Puerto Rico — outside every live instance's bbox and more than
  // 1,500 km from every outline in fleet-outlines.json, measured 2026-11-12.
  // It was Dallas until the change that published Texas (batch 2 of the
  // state-level launch, written 2026-11-11), and Cheyenne, Wyoming until the
  // change that published Wyoming (batch 4), after which every state has an
  // app; Puerto Rico has none.
  const UNCOVERED_POINT = [18.4655, -66.1057];
  // Stub each instance's PAGE, never its data. The routing under test now
  // fetches `<tag>/data/app/metro-outline.json` to settle a contested point,
  // and a `**/${t}/**` glob swallows that too — the outline would come back as
  // an HTML stub, json() would throw, and the code would quietly fall back to
  // the bbox rule this change exists to replace. The test would still pass, on
  // the old behaviour, which is the worst kind of green.
  async function stubInstances(page) {
    await page.route(
      (url) => TAGS.some((t) => url.pathname.startsWith(`/${t}/`)) &&
               !/\/data\//.test(url.pathname),
      (r) => r.fulfill({
        status: 200, contentType: "text/html",
        body: `<!doctype html><title>instance stub</title>`,
      }));
  }
  // Wait for the address box to SETTLE, not for a fixed time. It reads
  // fleet-outlines.json before it decides, and on a busy runner that took
  // longer than the 700 ms these checks used to sleep: on 2026-10-13, with
  // thirteen outlines in the file, Illinois (the first case, so the first
  // fetch) read the landing page's own URL. Settled means the page navigated
  // or the status line shows one of its error-class endings (outside every
  // place, no matches, search failed). A navigation destroys the page's
  // context, so the status test's rejection is swallowed rather than allowed
  // to win the race before the new URL commits; the deadline falls through to
  // the check, which reports what it found.
  async function addressSettled(page) {
    const timeout = 10000;
    await Promise.race([
      page.waitForURL((u) => u.pathname !== "/", { timeout, waitUntil: "commit" }),
      page.waitForFunction(() => {
        const s = document.getElementById("search-status");
        return !!s && s.classList.contains("err");
      }, null, { timeout }).catch(() => new Promise(() => {})),
    ]).catch(() => {});
  }
  // Each case asks for the middle of the app's box, which lies inside the
  // state for every app but three. Florida's box runs from the panhandle to the
  // Keys, and its middle (27.70, -83.81) is open Gulf of Mexico about 70 km
  // off Tampa Bay, outside every outline, so the front page rightly says no
  // app covers it (measured 2026-11-11 at Florida's go-live). Maryland's box
  // wraps the Potomac, and its middle (38.805, -77.195) is in Fairfax County,
  // Virginia, so the front page rightly opens /va/ there (measured 2026-11-12
  // at Maryland's go-live). Hawaii's box spans the island chain, and its
  // middle (20.575, -157.675) is open Pacific about 64 km from the nearest
  // island, Molokai, so the front page rightly says no app covers it
  // (measured 2026-11-12 at Hawaii's go-live). Each is asked about its State
  // Capitol or State House instead, its worksheet's anchor point.
  const ADDRESS_PROBE = { fl: [30.43817, -84.28164], md: [38.97864, -76.49077],
                          hi: [21.30742, -157.85743] };
  for (const m of FLEET) {
    const probe = ADDRESS_PROBE[m.tag];
    const lat = probe ? probe[0] : (m.bbox.minLat + m.bbox.maxLat) / 2;
    const lng = probe ? probe[1] : (m.bbox.minLng + m.bbox.maxLng) / 2;
    const ctx = await browser.newContext({ serviceWorkers: "block" });
    const page = await ctx.newPage();
    await page.route("**/photon.komoot.io/**", photonStub([
      photonFeature(...UNCOVERED_POINT),
      photonFeature(lat, lng),
    ]));
    // Stub every instance, not just this one: a routing bug that sends the
    // reader to the WRONG instance must show up as a wrong URL, not as a
    // navigation failure that looks the same as a right one.
    await stubInstances(page);
    await page.goto(BASE + "/", { waitUntil: "domcontentloaded" });
    await page.fill("#search-input", "somewhere in " + m.landing_name);
    await page.click("#search-button");
    await addressSettled(page);
    const u = new URL(page.url());
    check(`an address in ${m.landing_name} opens /${m.tag}/`,
      u.pathname === `/${m.tag}/`, page.url());
    check(`an address in ${m.landing_name} arrives with its point selected`,
      /^#point=-?\d+\.\d+,-?\d+\.\d+$/.test(u.hash), JSON.stringify(u.hash));
    await ctx.close();
  }

  // --- 1c-bis. a point two instances claim reaches the one that serves it --
  //
  // Every probe above is its own bbox's CENTRE, which the comment at 1c
  // concedes: nothing there exercises a point two instances both claim. Lake
  // Michigan makes that ordinary. Michigan's counties are water-inclusive, so
  // its bbox reaches Wisconsin's longitudes; Wisconsin's covers Michigan's
  // whole Upper Peninsula. Measured over 28 real places, the old nearest-CENTRE
  // rule misrouted 7. Routing now settles a contested point against each
  // instance's OWN published coverage ring, and misroutes 4.
  //
  // IRONWOOD FLIPPED TO "mi" ON 2026-09-28, as this comment said it would.
  // It sits west of Michigan's clipped bbox, so the rectangle pass never
  // offered it to Michigan; the page now asks fleet-outlines.json first — the
  // file the apps' own hand-off reads — and Michigan's outline contains it.
  // The rectangle pass survives only for when that file cannot be read, which
  // 1c-ter below holds.
  const OVERLAP_PROBES = [
    { name: "Marquette, Michigan", lat: 46.5436, lng: -87.3954, tag: "mi",
      why: "inside wi's bbox AND mi's; only Michigan's ring contains it" },
    { name: "Sturgeon Bay, Wisconsin", lat: 44.8342, lng: -87.3773, tag: "wi",
      why: "Door County, inside both boxes; only Wisconsin's ring contains it" },
    { name: "Dubuque, Iowa", lat: 42.5006, lng: -90.6646, tag: "ia",
      why: "claimed by THREE boxes — il, wi and ia — and served by one" },
    { name: "Rock Island, Illinois", lat: 41.5095, lng: -90.5787, tag: "il",
      why: "claimed by il and ia; the case a smallest-bbox-AREA rule gets wrong" },
    { name: "Ironwood, Michigan", lat: 46.4547, lng: -90.1710, tag: "mi",
      why: "west of mi's clipped bbox; only Michigan's outline contains it" },
  ];
  for (const probe of OVERLAP_PROBES) {
    const ctx = await browser.newContext({ serviceWorkers: "block" });
    const page = await ctx.newPage();
    await page.route("**/photon.komoot.io/**", photonStub([
      photonFeature(...UNCOVERED_POINT),
      photonFeature(probe.lat, probe.lng),
    ]));
    await stubInstances(page);
    await page.goto(BASE + "/", { waitUntil: "domcontentloaded" });
    await page.fill("#search-input", probe.name);
    await page.click("#search-button");
    await addressSettled(page);
    const u = new URL(page.url());
    check(`${probe.name} opens /${probe.tag}/ (${probe.why})`,
      u.pathname === `/${probe.tag}/`, page.url());
    await ctx.close();
  }

  // --- 1c-ter. with the outline file unreachable, the rectangles answer -----
  //
  // fleet-outlines.json is refused here, so the page must fall back to the
  // bbox pass rather than route nothing. Rock Island is claimed by il and ia
  // and settled by the rings, so it exercises the whole fallback, not only
  // its one-claimant shortcut.
  {
    const ctx = await browser.newContext({ serviceWorkers: "block" });
    const page = await ctx.newPage();
    await page.route("**/fleet-outlines.json", (r) => r.abort());
    await page.route("**/photon.komoot.io/**", photonStub([photonFeature(41.5095, -90.5787)]));
    await stubInstances(page);
    await page.goto(BASE + "/", { waitUntil: "domcontentloaded" });
    await page.fill("#search-input", "Rock Island, Illinois");
    await page.click("#search-button");
    await addressSettled(page);
    check("with fleet-outlines.json unreachable, Rock Island still opens /il/ by the rectangle pass",
      new URL(page.url()).pathname === "/il/", page.url());
    await ctx.close();
  }

  // --- 1c-quater. an address a rectangle claims and nobody serves ----------
  //
  // Kingston, Ontario sits inside New York's bbox, so the rectangle pass would
  // send it to an app with nothing to show there. It is about 12 km from New
  // York's outline, which follows the international boundary through Lake
  // Ontario and the St. Lawrence, well past the tolerance the page allows a
  // simplified edge, and inside no other instance's box.
  //
  // THIS WAS LAWRENCE, KANSAS UNTIL KANSAS'S GO-LIVE (batch 3 of the
  // state-level launch), Clayton, Missouri until Missouri's, and Gary, Indiana
  // before Indiana's (2026-10-07): each became an address the front door must
  // OPEN its state's app for, asserted just below. A Canadian town was chosen
  // that time so the next go-live cannot move it: no app will serve Ontario.
  // Cornwall and Niagara Falls, Ontario were not used: each is within about
  // 2 km of New York's simplified outline, inside or near the page's ~1.5 km
  // allowance, so the test would be deciding a rounding question rather than
  // this one.
  {
    const ctx = await browser.newContext({ serviceWorkers: "block" });
    const page = await ctx.newPage();
    await page.route("**/photon.komoot.io/**", photonStub([photonFeature(44.2312, -76.4860)]));
    await stubInstances(page);
    await page.goto(BASE + "/", { waitUntil: "domcontentloaded" });
    await page.fill("#search-input", "Kingston, Ontario");
    await page.click("#search-button");
    await addressSettled(page);
    check("Kingston, Ontario stays on the landing page though New York's bbox claims it",
      new URL(page.url()).pathname === "/", page.url());
    const msg = await textOrNull(page, "#search-status");
    check("Kingston, Ontario is told it is outside every covered place", /outside/i.test(msg || ""), JSON.stringify(msg));
    await ctx.close();
  }
  // ...and Lawrence, Kansas, which Missouri's bbox claims as well as Kansas's,
  // opens Kansas: the outline pass decides.
  {
    const ctx = await browser.newContext({ serviceWorkers: "block" });
    const page = await ctx.newPage();
    await page.route("**/photon.komoot.io/**", photonStub([photonFeature(38.9717, -95.2353)]));
    await stubInstances(page);
    await page.goto(BASE + "/", { waitUntil: "domcontentloaded" });
    await page.fill("#search-input", "Lawrence, Kansas");
    await page.click("#search-button");
    await addressSettled(page);
    check("Lawrence, Kansas opens /ks/ though Missouri's bbox also claims it",
      new URL(page.url()).pathname === "/ks/", page.url());
    await ctx.close();
  }
  // ...and Clayton, Missouri, which Illinois's bbox claims as well as
  // Missouri's, opens Missouri: the outline pass decides.
  {
    const ctx = await browser.newContext({ serviceWorkers: "block" });
    const page = await ctx.newPage();
    await page.route("**/photon.komoot.io/**", photonStub([photonFeature(38.6426, -90.3237)]));
    await stubInstances(page);
    await page.goto(BASE + "/", { waitUntil: "domcontentloaded" });
    await page.fill("#search-input", "Clayton, Missouri");
    await page.click("#search-button");
    await addressSettled(page);
    check("Clayton, Missouri opens /mo/ though Illinois's bbox also claims it",
      new URL(page.url()).pathname === "/mo/", page.url());
    await ctx.close();
  }
  // ...and Gary, which Illinois's bbox ALSO claims, opens Indiana: the outline
  // pass decides, so the rectangle that contains it is never consulted.
  {
    const ctx = await browser.newContext({ serviceWorkers: "block" });
    const page = await ctx.newPage();
    await page.route("**/photon.komoot.io/**", photonStub([photonFeature(41.6020, -87.3372)]));
    await stubInstances(page);
    await page.goto(BASE + "/", { waitUntil: "domcontentloaded" });
    await page.fill("#search-input", "Gary, Indiana");
    await page.click("#search-button");
    await addressSettled(page);
    check("Gary, Indiana opens /in/ though Illinois's bbox also claims it",
      new URL(page.url()).pathname === "/in/", page.url());
    await ctx.close();
  }

  // --- 1c-quinquies. a pasted map link is read here, never geocoded --------
  //
  // engine/shared/map-link.txt reads the position out of a full Google Maps
  // link in the browser, so the front door opens the app that covers it and
  // Photon is never asked. The Photon route records any request at all, so a
  // build that sent the link to the geocoder as address text fails here even
  // though the stub would have answered it.
  {
    const ctx = await browser.newContext({ serviceWorkers: "block" });
    const page = await ctx.newPage();
    let photonAsked = false;
    await page.route("**/photon.komoot.io/**", (r) => { photonAsked = true; return photonStub([])(r); });
    await stubInstances(page);
    await page.goto(BASE + "/", { waitUntil: "domcontentloaded" });
    await page.fill("#search-input", "https://www.google.com/maps/place/Lambeau+Field/@44.50,-88.06,12z/data=!3m1!4b1!8m2!3d44.5013!4d-88.0622");
    await page.click("#search-button");
    await page.waitForTimeout(700);
    check("a pasted Google Maps link in Green Bay opens /wi/", new URL(page.url()).pathname === "/wi/", page.url());
    check("a pasted Google Maps link is never sent to the geocoder", !photonAsked, String(photonAsked));
    await ctx.close();
  }
  // ...a short link goes to districtry's own lookup, and the full link it
  // answers opens the app that covers that place. The lookup is stubbed, so
  // this asserts what the page ASKS for (only the short link, as `u=`) and
  // does with the answer, not that Google still redirects the same way.
  {
    const ctx = await browser.newContext({ serviceWorkers: "block" });
    const page = await ctx.newPage();
    let photonAsked = false;
    const lookupAsked = [];
    await page.route("**/photon.komoot.io/**", (r) => { photonAsked = true; return photonStub([])(r); });
    await page.route("**/lookup.districtry.com/**", (r) => {
      lookupAsked.push(new URL(r.request().url()).searchParams.get("u"));
      return r.fulfill({ status: 200, contentType: "application/json",
        body: JSON.stringify({ url: "https://www.google.com/maps/place/Lambeau+Field/@44.50,-88.06,12z/data=!3m1!4b1!8m2!3d44.5013!4d-88.0622" }) });
    });
    // the counter is stubbed, and each count it is handed is recorded outside
    // the page, because the page navigates away straight after counting
    const counted = [];
    await page.route("**/gc.zgo.at/**", (r) => r.fulfill({ status: 200, contentType: "application/javascript", body: "" }));
    await page.exposeFunction("__gcCount", actionsInto(counted));
    await page.addInitScript(() => {
      window.goatcounter = { count: (vars) => { if (vars && vars.event) window.__gcCount(vars.path); } };
    });
    await stubInstances(page);
    await page.goto(BASE + "/", { waitUntil: "domcontentloaded" });
    await page.fill("#search-input", "https://maps.app.goo.gl/AbCdEf123");
    await page.click("#search-button");
    await page.waitForTimeout(700);
    check("a short map link is sent to the lookup, and only the link",
      lookupAsked.length === 1 && lookupAsked[0] === "https://maps.app.goo.gl/AbCdEf123", JSON.stringify(lookupAsked));
    check("a short map link to Green Bay opens /wi/", new URL(page.url()).pathname === "/wi/", page.url());
    check("a short map link is never sent to the geocoder", !photonAsked, String(photonAsked));
    check("the front page counts the short link it read once, by kind and where it went",
      counted.join() === "map-link-read/front/google/short/pasted/to-wi", JSON.stringify(counted));
    await ctx.close();
  }
  // ...a lookup that fails once is asked again, and the second answer is used
  // (ENGINE map-link resolveShortMapLink: a try again after 1.5 seconds)...
  {
    const ctx = await browser.newContext({ serviceWorkers: "block" });
    const page = await ctx.newPage();
    let lookups = 0;
    await page.route("**/photon.komoot.io/**", photonStub([]));
    await page.route("**/lookup.districtry.com/**", (r) => ++lookups === 1
      ? r.fulfill({ status: 502, contentType: "application/json", body: JSON.stringify({ error: "the link could not be followed" }) })
      : r.fulfill({ status: 200, contentType: "application/json",
          body: JSON.stringify({ url: "https://www.google.com/maps/place/Lambeau+Field/@44.50,-88.06,12z/data=!3m1!4b1!8m2!3d44.5013!4d-88.0622" }) }));
    await stubInstances(page);
    await page.goto(BASE + "/", { waitUntil: "domcontentloaded" });
    await page.fill("#search-input", "https://maps.app.goo.gl/AbCdEf123");
    await page.click("#search-button");
    await page.waitForTimeout(600);
    const between = await textOrNull(page, "#search-status");
    await page.waitForURL((u) => new URL(u).pathname === "/wi/", { timeout: 6000 }).catch(() => {});
    check("a lookup that fails once says it is trying again", /trying again/i.test(between || ""), JSON.stringify(between));
    check("a lookup that fails once is asked again, and its answer opens /wi/",
      lookups === 2 && new URL(page.url()).pathname === "/wi/", lookups + " lookup(s), at " + page.url());
    await ctx.close();
  }
  // ...and when the lookup still cannot follow it, the page says which side
  // failed, and no longer sends a phone reader to an address bar
  {
    const ctx = await browser.newContext({ serviceWorkers: "block" });
    const page = await ctx.newPage();
    let photonAsked = false, lookups = 0;
    await page.route("**/photon.komoot.io/**", (r) => { photonAsked = true; return photonStub([])(r); });
    await page.route("**/lookup.districtry.com/**", (r) => {
      lookups++;
      return r.fulfill({ status: 502, contentType: "application/json", body: JSON.stringify({ error: "the link could not be followed" }) });
    });
    await stubInstances(page);
    await page.goto(BASE + "/", { waitUntil: "domcontentloaded" });
    await page.fill("#search-input", "https://maps.app.goo.gl/AbCdEf123");
    await page.click("#search-button");
    await page.waitForSelector("#search-status.err", { timeout: 12000 }).catch(() => {});
    const msg = await textOrNull(page, "#search-status");
    check("a short map link the lookup cannot follow is asked three times in all", lookups === 3, String(lookups));
    check("a short map link the lookup cannot follow stays on the landing page and says Google didn't answer",
      new URL(page.url()).pathname === "/" && /couldn't be read just now \(Google didn't answer/.test(msg || "") &&
      !/address bar/.test(msg || ""), JSON.stringify(msg));
    check("a short map link is never sent to the geocoder, even when the lookup fails", !photonAsked, String(photonAsked));
    await ctx.close();
  }

  // ...a link from the Google Maps app carries no position, only the place's
  // name and address in one string. When that matches nothing, the address
  // alone is asked, and an answer counts only if it is the address's house,
  // its number on its street (ENGINE map-link labelAtHouse; until
  // 2026-10-19 the number anywhere in the label, labelCarriesNumber): a
  // street that merely partly matches must route nowhere. The address's own street in its own
  // town, without the number (labelOnStreet), opens the app that covers it
  // with what was typed, so that app shows the street (showStreetOnly).
  // Typed text gets no such retry.
  //
  // AND A LINK GOES ONLY TO THE APP OF THE STATE ITS ADDRESS NAMES (namedState,
  // ENGINE map-link addressStateTag): an answer elsewhere is another place of
  // that name, and when nothing there answers, the link is handed to that app,
  // rebuilt from its words (mapLinkForText), so its own search tries the
  // address, the street and the name. On 2026-10-16 a Wisconsin place's short
  // link said "No matches" here. A state no app covers is said to be, with
  // nothing searched. California's link goes to /ca/ like Wisconsin's to /wi/
  // since its app grew to the whole state on 2026-11-11; until then San
  // Francisco's app covered one city there and a California link was routed
  // by its position, which put Los Angeles outside every place covered.
  {
    const NAMED = "Lambeau Field, 1265 Lombardi Ave, Green Bay, WI 54304";
    const BARE = "1265 Lombardi Ave, Green Bay, WI 54304";
    const FULL = "https://maps.google.com/?q=Lambeau+Field,+1265+Lombardi+Ave,+Green+Bay,+WI+54304&ftid=0x0:0x1&entry=gps";
    const REBUILT = "#q=" + encodeURIComponent("https://www.google.com/maps?q=Lambeau+Field,+1265+Lombardi+Ave,+Green+Bay,+WI+54304");
    // Ohio until the change that published it (batch 2, 2026-11-11), then
    // Wyoming until the change that published it (batch 4, 2026-11-12), after
    // which every state has an app: the District of Columbia since.
    const UNSERVED = "https://maps.google.com/?q=Lincoln+Memorial,+2+Lincoln+Memorial+Cir+NW,+Washington,+DC+20002&ftid=0x0:0x2&entry=gps";
    const LA_NAMED = "Grand Central Market, 317 S Broadway, Los Angeles, CA 90013";
    const LA = "https://maps.google.com/?q=Grand+Central+Market,+317+S+Broadway,+Los+Angeles,+CA+90013&ftid=0x0:0x3&entry=gps";
    const at = (props) => ({ ...photonFeature(44.5013, -88.0622), properties: props });
    for (const c of [
      { name: "an answer carrying its house number opens /wi/", text: FULL, answer: at({ housenumber: "1265", street: "Lombardi Avenue" }),
        asks: [NAMED, BARE], want: "/wi/", hash: /^#point=44\.50130,-88\.06220$/ },
      { name: "a street without its house number selects no point, and the link goes to /wi/, the state its address names",
        text: FULL, answer: at({ street: "Lombardi Avenue" }), asks: [NAMED, BARE], want: "/wi/", hash: REBUILT },
      { name: "its street in its town, without the number, opens /wi/ with the link to show the street",
        text: FULL, answer: at({ name: "Lombardi Avenue", city: "Green Bay", state: "Wisconsin", postcode: "54304" }),
        asks: [NAMED, BARE], want: "/wi/", hash: REBUILT },
      { name: "an answer in Illinois is another place of its name, and the link goes to /wi/",
        text: FULL, answerFor: (q) => (q === NAMED ? [photonFeature(41.8825, -87.6285)] : []),
        asks: [NAMED], want: "/wi/", hash: REBUILT },
      { name: "a place in the District of Columbia, which no app covers, is said to be, and nothing is searched",
        text: UNSERVED, answerFor: () => [], asks: [], want: "/",
        msg: /^That place is in the District of Columbia, which districtry doesn't cover yet/ },
      { name: "a place in Los Angeles opens /ca/, since California's app answers for the whole state",
        text: LA, answerFor: (q) => (q === LA_NAMED ? [photonFeature(34.0508, -118.2489)] : []),
        asks: [LA_NAMED], want: "/ca/", hash: /^#point=34\.05080,-118\.24890$/ },
      { name: "the same words typed are not retried", text: NAMED, answer: at({ housenumber: "1265", street: "Lombardi Avenue" }),
        asks: [NAMED], want: "/" },
    ]) {
      const ctx = await browser.newContext({ serviceWorkers: "block" });
      const page = await ctx.newPage();
      const asked = [];
      await page.route("**/photon.komoot.io/**", (r) => {
        const q = new URL(r.request().url()).searchParams.get("q");
        asked.push(q);
        return photonStub(c.answerFor ? c.answerFor(q) : q === BARE ? [c.answer] : [])(r);
      });
      await stubInstances(page);
      await page.goto(BASE + "/", { waitUntil: "domcontentloaded" });
      await page.fill("#search-input", c.text);
      await page.click("#search-button");
      await addressSettled(page);
      const hash = new URL(page.url()).hash;
      const msg = c.msg ? await textOrNull(page, "#search-status") : null;
      check(`a place's name and address that match nothing whole: ${c.name}`,
        JSON.stringify(asked) === JSON.stringify(c.asks) && new URL(page.url()).pathname === c.want &&
          (!c.hash || (c.hash instanceof RegExp ? c.hash.test(hash) : hash === c.hash)) && (!c.msg || c.msg.test(msg || "")),
        JSON.stringify({ asked, url: page.url(), msg }));
      await ctx.close();
    }
    // The case Adam met: a short link to a Wisconsin place, read by the
    // lookup, whose words and address match nothing, is handed to /wi/.
    {
      const ctx = await browser.newContext({ serviceWorkers: "block" });
      const page = await ctx.newPage();
      const asked = [], looked = [];
      await page.route("**/photon.komoot.io/**", (r) => { asked.push(new URL(r.request().url()).searchParams.get("q")); return photonStub([])(r); });
      await page.route("**/lookup.districtry.com/**", (r) => {
        looked.push(new URL(r.request().url()).searchParams.get("u"));
        return r.fulfill({ status: 200, contentType: "application/json", body: JSON.stringify({ url: FULL }) });
      });
      await stubInstances(page);
      await page.goto(BASE + "/", { waitUntil: "domcontentloaded" });
      await page.fill("#search-input", "https://maps.app.goo.gl/AbCdEf123");
      await page.click("#search-button");
      await addressSettled(page);
      check("a short link to a Wisconsin place that matches nothing here opens /wi/ with the link, not \"No matches\"",
        looked.length === 1 && JSON.stringify(asked) === JSON.stringify([NAMED, BARE]) &&
          new URL(page.url()).pathname === "/wi/" && new URL(page.url()).hash === REBUILT,
        JSON.stringify({ looked, asked, url: page.url() }));
      await ctx.close();
    }
  }

  // ...AN ADDRESS TYPED WITH NO NAME IN FRONT is held to its house number
  // from the first try (searchAndRoute `whole`, as in the apps): an answer
  // without the number is a street, and its point a spot somewhere along it,
  // so the app covering the address's street (addressInTownOf), or else the
  // first covered answer, is opened with what was typed and never with a
  // point. An answer that is the house (labelAtHouse) still opens its point,
  // and since 2026-10-19 an answer with the number on another street does
  // not. An address that names a state whose app covers the whole state is
  // handed to that app when no answer is in a place districtry covers, so
  // that its search asks the Census Bureau's address records. The number and
  // the street's spot are made up.
  {
    const TYPED = "9 W Oakley Dr NW, Westmont, IL";
    const NO_STATE = "9 W Oakley Dr NW, Westmont";
    const NO_TOWN = "9 W Oakley Dr NW";
    const at = (props) => ({ ...photonFeature(41.82196, -87.97949), properties: props });
    const ON = at({ name: "West Oakley Drive Northwest", city: "Westmont", state: "Illinois", postcode: "60559" });
    const OTHER = at({ name: "Oakley Drive North", city: "Westmont", state: "Illinois", postcode: "60559" });
    const HOUSE = at({ housenumber: "9", street: "West Oakley Drive Northwest", city: "Westmont", state: "Illinois" });
    const OTHER_HOUSE = at({ housenumber: "9", street: "Oakley Drive North", city: "Westmont", state: "Illinois", postcode: "60559" });
    const UNCOVERED = { ...photonFeature(...UNCOVERED_POINT), properties: { name: "Oakley Drive", city: "San Juan", state: "Puerto Rico" } };
    // the same house a few doors on (one place), and in another town
    const HOUSE_NEXT = { ...photonFeature(41.82230, -87.97949), properties: HOUSE.properties };
    const HOUSE_ELSEWHERE = { ...photonFeature(42.04510, -87.69010),
      properties: { housenumber: "9", street: "West Oakley Drive Northwest", city: "Evanston", state: "Illinois" } };
    for (const c of [
      { name: "its street without the number opens /il/ with the address, not a point", text: TYPED, answer: [ON],
        want: "/il/", hash: "#q=" + encodeURIComponent(TYPED) },
      { name: "typed with no town, its street opens /il/ with what was typed", text: NO_TOWN, answer: [ON],
        want: "/il/", hash: "#q=" + encodeURIComponent(NO_TOWN) },
      { name: "an answer on another street, without the number, opens /il/ with the address, not that street's point",
        text: TYPED, answer: [OTHER], want: "/il/", hash: "#q=" + encodeURIComponent(TYPED) },
      { name: "an answer that is the house opens its point, as before", text: TYPED, answer: [ON, HOUSE],
        want: "/il/", hash: /^#point=41\.82196,-87\.97949$/ },
      { name: "the house answered twice a few doors apart opens its point, as one place", text: TYPED,
        answer: [HOUSE, HOUSE_NEXT], want: "/il/", hash: /^#point=41\.82196,-87\.97949$/ },
      { name: "the house in two towns opens /il/ with the address to pick from, not the first town's point", text: NO_TOWN,
        answer: [HOUSE, HOUSE_ELSEWHERE], want: "/il/", hash: "#q=" + encodeURIComponent(NO_TOWN) },
      { name: "its number on another street opens /il/ with the address, not that house's point", text: TYPED,
        answer: [OTHER_HOUSE], want: "/il/", hash: "#q=" + encodeURIComponent(TYPED) },
      { name: "answers no app covers, to an address that names no state, are said to be outside", text: NO_STATE,
        answer: [UNCOVERED], want: "/", msg: /outside every place districtry covers/ },
      { name: "answers no app covers, to an address in Illinois, open /il/ with the address", text: TYPED,
        answer: [UNCOVERED], want: "/il/", hash: "#q=" + encodeURIComponent(TYPED) },
      { name: "no answer at all, to an address in Illinois, opens /il/ with the address", text: TYPED,
        answer: [], want: "/il/", hash: "#q=" + encodeURIComponent(TYPED) },
      { name: "no answer at all, to an address that names no state, is said to match nothing", text: NO_STATE,
        answer: [], want: "/", msg: /^No matches/ },
    ]) {
      const ctx = await browser.newContext({ serviceWorkers: "block" });
      const page = await ctx.newPage();
      const asked = [];
      await page.route("**/photon.komoot.io/**", (r) => {
        asked.push(new URL(r.request().url()).searchParams.get("q"));
        return photonStub(c.answer)(r);
      });
      await stubInstances(page);
      await page.goto(BASE + "/", { waitUntil: "domcontentloaded" });
      await page.fill("#search-input", c.text);
      await page.click("#search-button");
      await addressSettled(page);
      const hash = new URL(page.url()).hash;
      const msg = c.msg ? await textOrNull(page, "#search-status") : null;
      check(`a typed address held to its house number: ${c.name}`,
        JSON.stringify(asked) === JSON.stringify([c.text]) && new URL(page.url()).pathname === c.want &&
          (!c.hash || (c.hash instanceof RegExp ? c.hash.test(hash) : hash === c.hash)) && (!c.msg || c.msg.test(msg || "")),
        JSON.stringify({ asked, url: page.url(), msg }));
      await ctx.close();
    }
  }

  // --- 1d. an address nobody covers SAYS SO, and never guesses -------------
  //
  // The honesty rule this whole project runs on, applied to the front door: a
  // point outside every bbox must not be routed anywhere. Sending it to the
  // nearest instance would be the front door inventing an answer.
  //
  // THE INSTANCE STUBS ARE LOAD-BEARING HERE, and their absence is how the
  // first draft of this block passed against a build with the bbox test
  // deleted: the wrong navigation went to the real districtry.com, which is
  // unreachable from the sandbox, so the failed navigation left page.url()
  // sitting on "/" and read exactly like the correct behaviour. Stubbed, a
  // wrong route lands on a real 200 and the pathname check fires. This is
  // therefore the block that proves the bbox filter exists at all.
  {
    const ctx = await browser.newContext({ serviceWorkers: "block" });
    const page = await ctx.newPage();
    await page.route("**/photon.komoot.io/**", photonStub([photonFeature(...UNCOVERED_POINT)]));
    await stubInstances(page);
    await page.goto(BASE + "/", { waitUntil: "domcontentloaded" });
    await page.fill("#search-input", "San Juan, Puerto Rico");
    await page.click("#search-button");
    await addressSettled(page);
    check("an uncovered address stays on the landing page",
      new URL(page.url()).pathname === "/", page.url());
    const msg = await textOrNull(page, "#search-status");
    check("an uncovered address is told so", /outside/i.test(msg || ""), JSON.stringify(msg));
    await ctx.close();
  }

  // --- 1e. a geocoder failure degrades to a message, not a dead button -----
  {
    const ctx = await browser.newContext({ serviceWorkers: "block" });
    const page = await ctx.newPage();
    await page.route("**/photon.komoot.io/**", (r) => r.abort());
    await stubInstances(page);
    await page.goto(BASE + "/", { waitUntil: "domcontentloaded" });
    await page.fill("#search-input", "200 S 9th St, Springfield IL");
    await page.click("#search-button");
    await addressSettled(page);
    const msg = await textOrNull(page, "#search-status");
    check("a failed search says so", /failed/i.test(msg || ""), JSON.stringify(msg));
    // The button must come back, or one flaky lookup bricks the box for the
    // rest of the visit.
    const disabled = await page.evaluate(
      () => document.getElementById("search-button")?.disabled).catch(() => null);
    check("a failed search re-enables the button", disabled === false, String(disabled));
    await ctx.close();
  }

  // --- 1e-bis. a typed ZIP code goes whole to the app whose list holds it --
  //
  // A ZIP code is not an address. The geocoder answers one point for it, and
  // until 2026-10-21 this box opened the app with that point selected, so the
  // cards named one ward of a ZIP code that crosses four. A typed ZIP code is
  // now looked up in fleet-zips.json and handed to the app whose list holds
  // it as #q=<zip>, with the geocoder never asked, and that app shows all of
  // it (ENGINE geocoder-search showZip; smoke check 1d6). A ZIP code no list
  // holds is searched, and the app covering the first answer is handed the
  // ZIP code, never the answer's point; one nothing covers, or nobody knows,
  // is told so; and with the list unreadable the same search answers.
  {
    const LOUISVILLE = photonFeature(38.2527, -85.7585);   // Kentucky's app draws no ZIP codes
    const ZIP_CASES = [
      { label: "a ZIP code an app lists", typed: "60625", zip: "60625", tag: "il", asked: false },
      { label: "a ZIP code typed with ZIP and a state", typed: "ZIP 53703, WI", zip: "53703", tag: "wi", asked: false },
      { label: "a ZIP code no app lists", typed: "40202", zip: "40202", tag: "ky", asked: true,
        answer: [photonFeature(...UNCOVERED_POINT), LOUISVILLE] },
      { label: "a ZIP code with the list unreadable", typed: "60625", zip: "60625", tag: "il", asked: true,
        unreadable: true, answer: [photonFeature(41.9745, -87.6998)] },
      { label: "a ZIP code nothing covers", typed: "00901", zip: "00901", tag: null, asked: true,
        answer: [photonFeature(...UNCOVERED_POINT)], says: /^ZIP code 00901 is outside every place districtry covers/ },
      { label: "a ZIP code nobody knows", typed: "00000", zip: "00000", tag: null, asked: true,
        answer: [], says: /^No matches for ZIP code 00000/ },
    ];
    for (const c of ZIP_CASES) {
      const ctx = await browser.newContext({ serviceWorkers: "block" });
      const page = await ctx.newPage();
      const asked = [];
      await page.route("**/photon.komoot.io/**", (r) => {
        asked.push(new URL(r.request().url()).searchParams.get("q"));
        return photonStub(c.answer || [])(r);
      });
      if (c.unreadable) await page.route("**/fleet-zips.json", (r) => r.abort());
      await stubInstances(page);
      await page.goto(BASE + "/", { waitUntil: "domcontentloaded" });
      await page.fill("#search-input", c.typed);
      await page.click("#search-button");
      await addressSettled(page);
      const u = new URL(page.url());
      if (c.tag) {
        check(`${c.label} (${c.typed}) opens /${c.tag}/ with the ZIP code to search`,
          u.pathname === `/${c.tag}/` && u.hash === "#q=" + c.zip, page.url());
      } else {
        check(`${c.label} (${c.typed}) stays on the front page`, u.pathname === "/", page.url());
        const msg = await textOrNull(page, "#search-status");
        check(`${c.label} (${c.typed}) is told so`, c.says.test(msg || ""), JSON.stringify(msg));
      }
      check(`${c.label} (${c.typed}) ${c.asked ? "is searched as the ZIP code alone" : "is never sent to the geocoder"}`,
        c.asked ? asked.length === 1 && asked[0] === c.zip : asked.length === 0, JSON.stringify(asked));
      await ctx.close();
    }
  }

  // --- 1f. the coverage map loads, draws, and names every place ----------
  //
  // The map is a separate generated page embedded in an iframe, so the landing
  // page's own checks say nothing about it. It carries no legend since
  // 2026-10-13 (the landing page's state list is the accessible statement of
  // the same fact), so what is asserted here is what the map itself says: a
  // tooltip per place assembled at runtime, a short label per place, and a
  // link per place.
  {
    const ctx = await browser.newContext({ serviceWorkers: "block" });
    const page = await ctx.newPage();
    const errs = [];
    page.on("console", (mm) => {
      if (mm.type() !== "error") return;
      const t = mm.text();
      if (/Failed to load resource|net::ERR|gc\.zgo\.at/i.test(t)) return;
      errs.push(t);
    });
    page.on("pageerror", (e) => errs.push(String(e)));
    const vendored = await serveVendoredLeaflet(page);
    const resp = await page.goto(BASE + "/coverage-map.html", { waitUntil: "load" });
    check("coverage map loads", resp.status() === 200, `HTTP ${resp.status()}`);
    await page.waitForTimeout(1500);
    check("coverage map has no console errors", errs.length === 0, errs.slice(0, 2).join(" | "));
    check("coverage map rendered a Leaflet map",
      await page.evaluate(() => !!document.querySelector(".leaflet-container")),
      vendored ? "vendored Leaflet" : "CDN Leaflet");
    const tips = await page.evaluate(() => {
      const out = [], seen = new Set();
      window.map.eachLayer((l) => {
        const t = l.getTooltip && l.getTooltip();
        if (!t || seen.has(t)) return;
        seen.add(t);
        const c = t.getContent();
        out.push({ name: c.querySelector(".nm")?.textContent, scope: c.querySelector(".mt")?.textContent });
      });
      return out;
    });
    check("coverage map has a tooltip for every fleet place",
      tips.length === FLEET.length && FLEET.every((m) => tips.some((t) => t.name === m.landing_name)),
      JSON.stringify(tips.map((t) => t.name)) + " vs metros.json " + FLEET.length);
    // The scope is the one tooltip field ASSEMBLED AT RUNTIME: a two-tier area
    // gets a "statewide, " prefix the generated file does not contain, so a
    // wrong scope here appears in no diff. New York's scope became
    // "statewide, 5 boroughs in depth" on 2026-09-23 and read
    // "statewide, statewide, 5 boroughs in depth" until the generator learned
    // not to prefix a scope that already says it. Both halves are asserted:
    // every tooltip still ends with its own metros.json scope (the prefix may
    // not eat or reword it), and none says statewide twice.
    check("coverage map tooltips state each place's own scope",
      tips.every((t) => {
        const m = FLEET.find((f) => f.landing_name === t.name);
        return m && typeof t.scope === "string" && t.scope.endsWith(m.scope);
      }),
      JSON.stringify(tips.map((t) => t.scope)));
    check("no tooltip scope repeats statewide",
      tips.every((t) => (String(t.scope).toLowerCase().match(/statewide/g) || []).length <= 1),
      JSON.stringify(tips.map((t) => t.scope)));
    const linkTargets = await page.evaluate(() =>
      window.AREAS.map((a) => a.url).concat(window.CITIES.map((c) => c.url)));
    check("coverage map opens every fleet url",
      FLEET.every((m) => linkTargets.includes(m.url)) && linkTargets.length === FLEET.length,
      JSON.stringify(linkTargets));
    // One label per place, and at the fleet's own zoom most of them must be
    // showing: a label hidden everywhere is the failure the fits-on-screen
    // test could introduce without any error.
    const labels = await page.$$eval(".tag-label", (els) =>
      els.map((e) => ({ text: e.textContent, shown: !e.classList.contains("hidden") })));
    check("coverage map labels every place once", labels.length === FLEET.length,
      JSON.stringify(labels.map((l) => l.text)));
    check("coverage map shows the labels that fit",
      labels.filter((l) => l.shown).length * 2 >= labels.length,
      JSON.stringify(labels));
    // The outlines each come from their own instance's data/app — a 404 on one
    // is exactly the "drew Illinois for everybody" failure the two-tier map
    // exists to avoid, and it would otherwise show only as a missing polygon.
    const polys = await page.evaluate(() => document.querySelectorAll(".leaflet-overlay-pane path").length);
    check("coverage map drew the coverage outlines", polys > 0, `${polys} path(s)`);
    await ctx.close();
  }

  // --- 1g. the landing page actually embeds the coverage map --------------
  {
    const ctx = await browser.newContext({ serviceWorkers: "block" });
    const page = await ctx.newPage();
    await serveVendoredLeaflet(page);
    // `domcontentloaded`, NOT `load` — see section 6 for the measurement. This
    // check reads an iframe attribute and fetches the map separately; neither
    // needs the page's subresources, and the landing page carries a
    // third-party analytics tag that `load` would wait on.
    await page.goto(BASE + "/", { waitUntil: "domcontentloaded" });
    const src = await page.getAttribute("iframe.coverage-frame", "src").catch(() => null);
    check("landing page embeds the coverage map", src === "coverage-map.html", String(src));
    const r = await page.request.get(BASE + "/coverage-map.html");
    check("the embedded coverage map resolves", r.status() === 200, `HTTP ${r.status()}`);
    await ctx.close();
  }

  // --- 1h. on a phone the state list starts folded, and one tap opens it ---
  //
  // Adam, 2026-10-13: fifty-one rows under a small map are a long scroll to
  // the questions below. The list SHIPS open and a script folds it, so a
  // broken script leaves a phone with the whole list rather than a toggle
  // that does nothing, and that is what this would catch first: a list still
  // open at 390px.
  {
    const ctx = await browser.newContext({ serviceWorkers: "block", viewport: { width: 390, height: 844 } });
    const page = await ctx.newPage();
    await page.goto(BASE + "/", { waitUntil: "domcontentloaded" });
    // checkVisibility, not offsetParent: Chromium hides a closed <details>
    // body with content-visibility rather than display, so offsetParent
    // stays set on rows nobody can see and a folded list counts as 51.
    const shown = () => page.evaluate(() =>
      [...document.querySelectorAll(".states li")].filter((li) => li.checkVisibility()).length);
    const folded = await page.evaluate(() => {
      const box = document.querySelector(".states-box");
      const t = document.querySelector(".states-toggle");
      const r = t ? t.getBoundingClientRect() : null;
      return { open: !!(box && box.open), toggle: t ? getComputedStyle(t).display : null,
               label: t ? t.textContent.trim() : null, h: r ? Math.round(r.height) : 0 };
    });
    check("on a phone the state list starts folded",
      !folded.open && folded.toggle !== "none" && (await shown()) === 0, JSON.stringify(folded));
    check("the fold's toggle says what it holds and is a full-size target",
      folded.label === "All 50 states and DC" && folded.h >= 44, JSON.stringify(folded));
    await page.click(".states-toggle");
    check("one tap on the toggle opens all 51 rows", (await shown()) === 51, `${await shown()} row(s) shown`);
    // Turning a phone or widening a window past the fold's width must not
    // leave the list shut with its toggle hidden — that would be a list
    // nobody can open.
    await page.click(".states-toggle");
    await page.setViewportSize({ width: 1024, height: 844 });
    await page.waitForTimeout(100);
    check("widening a folded page opens the list again", (await shown()) === 51, `${await shown()} row(s) shown`);
    await ctx.close();
  }

  // --- 1h-bis. the question tiles fold, and one tap opens one --------------
  //
  // The questions are tiles that open to their places (2026-10-21), and they
  // follow the state list's rule: they SHIP open and a script folds them, so a
  // page whose script failed shows every link rather than tiles that hide
  // them. The shipped half is read off the page as served, before any script
  // runs; the folded half in the browser, on every width, since unlike the
  // state list the tiles fold on a computer too.
  {
    const raw = await (await fetch(BASE + "/")).text();
    const tags = raw.match(/<details class="ask"[^>]*>/g) || [];
    check("every question tile ships open, for a page with no script",
      tags.length > 3 && tags.every((t) => /\sopen>$/.test(t)), `${tags.length} tile(s)`);
    const ctx = await browser.newContext({ serviceWorkers: "block" });
    const page = await ctx.newPage();
    await page.goto(BASE + "/", { waitUntil: "domcontentloaded" });
    const shownChips = () => page.evaluate(() =>
      [...document.querySelectorAll(".ask-chips a")].filter((a) => a.checkVisibility()).length);
    const open = await page.evaluate(() =>
      [...document.querySelectorAll("details.ask")].map((d) => d.open));
    check("the question tiles start folded, with no place showing",
      open.length === tags.length && open.every((o) => !o) && (await shownChips()) === 0,
      JSON.stringify(open) + `, ${await shownChips()} place(s) showing`);
    const inFirst = await page.evaluate(() =>
      document.querySelector("details.ask").querySelectorAll(".ask-chips a").length);
    await page.click("details.ask > summary");
    check("one tap opens that tile's places and no other's",
      inFirst > 0 && (await shownChips()) === inFirst, `${await shownChips()} showing, ${inFirst} in the tile`);
    await ctx.close();
  }

  // --- 1h-ter. the next election, named by the reader's clock ---------------
  //
  // A line under the address box in the 60 days before an election the
  // calendar marks for the front page, and a note on the results tile naming
  // the next election until its day has passed
  // (scripts/build_election_notices.py). The page is the
  // same file every day, so both SHIP hidden and a script shows them by the
  // reader's own date in the election's time zone; with no script, or outside
  // the dates, the page reads as it did before there was a notice. The dates
  // are read off the page rather than written here, and "today" is stood in
  // for at the one call the script makes, so this holds whatever the calendar
  // names and on whatever day it runs. A calendar with nothing ahead ships no
  // line and no note, and that is held as their absence.
  {
    const raw = await (await fetch(BASE + "/")).text();
    const shipped = [...raw.matchAll(/<(p|span)\b[^>]*\bdata-election-notice\b[^>]*>/g)].map((m) => m[0]);
    const shippedItems = [...raw.matchAll(/<span\b[^>]*\bdata-date="[^"]*"[^>]*>/g)].map((m) => m[0]);
    check("every election notice on the front page ships hidden, for a page with no script",
      shipped.every((t) => /\shidden>$/.test(t)) && shippedItems.every((t) => /\shidden>$/.test(t)),
      `${shipped.length} notice(s), ${shippedItems.length} election(s)`);
    const day = (iso, n) => {
      const p = iso.split("-").map(Number);
      return new Date(Date.UTC(p[0], p[1] - 1, p[2] + n)).toISOString().slice(0, 10);
    };
    // The front page as a reader sees it on `today` in the election's zone.
    const on = async (today, viewport) => {
      const ctx = await browser.newContext({ serviceWorkers: "block", ...(viewport ? { viewport } : {}) });
      await ctx.addInitScript((t) => {
        const real = Date.prototype.toLocaleDateString;
        Date.prototype.toLocaleDateString = function (locale, opts) {
          if (locale === "en-CA" && opts && opts.timeZone) return t;
          return real.apply(this, arguments);
        };
      }, today);
      const page = await ctx.newPage();
      await page.goto(BASE + "/", { waitUntil: "domcontentloaded" });
      const seen = await page.evaluate(() => {
        const vis = (el) => !!el && el.checkVisibility();
        const attrs = (el) => ({
          from: el.getAttribute("data-from"), date: el.getAttribute("data-date"),
          until: el.getAttribute("data-until"), tz: el.getAttribute("data-tz"),
          shown: vis(el), text: el.textContent.trim(),
          href: (el.querySelector("a") || {}).href || null,
        });
        const line = document.getElementById("election-line");
        const card = document.querySelector(".search-card");
        const note = document.querySelector(".ask-next");
        return {
          line: line ? {
            shown: vis(line),
            items: [...line.querySelectorAll("[data-date]")].map(attrs),
            under: !!card && line.getBoundingClientRect().top >= card.getBoundingClientRect().bottom,
            fits: line.getBoundingClientRect().right <= document.documentElement.clientWidth,
          } : null,
          note: note ? {
            shown: vis(note),
            items: [...note.querySelectorAll("[data-date]")].map(attrs),
            tile: note.closest("details.ask").querySelector("h3").textContent.trim(),
            text: note.textContent.trim(),
          } : null,
          wide: document.documentElement.scrollWidth > document.documentElement.clientWidth,
        };
      });
      await ctx.close();
      return seen;
    };
    // Long before any election the calendar could name: the line is not
    // showing (the tile's note has no first day, so it is), and the dates are
    // read from here.
    const quiet = await on("2001-01-01");
    const lineItems = quiet.line ? quiet.line.items : [];
    const noteItems = quiet.note ? quiet.note.items : [];
    check("years before any election, the front page carries no election line",
      (!quiet.line || !quiet.line.shown) && lineItems.every((i) => !i.shown),
      JSON.stringify({ line: quiet.line && quiet.line.shown }));
    if (!lineItems.length) {
      check("the calendar marks no election for the front page, so it ships no line",
        !quiet.line, quiet.line ? "a line with no election in it" : "no line");
    } else {
      const e = lineItems[0];
      const before = await on(day(e.from, -1));
      const first = await on(e.from);
      const phone = await on(e.from, { width: 390, height: 844 });
      const last = await on(e.until);
      const after = await on(day(e.until, 1));
      check("the election line stays hidden the day before its 60 days begin",
        !before.line.shown && !before.line.items[0].shown, `${day(e.from, -1)}, from ${e.from}`);
      const span = (Date.parse(e.date) - Date.parse(e.from)) / 86400000;
      check("it shows from 60 days before election day, under the address box, naming the day",
        first.line.shown && first.line.items[0].shown && first.line.under && span === 60 &&
          /\b\d{4}\b/.test(first.line.items[0].text),
        JSON.stringify({ on: e.from, days: span, under: first.line.under, text: first.line.items[0].text.slice(0, 90) }));
      const linked = first.line.items[0].href;
      const answer = linked ? await fetch(linked).then((r) => r.status, () => 0) : 0;
      check("its link opens a page this site serves",
        !!linked && linked.indexOf(BASE + "/") === 0 && answer === 200, `${linked} -> ${answer}`);
      check("on a phone it shows under the address box without widening the page",
        phone.line.shown && phone.line.under && phone.line.fits && !phone.wide,
        JSON.stringify({ under: phone.line.under, fits: phone.line.fits, wide: phone.wide }));
      // the day after, the line shows only if another election's item does
      // (a runoff's, which starts that day: 2026-11-17)
      check("it still shows on its last day and is gone the day after",
        last.line.shown && last.line.items[0].shown && !after.line.items[0].shown &&
          after.line.shown === after.line.items.some((i) => i.shown),
        `last ${e.until}: ${last.line.shown}; next day: ${after.line.shown}`);
      // An election that follows another (a runoff, `after` in the calendar)
      // starts the day after that one rather than 60 days before its own.
      const following = lineItems.filter((i, k) => k > 0 && day(i.date, -60) !== i.from);
      for (const f of following) {
        const at = lineItems.indexOf(f);
        const eve = await on(day(f.from, -1));
        const start = await on(f.from);
        const firstRound = lineItems.find((i) => day(i.date, 1) === f.from);
        check("an election that follows another shows from the day after that one, and not the day before",
          !!firstRound && !eve.line.items[at].shown && start.line.shown && start.line.items[at].shown &&
            !start.line.items[lineItems.indexOf(firstRound)].shown,
          JSON.stringify({ from: f.from, date: f.date, eve: eve.line.items[at].shown, start: start.line.items[at].shown }));
      }
    }
    if (!noteItems.length) {
      check("the calendar names no election ahead, so the results tile carries no note",
        !quiet.note, quiet.note ? "a note with no election in it" : "no note");
    } else {
      const n = noteItems[0];
      const during = await on(n.date);
      const after = await on(day(n.until, 1));
      check("the results tile names the next election until its day has passed, and only one",
        during.note.shown && during.note.items.filter((i) => i.shown).length === 1 &&
          during.note.items[0].shown && /vote/i.test(during.note.tile) &&
          !after.note.items[0].shown &&
          (after.note.shown ? after.note.items.filter((i) => i.shown).length === 1 : true),
        JSON.stringify({ tile: during.note.tile, text: during.note.text, after: after.note.text && after.note.shown }));
    }
  }

  // --- 1i. the worked example: six places, and who represents each --------
  //
  // Beside the address box since 2026-10-21: a place, the offices that answer
  // there and the people who hold them, with a button for each of six places
  // and a different place first on each visit. The districts are measured by
  // the generator from the boundary files the map draws (place_cards) and held
  // there by build_landing_page.py --check; the names are read by the page's
  // own script, when it shows a place, from the rosters the map's cards read
  // (EXAMPLE_SCRIPT), so they are held HERE: in every place, each card names
  // what its roster says for its seat, by the rule the officeholder tables
  // print by. Also held: the example beside the box on a computer and after it
  // on a phone, each card in its layer's map colour in both themes, each place's
  // link opening the app its names come from at a point with layers on and
  // keeping that point when followed, one place on view at a time with its
  // button pressed, a visit starting on the place after the last visit's (and on
  // some place when none is kept or storage is blocked), a press counted once as
  // example-place/<place> and nothing counted on load, Chicago alone with no
  // buttons and no name lines when there is no script, and a roster that fails
  // to load saying so on its own card only.
  const PLACE_KEY = (/\bvar PLACE_KEY = "([^"]+)"/.exec(
    readFileSync(join(HERE, "..", "index.html"), "utf8")) || [])[1];
  // The place on view, once its names have filled in.
  const exampleNamed = (place) => {
    const shown = [...document.querySelectorAll(".ex-panel")].filter((p) => !p.hidden);
    if (shown.length !== 1 || (place && shown[0].getAttribute("data-place") !== place)) return false;
    const lines = [...shown[0].querySelectorAll(".ex-card .ex-name")];
    return lines.length > 0 && lines.every((l) => !l.hidden && l.textContent.trim());
  };
  const exampleState = () => {
    const text = (el) => (el?.textContent || "").trim();
    const shown = [...document.querySelectorAll(".ex-panel")].filter((p) => !p.hidden);
    return {
      shown: shown.length === 1 ? shown[0].getAttribute("data-place") : `${shown.length} panels`,
      picker: !!document.querySelector(".ex-pick")?.checkVisibility(),
      buttons: [...document.querySelectorAll(".ex-pick button")].map((b) => ({
        place: b.getAttribute("data-place"), pressed: b.getAttribute("aria-pressed"),
        controls: b.getAttribute("aria-controls") })),
      panels: [...document.querySelectorAll(".ex-panel")].map((p) => ({
        place: p.getAttribute("data-place"), id: p.id, heading: text(p.querySelector(".ex-place")),
        link: p.querySelector("a.ex-open")?.href || null,
        linkShown: !!p.querySelector("a.ex-open")?.checkVisibility(),
        cards: [...p.querySelectorAll(".ex-card")].map((li) => ({
          body: text(li.querySelector(".ex-body")),
          name: text(li.querySelector(".ex-name")),
          nameShown: li.querySelector(".ex-name")?.checkVisibility() ?? false,
          pill: text(li.querySelector(".ex-pill")),
          roster: li.getAttribute("data-roster"),
          seat: li.getAttribute("data-seat"),
          lc: getComputedStyle(li).getPropertyValue("--lc").trim().toUpperCase(),
          light: li.style.getPropertyValue("--lc-l").trim().toUpperCase(),
          dark: li.style.getPropertyValue("--lc-d").trim().toUpperCase(),
        })),
      })),
    };
  };
  // The page's rule, restated so the page is held to it: follow the seat's
  // path into the roster; each member there is a name, or a vacant seat, or
  // nothing (no record, a withheld one, or one whose number and letter differ
  // from the district the card shows); a seat names every member, then how
  // many of its seats are vacant, and with no member it is "Vacant" or "Not
  // listed".
  const seatSays = (roster, seatJson, pill) => {
    let seat = roster;
    for (const k of JSON.parse(seatJson)) {
      seat = seat && typeof seat === "object" && Object.prototype.hasOwnProperty.call(seat, k) ? seat[k] : null;
    }
    const member = (rec) => {
      if (!rec || typeof rec !== "object" || rec.withheld) return null;
      if (rec.subDistrict && pill !== "District " + rec.subDistrict) return null;
      const n = typeof rec.name === "string" ? rec.name.trim() : "";
      if (n && n.toUpperCase() !== "VACANT") return n;
      return rec.vacant || n ? "" : null;
    };
    const names = [];
    let vacant = 0;
    for (const rec of Array.isArray(seat) ? seat : [seat]) {
      const n = member(rec);
      if (n) names.push(n);
      else if (n === "") vacant++;
    }
    if (!names.length) return vacant ? "Vacant" : "Not listed";
    if (vacant) names.push(vacant === 1 ? "a vacant seat" : `${vacant} vacant seats`);
    return names.length === 1 ? names[0] : names.slice(0, -1).join(", ") + " and " + names[names.length - 1];
  };
  const rosterFiles = new Map();
  const rosterSaid = (c) => {
    try {
      if (!rosterFiles.has(c.roster)) {
        rosterFiles.set(c.roster, JSON.parse(readFileSync(join(HERE, "..", c.roster), "utf8")));
      }
      return seatSays(rosterFiles.get(c.roster), c.seat, c.pill);
    } catch (e) {
      return `(${c.roster}: ${e.message})`;
    }
  };
  // A page on the example's own origin, with the counter stubbed: each count
  // the page hands it is recorded in `counted`, and nothing reaches GoatCounter.
  async function examplePage(opts, counted) {
    const ctx = await browser.newContext({ ...opts, serviceWorkers: "block" });
    const page = await ctx.newPage();
    await page.route("**/gc.zgo.at/**", (r) => r.fulfill({ status: 200, contentType: "application/javascript", body: "" }));
    if (counted) {
      await page.exposeFunction("__gcCount", actionsInto(counted));
      await page.addInitScript(() => {
        window.goatcounter = { count: (vars) => { if (vars && vars.event) window.__gcCount(vars.path); } };
      });
    }
    return { ctx, page };
  }
  // The last visit's place, as a reader's browser would hold it, set from a
  // page on the same origin before the front page opens.
  async function keepPlace(page, place) {
    await page.goto(BASE + "/robots.txt", { waitUntil: "domcontentloaded" });
    await page.evaluate(([k, v]) => localStorage.setItem(k, v), [PLACE_KEY, place]);
  }
  async function openExample(page) {
    await page.goto(BASE + "/", { waitUntil: "domcontentloaded" });
    await page.evaluate(() => document.fonts.ready);
    await page.waitForFunction(exampleNamed, null, { timeout: 10000 }).catch(() => {});
  }
  async function showPlace(page, place) {
    await page.click(`.ex-pick button[data-place="${place}"]`);
    await page.waitForFunction(exampleNamed, place, { timeout: 10000 }).catch(() => {});
  }
  check("the front page's script names the key it keeps the last place under", !!PLACE_KEY, String(PLACE_KEY));
  {
    // On a computer: every place, pressed in turn, with the counter stubbed.
    const counted = [];
    const { ctx, page } = await examplePage({ viewport: { width: 1280, height: 800 }, colorScheme: "light" }, counted);
    await openExample(page);
    const first = await page.evaluate(exampleState);
    const layout = await page.evaluate(() => {
      const a = document.querySelector(".example")?.getBoundingClientRect();
      const s = document.querySelector(".search-card")?.getBoundingClientRect();
      return { beside: !!(a && s && a.left >= s.right && a.top < s.bottom) };
    });
    await page.waitForTimeout(300);
    const onLoad = counted.slice();
    const order = first.buttons.map((b) => b.place);
    check("the example has a button for each of its places, in the order of their panels",
      order.length >= 2 && order.join() === first.panels.map((p) => p.place).join() &&
        first.buttons.every((b) => b.controls === "ex-" + b.place) &&
        first.panels.every((p) => p.id === "ex-" + p.place),
      JSON.stringify({ buttons: first.buttons, panels: first.panels.map((p) => [p.place, p.id]) }));
    check("with the script, the buttons show and one place is on view, its button pressed",
      first.picker && order.includes(first.shown) &&
        first.buttons.every((b) => b.pressed === String(b.place === first.shown)),
      JSON.stringify({ picker: first.picker, shown: first.shown, buttons: first.buttons }));
    check("on a computer the example sits beside the address box", layout.beside, JSON.stringify(layout));
    check("opening the page counts nothing for the example", onLoad.length === 0, JSON.stringify(onLoad));
    const pressed = [];
    const views = {};
    for (const place of order) {
      if (place === first.shown) continue;
      await showPlace(page, place);
      pressed.push(place);
      const now = await page.evaluate(exampleState);
      views[place] = { shown: now.shown, buttons: now.buttons.map((b) => [b.place, b.pressed]) };
    }
    // a press of the button already pressed changes nothing and counts nothing
    const before = await page.evaluate(exampleState);
    await page.click(`.ex-pick button[data-place="${before.shown}"]`);
    await page.waitForTimeout(400);
    const after = await page.evaluate(exampleState);
    check("each button shows its own place, alone, and presses only itself",
      pressed.length === order.length - 1 && pressed.every((p) => views[p].shown === p &&
        views[p].buttons.every(([b, s]) => s === String(b === p))),
      JSON.stringify(views));
    check("each press is counted once as example-place/<place>, and a press of the pressed button not at all",
      counted.join() === pressed.map((p) => "example-place/" + p).join() && after.shown === before.shown,
      JSON.stringify({ counted, pressed, again: after.shown }));
    // Every place has now been on view, so every card has its name.
    const cards = after.panels.flatMap((p) => p.cards.map((c) => ({ place: p.place, ...c })));
    check("every place names a person or a vacant seat or says Not listed on every card, under a body and a district",
      after.panels.length === order.length && after.panels.every((p) => p.cards.length >= 3 && p.heading) &&
        cards.every((c) => c.body && c.name && c.pill),
      JSON.stringify(after.panels.map((p) => [p.place, p.cards.map((c) => [c.body, c.name, c.pill])])));
    check("each example card names what its roster says for its seat, in every place",
      cards.length > 0 && cards.every((c) => c.name === rosterSaid(c)),
      JSON.stringify(cards.filter((c) => c.name !== rosterSaid(c))
        .map((c) => [c.place, c.roster, c.seat, c.name, rosterSaid(c)])));
    check("each example card takes its layer's map colour in light",
      cards.every((c) => /^#[0-9A-F]{6}$/.test(c.light) && c.lc === c.light),
      JSON.stringify(cards.map((c) => [c.place, c.lc, c.light])));
    // A link opens an app with its point and its layers in the short form the
    // apps write, and it is the app whose rosters the place's names come from.
    const apps = FLEET.map((m) => m.url);
    check("every place's link opens the app its names come from, at a point with layers on",
      after.panels.every((p) => !!p.link && apps.some((u) => p.link.startsWith(u + "#")) &&
        /#p=-?\d+(\.\d+)?,-?\d+(\.\d+)?&l=[a-z][a-z0-9]*(,[a-z][a-z0-9]*)*$/.test(p.link) &&
        p.cards.every((c) => p.link.includes("/" + c.roster.split("/")[0] + "/#"))),
      JSON.stringify(after.panels.map((p) => [p.place, p.link])));
    await ctx.close();
  }
  {
    // On a phone, and in the dark.
    const phone = await examplePage({ viewport: { width: 390, height: 664 }, colorScheme: "light" });
    await openExample(phone.page);
    const got = await phone.page.evaluate(() => {
      const a = document.querySelector(".example")?.getBoundingClientRect();
      const s = document.querySelector(".search-card")?.getBoundingClientRect();
      return {
        shown: !!document.querySelector(".example")?.checkVisibility(),
        after: !!(a && s && a.top >= s.bottom && a.left < s.right),
        sideways: document.documentElement.scrollWidth > innerWidth,
      };
    });
    await phone.ctx.close();
    check("on a phone the example comes after the address box, with no sideways scroll",
      got.shown && got.after && !got.sideways, JSON.stringify(got));
    const dark = await examplePage({ viewport: { width: 1280, height: 800 }, colorScheme: "dark" });
    await openExample(dark.page);
    const night = await dark.page.evaluate(exampleState);
    await dark.ctx.close();
    const nightCards = night.panels.flatMap((p) => p.cards.map((c) => ({ place: p.place, ...c })));
    check("each example card takes its layer's map colour in dark",
      nightCards.length > 0 && nightCards.every((c) => /^#[0-9A-F]{6}$/.test(c.dark) && c.lc === c.dark),
      JSON.stringify(nightCards.map((c) => [c.place, c.lc, c.dark])));
  }
  {
    // A visit starts on the place after the last visit's, the last place
    // goes round to the first, and a visit keeps the place it showed.
    const { ctx, page } = await examplePage({ viewport: { width: 1280, height: 800 } });
    await openExample(page);
    const visit1 = await page.evaluate(exampleState);
    const kept1 = await page.evaluate((k) => localStorage.getItem(k), PLACE_KEY);
    await openExample(page);
    const visit2 = await page.evaluate(exampleState);
    const kept2 = await page.evaluate((k) => localStorage.getItem(k), PLACE_KEY);
    const order = visit1.buttons.map((b) => b.place);
    await keepPlace(page, order[order.length - 1]);
    await openExample(page);
    const visit3 = await page.evaluate(exampleState);
    await ctx.close();
    check("a first visit shows one of the places and keeps it",
      order.includes(visit1.shown) && kept1 === visit1.shown, JSON.stringify({ shown: visit1.shown, kept1 }));
    check("the next visit starts on the place after it, and keeps that one",
      visit2.shown === order[(order.indexOf(visit1.shown) + 1) % order.length] && kept2 === visit2.shown,
      JSON.stringify({ first: visit1.shown, next: visit2.shown, kept2 }));
    check("after the last place, a visit starts on the first", visit3.shown === order[0],
      JSON.stringify({ last: order[order.length - 1], next: visit3.shown }));
  }
  {
    // Storage the page cannot read or write still shows a place, named.
    const { ctx, page } = await examplePage({ viewport: { width: 1280, height: 800 } });
    await page.addInitScript(() => {
      Object.defineProperty(window, "localStorage", {
        configurable: true, get() { throw new DOMException("blocked", "SecurityError"); } });
    });
    await openExample(page);
    const blocked = await page.evaluate(exampleState);
    const named = await page.evaluate(exampleNamed);
    await ctx.close();
    check("with storage blocked the example still shows a place, named, and its buttons",
      blocked.picker && blocked.buttons.some((b) => b.place === blocked.shown) && named,
      JSON.stringify({ shown: blocked.shown, picker: blocked.picker, named }));
  }
  {
    // With no script: Chicago's bodies and districts and its link to the map,
    // and no buttons and no name line, empty or otherwise.
    const ctx = await browser.newContext({ javaScriptEnabled: false, serviceWorkers: "block" });
    const page = await ctx.newPage();
    await page.goto(BASE + "/", { waitUntil: "domcontentloaded" });
    const bare = await page.evaluate(exampleState);
    await ctx.close();
    const on = bare.panels.filter((p) => p.linkShown);
    check("with no script the example shows Chicago's bodies, districts and map link, and no buttons or name lines",
      !bare.picker && bare.shown === "chicago" && on.length === 1 && on[0].place === "chicago" &&
        on[0].cards.length >= 3 && on[0].cards.every((c) => c.body && c.pill && !c.nameShown),
      JSON.stringify({ picker: bare.picker, shown: bare.shown, on: on.map((p) => p.place) }));
  }
  {
    // A roster that fails to load says so on its own card, and the place's
    // other cards still name their seats. The last place is kept, so the
    // visit starts on the first, Chicago.
    const { ctx, page } = await examplePage({ viewport: { width: 1280, height: 800 } });
    const state = await (async () => {
      await page.goto(BASE + "/", { waitUntil: "domcontentloaded" });
      return page.evaluate(exampleState);
    })();
    const order = state.buttons.map((b) => b.place);
    const firstPanel = state.panels.find((p) => p.place === order[0]);
    const failing = firstPanel?.cards[0]?.roster;
    if (failing) {
      await page.route((u) => u.pathname === "/" + failing,
        (r) => r.fulfill({ status: 404, contentType: "text/plain", body: "not found" }));
    }
    await keepPlace(page, order[order.length - 1]);
    await openExample(page);
    const got = await page.evaluate(exampleState);
    await ctx.close();
    const panel = got.panels.find((p) => p.place === got.shown);
    check("a roster that fails to load says so on its own card only",
      !!failing && got.shown === order[0] && !!panel && panel.cards.length === firstPanel.cards.length &&
        panel.cards.every((c) => c.roster === failing ? c.name === "Name didn't load" : c.name === rosterSaid(c)),
      JSON.stringify({ failing, shown: got.shown, cards: panel && panel.cards.map((c) => [c.roster, c.name]) }));
  }
  {
    // Followed, a place's link keeps its point. The place is one other than
    // the first, and the instances are stubbed, so a wrong route shows as a
    // wrong URL rather than as a failed navigation that leaves the page on /
    // and reads like a right one.
    const { ctx, page } = await examplePage({ viewport: { width: 1280, height: 800 } });
    await stubInstances(page);
    await openExample(page);
    const state = await page.evaluate(exampleState);
    const place = state.buttons[state.buttons.length - 1]?.place;
    if (place && state.shown !== place) await showPlace(page, place);
    const want = await page.getAttribute(`#ex-${place} a.ex-open`, "href");
    await page.click(`#ex-${place} a.ex-open`);
    await page.waitForURL((u) => u.pathname !== "/", { timeout: 10000, waitUntil: "commit" }).catch(() => {});
    check("following a place's link opens that place's app with its point and layers",
      !!want && page.url() === want, `${page.url()} vs ${want}`);
    await ctx.close();
  }

  // --- 2-4. old app links forward, carrying query AND hash ----------------
  //
  // /il/ IS STUBBED, and that is the point of this block. The guard's whole job
  // is to hand the instance the exact query+hash it was given; what the app then
  // does with that hash is the app's business, and it does plenty — booting, it
  // calls syncUrlHash() and rewrites location.hash into its own canonical form
  // (5-decimal coordinates, an appended &zoom=). Asserting the post-boot URL
  // therefore tests the APP's normalisation, not the guard.
  //
  // The first draft did exactly that and passed locally for the worst possible
  // reason: the sandbox cannot reach the Leaflet CDN, so the app never booted,
  // never rewrote the hash, and the byte comparison held. CI reached the CDN,
  // the app booted, and two checks failed on a guard that was working perfectly.
  // Stubbing the destination removes both the app and the network from the
  // measurement, so this asserts one thing and asserts it the same way
  // everywhere.
  for (const [name, query, hash] of [
    ["permalink", "", "#point=41.88250,-87.62850&layers=ward,school-board"],
    ["embed url", "?utm_source=embed&utm_medium=iframe", "#point=41.99,-87.66"],
    ["share link", "?utm_source=share&utm_medium=link", "#point=41.9,-87.6"],
    ["bare campaign tag", "?utm_source=share&utm_medium=link", ""],
  ]) {
    const ctx = await browser.newContext({ serviceWorkers: "block" });
    const page = await ctx.newPage();
    await page.route("**/il/**", (r) =>
      r.fulfill({ status: 200, contentType: "text/html", body: "<!doctype html><title>il stub</title>" }));
    await page.goto(BASE + "/" + query + hash, { waitUntil: "domcontentloaded" });
    await page.waitForTimeout(400);
    const u = new URL(page.url());
    // Assert the stub actually served, never assume it: if the route pattern
    // stopped matching, the REAL app would load and rewrite the hash, and this
    // block would quietly go back to testing the app's normalisation.
    const title = await page.title();
    check(`${name} lands on the stub (not the live app)`, title === "il stub", title);
    check(`${name} forwards to /il/`, u.pathname === "/il/", page.url());
    check(`${name} keeps its query verbatim`, u.search === query, JSON.stringify(u.search));
    check(`${name} keeps its hash verbatim`, u.hash === hash, JSON.stringify(u.hash));
    await ctx.close();
  }

  // --- 5. an UNRELATED query must NOT forward (it is not an app link) ------
  {
    const ctx = await browser.newContext({ serviceWorkers: "block" });
    const page = await ctx.newPage();
    await page.goto(BASE + "/?utm_source=newsletter", { waitUntil: "domcontentloaded" });
    await page.waitForTimeout(500);
    check("an unrelated campaign query stays on the landing page",
      new URL(page.url()).pathname === "/", page.url());
    await ctx.close();
  }

  // --- 6. no console errors on the landing page ---------------------------
  {
    const ctx = await browser.newContext({ serviceWorkers: "block" });
    const page = await ctx.newPage();
    const errs = [];
    // Ignore network unreachability, the same way all three instance smoke tests do.
    // This page carried no external script at all until it took the fleet's GoatCounter
    // tag, so the check could afford to be absolute; now gc.zgo.at is a third-party host
    // that is unroutable from the sandbox and can be slow or down in CI. A failed request
    // to it says nothing about whether the page boots — which is what this check is for.
    // An *app* JS error still surfaces, via pageerror below and any non-network console error.
    page.on("console", (m) => {
      if (m.type() !== "error") return;
      const t = m.text();
      if (/Failed to load resource|net::ERR|gc\.zgo\.at|googletagmanager/i.test(t)) return;
      errs.push(t);
    });
    page.on("pageerror", (e) => errs.push(String(e)));
    // `domcontentloaded`, NOT `load`, AND THE DIFFERENCE IS MEASURED. The filter
    // above says a failed request to gc.zgo.at must not fail this check — and
    // `load` waits for that request to settle, so a run where the host HANGS
    // rather than refusing dies at `page.goto: Timeout 30000ms exceeded` before
    // the filter is ever consulted. The check asserted the opposite of what its
    // own comment promised. Measured on 2026-09-06 by routing gc.zgo.at to a
    // handler that never responds: `load` threw at 30,003 ms, this passed in
    // 19 ms. Sandboxes where the host is simply unroutable fail FAST and never
    // see it, which is why CI found it and a local run did not.
    //
    // Nothing is lost: `pageerror` and non-network console errors — the app JS
    // failures this exists to catch — fire during parse and execution, and the
    // 500 ms settle below still gives late ones time to arrive.
    //
    // CORRECTED 2026-09-15: this used to end "the landing page is the only root
    // page carrying that tag, so privacy.html and coverage-map.html deliberately
    // keep `load`". privacy.html carries it now — 191 pages gained the counter
    // that day — and its check failed on the sandbox's cert interception within
    // the hour. coverage-map.html still keeps `load`: it is the one root page
    // deliberately uncounted, recorded in validate_analytics.NO_COUNTER.
    await page.goto(BASE + "/", { waitUntil: "domcontentloaded" });
    await page.waitForTimeout(500);
    check("landing page boots with no console errors", errs.length === 0, errs.slice(0, 2).join(" | "));
    await ctx.close();
  }
  // --- 7. the fleet privacy page ------------------------------------------
  //
  // Generated and drift-checked by build_privacy_page.py, which proves the page
  // matches what the apps do. As with the landing page, that cannot prove it
  // WORKS, and two things here are invisible to a diff.
  //
  // The first is the theme boot. This page is reached FROM an app that has a
  // dark toggle, and it applies the stored choice in <head> before first paint;
  // a reader who picked dark must not be handed a white flash. Nothing in a
  // diff can tell you whether that ran.
  //
  // The second is the reachability of the link itself. The page moved from
  // il/privacy.html to the root, which turned every in-app link into a `../`
  // hop — from il/, ny/ and ca/ alike, and from five sub-pages that had never
  // carried one. A wrong number of dots is a 404 that no gate here would
  // otherwise see: validate_card_links.py probes ABSOLUTE urls, so a relative
  // href is not its subject at all.
  for (const scheme of ["light", "dark"]) {
    const ctx = await browser.newContext({ serviceWorkers: "block", colorScheme: scheme });
    const page = await ctx.newPage();
    const errs = [];
    // The same filter and the same `domcontentloaded` as the landing page's own
    // check above, for the same reason and as of 2026-09-15: this page carries
    // the fleet's GoatCounter tag now. gc.zgo.at is a third-party host that is
    // unroutable from the sandbox and can hang in CI, and a failed request to it
    // says nothing about whether the page boots. An app JS error still surfaces
    // through pageerror and any non-network console error.
    page.on("console", (m) => {
      if (m.type() !== "error") return;
      const t = m.text();
      if (/Failed to load resource|net::ERR|gc\.zgo\.at|googletagmanager/i.test(t)) return;
      errs.push(t);
    });
    page.on("pageerror", (e) => errs.push(String(e)));
    const resp = await page.goto(BASE + "/privacy.html", { waitUntil: "domcontentloaded" });
    check(`privacy page loads (${scheme})`, resp.status() === 200, `HTTP ${resp.status()}`);
    check(`privacy page has no console errors (${scheme})`, errs.length === 0,
      errs.slice(0, 2).join(" | "));

    // The ground must follow the scheme. A page whose only dark rule lived in a
    // media query, or whose body had no explicit background, would pass a diff
    // and read as a white sheet in a dark client.
    const bg = await page.evaluate(() => getComputedStyle(document.body).backgroundColor);
    const lum = (s) => { const [r, g, b] = s.match(/\d+/g).map(Number); return 0.2126 * r + 0.7152 * g + 0.0722 * b; };
    check(`privacy page paints a ${scheme} ground`, (lum(bg) < 90) === (scheme === "dark"), bg);

    // One row per app, read from the manifest rather than counted by hand: a
    // new instance that never reached the privacy table is the failure this
    // catches, and it is exactly the shape of the bug this page was built to
    // end (an app with no privacy page of its own).
    const appRows = await page.evaluate(() =>
      Array.from(document.querySelectorAll("table")[0].querySelectorAll("tbody tr"))
        .map((r) => r.querySelector("th").innerText.split("\n")[1]));
    for (const tag of TAGS) {
      check(`privacy table has a row for /${tag}/`, appRows.includes(`/${tag}/`), appRows.join(" "));
    }
    await ctx.close();
  }

  // A dark choice made in an app must survive the hop to this page.
  {
    const ctx = await browser.newContext({ serviceWorkers: "block", colorScheme: "light" });
    await ctx.addInitScript(() => {
      try { localStorage.setItem("districtry-theme", "dark"); } catch (e) { /* private mode */ }
    });
    const page = await ctx.newPage();
    await page.goto(BASE + "/privacy.html", { waitUntil: "domcontentloaded" });
    const attr = await page.evaluate(() => document.documentElement.getAttribute("data-theme"));
    const bg = await page.evaluate(() => getComputedStyle(document.body).backgroundColor);
    check("a dark choice made in an app carries to the privacy page",
      attr === "dark" && /rgb\(2?\d, /.test(bg), `data-theme=${attr} bg=${bg}`);
    await ctx.close();
  }

  // --- 8. every app links the privacy page, and the link resolves ----------
  {
    const ctx = await browser.newContext({ serviceWorkers: "block" });
    const page = await ctx.newPage();
    for (const where of ["/", ...TAGS.map((t) => `/${t}/`)]) {
      await page.goto(BASE + where, { waitUntil: "domcontentloaded" });
      const href = await page.evaluate(() => {
        const a = Array.from(document.querySelectorAll("a[href]"))
          .find((x) => /privacy\.html$/.test(x.getAttribute("href")));
        return a ? a.href : null;
      });
      check(`${where} links the privacy page`, href !== null, String(href));
      if (!href) continue;
      const r = await page.request.get(href);
      check(`${where}'s privacy link resolves`, r.status() === 200,
        `${href} -> HTTP ${r.status()}`);
      // The same pages carry the ONE install manifest, at the root. A page
      // still pointing at a per-state copy would install a second districtry
      // beside the first; build_manifests.py --check reads the markup, and
      // this reads where the browser actually resolves it.
      const manifestHref = await page.evaluate(() => {
        const l = document.querySelector('link[rel="manifest"]');
        return l ? l.href : null;
      });
      check(`${where} links the one root manifest`,
        manifestHref === new URL("/manifest.webmanifest", BASE).href, String(manifestHref));
    }
    await ctx.close();
  }

  // --- 9. the installed app opens the state the reader used last ------------
  //
  // The manifest's start_url is the launcher at /app/, which reads the tag
  // every app writes under districtry-last-app and goes there. Nothing else
  // ever opens /app/ — only an installed copy does — so a launcher sending
  // readers to the wrong place would be found on a reader's phone and nowhere
  // else. Every instance page is STUBBED, as in 1c, so what is measured is
  // where the launcher goes, and a wrong destination shows as a wrong URL
  // rather than as an app that failed to boot. A stored value that is not a
  // plain two-letter tag must open the front page, never a path built from it.
  {
    const ctx = await browser.newContext({ serviceWorkers: "block" });
    const page = await ctx.newPage();
    const manifest = await page.request.get(BASE + "/manifest.webmanifest")
      .then((r) => r.json()).catch(() => null);
    check("the root manifest is one app, opened at the launcher",
      !!manifest && manifest.id === "/" && manifest.scope === "/" &&
        manifest.start_url === "/app/" && manifest.display === "standalone" &&
        manifest.name === "districtry",
      JSON.stringify(manifest && { id: manifest.id, name: manifest.name, scope: manifest.scope,
        start_url: manifest.start_url, display: manifest.display }));
    // The address is the launcher's FULL one: the Google Play app copies it as
    // written, and Chrome drops a share whose address names no site.
    const st = manifest && manifest.share_target;
    check("the manifest puts the app in the Share menu, sending title, text and url to the launcher's full address by GET",
      !!st && st.action === `https://${SITE_HOST}/app/` && st.method === "GET" && !st.enctype &&
        JSON.stringify(st.params) === JSON.stringify({ title: "title", text: "text", url: "url" }),
      JSON.stringify(st));
    // The long-press shortcuts open the launcher's FULL address with their
    // action in the hash, each with a 192px icon the browser can fetch: the
    // Google Play app is built from these entries, and Bubblewrap drops a
    // shortcut whose icon is smaller than 96px or not an "any" icon.
    const sc = (manifest && manifest.shortcuts) || [];
    check("the manifest's two long-press shortcuts open the launcher's full address with their action in the hash",
      sc.length === 2 && sc[0].url === `https://${SITE_HOST}/app/#locate` &&
        sc[1].url === `https://${SITE_HOST}/app/#feedback` &&
        sc.every((s) => s.name && s.short_name && s.short_name.length <= 12 &&
          Array.isArray(s.icons) && s.icons.length === 1 && s.icons[0].sizes === "192x192" &&
          s.icons[0].purpose === "any" && s.icons[0].type === "image/png"),
      JSON.stringify(sc.map((s) => ({ url: s.url, short_name: s.short_name, icons: s.icons }))));
    for (const s of sc) {
      const r = await page.request.get(new URL(s.icons[0].src, BASE + "/").href);
      check(`the ${JSON.stringify(s.short_name)} shortcut's icon is served as a PNG`,
        r.status() === 200 && /^image\/png/.test(r.headers()["content-type"] || ""),
        `${s.icons[0].src} -> HTTP ${r.status()} ${r.headers()["content-type"]}`);
    }
    await ctx.close();

    const cases = [
      { stored: TAGS.includes("wi") ? "wi" : TAGS[0], want: null },
      { stored: null, want: "/" },
      { stored: "../privacy.html", want: "/" },
    ];
    for (const c of cases) {
      const want = c.want || `/${c.stored}/`;
      const ctx2 = await browser.newContext({ serviceWorkers: "block" });
      await ctx2.addInitScript((stored) => {
        if (location.pathname !== "/app/") return;
        try {
          if (stored === null) localStorage.removeItem("districtry-last-app");
          else localStorage.setItem("districtry-last-app", stored);
        } catch (e) { /* private mode */ }
      }, c.stored);
      const p = await ctx2.newPage();
      await stubInstances(p);
      await p.route((url) => url.pathname === "/", (r) => r.fulfill({
        status: 200, contentType: "text/html", body: "<!doctype html><title>front door stub</title>",
      }));
      await p.goto(BASE + "/app/", { waitUntil: "commit" });
      await p.waitForURL((u) => u.pathname !== "/app/", { timeout: 5000, waitUntil: "commit" }).catch(() => {});
      const at = new URL(p.url()).pathname;
      check(`the launcher with ${c.stored === null ? "nothing" : JSON.stringify(c.stored)} stored opens ${want}`,
        at === want, p.url());
      await ctx2.close();
    }

    // OFFLINE, which is why the launcher has a worker of its own. The first
    // launch installs it; a later launch with no connection must still get the
    // launcher page, from that worker, or an installed districtry opens to the
    // browser's offline error before it can reach a state whose own worker
    // would have answered. Service workers are ALLOWED here and nowhere else
    // in this file.
    {
      const ctx3 = await browser.newContext({ serviceWorkers: "allow" });
      await ctx3.addInitScript(() => {
        if (location.pathname !== "/app/") return;
        try { localStorage.setItem("districtry-last-app", "il"); } catch (e) { /* private mode */ }
      });
      const p = await ctx3.newPage();
      await stubInstances(p);
      await p.goto(BASE + "/app/", { waitUntil: "commit" });
      await p.waitForURL((u) => u.pathname === "/il/", { timeout: 5000, waitUntil: "commit" }).catch(() => {});
      let stored = null;
      for (let i = 0; i < 20 && !(stored && stored.hit); i++) {
        stored = await p.evaluate(async () => {
          const keys = (await caches.keys()).filter((k) => k.indexOf("districtry-app-launch-v") === 0);
          const hit = keys.length === 1 && !!(await caches.match("/app/", { cacheName: keys[0] }));
          return { keys, hit };
        }).catch((e) => ({ error: String(e) }));
        if (!(stored && stored.hit)) await p.waitForTimeout(250);
      }
      check("the first launch stores the launcher in its own cache, and only there",
        !!stored && stored.hit === true, JSON.stringify(stored));
      await ctx3.setOffline(true);
      const resp = await p.goto(BASE + "/app/", { waitUntil: "commit" }).catch(() => null);
      check("offline, the launcher is served by its own worker",
        !!resp && resp.status() === 200 && resp.fromServiceWorker(),
        resp ? `HTTP ${resp.status()} fromServiceWorker=${resp.fromServiceWorker()}` : "no response");
      await ctx3.close();
    }
  }

  // --- 9b. a place shared into the installed app ----------------------------
  //
  // The manifest's share_target sends Android's Share menu to the launcher as
  // /app/?title=…&text=…&url=…. The launcher must hand what was shared to the
  // state used last as #q= (the hash, which never leaves the browser), or to
  // the front page when none is remembered, which searches it like a pasted
  // link; it must take the share out of its own address first, because that
  // address is the next page's referrer and the counter there reports one;
  // and its worker must answer a share from its copy and refresh that copy
  // WITHOUT the share, or every share would reach the host. Android puts the
  // link in `text`, often after the place's name and address, which is the
  // shape used here; `url` alone stands in for a browser that fills it.
  {
    const MAPLINK = "https://www.google.com/maps/place/Lambeau+Field/@44.50,-88.06,12z/data=!3m1!4b1!8m2!3d44.5013!4d-88.0622";
    const SHORT = "https://maps.app.goo.gl/AbCdEf123";
    const wi = TAGS.includes("wi") ? "wi" : TAGS[0];
    const launch = async ({ stored, query, referrer, workers }) => {
      const ctx = await browser.newContext({ serviceWorkers: workers || "block" });
      await ctx.addInitScript(({ s, r }) => {
        if (location.pathname !== "/app/") return;
        try {
          if (s === null) localStorage.removeItem("districtry-last-app");
          else localStorage.setItem("districtry-last-app", s);
        } catch (e) { /* private mode */ }
        if (r) Object.defineProperty(Document.prototype, "referrer", { get: () => r, configurable: true });
      }, { s: stored, r: referrer || null });
      const p = await ctx.newPage();
      return { ctx, p };
    };
    const landed = (p) => p.evaluate(() => ({
      path: location.pathname, search: location.search, hash: location.hash,
      referrer: document.referrer,
      mark: (function () { try { return sessionStorage.getItem("districtry-share-in"); } catch (e) { return "blocked"; } })(),
    }));
    const handed = (h) => { const m = /^#q=(.*)$/.exec(h || ""); return m ? decodeURIComponent(m[1]) : null; };

    for (const c of [
      { name: "a link Android puts in text, after the place's name and address",
        query: "?title=" + encodeURIComponent("Lambeau Field") + "&text=" +
          encodeURIComponent("Lambeau Field\n1265 Lombardi Ave, Green Bay, WI 54304\n" + SHORT),
        want: "Lambeau Field 1265 Lombardi Ave, Green Bay, WI 54304 " + SHORT },
      { name: "a link sent as url alone", query: "?url=" + encodeURIComponent(SHORT), want: SHORT },
    ]) {
      const { ctx, p } = await launch({ stored: wi });
      await stubInstances(p);
      await p.goto(BASE + "/app/" + c.query, { waitUntil: "commit" });
      await p.waitForURL((u) => u.pathname !== "/app/", { timeout: 5000, waitUntil: "commit" }).catch(() => {});
      await p.waitForLoadState("domcontentloaded").catch(() => {});
      const at = await landed(p).catch((e) => ({ error: String(e) }));
      check(`${c.name} opens /${wi}/ with the place in #q= and nothing in the query`,
        at.path === `/${wi}/` && at.search === "" && handed(at.hash) === c.want, JSON.stringify(at));
      check(`${c.name}: the page it opens is sent the launcher's address with the share taken out`,
        at.referrer === BASE + "/app/", JSON.stringify(at.referrer));
      check(`${c.name}: the map it opens finds the mark that counts a share`, at.mark === "1", JSON.stringify(at.mark));
      await ctx.close();
    }
    {
      const { ctx, p } = await launch({ stored: wi });
      await stubInstances(p);
      await p.goto(BASE + "/app/", { waitUntil: "commit" });
      await p.waitForURL((u) => u.pathname !== "/app/", { timeout: 5000, waitUntil: "commit" }).catch(() => {});
      await p.waitForLoadState("domcontentloaded").catch(() => {});
      const at = await landed(p).catch((e) => ({ error: String(e) }));
      check("an ordinary launch hands on no place and leaves no share mark",
        at.path === `/${wi}/` && at.hash === "" && at.mark === null, JSON.stringify(at));
      await ctx.close();
    }
    // A share into the Google Play app arrives with the app as the launcher's
    // referrer and no ref=play: the launcher's Play-app block marks the
    // window and the launcher passes ref=play on beside the place.
    {
      const { ctx, p } = await launch({ stored: wi, referrer: "android-app://com.districtry.app/" });
      await stubInstances(p);
      await p.goto(BASE + "/app/?text=" + encodeURIComponent(SHORT), { waitUntil: "commit" });
      await p.waitForURL((u) => u.pathname !== "/app/", { timeout: 5000, waitUntil: "commit" }).catch(() => {});
      await p.waitForLoadState("domcontentloaded").catch(() => {});
      const at = await landed(p).catch((e) => ({ error: String(e) }));
      const play = await p.evaluate(() => sessionStorage.getItem("districtry-play-app")).catch(() => null);
      check("a share into the Google Play app keeps ref=play and the window's Play mark",
        at.path === `/${wi}/` && at.search === "?ref=play" && handed(at.hash) === SHORT && play === "1",
        JSON.stringify({ at, play }));
      await ctx.close();
    }
    // No state remembered: the front page receives #q= and routes the place
    // as if the link had been pasted into its box. Its own address loses the
    // place before it searches, and the geocoder is never asked for a link.
    {
      const { ctx, p } = await launch({ stored: null });
      let photonAsked = false;
      await p.route("**/photon.komoot.io/**", (r) => { photonAsked = true; return photonStub([])(r); });
      await stubInstances(p);
      await p.goto(BASE + "/app/?text=" + encodeURIComponent("Lambeau Field " + MAPLINK), { waitUntil: "commit" });
      await p.waitForURL((u) => u.pathname === `/${wi}/`, { timeout: 10000, waitUntil: "commit" }).catch(() => {});
      check(`with no state remembered, a shared Google Maps link goes through the front page to /${wi}/`,
        new URL(p.url()).pathname === `/${wi}/` && /^#point=44\.5013\d*,-88\.0622/.test(new URL(p.url()).hash),
        p.url());
      check("a shared map link is never sent to the geocoder", !photonAsked, String(photonAsked));
      await ctx.close();
    }
    {
      const ctx = await browser.newContext({ serviceWorkers: "block" });
      const p = await ctx.newPage();
      await p.route("**/photon.komoot.io/**", photonStub([photonFeature(44.5013, -88.0622)]));
      await stubInstances(p);
      await p.goto(BASE + "/#q=" + encodeURIComponent("1265 Lombardi Ave, Green Bay, WI"), { waitUntil: "domcontentloaded" });
      const mid = await p.evaluate(() => location.hash).catch(() => "(left)");
      await addressSettled(p);
      check(`the front page searches an address handed over in #q= and opens /${wi}/`,
        new URL(p.url()).pathname === `/${wi}/`, p.url());
      check("the front page takes #q= out of its own address before it searches",
        mid === "" || mid === "(left)", JSON.stringify(mid));
      await ctx.close();
    }
    // THE WORKER. The first launch installs it; a share after that must be
    // answered from its copy, and the copy refreshed by a request for /app/
    // with no query. The worker's own requests are visible only behind
    // PW_EXPERIMENTAL_SERVICE_WORKER_NETWORK_EVENTS (set at the top of this
    // file), so the check refuses to pass unless it saw the refresh at all.
    {
      const { ctx, p } = await launch({ stored: "il", workers: "allow" });
      await stubInstances(p);
      await p.goto(BASE + "/app/", { waitUntil: "commit" });
      await p.waitForURL((u) => u.pathname === "/il/", { timeout: 5000, waitUntil: "commit" }).catch(() => {});
      let ready = false;
      for (let i = 0; i < 20 && !ready; i++) {
        ready = await p.evaluate(async () => {
          const keys = (await caches.keys()).filter((k) => k.indexOf("districtry-app-launch-v") === 0);
          return keys.length === 1 && !!(await caches.match("/app/", { cacheName: keys[0] }));
        }).catch(() => false);
        if (!ready) await p.waitForTimeout(250);
      }
      const byWorker = [];
      ctx.on("request", (r) => { if (r.serviceWorker()) byWorker.push(r.url()); });
      const resp = await p.goto(BASE + "/app/?text=" + encodeURIComponent("Lambeau Field " + SHORT), { waitUntil: "commit" }).catch(() => null);
      const fromWorker = !!resp && resp.fromServiceWorker();
      await p.waitForURL((u) => u.pathname === "/il/", { timeout: 5000, waitUntil: "commit" }).catch(() => {});
      await p.waitForTimeout(500);
      const refresh = byWorker.filter((u) => new URL(u).pathname === "/app/");
      const leaked = byWorker.filter((u) => /[?&](?:title|text|url)=/.test(u));
      check("with its worker installed, a share is answered from the launcher's copy",
        ready && fromWorker && handed(new URL(p.url()).hash) === "Lambeau Field " + SHORT,
        JSON.stringify({ ready, fromWorker, url: p.url() }));
      check("the worker refreshes its copy without the share, so the host never sees it",
        refresh.length > 0 && leaked.length === 0, JSON.stringify({ refresh, leaked }));
      await ctx.close();
    }
  }

  // --- 9c. a long-press shortcut on the installed app's icon ----------------
  //
  // The manifest's shortcuts open /app/#locate and /app/#feedback. The
  // launcher must hand the action on, in the hash and nothing else, to the
  // state used last, where the map asks for the location or opens the report
  // form (smoke check 1l holds that half), and leave the mark the map counts
  // the shortcut by. With no state remembered, "feedback" opens the site's own
  // report form and "locate" opens the front page with nothing handed on,
  // because the front page asks nobody for a location. An action the launcher
  // does not list is dropped, a share wins over a shortcut, and a shortcut in
  // the Google Play app keeps ref=play.
  {
    const wi = TAGS.includes("wi") ? "wi" : TAGS[0];
    const open = async ({ stored, address, referrer }) => {
      const ctx = await browser.newContext({ serviceWorkers: "block" });
      await ctx.addInitScript(({ s, r }) => {
        if (location.pathname !== "/app/") return;
        try {
          if (s === null) localStorage.removeItem("districtry-last-app");
          else localStorage.setItem("districtry-last-app", s);
        } catch (e) { /* private mode */ }
        if (r) Object.defineProperty(Document.prototype, "referrer", { get: () => r, configurable: true });
      }, { s: stored, r: referrer || null });
      const p = await ctx.newPage();
      await stubInstances(p);
      await p.route((url) => url.pathname === "/", (r) => r.fulfill({
        status: 200, contentType: "text/html", body: "<!doctype html><title>front door stub</title>",
      }));
      await p.route("**/gc.zgo.at/**", (r) => r.abort());
      await p.goto(BASE + address, { waitUntil: "commit" });
      await p.waitForURL((u) => u.pathname !== "/app/", { timeout: 5000, waitUntil: "commit" }).catch(() => {});
      await p.waitForLoadState("domcontentloaded").catch(() => {});
      const at = await p.evaluate(() => {
        const get = (k) => { try { return sessionStorage.getItem(k); } catch (e) { return "blocked"; } };
        return { path: location.pathname, search: location.search, hash: location.hash,
          shortcut: get("districtry-shortcut"), share: get("districtry-share-in"),
          play: get("districtry-play-app") };
      }).catch((e) => ({ error: String(e) }));
      await ctx.close();
      return at;
    };
    for (const action of ["locate", "feedback"]) {
      const at = await open({ stored: wi, address: "/app/#" + action });
      check(`the ${action} shortcut opens /${wi}/#${action} and marks the window for the count`,
        at.path === `/${wi}/` && at.search === "" && at.hash === "#" + action && at.shortcut === action,
        JSON.stringify(at));
    }
    {
      const at = await open({ stored: null, address: "/app/#locate" });
      check("with no state remembered, the locate shortcut opens the front page and hands nothing on",
        at.path === "/" && at.hash === "" && at.shortcut === null, JSON.stringify(at));
    }
    {
      const at = await open({ stored: null, address: "/app/#feedback" });
      check("with no state remembered, the report shortcut opens the site's own report form",
        at.path === "/feedback.html" && at.hash === "" && at.shortcut === null, JSON.stringify(at));
    }
    {
      const at = await open({ stored: wi, address: "/app/#gaps" });
      check("an action the launcher does not list is not handed on",
        at.path === `/${wi}/` && at.hash === "" && at.shortcut === null, JSON.stringify(at));
    }
    {
      const at = await open({ stored: wi, address: "/app/?text=" + encodeURIComponent("9 Example St, Madison, WI") + "#locate" });
      check("a share wins over a shortcut",
        at.path === `/${wi}/` && /^#q=/.test(at.hash) && at.shortcut === null && at.share === "1",
        JSON.stringify(at));
    }
    {
      const at = await open({ stored: wi, address: "/app/#locate", referrer: "android-app://com.districtry.app/" });
      check("a shortcut in the Google Play app keeps ref=play and the window's Play mark",
        at.path === `/${wi}/` && at.search === "?ref=play" && at.hash === "#locate" &&
          at.shortcut === "locate" && at.play === "1",
        JSON.stringify(at));
    }
  }

  // --- 10. inside the Google Play app the support links are hidden ----------
  //
  // The Play app is this site in a full-screen Chrome window, and Google Play
  // does not allow an app to send readers to an outside payment page, so
  // engine/shared/play-app.txt hides the GitHub Sponsors and sponsorship links
  // in a window the app opened, and nowhere else. The app opens
  // /app/?ref=play: the launcher must pass that one tag on, the page it lands
  // on must mark the window, and the next page must read the mark with no tag
  // in its address. Every half is asserted both ways, because a rule that
  // hid the links everywhere would pass a hiding test on its own. The
  // referrer path stands in for a shared link opened straight into the app,
  // with a link from Gmail as the control.
  {
    const supportShown = (p) => p.evaluate(() => {
      const visible = (el) => !!el && el.getClientRects().length > 0;
      const all = (sel) => Array.prototype.slice.call(document.querySelectorAll(sel));
      return {
        marked: document.documentElement.classList.contains("dst-play-app"),
        sponsors: all('a[href*="github.com/sponsors"]').map(visible),
        policy: all('a[href*="sponsorship.html"]').map(visible),
      };
    });
    const hidden = (s) => s.marked && s.sponsors.length > 0 && s.sponsors.every((v) => !v) &&
      s.policy.every((v) => !v);
    const kept = (s) => !s.marked && s.sponsors.length > 0 && s.sponsors.every((v) => v) &&
      s.policy.length > 0 && s.policy.every((v) => v);

    for (const stored of [TAGS.includes("wi") ? "wi" : TAGS[0], null]) {
      const want = stored ? `/${stored}/` : "/";
      const ctx = await browser.newContext({ serviceWorkers: "block" });
      await ctx.addInitScript((s) => {
        if (location.pathname !== "/app/") return;
        try {
          if (s === null) localStorage.removeItem("districtry-last-app");
          else localStorage.setItem("districtry-last-app", s);
        } catch (e) { /* private mode */ }
      }, stored);
      const p = await ctx.newPage();
      await stubInstances(p);
      await p.route((url) => url.pathname === "/", (r) => r.fulfill({
        status: 200, contentType: "text/html", body: "<!doctype html><title>front door stub</title>",
      }));
      await p.goto(BASE + "/app/?ref=play", { waitUntil: "commit" });
      await p.waitForURL((u) => u.pathname !== "/app/", { timeout: 5000, waitUntil: "commit" }).catch(() => {});
      const u = new URL(p.url());
      check(`a launch from Google Play opens ${want} carrying ref=play and nothing else`,
        u.pathname === want && u.search === "?ref=play", p.url());
      await ctx.close();
    }
    {
      const ctx = await browser.newContext({ serviceWorkers: "block" });
      const p = await ctx.newPage();
      await p.route("**/gc.zgo.at/**", (r) => r.abort());
      await p.goto(BASE + "/?ref=play", { waitUntil: "domcontentloaded" });
      const inApp = await supportShown(p);
      check("in the Play app the front page hides its sponsorship paragraph and link",
        hidden(inApp) && inApp.policy.length > 0, JSON.stringify(inApp));
      await p.goto(BASE + "/sponsorship.html", { waitUntil: "domcontentloaded" });
      const next = await supportShown(p);
      check("the mark carries to the next page in the window, with no tag in its address",
        hidden(next), JSON.stringify(next));
      await ctx.close();
    }
    {
      const ctx = await browser.newContext({ serviceWorkers: "block" });
      const p = await ctx.newPage();
      await p.route("**/gc.zgo.at/**", (r) => r.abort());
      await p.goto(BASE + "/", { waitUntil: "domcontentloaded" });
      const web = await supportShown(p);
      check("on the website the front page keeps its sponsorship paragraph and link",
        kept(web), JSON.stringify(web));
      await ctx.close();
    }
    for (const [referrer, inside] of [["android-app://com.districtry.app/", true],
                                       ["android-app://com.google.android.gm/", false]]) {
      const ctx = await browser.newContext({ serviceWorkers: "block" });
      await ctx.addInitScript((r) => {
        Object.defineProperty(Document.prototype, "referrer", { get: () => r, configurable: true });
      }, referrer);
      const p = await ctx.newPage();
      await p.route("**/gc.zgo.at/**", (r) => r.abort());
      await p.goto(BASE + "/", { waitUntil: "domcontentloaded" });
      const s = await supportShown(p);
      check(`a page opened from ${referrer} ${inside ? "hides" : "keeps"} the sponsorship links`,
        inside ? hidden(s) : kept(s), JSON.stringify(s));
      await ctx.close();
    }
  }
  // 10b. The link to this project's code on GitHub is hidden in the Play app
  // too (Adam, 2026-11-01), since the repository's page shows a Sponsor
  // button. Asserted on the front page, a root page whose sentence loses its
  // clause with the link, an instance FAQ and a generated question page, in
  // the Play window and on the website, because a rule hiding the link
  // everywhere would pass the first half alone.
  {
    const REPO = "https://github.com/ThursdaysFamous/districtry";
    const repoShown = (p) => p.evaluate((repo) => {
      const visible = (el) => !!el && el.getClientRects().length > 0;
      const all = (sel) => Array.prototype.slice.call(document.querySelectorAll(sel));
      return {
        marked: document.documentElement.classList.contains("dst-play-app"),
        repo: all('a[href="' + repo + '"],a[href="' + repo + '/"]').map(visible),
        clause: all(".dst-play-hide").map(visible),
      };
    }, REPO);
    const pages = ["/", "/about.html", `/${TAGS.includes("il") ? "il" : TAGS[0]}/faq.html`,
                   `/${TAGS.includes("il") ? "il" : TAGS[0]}/congress.html`];
    for (const inApp of [true, false]) {
      const ctx = await browser.newContext({ serviceWorkers: "block" });
      const p = await ctx.newPage();
      await p.route("**/gc.zgo.at/**", (r) => r.abort());
      if (inApp) await p.goto(BASE + "/?ref=play", { waitUntil: "domcontentloaded" });
      for (const path of pages) {
        await p.goto(BASE + path, { waitUntil: "domcontentloaded" });
        const s = await repoShown(p);
        const ok = s.repo.length > 0 && s.marked === inApp &&
          s.repo.every((v) => v === !inApp) && s.clause.every((v) => v === !inApp) &&
          (path !== "/about.html" || s.clause.length > 0);
        check(`${path} ${inApp ? "hides" : "shows"} the link to the code on GitHub ` +
          `${inApp ? "inside the Play app" : "on the website"}`, ok, JSON.stringify(s));
      }
      await ctx.close();
    }
  }
  // --- 11. the front page's first-visit tip and tour (2026-10-28) ------------
  // Adam: "The guide should also function on the landing page with a link to
  // the how to". Shown once: a reload shows nothing, with its own key so the
  // maps' tip is left to the maps. "Show me around" runs four steps, each
  // ringing a part of the page that is there; Done ends it. Each press is
  // counted once as first-use/<what>/front and nothing is counted on show.
  // Not shown in a frame or with blocked storage, and the masthead's How to
  // use link and the tip's own link both open help.html.
  {
    console.log("\n11. front page first-visit tip");
    for (const [name, viewport] of [["computer", { width: 1280, height: 800 }],
                                    ["phone", { width: 390, height: 844 }]]) {
      const ctx = await browser.newContext({ firstUse: true, viewport, serviceWorkers: "block" });
      const page = await ctx.newPage();
      const counted = [];
      await page.exposeFunction("__gcCount", actionsInto(counted));
      await page.addInitScript(() => {
        window.goatcounter = { count: (vars) => { if (vars && vars.event) window.__gcCount(vars.path); } };
      });
      await page.route("**/gc.zgo.at/**", (r) => r.abort());
      await page.goto(BASE + "/", { waitUntil: "domcontentloaded" });
      const shown = await page.waitForSelector(".first-use", { timeout: 5000 }).then(() => true, () => false);
      check(`${name}: the tip shows on a first visit`, shown);
      const tip = await page.evaluate(() => {
        const box = document.querySelector(".first-use");
        if (!box) return null;
        const r = box.getBoundingClientRect();
        const help = box.querySelector(".first-use-help");
        return { inView: r.top >= 0 && r.bottom <= window.innerHeight && r.left >= 0 && r.right <= window.innerWidth,
                 help: help && help.getAttribute("href"),
                 stored: localStorage.getItem("districtry-first-use-front"),
                 mapKey: localStorage.getItem("districtry-first-use") };
      });
      check(`${name}: the tip sits on screen and links the How to use page`,
        !!tip && tip.inView && tip.help === "help.html", JSON.stringify(tip));
      check(`${name}: showing it records its own key and not the maps'`,
        !!tip && tip.stored === "1" && tip.mapKey === null, JSON.stringify(tip));
      check(`${name}: nothing is counted when the tip is shown`, counted.length === 0, JSON.stringify(counted));
      await page.click(".first-use-tour");
      const steps = [];
      for (let i = 0; i < 4; i++) {
        await page.waitForSelector(".tour-card .tour-title");
        steps.push(await page.evaluate(() => {
          const ring = document.querySelector(".tour-ring");
          return { title: document.querySelector(".tour-title").textContent, ringed: !!ring && !ring.hidden };
        }));
        await page.click(".tour-next");
      }
      check(`${name}: the tour runs four steps, each ringing a part of the page`,
        steps.length === 4 && steps.every((x) => x.ringed) &&
        steps.map((x) => x.title).join("|") === "Start with an address|What you get|Where it answers today|Help is here",
        JSON.stringify(steps));
      const after = await page.evaluate(() => ({ card: !!document.querySelector(".tour-card"),
                                                 ring: !!document.querySelector(".tour-ring"),
                                                 focus: document.activeElement && document.activeElement.id }));
      check(`${name}: Done ends the tour and puts focus in the address box`,
        !after.card && !after.ring && after.focus === "search-input", JSON.stringify(after));
      check(`${name}: the tour is counted once at its start and once at its end`,
        counted.join() === "first-use/tour/front,first-use/tour-done/front", JSON.stringify(counted));
      await page.reload({ waitUntil: "domcontentloaded" });
      await page.waitForTimeout(1500);
      check(`${name}: a reload shows no tip`, (await page.$(".first-use")) === null);
      await ctx.close();
    }
    {
      const ctx = await browser.newContext({ firstUse: true, serviceWorkers: "block" });
      const page = await ctx.newPage();
      const counted = [];
      await page.exposeFunction("__gcCount", actionsInto(counted));
      await page.addInitScript(() => {
        window.goatcounter = { count: (vars) => { if (vars && vars.event) window.__gcCount(vars.path); } };
      });
      await page.route("**/gc.zgo.at/**", (r) => r.abort());
      await page.goto(BASE + "/", { waitUntil: "domcontentloaded" });
      await page.waitForSelector(".first-use", { timeout: 5000 });
      await page.click(".first-use-ok");
      const gone = (await page.$(".first-use")) === null;
      check("Got it closes the tip and is counted once", gone && counted.join() === "first-use/got-it/front",
        JSON.stringify(counted));
      const mast = await page.getAttribute("#help-link", "href");
      check("the masthead links the How to use page", mast === "help.html", String(mast));
      await ctx.close();
    }
    for (const how of ["tip", "tour"]) {
      // Going to the address box closes the tip and the tour, so neither sits
      // over what the box says back (Adam, 2026-10-29).
      const ctx = await browser.newContext({ firstUse: true, serviceWorkers: "block", viewport: { width: 390, height: 844 } });
      const page = await ctx.newPage();
      const counted = [];
      await page.exposeFunction("__gcCount", actionsInto(counted));
      await page.addInitScript(() => {
        window.goatcounter = { count: (vars) => { if (vars && vars.event) window.__gcCount(vars.path); } };
      });
      await page.route("**/gc.zgo.at/**", (r) => r.abort());
      await page.goto(BASE + "/", { waitUntil: "domcontentloaded" });
      await page.waitForSelector(".first-use", { timeout: 5000 });
      if (how === "tour") await page.click(".first-use-tour");
      await page.focus("#search-input");
      const gone = (await page.$(".first-use, .tour-card, .tour-ring")) === null;
      const want = how === "tip" ? "first-use/got-it/front" : "first-use/tour/front,first-use/tour-closed/front";
      check(`going to the address box closes the ${how}`, gone && counted.join() === want, JSON.stringify(counted));
      await ctx.close();
    }
    {
      const ctx = await browser.newContext({ firstUse: true, serviceWorkers: "block" });
      await ctx.addInitScript(() => {
        Object.defineProperty(window, "localStorage", { get() { throw new Error("blocked"); } });
      });
      const page = await ctx.newPage();
      await page.route("**/gc.zgo.at/**", (r) => r.abort());
      await page.goto(BASE + "/", { waitUntil: "domcontentloaded" });
      await page.waitForTimeout(1500);
      check("with storage blocked the tip is not shown", (await page.$(".first-use")) === null);
      await ctx.close();
    }
    {
      const ctx = await browser.newContext({ firstUse: true, serviceWorkers: "block" });
      const page = await ctx.newPage();
      await page.route("**/gc.zgo.at/**", (r) => r.abort());
      await page.goto(BASE + "/404.html", { waitUntil: "domcontentloaded" });
      await page.evaluate((src) => {
        const f = document.createElement("iframe");
        f.src = src;
        f.style.cssText = "width:1000px;height:700px";
        document.body.appendChild(f);
      }, BASE + "/");
      await page.waitForTimeout(2500);
      const frame = page.frames().find((f) => f.url().startsWith(BASE));
      const inFrame = frame ? await frame.$(".first-use") : "no frame";
      check("inside a frame the tip is not shown", inFrame === null, String(inFrame));
      await ctx.close();
    }
    // The How to use page's "Show the tip and tour again" (2026-12-22, Adam:
    // "a way to manually reset the guided tour"): it forgets both tips and
    // opens the map used last, or the front page when no map was.
    for (const [last, want] of [["il", "/il/"], [null, "/"]]) {
      const ctx = await browser.newContext({ firstUse: true, serviceWorkers: "block" });
      const page = await ctx.newPage();
      await page.route("**/gc.zgo.at/**", (r) => r.abort());
      await page.route(BASE + want, (r) => r.fulfill({ contentType: "text/html", body: "<p>landed</p>" }));
      await page.goto(BASE + "/help.html", { waitUntil: "domcontentloaded" });
      await page.evaluate((l) => {
        localStorage.setItem("districtry-first-use", "2");
        localStorage.setItem("districtry-first-use-front", "1");
        if (l) localStorage.setItem("districtry-last-app", l);
      }, last);
      await Promise.all([page.waitForURL(BASE + want, { timeout: 5000 }).catch(() => {}),
                         page.click("#restart-tour")]);
      const after = await page.evaluate(() => [localStorage.getItem("districtry-first-use"),
                                               localStorage.getItem("districtry-first-use-front")]);
      check(`How to use's reset forgets both tips and opens ${want}`,
        page.url() === BASE + want && after[0] === null && after[1] === null,
        JSON.stringify({ url: page.url(), after }));
      await ctx.close();
    }
  }

  // --- 12. the front page counts a visit once per window (2026-10-29) -------
  // Adam: "Also the front page needs to be counted." The maps have counted
  // visit/first/<tag> or visit/return/<tag> since 2026-10-22 from a mark in
  // local storage (districtry-seen) and one in session storage
  // (districtry-visit-counted); the front page reads the same two, so a
  // browser that opened a map is a return here and a window counted on one
  // page is counted on no other. Nothing is counted in a frame, or on an old
  // app link the front page forwards to /il/.
  {
    console.log("\n12. front page visit count");
    const visitsOf = (all) => all.filter((p) => /^visit\//.test(p));
    async function visitPage(ctx, all) {
      const page = await ctx.newPage();
      await page.exposeFunction("__gcCount", (path) => { all.push(path); });
      await page.addInitScript(() => {
        window.goatcounter = { count: (vars) => { if (vars && vars.event) window.__gcCount(vars.path); } };
      });
      await page.route("**/gc.zgo.at/**", (r) => r.abort());
      return page;
    }
    async function settle(all, n) {
      for (let i = 0; i < 40 && visitsOf(all).length < n; i++) await new Promise((r) => setTimeout(r, 100));
      await new Promise((r) => setTimeout(r, 600));
    }
    {
      const ctx = await browser.newContext({ serviceWorkers: "block" });
      const all = [];
      const page = await visitPage(ctx, all);
      await page.goto(BASE + "/", { waitUntil: "domcontentloaded" });
      await settle(all, 1);
      const marks = await page.evaluate(() => ({ seen: localStorage.getItem("districtry-seen"),
                                                 window: sessionStorage.getItem("districtry-visit-counted") }));
      check("a first visit is counted once as visit/first/front",
        visitsOf(all).join() === "visit/first/front", JSON.stringify(all));
      check("it writes the maps' two marks", marks.seen === "1" && marks.window === "1", JSON.stringify(marks));
      await page.reload({ waitUntil: "domcontentloaded" });
      await settle(all, 2);
      check("a reload in the same window counts nothing more",
        visitsOf(all).join() === "visit/first/front", JSON.stringify(all));
      const all2 = [];
      const page2 = await visitPage(ctx, all2);
      await page2.goto(BASE + "/", { waitUntil: "domcontentloaded" });
      await settle(all2, 1);
      check("a new window in the same browser counts visit/return/front",
        visitsOf(all2).join() === "visit/return/front", JSON.stringify(all2));
      await ctx.close();
    }
    {
      // a browser a map has already marked, in a new window
      const ctx = await browser.newContext({ serviceWorkers: "block" });
      await ctx.addInitScript(() => { try { localStorage.setItem("districtry-seen", "1"); } catch (e) { /* none */ } });
      const all = [];
      const page = await visitPage(ctx, all);
      await page.goto(BASE + "/", { waitUntil: "domcontentloaded" });
      await settle(all, 1);
      check("a browser a map marked counts a return here",
        visitsOf(all).join() === "visit/return/front", JSON.stringify(all));
      await ctx.close();
    }
    {
      // a window a map has already counted
      const ctx = await browser.newContext({ serviceWorkers: "block" });
      await ctx.addInitScript(() => {
        try { localStorage.setItem("districtry-seen", "1"); sessionStorage.setItem("districtry-visit-counted", "1"); } catch (e) { /* none */ }
      });
      const all = [];
      const page = await visitPage(ctx, all);
      await page.goto(BASE + "/", { waitUntil: "domcontentloaded" });
      await settle(all, 1);
      check("a window a map already counted counts nothing here", visitsOf(all).length === 0, JSON.stringify(all));
      await ctx.close();
    }
    {
      const ctx = await browser.newContext({ serviceWorkers: "block" });
      const all = [];
      const page = await visitPage(ctx, all);
      await page.route("**/il/**", (r) =>
        r.fulfill({ status: 200, contentType: "text/html", body: "<!doctype html><title>il stub</title>" }));
      await page.goto(BASE + "/#point=41.9,-87.6", { waitUntil: "domcontentloaded" });
      await settle(all, 1);
      const marks = await page.evaluate(() => ({ seen: localStorage.getItem("districtry-seen"),
                                                 window: sessionStorage.getItem("districtry-visit-counted") }));
      check("an old app link the front page forwards counts nothing there and marks nothing",
        (await page.title()) === "il stub" && visitsOf(all).length === 0 && marks.seen === null && marks.window === null,
        JSON.stringify({ all, marks }));
      await ctx.close();
    }
    {
      const ctx = await browser.newContext({ serviceWorkers: "block" });
      const all = [];
      const page = await visitPage(ctx, all);
      await page.goto(BASE + "/404.html", { waitUntil: "domcontentloaded" });
      await page.evaluate((src) => {
        const f = document.createElement("iframe");
        f.src = src;
        f.style.cssText = "width:1000px;height:700px";
        document.body.appendChild(f);
      }, BASE + "/");
      await page.waitForTimeout(2500);
      const frame = page.frames().find((f) => f !== page.mainFrame() && f.url().startsWith(BASE));
      check("inside a frame the front page counts nothing", !!frame && visitsOf(all).length === 0,
        JSON.stringify({ frame: frame && frame.url(), all }));
      await ctx.close();
    }
  }
} finally {
  await browser.close();
}

if (failures.length) {
  console.error(`\n${failures.length} root-page check(s) failed: ${failures.join(", ")}`);
  process.exit(1);
}
console.log("\nAll root-page checks passed.");
