#!/usr/bin/env python3
"""
Build data/app/county-board-members.json from the county board scraper's
intermediate JSON, keyed by SUPER_FIPS so the card can look a supervisor up
straight from the district feature the map already matched.

The roster is checked against the SHIPPED GEOMETRY rather than against itself:
every county in it must exist in county-supervisory-districts.json, and its
seat count must equal the number of districts actually drawn for that county.
That is what stops a county's page reorganising into a plausible-but-wrong
number of members — the two files were built from different publishers (the
county's own page, and LTSB's statewide filing) and have to agree.

Fifty-seven of Wisconsin's 72 counties have a district-keyed member list this
project can reach, by one of the routes the scraper's docstring sets out; the
other 15 are recorded in the Data gaps panel and their cards keep linking the
county board rather than naming anybody.

AND A COUNTY THAT SHIPPED LAST WEEK MAY NOT SIMPLY VANISH. The floors below are
a fleet-sized net and one county falling out of a fifty-county file goes
straight through it — a whole board quietly deleted, every count guard green,
the diff looking like housekeeping. So the previous shipped file is read back
and any county that resolved nothing this run KEEPS ITS SHIPPED ROWS, verbatim
and with their own `readOn`, and the log names it as carried (carried_counties).
That replaced a hard failure on 2026-10-09: failing the build for one county's
firewall also froze the other seventy-one, two weeks running, which deleted
nothing and refreshed nothing either. A carry older than CARRY_MAX_DAYS still
fails by name. Dropping one deliberately takes `--allow-drop <County>`, which is
a decision somebody makes rather than a silence.

NINE OF THE FIFTY-SEVEN ARE CARRIED FROM A DOCUMENT, NOT RE-READ WEEKLY, AND
THE CARD HAS TO SAY SO — in two classes that must not be blurred. Taylor's host
answers a captcha and Lafayette's and La Crosse's a Cloudflare challenge: those
counties are BLOCKED, and the card's default sentence, that the county's site
refuses automated readers, is true of them.

THE OTHER SIX ARE THE OPPOSITE CASE. Pepin, Jackson, Richland, Rusk, Polk and
Dunn all serve this client perfectly well, and every one publishes a robots.txt
whose `User-agent: *` group disallows the whole site. Five of the six were being
scraped WEEKLY until 2026-08-31, when wi/scripts/validate_robots.py was written
and swept every host this instance fetches; the crawl stopped and the names
stayed, dated, because robots.txt governs RETRIEVAL and not what already-public
information may be shown. A refusal and a request are different facts about a
county, so each of those six carries its own `why` and the card prints it in
place of the default.

The scraper marks those counties `carried_from_document` with the day they were
read; this builder turns that into an `asOf` on every one of their rows, and the
card prints it rather than letting a dated snapshot read like the weekly re-read
the other fifty-three get. A county whose live page
answers on a later run loses the flag in the scraper, so the field disappears
here by itself — which is exactly what Fond du Lac did on the first run after
its own archive route shipped.

AND EVERY ROW NOW CARRIES `readOn`, BECAUSE THE ABSENCE OF `asOf` WAS DOING THAT
JOB AND CANNOT. Until 2026-09-08 a live-read county published no date anywhere:
its freshness was stated only by the absence of the carried-from-a-document
marker, which is legible to a reader who has seen a carried county's card and to
nobody else. The asymmetry became plain when Lafayette's page answered live and
its rows LOST their date, leaving sixteen supervisors with no indication that
anyone had read the county that week. `readOn` is the day the source these names
came from was read, and it means that in all three cases — see read_on_for(),
which refuses a rung it has no date rule for rather than letting a new one
inherit the run's own day.

CONTACT RIDES ONLY WHERE ITS COUNTY PUBLISHED IT, which is why these rows are
not uniform and should not be made uniform. Most counties publish a name and a
district and nothing else; some publish a county mailbox, an office phone or a
profile page beside the seat, and those ride. An absent field renders nothing
rather than a placeholder. `phone` was collected by the scraper and silently
dropped here for a while: ADDING A FIELD TO THE SCRAPER IS NOT ADDING IT TO THE
APP — the two halves have to agree.

EVERY NUMBER A COUNTY PRINTS BESIDE A SUPERVISOR SHIPS, since 2026-10-17. Adam
ruled that day, for every state: "if the official government source uses
personal phone numbers, we publish those." Until then the scraper kept only the
first number beside a supervisor and did not read three counties' phone columns
at all (Monroe, Columbia and Manitowoc's personnel pages), because the numbers
in them are supervisors' home and cell lines. Now the first number is `phone`
and any further ones are `phonesExtra`, a list in the page's order, each with
the label the county prints beside it ("cell 715-..."). Before anything is
written every row's numbers are held to ONE telephone number each by
wi/scripts/wi_phone_shape.py — no street word, no ZIP code, no "@", no second
number run in — and a failure names the county and district, never the value.
MIN_PHONES_EXTRA fails the build when the second numbers stop being read.

EVERY E-MAIL ADDRESS A COUNTY PRINTS BESIDE A SUPERVISOR SHIPS, WHATEVER ITS
DOMAIN, since 2026-10-17, on Adam's choice that day ("E-mails too"), for every
state. Until then several of the scraper's readers kept an address only when it
was on the county's own domain; now a Gmail, internet-provider or business
address ships exactly as the county prints it, and where a county prints two
for one supervisor the county's own is kept, because the card shows one "Email"
link. Four things still keep an address off a row, and wi_email_rules.py,
which the alderperson and at-large board builders call too, decides the middle
two. undeliverable.py's list, as before. An address printed for two or more of
one county's districts: settle_shared_emails() ships it on the one district
whose supervisor's surname its local part carries, when exactly one does, and
on none of them otherwise: an address that names none of them is an
office's, and one that names two cannot be given to either (Ashland printed
one supervisor's address for his own District 13 and for District 15 on
2026-10-17; it ships on 13 only). An address that names
another supervisor of the same county and not this one, which is the address
a page has put on the wrong row: drop_misplaced_emails() leaves it off. And a
value that is not one address: every row's `email` must be one "@" with no
space anywhere and a dot and two letters after it (EMAIL_SHAPE). Every message
these write names the county and district, never the address. MIN_EMAILS fails
the build when the addresses stop being read.

Usage:
    python3 wi/scripts/build_wi_county_board_roster.py
    python3 wi/scripts/build_wi_county_board_roster.py --check
    python3 wi/scripts/build_wi_county_board_roster.py --allow-drop Rock
"""

