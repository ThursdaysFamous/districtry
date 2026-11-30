#!/usr/bin/env python3
"""
Build mt/data/app/mt-conservation-boards.json: the supervisors of each of
Montana's 58 conservation districts, read from the Department of Natural
Resources and Conservation's Conservation District Directory, for the
Conservation District card.

    python3 mt/scripts/build_mt_conservation_boards.py                 # fetch, parse, write
    python3 mt/scripts/build_mt_conservation_boards.py --source FILE   # parse a saved copy of the PDF
    python3 mt/scripts/build_mt_conservation_boards.py --check         # offline
    python3 mt/scripts/build_mt_conservation_boards.py --watch         # has any name changed?

THE SOURCE. The department's Conservation District Directory (SOURCE), one
79-page PDF on dnrc.mt.gov, created 27 February 2026 by its metadata, with
"2026" on its cover. Pages 4 to 61 give one page to each district: its office,
"BOARD OF SUPERVISORS", then "ADVISORY TO THE DISTRICT" (associate
supervisors and partner agencies) and the district's staff. Each district
wrote its own page, so the lines differ in form: most read "Name, Office ·
With CD since 1998 ......... telephone or e-mail", some leave out the year,
the dot or the office, and Stillwater's page sets a column of committee names
to the left of its board.

WHAT IS CARRIED. From the board section only: each supervisor's name as
printed; the board office where the line names one (Chair, Vice Chair,
Co-Chair, Secretary, Treasurer, Secretary-Treasurer, matched as words, so
"Treasure" on Teton's page is not read as an office); and whether the line
calls the member an urban supervisor or urban representative, the two seats
the cities and towns appoint. NEVER a telephone number or an e-mail address,
which most lines end with, and nothing else the line says (the year the
member joined, the committee or interest some districts name). A line that
names an associate supervisor, an associate member or a supervisor emeritus
is left out: the board appoints associate supervisors to advise it (MCA
76-15-311(6)), and the directory files them under "ADVISORY TO THE DISTRICT".
"OPEN" where a name belongs is carried as a vacant seat.

WHAT THE DIRECTORY GETS WRONG, measured on the copy read 2026-11-30, and how
it is carried:
  * Two pages list one person twice: Big Horn (Phillip Miller, once as Vice
    Chair) and Broadwater (Dallas Diehl, once as Chair "since 2025" and once
    "since 2018"). Each is carried once, with the office (DUPLICATES; the
    build fails on any other repeat).
  * Garfield County's page lists eight supervisors, two of them urban, where
    the act seats at most seven. All eight are carried as printed
    (SIZE_EXCEPTIONS), and Glacier County's lists three, carried as printed.
The card says the names are the directory's and gives its date.

THE BOARD, from the act (MCA 76-15-311, 76-15-305 and 76-15-312, read
2026-11-30 from the Legislature's copy of the 2025 code): five supervisors
elected at the general election for four-year terms; two more appointed by
the governing bodies of the incorporated cities and towns that lie wholly
inside the district, where there are any; or seven elected supervisors in a
district reorganized under 76-15-301(2). The other supervisors fill a
vacancy in an elected seat until the next election.

MATCHING THE MAP. Each board is keyed by its district's key on the
department's map (mt/data/app/mt-conservation-districts.json, built by
mt/scripts/build_mt_conservation_districts.py), matched by name with
"County", "&" and "and" set aside; the map builder carries the two renamed
districts (High Plains, Deer Lodge Valley) under the directory's names. The
build fails unless every district on the map has exactly one board and every
board a district.

TERMS. The PDF and the page that links it state no licence; the directory is
the department's own publication of who holds each district's elective
offices, and the card cites it.

PUBLISHING GAPS, recorded as evidence for the state-publishing ask: the state
publishes its 58 boards only inside a PDF directory that each district writes
in its own form, with no terms, no record of which seats are elected and
which appointed beyond the word "urban" on some lines, two people listed
twice and one board larger than the act allows; and the map's names are
older than the directory's.
"""
import argparse
import datetime
import hashlib
import json
import os
import re
import subprocess
import sys
import unicodedata
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
INSTANCE = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(os.path.dirname(INSTANCE), "scripts"))

from scraper_common import require_robots_once  # noqa: E402

LABEL = "build_mt_conservation_boards"
SOURCE = ("https://dnrc.mt.gov/_docs/conservation/CDBureau/cd-resource-documents/"
          "DNRC_Directory.pdf")
