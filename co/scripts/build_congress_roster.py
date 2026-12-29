#!/usr/bin/env python3
"""
Build this state's U.S. House roster (district -> current officeholder +
offices) as a same-origin app-data file, so the congress card no longer
downloads the full national roster to every browser. The state comes from
data/state/state.json (Colorado: USPS CO, 8 seats), which overrides the
reference fork's inert IL defaults below — one script, parameterized by data.

The reference fork's index.html used to fetch unitedstates/congress-legislators'
legislators-current.json (~1.5 MB, all ~538 members with every term each has
ever served) at click time and filter it client-side for the one matching
representative — using a few hundred bytes of a multi-megabyte payload. This
script does that filtering once at build time and writes this state's reps to
data/app/congress-roster.json (a few KB), which index.html fetches lazily on
first click (same-origin, no CORS, no third-party host dependency at runtime).

Each entry now carries the two offices the card renders through the shared
chamber factory (registerIlgaChamber), matching this fork's chamber cards:

  - capitolOffice  the Washington, D.C. office (room + building, city, phone),
                   from the legislator's current term.
  - districtOffice the member's primary local (in-district) office — street,
                   city/ZIP, phone — from legislators-district-offices.json,
                   joined by bioguide id. This is the office the card pins on
                   the map. A member can have several district offices; we emit
                   the first listed (typically the main one). Nearest-to-click
                   selection and the source's per-office lat/long are a possible
                   future refinement.

Both office feeds are the same canonical @unitedstates/congress-legislators
project already trusted for name/party — never guessed. District-office data is
crowdsourced from members' official sites there; if that feed is unreachable at
build time we still ship the D.C. office (the district office is simply omitted,
and the card degrades to the same surface as any member without one).

A weekly GitHub Action (.github/workflows/update-co-congress-roster.yml) reruns
this and opens a PR when the roster changes, so officeholder data still gets a
human look before it ships.

Usage:
    python3 build_congress_roster.py [legislators-current.json] [output_dir]

With no arguments it downloads the sources and writes to the repo's data/app/.
Pass a local legislators-current.json to build offline (the district-office
feed is still fetched from the network unless it is cached alongside it as
legislators-district-offices.json); pass an output_dir to redirect the write
(used by tests).
"""

import json
import os
import sys
import urllib.request

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(_HERE)),
                                "scripts"))
from scraper_common import (  # noqa: E402  (FLEET_SHARED -- validate_workflow_deps)
    UA_STDLIB_DEFAULT,
    require_robots_once,
)

SOURCE_URL = "https://unitedstates.github.io/congress-legislators/legislators-current.json"
DISTRICT_OFFICES_URL = "https://unitedstates.github.io/congress-legislators/legislators-district-offices.json"

# The state whose U.S. House delegation this fork's congress card covers.
STATE = "IL"

# IL currently has 17 U.S. House districts. Refuse to overwrite the roster with
# anything short of a full delegation — a truncated source download or an
# upstream schema change should fail loudly, not ship a roster with holes.
EXPECTED_DISTRICTS = 17

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_OUT_DIR = os.path.join(REPO_ROOT, "data", "app")

# A state instance parameterizes this script by carrying data/state/state.json
# ({"usps": "VA", "house_districts": 11}) instead of editing the constants
# above: the reference fork carries no data/state/, so the IL defaults hold
# and this block is inert there — one script, byte-identical, in every fork.
_STATE_CONFIG = os.path.join(REPO_ROOT, "data", "state", "state.json")
if os.path.exists(_STATE_CONFIG):
    with open(_STATE_CONFIG) as _f:
        _state_cfg = json.load(_f)
    STATE = _state_cfg.get("usps", STATE)
    EXPECTED_DISTRICTS = int(_state_cfg.get("house_districts", EXPECTED_DISTRICTS))


# A SEAT NOBODY HOLDS IS A RECORD, AND THE HOUSE'S OWN CLERK IS WHAT SAYS IT
# IS EMPTY. congress-legislators lists current members only, so a district it
# does not list has no current member there, and the card used to fall back to
# the district number alone. A district the dataset does not list is written
# as a vacancy only where the Clerk of the House's vacancy page lists the same
# state and district with no successor sworn in; anything else is a district
# the two sources disagree about, and the build refuses. Ported from Florida's
# builder on 2026-12-29: Colorado's 4th District, whose member resigned on
# December 21, 2026, is the one Colorado district the dataset does not list,
# and the Clerk lists it as vacant.
CLERK_VACANCIES_URL = "https://clerk.house.gov/Members/ViewVacancies"
STATE_NAMES = {"CO": "Colorado"}


