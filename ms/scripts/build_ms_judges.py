#!/usr/bin/env python3
"""Build ms/data/app/ms-judge-roster.json: the judges of Mississippi's four
courts whose judges are elected from districts, keyed by the district each was
elected from, from the Mississippi Judiciary's own pages on courts.ms.gov.

    {"courts": {"supreme":  {"readFrom": ..., "districts": {"1": {"members": [...]}}},
                "appeals":  {...},
                "chancery": {"readFrom": ..., "listUpdated": "2025-08-01",
                             "structure": "until-2027", "districts": {...}},
                "circuit":  {...}}}

The four court maps the cards join this to are drawn by
ms/scripts/build_ms_court_districts.py; this file names the people.

WHERE EACH COURT'S JUDGES ARE PRINTED, measured 2026-10-15.
  - The Supreme Court's page of its justices (/appellatecourts/sc/scjustices.php)
    and the Court of Appeals' page of its judges (/appellatecourts/coa/coajudges.php)
    are HTML. Each judge is one table cell holding a link to a biography page,
    the judge's title and name in a <strong>, and the district and seat in an
    <em> ("District 2, Place 3"; the Court of Appeals says "Position"). Nine
    justices, three from each of three districts, and ten judges, two from each
    of five districts.
  - The chancery and circuit judges are two PDF lists, "Chancery Court Judges
    and Staff" (/trialcourts/chancerycourt/chanjud.pdf, "Updated August 1, 2025")
    and "Circuit Court Judges and Staff" (/trialcourts/circuitcourt/cirjud.pdf,
    "Updated February 4, 2026"), linked as "Judges & Staff" from each court's
    page. Each district opens with a heading ("3rd Chancery District") and the
    counties it covers, then lists every judge with the judge's own staff
    beneath. 52 chancellors and 59 circuit judges.

THE PDF LISTS ALSO PRINT THE JUDGES' STAFF, AND NOTHING OF THEIRS IS READ. Under
each judge the list names a court reporter, a court administrator, a staff
attorney or a law clerk, each with an address and a telephone, and some of those
addresses are street addresses in small towns. A staff member is not an
officeholder, and an address printed for one may be a home. So the parse reads
two lines per judge, the heading "Judge" and the name under it, and from the
judge's own row one cell, the telephone; the judges' own addresses are not
carried, and neither PDF is ever written into this repository (`--save` refuses
a folder inside it). A name must look like a name: a line with a digit, "P.O."
or an @ in it stops the build, because that is a layout change putting an
address where a name was.

A JUDGE'S OWN TELEPHONE IS CARRIED SINCE 2026-10-17, on Adam's ruling for every
state that a number an official government source prints beside an official is
published, whosever line it is; until that day no judge's number was read. Each
list is a table with an Address column, a town column, a Phone column and a Fax
column (one circuit district heads its last column E-mail instead), and a
judge's row is read BY POSITION, from the Phone column on the row that names
the judge (judge_phone_cells), because the list's text read as lines puts the
Fax column's number straight after the Phone column's, and on one row of the
chancery list of 1 August 2025 both on one line: a line-based read could not
tell a judge with no telephone and a fax from a judge with a telephone. The
column after Phone, fax or e-mail, is never read. A number the list prints for two or more judges is
the court office's line, as at Tupelo where three chancellors and their court
administrator share one, and it is carried on no judge, the rule this project
keeps for a number shared by officials; a number a judge shares only with the
judge's own staff is that judge's chambers line and is carried. Measured on
2026-10-17: 35 of the 52 chancellors and 55 of the 59 circuit judges the lists
print have a number of their own, and once CHANGES was applied 32 of 52 and 54
of 59 carried one (each court's phone_floor holds about two thirds of that). On
the lists of 24 November 2026, which print the five judges CHANGES used to add,
35 of 52 and 55 of 59 carry one. A
number ships exactly as printed, "(601)359-0000" with no space.

THE LISTS FALL BEHIND THE BENCH, SO CHANGES SINCE A LIST WAS PRINTED ARE APPLIED
ON TOP, each from the court's own news or the Governor's own announcement, in
CHANGES below. IT IS EMPTY SINCE 2026-12-15: both lists were reprinted on 24
November 2026 and print all five changes it carried. Until then the chancery
list was dated 1 August 2025, and in that time one chancellor retired and was
replaced (3rd), another retired and was replaced (10th), two died and were
replaced (5th and 9th: until 2026-12-14 this file carried the two deaths and no
successor, because the Governor's announcements of 13 and 16 November 2026 had
not been read), and a circuit judge (21st) joined the Supreme Court and was
replaced. EVERY ENTRY IS RE-TESTED AGAINST THE LIST ON
EVERY RUN, and FAILS once the list has caught up: when the list's own date
reaches the change, when the list no longer prints the person who left, or when
it already prints the person who arrived. A failing entry is a list that has
been updated, so a person re-reads it and deletes the entry; an entry is never
left to apply itself over a newer list. A judge the trial lists name who also
sits on an appellate court stops the build, which is how the circuit judge who
joined the Supreme Court would have been caught had her entry not been written.

WHICH MAP A LIST DESCRIBES IS READ FROM THE LIST. Two 2025 laws redraw the
chancery and circuit districts on 1 January 2027 (and the circuit districts again
on 1 January 2031), and each district's heading names its counties, so the
builder compares every heading's counties with the two shipped maps: a list
matching today's districts is `until-2027`, one matching the 2027 districts is
`from-2027`, and one matching neither stops the build. The app names chancellors
and circuit judges on a 2027 district only from a `from-2027` list, because a
judge elected from today's 3rd Chancery District is not thereby the judge of the
2027 one.

THE JUDGES ELECTED TO THE 2027 DISTRICTS RIDE BESIDE THE LIST UNTIL IT CATCHES UP.
The terms that begin on 1 January 2027 were filled at the election of 3 November
2026, in the districts as drawn from that day, and the Secretary of State
certified the results on 30 November 2026 in two scanned documents, one per court
(ELECTED_2027 below, read by eye on 2026-12-04; neither has a text layer). While a
court's list is still `until-2027` the roster carries those results as
`elected2027`, seat by seat with the certification as each name's source (one seat
names the Governor's appointee, from the Governor's announcement), and the
app reads that block from 1 January 2027 instead of naming nobody. It carries no
telephone: the certification prints none. Once the list is `from-2027` the block
is no longer written and --check says the table can be deleted.

THE APPELLATE COUNTS ARE EXACT AND THE TRIAL COUNTS ARE FLOORS. The constitution
fixes nine justices and the Court of Appeals statute ten judges, each seat
printed once; how many chancellors and circuit judges a district elects is set
district by district in Title 9 and changes with each redistricting, so the trial
tiers carry floors about a tenth below the measured figures, and every district
the shipped map carries must name at least one judge.

ROBOTS AND PACING. courts.ms.gov publishes a robots.txt (871 bytes on 2026-10-15)
with no rule binding this client; it is read before the first fetch through
scraper_common.require_robots_once with the same client the fetches send. The
host dropped connections now and then on 2026-10-15, so requests are spaced three
seconds apart and retried. Its certificate chain is complete (no pin needed,
scripts/probe_incomplete_tls_chains.py, 2026-10-15). Four requests a run.

THE HOST HAS REFUSED THIS CLIENT SINCE LATE NOVEMBER 2026, AND THE FILE IS THEN
READ ONCE IN A BROWSER. courts.ms.gov answers HTTP 403 to this client on
robots.txt and on every page, from GitHub's runners (the weekly runs of 27
November, 4 December and 11 December 2026 stopped at the first fetch; the run of
20 November succeeded) and from a cloud session (4 and 14 December). A refusal
stops the fetch and is not worked around with another client. Adam chose on
2026-12-14 to have the court's public pages read once in his own Chrome when a
change is suspected, stopping at any challenge. The first such read was on
2026-12-15 (02:15 UTC): the two appellate pages, both lists and the news page
loaded with no challenge. Both lists read "Updated November 24, 2026" and still
describe the districts before 1 January 2027; every name on all four pages was
the name this file already carried, and the lists print a telephone of their own
for four of the five judges CHANGES used to add (the fifth shares the 10th
Chancery District's office line). Each list was read in the page with pdf.js by
this file's rules (a "Judge" row, the name left of the Address column, the Phone
column), which reproduced every telephone the file already carried; only the
judges' names and Phone cells and the district headings left the browser. The
shipped file was then edited to match by hand, so it is not this builder's
output byte for byte until a run reaches the host again.

WHILE THE HOST REFUSES, THE FILE SAYS SO AND THE WEEKLY RUN ENDS QUIETLY (Adam,
2026-12-15, "reword"). The shipped file carries a top-level `refused` stamp,
{"since": the first refused weekly run, "lastRead": the day of the last read in
a browser}, kept by hand, and the four court cards print both dates instead of
saying the list is checked every week. A run that meets HTTP 403 with that stamp
in the file prints a NOTE and leaves the file as it is (on_refusal), so the
weekly job goes on trying and is green; a 403 with no stamp in the file stops
the build, because the cards would then be claiming a weekly check that is not
happening. A run that reaches the host writes the file without the stamp, so
the pull request it opens is how anyone learns the court serves this client
again, and the cards go back to "checks it every week".

Apart from that stamp the file carries no date of reading, so an unchanged
source rebuilds byte for byte and the weekly job opens no pull request.

Usage:
    python3 ms/scripts/build_ms_judges.py                 # fetch and build
    python3 ms/scripts/build_ms_judges.py --save DIR      # also keep what was fetched
    python3 ms/scripts/build_ms_judges.py --offline DIR   # build from a --save folder
    python3 ms/scripts/build_ms_judges.py --check         # offline shape gate
    python3 ms/scripts/build_ms_judges.py --selftest      # offline, no files needed
"""

