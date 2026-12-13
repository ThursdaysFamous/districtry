#!/usr/bin/env python3
"""
Build fl/data/app/fl-county-commissioners.json: who governs each of Florida's
67 counties, seat by seat, written down by hand from each county's own
website and proved against it on every build.

    python3 fl/scripts/build_fl_county_commissioners.py            # read every page, prove every name, write
    python3 fl/scripts/build_fl_county_commissioners.py --check    # offline
    python3 fl/scripts/build_fl_county_commissioners.py --watch    # is every name still on its page?

The work is scripts/city_councils.py, the same module the City card's
councils and Arizona's, Alaska's, Nevada's and Utah's county boards use, which
says what the proof is and what it cannot prove. This file says which
counties, how many seats each has, and why, and proves the sentences each
county's card says about how its seats are elected (THE QUOTES, below). The
seats are in fl/data/source/fl-county-commissioner-seats.json, kept by hand.

WHO GOVERNS A FLORIDA COUNTY. Unless a county charter sets another form, a
board of five or seven commissioners serving staggered four-year terms, one
living in each district (Florida Constitution, Article VIII, section 1(e),
read on the Legislature's site, flsenate.gov, 2026-11-28). Florida Statutes
section 100.041(2)(a) (read the same day) elects the commissioners for
odd-numbered districts in years that are multiples of 4 and those for
even-numbered districts in the other even years, each for a term beginning on
the second Tuesday after the general election: 17 November 2026 this year. A
charter county may set a later date by ordinance and referendum
(100.041(2)(b)). Section 124.011 lets a county's voters choose election by a
district's own voters instead of the whole county, with five district seats
or five district seats and two at large.

HOW EACH SEAT IS ELECTED. Each seat says `by` only where a page read says so,
in a sentence kept in fl/data/source/fl-county-commissioner-proofs.json and
proved on that page on every build, and "unknown" elsewhere (read 2026-12-06):
  * by district ("ward"): Bradford, Brevard (its Supervisor of Elections'
    list: "Elected: From District 1"), Escambia, Franklin, Hamilton, Holmes,
    Lafayette, Madison, Miami-Dade, Palm Beach and Sarasota; Districts 1 to 4
    of Hillsborough (its charter page), 4 to 7 of Pinellas, 1 to 5 of Leon
    (its Supervisor of Elections), Manatee and Volusia.
  * by the whole county ("city"): Bay, DeSoto, Glades, Hernando, Highlands,
    Lake, Lee, Levy, Marion, Okeechobee, Pasco, Santa Rosa, Sumter and
    Wakulla; Hillsborough's Districts 5 to 7, Pinellas's 1 to 3, the two at
    large in Leon and Manatee, Volusia's county chair and its member at large,
    and Orange's mayor. A seat a residence district goes with, which the whole
    county elects, carries the district only where no seat is elected by a
    district's own voters (Pinellas's at-large districts and Hillsborough's
    Districts 5 to 7 carry none, so the drawn districts are the ones that
    elect).
  * "unknown": every other seat, including the Miami-Dade mayor.
A seat says which district it is only where the county's page prints the
district beside the name; Citrus, Monroe and Okeechobee print none.

WHERE THE NAMES COME FROM. Each county's own website, read on 2026-11-28 and
re-read for seats on 2026-12-06, except Brevard and Seminole, whose own servers
refuse this project's reader (a 403 and a robots.txt disallow), and whose
names come from the county Supervisor of Elections' list of officials, and
Broward and Union (below); the card says so. The Florida Association of Counties' directory is an
association's publication, used only to find each county's website, never as
a source of a name. Re-read on 2026-12-06: Gilchrist's page names Cody
NesSmith for District 2 and Citrus's a fifth commissioner, Stacey
Worthington.

A SEAT NAMES NOBODY, with the reason on the card, where the county's page
names no one for it (DeSoto's and Holmes's District 2, Madison's District 1,
Walton's District 3), and where the page still prints the seat's term as
ending in 2026, a seat on the November 2026 ballot, so the page does not show
who holds it now (Levy's District 4 and Taylor's District 2). Orange County
swore in its new mayor and its commissioners for districts 2, 4, 6, 7 and 8
on 8 December 2026 (its Oath of Office page), two of them in districts new
this year; its seats were withheld until its Board of County Commissioners
page showed that board, which it did when re-read on 2026-12-09, naming
everyone but District 3's commissioner.

FOUR COUNTIES' OWN SITES NAME NOBODY THIS PROJECT CAN READ (measured
2026-12-06), so each card says where its names come from or why it names none:
  * Broward: www.broward.org/Commission answers this project's reader with HTTP
    403, so the names come from the Supervisor of Elections' list of elected
    officials (browardvotes.gov), which names five of the nine commissioners;
    for Districts 2, 4, 6 and 8 it still gives the next election as November
    2026, the election those seats were on, so those seats name nobody.
  * Union: the county's home and contact pages print no commissioner's name,
    so the names come from the Supervisor of Elections' page of county
    commissioners (unionflvotes.com).
  * Baker: the county's page asks every visitor to tick a "verify you are
    human" box (stopped there), and the Supervisor of Elections' site
    (votebakerfl.gov) lists no commissioners, so the card names nobody.
  * Dixie: dixie.fl.gov presents a certificate for another address (stopped at
    the warning; measured again 2026-12-13, still so, and www.dixie.fl.gov and
    dixiecountyfl.gov sent no page through this project's network), and the Supervisor of Elections' list of officials
    (dixievotes.gov) still names statewide officers who left office in 2025,
    so it is not taken as current and the card names nobody.
Baker and Dixie are on the letters list.

TEN PAGES WERE READ BY HAND IN ADAM'S CHROME (Adam, 2026-11-25: one-off reads
of a public page that refuses automated readers): Clay, Gadsden, Lake, Lee,
Marion, Miami-Dade (commission and mayor), Okeechobee, Sarasota and St. Lucie
answer this project's reader with HTTP 403, and Glades's robots.txt disallows
it. Each read is kept as a dated excerpt in fl/data/source/commissioners/,
which the build proves the names and quotes against in place of the page, and
the card says the page was read by hand. Never a weekly source.

THE QUOTES. A county whose seats say who elects them, or whose card says
something of its own about its government, proves a sentence of it on a page:
the seats file cannot carry the quote, so the proofs file does, and this
build reads each quoted page (or excerpt) and refuses to write unless every
quote is on it, with the same proof as a name. --check holds the proofs file
to the seats file offline and proves the quotes in the excerpts.

WHAT IS NOT CARRIED. Contacts and board roles. The county's other elected
officers are not named (gap fl-county-officials).

THE DISTRICTS of the counties whose districts elect seats are drawn by
fl/scripts/build_fl_commission_districts.py, held to these seats by
`wards_file`; UNDRAWN names the counties whose districts elect seats and are
not drawn, and why.
"""

