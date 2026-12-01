#!/usr/bin/env python3
"""Write LICENSE-DATA.md's register of source terms from data/licence-register.json.

The register lists every shipped data file whose source states terms beyond
"public record" or "public domain", in three classes:

  show-only   districtry may show it; passing it on needs the publisher's permission
  free-only   may be passed on only free of charge, on its own terms
  credit      may be passed on with the stated credit or notice

A file not listed carries no stated terms. Until 2026-11-29 LICENSE-DATA.md
named six such sources by hand and had fallen behind what shipped (Lansing's
CC BY-NC wards, two state sites' non-commercial terms, Charleston's ward map
and the credit terms in Wisconsin and Michigan were all missing), so the list
is now data and this script holds each entry to the tree:

  * every file an entry names exists (an entry that stops describing a file
    fails rather than lingering, the rule every ACCEPTED_* table here follows);
  * every entry's quote is still in the file it cites, with whitespace
    collapsed, so the terms recorded here are the terms the builder records.

Usage:
  python3 scripts/build_licence_register.py            # rewrite the region
  python3 scripts/build_licence_register.py --check    # CI: fail on drift
  python3 scripts/build_licence_register.py --selftest # the checks catch what they exist to catch
"""

import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REGISTER = "data/licence-register.json"
TARGET = "LICENSE-DATA.md"
BEGIN = "<!-- ==== GENERATED:BEGIN licence-register ==== -->"
END = "<!-- ==== GENERATED:END licence-register ==== -->"
CLASSES = (
    ("show-only", "Show on districtry only: do not pass these on",
     "districtry may show these; passing them on needs the publisher's permission. "
     "Leave them out of any bulk copy."),
    ("free-only", "Free of charge only",
     "These may be passed on only free of charge, credited, and on the terms given."),
    ("credit", "Pass on with the credit or notice",
     "These may be passed on, carrying the credit or notice their publisher asks for."),
)
KEYS = {"class", "files", "publisher", "terms", "recorded_in", "quote"}


def fail(msg):
    sys.exit("build_licence_register: " + msg)


def flat(text):
    return re.sub(r"\s+", " ", text)


def problems(entries, root):
    """Every way the register has stopped describing the tree, as sentences."""
    out = []
    known = {c for c, _, _ in CLASSES}
    for i, e in enumerate(entries):
        tag = "entry %d (%s)" % (i, e.get("publisher", "?"))
        if set(e) != KEYS:
            out.append("%s has keys %s, wants %s" % (tag, sorted(e), sorted(KEYS)))
            continue
        if e["class"] not in known:
            out.append("%s has class %r" % (tag, e["class"]))
        if not e["files"]:
            out.append("%s names no file" % tag)
        for f in e["files"]:
            if not os.path.isfile(os.path.join(root, f)):
                out.append("%s names %s, which is not in the tree" % (tag, f))
        src = os.path.join(root, e["recorded_in"])
        if not os.path.isfile(src):
            out.append("%s cites %s, which is not in the tree" % (tag, e["recorded_in"]))
        elif flat(e["quote"]) not in flat(open(src, encoding="utf-8").read()):
            out.append("%s quotes %r, which %s no longer says" % (tag, e["quote"], e["recorded_in"]))
    return out


def cell(s):
    return s.replace("|", "\\|")


def render(entries):
    lines = [BEGIN, "",
             "Generated from `%s` by `scripts/build_licence_register.py`; edit that file, "
             "never this list." % REGISTER, ""]
    for cls, heading, lead in CLASSES:
        rows = [e for e in entries if e["class"] == cls]
        nfiles = sum(len(e["files"]) for e in rows)
        lines += ["**%s** (%d files). %s" % (heading, nfiles, lead), "",
                  "| Files | Publisher | Terms | Recorded in |", "| --- | --- | --- | --- |"]
        for e in rows:
            files = e["files"]
            shown = ", ".join("`%s`" % f for f in files) if len(files) <= 6 else \
                "%d files, listed in `%s`" % (len(files), REGISTER)
            lines.append("| %s | %s | %s | `%s` |" % (
                shown, cell(e["publisher"]), cell(e["terms"]), e["recorded_in"]))
        lines.append("")
    lines.append(END)
    return "\n".join(lines)


def spliced(text, region):
    if text.count(BEGIN) != 1 or text.count(END) != 1:
        fail("%s must carry exactly one %s and one %s" % (TARGET, BEGIN, END))
    head, rest = text.split(BEGIN)
    return head + region + rest.split(END, 1)[1]


def selftest():
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        os.makedirs(os.path.join(d, "a"))
        open(os.path.join(d, "a", "x.json"), "w").write("{}")
        open(os.path.join(d, "b.py"), "w").write("THE TERMS: no\n   commercial use.")
        good = {"class": "free-only", "files": ["a/x.json"], "publisher": "P",
                "terms": "t", "recorded_in": "b.py", "quote": "no commercial use"}
        assert problems([good], d) == [], problems([good], d)
        cases = [dict(good, files=["a/gone.json"]), dict(good, quote="all rights"),
                 dict(good, recorded_in="c.py"), dict(good, **{"class": "maybe"}),
                 dict(good, files=[])]
        for bad in cases:
            assert problems([bad], d), bad
        extra = dict(good, url="u")
        assert problems([extra], d)
    region = render([good])
    assert "Free of charge only** (1 files)" in region and region.count("| `a/x.json` |") == 1
    assert spliced("x\n%s\nold\n%s\ny" % (BEGIN, END), region) == "x\n%s\ny" % region
    print("build_licence_register: selftest OK")


def main():
    if "--selftest" in sys.argv:
        return selftest()
    entries = json.load(open(os.path.join(ROOT, REGISTER), encoding="utf-8"))["entries"]
    bad = problems(entries, ROOT)
    if bad:
        fail("the register no longer describes the tree:\n  " + "\n  ".join(bad))
    path = os.path.join(ROOT, TARGET)
    text = open(path, encoding="utf-8").read()
    new = spliced(text, render(entries))
    if "--check" in sys.argv:
        if new != text:
            fail("%s's register is stale; run python3 scripts/build_licence_register.py" % TARGET)
        print("build_licence_register: %d entries, %d files, %s in step" % (
            len(entries), sum(len(e["files"]) for e in entries), TARGET))
        return
    if new != text:
        open(path, "w", encoding="utf-8").write(new)
    print("build_licence_register: wrote %s" % TARGET)


if __name__ == "__main__":
    main()