import datetime
import json
import os
import re
import sys

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# The withhold list is FLEET-WIDE and lives at the repo root: the same MX sweep
# that found Clark's `yahoo.ocm` found eleven more across Illinois, and one list
# with one measurement behind it beats three drifting copies.
sys.path.insert(0, os.path.join(os.path.dirname(REPO_ROOT), "scripts"))
import undeliverable  # noqa: E402
import wi_email_rules  # noqa: E402 - this script's own folder
import wi_phone_shape  # noqa: E402 - this script's own folder
APP_DATA_DIR = os.path.join(REPO_ROOT, "data", "app")
GEOMETRY = os.path.join(APP_DATA_DIR, "county-supervisory-districts.json")
RAW = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".cache", "wi_county_boards_raw.json")
OUT = os.path.join(APP_DATA_DIR, "county-board-members.json")

MIN_COUNTIES = 70      # ALL 72 ship one (41 board pages + 3 county GIS layers + Fond du
                       # Lac through the Internet Archive + Dodge's constituent
                       # directory + Kenosha's witnessed directory PDF + Adams's
                       # directory PDF + Clark's, Pierce's and Marathon's
                       # directories + St. Croix's own district table +
                       # Chippewa's board-page h-cards + Menominee's joint
                       # County/Town board + Langlade's board page +
                       # Columbia's framed table + Barron's own board.cfm table
                       # + Forest's supervisors page + Florence's board list
                       # + Sawyer's staff directory + Ashland's board page
                       # + Douglas's ordinal table + Iron's member pages
                       # + TEN by dated document); tolerates two dark