import argparse
import collections
import datetime
import html as html_module
import json
import os
import re
import sys
import time
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
INSTANCE = os.path.dirname(HERE)
REPO = os.path.dirname(INSTANCE)
sys.path.insert(0, os.path.join(REPO, "scripts"))

USER_AGENT = "districtry/1.0 (+https://districtry.com/ms/)"
LABEL = "build-ms-judges"
BASE = "https://courts.ms.gov"
PACE_SECONDS = 3.0
ATTEMPTS = 4
RETRY_SECONDS = 6.0
FETCH_TIMEOUT = 90

OUT = os.path.join(INSTANCE, "data", "app", "ms-judge-roster.json")
APP = os.path.join(INSTANCE, "data", "app")

COURTS = {
    "supreme": {"url": BASE + "/appellatecourts/sc/scjustices.php",
                "file": "scjustices.php.htm",
                "districts": 3, "per": 3, "seat": "Place",
                "titles": ("Chief Justice", "Presiding Justice", "Associate Justice"),
                "chief": "Chief Justice"},
    "appeals": {"url": BASE + "/appellatecourts/coa/coajudges.php",
                "file": "coajudges.php.htm",
                "districts": 5, "per": 2, "seat": "Position",
                "titles": ("Chief Judge", "Presiding Judge", "Judge"),
                "chief": "Chief Judge"},
    "chancery": {"url": BASE + "/trialcourts/chancerycourt/chanjud.pdf",
                 "file": "chanjud.pdf", "word": "Chancery",
                 "maps": {"until-2027": "ms-chancery-court-districts.json",
                          "from-2027": "ms-chancery-court-districts-2027.json"},
                 # 52 on the list of 24 November 2026.
                 "floor": 46,
                 # Judges carrying a number of their own: 32 on 2026-10-17
                 # (see the module docstring), floored at about two thirds.
                 "phone_floor": 21},
    "circuit": {"url": BASE + "/trialcourts/circuitcourt/cirjud.pdf",
                "file": "cirjud.pdf", "word": "Circuit",
                "maps": {"until-2027": "ms-circuit-court-districts.json",
                         "from-2027": "ms-circuit-court-districts-2027.json"},
                # 59 on the list of 4 February 2026.
                "floor": 53,
                # 54 carrying a number of their own on 2026-10-17.
                "phone_floor": 36},
}
APPELLATE_MAPS = {"supreme": "ms-supreme-court-districts.json",
                  "appeals": "ms-court-of-appeals-districts.json"}

# The changes since the lists were printed, each from the court's own news or the
# Governor's own announcement. An entry is {"court", "district", "out", "in" (or
# None for a seat left empty), "effective", "note", "source": {"label", "url"}}:
# `out` and `in` are names exactly as the list prints them (after tidy_name) and
# as the announcement names the new judge; `effective` is the day the change took
# effect. Empty since 2026-12-15: the lists of 24 November 2026 print the five
# changes it carried (git history has them). ms/scripts/validate_sources.py reads
# both newsrooms monthly for headlines after the last one reviewed.
GOV_CLIFFORD = ("https://governorreeves.ms.gov/governor-reeves-appoints-c-louis-"
                "clifford-iv-chancellor-for-the-5th-chancery-court-district/")
CHANGES = ()

# The chancellors and circuit judges elected on 3 November 2026 to the districts
# as drawn from 1 January 2027, from the Secretary of State's certifications of
# 30 November 2026: two scans with no text layer (11 and 12 pages), read by eye on
# 2026-12-04 and each name then found, with its vote total, in the text of the
# Secretary's Statewide Recapitulation Report. `seats` rows are (district, seat
# as the certification names it, who). `who` is the person the certification
# gives a majority; or the two candidates with the most votes where nobody had
# one, which the runoff of 1 December 2026 decides; or a note where the
# certified name cannot be printed as a judge; or, with a "name", the person
# another government source names to the seat, with that source and a note
# saying how. Names are as the certification prints them.
#
# THE SEVEN RUNOFF SEATS ARE NAMED FROM THE COUNTIES' OFFICIAL REPORTS, ADDED UP
# HERE (runoff() below). The Secretary of State's runoff page, read 2026-12-21,
# carries one scanned Official Recapitulation per county (30 counties that day,
# every county of the seven districts among them; 25 on 2026-12-14, without
# Forrest, Perry and Tippah) and no statewide or certified result, which its
# 2024 runoff page carried. Each county's TOTAL column was read by eye on
# 2026-12-21 from the page that prints it, and the votes are kept here county
# by county so the sum can be re-read against the scans; check() holds each
# seat's counties to the 2027 map's. The smallest margin is 1,026 votes
# (Chancery 16 Place 1). When the Secretary posts a statewide result, hold
# these totals to it and link it instead.
SOS_CERTIFIED = "https://www.sos.ms.gov/elections/electionresults/2026GeneralCertified/"
SOS_RUNOFF = ("https://www.sos.ms.gov/elections-voting/election-results/2026/"
              "2026-general-election-runoff-results")
RUNOFF_READ = "21 December 2026"


def runoff(pair, votes):
    """The winner of a runoff between `pair`, as an ELECTED_2027 `who` with a
    name. `votes` is {county: (votes for pair[0], votes for pair[1])}, each
    county's official report."""
    a, b = (sum(v[i] for v in votes.values()) for i in (0, 1))
    assert a != b and all(len(v) == 2 for v in votes.values()), pair
    won, lost = (pair[0], pair[1]) if a > b else (pair[1], pair[0])
    names = sorted(votes)
    where = ("%s County's official report" % names[0] if len(names) == 1 else
             "this app's addition of the official reports of %s and %s Counties"
             % (", ".join(names[:-1]), names[-1]))
    return {
        "name": won,
        "note": "Won the runoff of 1 December 2026 against %s, {:,} votes to "
                "{:,}: %s, which the Secretary of State publishes. The Secretary "
                "had published no statewide result of the runoff by %s."
                .format(max(a, b), min(a, b)) % (lost, where, RUNOFF_READ),
        "label": "County reports of the runoff", "url": SOS_RUNOFF,
        "counties": names}


