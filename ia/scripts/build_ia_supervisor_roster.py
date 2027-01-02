#!/usr/bin/env python3
"""
Build data/app/ia-supervisor-members.json -- which supervisor holds each county
supervisor district, keyed by 3-digit county FIPS (the same key
ia-county-board-directory.json uses) and read by ia/index.html's County
Supervisor District card.

WHAT IT IS FOR
---------------
data/app/ia-county-officers.json names every county's board but cannot say who
holds WHICH district, because no Iowa publisher attaches a district to a
supervisor's name (four statewide routes measured closed -- see
ia_supervisor_district_scraper.py). This file carries that one missing number
for the counties that publish it themselves, so the district card can name the
supervisor a reader actually elected instead of linking away to a board page.

PLAN 3 COUNTIES ONLY. Iowa Code 331.206: under plan 1 a county elects at large
with no districts, and under plan 2 supervisors are elected COUNTYWIDE and
merely reside in a district. Only under plan 3 does a district elect its own
supervisor, so only there does naming one answer a question the County card's
list does not already answer. Keying a plan 2 district would read as
district-based election, which is precisely what plan 2 is not.

THE PEOPLE COME FROM THE SHIPPED ROSTER, NOT FROM THE COUNTY PAGE. The scraper
recovers only a NUMBER; every name and party here is carried over from
data/app/ia-county-officers.json, which was itself gated against Iowa Code
331.201's legal board sizes and against the seat count in the shipped district
geometry. So a county page cannot introduce a person, only place one -- and
this builder re-checks that placement rather than trusting it:

  * every district 1..N is filled, exactly once,
  * the set of people placed is EXACTLY the set the roster names, and
  * N equals NUMDISTRICTS in data/app/ia-supervisor-districts.json.

A county failing any of these ships nothing and is named in the run's output;
its supervisors keep the unkeyed listing they already have on the County card.
NEVER infer a district from the order a page lists people in -- that is the one
failure mode that produces a complete, confident, wrong answer.

A SHARED NUMBER NEVER RIDES A SUPERVISOR ROW; A SUPERVISOR'S OWN NUMBER DOES.
Most counties publish ONE number for the whole board, which is the courthouse
board office and not a supervisor's line. build_ia_county_officers.py already
hoists that number out of its own member rows into `boardPhone`; this file
carries the same field at COUNTY level so the district card can print it as
"Board office" instead of presenting the switchboard as the direct line of
whichever supervisor the reader's district elected. A number the county prints
beside ONE supervisor and nobody else is a different fact, and since Adam's
ruling of 2026-10-17 -- "if the official government source uses personal phone
numbers, we publish those" -- it ships on that supervisor's row, as the
county's own page prints it, even where it reads as the person's own mobile.
Humboldt is the case that ruling settled: its board page prints five DISTINCT
numbers beside its five supervisors. A row's number is refused if it is the
board's shared number or if two supervisors in one county carry it, because
either is a switchboard and must not read as one person's line. A supervisor's
own E-MAIL rides the same way since the same day (Adam chose "E-mails too"):
the officer roster carries the address a county's board page prints in that
supervisor's block, and an address two supervisors in one county share stops
the build exactly as a shared number does.

A COUNTY MAY ANSWER THE QUESTION IN A LETTER RATHER THAN ON A PAGE. Four
statewide routes are measured closed and some counties publish no page that
names a district at all, so this project writes to the county auditor and asks.
An answer that arrives by e-mail is a county official stating, in writing, which
supervisor each of their own districts elects -- which is a better source than a
board page, not a worse one. It rides CORRESPONDENCE_ROSTERS below and flows
through EXACTLY the three re-checks above: the reply supplies only the pairing,
the names and parties still come from the gated officer roster, and a reply that
names somebody the roster does not, or misses a district, ships nothing. What it
does NOT get is a sourceUrl, because a letter is not a page, and the card
therefore dates it and says where it came from instead of claiming a page this
app re-reads every week. Nothing here re-reads a letter: the entry is dated, it
will go out of date, and that is on the card.

A ROBOTS REFUSAL IS NOT AN OUTAGE. The scraper reads each host's robots.txt
before its first fetch and caches {"robotsRefused": <why>} for a county whose
own file says this client may not read it. That is the site's answer and it
does not heal by next Saturday, so the drop guard below would otherwise fail
this job every week for ever. It is excused -- but only where the refusal is
BOTH reported by this run and recorded in ROBOTS_REFUSED_PRESERVED with what was
measured, because a county newly reported refused is also what a bug in the
robots read looks like, and the floors cannot see two counties leave.

Usage:
    python3 ia/scripts/ia_supervisor_district_scraper.py   # refresh the cache
    python3 ia/scripts/build_ia_supervisor_roster.py
    python3 ia/scripts/build_ia_supervisor_roster.py --check
"""

import datetime as dt
import json
import os
import sys

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # ia/
APP_DATA_DIR = os.path.join(REPO_ROOT, "data", "app")
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".cache",
                     "ia_supervisor_districts_roster.json")

DISTRICTS = os.path.join(APP_DATA_DIR, "ia-supervisor-districts.json")
OFFICERS = os.path.join(APP_DATA_DIR, "ia-county-officers.json")
OUT = os.path.join(APP_DATA_DIR, "ia-supervisor-members.json")

# Floor, not a target: 20 of the 39 plan 3 counties published a keyable page on
# 2026-08-28 (the rest 403, sit behind a captcha, or name no district at all).
TODAY = dt.date.today().isoformat()

# THE FLOORS WERE 12 COUNTIES AND 40 DISTRICTS AND THEY ARE NOW 2 AND 8, WHICH
# IS A GUARD BEING RE-AIMED RATHER THAN LOWERED, AND THE DIFFERENCE MATTERS.
# The old pair floored how many counties this builder keys. That quantity
# collapsed on 2026-10-01 for a measured reason and not because anything broke:
# a county's own district NUMBER turned out not to be this instance's district
# number (NUMBERING_CHECKED below), so the 21 counties that were shipping a
# keyed board were shipping it on an unchecked assumption and three of the four
# counties measured that day had it wrong. What ships now is the counties whose
# numbering has been CHECKED, which is a different quantity with its own floor,
# and the two figures must never be confused: a run that keys twenty counties on
# trust would clear the old floor and would be exactly the defect.
MIN_COUNTIES = 4
MIN_DISTRICTS = 16