MIN_SEATS = 1517       # 1590 today — every supervisory seat Wisconsin files;
                       # the tolerance is the two largest boards
                       # (Dane 37 + Outagamie 36) going dark in one run, which is
                       # what a floor is for — it is never lowered to fit a result
MIN_PHONES_EXTRA = 4   # seats carrying a second number (`phonesExtra`), counted
                       # on the file as written, carried counties included;
                       # measured 2026-10-17: 6 (Green Lake 1, Monroe 2,
                       # Waupaca 3), and the floor is about two thirds of that
MIN_EMAILS = 385       # seats carrying an e-mail, counted on the file as
                       # written, carried counties included; measured
                       # 2026-10-17: 578, 22 of them on a domain that is not a
                       # government's (Clark 17, Florence 5), and the floor is
                       # about two thirds of that
EMAIL_SHAPE = wi_email_rules.EMAIL_SHAPE


def settle_shared_emails(roster):
    """AN ADDRESS ON TWO OR MORE OF ONE COUNTY'S DISTRICTS SHIPS ON ONE AT MOST.

    It ships on the one district whose supervisor's surname its local part
    carries, when exactly one does, and on none of them otherwise — the rule
    is wi_email_rules.settle_shared(), which the other Wisconsin rosters use
    too. An address that names none of the supervisors it is printed for is an
    office's, a clerk's or the board's, printed where a supervisor publishes
    none, and shipping it would give a reader somebody else's inbox in their
    supervisor's name. One that names exactly one of them is that supervisor's,
    printed on a second row by mistake: on 2026-10-17 Ashland printed District
    13's supervisor's address for District 15 as well, and it ships on 13 only.
    The log names the county, the districts and the district that keeps it,
    never the address. Returns the number of rows it emptied.
    """
    places = {}
    for key, row in roster.items():
        if "district" in row and row.get("email"):
            places.setdefault(row["county"], []).append(
                (key, row.get("name") or "", row["email"]))
    emptied = 0
    for county, rows in sorted(places.items()):
        shared = wi_email_rules.settle_shared(rows)
        for keeper, keys in sorted(shared.values(), key=lambda kv: sorted(kv[1])):
            for key in keys:
                if key != keeper:
                    roster[key].pop("email", None)
                    emptied += 1
            districts = ", ".join(str(roster[k]["district"]) for k in sorted(keys))
            if keeper:
                print("  e-mail %-12s one address is printed for districts %s and "
                      "names the supervisor of district %s — it ships there only"
                      % (county, districts, roster[keeper]["district"]),
                      file=sys.stderr)
            else:
                print("  e-mail %-12s one address is printed for districts %s and "
                      "names none of their supervisors, or more than one — it "
                      "ships for none of them" % (county, districts),
                      file=sys.stderr)
    return emptied


def drop_misplaced_emails(roster):
    """AN ADDRESS THAT NAMES ANOTHER SUPERVISOR OF THE COUNTY IS NOT THIS ONE'S.

    wi_email_rules.names_another(): the local part names another supervisor of
    the same county — their surname joined to their initial or first name, or
    standing alone — and does not carry this supervisor's own surname. That is
    the address a page has put on the wrong row. It runs after
    settle_shared_emails(), and on 2026-10-17 it drops nothing: the one row it
    would have caught, Ashland's District 15, has already lost that address to
    the shared rule. The log names the county and district only. Returns the
    number of rows emptied.
    """
    places = {}
    for key, row in roster.items():
        if "district" in row and row.get("name"):
            places.setdefault(row["county"], []).append(key)
    dropped = 0
    for county, keys in sorted(places.items()):
        for key in sorted(keys):
            row = roster[key]
            others = [roster[k]["name"] for k in keys if k != key]
            if row.get("email") and wi_email_rules.names_another(
                    row["email"], row["name"], others):
                row.pop("email")
                dropped += 1
                print("  e-mail %-12s district %s: the address names another "
                      "supervisor of this county and not this one — not shipped"
                      % (county, row["district"]), file=sys.stderr)
    return dropped