import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
INSTANCE = os.path.dirname(HERE)
REPO = os.path.dirname(INSTANCE)
sys.path.insert(0, os.path.join(REPO, "scripts"))

import city_councils as cc  # noqa: E402

SOURCE = os.path.join(INSTANCE, "data", "source")
PROOFS = os.path.join(SOURCE, "fl-county-commissioner-proofs.json")

# Duval (12031) is consolidated with the City of Jacksonville, whose mayor and
# City Council govern it: the City card's roster names them
# (fl/scripts/build_fl_city_councils.py), the County card reads them from it
# (fl/index.html), and the City Council District layer draws the council's
# districts, so they are not written down twice.
CITY_COUNTIES = {"12031": "1235000"}
COUNTIES = {f["properties"]["GEOID"]: f["properties"]["NAME"] for f in json.load(
    open(os.path.join(INSTANCE, "data", "app", "state-counties.json"), encoding="utf-8"))["features"]
    if f["properties"]["GEOID"] not in CITY_COUNTIES}

# Seats per board, the mayor or county chair included, as each county's page
# gives them (Orange's eight districts since 8 December 2026): read the page, then change the
# number deliberately.
SEATS = {g: 5 for g in COUNTIES}
SEATS.update({"12011": 9, "12057": 7, "12073": 7, "12081": 7, "12086": 14,
              "12095": 9, "12099": 7, "12103": 7, "12127": 7})