# WHETHER A COUNTY'S OWN DISTRICT NUMBER IS THIS INSTANCE'S DISTRICT NUMBER.
#
# This builder joins people to geometry on a NUMBER: the county says "District
# 3" and that name goes on district 3 of ia-supervisor-districts.json, which is
# the Legislative Services Agency's statewide layer. NOTHING HAD EVER CHECKED
# THAT THE TWO NUMBERINGS ARE THE SAME NUMBERING, and measured on 2026-10-01
# they usually are not: of the first four counties checked, three disagreed.
# The agency numbers each county's districts in its own order, this instance
# carries that number straight through, and the county's own page numbers them
# differently -- so a reader was shown the wrong supervisor.
#
# A COUNTY SHIPS A KEYED BOARD ONLY IF IT IS IN THIS TABLE. That is the whole
# mechanism: an entry carries the county's own number -> this layer's number,
# measured, with the date and the witness. An absent county keeps its
# supervisors on the County card, unkeyed, which is true either way.
#
# EACH ENTRY IS AUDITED AGAINST THIS RUN: it FAILS when the county is not a plan
# 3 county in the shipped geometry, when its map is not a bijection of the
# county's 1..N onto the layer's own district ids, or when the geometry seats a
# different number of districts than the map pairs. A map that stops describing
# the shipped layer must be re-measured rather than inherited.
#
# HOW EACH ONE WAS MEASURED, cheapest first. Where a county's page names a TOWN
# or TOWNSHIP per district, the test is one page read plus a point-in-polygon
# test on that place's own published centroid -- no map and no georeferencing.
# Where it publishes only a district map, the map is georeferenced against its
# own town labels rather than traced (ia/scripts/check_county_district_numbering.py).
# Only places are recorded: a supervisor's street address is never written down
# here or anywhere else in this repository.
#
# BUTLER WAS DELIBERATELY ABSENT UNTIL 2026-10-15, AND IS THE REASON THIS
# TABLE DEMANDS A BIJECTION. Thirteen of its fifteen named townships move,
# consistently, as though county 1 <-> layer 2 with 3 fixed -- but Ripley
# Township, which the county's board page puts in its District 3, lies WHOLLY
# inside the layer's district 1, sampled 144 of 144 interior points. A
# renumbering cannot do that, so the two sides were not describing one plan and
# a partial map would have shipped two wrong districts out of three. What
# settled it is how the county actually RAN its 2026 primary: the Secretary of
# State's certified returns list the precincts that voted in each district's
# contest, and those precincts compose this layer's districts exactly (see the
# Butler entry). So the county's elections follow this layer's plan, and the
# township list on its board page is what disagrees.
#
# THE CERTIFIED 2026 PRIMARY IS THE ROUTE THAT REACHES THE MOST COUNTIES. Every
# Plan 3 county has some districts on that ballot, and the Secretary of State's
# Clarity archive (electionresults.iowa.gov/IA/<County>/<eid>/<ver>/reports/
# detailxml.zip) lists, per contest, the precincts entitled to vote in it.
# Matched to this instance's own precinct layer, each district on the ballot is
# placed directly, and AT MOST ONE district may then be placed by elimination
# -- the precincts left over after every contest is placed. A county with two
# or more districts off the ballot is NOT settled this way; the measurement is
# recorded per county in ia/scripts/check_county_district_numbering.py's
# PRECINCT_COUNTIES and re-runs offline. The incumbents who ran in that primary
# are a second witness to the county page's own numbering, since a supervisor
# must live in the district they hold and run for.
NUMBERING_CHECKED = {
    "Linn": {
        "map": {"1": "1", "2": "2", "3": "3"},
        "checked": "2026-12-14",
        "witness": "the county's own district file (ElectionsCountySupervisorDistrict "
                   "on Linn County's open-data portal, to which the auditor's "
                   "office pointed this project on 2026-12-14) draws the same "
                   "three districts under the same numbers: each overlaps this "
                   "layer's same-numbered district at IoU 0.989 to 0.999. The "
                   "five precincts that had looked like a second plan (Cedar "
                   "Rapids 01, 04, 07, 27 and Hiawatha 03) straddle Districts 2 "
                   "and 3 after annexations, the office wrote; the lines did "
                   "not move",
    },
    "Franklin": {
        "map": {"1": "1", "2": "2", "3": "3"},
        "checked": "2026-12-14",
        "witness": "this layer draws Franklin's 2022 plan from the precincts "
                   "that voted in each district's contest (the certified 2 "
                   "June 2026 primary for Districts 1 and 2, the 5 November "
                   "2024 general for District 3), so each district's precincts "
                   "lie wholly inside the same-numbered district; the county's "
                   "board page names a district beside each supervisor and "
                   "Richard Lukensmeyer ran in District 2's 2026 primary",
    },
    "Howard": {
        "map": {"1": "1", "2": "2", "3": "3"},
        "checked": "2026-10-01",
        "witness": "the county's own board page names a residence town beside "
                   "each supervisor; Cresco, Lime Springs and Riceville each "
                   "lie wholly inside one district and all three land in the "
                   "district the county numbers them",
    },
    "Pocahontas": {
        "map": {"1": "2", "2": "1", "3": "3", "4": "5", "5": "4"},
        "checked": "2026-10-01",
        "witness": "the county's own board page composes every district out of "
                   "named townships and communities; 15 township centroids and "
                   "8 city centroids agree on this pairing with no "
                   "contradiction, Laurens settling district 2 and the city of "
                   "Pocahontas district 3",
    },
    "Monona": {
        "map": {"1": "2", "2": "1", "3": "3"},
        "checked": "2026-10-01",
        "witness": "the county's own supervisor-district map states in TEXT, "
                   "per district, every township and city that district "
                   "contains -- nothing on the drawing is read -- and those "
                   "twenty places are exactly the twenty county subdivisions "
                   "the census publishes for the county, so the statement "
                   "partitions the county with nothing left over; all twenty "
                   "interior points agree on this pairing, and the map's own "
                   "legend names the same three supervisors in the same three "
                   "districts as this roster",
    },
    "Lyon": {
        "map": {"1": "5", "2": "4", "3": "1", "4": "3", "5": "2"},
        "checked": "2026-10-01",
        "witness": "the county writes its own PRECINCT numbers into each "
                   "member's title (District 1 - Precinct 9,10, and so on "
                   "through all ten), and this instance's own precinct layer "
                   "names those precincts; each of the ten lies wholly inside "
                   "one of this layer's districts and all five are spoken for, "
                   "with six towns' census centroids independently agreeing on "
                   "every pairing they can speak to",
    },
    "Ida": {
        "map": {"1": "1", "2": "2", "3": "3"},
        "checked": "2026-10-06",
        "witness": "the county's own Ordinance 31 (effective 15 January 2022, "
                   "drawn to the 2020 census) names the townships in each "
                   "district; the ten that lie wholly inside one district "
                   "(Galva and Griggs in 1; Battle, Blaine, Garfield, Hayes, "
                   "Logan, Maple and Silver Creek in 2; Corwin in 3) each have "
                   "a census interior point in the same-numbered district of "
                   "this layer",
    },
    "Washington": {
        "map": {"1": "1", "2": "2", "3": "3", "4": "4", "5": "5"},
        "checked": "2026-10-06",
        "witness": "the county's own district map (county GIS, 2022, drawn to "
                   "the 2020 census, linked by the auditor on 2026-10-01) draws "
                   "and labels the townships in each district; the ten that lie "
                   "wholly inside one (Brighton, Clay, Dutch Creek, Lime Creek "
                   "and Seventy-Six in 1; English River in 2; Crawford, "
                   "Highland, Iowa and Oregon in 3) land in the same-numbered "
                   "district, and the split townships settle 4 and 5: Franklin, "
                   "which the map puts only in 1 and 4, lands in this layer's "
                   "4, and Jackson, only in 2 and 5, lands in its 5",
    },
    "Polk": {
        "map": {"1": "1", "2": "2", "3": "3", "4": "4", "5": "5"},
        "checked": "2026-10-06",
        "witness": "the county's own map server (Elections/Board_of_Supervisors "
                   "on gis4.polkcountyiowa.gov, to which the elections office "
                   "pointed this project on 2026-10-06) publishes the five "
                   "district polygons with each supervisor's name; on a "
                   "160x160 grid over the county, 22,799 of 22,860 sampled "
                   "points (99.7%) get the same number from those polygons "
                   "and this layer, the rest being slivers along shared edges, "
                   "and no number is swapped",
    },
    "Winnebago": {
        "map": {"1": "1", "2": "2", "3": "3"},
        "checked": "2026-10-07",
        "witness": "the county Auditor's office (Lori Jacobs, by e-mail, "
                   "2026-10-06, answering this project's ask) listed the "
                   "precincts in each district: Forest City Wards 1, 2 and 4 "
                   "and Newton Forest in 1; Center, Eden Logan Norway and Mt "
                   "Valley in 2; Buffalo Grant Lincoln, FC3 Forest S3 and "
                   "King Linden in 3; each of this instance's ten Winnebago "
                   "precincts lies inside the same-numbered district of this "
                   "layer (each at least 99.7% of its area)",
    },
    "Sioux": {
        "map": {"1": "1", "2": "2", "3": "3", "4": "4", "5": "5"},
        "checked": "2026-10-07",
        "witness": "the county's own supervisor-district map (Sioux County "
                   "GIS, as of 6 April 2022, sent by the county's GIS "
                   "technician by e-mail on 2026-10-06) labels each district "
                   "and draws its townships; each of this instance's 17 Sioux "
                   "precincts, named for those townships and cities, lies "
                   "inside the same-numbered district of this layer (each at "
                   "least 99.7% of its area): the Settlers-Sioux-Rock-Plato "
                   "and Rock Valley precincts in 4, Lincoln, Sheridan, Grant, "
                   "Capel, Lynn, Floyd and East Orange in 5, the western and "
                   "southern townships in 1, West Branch and Orange City in 2, "
                   "and Sioux Center 2-4 in 3",
    },
    "Osceola": {
        "map": {"1": "1", "2": "2", "3": "3", "4": "4", "5": "5"},
        "checked": "2026-10-07",
        "witness": "the county's own supervisor-district map (the "
                   "Supervisor-Districts_Final document the Auditor linked on "
                   "2026-10-06, posted August 2022) labels District 1 to 5 "
                   "over the county's road grid; fitted to the county's own "
                   "outline, each of this layer's five districts spans the "
                   "same part of the drawing as the same-numbered label, and "
                   "twelve check points (among them Ocheyedan, Harris and "
                   "Melvin in 5, Ashton in 4, and the core of each district) "
                   "all land in the same-numbered district of this layer",
    },
    "Chickasaw": {
        "map": {"1": "1", "2": "2", "3": "3", "4": "4", "5": "5"},
        "checked": "2026-10-07",
        "witness": "the county's own GIS map (its Beacon site's Supervisor "
                   "Districts 2022 layer, labelled District 1 to 5), as the "
                   "operator viewed it in a browser and supplied it on "
                   "2026-10-07 -- that host answers this project's client with "
                   "a managed challenge, so nothing there was fetched; each of "
                   "the five rural precincts in this instance's precinct layer "
                   "lies in the same-numbered district on that map and of this "
                   "layer (Chickasaw North in 1, Bradford in 2, Dayton Richland "
                   "in 3, New Hampton Rural in 4, Lawler-Fredericksburg in 5, "
                   "each at least 99.9% of its area), and the same map's 2022 "
                   "New Hampton ward layer puts Wards 2 and 3 on the west and "
                   "south of town, inside its District 3, and Wards 1 and 4 on "
                   "the east, inside its District 4 -- where this instance's "
                   "precinct layer puts those wards and this layer's 3 and 4",
    },
    "Grundy": {
        "map": {"1": "1", "2": "2", "3": "3", "4": "4", "5": "5"},
        "checked": "2026-10-07",
        "witness": "the county's own precinct and supervisor-district map "
                   "(Auditor Alan Tscherter, by e-mail 2026-10-07, map dated "
                   "2026-02-03) draws each of its seven precincts wholly inside "
                   "one district: 1 and 2 in District 1, 3 and 4 in District 2, "
                   "5 in District 3, 6 in District 4 and 7 (Grundy Center) in "
                   "District 5; this instance's precinct layer puts P1 and P2 "
                   "in this layer's 1, P3 and P4 in 2, P5 in 3, P6 in 4 and P7 "
                   "in 5, each at least 99.9% of its area",
    },
    "Adams": {
        "map": {"1": "1", "2": "2", "3": "3", "4": "4", "5": "5"},
        "checked": "2026-10-08",
        "witness": "the county's own supervisor-district map (sent by its "
                   "election and real estate deputy on 2026-10-08, the second "
                   "of two images, which she said was the right one) labels "
                   "five areas Precinct 1 to 5, each with a population near "
                   "740, so in this county each precinct is a district; "
                   "drawn in the same frame, each lies where this layer's "
                   "same-numbered district does (1 south of Corning, 2 "
                   "through and north-east of Corning, 3 north-central to the "
                   "county line, 4 the west, 5 the east), and this instance's "
                   "precincts ADAMS 1 to 5 each sit at least 99.9% inside the "
                   "same-numbered district of this layer",
    },
    "Mitchell": {
        "map": {"1": "2", "2": "1", "3": "3", "4": "4", "5": "5"},
        "checked": "2026-10-12",
        "witness": "the county Auditor (Rachel Foster, by e-mail, 2026-10-12, "
                   "answering this project's ask) listed the precincts in each "
                   "district: 2, 3 and 11 in 1; 1, 4 and 12 in 2; 5 and 6 in "
                   "3; 7 and 8 in 4; 9 and 10 in 5; each of this instance's "
                   "twelve Mitchell precincts lies at least 99.7% inside one "
                   "district of this layer, and they put the county's 1 in "
                   "this layer's 2 and its 2 in this layer's 1, with 3 to 5 "
                   "the same; the county's own supervisor-district map "
                   "(mitchellcountyelections.iowa.gov, read 2026-10-12) colours "
                   "the same five groups and puts the county's District 1 "
                   "(precincts 2, 3 and 11) on the west side of Osage, where "
                   "this layer's district 2 is",
    },
    "Butler": {
        "map": {"1": "2", "2": "1", "3": "3"},
        "checked": "2026-10-15",
        "witness": ("the Secretary of State's certified 2026 primary returns "
                   "(electionresults.iowa.gov/IA/Butler/126094/374762) list the "
                   "precincts voting in each supervisor contest: District 2 in 1-GR, "
                   "3-DU and 4-AL, all wholly inside this layer's district 1, and "
                   "District 3 in 5-AP, 7-PB and 8-NH, all inside its district 3; "
                   "District 1 was not on that ballot, and the two precincts left, "
                   "2-CL and 6-SR, both lie inside this layer's district 2; the "
                   "incumbents Wayne Dralle and Rusty Eddy ran in Districts 2 and 3, "
                   "where the county's own board page lists them. The board page's "
                   "township list puts Ripley Township in District 3, which the "
                   "precincts the county voted do not"),
    },
    "Madison": {
        "map": {"1": "1", "2": "2", "3": "3"},
        "checked": "2026-10-15",
        "witness": ("the Secretary of State's certified 2026 primary returns "
                   "(electionresults.iowa.gov/IA/Madison/126143/375499) list the "
                   "precincts voting in each supervisor contest: District 1's four "
                   "precincts all lie wholly inside this layer's district 1 and "
                   "District 3's three inside its district 3; District 2 was not on "
                   "that ballot, and the three precincts left, Lincoln NE and "
                   "Winterset's North and South wards, all lie inside this layer's "
                   "district 2"),
    },
    "Sac": {
        "map": {"1": "1", "2": "2", "3": "3"},
        "checked": "2026-10-15",
        "witness": ("the Secretary of State's certified 2026 primary returns "
                   "(electionresults.iowa.gov/IA/Sac/126163/374521) list the "
                   "precincts voting in each supervisor contest: District 2's three "
                   "precincts all lie wholly inside this layer's district 2 and "
                   "District 3's three inside its district 3; District 1 was not on "
                   "that ballot, and the three precincts left, Early, Odebolt and "
                   "Schaller, all lie inside this layer's district 1; the incumbents "
                   "Mike Fischer and Jim Wissler ran in Districts 2 and 3, where the "
                   "county's own board page lists them"),
    },
    "Taylor": {
        "map": {"1": "1", "2": "2", "3": "3"},
        "checked": "2026-10-15",
        "witness": ("the Secretary of State's certified 2026 primary returns "
                   "(electionresults.iowa.gov/IA/Taylor/126169/374410) list the "
                   "precincts voting in each supervisor contest: District 1 in "
                   "Precincts 1, 4 and 5, all wholly inside this layer's district 1, "
                   "and District 3 in Precinct 3, inside its district 3; District 2 "
                   "was not on that ballot, and the one precinct left, Precinct 2, "
                   "lies inside this layer's district 2; the incumbent Jack Beggs "
                   "ran in District 3, where the county's own board page lists him"),
    },
    "Humboldt": {
        "map": {"1": "1", "2": "2", "3": "3", "4": "4", "5": "5"},
        "checked": "2026-10-16",
        "witness": ("the county's own 2021 supervisor district map, sent to "
                   "this project by the county on 2026-10-16 in answer to its "
                   "letter, colours every section by district and names each "
                   "district's supervisor, the same five the county's board page "
                   "names; all twelve townships' and eight towns' census interior "
                   "points each land in this layer's district with the number "
                   "the map paints there, every district spoken for"),
    },
    "Cass": {
        "map": {"1": "1", "2": "2", "3": "3", "4": "4", "5": "5"},
        "checked": "2026-10-07",
        "witness": "the county's own Resolution 2022-12 (posted on "
                   "casscountyia.gov, read 2026-10-07) names the precincts "
                   "in each district: 1 Atlantic Ward 1 and precinct 8 "
                   "(Brighton, Grove, Pymosa, Washington, Marne), 2 Atlantic "
                   "Wards 2 and 3, 3 Atlantic Wards 4 and 5, 4 Bear "
                   "Grove/Cass/Lewis, Noble/Pleasant/Griswold and East "
                   "Massena, 5 Anita-Wiota, Union/Cumberland and West "
                   "Massena; each of this instance's 12 Cass precincts lies "
                   "inside the same-numbered district of this layer (each at "
                   "least 99.3% of its area)",
    },
    # JONES AND TAMA ARE IDENTITY BY CONSTRUCTION, and the witness says why
    # rather than claiming a measurement that was not made: this layer's
    # districts for both counties ARE the county's own drawing, numbered by the
    # county (build_county_supplied_supervisor_districts.py), so the number on
    # the drawing and the number on the county's board page are one county's
    # two statements about one plan.
    "Jones": {
        "map": {"1": "1", "2": "2", "3": "3", "4": "4", "5": "5"},
        "checked": "2026-10-07",
        "witness": "this layer's Jones districts are the county's own "
                   "supervisor-district file (county GIS, BOS_2022, sent by "
                   "the county on 2026-10-06), each polygon carrying the "
                   "county's own DIST_ID, and the county's board page numbers "
                   "its supervisors in that same plan",
    },
    "Tama": {
        "map": {"1": "1", "2": "2", "3": "3", "4": "4", "5": "5"},
        "checked": "2026-10-07",
        "witness": "this layer's Tama districts are drawn from the county's "
                   "own 2025 supervisor-district map (sent by the auditor on "
                   "2026-10-06), each district taking the number the map's "
                   "own legend gives its colour, and four of the five match "
                   "the Legislative Services Agency's published population "
                   "for the same-numbered district exactly",
    },
    # THE CERTIFIED 2024 GENERAL AND 2026 PRIMARY TOGETHER (checked 2026-10-26).
    # Each county below is in ia/scripts/check_county_district_numbering.py's
    # PRECINCT_COUNTIES, which re-runs the placement offline: the Secretary of
    # State's certified returns list the precincts voting in each supervisor
    # contest, and between the two elections every district of these counties
    # was on a ballot, so no district is placed by elimination. A precinct
    # named in both elections is named in the same district both times.
    "Adair": {
        "map": {"1": "1", "2": "2", "3": "3", "4": "4", "5": "5"},
        "checked": "2026-10-26",
        "witness": ("the Secretary of State's certified 2024 general and 2026 primary "
                    "returns list the precincts voting in each supervisor contest; "
                    "between them every one of the county's 5 districts was on a "
                    "ballot, and each of this instance's 5 Adair precincts lies wholly "
                    "inside the district of this layer that pairing names (the same "
                    "number throughout)"),
    },
    "Calhoun": {
        "map": {"1": "1", "2": "3", "3": "2"},
        "checked": "2026-10-26",
        "witness": ("the Secretary of State's certified 2024 general and 2026 primary "
                    "returns list the precincts voting in each supervisor contest; "
                    "between them every one of the county's 3 districts was on a "
                    "ballot, and each of this instance's 6 Calhoun precincts lies "
                    "wholly inside the district of this layer that pairing names (1 of "
                    "3 numbers the same)"),
    },
    "Cerro Gordo": {
        "map": {"1": "2", "2": "1", "3": "3"},
        "checked": "2026-10-26",
        "witness": ("the Secretary of State's certified 2024 general and 2026 primary "
                    "returns list the precincts voting in each supervisor contest; "
                    "between them every one of the county's 3 districts was on a "
                    "ballot, and each of this instance's 23 Cerro Gordo precincts lies "
                    "wholly inside the district of this layer that pairing names (1 of "
                    "3 numbers the same)"),
    },
    "Floyd": {
        "map": {"1": "3", "2": "2", "3": "1"},
        "checked": "2026-10-26",
        "witness": ("the Secretary of State's certified 2024 general and 2026 primary "
                    "returns list the precincts voting in each supervisor contest; "
                    "between them every one of the county's 3 districts was on a "
                    "ballot, and each of this instance's 8 Floyd precincts lies wholly "
                    "inside the district of this layer that pairing names (1 of 3 "
                    "numbers the same)"),
    },
    "Guthrie": {
        "map": {"1": "1", "2": "2", "3": "3", "4": "4", "5": "5"},
        "checked": "2026-10-26",
        "witness": ("the Secretary of State's certified 2024 general and 2026 primary "
                    "returns list the precincts voting in each supervisor contest; "
                    "between them every one of the county's 5 districts was on a "
                    "ballot, and each of this instance's 6 Guthrie precincts lies "
                    "wholly inside the district of this layer that pairing names (the "
                    "same number throughout)"),
    },
    "Hamilton": {
        "map": {"1": "1", "2": "2", "3": "3"},
        "checked": "2026-10-26",
        "witness": ("the Secretary of State's certified 2024 general and 2026 primary "
                    "returns list the precincts voting in each supervisor contest; "
                    "between them every one of the county's 3 districts was on a "
                    "ballot, and each of this instance's 7 Hamilton precincts lies "
                    "wholly inside the district of this layer that pairing names (the "
                    "same number throughout)"),
    },
    "Kossuth": {
        "map": {"1": "3", "2": "4", "3": "5", "4": "1", "5": "2"},
        "checked": "2026-10-26",
        "witness": ("the Secretary of State's certified 2024 general and 2026 primary "
                    "returns list the precincts voting in each supervisor contest; "
                    "between them every one of the county's 5 districts was on a "
                    "ballot, and each of this instance's 20 Kossuth precincts lies "
                    "wholly inside the district of this layer that pairing names (0 of "
                    "5 numbers the same)"),
    },
    "Lee": {
        "map": {"1": "1", "2": "2", "3": "3", "4": "4", "5": "5"},
        "checked": "2026-10-26",
        "witness": ("the Secretary of State's certified 2024 general and 2026 primary "
                    "returns list the precincts voting in each supervisor contest; "
                    "between them every one of the county's 5 districts was on a "
                    "ballot, and each of this instance's 22 Lee precincts lies wholly "
                    "inside the district of this layer that pairing names (the same "
                    "number throughout)"),
    },
    "Montgomery": {
        "map": {"1": "1", "2": "2", "3": "3", "4": "4", "5": "5"},
        "checked": "2026-10-26",
        "witness": ("the Secretary of State's certified 2024 general and 2026 primary "
                    "returns list the precincts voting in each supervisor contest; "
                    "between them every one of the county's 5 districts was on a "
                    "ballot, and each of this instance's 7 Montgomery precincts lies "
                    "wholly inside the district of this layer that pairing names (the "
                    "same number throughout)"),
    },
    "Palo Alto": {
        "map": {"1": "4", "2": "1", "3": "2", "4": "5", "5": "3"},
        "checked": "2026-10-26",
        "witness": ("the Secretary of State's certified 2024 general and 2026 primary "
                    "returns list the precincts voting in each supervisor contest; "
                    "between them every one of the county's 5 districts was on a "
                    "ballot, and each of this instance's 8 Palo Alto precincts lies "
                    "wholly inside the district of this layer that pairing names (0 of "
                    "5 numbers the same); the county's own supervisor-district map, "
                    "fitted to seven towns, gives the same pairing"),
    },
    "Warren": {
        "map": {"1": "1", "2": "2", "3": "3", "4": "4", "5": "5"},
        "checked": "2026-10-26",
        "witness": ("the Secretary of State's certified 2024 general and 2026 primary "
                    "returns list the precincts voting in each supervisor contest; "
                    "between them every one of the county's 5 districts was on a "
                    "ballot, and each of this instance's 40 Warren precincts lies "
                    "wholly inside the district of this layer that pairing names (the "
                    "same number throughout)"),
    },
    "Webster": {
        "map": {"1": "1", "2": "2", "3": "3", "4": "4", "5": "5"},
        "checked": "2026-10-26",
        "witness": ("the Secretary of State's certified 2024 general and 2026 primary "
                    "returns list the precincts voting in each supervisor contest; "
                    "between them every one of the county's 5 districts was on a "
                    "ballot, and each of this instance's 19 Webster precincts lies "
                    "wholly inside the district of this layer that pairing names (the "
                    "same number throughout); second witness: the county Auditor "
                    "(Krystal Lloyd, by e-mail, 2026-12-23) listed the precincts in "
                    "each district, and all 23 townships and 12 Fort Dodge precincts "
                    "she names fall in the same-numbered district of this pairing"),
    },
    "Winneshiek": {
        "map": {"1": "1", "2": "2", "3": "3", "4": "4", "5": "5"},
        "checked": "2026-10-26",
        "witness": ("the Secretary of State's certified 2024 general and 2026 primary "
                    "returns list the precincts voting in each supervisor contest; "
                    "between them every one of the county's 5 districts was on a "
                    "ballot, and each of this instance's 12 Winneshiek precincts lies "
                    "wholly inside the district of this layer that pairing names (the "
                    "same number throughout)"),
    },
    "Worth": {
        "map": {"1": "1", "2": "2", "3": "3"},
        "checked": "2026-10-26",
        "witness": ("the Secretary of State's certified 2024 general and 2026 primary "
                    "returns list the precincts voting in each supervisor contest; "
                    "between them every one of the county's 3 districts was on a "
                    "ballot, and each of this instance's 7 Worth precincts lies wholly "
                    "inside the district of this layer that pairing names (the same "
                    "number throughout)"),
    },
}

