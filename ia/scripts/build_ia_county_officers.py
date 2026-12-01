#!/usr/bin/env python3
"""
Build data/app/ia-county-officers.json -- the rest of each Iowa county's
ELECTED slate, keyed by 5-digit FIPS GEOID and read by ia/index.html's County
card alongside data/app/ia-county-auditors.json.

Iowa elects six county offices (Iowa Code ch. 331): auditor, treasurer,
recorder, sheriff, county attorney, and the board of supervisors. The AUDITOR
already ships in its own file with its own weekly workflow, because Iowa Code
47.2 makes that office the county's commissioner of elections and it has a
source nothing else shares. THIS file carries the other five.

WHERE EACH OFFICE COMES FROM, AND WHY IT IS NOT ONE SOURCE
------------------------------------------------------------
ISAC's member portal (ia_county_officers_scraper.py) publishes every office in
one table per county, regenerated daily -- but it publishes NO E-MAIL for
anybody, gives supervisors no district, and is measurably wrong about some
supervisor counts. Three offices have a dedicated statewide directory that is
better on every axis (ia_county_officer_sources_scraper.py), so:

    treasurer        ISAC only              -- no statewide directory EXISTS.
    recorder         Iowa Land Records      + ISAC phone if the card lacks one
    sheriff          ISSDA directory (PDF)  + ISAC phone if the card lacks one
    county attorney  ICAA roster (PDF)      + ISAC phone if the card lacks one
    supervisors      ISAC only              -- gated hard, see below.

THE TREASURER HAS NO SECOND WITNESS AND THAT IS RECORDED, NOT PAPERED OVER.
iowatreasurers.org is a payment portal (vehicle registration, property tax); it
names nobody. Every other office here is corroborated by two independent
publishers, and the treasurer is corroborated by one. The row still ships --
ISAC is a real source, published by the counties' own association -- but the
asymmetry is stated here rather than left for a reader to infer.

SUPERVISORS ARE GATED ON IOWA CODE 331.201 AND ON GEOMETRY THIS REPO ALREADY SHIPS
-----------------------------------------------------------------------------------
Section 331.201: a board of supervisors "shall consist of three members unless
the membership is increased to five". A county whose ISAC table lists any other
number is not a county with an unusual board -- it is a stale or partial table,
and shipping it would put a made-up board size in front of a reader. So a
county's supervisors ship only when BOTH hold:

  1. the ISAC row count is exactly 3 or 5, and
  2. it equals the seat count in data/app/ia-county-board-directory.json,
     which was derived from the Legislature's own supervisor-district geometry
     in phase 2 -- a completely independent publisher.

NO COUNT IS STATED HERE, because this one moved four times in five weeks and
the stale figure outlived two of the moves: an earlier version of this
paragraph said seven counties and named Henry, while the shipped file carried
eight and Henry was not among them. The run prints the number it wrote. A
county that fails one of the two tests ships every other office and carries
`supervisorsWithheld` naming the reason, so the card says what it does not know
instead of showing a board that is the wrong size, and the same reader still
gets the board through the county-supervisor layer, which is built from the
geometry rather than from this table.

A THIRD PUBLISHER IS CONSULTED ONLY FOR A COUNTY THAT WOULD OTHERWISE BE
WITHHELD: the county's OWN board page, read by ia_county_board_page_scraper.py,
which is the publisher that IS the board. It is not a tie-break between the two
tables above -- it has to clear both of the same gates on its own, a lawful size
and agreement with the geometry, and a page that names a board the geometry
disagrees with is reported as the MAP being stale rather than preferred over it.
A county whose page is unreachable, or whose cache is absent, is withheld
exactly as before.

NO ADDRESS FROM ANY OF THESE SOURCES IS SHIPPED. The ISAC table and both PDFs
print an address block per officer, and the ICAA's are a mix of courthouse and
PRIVATE LAW OFFICE addresses. The scrapers read those lines only to pull a
phone number and an e-mail out of them; this builder never receives the line
and could not ship one. The County card's office block continues to come from
the auditors' association, which publishes courthouse addresses only.

Usage:
    python3 ia/scripts/ia_county_officers_scraper.py          # ISAC portal
    python3 ia/scripts/ia_county_officer_sources_scraper.py   # the three directories
    python3 ia/scripts/build_ia_county_officers.py
    python3 ia/scripts/build_ia_county_officers.py --check
"""

import datetime
import json
import os
import re
import sys

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # ia/
# The withhold list is FLEET-WIDE and lives at the repo root: one measurement
# behind one list beats three drifting copies.
sys.path.insert(0, os.path.join(os.path.dirname(REPO_ROOT), "scripts"))
import undeliverable  # noqa: E402
APP_DATA_DIR = os.path.join(REPO_ROOT, "data", "app")
CACHE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".cache")

COUNTIES = os.path.join(APP_DATA_DIR, "state-counties.json")
BOARD_DIRECTORY = os.path.join(APP_DATA_DIR, "ia-county-board-directory.json")
ISAC_CACHE = os.path.join(CACHE_DIR, "ia_county_officers.json")
SOURCES_CACHE = os.path.join(CACHE_DIR, "ia_county_officer_sources.json")
EMAILS_CACHE = os.path.join(CACHE_DIR, "ia_county_officer_emails.json")
# The county's own board page, for the handful whose two outside publishers
# disagree. Optional: a tree with no such cache behaves exactly as before.
BOARD_PAGES_CACHE = os.path.join(CACHE_DIR, "ia_county_board_pages.json")
OUT = os.path.join(APP_DATA_DIR, "ia-county-officers.json")

EXPECT_COUNTIES = 99
LEGAL_BOARD_SIZES = (3, 5)          # Iowa Code 331.201

# The ISAC portal publishes party as a letter; ia-county-auditors.json (from a
# different publisher) spells it out, and the two ship side by side on one
# card, so the letters are expanded here rather than in the app. "NP" is Iowa's
# own NO PARTY registration -- a real answer, not a missing one, and distinct
# from the empty cell that means the portal simply printed nothing. An
# unrecognised code FAILS rather than riding onto a card as a bare letter.
# "Democratic", not "Democrat": ia-county-auditors.json already ships the
# adjective form from a different publisher, and both rosters render on ONE
# card -- an auditor labelled "Democratic" beside a treasurer labelled
# "Democrat" reads as two different facts about the same party.
PARTY = {"R": "Republican", "D": "Democratic", "I": "Independent",
         "L": "Libertarian", "NP": "No party", "": None}

# Offices whose source publishes names in ALL CAPS. Only the ICAA roster does;
# Iowa Land Records and the ISSDA directory both publish mixed case, and
# running this over a correctly-cased name risks changing a spelling its own
# publisher chose. So it is keyed by office, not applied by detection.
ALL_CAPS_SOURCES = ("countyAttorney",)
_ROMAN = {"II", "III", "IV", "V"}

# Offices carried here, and the ISAC "Office" string each is published under.
OFFICES = [
    ("treasurer", "Treasurer"),
    ("recorder", "Recorder"),
    ("sheriff", "Sheriff"),
    ("countyAttorney", "County Attorney"),
]
SUPERVISOR_OFFICE = "Supervisor"
# Offices with a dedicated statewide directory (the enrichment cache's keys).
ENRICHED = ("recorder", "sheriff", "countyAttorney")

# Floors, not targets. Measured 2026-08-28: treasurer 99, recorder 99,
# sheriff 99, county attorney 99, supervisor boards 92 of 99.
MIN_PER_OFFICE = {"treasurer": 95, "recorder": 95, "sheriff": 95, "countyAttorney": 95}
MIN_BOARDS = 88
# MIN_EMAILS measured 2026-08-29: 97 recorder + 97 attorney + 87 sheriff + 65
# treasurer = 346, and the floor sits above 346 minus the treasurer block.
#
# WHAT IT CATCHES CHANGED when the carry-forward went in on 2026-09-11, and
# saying so matters more than the number. It used to mean "the treasurer
# source going dark fails here rather than shipping silently". It no longer
# means that: if iowatreasurers.org and the county sites all went dark
# tomorrow, every address already in the shipped file would still be carried
# forward under its unchanged officeholder and this floor would not fire --
# which is correct, because those addresses would still be right. What it
# catches now is the ACCUMULATOR breaking: a prior that fails to load, a
# large number of offices changing hands at once, or the merge dropping
# addresses it should have kept. That is the failure this floor actually
# caught on 2026-09-04 and 2026-09-11, and it caught it twice.
MIN_EMAILS = 320
MIN_PHONES = 380
# A divergence is one office in one county where ISAC and the office's own
# directory name different people. 6 measured; the ceiling catches a source
# that has been re-pointed at a different vintage rather than a few counties
# turning over between two publishers' refresh cycles.
MAX_DIVERGENCES = 12

