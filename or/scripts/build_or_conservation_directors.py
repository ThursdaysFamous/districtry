#!/usr/bin/env python3
"""
Build or/data/app/or-conservation-directors.json: the directors of each of
Oregon's 45 soil and water conservation districts, read from the Department
of Agriculture's SWCD Directory, for the Conservation District card.

    python3 or/scripts/build_or_conservation_directors.py                 # fetch, parse, write
    python3 or/scripts/build_or_conservation_directors.py --source FILE   # parse a saved copy of the PDF
    python3 or/scripts/build_or_conservation_directors.py --check         # offline
    python3 or/scripts/build_or_conservation_directors.py --watch         # has any name changed?

THE SOURCE. The department's "SWCD Directory" (SOURCE), one 58-page PDF on
oregon.gov whose cover reads "Updated November 30, 2026" and "Note: Results
of the 2026 election will be reflected in January 2027 directory update"; its
metadata says it was created on 31 December 2025 and last changed on 30
November 2026 (read 2026-12-06; the copy read on 2026-11-30 was dated 14
October 2026). Its terms expire in 2026 (133 seats) or 2028 (142), so it
still lists the directors whose seats the November 2026 election filled. Each
district has a page (Clackamas and East Multnomah have two, the second
holding their staff) with its office, "DIRECTORS", then associate directors,
directors emeritus and staff. Under DIRECTORS each seat is a label (Zone 1 to
Zone 5, At Large 1, At Large 2), the director's name a line above it and
"Term Expires YYYY" a line below, sometimes with a board office (Chair, Vice
Chair, Secretary, Treasurer, Secretary/Treasurer) to the left of the label.
A star after the year points to a footnote on the same page, and the star
does not mean the same thing on every page: on most, "*" reads "Appointed by
the board to serve until the next general election, regardless of term" and
"**" reads "Appointment to be made by the board ...", but on Douglas,
Siuslaw and Umatilla County's pages the two are the other way round. So the
parser reads each page's own footnotes and classes each star by its words.

HOW IT IS READ. By position, from pdftotext's word boxes (pdftotext
-bbox-layout), because the pages set the seats in one or two columns beside
a column of associate directors that has no labels: a seat is a label line
matching SEAT; its name is the text in the column to its right from just
above the label down to the label's own line (Upper Willamette's Zone 5 name
runs onto a second line); its term is the "Term Expires" line just below;
its office is the text left of the label on the same rows. Lines in the
associate and emeritus columns sit beside no label and are never read.

WHAT IS CARRIED. Each seat's label, the director's name exactly as printed
or a vacancy ("Vacant"), the year the term expires, the board office where
the page names one, and whether the page's footnote says the board appointed
the director to serve until the next general election (`appointed`) or that
the board will make an appointment to the vacant seat (`toBeAppointed`).
NEVER a telephone number, e-mail address, postal address or staff member:
each page carries its office's and staff members' numbers and addresses, and
the build refuses to write any value with a contact detail's shape.

THE BOARD, from ORS 568.560 (read 2026-11-30 and again 2026-12-06 at
oregon.public.law, which reproduces the Oregon Revised Statutes): five or
seven directors, two of them at large and the rest one for each zone the
department draws in the district; a zone director must live in the zone, and
"Candidates nominated for director from a specific zone shall be voted on by
all electors within the district"; terms are four years and end on a January
1; the remaining directors fill a vacancy by appointment, and the appointment
ends on the January 1 after the next general district election, when the
seat goes on the ballot for the rest of its term. The department's map of districts and zones
(build_or_conservation_districts.py) says the boards are "independently
elected".

MATCHING THE MAP. Each board is keyed by its district's key on the
department's map (or/data/app/or-conservation-districts.json), matched by
name with "SWCD", "County" and punctuation set aside and "Ft." read as
"Fort". The build fails unless every district on the map has exactly one
board and every board a district, and unless every zone the map draws in a
district has a Zone seat on its board and every Zone seat a zone.

TERMS. The PDF and the page that links it state no licence; the directory is
the department's own publication of who holds each district's elective
offices, and the card cites it.

PUBLISHING GAPS, recorded as evidence for the state-publishing ask: the only
statewide list of these elected officials is a PDF in which the same star
means opposite things on different pages, with no election dates and no
results.
"""
import argparse
import datetime
import hashlib
import html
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

LABEL = "build_or_conservation_directors"
SOURCE = "https://www.oregon.gov/oda/Documents/Publications/NaturalResources/SWCDDirectory.pdf"
USER_AGENT = "districtry/1.0 (+https://districtry.com/or/)"
MAP_FILE = os.path.join(INSTANCE, "data", "app", "or-conservation-districts.json")
OUT = os.path.join(INSTANCE, "data", "app", "or-conservation-directors.json")
RECORD = os.path.join(INSTANCE, "data", "source", "or-conservation-directors.source.json")
INDEX = os.path.join(INSTANCE, "index.html")