ELECTED_2027 = {
    "chancery": {
        "url": SOS_CERTIFIED + "Chancery%20Court%20Judges.pdf",
        "sha256": "58a68e7e0343fd67bd1a37968a17529ab591e48c5720b2155cc16ae82d8c4329",
        "certified": "2026-11-30",
        "seats": (
            (1, "Place 1", "Brad Tennison"), (1, "Place 2", "Michael Malski"),
            (1, "Place 3", "Jacqueline Mask"), (1, "Place 4", "Stephen T. Bailey"),
            (2, "Place 1", "Roy Noble Lee Jr."), (2, "Place 2", "Gerald M. Martin"),
            (2, "Place 3", "David Shoemake"),
            (3, "Place 1", "Ginger M. Miller"), (3, "Place 2", "Sabrina D. Howell"),
            (3, "Place 3", "Mitchell M. Lundy Jr."),
            (4, "Place 1", "E. Vincent Davis"), (4, "Place 2", "Wayne Smith"),
            (4, "Place 3", "Debbra K. Halford"),
            # The certification gives District 5-1 to its only candidate, J.
            # Dewayne Thomas, who died seven weeks before the election. The
            # Governor's announcement of 16 November 2026 appoints C. Louis
            # Clifford IV to "a vacancy created on September 16, 2026, due to
            # the death of the Honorable J. Dewayne Thomas", to 3 January 2028.
            # It does not print "5-1": the seat is the certification's.
            (5, "District 5-1", {
                "name": "C. Louis Clifford IV",
                "note": "Appointed by the Governor from 18 November 2026 to the "
                        "seat left by the death of Chancellor J. Dewayne Thomas, "
                        "whom the certified result of 3 November 2026 names as the "
                        "only candidate for District 5-1. The appointment runs to 3 "
                        "January 2028, when the person elected at a special election "
                        "on 2 November 2027 takes office.",
                "label": "Governor's announcement", "url": GOV_CLIFFORD}),
            (5, "District 5-2", "Crystal Wise Martin"),
            (5, "District 5-3", "Tametrice E. Hodges"),
            (5, "District 5-4", "Tiffany Grove"),
            (6, "Place 1", "Doug S. Crosby"), (6, "Place 2", "Kiley Catledge Kirk"),
            (7, "District 7-1", "Catherine Farris-Carter"),
            (7, "District 7-2", "Willie J. Perkins Sr."),
            (8, "Place 1", "Jim Persons"), (8, "Place 2", "Jennifer T. Schloegel"),
            (8, "Place 3", "Margaret Alfonso"), (8, "Place 4", "Haley Necaise Broom"),
            (9, "District 9-1", "Bennie L. Richard"),
            (9, "District 9-2", "Penny B. Lawson"),
            (10, "Place 1", "Renee McBride Porter"), (10, "Place 2", "Rhea Hudson Sheldon"),
            (10, "Place 3", "Tara Kellar"), (10, "Place 4", "Chad Smith"),
            (11, "District 11-1", "Robert G. Clark III"),
            (11, "District 11-2", "Cynthia Lee Brewer"),
            (11, "Place 3", runoff(("Gene D. Berry", "David Bridges"), {
                "Holmes": (407, 396), "Leake": (446, 280), "Madison": (6449, 4006),
                "Yazoo": (483, 387)})),
            (12, "Place 1", "Austin C. Terry"), (12, "Place 2", "Amanda Trawick Rainey"),
            (13, "Place 1", "Sheila Havard Smallwood"),
            (13, "Place 2", runoff(("George Schmidt", "John D. Smallwood"), {
                "Forrest": (2734, 1567), "Perry": (437, 345), "Stone": (495, 125)})),
            (14, "District 14-1", "Rodney P. Faver"),
            (14, "District 14-2", "Joseph N. 'Joe' Studdard"),
            (14, "District 14-3", "Paula Drungole-Ellis"),
            (15, "Place 1", "Joseph Durr"), (15, "Place 2", "Price Henley"),
            (16, "Place 1", runoff(("D. Neil Harris Sr.", "Jennifer Sekul Harris"), {
                "George": (552, 662), "Jackson": (2257, 3173)})),
            (16, "Place 2", "Ashlee Cole"), (16, "Place 3", "Mark Maples"),
            (16, "Place 4", "Kaleigh Nelson"),
            (17, "Place 1", "Vicki Daniels"), (17, "Place 2", "William 'Ty' Scott"),
            (17, "District 17-1, Place 3", "Gwen Baptist"),
            (18, "Place 1", runoff(("Michael Watts", "Jenessa Carter Hicks"), {
                "Benton": (472, 278), "Calhoun": (547, 380), "Lafayette": (2467, 1605),
                "Marshall": (1175, 1453), "Tippah": (1985, 542)})),
            (18, "Place 2", "Bob Whitwell"),
            (19, "Place 1", "Jerry D. Sharp"), (19, "Place 2", "Kathryn Dickerson Clay"),
            (20, "Place 1", runoff(("Bo Agnew", "Keri H. Carroll"), {
                "Rankin": (9211, 4635)})),
            (20, "Place 2", "Troy Farrell Odom"), (20, "Place 3", "Haydn J. Roberts"),
        ),
    },
    "circuit": {
        "url": SOS_CERTIFIED + "Circuit%20Court%20Judges.pdf",
        "sha256": "9cacf6c82e315231428c1b769d1efbc3607b40323fa0e15bec32ea2aeb09c02b",
        "certified": "2026-11-30",
        "seats": (
            (1, "Place 1", "John R. White"), (1, "Place 2", "Josh Wise"),
            (1, "Place 3", "Kelly L. Mims"), (1, "Place 4", "Michael P. 'Chip' Mills Jr."),
            (2, "Place 1", "Lisa P. Dodson"), (2, "Place 2", "Chris Schmidt"),
            (2, "Place 3", "Larry Bourgeois"), (2, "Place 4", "Randi Peresich Mueller"),
            (3, "Place 1", "Gray Tollison"),
            (3, "Place 2", runoff(("Bart M. Adams", "Shirley C. Byers"), {
                "Benton": (573, 192), "Calhoun": (749, 184), "Chickasaw": (852, 696),
                "Lafayette": (2801, 1183), "Marshall": (1348, 1384),
                "Tippah": (2427, 187), "Union": (1637, 173)})),
            (3, "Place 3", "Kent E. Smith"),
            (4, "District 4-1", "Richard A. Smith"),
            (4, "District 4-2", "Margaret Carey-McCray"),
            (4, "District 4-3", "Carol White Richard"),
            (4, "District 4-4", "Ashley Hines"),
            (5, "Place 1", "Joseph H. 'Joey' Loper Jr."),
            (5, "Place 2", "Alan D. 'Devo' Lancaster"),
            (6, "District 6-1", "Carmen Brooks Drake"),
            (6, "District 6-2", "Debra W. Blackwell"),
            (6, "District 6-3", "David H. Strong Jr."),
            (7, "District 7-1", "Adrienne Wooten"), (7, "District 7-2", "Debra Gibbs"),
            (7, "District 7-3", "Winston Lee Kidd"), (7, "District 7-4", "Faye Peterson"),
            (7, "District 7-5", "Tomika T. Harris-Irving"),
            (7, "District 7-6", "Damon R. Stevenson"),
            (8, "Place 1", "Caleb E. May"), (8, "Place 2", "Christopher Morgan Posey"),
            (9, "District 9-1", "Toni Walker Terrett"),
            (9, "District 9-2", "M. James 'Jim' Chaney Jr."),
            (10, "Place 1", "Charles W. Wright Jr."), (10, "Place 2", "Robert T. 'Bo' Bailey"),
            (11, "District 11-1", "W. Hunter Nowell"),
            (11, "District 11-2", "Stephanie 'Nikki' Morris-Harris"),
            (11, "District 11-3", "Charles E. Webster"),
            (12, "Place 1", "T. Michael Reed"), (12, "Place 2", "Wes Curry"),
            (13, "Place 1", "Matthew G. Sullivan"), (13, "Place 2", "Stanley Sorey"),
            (14, "Place 1", "Mike Taylor"), (14, "Place 2", "Matt Kitchens"),
            (15, "Place 1", "Brad A. Touchstone"), (15, "Place 2", "Ryan Bruhl"),
            (15, "Place 3", "Richelle Lumpkin"),
            (16, "Place 1", "James 'Jim' Thomas Kitchens Jr."),
            (16, "Place 2", "Lee J. 'Jay' Howard"), (16, "Place 3", "Michelle Easterling"),
            (17, "Place 1", "Smith Murphey V"), (17, "Place 2", "James 'Jimmy' McClure"),
            (18, "Place 1", "Brad R. Thompson"), (18, "Place 2", "Darryl A. Hurt Jr."),
            (19, "Place 1", "Matthew Lachaussee"), (19, "Place 2", "Kathy King Jackson"),
            (19, "Place 3", "Calvin Taylor"), (19, "Place 4", "George Huffman"),
            (20, "Place 1", runoff(("Sarah Butler", "Scott Gilbert"), {
                "Madison": (7596, 3073), "Rankin": (7043, 6818)})),
            (20, "Place 2", "Steve S. Ratcliff"), (20, "Place 3", "Dewey Arthur"),
            (21, "Place 1", "Joseph 'Jody' Neyman"), (21, "Place 2", "Craig Treadway"),
            (21, "Place 3", "W. Douglas Hollowell III"),
            (21, "District 21-1, Place 4", "John Hughes"),
            (22, "District 22", "Tim Howard"),
        ),
    },
}

MONTHS = {m: i for i, m in enumerate(
    ("January February March April May June July August September October "
     "November December").split(), 1)}
UPDATED_RE = re.compile(r"Updated\s+([A-Z][a-z]+)\s+(\d{1,2}),\s+(\d{4})")
NAME_RE = re.compile(r"^[A-Za-z][A-Za-z .,'\"()\-\u00c0-\u017f]*[A-Za-z.)\"\u00c0-\u017f]$")
NOT_A_NAME = re.compile(r"\d|P\.\s*O\.|@|\bBox\b|\bDrawer\b|\bSuite\b", re.I)
# A judge's Phone cell as the lists print it, "(662)432-2130"; a cell holding
# anything else (two numbers, an extension, a word) carries nothing.
PHONE_CELL_RE = re.compile(r"^\(\d{3}\) ?\d{3}-\d{4}$")