# WHERE THE TWO PUBLISHERS DISAGREE ABOUT WHO HOLDS AN OFFICE, AND A THIRD
# WITNESS SETTLED IT. Keyed (county, office) -> (winner, the page that decided).
# NEITHER PUBLISHER WINS CATEGORICALLY, which is the whole reason this is a
# table of measurements rather than a preference:
#
#   ISAC ships APPOINTED deputies in an elected officer's row -- Crawford, Page
#   and Sioux all name their chief deputy as sheriff, and Page names an
#   assistant as county attorney. Those four are detected automatically
#   (named_in) because the directory's own entry names the same person as a
#   deputy, so they need no pin.
#   THE DIRECTORIES GO STALE -- both are dated documents (ISSDA April 2025,
#   ICAA May 2026). Sac County's own site names Kathryn "Katie" Stange as
#   sheriff; the ISSDA PDF still carries her predecessor Ken McClure.
#
# Everything else diverging is WITHHELD: two publishers naming two different
# people, with nothing to break the tie, is exactly the case where this project
# says so instead of choosing.
DIVERGENCE_RESOLVED = {
    ("Sac", "sheriff"): ("isac", "https://www.saccountyiowa.gov/sheriff"),
}

# ISAC NAMES A SUPERVISOR-ELECT BEFORE THE TERM STARTS. After the 3 November
# 2026 general election ISAC put the District 1 winner in Taylor's table in place
# of the member who still holds the seat, so the County card named him early and
# the district roster could not find him on the county's page (it stopped the
# weekly supervisor run from 14 Nov). Keyed (county, name ISAC prints) -> who
# serves until `until`, the day the entry stops applying and the build fails so
# that someone retires it. Party is ISAC's own, as this file shipped it for that
# person until 7 Nov 2026. Not every newcomer is early: Pottawattamie's Mark
# Shoemaker took office on 17 Nov 2026, because he replaced an appointee
# (pottcounty-ia.gov news, 18 Nov), so he is not here. Check the county's own
# page before adding an entry.
SUPERVISOR_ELECT = {
    ("Taylor", "Rick Cabbage"): {
        "serving": "Ronald Fitzgerald", "party": "R", "until": "2027-01-01",
        "witness": "taylorcounty.iowa.gov: the board page names Ronald Fitzgerald "
                   "for District 1 and the 24 Nov 2026 agenda still heads District 1 "
                   "with him; the certified 2026 general (electionresults.iowa.gov/"
                   "IA/Taylor/127164) elects Rick Cabbage in District 1 for the term "
                   "that begins in January 2027",
    },
}


# A BOARD ISAC LISTS AT AN ILLEGAL SIZE KEEPS THE BOARD LAST SHIPPED (Adam,
# 2026-12-01: "Keep"). On 2026-11-27 ISAC listed 6 supervisor rows for Carroll,
# one of them the county's sheriff, and 4 for Crawford. That is the directory
# being wrong about a board, not the board changing, so the last board that
# passed every gate is carried with `supervisorsLastRead`, the day it was last
# read, the way build_ia_county_chair.py carries a chair. Carried only for
# MAX_CARRY_DAYS and never across 1 January: Iowa supervisors' terms start in
# January, so a board read before then is not a claim about the board after.
# Only the illegal-size failure carries; a size that disagrees with the
# district geometry stays withheld, because there the map may be what moved.
MAX_CARRY_DAYS = 60
BOARD_FIELDS = ("supervisors", "boardPhone", "supervisorPlan", "supervisorSeats",
                "supervisorSource")


def last_read_date(geoid, sups):
    """The day the weekly refresh last shipped exactly this board, or None.

    Used only for a board carried for the first time, whose record carries no
    stamp of its own: newest first, the first refresh commit whose copy of the
    file names these same supervisors for this county. Every board in such a
    refresh had just been read from ISAC and passed the gates. The date is the
    commit's, which can be a few days after the read, never before it.
    """
    import subprocess  # noqa: PLC0415
    rel = os.path.relpath(OUT, REPO_ROOT)
    want = sorted(m.get("name") for m in sups or [])

    def git(*args):
        return subprocess.run(["git"] + list(args), capture_output=True,
                              text=True, check=True, cwd=REPO_ROOT).stdout

    try:
        log = git("log", "-20", "--format=%H %cs",
                  "--grep=^Update IA county officer roster", "--", rel)
        for line in log.splitlines():
            sha, day = line.split()
            then = (json.loads(git("show", "%s:./%s" % (sha, rel))).get(geoid) or {})
            if sorted(m.get("name") for m in then.get("supervisors") or []) == want:
                return day
    except (OSError, ValueError, subprocess.CalledProcessError):
        return None
    return None


def carry_board(was, today, fallback_read):
    """(fields to ship, None) for a carried board, or (None, why it is not)."""
    was = was or {}
    sups = was.get("supervisors") or []
    if len(sups) not in LEGAL_BOARD_SIZES:
        return None, "no legal board was shipped before"
    stamp = was.get("supervisorsLastRead") or fallback_read
    try:
        read = datetime.date.fromisoformat(stamp)
        now = datetime.date.fromisoformat(today)
    except (TypeError, ValueError):
        return None, "no date says when the board was last read"
    if read.year < now.year:
        return None, "1 January has passed since it was read on %s" % stamp
    age = (now - read).days
    if age > MAX_CARRY_DAYS:
        return None, "last read %d days ago, past the %d-day limit" % (age, MAX_CARRY_DAYS)
    out = {k: was[k] for k in BOARD_FIELDS if k in was}
    out["supervisorsLastRead"] = stamp
    return out, None


CARRY_BOARD_CASES = [
    ("Carroll: carried, stamped from the last refresh", "2026-12-01", "2026-11-15",
     {"supervisors": [{"name": n} for n in "ABCDE"], "boardPhone": "1"}, True),
    ("already carried: keeps its own stamp", "2026-12-08", None,
     {"supervisors": [{"name": n} for n in "ABC"], "supervisorsLastRead": "2026-11-15"},
     True),
    ("61 days old: dropped", "2027-01-15", None,
     {"supervisors": [{"name": n} for n in "ABC"], "supervisorsLastRead": "2026-11-15"},
     False),
    ("across 1 January: dropped", "2027-01-02", "2026-12-30",
     {"supervisors": [{"name": n} for n in "ABC"]}, False),
    ("nothing legal shipped before: dropped", "2026-12-01", "2026-11-15",
     {"supervisorsWithheld": "x"}, False),
    ("no date at all: dropped", "2026-12-01", None,
     {"supervisors": [{"name": n} for n in "ABC"]}, False),
]


def seat_serving_members(county, sups, today):
    """Swap a supervisor-elect ISAC already lists for the member still serving.
    Returns (rows, keys used). Raises once an entry's date has passed."""
    out, used = [], set()
    for r in sups:
        key = (county, r["name"])
        pin = SUPERVISOR_ELECT.get(key)
        if pin:
            if today >= pin["until"]:
                raise RuntimeError(
                    "SUPERVISOR_ELECT[%r] ran until %s and the new term has begun -- "
                    "drop the entry" % (key, pin["until"]))
            r = dict(r, name=pin["serving"], party=pin["party"])
            used.add(key)
        out.append(r)
    return out, used


def expand_party(code, county, office):
    key = (code or "").strip().upper()
    if key not in PARTY:
        raise RuntimeError("%s %s: unrecognised party code %r -- add it to PARTY "
                           "deliberately rather than shipping a bare letter"
                           % (county, office, code))
    return PARTY[key]


def title_name(raw):
    """Restore an ALL-CAPS name to display case without flattening it.

    The naive form is wrong for the names this document actually contains:
    "McGOWAN" becomes "Mcgowan", "O\u2019TOOLE" becomes "O\u2019toole", the
    initial in "TY A. STEWART" becomes "a.", and "JR." becomes "Jr." only by
    luck. Mc/Mac, a leading letter-apostrophe, single-letter initials, roman
    numerals and hyphenated surnames are each handled explicitly.
    """
    def cap(word):
        if not word:
            return word
        bare = word.strip(".,")
        if bare.upper() in _ROMAN:
            return bare.upper() + word[len(bare):]
        if len(bare) == 1:
            return word.upper()                       # an initial: "A."
        out = word[0].upper() + word[1:].lower()
        m = re.match(r"^(Mc|Mac)(.+)$", out)
        if m and len(m.group(2)) > 1:
            out = m.group(1) + m.group(2)[0].upper() + m.group(2)[1:]
        m = re.match(r"^([A-Za-z][\u2019'])(.+)$", out)
        if m:
            out = m.group(1) + m.group(2)[0].upper() + m.group(2)[1:]
        return out

    words = []
    for word in (raw or "").split():
        words.append("".join(cap(part) if part != "-" else "-"
                             for part in re.split(r"(-)", word)))
    return " ".join(words)