# Pages read once by hand in Adam's Chrome, each kept as a dated excerpt.
EXCERPTS = {
    "https://www.claycountygov.com/government/board-of-county-commissioners": "commissioners/clay-2026-11-28.txt",
    "https://www.gadsdencountyfl.gov/commission/board-of-county-commissioners": "commissioners/gadsden-2026-11-28.txt",
    "https://www.myglades.com/commissioners/index.php": "commissioners/glades-2026-11-28.txt",
    "https://www.lakecountyfl.gov/309/Board-of-County-Commissioners": "commissioners/lake-2026-11-28.txt",
    "https://www.leefl.gov/bocc": "commissioners/lee-2026-11-28.txt",
    "https://www.marionfl.org/my-commissioners": "commissioners/marion-2026-11-28.txt",
    "https://www.miamidade.gov/global/government/commission/home.page": "commissioners/miami-dade-2026-11-28.txt",
    "https://www.miamidade.gov/global/government/mayor/home.page": "commissioners/miami-dade-mayor-2026-11-28.txt",
    "https://www.okeechobeecountyfl.gov/government/board-of-county-commissioners": "commissioners/okeechobee-2026-11-28.txt",
    "https://www.scgov.net/government/county-commission-bcc": "commissioners/sarasota-2026-11-28.txt",
    "https://www.stlucieco.gov/departments-and-services/board-of-county-commissioners": "commissioners/st-lucie-2026-11-28.txt",
}

# Counties whose districts' own voters elect seats and whose districts are
# not drawn, each with the reason (measured 2026-12-06; the district builder's
# docstring gives each measurement). Each is on the letters list.
UNDRAWN = {
    "12007": "no map of Bradford County's commission districts published by the county was found",
    "12037": "no map of Franklin County's commission districts published by the county was found",
    "12047": "no map of Hamilton County's commission districts published by the county was found",
    "12059": "no map of Holmes County's commission districts published by the county was found",
    "12067": "no map of Lafayette County's commission districts published by the county was found",
    "12079": "no map of Madison County's commission districts published by the county was found",
    "12081": "Manatee County's map may be passed on only with its whole metadata document",
    "12099": "Palm Beach County's map is distributed only under a signed licence",
}

SPEC = cc.Spec(
    tag="fl",
    label="build_fl_county_commissioners",
    user_agent="districtry/1.0 (+https://districtry.com/fl/)",
    seats_file="fl-county-commissioner-seats.json",
    out_file="fl-county-commissioners.json",
    wards_file="fl-commission-districts.json",
    seats=SEATS,
    units=COUNTIES,
    unknown_by=True,
    excerpts=EXCERPTS,
    undrawn=UNDRAWN,
)


def fail(msg):
    sys.exit("%s: FAIL — %s" % (SPEC.label, msg))


def check_proofs(offline):
    """Every county whose seats say who elects them, or whose card has a
    government of its own, proves a sentence on a page; every quote is on its
    page (offline, only those in an excerpt)."""
    with open(SPEC.seats_path, encoding="utf-8") as fh:
        cities = json.load(fh)["cities"]
    with open(PROOFS, encoding="utf-8") as fh:
        proofs = json.load(fh)["counties"]
    problems = []
    for geoid in sorted(set(proofs) - set(cities)):
        problems.append("the proofs file names %s, which is no county" % geoid)
    for geoid, c in sorted(cities.items()):
        known = any(s.get("by") in ("ward", "city") for s in c.get("seats") or [])
        if (known or c.get("body") != "Board of County Commissioners") and not proofs.get(geoid):
            problems.append("%s says who elects its seats or has a government of its own and "
                            "proves no sentence of it" % c["name"])
    texts, missing, unread = {}, [], []
    for geoid, items in sorted(proofs.items()):
        for p in items:
            if bool(p.get("page")) == bool(p.get("excerpt")) or not p.get("quote"):
                problems.append("%s: a proof needs a page or an excerpt, and a quote" % geoid)
                continue
            key = p.get("excerpt") or p["page"]
            if key not in texts:
                if p.get("excerpt"):
                    with open(os.path.join(SOURCE, p["excerpt"]), encoding="utf-8") as fh:
                        texts[key] = cc.norm(fh.read())
                elif offline:
                    continue
                else:
                    try:
                        time.sleep(cc.PACE_SECONDS)
                        body = cc.get(SPEC, p["page"], {"User-Agent": SPEC.user_agent})[1]
                        texts[key] = cc.norm(cc.page_text(body))
                    except (OSError, SystemExit, RuntimeError, ValueError) as e:
                        unread.append("%s (%s)" % (p["page"], str(e).splitlines()[0][:120]))
                        texts[key] = None
            if texts.get(key) is not None and not cc.on_page(p["quote"], texts[key]):
                missing.append("%s: %r" % (cities.get(geoid, {}).get("name", geoid), p["quote"]))
    if problems or missing or unread:
        fail("; ".join(problems + ["not on its page: " + m for m in missing] +
                       ["could not be read: " + u for u in unread]))


if __name__ == "__main__":
    check_proofs(offline="--check" in sys.argv)
    cc.main(SPEC, __doc__)