USER_AGENT = "districtry/1.0 (+https://districtry.com/mt/)"
MAP_FILE = os.path.join(INSTANCE, "data", "app", "mt-conservation-districts.json")
OUT = os.path.join(INSTANCE, "data", "app", "mt-conservation-boards.json")
RECORD = os.path.join(INSTANCE, "data", "source", "mt-conservation-boards.source.json")
INDEX = os.path.join(INSTANCE, "index.html")

EXPECT_DISTRICTS = 58
MIN_MEMBERS, MAX_MEMBERS = 5, 7
# district key -> the number of seats its page lists, where that is outside
# MIN..MAX (measured 2026-11-30; see the docstring)
SIZE_EXCEPTIONS = {
    "glacier-county-conservation-district": 3,
    "garfield-county-conservation-district": 8,
}
# district key -> the name its page lists twice (measured 2026-11-30)
DUPLICATES = {
    "big-horn-conservation-district": "Phillip Miller",
    "broadwater-conservation-district": "Dallas Diehl",
}
# the sentences the card must carry, looked for in the module that loads OUT
CARD_CLAIMS = (
    "Conservation District Directory",
    "supervisors elected at the general election for four-year terms",
)

HEAD = re.compile(r"^\s*\.?([A-Z][A-Z .'&-]*?) CONSERVATION DISTRICT\s*$")
END = re.compile(r"ADVISORY TO THE DISTRICT|DISTRICT EMPLOYEE|DISTRICT STAFF")
# the first page after the districts' (page 62, the agencies and associations)
LAST_PAGE = re.compile(r"^\s*GOVERNOR.S OFFICE\s*$")
LEADER = re.compile(r"(\.{3,}|\t|�).*$")
SINCE = re.compile(r"[·,]?\s*with CD since\s*\d{3,4}", re.I)
SUFFIXES = ("Jr", "Jr.", "Sr", "Sr.", "II", "III")
NAME = re.compile(r"^[A-Z][A-Za-z.'’-]*(?: [A-Z][A-Za-z.'’-]*)+$")
OFFICES = (
    (re.compile(r"\b(?:Secretary ?[/-] ?Treasurer|Treasurer ?/ ?Secretary)\b"), "Secretary-Treasurer"),
    (re.compile(r"\bVice[- ]?Chair(?:man)?\b"), "Vice Chair"),
    (re.compile(r"\bCo-Chair\b"), "Co-Chair"),
    (re.compile(r"(?<![-\w])Chair(?:man)?\b"), "Chair"),
    (re.compile(r"\bSecretary\b"), "Secretary"),
    (re.compile(r"\bTreasurer\b"), "Treasurer"),
)
URBAN = re.compile(r"\bUrban (?:Supervisor|Representative)\b", re.I)
NOT_A_MEMBER = re.compile(r"\bAssociate\b|\bEmeritus\b", re.I)
CONTACT = re.compile(r"@|\(?\b\d{3}\)?[ .-]\d{3}[.-]\d{4}\b")
# What member() returns for a line it reads as an associate or emeritus
ADVISER = "adviser"
# Board-section lines that are not seats: the ends of words in the column of
# committee names Stillwater's and Sheridan's pages set beside their boards
# (measured 2026-11-30). Any other line the parser cannot read stops the build.
NOT_SEATS = {"Personnel", "sonnel", "Prairie"}


def fail(msg):
    raise SystemExit("%s: FATAL: %s" % (LABEL, msg))


def match_key(name):
    t = name.lower().replace("&", " and ")
    t = re.sub(r"\bconservation district\b|\bcounty\b|\band\b", " ", t)
    return " ".join(re.findall(r"[a-z0-9]+", t))


def pdf_text(body):
    if body[:5] != b"%PDF-":
        fail("expected a PDF and got something else")
    done = subprocess.run(["pdftotext", "-layout", "-", "-"], input=body,
                          capture_output=True, check=True, timeout=180)
    return unicodedata.normalize("NFKC", done.stdout.decode("utf-8", "replace").replace("\f", "\n"))


def pdf_created(body):
    done = subprocess.run(["pdfinfo", "-isodates", "-"], input=body, capture_output=True,
                          check=True, timeout=60)
    m = re.search(r"^CreationDate:\s+(\d{4}-\d{2}-\d{2})", done.stdout.decode("utf-8", "replace"), re.M)
    return m.group(1) if m else None