def load(path, what):
    try:
        with open(path) as f:
            return json.load(f)
    except OSError as e:
        raise RuntimeError("no %s at %s (%s) -- run the scrapers first"
                           % (what, path, e))


# Honorifics and post-nominals the two sources disagree about publishing.
# _SALUTATIONS is the subset display_name may STRIP; _TITLES is the wider set
# name_tokens IGNORES when deciding whether two directories name one person.
# The two differ on purpose, and only in one direction: `sheriff` and `the` are
# safe to ignore while MATCHING ("Sheriff Jane Doe" is Jane Doe) and are not
# salutations, so stripping them would edit what a publisher wrote rather than
# drop a courtesy title. No shipped name begins with either today; keeping them
# out of the strip means none silently loses a word if one ever does.
_SALUTATIONS = {"mr", "mrs", "ms", "miss", "dr", "hon"}
_TITLES = _SALUTATIONS | {"sheriff", "the"}
_SUFFIXES = {"jr", "sr", "ii", "iii", "iv", "jd", "esq", "phd"}


def name_tokens(name):
    """Lower-case name words, with titles, post-nominals and any parenthetical
    designation removed, and hyphens treated as spaces."""
    s = re.sub(r"\([^)]*\)", " ", (name or ""))          # "(J-CINA)", "(MC)"
    s = s.replace("\u2019", "'").replace("-", " ")
    s = re.sub(r"[^A-Za-z' ]+", " ", s).lower()
    toks = [t.strip("'") for t in s.split() if t.strip("'")]
    # Single letters are middle initials ("SHAWN M. HARDEN") and the debris of
    # post-nominals the character filter splits ("J.D." -> "j" "d"). Neither is
    # evidence about which person this is.
    return [t for t in toks
            if len(t) > 1 and t not in _TITLES and t not in _SUFFIXES]


def display_name(raw):
    """The name as a card should print it: a LEADING honorific removed.

    Measured 2026-09-12 on the shipped file: SEVEN records carry one -- six
    supervisors (Benton, Clinton, Keokuk, Lee, Sioux, Washington) and Lee's
    treasurer -- against 340-odd that do not, because ISAC publishes a title
    for those counties and not for the rest. The card prints what this file
    holds, so `Mr. Mike Hadley` sat beside every plain name in the fleet.

    `_SALUTATIONS` is the subset of the `_TITLES` set `name_tokens` already uses
    to decide whether two directories name the same person, so display and
    matching are defined in one place and cannot drift apart. It is a SUBSET
    rather than the same set: `sheriff` and `the` are safe to ignore while
    matching and are not courtesy titles, so stripping either would edit a
    publisher's words. Every strip is printed in the weekly build log.

    ONLY A LEADING HONORIFIC IS TAKEN, and the two records that show why:
      * `Mr. Jim Irwin Jr.` -> `Jim Irwin Jr.` -- a suffix is part of a man's
        name, and `_SUFFIXES` is deliberately a different set.
      * `Dr. Tim Wondra, D.C.` -> `Tim Wondra, D.C.` -- the trailing credential
        is what the county published about him and is not an honorific. Taking
        it would be editing a source rather than normalising a salutation.
    """
    s = (raw or "").strip()
    first, sep, rest = s.partition(" ")
    if sep and first.rstrip(".").lower() in _SALUTATIONS and rest.strip():
        return rest.strip()
    return s


def surname(name):
    toks = name_tokens(name)
    return toks[-1] if toks else ""


def _edit_distance(a, b, cap=2):
    if abs(len(a) - len(b)) > cap:
        return cap + 1
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def party_row_for(isac_rows, established):
    """The ISAC row whose name IS the officer's, or None with the reason why.

    PARTY RIDES A JOIN, NEVER A PICK. Until 2026-09-12 the builder took
    `isac_rows[0] if len(isac_rows) == 1 else None` and read the party off
    that, which meant a county publishing two rows under one office label lost
    the field silently while the NAME, coming from the office's own statewide
    directory, survived. That is what happened on 2026-09-11: ISAC began
    listing assistants and deputies under the officer's own office label --
    four `County Attorney` rows in Cerro Gordo, three in Cherokee, two in six
    more counties, and two `Sheriff` rows in two -- and six county attorneys
    and two sheriffs lost a party ISAC was still publishing. Refusing to pick
    one of several rows was right; dropping the field was the accident.

    So the row is chosen by MATCHING THE NAME ALREADY ESTABLISHED by the other
    directory, which is a join on a fact a second publisher supplied rather
    than a preference among rows this one supplied.

    THREE ANSWERS, and two of them are None:
      exactly one row matches   -> that row (its party may still be blank)
      two or more match         -> None. same_person deliberately folds a
                                   dropped middle name and a one-character
                                   misspelling, and its own docstring names
                                   the limit: two people sharing a surname and
                                   a first initial in one office of one county
                                   read as one. A tie is that limit showing,
                                   so the field is withheld and the reason
                                   printed.
      none matches              -> None, and this is LIVE in eight offices
                                   (measured 2026-09-13), in two shapes. Four
                                   have NO ISAC ROW AT ALL under the label --
                                   Benton's sheriff, Dubuque's county
                                   attorney, Marshall's and Woodbury's
                                   recorders -- so there is nothing to join.
                                   The other four have exactly ONE row and it
                                   names SOMEBODY ELSE: the mislabels, where
                                   ISAC's row is a deputy or an assistant who
                                   appears in the office's own directory as
                                   such. Those four are the whole point of the
                                   join -- the old code read the party off
                                   that row and printed the deputy's party
                                   under the elected officer's name.

                                   CORRECTED 2026-09-13. This bullet used to
                                   name Cerro Gordo's county attorney as the
                                   live no-match case, on the same exact-string
                                   lookup #916 got wrong. ISAC publishes him as
                                   `Carlyle Dalen, D`; the join matches it (see
                                   the middle-initial case in the selftest) and
                                   he ships WITH a party.

    `established` is the name the record will ship under. Called with no
    established name the answer is None, because there is nothing to join on.
    """
    if not established:
        return None, "no established name to join on"
    matches = [r for r in isac_rows if same_person(r.get("name") or "", established)]
    if len(matches) == 1:
        return matches[0], "matched %r" % matches[0].get("name")
    if not matches:
        return None, "no ISAC row names %r" % established
    return None, ("%d ISAC rows all match %r (%s) -- ambiguous, no party"
                  % (len(matches), established,
                     ", ".join(repr(r.get("name")) for r in matches)))


def same_person(a, b):
    """Do two directories name the SAME person, spelled differently?

    Measured differences that are NOT disagreements about who holds the office:
    honorifics ("Mr. Shawn Harden, J.D." / "SHAWN M. HARDEN"), a dropped middle
    initial, a hyphen ("Cosgrove-Whitmer" / "COSGROVE WHITMER"), spacing inside
    a surname ("VanDerMaaten" / "VAN DER MAATEN"), a suffix ("MARCUS GROSS,
    JR."), a typographic apostrophe ("O'Toole" / "O’TOOLE"), an ICAA
    designation ("JARED HARMON (J-CINA)"), and a single-character misspelling
    ("Rasmussen" / "Rassmussen"). Anything beyond that is treated as a real
    disagreement and the office is withheld -- never resolved by preference.
    """
    ta, tb = name_tokens(a), name_tokens(b)
    if not ta or not tb:
        return False
    ca, cb = "".join(ta), "".join(tb)
    if ca == cb or _edit_distance(ca, cb) <= 1:
        return True          # spacing, apostrophes, one-character misspellings
    sa, sb = set(ta), set(tb)
    if sa <= sb or sb <= sa:
        return True          # a dropped middle name
    # Nicknames. The two directories publish "Jeff"/"Jeffrey", "Sam"/"Samantha",
    # "Tammy"/"Tamara", "Cathy"/"Catherine", "Matt"/"Matthew", "Dave"/"David" --
    # none of which is a prefix rule away from the other, and all of which share
    # a surname and a first initial. In EVERY divergence that turned out to be
    # two different people, the SURNAMES differ outright, so the surname is what
    # this test leans on. The known limit: two people who share a surname and a
    # first initial, in the same office of the same county, would read as one.
    return (_edit_distance(ta[-1], tb[-1]) <= 1 and ta[0][:1] == tb[0][:1])