EXPECT_DISTRICTS = 45
BOARD_SIZES = (5, 7)
# the sentences the card must carry, looked for in the module that loads OUT
CARD_CLAIMS = (
    "SWCD Directory",
    "voted on by all electors within the district",
)

LINE = re.compile(r'<line xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</line>', re.S)
WORD = re.compile(r">([^<]*)</word>")
PAGE = re.compile(r"<page [^>]*>(.*?)</page>", re.S)
HEAD = re.compile(r"^(?P<name>.+? SWCD)(?: \((?P<part>\d)\))?$")
SEAT = re.compile(r"^(Zone [1-5]|At Large [12])$")
TERM = re.compile(r"^Term Expires (?P<year>20\d\d)(?P<star>\**)$")
NOTE = re.compile(r"^(?P<star>\*+) ?(?P<text>.*)$")
OFFICES = ("Chair", "Vice Chair", "Secretary", "Treasurer", "Secretary/Treasurer")
CONTACT = re.compile(r"@|\(?\b\d{3}\)?[ .-]\d{3}[.-]\d{4}\b|\bwww\.|https?:")
# (page heading, seat) whose term carries a star the page has no note for
# (measured 2026-11-30); the seat is carried with no flag, and the build fails
# when a listed star is gone or another appears
UNEXPLAINED_STARS = {("Ft. Rock/Silver Lake SWCD", "At Large 2")}
# the heading of the column of seats, and the headings that end the section
DIRECTORS = "DIRECTORS"
SECTION_END = re.compile(r"^SWCD STAFF|^SWCD DIRECTORY")


def fail(msg):
    raise SystemExit("%s: FATAL: %s" % (LABEL, msg))


def match_key(name):
    t = name.lower().replace("ft.", "fort")
    t = re.sub(r"\bswcd\b|\bsoil and water conservation district\b|\bcounty\b", " ", t)
    return " ".join(re.findall(r"[a-z0-9]+", t))


def pages(body):
    if body[:5] != b"%PDF-":
        fail("expected a PDF and got something else")
    done = subprocess.run(["pdftotext", "-bbox-layout", "-", "-"], input=body,
                          capture_output=True, check=True, timeout=180)
    doc = unicodedata.normalize("NFKC", done.stdout.decode("utf-8", "replace"))
    out = []
    for p in PAGE.findall(doc):
        lines = []
        for m in LINE.finditer(p):
            text = " ".join(html.unescape(w) for w in WORD.findall(m.group(5))).strip()
            if text:
                lines.append((float(m.group(1)), float(m.group(2)), float(m.group(3)), text))
        out.append(lines)
    return out


def pdf_dates(body):
    done = subprocess.run(["pdfinfo", "-isodates", "-"], input=body, capture_output=True,
                          check=True, timeout=60)
    dates = dict(re.findall(r"^(ModDate|CreationDate):\s+(\d{4}-\d{2}-\d{2})",
                            done.stdout.decode("utf-8", "replace"), re.M))
    return dates.get("CreationDate"), dates.get("ModDate")


def footnotes(lines, below):
    """{star: "appointed" | "to-be-appointed"} from the page's own notes under
    the seats. A note is a line that starts with stars, run on into the lines
    after it until the next star or a gap."""
    notes, cur, last_y = {}, None, None
    for x, y, _x2, text in sorted((l for l in lines if l[1] > below), key=lambda l: l[1]):
        m = NOTE.match(text)
        if m:
            cur = [m.group("star"), m.group("text")]
            notes[cur[0]] = cur
        elif cur is not None and last_y is not None and y - last_y < 16:
            # Klamath's note breaks "elec-" / "tion" across two lines
            cur[1] = cur[1][:-1] + text if cur[1].endswith("-") else cur[1] + " " + text
        else:
            cur = None
        last_y = y
    out = {}
    for star, (_s, text) in notes.items():
        t = " ".join(text.split())
        if t.startswith("Appointed by the board to serve until the next general election"):
            out[star] = "appointed"
        elif t.startswith("Appointment to be made by the board to serve until the next general election"):
            out[star] = "to-be-appointed"
    return out


