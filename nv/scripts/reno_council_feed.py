#!/usr/bin/env python3
"""
Turn the City of Reno's directory feed into the text its council members'
names and numbers are proved against, for nv/scripts/build_nv_city_councils.py.

    python3 nv/scripts/reno_council_feed.py              # self-test, offline
    python3 nv/scripts/reno_council_feed.py FEED.json    # a saved feed's members as text

The city's City Council page (Revize) sends its list of members empty: a
script in the browser fetches the site's whole directory,
/_includes_/published/catalogue.json, and shows the records filed under the
category "City Council Members" (category id 2587), in their own order (read
2026-11-28). The builder fetches that feed as the page does, robots.txt first,
and this turns it into one line per member:

    <name> | <tag>, <tag> | <contact heading>: <contact>

the tags being the record's own ("Mayor", "Ward 3", "Vice Mayor") and the
contacts its Phone and Email entries, as printed. Nothing else in a record is
read, and no other category's record is.
"""

import html
import json
import re
import sys

CATEGORY = "2587"
CONTACT_HEADINGS = ("phone", "email", "e-mail")
TAG_RE = re.compile(r"<[^>]+>")


def _plain(value):
    return re.sub(r"\s+", " ", html.unescape(TAG_RE.sub(" ", str(value or "")))).strip()


def _line(record):
    options = record.get("options") or {}
    tags = ", ".join(_plain(t.get("val_tag")) for t in options.get("tags") or [] if t.get("val_tag"))
    contacts = ["%s: %s" % (_plain(c.get("val_header")), _plain(c.get("val_text")))
                for c in options.get("contacts") or []
                if _plain(c.get("val_header")).casefold() in CONTACT_HEADINGS and c.get("val_text")]
    return " | ".join([_plain(record.get("title")), tags] + contacts)


def _seq(record):
    try:
        return float(record.get("seq_no") or 0)
    except ValueError:
        return 0.0


def text(body):
    """The council members in the feed as text; raises if the feed no longer
    files any record under the category the page shows."""
    doc = json.loads(body.decode("utf-8"))
    if not isinstance(doc, dict):
        raise RuntimeError("the directory feed is no longer an object of records")
    members = [r for r in doc.values() if isinstance(r, dict)
               and CATEGORY in ((r.get("options") or {}).get("category_rid") or [])]
    if not members:
        raise RuntimeError("the directory feed files no record under category %s, the one the "
                           "City Council page showed on 2026-11-28; read the page again by eye"
                           % CATEGORY)
    return "\n".join(_line(r) for r in sorted(members, key=_seq))


def _selftest():
    feed = {
        "1": {"title": "Ann Example", "seq_no": "2.00",
              "options": {"category_rid": [CATEGORY], "tags": [{"val_tag": "Vice Mayor"}, {"val_tag": "Ward 9"}],
                          "contacts": [{"val_href": "tel:", "val_header": "Phone", "val_text": "775-555-0100"},
                                       {"val_header": "Scheduling Requests",
                                        "val_text": "<a href=\"x.php\">Schedule a Meeting</a>"},
                                       {"val_header": "Address", "val_text": "1 Example Street"}]}},
        "2": {"title": "Bea Example", "seq_no": "1.00",
              "options": {"category_rid": [CATEGORY], "tags": [{"val_tag": "Mayor"}], "contacts": []}},
        "3": {"title": "Public Records", "seq_no": "0.00",
              "options": {"category_rid": ["9"], "contacts": [
                  {"val_header": "Phone", "val_text": "775-555-0199"}]}},
    }
    got = text(json.dumps(feed).encode("utf-8"))
    want = "Bea Example | Mayor\nAnn Example | Vice Mayor, Ward 9 | Phone: 775-555-0100"
    assert got == want, got
    assert "Street" not in got and "0199" not in got
    try:
        text(json.dumps({"3": feed["3"]}).encode("utf-8"))
    except RuntimeError:
        pass
    else:
        raise AssertionError("a feed with no council record must raise")


if __name__ == "__main__":
    _selftest()
    if len(sys.argv) > 1:
        with open(sys.argv[1], "rb") as fh:
            print(text(fh.read()))
    else:
        print("reno_council_feed: self-test passed")