def read_on_for(entry):
    """The day the source these names came from was read, per county.

    ONE MEANING IN ALL THREE CASES, which is the whole point of the field: the
    day somebody read the surface these names are on. That is the run's own day
    for a county read live, the capture's day for a county carried from a dated
    document, and the CAPTURE's day — never the run's — for a county read
    through a public archive, where the fetch happened today and the page did
    not.

    AN UNKNOWN RUNG RAISES RATHER THAN INHERITING TODAY. The scraper's ladder
    grows a rung every few counties, and the failure this guards against is a
    new one quietly taking the live branch: a county whose names are months old
    would then ship a date saying they were read this morning, which is worse
    than the silence this field replaces. A rung that wants a date has to say
    which day it earned.

    A COUNTY THAT FAILED THIS RUN CANNOT REACH HERE. The scraper drops it into
    `failures` and it never enters `counties`; main() then carries its SHIPPED
    rows verbatim (carried_counties), whose `readOn` is the day it was last
    actually read, and never passes them through this function. So there is no
    path by which a stale row inherits a fresh date.
    """
    if entry.get("carried_from_document"):
        # The same value the `asOf` sentence is built from, so the machine-
        # readable date and the prose can never disagree.
        return entry["read_on"], None
    read_from = entry.get("read_from") or ""
    if read_from == "live":
        stamp = entry.get("scraped_at")
        if not stamp:
            raise RuntimeError(
                "%s was read live and the scraper recorded no `scraped_at`, so "
                "there is no day to publish — re-run the scraper rather than "
                "dating this row from the clock the builder happens to run on"
                % entry.get("county", "?"))
        return stamp[:10], None
    if read_from.startswith("archive:"):
        # Wayback's own stamp, YYYYMMDDhhmmss. The county's page was served
        # from a capture taken that day; today is when we fetched the capture,
        # which is not the same claim and is not what ships.
        stamp = read_from.split(":", 1)[1]
        if not re.fullmatch(r"\d{8,}", stamp):
            raise RuntimeError("%s: unreadable archive stamp %r"
                               % (entry.get("county", "?"), stamp))
        return "%s-%s-%s" % (stamp[:4], stamp[4:6], stamp[6:8]), "the Internet Archive"
    raise RuntimeError(
        "%s was read by a rung this builder has no date rule for (%r). Add one "
        "to read_on_for() saying which day that rung earns; do not let it fall "
        "through to the live branch." % (entry.get("county", "?"), read_from))


# HOW LONG A COUNTY THIS RUN CANNOT READ MAY KEEP ITS LAST READ. Sixty days is
# the ceiling wi/scripts/wi_coa_staleness.py already holds the Court of Appeals
# roster to, so one instance does not keep two notions of "too old to carry".
# Past it the run fails naming the county, which is the signal a person needs:
# eight weekly misses is not a firewall having a bad week.
CARRY_MAX_DAYS = 60

# A county whose robots.txt refuses the pages this scraper needs is carried with
# no ceiling: the refusal is the county's standing rule, not a bad week, and
# re-reading is not ours to force (Adam's ruling for Tennessee, 2026-12-18).
# Dodge's robots.txt began disallowing its ?const_page= member pages by
# 2026-12-25, when its last read was 63 days old.
ROBOTS_REFUSED = "robots.txt refuses"


def last_read(rows):
    return max((r.get("readOn") or "") for r in rows.values()) or "never"


def failure_for(county, raw):
    for f in raw.get("failures") or []:
        if f.startswith(county + " ("):
            return f.split(": ", 1)[-1]
    return "no failure recorded"