# WHAT A COUNTY TOLD US IN WRITING.
#
# Each entry is one county official's own answer to this project's ask, naming
# which supervisor each district elects. The pairing is all it supplies: every
# name and party below is still looked up in ia-county-officers.json, and the
# three re-checks in the loop are applied unchanged -- so an entry that names a
# person the gated roster does not name, or that misses a district, ships
# nothing rather than overriding anything.
#
# AN ENTRY IS AUDITED AGAINST THIS RUN, like every other recorded exception in
# this repo. It FAILS when the county is not a plan 3 county in the shipped
# geometry (orphaned), and it FAILS when the scraper has started keying the
# county from its own page (stale -- a published page is the better source and
# the letter should be retired in favour of it).
CORRESPONDENCE_ROSTERS = {
    "Osceola": {
        "districts": {
            "1": "LeRoy DeBoer",
            "2": "Jayson Vande Hoef",
            "3": "Mike Schulte",
            "4": "Jerry Helmers",
            "5": "Jeff Loring",
        },
        "readOn": "2026-10-06",
        "why": (
            "Osceola County Auditor Rochelle Van Tilburg, by e-mail, "
            "2026-10-01, answering this project's ask: 'Following is the "
            "supervisor by district' followed by all five pairings. On "
            "2026-10-06 she corrected that list by e-mail: Jerry Helmers is "
            "District 4 and Jeff Loring District 5, the first list having "
            "the two swapped. Districts 1-3 are unchanged. The county's own "
            "board page lists its five supervisors and attaches no district "
            "to any of them, which is why it was asked. This entry was never "
            "shown to a reader with the swap, because Osceola's numbering was "
            "not yet in NUMBERING_CHECKED and its board shipped unkeyed."),
        "cardNote": (
            "Osceola County's auditor gave this pairing by e-mail on 1 "
            "October 2026 and corrected it on 6 October; the county "
            "publishes no page that names a district, so this app has no "
            "page to re-read."),
    },
    "Cass": {
        "districts": {
            "1": "Stephen Green",
            "2": "Mark O'Brien",
            "3": "Wendy Richter",
            "4": "Steve Baier",
            "5": "Bernard Pettinger",
        },
        "readOn": "2026-10-07",
        "why": (
            "Cass County Auditor Kathy Somers, by e-mail, 2026-10-01, "
            "answering this project's ask: the pairing came as an inline "
            "image headed 'Cass County Board of Supervisors', which this "
            "project's tools could not open until the operator supplied the "
            "image itself on 2026-10-07; it names one supervisor for each of "
            "districts 1 to 5. The county's own "
            "board page lists its five supervisors and attaches no district "
            "to any of them, which is why it was asked."),
        "cardNote": (
            "Cass County's auditor gave this pairing by e-mail on 1 October "
            "2026; the county publishes no page that names a district, so "
            "this app has no page to re-read."),
    },
    "Ida": {
        # Transcribed from the reply exactly as the county wrote it, INCLUDING
        # "Devlun Whiteing", which the gated roster spells "Devlun P.
        # Whiteing". The resolution below turns that into the roster's own
        # spelling, prints the join every run, and refuses an ambiguous one.
        "districts": {
            "1": "Creston Schubert",
            "2": "Kyle Rohlk",
            "3": "Devlun Whiteing",
        },
        "readOn": "2026-10-01",
        "why": (
            "Ida County Auditor Kristy Gilbert, by e-mail, 2026-10-01, "
            "answering this project's ask: 'Here is their district "
            "information.' followed by all three pairings. The county's own "
            "board page names its three supervisors and attaches no district "
            "to any of them, which is why it was asked."),
        "cardNote": (
            "Ida County's auditor gave this pairing by e-mail on 1 October "
            "2026; the county publishes no page that names a district, so "
            "this app has no page to re-read."),
    },
    "Sioux": {
        # Transcribed from the reply exactly as the county wrote it, INCLUDING
        # "Carl Vande Weerd", which the gated roster spells "Carl L. Vande
        # Weerd". The resolution below turns that into the roster's own
        # spelling, prints the join every run, and refuses an ambiguous one.
        "districts": {
            "1": "John Degen",
            "2": "Jerry Muilenburg",
            "3": "Dan Altena",
            "4": "Carl Vande Weerd",
            "5": "Craig Hoftyzer",
        },
        "readOn": "2026-10-01",
        "why": (
            "The Sioux County Auditor's office, by e-mail, 2026-10-01, "
            "answering this project's ask: a table headed '2026 Board of "
            "Supervisors' pairing each of the five names with 'Sioux County "
            "District <n>'. Sent from joevt@siouxcounty.org, copying the "
            "auditor@siouxcounty.org account the ask was addressed to. "
            "Sioux's own host fronts robots.txt with a 202 sgcaptcha "
            "challenge, which is an access control, so this project reads no "
            "page of that site at all -- the letter is the only route to the "
            "pairing, and there is no page for a weekly run to re-read."),
        "cardNote": (
            "Sioux County's auditor's office gave this pairing by e-mail on 1 "
            "October 2026; this app reads no page of the county's own site, "
            "so it has no page to re-read."),
    },
}