def board_sections(text):
    """[(heading, [board line, ...])] in page order."""
    out, cur, inboard = [], None, False
    for line in text.split("\n"):
        if LAST_PAGE.match(line):
            break
        m = HEAD.match(line)
        if m:
            cur = (m.group(1).strip(), [])
            out.append(cur)
            inboard = False
            continue
        if cur is None:
            continue
        if "BOARD OF SUPERVISORS" in line:
            inboard = True
            line = line.split("BOARD OF SUPERVISORS", 1)[1]
        if inboard and END.search(line):
            inboard = False
            continue
        if inboard and line.strip():
            cur[1].append(line)
    if not any(LAST_PAGE.match(line) for line in text.split("\n")):
        fail("the directory has no GOVERNOR'S OFFICE page; the parser cannot tell where "
             "the districts' pages end")
    return out


def member(raw):
    """A board line -> a member dict, or None for a line that is not one."""
    t = raw.strip()
    # Stillwater sets a column of committee names to the left of its board
    m = re.match(r"^(\S.{0,30}?)\s{4,}(\S.*)$", t)
    if m and "·" not in m.group(1) and "with CD" not in m.group(1).lower():
        t = m.group(2)
    t = LEADER.sub("", t)
    t = SINCE.sub("", t)
    t = re.sub(r"\s+\.\s*$", "", t)
    t = t.replace("·", ",").replace("|", ",").strip(" ,")
    parts = [p.strip() for p in t.split(",") if p.strip()]
    if not parts:
        return None
    name, rest = parts[0], parts[1:]
    if "/" in name:
        name, extra = [s.strip() for s in name.split("/", 1)]
        rest.insert(0, extra)
    while rest and rest[0] in SUFFIXES:
        name += " " + rest.pop(0)
    roles = " ".join(rest)
    if NOT_A_MEMBER.search(roles):
        return ADVISER
    urban = bool(URBAN.search(roles))
    if name == "OPEN":
        out = {"vacant": True}
    elif NAME.match(name):
        out = {"name": name}
    else:
        return None
    offices, left = [], roles
    for pat, office in OFFICES:
        if pat.search(left):
            offices.append(office)
            left = pat.sub(" ", left)
    if offices:
        out["role"] = ", ".join(sorted(offices, key=[o for _, o in OFFICES].index))
    if urban:
        out["urban"] = True
    return out


def parse(text, map_keys):
    by_match = {}
    for key, label in map_keys.items():
        mk = match_key(label)
        if mk in by_match:
            fail("two districts on the map match as %r" % mk)
        by_match[mk] = key
    boards = {}
    for heading, lines in board_sections(text):
        key = by_match.get(match_key(heading))
        if key is None:
            fail("the directory's %r matches no district on the map" % heading)
        if key in boards:
            fail("the directory gives %r twice" % heading)
        members, seen = [], {}
        for line in lines:
            mem = member(line)
            if mem == ADVISER:
                continue
            if mem is None:
                if line.strip() not in NOT_SEATS:
                    fail("%s: a board line the parser cannot read: %r" % (key, line.strip()))
                continue
            nm = mem.get("name")
            if nm and nm in seen:
                if DUPLICATES.get(key) != nm:
                    fail("%s lists %s twice, and the builder declares no such repeat" % (key, nm))
                prior = seen[nm]
                if "role" not in prior and "role" in mem:
                    prior["role"] = mem["role"]
                if mem.get("urban"):
                    prior["urban"] = True
                continue
            if nm:
                seen[nm] = mem
            members.append(mem)
        boards[key] = {"name": heading.title().replace("Mccone", "McCone") + " Conservation District",
                       "members": members}
    return boards


def check(boards, map_keys):
    problems = []
    if len(boards) != EXPECT_DISTRICTS:
        problems.append("%d boards, expected %d" % (len(boards), EXPECT_DISTRICTS))
    for key in sorted(set(map_keys) - set(boards)):
        problems.append("the map's %s has no board in the directory" % key)
    for key in sorted(set(boards) - set(map_keys)):
        problems.append("board %s matches no district on the map" % key)
    for key, b in sorted(boards.items()):
        n = len(b["members"])
        want = SIZE_EXCEPTIONS.get(key)
        if want is not None and n != want:
            problems.append("%s lists %d seats; the builder declares %d" % (key, n, want))
        if want is None and not MIN_MEMBERS <= n <= MAX_MEMBERS:
            problems.append("%s lists %d seats, outside %d to %d" % (key, n, MIN_MEMBERS, MAX_MEMBERS))
        extra = set(b) - {"name", "members", "sourceUrl", "dated", "read"}
        if extra:
            problems.append("%s carries fields the builder does not declare: %s" % (key, sorted(extra)))
        for m in b["members"]:
            extra = set(m) - {"name", "role", "urban", "vacant"}
            if extra or ("name" in m) == bool(m.get("vacant")):
                problems.append("%s: a malformed seat %r" % (key, m))
            for v in m.values():
                if isinstance(v, str) and CONTACT.search(v):
                    problems.append("%s: a seat carries a contact detail %r" % (key, m))
    for key in set(DUPLICATES) | set(SIZE_EXCEPTIONS):
        if key not in map_keys:
            problems.append("a declaration names %s, which is not on the map" % key)
    return problems


