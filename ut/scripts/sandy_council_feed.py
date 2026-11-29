#!/usr/bin/env python3
"""
Turn a page of Sandy City's website into the text its council members' and
mayor's names and contacts are proved against, for
ut/scripts/build_ut_city_councils.py.

    python3 ut/scripts/sandy_council_feed.py             # self-test, offline
    python3 ut/scripts/sandy_council_feed.py PAGE.html   # a saved page's items as text

Sandy's website (CivicPlus, like Portland, Maine's: me/scripts/portland_council_feed.py)
sends a page with its content left out: the page lists the content items it
shows by id and type, and a script in the browser fetches each one from
CivicPlus's content service with a read-only key the page gives every visitor
(the `userToken` of its `hcmsReadOnlyConfiguration`, beside the service's
address and the site's name, "ut-sandycity"). This reads the page the way the
browser does: it takes the address, the site's name and the key from the page
and fetches each item the page lists of the two types that name people, at
/api/content/<site>/<type>/<id>, in the page's order:

  * "card-content-teaser", the council page's cards (read 2026-11-28): one per
    member, its title the member's name and, for the four district members,
    the district ("Alison Stroud District 2"), its description the member's
    e-mail address and number, its link the member's own page, whose address
    says "At-large" for the three members elected at large;
  * "employee", the mayor's page's staff record (read 2026-11-28).

robots.txt of the service is read first with the same client, and the service
is paced at one request a second. The key is used for those reads and is never
written down or printed. The text is one line per item:

    <card title> | <card description> | <card link>
    <first name> <last name> | <title> | <e-mail address> | <number>

An article item is not read: the council page's articles print City Hall's
street address.
"""

import html
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts"))
import scraper_common as sc  # noqa: E402

USER_AGENT = "districtry/1.0 (+https://districtry.com/ut/)"
LABEL = "sandy_council_feed"
TIMEOUT = 60
PACE = 1.0
TYPES = ("card-content-teaser", "employee")
# The two pages the seats file cites for Sandy, which the builder reads
# through text() below.
PAGES = (
    "https://sandy.utah.gov/sandy-city-council",
    "https://sandy.utah.gov/about-mayor-zoltanski",
)
CONFIG_RE = re.compile(r'hcmsReadOnlyConfiguration:\{baseUrl:"([a-z0-9.\-]+)",appName:"([a-z0-9\-]+)",'
                       r'realTimeServiceUrl:"[^"]*",userToken:"(Bearer [A-Za-z0-9._\-]+)"')
ITEM_RE = re.compile(r'"([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})":'
                     r'\{contentType:"(%s)"' % "|".join(re.escape(t) for t in TYPES))
TAG_RE = re.compile(r"<[^>]+>")
MAILTO_RE = re.compile(r'mailto:([^"?]+)')


def _plain(value):
    if isinstance(value, dict):
        value = value.get("en", value.get("iv"))
    return re.sub(r"\s+", " ", html.unescape(TAG_RE.sub(" ", str(value or "")))).strip()


def _fetch(url, token):
    headers = {"User-Agent": USER_AGENT}
    sc.require_robots_once(url, USER_AGENT, headers=headers, label=LABEL)
    headers["Authorization"] = token
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers),
                                timeout=TIMEOUT) as resp:
        doc = json.loads(resp.read().decode("utf-8"))
    if not isinstance(doc, dict) or "data" not in doc:
        raise RuntimeError("the content service answered %s without a record" % url)
    return doc["data"]


def _card_line(data):
    link = data.get("card-link") or {}
    if isinstance(link, dict):
        link = link.get("en", link.get("iv")) or {}
    url = link.get("url", "") if isinstance(link, dict) else ""
    return " | ".join([_plain(data.get("card-title")), _plain(data.get("card-description")), url])


def _employee_line(data):
    raw_mail = data.get("emailaddress") or ""
    if isinstance(raw_mail, dict):
        raw_mail = raw_mail.get("en", raw_mail.get("iv")) or ""
    mails = MAILTO_RE.findall(str(raw_mail)) or [_plain(raw_mail)]
    return " | ".join([
        "%s %s" % (_plain(data.get("firstname")), _plain(data.get("lastname"))),
        _plain(data.get("title")),
        " ".join(urllib.parse.unquote(m) for m in mails),
        _plain(data.get("phonenumber"))])


def text(body):
    """The page's people as text; raises if the page no longer carries the
    service's address and key the way it did on 2026-11-28, or lists nobody."""
    page = body.decode("utf-8", "replace")
    m = CONFIG_RE.search(page)
    if not m:
        raise RuntimeError("the page no longer gives the content service's address and key "
                           "the way it did on 2026-11-28; read it again by eye")
    host, site, token = m.groups()
    seen, lines = set(), []
    for item, kind in ITEM_RE.findall(page):
        if item in seen:
            continue
        seen.add(item)
        data = _fetch("https://%s/api/content/%s/%s/%s" % (host, site, kind, item), token)
        lines.append(_card_line(data) if kind == "card-content-teaser" else _employee_line(data))
        time.sleep(PACE)
    if not lines:
        raise RuntimeError("the page lists no card or staff record")
    return "\n".join(lines)


def _selftest():
    card = {"card-title": {"en": "Ann Example District 9"},
            "card-description": {"en": "Email: aexample@sandy.utah.gov   Phone: (801) 555-0100"},
            "card-link": {"en": {"url": "https://sandy.utah.gov/1/Ann-Example-District-9",
                                 "displayName": "Ann's Bio"}}}
    got = _card_line(card)
    want = ("Ann Example District 9 | Email: aexample@sandy.utah.gov Phone: (801) 555-0100 | "
            "https://sandy.utah.gov/1/Ann-Example-District-9")
    assert got == want, got
    emp = {"firstname": {"iv": "Bea"}, "lastname": {"iv": "Example"}, "title": {"en": "Mayor"},
           "emailaddress": {"en": '<a href="mailto:bexample@sandy.utah.gov">Email</a>'},
           "phonenumber": {"iv": "801-555-0101"}, "biography": {"en": "<p>1 Example Street</p>"}}
    got = _employee_line(emp)
    assert got == "Bea Example | Mayor | bexample@sandy.utah.gov | 801-555-0101", got
    assert "Street" not in got
    page = ('x hcmsReadOnlyConfiguration:{baseUrl:"content.civicplus.com",appName:"ut-sandycity",'
            'realTimeServiceUrl:"https://r",userToken:"Bearer a.b-c_d"} '
            '"0a0a0a0a-1111-2222-3333-444444444444":{contentType:"card-content-teaser",isAsset:!1} '
            '"0b0b0b0b-1111-2222-3333-444444444444":{contentType:"article",isAsset:!1}')
    assert CONFIG_RE.search(page).groups() == ("content.civicplus.com", "ut-sandycity", "Bearer a.b-c_d")
    assert ITEM_RE.findall(page) == [("0a0a0a0a-1111-2222-3333-444444444444", "card-content-teaser")]


if __name__ == "__main__":
    _selftest()
    if len(sys.argv) > 1:
        with open(sys.argv[1], "rb") as fh:
            print(text(fh.read()))
    else:
        print("%s: self-test passed" % LABEL)