# WHAT THE CERTIFIED RESULTS SAY.
#
# A plan 3 supervisor must live in the district they hold, and the same is true
# of the district they run for, so a sitting supervisor who WON a district's
# seat in the 2024 general election, or who RAN for a district's seat in the
# 2026 primary, holds that district. Both are read off the Secretary of State's
# certified returns (electionresults.iowa.gov), the same archives whose
# precinct lists settle these counties' numbering above. A 2024 winner's term
# runs to January 2029; a 2026 primary candidate is the sitting supervisor until
# January 2027 whether or not they won it, so these entries go out of date when
# the 2026 winners take office, and the roster check below is what says so: a
# new name on the county's own board page no longer matches the names placed
# here, the county stops keying, and the drop guard stops the weekly build for a
# person to read the November results.
#
# `byElimination` is the one district neither ballot settled for a sitting
# supervisor (its seat was contested in 2026 by people not on the board). The
# builder fills it with the one roster name not placed anywhere else, and stops
# if there is not exactly one. Names are written as the results print them and
# joined to the roster on a unique surname, exactly as a letter's are.
#
# Audited like the letters: an entry FAILS when its county is not a plan 3
# county, and FAILS when the scraper keys the county's own page, because a page
# the county publishes is re-read every week and these are not.
RESULTS_ROSTERS = {
    "Linn": {
        "districts": {"1": "Kirsten Running-Marquardt", "2": "Sami Scheetz",
                      "3": "Brandy Zumbach Meisheid"},
        "evidence": "won 3 in the 2024 general; ran in 1 and 2 in the 2026 "
                    "primary",
    },
    "Adair": {
        "districts": {"1": "Matt Wedemeyer", "2": "Jodie Hoadley",
                      "3": "Jerry Walker", "4": "Nathan Ross Baier",
                      "5": "Michael Christoffersen"},
        "evidence": "won 1, 3 and 5 in the 2024 general; ran in 2 and 4 in the "
                    "2026 primary",
    },
    "Calhoun": {
        "districts": {"1": "David George", "2": "Scott Jacobs",
                      "3": "Cory Ridgely"},
        "evidence": "won 1 and 3 in the 2024 general; ran in 2 in the 2026 "
                    "primary",
    },
    "Guthrie": {
        "districts": {"2": "Brian Johnson", "3": "Maggie Armstrong",
                      "4": "Steve Smith", "5": "Mike Dickson"},
        "byElimination": "1",
        "evidence": "won 2 and 5 in the 2024 general; ran in 3 and 4 in the "
                    "2026 primary; district 1's 2026 primary named nobody on "
                    "the board",
    },
    "Hamilton": {
        "districts": {"1": "Mary Clausen", "2": "April Ely", "3": "Rick Young"},
        "evidence": "won 1 and 2 in the 2024 general; ran in 3 in the 2026 "
                    "primary",
    },
    "Lee": {
        "districts": {"1": "Denise Fraise", "2": "Tim Wondra",
                      "4": "Garry W. Seyb", "5": "Ginger Knisley"},
        "byElimination": "3",
        "evidence": "won 1, 4 and 5 in the 2024 general; ran in 2 in the 2026 "
                    "primary; district 3's 2026 primary named nobody on the "
                    "board",
    },
    "Montgomery": {
        "districts": {"1": "Charla A. Schmid", "2": "Mike Olson",
                      "3": "Bryant Amos", "5": "Alex Burton"},
        "byElimination": "4",
        "evidence": "won 3 and 5 in the 2024 general; ran in 1 and 2 in the "
                    "2026 primary; district 4's 2026 primary named nobody on "
                    "the board",
    },
    "Palo Alto": {
        "districts": {"1": "Keith Wirtz", "2": "Craig Merrill",
                      "3": "Roger Faulstick", "4": "Ronald Graettinger",
                      "5": "Linus Solberg"},
        "evidence": "won 3 and 4 in the 2024 general; ran in 1, 2 and 5 in "
                    "the 2026 primary",
    },
    # Floyd and Warren RETIRED 2026-11-25: the scraper keys each county's own
    # page now (Floyd's agrees with the results on 1 and 3 and names 2).
}
RESULTS_READ_ON = "2026-10-26"
RESULTS_CARD_NOTE = (
    "Which district each supervisor holds comes from the Secretary of State's "
    "certified results for the 2024 general election and the 2026 primary, "
    "since a supervisor must live in the district they hold and in the one "
    "they run for. No county page this app can read names the districts.")