def fail(msg):
    print("%s: FAIL — %s" % (LABEL, msg), file=sys.stderr)
    raise SystemExit(1)


class Refused(Exception):
    """The host answered HTTP 403: an access decision, not an outage."""


def stamp_problems(stamp):
    """Problems with a roster's `refused` stamp; empty when it is sound."""
    if (not isinstance(stamp, dict) or set(stamp) != {"since", "lastRead"}
            or not all(re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(v)) for v in stamp.values())):
        return ["refused is not {since, lastRead} as two ISO dates"]
    return []


def on_refusal(url, shipped):
    """The host refused the fetch. A refusal never unpublishes what is shipped
    (root CLAUDE.md), so where the shipped roster already says so on its cards
    (its `refused` stamp) the run ends there, the file untouched. A refusal the
    cards do not yet tell readers about stops the build, so a person adds the
    stamp. Returns the NOTE line."""
    stamp = (shipped or {}).get("refused")
    if stamp is None or stamp_problems(stamp):
        fail("%s answered HTTP 403 and the shipped roster carries no sound "
             "`refused` stamp, so its cards still say the lists are checked every "
             "week. Add \"refused\": {\"since\": <today>, \"lastRead\": <the last "
             "day a read succeeded>} to the roster; do not retry with another "
             "client" % url)
    return ("NOTE — %s answered HTTP 403, as it has since %s; the shipped roster "
            "(last read %s) is left as it is" % (url, stamp["since"], stamp["lastRead"]))


def clean(s):
    return " ".join(html_module.unescape(str(s)).replace("\xa0", " ").split())


def tidy_name(s):
    """The list's name with its suffix punctuation made uniform: "Michael P.
    Mills, Jr." and "Grady F. Tollison, III." become "Michael P. Mills Jr." and
    "Grady F. Tollison III", the form the chancery list already uses."""
    s = clean(s)
    s = re.sub(r",\s*(Jr|Sr)\.?$", r" \1.", s)
    s = re.sub(r",?\s+(II|III|IV)\.?$", r" \1", s)
    return s


def checked_name(name, where):
    if not NAME_RE.match(name) or NOT_A_NAME.search(name) or len(name) > 60:
        fail("%s: %r is not shaped like a person's name. The list's layout has "
             "probably moved and put another line (an address, a telephone) where "
             "a judge's name was; read the source before changing this builder, "
             "and never ship that line." % (where, name))
    if name.lower() == "vacant":
        fail("%s: the list prints a vacant seat. Decide how the card says so "
             "(a note on the district, from the list's own word) before shipping."
             % where)
    return name


def iso(month, day, year):
    if month not in MONTHS:
        fail("unreadable list date %r %r %r" % (month, day, year))
    return datetime.date(int(year), MONTHS[month], int(day)).isoformat()


# ---------------------------------------------------------------- fetching

def fetch_all(save_dir=None):
    import requests
    from scraper_common import require_robots_once

    out = {}
    for i, (court, spec) in enumerate(COURTS.items()):
        url = spec["url"]
        require_robots_once(url, USER_AGENT, headers={"User-Agent": USER_AGENT},
                            label=LABEL)
        if i:
            time.sleep(PACE_SECONDS)
        last = None
        for attempt in range(ATTEMPTS):
            try:
                resp = requests.get(url, headers={"User-Agent": USER_AGENT},
                                    timeout=FETCH_TIMEOUT)
                if resp.status_code >= 500:
                    last = "HTTP %d" % resp.status_code
                elif resp.status_code == 403:
                    raise Refused(url)
                else:
                    resp.raise_for_status()
                    out[court] = resp.content
                    break
            except requests.ConnectionError as exc:
                last = str(exc)
            time.sleep(RETRY_SECONDS * (attempt + 1))
        else:
            fail("could not read %s after %d tries: %s" % (url, ATTEMPTS, last))
        if save_dir:
            with open(os.path.join(save_dir, spec["file"]), "wb") as fh:
                fh.write(out[court])
    return out


def read_saved(folder):
    out = {}
    for court, spec in COURTS.items():
        path = os.path.join(folder, spec["file"])
        if not os.path.exists(path):
            fail("%s is missing from %s" % (spec["file"], folder))
        with open(path, "rb") as fh:
            out[court] = fh.read()
    return out


def outside_repo(folder):
    real = os.path.realpath(folder)
    if real == REPO or real.startswith(REPO + os.sep):
        fail("refusing to save into %s: the judge lists print court staff's "
             "addresses and telephones, so they are never written into this "
             "repository. Save to a folder outside it." % folder)
    os.makedirs(real, exist_ok=True)
    return real


# ---------------------------------------------------------------- parsing

def parse_appellate(raw, court):
    """[{name, role, district, seat, profileUrl}] from one appellate page."""
    spec = COURTS[court]
    text = raw.decode("utf-8", errors="strict") if isinstance(raw, bytes) else raw
    text = re.sub(r"(?s)<!--.*?-->", "", text)
    rows = []
    for cell in re.findall(r"(?is)<td[^>]*>(.*?)</td>", text):
        if "bios/" not in cell:
            continue
        href = re.search(r'(?i)<a\s+href="([^"]+)"', cell)
        strong = re.search(r"(?is)<strong>(.*?)</strong>", cell)
        em = re.search(r"(?is)<em>(.*?)</em>", cell)
        if not (href and strong and em):
            fail("%s page: a judge's cell has lost its link, its <strong> name or "
                 "its <em> district" % court)
        title_name = clean(re.sub(r"<[^>]+>", " ", strong.group(1)))
        seat_text = clean(re.sub(r"<[^>]+>", " ", em.group(1)))
        role = next((t for t in spec["titles"] if title_name.startswith(t + " ")), None)
        if role is None:
            fail("%s page: %r starts with none of the titles %s"
                 % (court, title_name, ", ".join(spec["titles"])))
        name = checked_name(tidy_name(title_name[len(role):]), "%s page" % court)
        m = re.fullmatch(r"District (\d+), %s (\d+)" % spec["seat"], seat_text)
        if not m:
            fail("%s page: %s's seat reads %r, not 'District N, %s N'"
                 % (court, name, seat_text, spec["seat"]))
        profile = urllib.parse.urljoin(
            spec["url"], urllib.parse.quote(clean(href.group(1)), safe="/:%"))
        rows.append({"name": name, "role": role, "district": int(m.group(1)),
                     "seat": "%s %s" % (spec["seat"], m.group(2)),
                     "profileUrl": profile})
    return rows


def open_pdf(raw):
    # Only the weekly read of the two PDF lists needs pymupdf, and
    # update-ms-judges-roster.yml installs it; --selftest and --check, which
    # the smoke job runs, never reach this line, so the import is declared
    # optional rather than paid for by every pull request.
    try:
        import pymupdf
    except ImportError:
        raise RuntimeError("reading the judges' lists needs pymupdf: "
                           "pip install -c scripts/requirements.txt pymupdf")
    return pymupdf.open(stream=raw, filetype="pdf")


def pdf_lines(raw):
    lines = []
    for page in open_pdf(raw):
        lines.extend(page.get_text().split("\n"))
    return lines


def judge_phone_cells(raw, court):
    """{name: the Phone cell on that judge's row}, read by position.

    Each header row ("Address", a town column, "Phone" and the column after
    it, "Fax" on every district but one circuit district's "E-mail", read
    2026-10-17) gives the columns' left edges, and every header must give the
    same ones; a continuation page without a header takes them from the
    others. A judge's row is one whose first word is "Judge" alone in the
    left-hand column. The name is the words between that and the Address
    column, and the telephone the words in the Phone column, left of the
    column after it, which is never read. attach_phones() then requires the names to be
    exactly the ones the line read found, so the two reads cannot describe
    different tables."""
    pages = [page.get_text("words") for page in open_pdf(raw)]
    cols = set()
    for words in pages:
        for w in words:
            if w[4] != "Phone":
                continue
            row = sorted((v for v in words if abs(v[1] - w[1]) < 2), key=lambda v: v[0])
            addr = [v for v in row if v[4] == "Address"]
            after = [v for v in row if v[0] > w[2]]
            if addr and after:
                cols.add((round(addr[0][0]), round(w[0]), round(after[0][0])))
    if len(cols) != 1:
        fail("the %s list's Address, Phone and next columns start at %s, not at one "
             "place on every page: the layout changed" % (court, sorted(cols) or "no place"))
    addr_x, phone_x, fax_x = cols.pop()
    out = {}
    for words in pages:
        for w in words:
            if w[4] != "Judge":
                continue
            row = sorted((v for v in words if abs(v[1] - w[1]) < 2), key=lambda v: v[0])
            if tuple(row[0][:5]) != tuple(w[:5]) or len(row) < 2 or row[1][0] - w[2] < 10:
                continue
            name = tidy_name(" ".join(v[4] for v in row[1:] if v[2] <= addr_x - 2))
            if name in out:
                fail("the %s list prints two judges' rows named %s" % (court, name))
            out[name] = clean(" ".join(v[4] for v in row
                                       if phone_x - 3 <= v[0] < fax_x - 3))
    return out