def named_in(name, blob, officer_name):
    """Is this person named anywhere in a directory entry's own text?

    Used ONLY to detect the ISAC portal publishing an APPOINTED deputy or
    assistant in an elected officer's row. A one-character tolerance is
    deliberate: Crawford's chief deputy is "Rasmussen" to ISAC and
    "Rassmussen" to ISSDA, and an exact test misses exactly that case.
    """
    target = surname(name)
    if len(target) < 4 or not blob:
        return False
    # The officer's OWN name is in their own entry, so it must come out first --
    # otherwise every nickname difference reads as a mislabelled deputy.
    own = set(name_tokens(officer_name))
    return any(_edit_distance(target, w) <= 1
               for w in name_tokens(blob) if len(w) >= 4 and w not in own)


def email_witnesses(name, email):
    """Does this address's local part carry THIS person's name?

    Re-checked against the name the build actually ships, not the one the
    scrape matched. A divergence resolution can change which of two publishers'
    names wins after the address was gathered, and an address witnessed against
    the loser belongs to somebody this card is not naming.
    """
    local = re.sub(r"[^a-z]", "", email.split("@")[0].lower())
    toks = [t.lower() for t in re.findall(r"[A-Za-z]{3,}", name or "")]
    if any(t in local for t in toks):
        return True
    parts = [t.lower() for t in re.findall(r"[A-Za-z]{2,}", name or "")]
    if len(parts) >= 2:
        for sur in parts[1:]:
            if local.startswith(parts[0][0] + sur):
                return True
    return False


def county_domain(county, email):
    """Is this address on the COUNTY's own domain? It is when the domain ends
    in .gov or carries the county's own name (humboldtcounty.iowa.gov,
    tamacounty.org). A consumer or internet-provider host is neither, so no
    list of them is needed."""
    dom = email.rsplit("@", 1)[-1].lower()
    if dom.endswith(".gov") or ".gov." in dom:
        return True
    cn = re.sub(r"[^a-z]", "", (county or "").lower())
    return bool(cn) and cn in re.sub(r"[^a-z]", "", dom)


def supervisor_address(county, members, idx):
    """The address a county's own board page prints in members[idx]'s block,
    and whether it ships on that supervisor: (address, None) when it does,
    (None, why) when it does not, (None, None) when there is none.

    `members` are the page's members under the names this build ships. Since
    2026-10-17 the block is the attribution, as it already was for the phone
    beside it -- Adam ruled that day, for every state, that a personal address
    a government page prints beside an official ships -- so an address carrying
    no name at all ships too. Three refusals remain, each for a way an address
    in the block is measurably not this supervisor's: the page prints it for
    another supervisor too (the board's, the same rule as a shared phone); it
    is on the county's own domain and names neither this supervisor (a county
    mailbox is issued to whoever holds the seat, so one naming nobody here is a
    predecessor's or the board's); or it carries another supervisor's name (a
    welded block).
    """
    email = (members[idx].get("email") or "").strip()
    if not email:
        return None, None
    others = [m for j, m in enumerate(members) if j != idx]
    for m in others:
        if (m.get("email") or "").strip().lower() == email.lower():
            return None, "the page prints it for %s too" % m.get("name")
    if email_witnesses(members[idx].get("name"), email):
        return email, None
    if county_domain(county, email):
        return None, "a county mailbox that does not name this supervisor"
    for m in others:
        if email_witnesses(m.get("name"), email):
            return None, "it carries the name of %s" % m.get("name")
    return email, None


def clean_phone(raw):
    """Keep a phone only if it really is one; never ship a fragment."""
    if not raw:
        return None
    m = re.search(r"\(?\d{3}\)?[\s.-]*\d{3}[\s.-]*\d{4}", raw)
    return re.sub(r"\s+", " ", m.group(0)).strip() if m else None


def supervisor_own_contact(county, members, page, prior_sups, board_phone):
    """Put each supervisor's OWN phone and e-mail on a board the statewide
    directory named, and say where they came from: ("page", n), ("carried", n)
    or (None, 0). `members` is changed in place.

    WHY THIS EXISTS. The county's own board page used to be read only where
    the directory and the district map disagreed about the board's size. Tama
    was such a county, and its page prints a direct line and an address beside
    each of its five supervisors, which the card has shown since 2026-10-17.
    On 2026-11-13 the two publishers agreed about Tama again, the page was no
    longer consulted, and the weekly build dropped all ten contacts while the
    county went on printing every one. A board being named by the directory
    says nothing about whether its members' own contact is still published.

    WHERE THE PAGE WAS READ THIS RUN (`verdict` ok) the contact is the page's:
    a directory member takes what the page prints beside the ONE page member
    who is the same person. A phone the page prints beside two members, or one
    equal to the board's own number, is the board's and stays off the row; an
    address goes through supervisor_address() and keeps its three refusals. So
    a contact the county stops printing is dropped, as it should be.

    WHERE THE PAGE WAS NOT READ THIS RUN and this file already ships a contact
    under the same person, it is carried: a refusal or an outage stops the
    fetch and does not unpublish what was fetched (Adam, 2026-09-19). A new
    holder never inherits one, the rule the row officers' addresses follow.
    """
    def one_match(rows, name):
        hits = [r for r in rows if same_person(r.get("name") or "", name)]
        return hits[0] if len(hits) == 1 else None

    n = 0
    if page and page.get("verdict") == "ok":
        rows = [dict(r, name=display_name(r.get("name") or ""))
                for r in (page.get("members") or [])]
        shared = {}
        for r in rows:
            ph = clean_phone(r.get("phone"))
            if ph:
                shared[ph] = shared.get(ph, 0) + 1
        for m in members:
            r = one_match(rows, m["name"])
            if r is None:
                continue
            ph = clean_phone(r.get("phone"))
            if (ph and "phone" not in m and shared.get(ph) == 1
                    and ph != board_phone):
                m["phone"] = ph
                n += 1
            if "email" not in m:
                addr, why = supervisor_address(county, rows, rows.index(r))
                if addr:
                    m["email"] = addr
                    n += 1
                elif why:
                    print("  PAGE      %-13s %s's address is not shipped: %s"
                          % (county, m["name"], why), file=sys.stderr)
        return ("page", n) if n else (None, 0)
    for m in members:
        was = one_match(prior_sups or [], m["name"])
        if was is None:
            continue
        for key in ("phone", "email"):
            if was.get(key) and key not in m and was[key] != board_phone:
                m[key] = was[key]
                n += 1
    return ("carried", n) if n else (None, 0)


# display_name changes a NAME, and a name here is also the key
# ia-county-board-chairs.json joins on, so the rule gets literal cases rather
# than a comment. Every input below is a string that has really shipped, apart
# from the two guards at the end.
DISPLAY_CASES = [
    ("Mr. Mike Hadley", "Mike Hadley"),
    ("Mrs. Becky Gaylord", "Becky Gaylord"),
    ("Mr. Bruce E. Volz", "Bruce E. Volz"),
    ("Mr. Carl L. Vande Weerd", "Carl L. Vande Weerd"),
    # a suffix is part of the name and _SUFFIXES is deliberately a separate set
    ("Mr. Jim Irwin Jr.", "Jim Irwin Jr."),
    ("Mr. Jack Seward Jr.", "Jack Seward Jr."),
    # a TRAILING credential is what the county published and is not a salutation
    ("Dr. Tim Wondra, D.C.", "Tim Wondra, D.C."),
    # names with no honorific are returned untouched, curly apostrophe included
    ("Jack Seward Jr.", "Jack Seward Jr."),
    ("Shane P. O\u2019Toole", "Shane P. O\u2019Toole"),
    ("Cathy Reece", "Cathy Reece"),
    # guards: a bare title is not a name to strip to nothing, and a surname
    # that merely BEGINS with a title's letters is not a title
    ("Mr.", "Mr."),
    ("Mrs Hadley", "Hadley"),
    ("Drake Wilson", "Drake Wilson"),
    # in _TITLES for matching, NOT in _SALUTATIONS, so never stripped for display
    ("Sheriff Jane Doe", "Sheriff Jane Doe"),
    ("The Honorable Ann Lee", "The Honorable Ann Lee"),
]