def carried_counties(live, allowed_drops, raw=None, today=None):
    """{county: {key: row}} for every county the shipped file holds and this
    run did not read, unless it was dropped on purpose with --allow-drop.

    Refuses a carry older than CARRY_MAX_DAYS, and a shipped row with no
    `readOn`, since a carry that cannot say when it was read cannot say how
    old it is."""
    try:
        with open(OUT) as f:
            shipped = json.load(f)
    except (OSError, ValueError):
        return {}
    today = today or datetime.date.today()
    out = {}
    for key, row in shipped.items():
        county = row["county"]
        if county in live or county in allowed_drops:
            continue
        out.setdefault(county, {})[key] = row
    for county, rows in out.items():
        stamp = last_read(rows)
        if stamp == "never":
            raise RuntimeError("%s cannot be carried: its shipped rows carry no "
                               "readOn, so nothing says how old they are" % county)
        age = (today - datetime.date.fromisoformat(stamp)).days
        if ROBOTS_REFUSED in failure_for(county, raw or {}):
            # The card would otherwise say "re-read every week", which stopped
            # being true the day the county asked us not to read the page.
            for row in rows.values():
                if "asOf" not in row:
                    row["asOf"] = "the county's own page, captured %s" % row.get("readOn", stamp)
                    row["asOfWhy"] = ("The county asks automated readers not to crawl its "
                                      "site, so this name is a dated capture rather than "
                                      "the weekly re-read the other named counties get.")
            continue
        if age > CARRY_MAX_DAYS:
            raise RuntimeError(
                "%s was last read %s, %d days ago, past the %d-day carry ceiling — "
                "re-read the county's page; pass --allow-drop to drop it deliberately"
                % (county, stamp, age, CARRY_MAX_DAYS))
    return out