def attach_phones(court, districts, cells):
    """The list's judges, each as {"name", "phone"} where the judge has a number
    of their own and as a bare name otherwise. Returns (judges whose Phone cell
    is not one telephone number, judges whose number the list prints for another
    judge too), both carried with no number; see the module docstring."""
    names = [n for v in districts.values() for n in v["judges"]]
    if sorted(names) != sorted(cells):
        fail("the %s list's lines and its table rows name different judges (%s): "
             "the layout changed" % (court, ", ".join(sorted(set(names) ^ set(cells))[:4])))
    shaped = {n: p for n, p in cells.items() if PHONE_CELL_RE.match(p)}
    odd = sorted(n for n, p in cells.items() if p and n not in shaped)
    count = collections.Counter(re.sub(r"\D", "", p) for p in shaped.values())
    shared = sorted(n for n, p in shaped.items() if count[re.sub(r"\D", "", p)] > 1)
    for v in districts.values():
        v["judges"] = [{"name": n, "phone": shaped[n]}
                       if n in shaped and n not in shared else n
                       for n in v["judges"]]
    return odd, shared


def split_counties(text):
    text = re.sub(r"(?i)\s*\bcount(?:y|ies)\b\.?\s*$", "", clean(text))
    parts = re.split(r"\s*,\s*(?:and\s+)?|\s+and\s+", text)
    return [p for p in (x.strip() for x in parts) if p]


def parse_trial_lines(lines, court):
    """(listUpdated, {district: {"counties": [...], "judges": [names]}})."""
    word = COURTS[court]["word"]
    head = re.compile(r"^(\d+)(?:st|nd|rd|th) %s District$" % word)
    stops = {"Address", "Name", "Judge"}
    updated = None
    for line in lines[:12]:
        m = UPDATED_RE.search(line)
        if m:
            updated = iso(*m.groups())
            break
    if updated is None:
        fail("the %s list prints no 'Updated <Month> <D>, <YYYY>' line at its top"
             % court)
    lines = [clean(l) for l in lines]
    districts, current, i = {}, None, 0
    while i < len(lines):
        line = lines[i]
        m = head.match(line)
        if m:
            current = int(m.group(1))
            if current in districts:
                fail("the %s list heads district %d twice" % (court, current))
            buf, j = [], i + 1
            while j < len(lines) and lines[j] not in stops and not head.match(lines[j]):
                buf.append(lines[j])
                j += 1
            districts[current] = {"counties": split_counties(" ".join(buf)),
                                  "judges": []}
            i = j
            continue
        if line == "Judge":
            if current is None:
                fail("the %s list prints a judge before its first district heading"
                     % court)
            name = next((l for l in lines[i + 1:i + 3] if l), "")
            districts[current]["judges"].append(
                checked_name(tidy_name(name), "%s list, district %d" % (court, current)))
        i += 1
    return updated, districts


def map_counties(path):
    """{unit: frozenset of lowercased county names} from a shipped court map."""
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    out = {}
    for f in data["features"]:
        p = f["properties"]
        out.setdefault(int(p["unit"]), set()).update(c.lower() for c in p["counties"])
    return {k: frozenset(v) for k, v in out.items()}


def appellate_units(path):
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    units = set()
    for f in data["features"]:
        p = f["properties"]
        units.update(p["units"] if "units" in p else [p["unit"]])
    return units


def structure_of(court, districts, maps):
    """Which shipped map the list's own headings describe."""
    seen = {d: frozenset(c.lower() for c in v["counties"]) for d, v in districts.items()}
    hits = [name for name, units in maps.items() if units == seen]
    if len(hits) == 1:
        return hits[0]
    if not hits:
        diffs = []
        for name, units in maps.items():
            bad = sorted(d for d in set(units) | set(seen) if units.get(d) != seen.get(d))
            diffs.append("%s differs in district(s) %s" % (name, ", ".join(map(str, bad))))
        fail("the %s list's district headings match neither shipped map (%s). The "
             "list describes districts this app does not draw; read it and the "
             "laws before shipping." % (court, "; ".join(diffs)))
    fail("the %s list's headings match both shipped maps, which cannot be told "
         "apart" % court)


# ---------------------------------------------------------------- assembly

def apply_changes(court, updated, districts, changes=CHANGES):
    """The list's judges with CHANGES applied; each entry re-tested against the
    list, and failing once the list has caught up."""
    notes = {}
    for ch in changes:
        if ch["court"] != court:
            continue
        where = "CHANGES entry %s district %d (%s)" % (court, ch["district"], ch["out"])
        if ch["district"] not in districts:
            fail("%s names a district the list does not carry" % where)
        judges = districts[ch["district"]]["judges"]
        if updated >= ch["effective"]:
            fail("%s: the list is dated %s, on or after the change (%s), so it should "
                 "already show it. Read the list and delete the entry."
                 % (where, updated, ch["effective"]))
        names = [j if isinstance(j, str) else j["name"] for j in judges]
        if ch["out"] not in names:
            fail("%s: the list no longer prints %s there, so it has been updated or "
                 "the district renumbered. Read it and delete or rewrite the entry."
                 % (where, ch["out"]))
        if ch["in"] and ch["in"] in names:
            fail("%s: the list already prints %s, so it has caught up. Read it and "
                 "delete the entry." % (where, ch["in"]))
        k = names.index(ch["out"])
        if ch["in"]:
            judges[k] = {"name": ch["in"], "note": ch["note"], "source": ch["source"]}
        else:
            del judges[k]
            notes.setdefault(ch["district"], []).append(
                {"text": ch["note"], "label": ch["source"]["label"],
                 "url": ch["source"]["url"]})
    return notes


def elected_block(court, units, elected=None):
    """What the roster carries for `court` on the districts drawn from 1 January
    2027 (`units`) while its list still describes the earlier ones: ELECTED_2027
    as the app reads it. A table that does not fit the map stops the build."""
    spec = (ELECTED_2027 if elected is None else elected)[court]
    source = {"label": "Certified result", "url": spec["url"]}
    districts = {d: {"members": [], "notes": []} for d in sorted(units)}
    seats, people = set(), {}
    for d, seat, who in spec["seats"]:
        if d not in districts or (d, seat) in seats:
            fail("ELECTED_2027 %s: district %d %s is not on the 2027 map, or is "
                 "listed twice" % (court, d, seat))
        seats.add((d, seat))
        if isinstance(who, dict) and "name" not in who:
            districts[d]["notes"].append(dict(who))
            continue
        named = who["name"] if isinstance(who, dict) else who
        for n in [named] if isinstance(named, str) else named:
            if not NAME_RE.match(n) or NOT_A_NAME.search(n) or people.get(n, d) != d:
                fail("ELECTED_2027 %s district %d %s: %r is not a name, or is in "
                     "another district too" % (court, d, seat, n))
            people[n] = d
        if isinstance(who, dict):
            districts[d]["members"].append({
                "name": named, "seat": seat, "note": who["note"],
                "source": {"label": who["label"], "url": who["url"]}})
        elif isinstance(who, str):
            districts[d]["members"].append({"name": who, "seat": seat, "source": source})
        else:
            districts[d]["notes"].append({
                "title": "Runoff",
                "text": "%s was not decided on 3 November 2026: no candidate had a "
                        "majority. The runoff of 1 December 2026 between %s and %s, "
                        "the two with the most votes, decides it. The Secretary of "
                        "State had published no result of that runoff by 4 December "
                        "2026." % (seat, who[0], who[1]),
                "label": source["label"], "url": source["url"]})
    empty = [d for d, v in districts.items() if not v["members"] and not v["notes"]]
    if empty:
        fail("ELECTED_2027 %s names nobody for district(s) %s of the 2027 map"
             % (court, empty))
    return {"readFrom": spec["url"], "certified": spec["certified"],
            "districts": {str(d): {k: v for k, v in rec.items() if v}
                          for d, rec in districts.items()}}