# The duplicate-label shape, taken from what ISAC actually published on
# 2026-09-12. `rows` is (name, party) pairs under ONE office label; `want` is
# the party the join may take, or None where it must take none.
PARTY_JOIN_CASES = [
    # the shape that broke it: the officer plus an assistant, in the order
    # ISAC happens to publish them. Both orders, because a pick would depend
    # on the order and a join does not.
    ("Cherokee attorney", [("Elizabeth R. Warnke", ""), ("Ryan Kolpin", "R"),
                           ("Wendy Koch", "R")], "Ryan Kolpin", "R"),
    ("Washington sheriff", [("Gina Greiner", ""), ("Jared Schneider", "R")],
     "Jared Schneider", "R"),
    ("Cass sheriff", [("John Westering", "R"), ("Nicole Wills", "")],
     "John Westering", "R"),
    # one row, the ordinary county: the same join with one candidate
    ("single row", [("Matt Schultz", "R")], "Matt Schultz", "R"),
    # no ISAC row names the officer. The rows here are synthetic, but the
    # SHAPE is live in eight offices (see party_row_for's docstring): four with
    # no ISAC row at all, four whose one row names a deputy. Two non-matching
    # rows is the harder version of the same thing and is what is exercised.
    ("no matching row", [("Jaclyn Smith", ""), ("Kaitlyn Ausborn", "")],
     "Carlyle D. Dalen", None),
    # TWO rows name the same person: same_person folds a dropped middle name,
    # so this is its stated limit showing. Withhold rather than pick.
    ("ambiguous match", [("Ryan Kolpin", "R"), ("Ryan J. Kolpin", "D")],
     "Ryan Kolpin", None),
    # a matched row with no party is a match with nothing to take, NOT a
    # licence to look at the next row
    ("match carries no party", [("Jared Schneider", ""), ("Gina Greiner", "R")],
     "Jared Schneider", None),
    # nothing established to join on (no other directory named the officer)
    ("no established name", [("Ryan Kolpin", "R")], "", None),
    # the officer is named with a middle initial in one directory and not the
    # other, and no second row competes: still one match. THIS is Cerro Gordo's
    # real shape -- ISAC publishes `Carlyle Dalen, D` where the ICAA roster
    # carries `Carlyle D. Dalen` -- and reading that as "no ISAC row at all" is
    # the exact-string error #916 recorded and this change corrects.
    ("middle initial only", [("Carlyle Dalen", "D")], "Carlyle D. Dalen", "D"),
]


# supervisor_address(), on the shapes the board pages print. Every address and
# host here is made up (.example); the shapes are the measured ones: a
# supervisor's own name at a consumer host (Tama), a county mailbox (Humboldt,
# Tama), and the three ways an address in one block is not that supervisor's.
SUPERVISOR_ADDRESS_CASES = [
    ("own name, personal host", "Tama",
     [("Jane Doe", "janedoe@example.com"), ("Al Roe", "aroe@tamacounty.example")],
     0, "janedoe@example.com"),
    ("own name, county host", "Humboldt",
     [("Jane Doe", "jdoe@humboldtcounty.example"), ("Al Roe", None)],
     0, "jdoe@humboldtcounty.example"),
    # the ruling's case: personal mail printed in the block, naming nobody
    ("no name, personal host", "Tama",
     [("Jane Doe", "bluebird7@example.net"), ("Al Roe", None)],
     0, "bluebird7@example.net"),
    # a county mailbox is issued to whoever holds the seat
    ("county mailbox naming somebody else", "Tama",
     [("Jane Doe", "kfrost@tamacounty.example"), ("Al Roe", None)],
     0, None),
    (".gov mailbox naming nobody here", "Humboldt",
     [("Jane Doe", "board@example.gov"), ("Al Roe", None)],
     0, None),
    # a welded block: the neighbour's own address
    ("carries another supervisor's name", "Tama",
     [("Jane Doe", "aroe55@example.com"), ("Al Roe", None)], 0, None),
    # printed for two supervisors, so it is the board's, as a shared phone is
    ("printed for two", "Tama",
     [("Jane Doe", "board5@example.com"), ("Al Roe", "Board5@example.com")],
     0, None),
    ("no address", "Tama", [("Jane Doe", None), ("Al Roe", None)], 0, None),
]


# supervisor_own_contact(), on the shape that lost Tama's ten contacts: the
# directory names the board (name and party, one shared switchboard already
# hoisted to the board), and the county's own page prints a line and an
# address beside each member. Every number and host is made up.
def _own_contact_cases():
    page = {"verdict": "ok", "members": [
        {"name": "Jane Doe", "phone": "555-201-0001",
         "email": "jdoe@tamacounty.example"},
        {"name": "Al Roe", "phone": "555-201-0002",
         "email": "bluebird7@example.net"},
        {"name": "Pat Poe", "phone": "555-201-0009"},
        {"name": "Sam Coe", "phone": "555-201-0009"}]}
    board = lambda: [{"name": "Jane Doe", "party": "Republican"},
                     {"name": "Al Roe", "party": "Republican"},
                     {"name": "Pat Poe"}, {"name": "Sam Coe"}]
    prior = [{"name": "Jane Doe", "phone": "555-201-0001",
              "email": "jdoe@tamacounty.example"},
             {"name": "Old Holder", "phone": "555-201-0003"}]
    out = []
    m = board()
    got = supervisor_own_contact("Tama", m, page, prior, "555-201-0100")
    out.append(("page read: each member's own line and address",
                (got, m[0].get("phone"), m[0].get("email"), m[1].get("email")),
                (("page", 4), "555-201-0001", "jdoe@tamacounty.example",
                 "bluebird7@example.net")))
    out.append(("page read: a number printed beside two is the board's",
                (m[2].get("phone"), m[3].get("phone")), (None, None)))
    out.append(("page read: the directory's party is kept",
                m[0].get("party"), "Republican"))
    m = board()
    got = supervisor_own_contact("Tama", m, page, prior, "555-201-0001")
    out.append(("page read: the board's own number stays off the row",
                m[0].get("phone"), None))
    m = board()
    got = supervisor_own_contact("Tama", m, {"verdict": "unreachable"}, prior,
                                 None)
    out.append(("page not read: the same person's contact is carried",
                (got, m[0].get("phone"), m[0].get("email")),
                (("carried", 2), "555-201-0001", "jdoe@tamacounty.example")))
    out.append(("page not read: nobody inherits a predecessor's line",
                [x.get("phone") for x in m[1:]], [None, None, None]))
    m = board()
    got = supervisor_own_contact("Tama", m, None, None, None)
    out.append(("no page and nothing shipped: nothing is added",
                (got, m), ((None, 0), board())))
    gone = {"verdict": "ok", "members": [{"name": "Jane Doe"}]}
    m = board()
    got = supervisor_own_contact("Tama", m, gone, prior, None)
    out.append(("page read and prints no contact: none is carried",
                (got, m[0].get("phone")), ((None, 0), None)))
    return out


def selftest():
    bad = []
    for raw, want in DISPLAY_CASES:
        got = display_name(raw)
        if got != want:
            bad.append("%r -> %r, wanted %r" % (raw, got, want))
        print("  %-4s %-28r -> %r" % ("OK" if got == want else "FAIL", raw, got))
    for label, pairs, established, want in PARTY_JOIN_CASES:
        rows = [{"name": n, "party": p} for n, p in pairs]
        prow, why = party_row_for(rows, established)
        got = (prow or {}).get("party") or None
        if got != want:
            bad.append("%s -> %r, wanted %r" % (label, got, want))
        print("  %-4s %-24s -> %-6r %s"
              % ("OK" if got == want else "FAIL", label, got, why))
    for label, county, rows, idx, want in SUPERVISOR_ADDRESS_CASES:
        members = [{"name": n, "email": e} for n, e in rows]
        got, why = supervisor_address(county, members, idx)
        if got != want:
            bad.append("%s -> %r, wanted %r" % (label, got, want))
        print("  %-4s %-36s -> %r %s"
              % ("OK" if got == want else "FAIL", label, got, why or ""))
    own = _own_contact_cases()
    for label, got, want in own:
        if got != want:
            bad.append("%s -> %r, wanted %r" % (label, got, want))
        print("  %-4s %s" % ("OK" if got == want else "FAIL", label))
    # the supervisor-elect swap: before its date the serving member ships with
    # the party pinned for them; on its date the build refuses
    rows = [{"name": "Jack Beggs", "party": "R"}, {"name": "Rick Cabbage", "party": "R"}]
    got, used = seat_serving_members("Taylor", rows, "2026-11-25")
    want = ([{"name": "Jack Beggs", "party": "R"},
             {"name": "Ronald Fitzgerald", "party": "R"}], {("Taylor", "Rick Cabbage")})
    try:
        seat_serving_members("Taylor", rows, "2027-01-01")
        expired = "no refusal"
    except RuntimeError:
        expired = "refused"
    for label, g, w in (("supervisor-elect swapped for the serving member", (got, used), want),
                        ("supervisor-elect entry refuses on its date", expired, "refused")):
        if g != w:
            bad.append("%s -> %r, wanted %r" % (label, g, w))
        print("  %-4s %s" % ("OK" if g == w else "FAIL", label))
    for label, today, fallback, was, want in CARRY_BOARD_CASES:
        got = carry_board(was, today, fallback)[0] is not None
        if got != want:
            bad.append("%s -> %r, wanted %r" % (label, got, want))
        print("  %-4s %s" % ("OK" if got == want else "FAIL", label))
    total = (len(DISPLAY_CASES) + len(PARTY_JOIN_CASES)
             + len(SUPERVISOR_ADDRESS_CASES) + len(own) + 2
             + len(CARRY_BOARD_CASES))
    if bad:
        sys.exit("build-ia-county-officers --selftest: FAIL — %d case(s): %s"
                 % (len(bad), "; ".join(bad)))
    print("build-ia-county-officers --selftest: OK — %d case(s)" % total)