def check_card():
    with open(INDEX, encoding="utf-8") as fh:
        page = fh.read()
    ref = '"data/app/mt-conservation-boards.json"'
    if page.count(ref) != 1:
        return ["mt/index.html names %s %d times; the card's loader names it once" % (ref, page.count(ref))]
    at = page.index(ref)
    module = page[page.rfind("/* ----------", 0, at):page.find("/* ----------", at)]
    module = re.sub(r'"\s*\+\s*"', "", module)
    return ["the Conservation District card does not say %r" % c for c in CARD_CLAIMS if c not in module]


def load_map():
    with open(MAP_FILE, encoding="utf-8") as fh:
        feats = json.load(fh)["features"]
    return {f["properties"]["key"]: f["properties"]["label"] for f in feats}


def fetch():
    require_robots_once(SOURCE, USER_AGENT, label=LABEL)
    req = urllib.request.Request(SOURCE, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=120) as resp:
        return resp.read()


def dumps(doc):
    return json.dumps(doc, ensure_ascii=False, indent=1, sort_keys=True) + "\n"


def build(source=None):
    stale = check_card()
    if stale:
        fail("; ".join(stale) + " — change the card before building")
    body = open(source, "rb").read() if source else fetch()
    map_keys = load_map()
    boards = parse(pdf_text(body), map_keys)
    problems = check(boards, map_keys)
    if problems:
        fail("; ".join(problems))
    today, dated = datetime.date.today().isoformat(), pdf_created(body)
    for b in boards.values():
        b.update({"sourceUrl": SOURCE, "dated": dated, "read": today})
    data = dumps(boards).encode("utf-8")
    with open(OUT, "wb") as fh:
        fh.write(data)
    record = {"source": SOURCE, "read": today, "bytes": len(body),
              "sha256": hashlib.sha256(body).hexdigest(), "created": dated,
              "boards": len(boards), "seats": sum(len(b["members"]) for b in boards.values()),
              "shipped_sha256": hashlib.sha256(data).hexdigest()}
    os.makedirs(os.path.dirname(RECORD), exist_ok=True)
    with open(RECORD, "w", encoding="utf-8") as fh:
        fh.write(dumps(record))
    print("wrote %s: %d boards, %d seats (%d vacant, %d urban), from the directory created %s"
          % (os.path.relpath(OUT, os.path.dirname(INSTANCE)), record["boards"], record["seats"],
             sum(1 for b in boards.values() for m in b["members"] if m.get("vacant")),
             sum(1 for b in boards.values() for m in b["members"] if m.get("urban")),
             dated))


def run_check():
    raw = open(OUT, "rb").read()
    boards = json.loads(raw)
    with open(RECORD, encoding="utf-8") as fh:
        record = json.load(fh)
    problems = check(boards, load_map()) + check_card()
    if hashlib.sha256(raw).hexdigest() != record.get("shipped_sha256"):
        problems.append("the shipped file does not hash to what the builder recorded — rebuild it")
    for key, b in sorted(boards.items()):
        if (b.get("read"), b.get("dated"), b.get("sourceUrl")) != (record.get("read"), record.get("created"), SOURCE):
            problems.append("%s: its read date, dated or source differs from the record" % key)
    if problems:
        for p in problems:
            print("%s --check: FAIL: %s" % (LABEL, p))
        raise SystemExit(1)
    print("%s --check: OK — %d boards, %d seats, read %s from the directory created %s"
          % (LABEL, record["boards"], record["seats"], record["read"], record["created"]))


def run_watch():
    with open(OUT, encoding="utf-8") as fh:
        old = json.load(fh)
    new = parse(pdf_text(fetch()), load_map())
    def seats(b):
        return b and b.get("members")
    changed = [k for k in sorted(set(old) | set(new)) if seats(old.get(k)) != seats(new.get(k))]
    for k in changed:
        print("changed: %s" % k)
    if changed:
        raise SystemExit(1)
    print("%s --watch: no board changed" % LABEL)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.strip().split("\n")[0])
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--watch", action="store_true")
    ap.add_argument("--source")
    args = ap.parse_args()
    if args.check:
        run_check()
    elif args.watch:
        run_watch()
    else:
        build(args.source)