def assemble(appellate, trial, maps, appellate_maps, changes=CHANGES, elected=None):
    """The roster. `appellate` is {court: rows}, `trial` is {court: (updated,
    districts)}, `maps` is {court: {structure: {unit: counties}}}, and
    `appellate_maps` is {court: set of units}."""
    courts = {}
    for court in ("supreme", "appeals"):
        spec, rows = COURTS[court], appellate[court]
        want = spec["districts"] * spec["per"]
        if len(rows) != want:
            fail("the %s page names %d judges; the court has %d seats, so a "
                 "difference is a vacancy or a layout change and wants a person"
                 % (court, len(rows), want))
        units = set(range(1, spec["districts"] + 1))
        if units != appellate_maps[court]:
            fail("the %s map carries districts %s, not 1-%d"
                 % (court, sorted(appellate_maps[court]), spec["districts"]))
        seats = {}
        for r in rows:
            if r["district"] not in units:
                fail("the %s page puts %s in district %d, which the map does not "
                     "carry" % (court, r["name"], r["district"]))
            seats.setdefault(r["district"], []).append(r)
        for d in sorted(units):
            got = sorted(r["seat"] for r in seats.get(d, []))
            want_seats = ["%s %d" % (spec["seat"], n) for n in range(1, spec["per"] + 1)]
            if got != want_seats:
                fail("the %s page prints district %d's seats as %s, not %s"
                     % (court, d, got, want_seats))
        chiefs = [r["name"] for r in rows if r["role"] == spec["chief"]]
        if len(chiefs) != 1:
            fail("the %s page names %d %ss" % (court, len(chiefs), spec["chief"]))
        courts[court] = {"readFrom": spec["url"], "districts": {
            str(d): {"members": [
                {"name": r["name"], "role": r["role"], "seat": r["seat"],
                 "profileUrl": r["profileUrl"]}
                for r in sorted(seats[d], key=lambda r: r["seat"])]}
            for d in sorted(units)}}

    appellate_names = {r["name"] for court in ("supreme", "appeals")
                       for r in appellate[court]}
    for court in ("chancery", "circuit"):
        spec = COURTS[court]
        updated, districts = trial[court]
        districts = {d: {"counties": v["counties"], "judges": list(v["judges"])}
                     for d, v in districts.items()}
        structure = structure_of(court, districts, maps[court])
        notes = apply_changes(court, updated, districts, changes)
        seen = {}
        total = 0
        for d, v in sorted(districts.items()):
            if not v["judges"]:
                fail("the %s list names no judge for district %d" % (court, d))
            for j in v["judges"]:
                name = j if isinstance(j, str) else j["name"]
                if name in seen:
                    fail("the %s list names %s in district %d and district %d"
                         % (court, name, seen[name], d))
                seen[name] = d
                if name in appellate_names:
                    fail("the %s list names %s in district %d, who sits on an "
                         "appellate court: the list predates the move. Add a "
                         "CHANGES entry from the court's or the Governor's own "
                         "announcement." % (court, name, d))
                total += 1
        if total < spec["floor"]:
            fail("the %s list names %d judges, below the floor of %d — too few to "
                 "ship without a person looking" % (court, total, spec["floor"]))
        courts[court] = {
            "readFrom": spec["url"], "listUpdated": updated, "structure": structure,
            "districts": {str(d): dict(
                {"members": [{"name": j} if isinstance(j, str) else j
                             for j in v["judges"]]},
                **({"notes": notes[d]} if d in notes else {}))
                for d, v in sorted(districts.items())}}
        if structure == "until-2027":
            courts[court]["elected2027"] = elected_block(
                court, set(maps[court]["from-2027"]), elected)
    return {"courts": courts}


def load_maps():
    maps = {court: {s: map_counties(os.path.join(APP, f))
                    for s, f in COURTS[court]["maps"].items()}
            for court in ("chancery", "circuit")}
    appellate_maps = {court: appellate_units(os.path.join(APP, f))
                      for court, f in APPELLATE_MAPS.items()}
    return maps, appellate_maps


def render(payload):
    return json.dumps(payload, indent=1, ensure_ascii=False) + "\n"


def summary(payload):
    parts = []
    for court, v in payload["courts"].items():
        n = sum(len(d["members"]) for d in v["districts"].values())
        extra = ""
        if "listUpdated" in v:
            phones = sum(1 for d in v["districts"].values()
                         for m in d["members"] if m.get("phone"))
            extra = ", %d with a telephone, list of %s, %s" % (
                phones, v["listUpdated"], v["structure"])
        parts.append("%s %d districts/%d judges%s" % (court, len(v["districts"]), n, extra))
    return "; ".join(parts)


# ---------------------------------------------------------------- check

def check(payload, maps, appellate_maps, changes=CHANGES, elected=None):
    """Problems with a shipped roster, offline. Empty when it is sound."""
    problems = []
    courts = payload.get("courts") or {}
    if set(courts) != set(COURTS):
        return ["courts are %s, not %s" % (sorted(courts), sorted(COURTS))]
    if set(payload) - {"courts", "refused"}:
        problems.append("top-level keys are %s" % sorted(payload))
    if "refused" in payload:
        problems += stamp_problems(payload["refused"])
    names = {}
    for court in ("supreme", "appeals"):
        spec, v = COURTS[court], courts[court]
        if v.get("readFrom") != spec["url"]:
            problems.append("%s readFrom is %r" % (court, v.get("readFrom")))
        if {int(d) for d in v["districts"]} != appellate_maps[court]:
            problems.append("%s districts %s do not match its map" % (court, sorted(v["districts"])))
        for d, rec in v["districts"].items():
            seats = sorted(m.get("seat", "") for m in rec["members"])
            if seats != ["%s %d" % (spec["seat"], n) for n in range(1, spec["per"] + 1)]:
                problems.append("%s district %s seats are %s" % (court, d, seats))
            for m in rec["members"]:
                names[m["name"]] = court
                if m.get("role") not in spec["titles"] or not m.get("profileUrl", "").startswith(BASE + "/"):
                    problems.append("%s district %s: %s carries role %r and profile %r"
                                    % (court, d, m["name"], m.get("role"), m.get("profileUrl")))
        chiefs = [m for rec in v["districts"].values() for m in rec["members"]
                  if m.get("role") == spec["chief"]]
        if len(chiefs) != 1:
            problems.append("%s has %d %ss" % (court, len(chiefs), spec["chief"]))
    phones = {"chancery": [], "circuit": []}
    for court in ("chancery", "circuit"):
        spec, v = COURTS[court], courts[court]
        if v.get("readFrom") != spec["url"]:
            problems.append("%s readFrom is %r" % (court, v.get("readFrom")))
        structure = v.get("structure")
        if structure not in spec["maps"]:
            problems.append("%s structure is %r" % (court, structure))
            continue
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", v.get("listUpdated") or ""):
            problems.append("%s listUpdated is %r" % (court, v.get("listUpdated")))
            continue
        # Exactly what the table says while the list is of the earlier districts,
        # and nothing once the list describes the 2027 ones.
        want = (elected_block(court, set(maps[court]["from-2027"]), elected)
                if structure == "until-2027" else None)
        for d, seat, who in (elected or ELECTED_2027).get(court, {}).get("seats", ()):
            if isinstance(who, dict) and "counties" in who and (
                    {c.lower() for c in who["counties"]} != maps[court]["from-2027"].get(d)):
                problems.append("ELECTED_2027 %s %d %s: the runoff's counties are not "
                                "the 2027 district's" % (court, d, seat))
        if v.get("elected2027") != want:
            problems.append("%s elected2027 is not what ELECTED_2027 builds for a "
                            "list that is %s" % (court, structure))
        units = set(maps[court][structure])
        if {int(d) for d in v["districts"]} != units:
            problems.append("%s districts do not match the %s map" % (court, structure))
        total = 0
        for d, rec in v["districts"].items():
            if not rec.get("members"):
                problems.append("%s district %s names nobody" % (court, d))
            for m in rec.get("members", []):
                total += 1
                n = m.get("name", "")
                if not NAME_RE.match(n) or NOT_A_NAME.search(n):
                    problems.append("%s district %s: %r is not a name" % (court, d, n))
                if n in names:
                    problems.append("%s district %s: %s also sits on the %s court"
                                    % (court, d, n, names[n]))
                extra = set(m) - {"name", "note", "source", "phone"}
                if extra:
                    problems.append("%s district %s: %s carries %s" % (court, d, n, sorted(extra)))
                if "phone" in m:
                    # The value is never printed: the message names the seat.
                    if not PHONE_CELL_RE.match(str(m["phone"])):
                        problems.append("%s district %s: %s's telephone is not one "
                                        "telephone number" % (court, d, n))
                    phones[court].append(re.sub(r"\D", "", str(m["phone"])))
        if total < spec["floor"]:
            problems.append("%s names %d judges, below its floor of %d" % (court, total, spec["floor"]))
        shared = sorted(p for p, k in collections.Counter(phones[court]).items() if k > 1)
        if shared:
            problems.append("%s: %d telephone number(s) ride two or more judges, which "
                            "makes them the court office's line" % (court, len(shared)))
        if len(phones[court]) < spec["phone_floor"]:
            problems.append("%s: %d judges carry a telephone, below its floor of %d"
                            % (court, len(phones[court]), spec["phone_floor"]))
        # Every change is applied, and none has outlived its list.
        for ch in changes:
            if ch["court"] != court:
                continue
            rec = v["districts"].get(str(ch["district"]), {})
            got = [m.get("name") for m in rec.get("members", [])]
            if v["listUpdated"] >= ch["effective"]:
                problems.append("CHANGES %s %d: the list is dated %s, on or after the "
                                "change; retire the entry" % (court, ch["district"], v["listUpdated"]))
            if ch["out"] in got:
                problems.append("CHANGES %s %d: %s is still named" % (court, ch["district"], ch["out"]))
            if ch["in"]:
                if [m for m in rec.get("members", []) if m.get("name") == ch["in"]
                        and m.get("source") == ch["source"] and m.get("note") == ch["note"]] == []:
                    problems.append("CHANGES %s %d: %s is not named with the entry's note "
                                    "and source" % (court, ch["district"], ch["in"]))
            elif {"text": ch["note"], "label": ch["source"]["label"],
                  "url": ch["source"]["url"]} not in rec.get("notes", []):
                problems.append("CHANGES %s %d: the district carries no note for %s"
                                % (court, ch["district"], ch["out"]))
    return problems