def clerk_vacancies(state_name):
    """{district: (reason, date)} for the seats the Clerk lists as vacant in
    this state and not yet filled. Read with the stdlib client, after its
    robots.txt."""
    import html as _html
    import re as _re
    require_robots_once(CLERK_VACANCIES_URL, UA_STDLIB_DEFAULT, label="co-build-congress-roster")
    with urllib.request.urlopen(CLERK_VACANCIES_URL, timeout=60) as resp:
        page = resp.read().decode("utf-8", "replace")
    text = _html.unescape(_re.sub(r"\s+", " ", _re.sub(r"<[^>]+>", " ", page)))
    # Each vacancy opens "<State> – <N>th District"; a state's name can be two
    # words, so the head is the dash and the ordinal, and the state is read as
    # the words just before it.
    head = _re.compile(r" [\u2013-] (\d+)(?:st|nd|rd|th) District\b")
    marks = list(head.finditer(text))
    out = {}
    for i, m in enumerate(marks):
        block = text[m.end():marks[i + 1].start() if i + 1 < len(marks) else len(text)]
        before = text[:m.start()]
        if not (before.endswith(" " + state_name) or before == state_name) or "Succeeded" in block:
            continue
        m_district = m.group(1)
        why = _re.search(r"\b(Resigned|Passed Away|Died|Expelled) ([A-Z][a-z]+ \d{1,2}, \d{4})", block)
        if not why:
            raise SystemExit("FAIL: the Clerk lists %s's %s District as vacant without a reason and "
                             "date this builder can read" % (state_name, m_district))
        out[str(int(m_district))] = (why.group(1), why.group(2))
    return out


def vacancy_record(reason, date, prev=None):
    """The record for an empty seat. `asOf` is the first day this builder read
    the vacancy and is kept from the shipped record while the seat stays
    empty, so a weekly run that finds nothing new changes nothing."""
    said = {"Resigned": "its member resigned", "Passed Away": "its member died",
            "Died": "its member died", "Expelled": "its member was expelled"}[reason]
    import datetime
    why = "The Clerk of the House lists this seat as vacant: %s on %s." % (said, date)
    kept = prev.get("asOf") if prev and prev.get("vacant") and prev.get("vacantWhy") == why else None
    return {
        "vacant": True,
        "vacantWhy": why,
        "sourceUrl": CLERK_VACANCIES_URL,
        "asOf": kept or datetime.date.today().isoformat(),
    }


def fetch_json(url):
    # The policy is read with the client that crawls: this call sets no
    # User-Agent, so urllib's own string is what the host sees and is what
    # the robots groups are matched against.
    require_robots_once(url, UA_STDLIB_DEFAULT, label="co-build-congress-roster")
    with urllib.request.urlopen(url, timeout=60) as resp:
        return json.load(resp)


def load_source(path):
    if path:
        with open(path) as f:
            return json.load(f)
    return fetch_json(SOURCE_URL)


def load_district_offices(path):
    """Return {bioguide: [office, ...]}. Best-effort: a fetch failure yields an
    empty map so the roster still ships with D.C. offices only."""
    try:
        if path:
            with open(path) as f:
                data = json.load(f)
        else:
            data = fetch_json(DISTRICT_OFFICES_URL)
    except Exception as exc:  # network / parse — non-fatal, D.C. office still ships
        print(f"WARNING: district offices unavailable ({exc}); shipping D.C. "
              "offices only", file=sys.stderr)
        return {}
    offices = {}
    for member in data:
        bioguide = (member.get("id") or {}).get("bioguide")
        if bioguide:
            offices[bioguide] = member.get("offices") or []
    return offices


def rep_name(legislator):
    name = legislator.get("name") or {}
    if name.get("official_full"):
        return name["official_full"]
    first, last = name.get("first"), name.get("last")
    if first and last:
        return first + " " + last
    return last or first


def dc_office_lines(term):
    """Address lines for the Washington, D.C. office (rendered as capitolOffice).
    The card shows these as plain text; officeAddressForGeocode is not applied to
    the capitol office, so the phone line is safe to include here."""
    lines = []
    office = term.get("office") or term.get("address")
    if office:
        lines.append(office)
    # The standard House ZIP is 20515; term.office omits it, term.address folds
    # it into one string. Add the city/state/ZIP line only when it isn't already
    # present in the line we kept.
    if office and "20515" not in office and "Washington" not in office:
        lines.append("Washington, DC 20515")
    if term.get("phone"):
        lines.append("Phone: " + term["phone"])
    return lines