def main():
    if "--selftest" in sys.argv[1:]:
        return selftest()
    check_only = "--check" in sys.argv[1:]

    counties = load(COUNTIES, "state-counties.json")
    geoid_by_name = {f["properties"]["BASENAME"]: f["properties"]["GEOID"]
                     for f in counties["features"]}
    if len(geoid_by_name) != EXPECT_COUNTIES:
        raise RuntimeError("state-counties.json carries %d counties, expected %d"
                           % (len(geoid_by_name), EXPECT_COUNTIES))

    isac = load(ISAC_CACHE, "ISAC officer cache")
    sources = load(SOURCES_CACHE, "per-office directory cache")
    # Optional: the e-mail cache is a later addition and a build without it is
    # the build as it was before, not a broken one.
    try:
        officer_emails = load(EMAILS_CACHE, "officer e-mail cache")
    except RuntimeError:
        officer_emails = {}
        print("  no officer e-mail cache -- treasurer/sheriff addresses will be "
              "absent (run ia_county_officer_email_scraper.py)", file=sys.stderr)
    # ---- THE SHIPPED FILE IS AN INPUT AS WELL AS THE OUTPUT, and it has to be.
    # The e-mail scraper is INCREMENTAL against this very file: it skips any
    # county that already carries an address, so its cache holds only the
    # addresses found THIS run. Measured 2026-09-11 on the failing CI run --
    # it probed 35 treasurer counties (99 records minus the 64 already
    # carrying one) and 11 sheriff (98 minus 87), and accepted 3 and 0. The
    # builder used to rebuild from the caches alone, so the 61 treasurer
    # addresses that exist only here were dropped every week: 97 recorder +
    # 97 attorney + 83 sheriff + 3 treasurer = 280 against a floor of 320,
    # which is exactly what CI reported on 2026-09-04 and 2026-09-11. The
    # treasurer has NO statewide directory at all, so for that office this
    # file is the only accumulator there is.
    #
    # A missing prior is not an error: a first build, or a checkout without
    # the data file, simply carries nothing forward.
    try:
        prior = load(OUT, "previously shipped roster")
    except RuntimeError:
        prior = {}
        print("  no previously shipped roster -- nothing to carry forward",
              file=sys.stderr)
    board_dir = load(BOARD_DIRECTORY, "county board directory")
    try:
        with open(BOARD_PAGES_CACHE, encoding="utf-8") as f:
            board_pages = json.load(f)
    except OSError:
        board_pages = {}
        print("  no county board-page cache -- the counties whose directories "
              "disagree stay withheld (run "
              "ia/scripts/ia_county_board_page_scraper.py)", file=sys.stderr)
    # ia-county-board-directory.json is keyed by 3-digit county FIPS.
    seats_by_geoid = {"19" + k.zfill(3): v.get("seats")
                      for k, v in board_dir.items()}

    unmatched = sorted(set(isac) - set(geoid_by_name))
    if unmatched:
        raise RuntimeError("ISAC cache names %d county/counties not in "
                           "state-counties.json: %s" % (len(unmatched), unmatched))
    if len(isac) != EXPECT_COUNTIES:
        raise RuntimeError("ISAC cache carries %d counties, expected %d"
                           % (len(isac), EXPECT_COUNTIES))

    directory = {}
    filled = {k: 0 for k, _ in OFFICES}
    boards = withheld = divergences = mislabels = resolved = switchboards = 0
    from_page = 0
    own_contacts = 0
    scraped_emails = unwitnessed = carried_emails = dropped_emails = 0
    page_emails = 0
    pins_used = set()
    elects_used = set()
    today = datetime.date.today().isoformat()
    withheld_detail = []
    carried_boards = 0
    # Every name this build strips a leading honorific from, printed so the
    # edit is reviewable rather than silent -- it changes a NAME, and a name
    # here is also the key ia-county-board-chairs.json joins on.
    honorifics = []
    party_joins = []

    for county, geoid in sorted(geoid_by_name.items()):
        rows = isac.get(county, {}).get("rows", [])
        entry = {"county": county}

        for key, office_label in OFFICES:
            best = None
            enrich = sources.get(key, {}).get(county) if key in ENRICHED else None
            isac_rows = [r for r in rows if r["office"] == office_label]
            isac_row = isac_rows[0] if len(isac_rows) == 1 else None

            if enrich and enrich.get("name"):
                agree = not isac_row or same_person(isac_row["name"], enrich["name"])
                mislabel = (not agree and isac_row
                            and named_in(isac_row["name"],
                                         enrich.get("blockText", "")
                                         + " " + enrich.get("assistantText", ""),
                                         enrich["name"]))
                if agree or mislabel:
                    best = {"name": enrich["name"]}
                    if key in ALL_CAPS_SOURCES:
                        best["name"] = title_name(best["name"])
                    if enrich.get("phone"):
                        best["phone"] = enrich["phone"]
                    if enrich.get("email"):
                        best["email"] = enrich["email"]
                    if mislabel:
                        mislabels += 1
                        print("  %-13s %-15s ISAC names %r, who the %s directory "
                              "lists as an APPOINTED deputy/assistant -- the "
                              "directory's elected officer ships"
                              % (county, key, isac_row["name"], key), file=sys.stderr)
                elif (county, key) in DIVERGENCE_RESOLVED:
                    winner, witness = DIVERGENCE_RESOLVED[(county, key)]
                    pins_used.add((county, key))
                    resolved += 1
                    print("  %-13s %-15s ISAC %r vs directory %r -- %s wins per %s"
                          % (county, key, isac_row["name"], enrich["name"],
                             winner, witness), file=sys.stderr)
                    if winner == "isac":
                        # The directory's e-mail belongs to the person it names,
                        # who is not the person taking the office -- so the name
                        # comes over WITHOUT it, never paired with a stranger's.
                        best = {"name": isac_row["name"]}
                    else:
                        best = {"name": title_name(enrich["name"])
                                if key in ALL_CAPS_SOURCES else enrich["name"]}
                        if enrich.get("phone"):
                            best["phone"] = enrich["phone"]
                        if enrich.get("email"):
                            best["email"] = enrich["email"]
                else:
                    # Two publishers, two different people, no third witness.
                    # Ship neither: a card that says the sources disagree is
                    # honest; a card that picks one is a guess.
                    entry[key + "Withheld"] = (
                        "the county directory names %s and the %s's own statewide "
                        "directory names %s" % (isac_row["name"], office_label.lower(),
                                                enrich["name"]))
                    divergences += 1
                    print("  WITHHELD  %-13s %-15s ISAC %r vs directory %r"
                          % (county, key, isac_row["name"], enrich["name"]),
                          file=sys.stderr)
                    continue
            elif isac_row and isac_row["name"]:
                best = {"name": isac_row["name"]}

            if best is None:
                continue
            # The joined row -- the one whose NAME is this officer's, not the
            # only row under the label. A county publishing one row is the same
            # join with one candidate; one publishing several is where the
            # fields below used to vanish or, worse, come off another person.
            prow, why = party_row_for(isac_rows, best.get("name"))
            if len(isac_rows) > 1:
                # One line per county-office where the join had to choose. The
                # single-row counties are not printed: ~400 lines of "matched"
                # would bury the ten that mean something.
                party_joins.append("  party join  %-13s %-15s %d rows -- %s"
                                   % (county, key, len(isac_rows), why))
            # PHONE RIDES THE SAME JOIN, for the same reason party does: a
            # contact detail must belong to the person it is printed under.
            # This is a FALLBACK -- it fires only where the office's own
            # directory published no number -- and the old read took it off
            # `isac_row`, the row under the LABEL rather than the row naming
            # this officer.
            #
            # Measured 2026-09-12: no county's phone changes. 101 records reach
            # this line (all 99 treasurers, plus the Muscatine and Sac
            # sheriffs); ISAC published exactly ONE row under the label in every
            # one, and in every one that row's name joins to the shipped name,
            # so old and new read the same row. The records whose shipped name
            # is NOT the ISAC row's -- the four mislabels, Crawford and Sioux
            # sheriff and both Page offices -- each carry a phone from their own
            # directory and so never reach this line. That is where the old read
            # would have put a deputy's desk line under the elected officer's
            # name, and it is why the line changes although today's file does
            # not. Sac shows the join is not only defensive: its pinned
            # divergence ships ISAC's name without the directory's contact
            # block, the fallback fires, and ISAC's number is the right one --
            # which is the row the join returns.
            if "phone" not in best and prow:
                ph = clean_phone(prow.get("phone"))
                if ph:
                    best["phone"] = ph
            if prow and prow.get("party"):
                party = expand_party(prow["party"], county, key)
                if party:
                    best["party"] = party

            # ---- an address the county itself publishes, for the two offices
            # no statewide directory carries one for. TWO WAYS IN AND NO THIRD:
            # an OFFICE mailbox is the office's whoever holds it, and a personal
            # one must carry the name THIS BUILD SHIPS.
            if "email" not in best:
                hit = (officer_emails.get(key) or {}).get(county) or {}
                addr, why = hit.get("email"), hit.get("why")
                if addr and why == "office":
                    best["email"] = addr
                    scraped_emails += 1
                elif addr and email_witnesses(best["name"], addr):
                    best["email"] = addr
                    scraped_emails += 1
                elif addr:
                    unwitnessed += 1
                    print("  %-13s %-15s %s was witnessed against a name this "
                          "build does not ship (%r) -- dropped"
                          % (county, key, addr, best["name"]), file=sys.stderr)

            # ---- and an address this file already carries, WHEN THE SAME
            # PERSON STILL HOLDS THE OFFICE. That condition is the whole of the
            # safety here, and it covers both kinds of address the probe above
            # accepts: a personal one is still that person's, and an office
            # mailbox is still the office's. When the officeholder changes the
            # address is dropped rather than re-pointed at a stranger -- and
            # dropping it is also what makes the next run re-probe that county,
            # since the scraper's skip list is this file.
            #
            # WHAT THIS DOES NOT DO is re-verify an address while its holder
            # stays put. The name is re-read from ISAC every week; the address
            # is not. A domain that dies is still caught, by scripts/
            # undeliverable.py, which globs every instance's data/app -- but a
            # mailbox that stops working inside a live domain would not be.
            # Rotating re-verification is the fix for that and is deliberately
            # not built here.
            if "email" not in best:
                was = (prior.get(geoid) or {}).get(key) or {}
                if was.get("email") and was.get("name"):
                    if same_person(was["name"], best["name"]):
                        best["email"] = was["email"]
                        carried_emails += 1
                    else:
                        dropped_emails += 1
                        print("  %-13s %-15s %s dropped -- this file had it under "
                              "%r and the office is now %r"
                              % (county, key, was["email"], was["name"],
                                 best["name"]), file=sys.stderr)
            shown = display_name(best["name"])
            if shown != best["name"]:
                honorifics.append("%s %s: %r -> %r"
                                  % (county, key, best["name"], shown))
                best["name"] = shown
            entry[key] = best
            filled[key] += 1

        # ---- supervisors: two independent gates, both must pass
        sups, used = seat_serving_members(
            county, [r for r in rows if r["office"] == SUPERVISOR_OFFICE], today)
        elects_used |= used
        seats = seats_by_geoid.get(geoid)
        reason = None
        if len(sups) not in LEGAL_BOARD_SIZES:
            reason = ("the county directory lists %d, and Iowa Code 331.201 allows "
                      "only 3 or 5" % len(sups))
        elif seats is not None and len(sups) != seats:
            reason = ("the county directory lists %d, and the supervisor-district "
                      "geometry seats %d" % (len(sups), seats))
        # ---- the third witness: the county's OWN board page
        # Two outside publishers disagreeing is not resolved by preference, and
        # that is what the gates above enforce. But the county is the publisher
        # OF ITS OWN BOARD, so where it names a legal board that agrees with
        # the districts this app draws, nothing is being preferred -- the body
        # itself has answered. For the NAMES it is consulted ONLY where the
        # gates have already failed, so the board of a county the two
        # directories agree about is the directory's (since 2026-11-14 such a
        # county still takes each supervisor's own line and address from this
        # page: supervisor_own_contact). To name a board the page must clear
        # BOTH gates on its own: a legal size, and
        # the seat count the shipped geometry draws. A page that cannot is
        # reported and the board stays withheld.
        if reason and geoid[2:] in board_pages:
            page = board_pages[geoid[2:]]
            page_members = page.get("members") or []
            if page.get("verdict") != "ok":
                print("  PAGE      %-13s %s" % (county, page.get("verdict")),
                      file=sys.stderr)
            elif len(page_members) not in LEGAL_BOARD_SIZES:
                print("  PAGE      %-13s names %d, which Iowa Code 331.201 "
                      "does not allow" % (county, len(page_members)),
                      file=sys.stderr)
            elif seats is not None and len(page_members) != seats:
                print("  PAGE      %-13s names %d and the geometry draws %d -- "
                      "the MAP is what is stale here, which is a different "
                      "repair" % (county, len(page_members), seats),
                      file=sys.stderr)
            else:
                members = []
                shown_rows = [{"name": display_name(r["name"]),
                               "email": r.get("email")} for r in page_members]
                for i, r in enumerate(page_members):
                    shown = display_name(r["name"])
                    if shown != r["name"]:
                        honorifics.append("%s supervisor: %r -> %r"
                                          % (county, r["name"], shown))
                    # These pages also publish a district label and a term,
                    # and the cache keeps both as the page's own witness, but
                    # no other county's supervisors carry them and nothing on
                    # the card renders them, so neither ships. The E-MAIL DOES
                    # SHIP, since 2026-10-17: it is contact the county itself
                    # prints beside this supervisor, the card renders it, and
                    # Adam ruled that day that a personal address a government
                    # page prints beside an official ships (Tama's page gives
                    # one supervisor a gmail address). supervisor_address()
                    # keeps the three refusals that say an address in this
                    # block is not this supervisor's.
                    m = {"name": shown}
                    ph = clean_phone(r.get("phone"))
                    if ph:
                        m["phone"] = ph
                    addr, why = supervisor_address(county, shown_rows, i)
                    if addr:
                        m["email"] = addr
                        page_emails += 1
                    elif why:
                        print("  PAGE      %-13s %s's address is not shipped: %s"
                              % (county, shown, why), file=sys.stderr)
                    members.append(m)
                members.sort(key=lambda m: surname(m["name"]))
                entry["supervisors"] = members
                entry["supervisorSource"] = page["url"]
                # THE PLAN AND THE SEAT COUNT ARE SET HERE TOO, from the same
                # county board directory the ISAC path reads. Leaving them off
                # was a silent half-answer: a board resolved on this path
                # shipped its five supervisors and no election method, so
                # `scripts/build_county_pages.py` refused to write those four
                # counties' pages at all rather than print a method nobody
                # measured -- correct of that gate, and a defect here. The
                # branch above has ALREADY proved len(page_members) == seats,
                # so the seat count is not a new claim; it is the number this
                # block just checked against.
                plan = (board_dir.get(geoid[2:].lstrip("0").zfill(3), {})
                        or {}).get("plan")
                if plan:
                    entry["supervisorPlan"] = plan
                if seats is not None:
                    entry["supervisorSeats"] = seats
                from_page += 1
                print("  PAGE      %-13s %d supervisor(s) from the county's own "
                      "page (%s)" % (county, len(members), reason),
                      file=sys.stderr)
                reason = None

        if reason and len(sups) not in LEGAL_BOARD_SIZES:
            was = prior.get(geoid) or {}
            kept, why = carry_board(
                was, today, None if was.get("supervisorsLastRead")
                else last_read_date(geoid, was.get("supervisors")))
            if kept:
                entry.update(kept)
                carried_boards += 1
                print("  CARRIED   %-13s %d supervisor(s) last read %s (%s)"
                      % (county, len(kept["supervisors"]),
                         kept["supervisorsLastRead"], reason), file=sys.stderr)
                reason = None
            else:
                print("  NOT CARRIED %-11s %s" % (county, why), file=sys.stderr)
        if reason:
            entry["supervisorsWithheld"] = reason
            withheld += 1
            withheld_detail.append("%s (%s)" % (county, reason))
        elif entry.get("supervisors"):
            boards += 1
        else:
            members = []
            for r in sups:
                shown = display_name(r["name"])
                if shown != r["name"]:
                    honorifics.append("%s supervisor: %r -> %r"
                                      % (county, r["name"], shown))
                m = {"name": shown}
                ph = clean_phone(r.get("phone"))
                if ph:
                    m["phone"] = ph
                if r.get("party"):
                    party = expand_party(r["party"], county, "supervisor")
                    if party:
                        m["party"] = party
                members.append(m)
            members.sort(key=lambda m: surname(m["name"]))
            # AN IDENTICAL PHONE ON EVERY MEMBER ROW IS A SWITCHBOARD, NOT
            # CONTACT (docs/EXPANSION_GUIDE.md Part 5). Repeating one number
            # under five names implies five direct lines that do not exist.
            # The guide states the test mechanically -- collect the distinct
            # numbers, and if exactly one covers the whole board, it belongs to
            # the board -- so it is applied that way here rather than by a
            # per-county pin. Measured 2026-08-28: every one of the 92 boards
            # ISAC publishes is a single switchboard, but a county that ever
            # publishes real per-member lines keeps them on the members.
            phones = {m["phone"] for m in members if m.get("phone")}
            if len(phones) == 1 and len(members) > 1:
                entry["boardPhone"] = phones.pop()
                switchboards += 1
                for m in members:
                    m.pop("phone", None)
            # each supervisor's OWN line and address, from the county's own
            # board page where it was read this run, else carried for the
            # same person -- see supervisor_own_contact()
            how, n_own = supervisor_own_contact(
                county, members, board_pages.get(geoid[2:]),
                (prior.get(geoid) or {}).get("supervisors"),
                entry.get("boardPhone"))
            if how:
                own_contacts += n_own
                print("  OWN       %-13s %d supervisor contact(s) %s"
                      % (county, n_own,
                         "from the county's own board page" if how == "page"
                         else "carried: its board page was not read this run"),
                      file=sys.stderr)
            entry["supervisors"] = members
            if seats is not None:
                entry["supervisorSeats"] = seats
            plan = (board_dir.get(geoid[2:].lstrip("0").zfill(3), {}) or {}).get("plan")
            if plan:
                entry["supervisorPlan"] = plan
            boards += 1

        directory[geoid] = entry

    # ---------------------------------------------------------------- gates
    for key, floor in MIN_PER_OFFICE.items():
        if filled[key] < floor:
            raise RuntimeError("only %d counties carry a %s (floor %d) -- a source "
                               "reshaped" % (filled[key], key, floor))
    if boards < MIN_BOARDS:
        raise RuntimeError("only %d counties ship a board of supervisors (floor %d) "
                           "-- the ISAC table or the seat geometry moved"
                           % (boards, MIN_BOARDS))
    if divergences > MAX_DIVERGENCES:
        raise RuntimeError("%d offices withheld for an unresolved ISAC-vs-directory "
                           "divergence (ceiling %d) -- that is a source pointing at "
                           "a different vintage, not counties turning over"
                           % (divergences, MAX_DIVERGENCES))

    # A pin must not calcify: once the two publishers agree again it is dead
    # weight asserting a disagreement that no longer exists.
    stale_pins = sorted(set(DIVERGENCE_RESOLVED) - pins_used)
    if stale_pins:
        raise RuntimeError(
            "DIVERGENCE_RESOLVED pins %s, but those sources no longer disagree -- "
            "drop the pin" % (stale_pins,))

    stale_elects = sorted(set(SUPERVISOR_ELECT) - elects_used)
    if stale_elects:
        raise RuntimeError(
            "SUPERVISOR_ELECT names %s, but ISAC no longer lists them -- drop the "
            "entry" % (stale_elects,))

    emails = sum(1 for v in directory.values() for k, _ in OFFICES
                 if isinstance(v.get(k), dict) and v[k].get("email"))
    phones = sum(1 for v in directory.values() for k, _ in OFFICES
                 if isinstance(v.get(k), dict) and v[k].get("phone"))
    phones += sum(1 for v in directory.values() for m in v.get("supervisors", [])
                  if m.get("phone"))
    if emails < MIN_EMAILS:
        raise RuntimeError("only %d officer e-mails (floor %d) -- an enrichment "
                           "source stopped publishing them" % (emails, MIN_EMAILS))
    if phones < MIN_PHONES:
        raise RuntimeError("only %d officer phone numbers (floor %d)"
                           % (phones, MIN_PHONES))

    # Structural refusal: no address field can exist on any record, whatever a
    # source starts publishing. The scrapers never emit one; this proves it.
    for geoid, v in directory.items():
        for key, _ in OFFICES:
            rec = v.get(key)
            if isinstance(rec, dict) and set(rec) - {"name", "phone", "email", "party"}:
                raise RuntimeError("%s %s carries unexpected field(s) %s -- only "
                                   "name/phone/email/party may ship"
                                   % (geoid, key, sorted(set(rec) - {"name", "phone", "email", "party"})))
        for m in v.get("supervisors", []):
            if set(m) - {"name", "phone", "email", "party"}:
                raise RuntimeError("%s supervisor carries unexpected field(s) %s"
                                   % (geoid, sorted(set(m) - {"name", "phone", "email", "party"})))

    for line in party_joins:
        print(line, file=sys.stderr)
    print("  offices where ISAC published more than one row under the label: %d"
          % len(party_joins), file=sys.stderr)
    for line in sorted(honorifics):
        print("  honorific stripped: %s" % line, file=sys.stderr)
    print("  leading honorifics stripped for display: %d name(s)" % len(honorifics),
          file=sys.stderr)
    print("  switchboard phones hoisted off member rows: %d board(s)" % switchboards,
          file=sys.stderr)
    print("  e-mails added from the counties' own sites / the treasurers' state "
          "site: %d (+%d dropped as witnessed against a name not shipped)"
          % (scraped_emails, unwitnessed), file=sys.stderr)
    print("  e-mails carried forward from the shipped file, same officeholder: "
          "%d (+%d dropped, the office changed hands)"
          % (carried_emails, dropped_emails), file=sys.stderr)
    print("  supervisor e-mails from the counties' own board pages: %d"
          % page_emails, file=sys.stderr)
    print("ia-county-officers: %d counties | %s | boards %d, withheld %d | "
          "%d e-mails, %d phones | %d office(s) withheld for divergence, "
          "%d ISAC mislabel(s) corrected, %d pinned divergence(s)"
          % (len(directory), ", ".join("%s %d" % (k, filled[k]) for k, _ in OFFICES),
             boards, withheld, emails, phones, divergences, mislabels, resolved),
          file=sys.stderr)
    if from_page:
        print("  %d board(s) came from the county's own page, where the two "
              "outside directories disagreed" % from_page, file=sys.stderr)
    if own_contacts:
        print("  %d supervisor contact(s) of their own on boards the directory "
              "named (the OWN lines above say from where)" % own_contacts,
              file=sys.stderr)
    for line in withheld_detail:
        print("  supervisors withheld: %s" % line, file=sys.stderr)
    if carried_boards:
        print("  %d board(s) carried from the last shipped file (CARRIED lines "
              "above)" % carried_boards, file=sys.stderr)

    # An address on a domain that cannot receive mail is a contact a reader
    # gets no bounce from; the withhold list drops it and keeps the name,
    # office, party and phone beside it. Every drop and every stale entry
    # prints.
    for geoid, rec in directory.items():
        if not isinstance(rec, dict):
            continue
        for office, value in rec.items():
            if isinstance(value, dict) and value.get("email"):
                kept, _why = undeliverable.withhold(
                    value["email"], "%s %s" % (rec.get("county") or geoid, office))
                if kept is None:
                    del value["email"]
        for m in rec.get("supervisors") or []:
            if m.get("email"):
                kept, _why = undeliverable.withhold(
                    m["email"], "%s supervisor %s" % (rec.get("county") or geoid,
                                                     m.get("name")))
                if kept is None:
                    del m["email"]

    payload = json.dumps(directory, indent=1, sort_keys=True) + "\n"
    if check_only:
        try:
            with open(OUT) as f:
                shipped = f.read()
        except OSError as e:
            raise RuntimeError("data/app/ia-county-officers.json is missing (%s) -- "
                               "run this script without --check" % e)
        if shipped != payload:
            raise RuntimeError("data/app/ia-county-officers.json has drifted from "
                               "the caches. Re-run: python3 "
                               "ia/scripts/build_ia_county_officers.py")
        print("check: shipped roster matches the caches", file=sys.stderr)
        return

    with open(OUT, "w") as f:
        f.write(payload)
    print("wrote data/app/ia-county-officers.json", file=sys.stderr)


if __name__ == "__main__":
    main()