# ---------------------------------------------------------------- selftest

def expect_fail(what, fn, *args):
    """Run fn(*args), which must stop the build; its FAIL line is swallowed so a
    passing selftest prints one line."""
    import contextlib
    import io

    with contextlib.redirect_stderr(io.StringIO()) as err:
        try:
            fn(*args)
        except SystemExit:
            return err.getvalue()
    raise AssertionError("%s must stop the build" % what)


def selftest():
    cell = ('<td><!-- <a href="bios/old.php"> --><a href="bios/judgeSt. Pe\'.php" '
            'aria-label="x"><img src="t.jpg"><br><span><strong>Judge Amy Lassitter '
            'St. P&eacute;</strong><br></span></a> <em>District 5, Position 2</em>'
            '<p>bio</p></td>')
    rows = parse_appellate(cell, "appeals")
    assert rows == [{"name": "Amy Lassitter St. P\u00e9", "role": "Judge", "district": 5,
                     "seat": "Position 2",
                     "profileUrl": BASE + "/appellatecourts/coa/bios/judgeSt.%20Pe%27.php"}], rows
    rows = parse_appellate('<td><a href="bios/j.php"><strong>Judge Anthony N. Lawrence, '
                           'III</strong></a><em>District 5, Position 1</em></td>', "appeals")
    assert rows[0]["name"] == "Anthony N. Lawrence III", rows

    # The staff lines are invented (a list's real staff are never written here,
    # not even as a fixture); the judges' names are as the list prints them.
    lines = ["Chancery Court Judges and Staff", "Updated August 1, 2025",
             "1st Chancery District", "Alcorn, Tishomingo,", "and Union counties",
             "Address", "Judge", "Jacqueline Mask", "P.O. Box 100", "Exampleton 00000",
             "Court Reporter", "Pat Example", "100 Example Circle",
             "Judge  ", "Michael P. Mills, Jr.", "Staff Attorney", "Sam Example",
             "2nd Chancery District", "Hinds County", "Address",
             "Judge", "Grady F. Tollison, III."]
    updated, d = parse_trial_lines(lines, "chancery")
    assert updated == "2025-08-01"
    assert d == {1: {"counties": ["Alcorn", "Tishomingo", "Union"],
                     "judges": ["Jacqueline Mask", "Michael P. Mills Jr."]},
                 2: {"counties": ["Hinds"], "judges": ["Grady F. Tollison III"]}}, d
    # A layout change that puts an address where a name was stops the build.
    for bad in ("P.O. Box 100", "100 Example Circle", "someone@example.com"):
        expect_fail("an address under 'Judge' (%r)" % bad,
                    parse_trial_lines, lines[:6] + ["Judge", bad], "chancery")

    today = {1: frozenset({"alcorn", "tishomingo", "union"}), 2: frozenset({"hinds"})}
    y2027 = {1: frozenset({"alcorn", "tishomingo"}), 2: frozenset({"hinds", "union"})}
    maps = {"until-2027": today, "from-2027": y2027}
    assert structure_of("chancery", d, maps) == "until-2027"
    moved = {1: {"counties": ["Alcorn", "Tishomingo"]}, 2: {"counties": ["Hinds", "Union"]}}
    assert structure_of("chancery", moved, maps) == "from-2027"
    expect_fail("a list matching neither map", structure_of, "chancery",
                {1: {"counties": ["Alcorn"]}, 2: {"counties": ["Hinds"]}}, maps)

    src = {"label": "x", "url": "https://example.test/a"}
    swap = {"court": "chancery", "district": 1, "out": "Jacqueline Mask",
            "in": "New Judge", "effective": "2026-07-01", "note": "n", "source": src}
    died = {"court": "chancery", "district": 1, "out": "Michael P. Mills Jr.",
            "in": None, "effective": "2026-09-16", "note": "died", "source": src}

    def run(changes, upd="2025-08-01", dists=None):
        dists = dists or {k: {"counties": list(v["counties"]), "judges": list(v["judges"])}
                          for k, v in d.items()}
        return apply_changes("chancery", upd, dists, changes), dists

    notes, got = run([swap, died])
    assert got[1]["judges"] == [{"name": "New Judge", "note": "n", "source": src}], got
    assert notes == {1: [{"text": "died", "label": "x", "url": src["url"]}]}, notes
    for label, changes, upd in (
            ("a list dated on or after the change", [swap], "2026-07-01"),
            ("a list that no longer prints the person who left",
             [dict(swap, out="Somebody Else")], "2025-08-01"),
            ("a list that already prints the person who arrived",
             [dict(swap, **{"in": "Michael P. Mills Jr."})], "2025-08-01")):
        expect_fail("a CHANGES entry over %s" % label, run, changes, upd)

    # The whole assembly: exact appellate seats, the overlap gate, and check().
    letters = "abcdefghijklmnopqrstuvwxyz"

    def bench(court, n_d, per):
        spec = COURTS[court]
        return [{"name": "Appellate %s Judge %s %s" % (court.title(), letters[dd], letters[s]),
                 "role": spec["chief"] if (dd, s) == (1, 1) else spec["titles"][-1],
                 "district": dd, "seat": "%s %d" % (spec["seat"], s),
                 "profileUrl": spec["url"].rsplit("/", 1)[0] + "/bios/x.php"}
                for dd in range(1, n_d + 1) for s in range(1, per + 1)]

    def benchful(prefix, base):
        return {k: {"counties": v["counties"],
                    "judges": list(base.get(k, [])) +
                    ["%s Judge %s %s%s" % (prefix, letters[k], c, e)
                     for c in letters for e in "ab"]}
                for k, v in d.items()}

    # Telephones. Every judge gets an invented number of their own, except two
    # who share one (the court office's line, carried on neither) and one whose
    # Phone cell holds two numbers (carried as nothing); the lists' real
    # numbers are never written here either.
    def phoned(court, dists):
        names = [n for v in dists.values() for n in v["judges"]]
        cells = {n: "(555)%03d-%04d" % (i // 10000, i % 10000) for i, n in enumerate(names)}
        cells[names[2]] = cells[names[1]]
        cells[names[3]] = "(555)000-0000 (555)000-0001"
        odd, shared = attach_phones(court, dists, cells)
        assert odd == [names[3]] and shared == sorted(names[1:3]), (odd, shared)
        flat = [j for v in dists.values() for j in v["judges"]]
        assert all(isinstance(j, str) for j in flat[1:4]), flat[:5]
        assert all(PHONE_CELL_RE.match(j["phone"]) for j in flat[:1] + flat[4:]), flat[4:6]
        return dists

    appellate = {"supreme": bench("supreme", 3, 3), "appeals": bench("appeals", 5, 2)}
    appellate_maps = {"supreme": {1, 2, 3}, "appeals": {1, 2, 3, 4, 5}}
    trial = {"chancery": ("2025-08-01", phoned("chancery", benchful(
                 "Chancery", {k: v["judges"] for k, v in d.items()}))),
             "circuit": ("2026-02-04", phoned("circuit", benchful("Circuit", {})))}
    expect_fail("a table naming a judge the lines do not", attach_phones, "circuit",
                benchful("Circuit", {}), {"Somebody Else": "(555)000-0000"})
    all_maps = {"chancery": maps, "circuit": maps}
    # The judges elected to the 2027 districts: one elected, one seat for the
    # runoff, one note. Invented names.
    cert = {"url": "https://example.test/cert.pdf", "certified": "2026-11-30", "seats": (
        (1, "Place 1", "Elected Person"), (1, "Place 2", ("First Runner", "Second Runner")),
        (2, "Place 1", {"title": "t", "text": "x", "label": "l", "url": "https://example.test/n"}),
        (2, "Place 2", {"name": "Appointed Person", "note": "how", "label": "l",
                        "url": "https://example.test/a"}))}
    elect = {"chancery": cert, "circuit": cert}
    block = elected_block("chancery", {1, 2}, elect)
    assert block["districts"]["1"]["members"] == [
        {"name": "Elected Person", "seat": "Place 1",
         "source": {"label": "Certified result", "url": cert["url"]}}], block
    note = block["districts"]["1"]["notes"][0]
    assert note["title"] == "Runoff" and "Place 2 was not decided" in note["text"] \
        and "between First Runner and Second Runner" in note["text"], note
    assert block["districts"]["2"] == {"members": [
        {"name": "Appointed Person", "seat": "Place 2", "note": "how",
         "source": {"label": "l", "url": "https://example.test/a"}}],
        "notes": [cert["seats"][2][2]]}, block
    for label, seats in (
            ("a district the 2027 map does not carry", cert["seats"] + ((3, "Place 1", "A B"),)),
            ("a seat listed twice", cert["seats"] + ((1, "Place 1", "A B"),)),
            ("an address where a name belongs", cert["seats"] + ((2, "Place 3", "P.O. Box 1"),)),
            ("one person in two districts", cert["seats"] + ((2, "Place 3", "Elected Person"),)),
            ("an appointee in two districts", cert["seats"] + (
                (1, "Place 3", dict(cert["seats"][3][2])),)),
            ("a 2027 district naming nobody", cert["seats"][:2])):
        expect_fail("ELECTED_2027 with %s" % label, elected_block, "chancery", {1, 2},
                    {"chancery": dict(cert, seats=seats)})
    payload = assemble(appellate, trial, all_maps, appellate_maps, [swap, died], elect)
    assert payload["courts"]["chancery"]["structure"] == "until-2027"
    assert payload["courts"]["chancery"]["elected2027"] == block
    assert payload["courts"]["chancery"]["districts"]["1"]["notes"][0]["text"] == "died"
    assert not check(payload, all_maps, appellate_maps, changes=[swap, died], elected=elect), \
        check(payload, all_maps, appellate_maps, changes=[swap, died], elected=elect)
    # check() notices a hand edit that undoes a change.
    edited = json.loads(json.dumps(payload))
    edited["courts"]["chancery"]["districts"]["1"]["members"][0] = {"name": "Jacqueline Mask"}
    assert check(edited, all_maps, appellate_maps, changes=[swap, died], elected=elect)
    # ...a hand edit to an elected name, and a list of the 2027 districts that
    # still carries the block.
    edited = json.loads(json.dumps(payload))
    edited["courts"]["chancery"]["elected2027"]["districts"]["1"]["members"][0]["name"] = "X Y"
    assert check(edited, all_maps, appellate_maps, changes=[swap, died], elected=elect)
    edited = json.loads(json.dumps(payload))
    edited["courts"]["chancery"]["structure"] = "from-2027"
    assert any("elected2027" in f for f in
               check(edited, all_maps, appellate_maps, changes=[swap, died], elected=elect))
    # ...one number on two judges, and a telephone that is an address, whose
    # value the message never prints.
    for bad in ("shared", "street"):
        edited = json.loads(json.dumps(payload))
        members = [m for m in edited["courts"]["circuit"]["districts"]["2"]["members"]
                   if m.get("phone")]
        members[0]["phone"] = members[1]["phone"] if bad == "shared" else "100 Example Street"
        found = check(edited, all_maps, appellate_maps, changes=[swap, died], elected=elect)
        assert found and not any("Example" in f for f in found), (bad, found)
    # A trial judge who also sits on an appellate court stops the build.
    moved = benchful("Circuit", {1: [appellate["supreme"][0]["name"]]})
    expect_fail("a trial judge who sits on an appellate court", assemble, appellate,
                dict(trial, circuit=("2026-02-04", moved)), all_maps, appellate_maps,
                [swap, died], elect)
    short = dict(appellate, supreme=appellate["supreme"][:-1])
    expect_fail("an appellate page one seat short", assemble, short, trial, all_maps,
                appellate_maps, [swap, died], elect)
    # A runoff seat names whoever the counties' reports add up to.
    won = runoff(("First Runner", "Second Runner"), {"Alpha": (10, 30), "Beta": (25, 4)})
    assert won["name"] == "First Runner" and "against Second Runner, 35 votes to 34" in won["note"] \
        and won["counties"] == ["Alpha", "Beta"], won
    # A refusal ends the run quietly only where the shipped cards already say so.
    stamp = {"since": "2026-11-27", "lastRead": "2026-12-15"}
    assert "2026-12-15" in on_refusal("u", {"refused": stamp})
    for shipped in (None, {}, {"refused": {"since": "November"}}):
        expect_fail("a refusal the cards do not tell readers about", on_refusal, "u", shipped)
    stamped = dict(payload, refused=stamp)
    assert check(stamped, all_maps, appellate_maps, changes=[swap, died], elected=elect) == [], "stamp"
    for bad in (dict(stamped, refused={"since": "x", "lastRead": "y"}), dict(payload, read="z")):
        assert check(bad, all_maps, appellate_maps, changes=[swap, died], elected=elect), bad.keys()
    print("%s: selftest OK — appellate cells, the list's two lines per judge, an "
          "address refused as a name, map detection, every way a change goes stale, "
          "the overlap and seat gates, a refusal with and without the roster's stamp, the judges elected to the 2027 districts and every way that table goes wrong, a judge's own telephone and the shared one "
          "carried on nobody, and check() catching a hand edit" % LABEL)


# ---------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--check", action="store_true", help="offline shape gate")
    ap.add_argument("--selftest", action="store_true", help="offline, needs no files")
    ap.add_argument("--save", metavar="DIR", help="keep what was fetched, outside the repo")
    ap.add_argument("--offline", metavar="DIR", help="build from a --save folder")
    args = ap.parse_args()
    if args.selftest:
        selftest()
        return
    maps, appellate_maps = load_maps()
    if args.check:
        if not os.path.exists(OUT):
            fail("%s is missing" % os.path.relpath(OUT, REPO))
        with open(OUT, encoding="utf-8") as fh:
            payload = json.load(fh)
        problems = check(payload, maps, appellate_maps)
        for p in problems:
            print("%s --check: FAIL — %s" % (LABEL, p), file=sys.stderr)
        if problems:
            raise SystemExit(1)
        today = datetime.date.today().isoformat()
        for court in ("chancery", "circuit"):
            if payload["courts"][court]["structure"] == "until-2027" and today >= "2027-01-01":
                print("%s --check: NOTE — the %s list still describes the districts "
                      "before 1 January 2027, so the app names the %s judges elected "
                      "on 3 November 2026 from ELECTED_2027, without telephones"
                      % (LABEL, court, court))
            elif payload["courts"][court]["structure"] == "from-2027" and court in ELECTED_2027:
                print("%s --check: NOTE — the %s list describes the 2027 districts, "
                      "so ELECTED_2027's %s table is no longer read; delete it"
                      % (LABEL, court, court))
        print("%s --check: OK — %s" % (LABEL, summary(payload)))
        return
    if args.offline:
        raw = read_saved(args.offline)
    else:
        try:
            raw = fetch_all(outside_repo(args.save) if args.save else None)
        except Refused as exc:
            shipped = None
            if os.path.exists(OUT):
                with open(OUT, encoding="utf-8") as fh:
                    shipped = json.load(fh)
            print("%s: %s" % (LABEL, on_refusal(str(exc), shipped)))
            return
    appellate = {c: parse_appellate(raw[c], c) for c in ("supreme", "appeals")}
    trial = {}
    for c in ("chancery", "circuit"):
        updated, districts = parse_trial_lines(pdf_lines(raw[c]), c)
        odd, shared = attach_phones(c, districts, judge_phone_cells(raw[c], c))
        # Names only, never a number: the run's log is public in Actions.
        if odd:
            print("%s: NOTE — the %s list's Phone cell for %s is not one telephone "
                  "number, so no number is carried" % (LABEL, c, "; ".join(odd)))
        if shared:
            print("%s: NOTE — the %s list prints the same number for %d judges (%s), "
                  "the court office's line, so it rides none of them"
                  % (LABEL, c, len(shared), "; ".join(shared)))
        trial[c] = (updated, districts)
    payload = assemble(appellate, trial, maps, appellate_maps)
    problems = check(payload, maps, appellate_maps)
    if problems:
        fail("the assembled roster fails its own check: " + "; ".join(problems))
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(render(payload))
    print("%s: wrote %s — %s" % (LABEL, os.path.relpath(OUT, REPO), summary(payload)))


if __name__ == "__main__":
    main()