# A ROBOTS REFUSAL IS A RECORDED DROP -- NOT AN OUTAGE, AND NOT A BLANKET
# EXCUSE EITHER.
#
# The scraper reads each host's robots.txt before its first fetch and writes
# {"robotsRefused": <why>} for a county it may not read. That is the site's own
# answer and it does not heal by next Saturday, so the drop guard below would
# otherwise fail this job every week for ever, or be dulled into ignoring every
# county that vanishes.
#
# But a county the scraper has JUST STARTED reporting as refused is also
# exactly what a bug in the robots read looks like -- and the floors above
# cannot see it: they are sized for the file, so two or three counties
# disappearing clears them with room to spare. That is the Grundy shape, and
# the whole reason this file reads the roster it is about to overwrite.
#
# So a refusal excuses a drop only where it is BOTH reported by this run AND
# recorded here with what was measured and when. Every entry prints on every
# run; an entry whose county keys again is STALE and FAILS, and one naming a
# county that is not a plan 3 county any more is ORPHANED and FAILS. Neither
# can sit here quietly after it stops being true.
ROBOTS_REFUSED_PRESERVED = {
    "Bremer": {
        "why": (
            "2026-09-13: bremercounty.iowa.gov and www.bremercounty.iowa.gov "
            "both answer HTTP 500 on /robots.txt -- five reads over 40 s -- "
            "while the site's own home page serves 178 KB. RFC 9309 and this "
            "project file a 5xx on robots.txt as disallow-all, so a broken "
            "endpoint on a working site costs the county until it is fixed. "
            "Re-verified 2026-09-19 on both spellings, still 500. Retires "
            "itself on the run that URL answers."),
        "cardNote": (
            "Bremer County's robots.txt has not been readable since 13 "
            "September 2026, which this app reads as a refusal, so it no "
            "longer re-reads the county's board page."),
        "seedReadOn": "2026-08-28",
    },
    "Hamilton": {
        "why": (
            "2026-09-13: hamiltoncounty.iowa.gov redirects /robots.txt to its "
            "CMS vendor's per-tenant path, "
            "cms2.revize.com/revize/hamiltonia/robots.txt -- Hamilton's own "
            "file rather than Revize's -- which gives five named search-engine "
            "tokens Allow: / and `*` Disallow: /. No token this repo sends is "
            "a vendor crawler token, so `*` binds us. Re-verified 2026-09-19 "
            "on both spellings, still Disallow."),
        "cardNote": (
            "Hamilton County's robots.txt asks automated clients not to read "
            "the site, so this app no longer re-reads the county's board "
            "page."),
        "seedReadOn": "2026-08-28",
    },
}