def seats_on(lines, name):
    """The seats under DIRECTORS on one page: [member dict]."""
    tops = [l[1] for l in lines if l[3] == DIRECTORS]
    if not tops:
        return None
    top = min(tops)
    ends = [l[1] for l in lines if l[1] > top and SECTION_END.match(l[3])]
    bottom = min(ends) if ends else max(l[1] for l in lines) + 1
    block = [l for l in lines if top < l[1] < bottom]
    labels = sorted((l for l in block if SEAT.match(l[3])), key=lambda l: (l[0] > 300, l[1]))
    if not labels:
        fail("%s: no seat label under DIRECTORS" % name)
    used = set()
    notes = footnotes(lines, max(l[1] for l in labels))
    members = []
    for lx, ly, _lx2, label in labels:
        col = [l for l in block if lx + 40 < l[0] < lx + 150]
        names = [l for l in col if ly - 15 < l[1] < ly + 6 and not l[3].startswith("Term")]
        terms = [l for l in col if ly + 2 < l[1] < ly + 16 and l[3].startswith("Term")]
        office = [l for l in block if lx - 80 < l[0] < lx - 5 and ly - 10 < l[1] < ly + 10]
        if not names or len(terms) != 1:
            fail("%s %s: %d name lines and %d term lines where the page prints one of each"
                 % (name, label, len(names), len(terms)))
        for l in names + terms + office:
            if l in used:
                fail("%s %s: a line read for two seats: %r" % (name, label, l[3]))
            used.add(l)
        who = " ".join(l[3] for l in sorted(names, key=lambda l: l[1]))
        m = TERM.match(terms[0][3])
        if not m:
            fail("%s %s: a term line the parser cannot read: %r" % (name, label, terms[0][3]))
        seat = {"seat": label, "termEnds": m.group("year")}
        if who == "Vacant":
            seat["vacant"] = True
        else:
            seat["name"] = who
        star = m.group("star")
        if star and (name, label) in UNEXPLAINED_STARS:
            STARS_SEEN.add((name, label))
        elif star:
            kind = notes.get(star)
            if kind is None:
                fail("%s %s: the term carries %r and the page has no note for it that the "
                     "parser can read" % (name, label, star))
            if kind == "appointed":
                seat["appointed"] = True
            else:
                seat["toBeAppointed"] = True
        role = " ".join(l[3] for l in sorted(office, key=lambda l: l[1])).replace("/ ", "/")
        if role:
            role = role[0].upper() + role[1:]
            role = re.sub(r"\bchair\b", "Chair", role)
            if role not in OFFICES:
                fail("%s %s: an office the parser does not know: %r" % (name, label, role))
            seat["role"] = role
        members.append(seat)
    order = ["Zone %d" % i for i in range(1, 6)] + ["At Large 1", "At Large 2"]
    return sorted(members, key=lambda s: order.index(s["seat"]))


STARS_SEEN = set()


def parse(doc_pages, map_keys):
    STARS_SEEN.clear()
    by_match = {}
    for key, label in map_keys.items():
        mk = match_key(label)
        if mk in by_match:
            fail("two districts on the map match as %r" % mk)
        by_match[mk] = key
    boards, staff_only = {}, set()
    for lines in doc_pages:
        first = [l for l in lines if l[1] < 50 and l[0] < 60]
        if not first:
            continue
        # Clackamas's heading is set as two lines on one row, "Clackamas" and
        # "SWCD (1)"
        y0 = first[0][1]
        m = HEAD.match(" ".join(l[3] for l in sorted(lines, key=lambda l: l[0])
                                if abs(l[1] - y0) < 2 and l[0] < 300))
        if not m:
            continue
        name = m.group("name")
        members = seats_on(lines, name)
        if members is None:
            # a district's second page (Clackamas "(2)"; Tualatin repeats its
            # heading with no number) holds its staff
            staff_only.add(name)
            continue
        key = by_match.get(match_key(name))
        if key is None:
            fail("the directory's %r matches no district on the map" % name)
        if key in boards:
            fail("the directory gives %r twice" % name)
        boards[key] = {"name": map_keys[key], "members": members, "printed": name}
    named = {b["printed"] for b in boards.values()}
    for name in sorted(staff_only - named):
        fail("%s: no page of the district has DIRECTORS" % name)
    for b in boards.values():
        del b["printed"]
    gone = UNEXPLAINED_STARS - STARS_SEEN
    if gone:
        fail("a star the builder declares unexplained is no longer printed: %s — drop it from "
             "UNEXPLAINED_STARS" % sorted(gone))
    return boards