def district_office_lines(office):
    """Address lines for a single local (in-district) office, rendered as
    districtOffice. Street (+ suite / building) first, then city/state/ZIP, then
    phone — the order officeAddressForGeocode expects (it drops the phone line
    and geocodes the rest to drop the map pin). Fields are coerced to str: the
    source occasionally types suite/zip as a bare number."""
    def s(v):
        return "" if v is None else str(v)
    lines = []
    street = s(office.get("address"))
    if street:
        if office.get("suite"):
            street += ", " + s(office.get("suite"))
        lines.append(street)
    if office.get("building"):
        lines.append(s(office.get("building")))
    # city/state/zip as "City, ST ZIP"
    if office.get("city") and office.get("state"):
        line = s(office.get("city")) + ", " + s(office.get("state"))
        if office.get("zip"):
            line += " " + s(office.get("zip"))
        lines.append(line)
    elif office.get("zip"):
        lines.append(s(office.get("zip")))
    if office.get("phone"):
        lines.append("Phone: " + s(office.get("phone")))
    return lines


def resolve_roster(legislators, offices_by_bioguide):
    # The current officeholder is the person whose most recent term is the seat
    # we're keying on — congress-legislators lists terms chronologically, so the
    # last term is the current one for anyone in legislators-current.json.
    roster = {}
    for legislator in legislators:
        terms = legislator.get("terms") or []
        if not terms:
            continue
        term = terms[-1]
        if term.get("type") != "rep" or term.get("state") != STATE:
            continue
        district = term.get("district")
        if district is None:
            continue
        entry = {
            "name": rep_name(legislator),
            "party": term.get("party"),
            "url": term.get("url"),
        }
        capitol = dc_office_lines(term)
        if capitol:
            entry["capitolOffice"] = capitol
        bioguide = (legislator.get("id") or {}).get("bioguide")
        member_offices = offices_by_bioguide.get(bioguide) or []
        if member_offices:
            district_lines = district_office_lines(member_offices[0])
            if district_lines:
                entry["districtOffice"] = district_lines
        roster[str(district)] = entry
    return roster


def ordered(roster):
    # Emit districts in numeric order so the file diffs cleanly week to week.
    return {d: roster[d] for d in sorted(roster, key=int)}


def write_json(path, roster):
    with open(path, "w") as f:
        json.dump(ordered(roster), f, ensure_ascii=False, indent=2)
        f.write("\n")


def main():
    if len(sys.argv) > 3:
        print(f"usage: {sys.argv[0]} [legislators-current.json] [output_dir]", file=sys.stderr)
        sys.exit(1)

    src_path = sys.argv[1] if len(sys.argv) >= 2 else None
    out_dir = sys.argv[2] if len(sys.argv) == 3 else DEFAULT_OUT_DIR

    # If a local legislators-current.json was passed, look for a cached
    # district-offices file next to it so a fully-offline build is possible.
    do_path = None
    if src_path:
        sibling = os.path.join(os.path.dirname(src_path), "legislators-district-offices.json")
        if os.path.exists(sibling):
            do_path = sibling

    legislators = load_source(src_path)
    offices_by_bioguide = load_district_offices(do_path)
    roster = resolve_roster(legislators, offices_by_bioguide)

    missing = sorted(set(str(d) for d in range(1, EXPECTED_DISTRICTS + 1)) - set(roster), key=int)
    if missing and STATE in STATE_NAMES:
        vacancies = clerk_vacancies(STATE_NAMES[STATE])
        unexplained = [d for d in missing if d not in vacancies]
        if unexplained:
            print("FAIL: congress-legislators lists no member for %s district(s) %s and the Clerk "
                  "of the House lists none of them as vacant — refusing to guess"
                  % (STATE, ", ".join(unexplained)), file=sys.stderr)
            sys.exit(1)
        filled = [d for d in vacancies if d in roster]
        if filled:
            print("NOTE: the Clerk still lists %s district(s) %s as vacant, and congress-legislators "
                  "names a member there; the member is shipped" % (STATE, ", ".join(filled)),
                  file=sys.stderr)
        shipped = {}
        shipped_path = os.path.join(out_dir, "congress-roster.json")
        if os.path.exists(shipped_path):
            with open(shipped_path) as f:
                shipped = json.load(f)
        for d in missing:
            roster[d] = vacancy_record(*vacancies[d], prev=shipped.get(d))
            print("NOTE: %s-%s is vacant (%s %s), per the Clerk of the House"
                  % (STATE, d, vacancies[d][0].lower(), vacancies[d][1]), file=sys.stderr)
        roster = {k: roster[k] for k in sorted(roster, key=int)}

    if len(roster) < EXPECTED_DISTRICTS:
        print(
            f"WARNING: resolved {len(roster)}/{EXPECTED_DISTRICTS} {STATE} U.S. House "
            "districts — refusing to overwrite the roster with an incomplete "
            "delegation",
            file=sys.stderr,
        )
        sys.exit(1)

    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "congress-roster.json")
    write_json(out_path, roster)

    with_district = sum(1 for e in roster.values() if e.get("districtOffice"))
    print(
        f"Wrote {out_path} ({len(roster)} districts; {with_district} with a "
        f"district office)",
        file=sys.stderr,
    )


if __name__ == "__main__":
    main()