# THE SEED DATES ARE MEASURED, NOT ASSUMED. Both counties' records were last
# written to ia-supervisor-members.json by commit bce3108 on 2026-08-28 -- the
# last weekly run that read them before the refusals were recorded -- so that
# is the day the shipped names were last confirmed against the county's own
# page, and it is what a preserved card shows a reader. After the first run
# under this change the date rides the file itself as `readOn` and these seeds
# are never consulted again.


def surname(name):
    """The last word of a name, ignoring a title the roster writes after a
    comma ("Tim Wondra, D.C.")."""
    return name.split(",")[0].split()[-1].lower()


def join_names(county, written_by_dist, board, who):
    """Turn names as a letter or a results file writes them into the gated
    roster's own spelling: an exact match, else a UNIQUE surname. The join is
    printed every run, and an ambiguous or unmatched name stops the build."""
    names = {m["name"] for m in board}
    resolved = {}
    for dist, written in written_by_dist.items():
        if written in names:
            resolved[dist] = written
            continue
        hits = sorted(n for n in names if surname(n) == surname(written))
        if len(hits) != 1:
            raise RuntimeError(
                "%s district %s: %s wrote %r, which the gated roster does not "
                "carry, and %d roster name(s) share the surname %r (%s). "
                "Settle it by hand rather than guessing."
                % (county, dist, who, written, len(hits), surname(written),
                   ", ".join(hits) or "none"))
        print("  name joined   %-12s district %s: %s wrote %r, the gated "
              "roster spells it %r -- the roster's spelling ships"
              % (county, dist, who, written, hits[0]), file=sys.stderr)
        resolved[dist] = hits[0]
    return resolved


def load(path, what):
    try:
        with open(path) as f:
            return json.load(f)
    except OSError as e:
        raise RuntimeError("no %s at %s (%s)" % (what, path, e))