def check(boards, map_keys, zones):
    problems = []
    if len(boards) != EXPECT_DISTRICTS:
        problems.append("%d boards, expected %d" % (len(boards), EXPECT_DISTRICTS))
    for key in sorted(set(map_keys) - set(boards)):
        problems.append("the map's %s has no board in the directory" % key)
    for key in sorted(set(boards) - set(map_keys)):
        problems.append("board %s matches no district on the map" % key)
    for key, b in sorted(boards.items()):
        seats = [m["seat"] for m in b["members"]]
        if len(seats) not in BOARD_SIZES:
            problems.append("%s lists %d seats; the act allows five or seven" % (key, len(seats)))
        if len(set(seats)) != len(seats):
            problems.append("%s lists a seat twice: %s" % (key, seats))
        if seats.count("At Large 1") + seats.count("At Large 2") != 2:
            problems.append("%s does not list the two at-large seats the act requires" % key)
        board_zones = {int(s.split()[1]) for s in seats if s.startswith("Zone")}
        if key in zones and board_zones != zones[key]:
            problems.append("%s: the board's zones %s are not the map's %s"
                            % (key, sorted(board_zones), sorted(zones[key])))
        extra = set(b) - {"name", "members", "sourceUrl", "dated", "read"}
        if extra:
            problems.append("%s carries fields the builder does not declare: %s" % (key, sorted(extra)))
        for m in b["members"]:
            extra = set(m) - {"seat", "name", "vacant", "termEnds", "role", "appointed", "toBeAppointed"}
            if extra or ("name" in m) == bool(m.get("vacant")):
                problems.append("%s: a malformed seat %r" % (key, m))
            if m.get("toBeAppointed") and not m.get("vacant"):
                problems.append("%s %s: a named director whose seat the page says is still "
                                "to be filled" % (key, m["seat"]))
            for v in m.values():
                if isinstance(v, str) and CONTACT.search(v):
                    problems.append("%s: a seat carries a contact detail %r" % (key, m))
    return problems


def check_card():
    with open(INDEX, encoding="utf-8") as fh:
        page = fh.read()
    ref = '"data/app/or-conservation-directors.json"'
    if page.count(ref) != 1:
        return ["or/index.html names %s %d times; the card's loader names it once" % (ref, page.count(ref))]
    at = page.index(ref)
    module = page[page.rfind("/* ----------", 0, at):page.find("/* ----------", at)]
    module = re.sub(r'"\s*\+\s*"', "", module)
    return ["the Conservation District card does not say %r" % c for c in CARD_CLAIMS if c not in module]


def load_map():
    """({district key: name}, {district key: {zone numbers}})."""
    with open(MAP_FILE, encoding="utf-8") as fh:
        feats = json.load(fh)["features"]
    names, zones = {}, {}
    for f in feats:
        p = f["properties"]
        names[p["district"]] = p["districtName"]
        if p.get("zone"):
            zones.setdefault(p["district"], set()).add(int(p["zone"]))
    return names, zones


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
    map_keys, zones = load_map()
    boards = parse(pages(body), map_keys)
    problems = check(boards, map_keys, zones)
    if problems:
        fail("; ".join(problems))
    today = datetime.date.today().isoformat()
    created, dated = pdf_dates(body)
    for b in boards.values():
        b.update({"sourceUrl": SOURCE, "dated": dated, "read": today})
    data = dumps(boards).encode("utf-8")
    with open(OUT, "wb") as fh:
        fh.write(data)
    allseats = [m for b in boards.values() for m in b["members"]]
    record = {"source": SOURCE, "read": today, "bytes": len(body),
              "sha256": hashlib.sha256(body).hexdigest(), "created": created, "dated": dated,
              "boards": len(boards), "seats": len(allseats),
              "shipped_sha256": hashlib.sha256(data).hexdigest()}
    os.makedirs(os.path.dirname(RECORD), exist_ok=True)
    with open(RECORD, "w", encoding="utf-8") as fh:
        fh.write(dumps(record))
    print("wrote %s: %d boards, %d seats (%d vacant, %d appointed until the next election, "
          "%d to be filled by appointment), from the directory last changed %s"
          % (os.path.relpath(OUT, os.path.dirname(INSTANCE)), record["boards"], record["seats"],
             sum(1 for m in allseats if m.get("vacant")),
             sum(1 for m in allseats if m.get("appointed")),
             sum(1 for m in allseats if m.get("toBeAppointed")), dated))


def run_check():
    raw = open(OUT, "rb").read()
    boards = json.loads(raw)
    with open(RECORD, encoding="utf-8") as fh:
        record = json.load(fh)
    map_keys, zones = load_map()
    problems = check(boards, map_keys, zones) + check_card()
    if hashlib.sha256(raw).hexdigest() != record.get("shipped_sha256"):
        problems.append("the shipped file does not hash to what the builder recorded — rebuild it")
    for key, b in sorted(boards.items()):
        if (b.get("read"), b.get("dated"), b.get("sourceUrl")) != (record.get("read"), record.get("dated"), SOURCE):
            problems.append("%s: its read date, dated or source differs from the record" % key)
    if problems:
        for p in problems:
            print("%s --check: FAIL: %s" % (LABEL, p))
        raise SystemExit(1)
    print("%s --check: OK — %d boards, %d seats, read %s from the directory last changed %s"
          % (LABEL, record["boards"], record["seats"], record["read"], record["dated"]))


def run_watch():
    with open(OUT, encoding="utf-8") as fh:
        old = json.load(fh)
    new = parse(pages(fetch()), load_map()[0])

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