def main():
    argv = sys.argv[1:]
    check_only = "--check" in argv
    allowed_drops = {argv[i + 1] for i, a in enumerate(argv) if a == "--allow-drop"}
    with open(GEOMETRY) as f:
        geo = json.load(f)
    drawn = {}
    names = {}
    for feat in geo["features"]:
        p = feat["properties"]
        drawn.setdefault(p["CNTY_FIPS"], set()).add(int(p["SUPERID"]))
        names[p["CNTY_FIPS"]] = p["CNTY_NAME"]

    with open(RAW) as f:
        raw = json.load(f)
    counties = raw["counties"]
    # A COUNTY THIS RUN COULD NOT READ KEEPS WHAT WE ALREADY HAVE (Adam,
    # 2026-09-19: "Preserve data we have already fetched"). Measured 2026-10-08:
    # Vernon, Vilas and Juneau answered this runner 403 while Vernon and Juneau
    # served the same pages to the same client from elsewhere that day, and a
    # floor that counted only LIVE reads failed all 72 counties for it two weeks
    # running, so every card in the state kept the 2026-09-25 file — including
    # the counties whose boards had actually changed. The floor therefore counts
    # the counties the SHIPPED FILE will hold; what bounds a carried county is
    # its age (CARRY_MAX_DAYS below), not the week's luck with a firewall.
    carry = carried_counties(set(e["county"] for e in counties.values()),
                             allowed_drops, raw)
    if len(counties) + len(carry) < MIN_COUNTIES:
        raise RuntimeError("only %d counties scraped and %d carried, floor is %d — %s"
                           % (len(counties), len(carry), MIN_COUNTIES,
                              raw.get("failures")))

    roster = {}
    total = vacant = withheld = 0
    for fips, entry in sorted(counties.items()):
        if fips not in drawn:
            raise RuntimeError("county %s (%s) has members but no districts in the "
                               "shipped geometry" % (fips, entry["county"]))
        if entry["county"] != names[fips]:
            raise RuntimeError("county %s is %r in the geometry and %r in the roster"
                               % (fips, names[fips], entry["county"]))
        want = drawn[fips]
        got = {int(d) for d in entry["districts"]}
        if got != want:
            raise RuntimeError(
                "%s: the roster covers districts %s and the map draws %s — one of the "
                "two publishers has changed; re-read both before shipping"
                % (entry["county"], sorted(got), sorted(want)))
        # A POSITIVE DATE ON EVERY ROW, not the absence of one. Until now the
        # only date in this file was `asOf`, which nine counties carry, so a
        # live-read county said nothing at all about when anybody read it and
        # its freshness was legible only to a reader who had seen a CARRIED
        # county's card and inferred the contrast. Absence is a poor way to
        # state a fact about 1,408 seats.
        read_on, read_via = read_on_for(entry)
        for d, member in entry["districts"].items():
            key = "%s%02d" % (fips, int(d))
            row = {"county": entry["county"], "district": int(d),
                   "readOn": read_on, "sourceUrl": entry["source_url"]}
            # Set only where the read went somewhere other than the county's
            # own live page — today that is the Internet Archive, and the card
            # names it rather than letting an archived capture read as a page
            # the county served this morning.
            if read_via:
                row["readVia"] = read_via
            # Present only for a county the scraper marked as carried from a
            # document rather than read this run. `sourceUrl` is still the
            # page the names came from, so the pair is the whole provenance a
            # reader needs; the exact route lives in the scraper's
            # DOCUMENT_ROSTERS entry and on its NOT RE-READ line.
            if entry.get("carried_from_document"):
                row["asOf"] = "the county's own page, captured %s" % entry["read_on"]
                # WHY it is a capture, where that is not the card's default. The
                # card says a carried roster is dated because the county's site
                # "refuses automated readers", which is true of a captcha and a
                # Cloudflare challenge and false of a county that serves this
                # client and asks it not to crawl (Pepin). A county that states
                # its own reason gets it printed instead.
                if entry.get("why"):
                    row["asOfWhy"] = entry["why"]
            if member.get("withheld"):
                # A SEAT NAMED BY NOBODY BECAUSE TWO PUBLISHERS DISAGREE ABOUT
                # ITS GROUND — never `vacant`, which is a claim the county
                # makes about an empty seat, and never silence, which reads as
                # a lookup that failed. Lincoln district 21 is the case: see
                # district_geometry_witness() in the scraper.
                row["withheld"] = True
                row["withheldWhy"] = member["withheld_why"]
                withheld += 1
            elif member["vacant"]:
                row["vacant"] = True
                vacant += 1
            else:
                row["name"] = member["name"]
                if member["role"]:
                    row["role"] = member["role"]
                # CONTACT RIDES ONLY WHERE ITS COUNTY PUBLISHED IT. The two
                # county-GIS rosters carry an e-mail (and Milwaukee a profile
                # link) on the feature; Taylor's document and Adams's directory
                # carry an e-mail and a phone. The page-scraped counties publish
                # none of it, and an absent field renders nothing rather than a
                # placeholder.
                #
                # `phone` USED TO BE COLLECTED AND SILENTLY DROPPED HERE: the
                # scraper has carried Taylor's seventeen numbers since the day
                # it shipped, its own comment saying a phone is an official
                # contact detail and does ship, and this loop copied `email`
                # and `url` and nothing else. Adding a field to the scraper is
                # not adding it to the app — the two halves have to agree.
                    # where the county STATES the role, when that is not the
                    # page the district list came from (Sheboygan names its
                    # chair on the board's landing page, not its roster table)
                    if member.get("role_url"):
                        row["roleSourceUrl"] = member["role_url"]
                # Contact rides only where its county published it: the two
                # county-GIS rosters carry it as feature attributes, Taylor's
                # comes with its document, and Sheboygan's off the page each
                # supervisor has of their own. A supervisor's ADDRESS is never
                # among these even where the county prints one — it is their
                # home, not an office (the scraper's MEMBER_PAGES comment).
                addr, _why = undeliverable.withhold(
                    member.get("email"), "%s, district %s"
                    % (member.get("name") or "?", row.get("district") or "?"))
                if addr:
                    row["email"] = addr
                if member.get("phone"):
                    row["phone"] = member["phone"]
                # Every further number the county prints beside the supervisor,
                # in the page's order, since 2026-10-17 (the docstring).
                if member.get("phonesExtra"):
                    row["phonesExtra"] = [str(p) for p in member["phonesExtra"]]
                if member.get("url"):
                    row["profileUrl"] = member["url"]
            # THE PAGE THE NAMES WERE ACTUALLY READ FROM, where that is not
            # `sourceUrl`. Adams's twenty supervisors come out of a directory
            # PDF the county links; its board page — the county's own landing
            # page and this row's sourceUrl — names none of them, so a reader
            # who clicks through to check a name finds nothing to check it
            # against. The scraper resolves and records the document it read;
            # dropping that here left the card pointing at the one surface that
            # could not corroborate it.
            if entry.get("document_url"):
                row["documentUrl"] = entry["document_url"]
            roster[key] = row
            total += 1

        # THE SUPERVISORS WHO HOLD NO DISTRICT, under a county-keyed entry
        # beside the districts. Only Menominee has any: its joint County/Town
        # board seats seven, five by ward and two elected countywide, and one
        # of the two is the Vice-Chair. A district-keyed roster has no slot for
        # a member elected countywide, and omitting them ships a five-member
        # board for a seven-member body — the Alexander (Illinois) case, where
        # a card that names fewer people than the body seats has to SAY so
        # rather than let the absence read as completeness. Every district card
        # in the county names them beneath its own supervisor, because a reader
        # in ward 3 is represented by all three.
        #
        # The key is deliberately not a district key: `<fips>-at-large` cannot
        # collide with the seven-digit SUPER_FIPS the districts use, so a card
        # looking up a district can never find this row by accident.
        if entry.get("at_large"):
            roster["%s-at-large" % fips] = {
                "county": entry["county"],
                # The same read date as this county's district rows: the two
                # come off one page in one read, and a row that carried no
                # date while every row beside it did would read as a different
                # kind of fact rather than as the same one.
                "readOn": read_on,
                "sourceUrl": entry["source_url"],
                "atLarge": [
                    dict([("name", m["name"])] + ([("role", m["role"])] if m.get("role") else []))
                    for m in entry["at_large"]
                ],
            }
            if read_via:
                roster["%s-at-large" % fips]["readVia"] = read_via

    # THE CARRIED ROWS GO IN VERBATIM, `readOn` included, so the card goes on
    # printing the day the county was last actually read and never a day it was
    # not. A carried row is counted toward the seat floor exactly as it was the
    # week it was read.
    for county, rows in sorted(carry.items()):
        for key, row in rows.items():
            roster[key] = row
            if "district" in row:
                total += 1
                if row.get("vacant"):
                    vacant += 1
                elif row.get("withheld"):
                    withheld += 1
        print("  carried %-12s %d rows, last read %s — this run could not read it (%s)"
              % (county, len(rows), last_read(rows), failure_for(county, raw)),
              file=sys.stderr)

    if total < MIN_SEATS:
        raise RuntimeError("%d seats resolved, floor is %d" % (total, MIN_SEATS))

    # ONE TELEPHONE NUMBER PER VALUE, on every row the file will hold — the
    # carried ones too, since they ship beside the rest. The error names the
    # county and district only: quoting the value would print into the run log
    # whatever this check exists to keep out of the data.
    bad = []
    for key, row in sorted(roster.items()):
        if "district" in row:
            bad += wi_phone_shape.problems(
                row, "%s district %s" % (row.get("county"), row["district"]))
    if bad:
        raise RuntimeError("%d phone value(s) are not one telephone number: %s"
                           % (len(bad), "; ".join(bad)))
    seconds = sum(1 for row in roster.values() if row.get("phonesExtra"))
    if seconds < MIN_PHONES_EXTRA:
        raise RuntimeError("%d seats carry a second number, floor is %d — a county's "
                           "page has changed and its further numbers are no longer "
                           "being read" % (seconds, MIN_PHONES_EXTRA))

    # ONE ADDRESS PER SUPERVISOR, AND ONLY THEIR OWN: an address on two or
    # more of a county's districts ships only where it names the supervisor
    # (settle_shared_emails), one naming another supervisor of the county is
    # left off (drop_misplaced_emails), and every value left must be one
    # address. The error names the county and district only, for the reason
    # the phone check above gives.
    settle_shared_emails(roster)
    drop_misplaced_emails(roster)
    bad = ["%s district %s" % (row.get("county"), row["district"])
           for key, row in sorted(roster.items())
           if "district" in row and row.get("email") is not None
           and not EMAIL_SHAPE.match(str(row["email"]))]
    if bad:
        raise RuntimeError("%d e-mail value(s) are not one address: %s"
                           % (len(bad), "; ".join(bad)))
    emails = sum(1 for row in roster.values()
                 if "district" in row and row.get("email"))
    if emails < MIN_EMAILS:
        raise RuntimeError("%d seats carry an e-mail, floor is %d — a county's page "
                           "has changed and its addresses are no longer being read"
                           % (emails, MIN_EMAILS))

    for fips, entry in sorted(counties.items()):
        # A county read from anywhere but its own live page says so on the log,
        # so the weekly PR's reviewer can see which rung of the ladder answered.
        read_from = entry.get("read_from", "live")
        if read_from.startswith("archive:"):
            print("  %s: read from the Internet Archive capture of %s"
                  % (entry["county"], read_from.split(":", 1)[1][:8]), file=sys.stderr)

    payload = json.dumps(roster, indent=1, sort_keys=True) + "\n"
    # THE FRESHNESS OF THE WHOLE FILE, IN ONE LINE THE WEEKLY PR'S REVIEWER CAN
    # READ. A healthy run prints one date carrying most of the counties and the
    # carried ones' own older days beside it. A rung that starts answering from
    # somewhere else shows up here as a date or a route nobody expected, which
    # is the point: read_on_for() refuses an UNKNOWN rung, and this catches a
    # known rung whose answer moved.
    per_day = {}
    for row in roster.values():
        per_day.setdefault((row["readOn"], row.get("readVia") or ""), set()).add(row["county"])
    print("  read on: %s" % ", ".join(
        "%s%s (%d)" % (day, " via %s" % via if via else "", len(cs))
        for (day, via), cs in sorted(per_day.items())), file=sys.stderr)
    dated = sorted({r["county"] for r in roster.values() if r.get("asOf")})
    print("county-board-members: %d counties, %d seats (%d named, %d vacant%s, "
          "%d with a phone, %d with a second number, %d with an e-mail)%s%s"
          % (len(counties) + len(carry), total, total - vacant - withheld, vacant,
             ", %d withheld" % withheld if withheld else "",
             sum(1 for row in roster.values() if row.get("phone")), seconds, emails,
             "; carried from a document: %s" % ", ".join(dated) if dated else "",
             "; NOT READ THIS RUN, last read kept: %s" % ", ".join(sorted(carry))
             if carry else ""),
          file=sys.stderr)
    if check_only:
        try:
            with open(OUT) as f:
                shipped = f.read()
        except OSError as e:
            raise RuntimeError("data/app/county-board-members.json is missing (%s)" % e)
        if shipped != payload:
            raise RuntimeError("data/app/county-board-members.json has drifted from the "
                               "scraper's output — re-run the builder")
        print("check: shipped roster matches", file=sys.stderr)
        return
    with open(OUT, "w") as f:
        f.write(payload)
    print("wrote data/app/county-board-members.json", file=sys.stderr)


if __name__ == "__main__":
    main()