def main():
    check_only = "--check" in sys.argv[1:]

    feats = load(DISTRICTS, "supervisor districts")["features"]
    fips_by_county, seats_by_county, plan_by_county = {}, {}, {}
    for feat in feats:
        p = feat["properties"]
        fips_by_county[p["COUNTY"]] = p["FIPS"]
        seats_by_county[p["COUNTY"]] = p.get("NUMDISTRICTS")
        plan_by_county[p["COUNTY"]] = p.get("PLANTYPE")

    officers = load(OFFICERS, "county officers")
    board_by_county, board_phone_by_county = {}, {}
    for rec in officers.values():
        if rec.get("supervisors"):
            board_by_county[rec["county"]] = rec["supervisors"]
        if rec.get("boardPhone"):
            board_phone_by_county[rec["county"]] = rec["boardPhone"]

    cache = load(CACHE, "supervisor district cache -- run the scraper first")

    # CORRESPONDENCE_ROSTERS joins the cache rather than bypassing it, so an
    # answer given in a letter is gated exactly as one read off a page is.
    plan3 = {c for c, plan in plan_by_county.items() if plan == "PLAN 3"}

    # NUMBERING_CHECKED is audited before anything is keyed, so a map that has
    # stopped describing the shipped layer stops the build rather than silently
    # placing a name in a district that is not there.
    layer_ids = {}
    for feat in feats:
        p = feat["properties"]
        layer_ids.setdefault(p["COUNTY"], set()).add(p["DISTRICT"])
    for county in sorted(NUMBERING_CHECKED):
        rec = NUMBERING_CHECKED[county]
        if county not in plan3:
            raise RuntimeError(
                "NUMBERING_CHECKED names %s, which is not a plan 3 county in the "
                "shipped geometry -- the entry is orphaned and should go" % county)
        own, theirs = sorted(rec["map"]), sorted(rec["map"].values())
        if own != [str(i) for i in range(1, len(own) + 1)]:
            raise RuntimeError(
                "NUMBERING_CHECKED[%s] keys %s, which is not the county's own "
                "1..N" % (county, own))
        if sorted(set(theirs)) != theirs:
            raise RuntimeError(
                "NUMBERING_CHECKED[%s] sends two of the county's districts to "
                "one of this layer's -- a map is a bijection or it is not a "
                "measurement" % county)
        if set(theirs) != layer_ids.get(county, set()):
            raise RuntimeError(
                "NUMBERING_CHECKED[%s] pairs this layer's %s, but the shipped "
                "geometry draws %s for that county. Re-measure rather than "
                "inherit." % (county, theirs, sorted(layer_ids.get(county, ()))))
        print("  numbering      %-12s county %s -> this layer %s (checked %s)"
              % (county, ",".join(own), ",".join(rec["map"][d] for d in own),
                 rec["checked"]), file=sys.stderr)
    for county in sorted(CORRESPONDENCE_ROSTERS):
        told = CORRESPONDENCE_ROSTERS[county]
        if county not in plan3:
            raise RuntimeError(
                "CORRESPONDENCE_ROSTERS names %s, which is not a plan 3 county in "
                "the shipped geometry -- the entry is orphaned and should go"
                % county)
        if (cache.get(county) or {}).get("districts"):
            raise RuntimeError(
                "CORRESPONDENCE_ROSTERS names %s, but the scraper keyed its own "
                "page this run -- the entry is stale. Retire it: a page the county "
                "publishes is the better source and is re-read every week."
                % county)
        # THE TABLE IS A TRANSCRIPT OF THE LETTER, NOT OF THE ROSTER, so it
        # may spell a name the way the county's own auditor typed it -- Ida
        # wrote "Devlun Whiteing" where the gated roster has "Devlun P.
        # Whiteing". Silently accepting either would be a normalisation nobody
        # can see; silently FAILING would discard a county's own answer over a
        # middle initial. So a name the roster does not carry is joined on a
        # UNIQUE surname, the join is PRINTED on every run, and an ambiguous
        # or unmatched one stops the build. The ROSTER'S spelling is what
        # ships, because the roster is the gated source for who these people
        # are and the letter is the source for which district each holds.
        resolved = join_names(county, told["districts"],
                              board_by_county.get(county) or [], "the county")
        cache[county] = {"districts": resolved, "readOn": told["readOn"]}
        print("  from a letter  %-12s %d district(s), %s"
              % (county, len(resolved), told["why"]), file=sys.stderr)
    for county in sorted(RESULTS_ROSTERS):
        told = RESULTS_ROSTERS[county]
        if county not in plan3:
            raise RuntimeError(
                "RESULTS_ROSTERS names %s, which is not a plan 3 county in the "
                "shipped geometry -- the entry is orphaned and should go"
                % county)
        if county not in NUMBERING_CHECKED:
            raise RuntimeError(
                "RESULTS_ROSTERS names %s, whose numbering is not in "
                "NUMBERING_CHECKED -- the results' district numbers are the "
                "county's own and mean nothing here until they are" % county)
        if (cache.get(county) or {}).get("districts"):
            raise RuntimeError(
                "RESULTS_ROSTERS names %s, but the scraper keyed its own page "
                "this run -- the entry is stale. Retire it: a page the county "
                "publishes is re-read every week." % county)
        board = board_by_county.get(county) or []
        resolved = join_names(county, told["districts"], board,
                              "the certified results")
        gap = told.get("byElimination")
        if gap:
            left = sorted({m["name"] for m in board} - set(resolved.values()))
            if gap in resolved or len(left) != 1:
                raise RuntimeError(
                    "RESULTS_ROSTERS[%s] places district %s by elimination, but "
                    "%d roster name(s) are left over (%s) -- elimination needs "
                    "exactly one" % (county, gap, len(left), ", ".join(left)))
            resolved[gap] = left[0]
            print("  by elimination %-12s district %s: %s, the one supervisor "
                  "no ballot placed elsewhere" % (county, gap, left[0]),
                  file=sys.stderr)
        # A county whose own host refuses this client keeps that verdict on
        # its entry, so the refusal is still reported and still audited; the
        # results are read from the Secretary of State's host, not the county's.
        was_refused = (cache.get(county) or {}).get("robotsRefused")
        cache[county] = {"districts": resolved, "readOn": RESULTS_READ_ON,
                         "fromResults": True}
        if was_refused:
            cache[county]["robotsRefused"] = was_refused
        print("  from results   %-12s %d district(s): %s"
              % (county, len(resolved), told["evidence"]), file=sys.stderr)

    # THE ROSTER THIS RUN IS ABOUT TO OVERWRITE, read in FULL rather than as
    # district counts. It is two things at once: the Grundy guard below still
    # asks whether a county that shipped last week keyed nothing this week,
    # and the preservation pass needs the county's actual records to carry
    # forward. Reading it once, here, is what lets both happen before the
    # floors are measured -- a preserved county ships, so it counts.
    try:
        with open(OUT) as f:
            prev = {rec["county"]: rec for rec in json.load(f).values()}
    except (OSError, ValueError):
        prev = {}
    was = {c: len(r["districts"]) for c, r in prev.items()}

    directory, skipped, refused_now, unchecked = {}, [], {}, []
    for county in sorted(cache):
        entry = cache[county]
        # The scraper's own outcome for a host it may not read. Reported before
        # anything else is asked of the county, because it is a fact about the
        # SITE: whether the roster names a board or the geometry seats one has
        # no bearing on it, and a refusal reported as "no gated supervisor
        # list" would read as this repo's own gap.
        if entry.get("robotsRefused"):
            refused_now[county] = entry["robotsRefused"]
            if not entry.get("fromResults"):
                skipped.append((county, "robots.txt refuses this client -- %s"
                                % entry["robotsRefused"]))
                continue
        keyed = entry.get("districts") or {}
        board = board_by_county.get(county)
        if not board:
            skipped.append((county, "no gated supervisor list"))
            continue
        if plan_by_county.get(county) != "PLAN 3":
            skipped.append((county, "not a plan 3 county (%s)" % plan_by_county.get(county)))
            continue

        by_name = {m["name"]: m for m in board}
        placed = list(keyed.values())
        # every district 1..N filled exactly once
        want = [str(i) for i in range(1, len(board) + 1)]
        if sorted(keyed, key=lambda k: int(k)) != want:
            skipped.append((county, "districts %s are not 1..%d"
                            % (sorted(keyed), len(board))))
            continue
        # the people placed are EXACTLY the people the roster names
        if sorted(placed) != sorted(by_name):
            skipped.append((county, "placed %s but the roster names %s"
                            % (sorted(placed), sorted(by_name))))
            continue
        # THE POLYGONS DECIDE, as build_ia_county_board_directory.py already
        # rules: Warren draws five numbered districts and its NUMDISTRICTS
        # column says 3, which would withhold a five-member board over a
        # column the file's own drawing disproves.
        seats = (len(layer_ids[county]) if layer_ids.get(county)
                 and all(str(d).isdigit() for d in layer_ids[county])
                 else seats_by_county.get(county))
        if seats is not None and seats != len(board):
            skipped.append((county, "roster names %d, geometry seats %d"
                            % (len(board), seats)))
            continue

        # A COUNTY'S OWN DISTRICT NUMBER IS NOT THIS INSTANCE'S UNTIL SOMEBODY
        # HAS MEASURED THAT IT IS (NUMBERING_CHECKED). Until then the board is
        # not keyed at all: its supervisors still appear on the County card,
        # which is true whichever way the numbering runs, and no district card
        # claims a person it cannot place.
        checked = NUMBERING_CHECKED.get(county)
        if not checked:
            unchecked.append(county)
            skipped.append((county, "the county's own district numbering has "
                                    "not been checked against this layer's"))
            continue
        # The remap, plus its INVERSE: the card must print the number the
        # county itself uses, not the one the layer happens to carry. Where the
        # two disagree -- five of the six counties measured -- the layer's
        # number names nothing a reader can check against a ballot, so it
        # becomes an internal key and the county's own number is what ships.
        # The remap, plus its INVERSE. The inverse ships beside the members
        # rather than on them: the number the county itself uses is a property
        # of the DISTRICT and not of the person, so it has no business inside a
        # record the structural guard below keeps to a name and a party.
        own = {checked["map"][d]: d for d in checked["map"]}
        keyed = {checked["map"][d]: n for d, n in keyed.items()}

        members = {}
        for dist, name in keyed.items():
            src = by_name[name]
            row = {"name": name}
            if src.get("party"):
                row["party"] = src["party"]
            # A SUPERVISOR'S OWN NUMBER SHIPS ON THEIR ROW. Until 2026-10-17
            # it was dropped here and the drop printed on every run: Humboldt's
            # board page prints a number beside each of its five supervisors,
            # FIVE DISTINCT numbers, two adjacent office extensions and three
            # on other exchanges, and three of the five read as personal
            # mobiles. Whether these cards should carry a supervisor's own line
            # was the operator's question, and Adam answered it for the whole
            # fleet: "if the official government source uses personal phone
            # numbers, we publish those." The number is the county's own page,
            # carried by the gated officer roster exactly as printed.
            #
            # A SHARED NUMBER IS STILL NOT ONE PERSON'S LINE. The officer
            # builder hoists a number every member carries into `boardPhone`,
            # so a row's number is distinct by construction; the two checks
            # after this loop refuse a row whose number is the board's, or one
            # two supervisors share, so a switchboard can never reach a
            # district card as the direct line of whoever that district elects.
            #
            # THE SAME HOLDS FOR AN E-MAIL ADDRESS, since Adam chose "E-mails
            # too" the same day: the officer roster carries the address the
            # county's own board page prints in this supervisor's block, and
            # the check after this loop refuses one two supervisors share.
            #
            # ANY OTHER NEW FIELD STILL STOPS THE BUILD: a field this builder
            # has never seen must be looked at by a person rather than
            # inherited or discarded.
            extra = sorted(k for k in src
                           if k not in ("name", "party", "phone", "email"))
            if extra:
                raise RuntimeError(
                    "%s names %s on supervisor %s -- a field this builder has "
                    "never shipped. Look at it before it is inherited or "
                    "dropped." % (county, ", ".join(extra), name))
            if src.get("phone"):
                row["phone"] = src["phone"]
            if src.get("email"):
                row["email"] = src["email"]
            members[dist] = row
        rec = {
            "county": county,
            "districts": members,
            # THE NUMBER THE COUNTY ITSELF USES, keyed by the number this
            # instance's layer carries. The layer's number is the join key and
            # the file's key; the county's is what a reader can check against
            # their own ballot, so it is what the card prints.
            "countyNumbers": own,
            # The date the SCRAPE read this page, never this process's clock.
            # It is present on every county, read or preserved, because a
            # field that appears only on successfully-read counties is one
            # check_roster_retention reads as VANISHING the week a county
            # fails -- the defect Wisconsin removed on 2026-09-18 after it
            # turned a roster PR red that changed nobody.
            "readOn": entry.get("readOn") or (prev.get(county) or {}).get("readOn") or TODAY,
        }
        # A LETTER IS NOT A PAGE. There is no url to carry and nothing to
        # re-read, so the record is dated and says where the pairing came
        # from, which the card renders in place of the instance-wide "Data
        # last verified" date -- the same honesty the preserved counties get,
        # for the same reason.
        if entry.get("sourceUrl"):
            rec["sourceUrl"] = entry["sourceUrl"]
        told = CORRESPONDENCE_ROSTERS.get(county)
        if told:
            rec["asOf"] = told["readOn"]
            rec["asOfWhy"] = told["cardNote"]
        if entry.get("fromResults"):
            rec["asOf"] = RESULTS_READ_ON
            rec["asOfWhy"] = RESULTS_CARD_NOTE
            rec["asOfSource"] = "results"
        # The board office's own number, county-level and labelled as such on
        # the card. One number shared by every supervisor is a switchboard.
        if board_phone_by_county.get(county):
            rec["boardPhone"] = board_phone_by_county[county]
        directory[fips_by_county[county]] = rec

    # PRESERVATION. Fleet policy, ruled by Adam on 2026-09-19: PRESERVE DATA WE
    # HAVE ALREADY FETCHED. A robots refusal stops this project READING a
    # county; it does not require it to unpublish supervisors it fetched
    # legitimately while the county was serving. Iowa was the outlier --
    # Illinois preserves (PRESERVABLE in build_municipal_officials_roster.py)
    # and Wisconsin re-asks an unreachable verdict before believing it -- and
    # this is the file that deleted.
    #
    # WHAT IS PRESERVED IS THE RECORD, AND WHAT IS NOT PRESERVED IS THE CLAIM
    # THAT IT IS CURRENT. A carried county keeps its members and gains `asOf`
    # and `asOfWhy`, which the card renders instead of the instance-wide
    # "Data last verified" date -- that date would otherwise assert a
    # verification this run did not perform on this county.
    preserved = []
    for county in sorted(refused_now):
        recorded = ROBOTS_REFUSED_PRESERVED.get(county)
        if not recorded:
            # Not recorded: the drop guard below stops the build, which is the
            # point. A newly refused county is indistinguishable from a bug in
            # the robots read until somebody looks at the host.
            continue
        if county not in NUMBERING_CHECKED:
            # PRESERVATION CARRIES A RECORD, NOT A CLAIM NOBODY CHECKED. The
            # record held for a refused county was keyed on the county's own
            # district number, which this project now knows is usually not this
            # layer's -- so carrying it forward would preserve a pairing that
            # was never right rather than one that has stopped being re-read.
            continue
        if fips_by_county[county] in directory:
            # Keyed this run from a source other than the county's own page
            # (RESULTS_ROSTERS), which is fresher than a carried copy.
            continue
        carried = prev.get(county)
        if not carried:
            # Nothing was ever fetched, so there is nothing to preserve. The
            # county simply does not ship, and says so in the skip list above.
            continue
        rec = dict(carried)
        read_on = carried.get("readOn") or recorded["seedReadOn"]
        rec["readOn"] = read_on
        rec["asOf"] = read_on
        rec["asOfWhy"] = recorded["cardNote"]
        directory[fips_by_county[county]] = rec
        preserved.append((county, read_on, len(rec["districts"])))

    # The scraper caps the name-to-district gap at PROXIMITY_CHARS, so this is
    # a tripwire rather than a second gate: counties publish this pairing
    # adjacently (max 42 characters measured across 67 districts), and a run
    # where the widest gap creeps toward the cap is the signal that assumption
    # has stopped holding somewhere.
    widest = max([cache[c].get("maxGap", 0) for c in cache] or [0])

    total_districts = sum(len(v["districts"]) for v in directory.values())
    if len(directory) < MIN_COUNTIES or total_districts < MIN_DISTRICTS:
        raise RuntimeError(
            "only %d counties / %d districts keyed (floors %d / %d) -- re-run the "
            "scraper and read its skip reasons before loosening anything"
            % (len(directory), total_districts, MIN_COUNTIES, MIN_DISTRICTS))

    # A COUNTY THAT SHIPPED LAST WEEK MAY NOT SIMPLY VANISH. The floors above
    # are sized for the FILE (12 of 17 counties), so ONE county dropping out
    # clears them with room to spare -- and a dropped county here is a whole
    # board deleted from the app, in a diff that reads like housekeeping. It
    # happened: on 2026-08-29 a weekly run lost Grundy County's five
    # supervisors to a single failed fetch, and every guard in this pipeline
    # stayed green. The scraper now retries what waiting can fix; this reads
    # the file it is about to overwrite and refuses to drop a county silently.
    #
    # A county that genuinely stops publishing is a decision somebody makes:
    # --allow-drop <County>, in the run that makes it.
    argv = sys.argv[1:]
    allowed_drops = {argv[i + 1] for i, a in enumerate(argv) if a == "--allow-drop"}


    # ROBOTS_REFUSED_PRESERVED, re-audited against THIS run before it is
    # allowed to carry anything forward. An entry that has stopped being true
    # is a hole in the guard with nothing saying so, which is the failure mode
    # every recorded exception in this repo is written to avoid. BOTH AUDITS
    # SURVIVE THE RENAME UNCHANGED: they are what make the table trustworthy,
    # and preserving rather than dropping does not weaken either.
    for county in sorted(ROBOTS_REFUSED_PRESERVED):
        why = ROBOTS_REFUSED_PRESERVED[county]["why"]
        if county not in plan3:
            raise RuntimeError(
                "ROBOTS_REFUSED_PRESERVED names %s, which is not a plan 3 county "
                "the shipped geometry -- the entry is orphaned and should go"
                % county)
        if county in cache and county not in refused_now:
            raise RuntimeError(
                "ROBOTS_REFUSED_PRESERVED names %s, but this run read its site "
                "without being refused -- the entry is stale. Retire it; the "
                "county keys again like any other." % county)
        state = "refused this run" if county in refused_now else "not read this run"
        held = next((p for p in preserved if p[0] == county), None)
        print("  robots-refused %-12s %s | %s | %s"
              % (county, state,
                 "PRESERVED %d district(s), last read %s" % (held[2], held[1])
                 if held else
                 "keyed from the certified results instead"
                 if county in RESULTS_ROSTERS else
                 "nothing preserved -- never fetched",
                 why),
              file=sys.stderr)

    # A refusal excuses a drop only where it is BOTH reported by this run and
    # recorded above. A county newly refused and not recorded stops the build,
    # which is the point: that is indistinguishable from a bug in the robots
    # read until somebody looks at the host.
    # A COUNTY WITHHELD FOR AN UNCHECKED NUMBERING IS A DECISION, NOT A DROP,
    # and it is excused the same way a recorded refusal is -- by being stated
    # rather than by a flag the weekly run cannot pass. It is printed per county
    # so the withholding stays visible in every run's output: an absence nobody
    # can see is the shape this project keeps finding wrong.
    for county in sorted(unchecked):
        print("  numbering      %-12s WITHHELD -- the county's own district "
              "number has not been checked against this layer's; its "
              "supervisors still appear on the County card" % county,
              file=sys.stderr)
    excused = ({c for c in refused_now if c in ROBOTS_REFUSED_PRESERVED}
               | set(unchecked))
    gone = sorted(set(was) - {r["county"] for r in directory.values()}
                  - allowed_drops - excused)
    if gone:
        raise RuntimeError(
            "%s shipped last time and keyed nothing this time -- that is a page to "
            "re-read, not a diff to merge. The scraper's own skip reason for each is "
            "above; pass --allow-drop to drop a county deliberately%s"
            % (", ".join("%s (%d districts)" % (c, was[c]) for c in gone),
               "" if not (set(gone) & set(refused_now)) else
               ". Refused by its own robots.txt: %s -- record each in "
               "ROBOTS_REFUSED_PRESERVED with what was measured, rather than "
               "dropping it by hand"
               % ", ".join(sorted(set(gone) & set(refused_now)))))

    # Structural refusal: only these four fields may ship on a person. No
    # street address, ever. A phone ships only where the county printed it
    # beside this one supervisor: a row carrying the board office's number, or
    # a number another supervisor in the same county also carries, is a
    # switchboard presented as a direct line, and the build stops. An e-mail
    # address two supervisors in one county carry stops it the same way.
    own_phones = own_emails = 0
    for fips, rec in directory.items():
        seen = {}
        seen_mail = {}
        for dist, row in rec["districts"].items():
            extra = set(row) - {"name", "party", "phone", "email"}
            if extra:
                raise RuntimeError("%s district %s carries %s -- only "
                                   "name/party/phone/email may ship on a "
                                   "supervisor" % (fips, dist, sorted(extra)))
            mail = (row.get("email") or "").strip().lower()
            if mail:
                if mail in seen_mail:
                    raise RuntimeError("%s districts %s and %s carry the same "
                                       "e-mail address -- a shared address is "
                                       "the board's, not either supervisor's"
                                       % (fips, seen_mail[mail], dist))
                seen_mail[mail] = dist
                own_emails += 1
            phone = row.get("phone")
            if not phone:
                continue
            if phone == rec.get("boardPhone"):
                raise RuntimeError("%s district %s carries the board office's "
                                   "number %s as its supervisor's own line"
                                   % (fips, dist, phone))
            if phone in seen:
                raise RuntimeError("%s districts %s and %s carry the same "
                                   "number %s -- a shared number is the board's, "
                                   "not either supervisor's" % (fips, seen[phone],
                                                                dist, phone))
            seen[phone] = dist
            own_phones += 1

    # A PRESERVED COUNTY IS NOT SKIPPED AND MUST NOT PRINT AS ONE. It ships
    # its supervisors; what it does not get is a fresh read. The loop above
    # files it under `skipped` before the preservation pass exists, so it is
    # filtered out here rather than being counted twice in one run's log.
    held_counties = {c for c, _, _ in preserved}
    skipped = [(c, why) for c, why in skipped if c not in held_counties]
    print("ia-supervisor-members: %d plan 3 counties, %d districts keyed, "
          "%d preserved, %d skipped | %d supervisor(s) with a number of their "
          "own, %d with an e-mail address | widest name-to-district gap %d chars"
          % (len(directory) - len(preserved), total_districts, len(preserved),
             len(skipped), own_phones, own_emails, widest), file=sys.stderr)
    for county, read_on, n in preserved:
        print("  preserved %-13s %d district(s), last read %s -- robots.txt "
              "refuses this client, so the county is not re-read"
              % (county, n, read_on), file=sys.stderr)
    for county, why in skipped:
        print("  skipped %-14s %s" % (county, why), file=sys.stderr)

    payload = json.dumps(directory, indent=1, sort_keys=True) + "\n"
    if check_only:
        try:
            with open(OUT) as f:
                shipped = f.read()
        except OSError as e:
            raise RuntimeError("data/app/ia-supervisor-members.json is missing (%s)" % e)
        if shipped != payload:
            raise RuntimeError("data/app/ia-supervisor-members.json has drifted from "
                               "the cache. Re-run: python3 "
                               "ia/scripts/build_ia_supervisor_roster.py")
        print("check: shipped roster matches the cache", file=sys.stderr)
        return

    with open(OUT, "w") as f:
        f.write(payload)
    print("wrote data/app/ia-supervisor-members.json", file=sys.stderr)


if __name__ == "__main__":
    main()
