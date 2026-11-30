#!/usr/bin/env python3
"""
Turn a CivicPlus page that lists staff records into the text its council
members' names and contacts are proved against: Portland, Maine's for
me/scripts/build_me_city_councils.py and Dania Beach, Florida's for
fl/scripts/build_fl_city_councils.py. It was me/scripts/portland_council_feed.py
until 2026-11-29, when Florida's builder came to need it too.

    python3 scripts/civicplus_staff_feed.py             # self-test, offline
    python3 scripts/civicplus_staff_feed.py PAGE.html   # a saved page's items as text

Portland's website (CivicPlus) sends a page with its content left out: the
page lists the content items it shows by id, and a script in the browser
fetches each one from CivicPlus's content service with a read-only key the
page gives every visitor (the `userToken` of its `hcmsReadOnlyConfiguration`,
beside the service's address and the site's name, "me-portland"). This reads
the page the way the browser does: it takes the address, the site's name and
the key from the page and fetches each staff record the page lists, in the
page's order, at /api/content/<site>/<type>/<id>, the address
the page's own script builds (`getContentItem` in CivicPlus's guest-app
bundle on cdn-live.evolve.civicplus.io, read 2026-11-28). robots.txt of the
service is read first with the same client, and the service is paced at one
request a second. The key is used for those reads and is never written down
or printed.

The text is one line per staff record:

    <first name> <last name> | <title> | <e-mail address> | <number> | term ends <year>

with the e-mail address as the record's mail link sends to it. A record's
biography is not read, nor are the page's articles: they print City Hall's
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

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scraper_common as sc  # noqa: E402

USER_AGENT = "districtry/1.0 (+https://districtry.com/me/)"
LABEL = "civicplus_staff_feed"
TIMEOUT = 60
PACE = 1.0
CONFIG_RE = re.compile(r'hcmsReadOnlyConfiguration:\{baseUrl:"([a-z0-9.\-]+)",appName:"([a-z0-9\-]+)",'
                       r'realTimeServiceUrl:"[^"]*",userToken:"(Bearer [A-Za-z0-9._\-]+)"')
ITEM_RE = re.compile(r'"([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})":'
                     r'\{contentType:"employee"')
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


def _line(data):
    raw_mail = str((data.get("emailaddress") or {}).get("en", "")
                   if isinstance(data.get("emailaddress"), dict) else data.get("emailaddress") or "")
    mails = MAILTO_RE.findall(raw_mail) or [_plain(raw_mail)]
    term = _plain(data.get("TermExpiration"))
    return " | ".join([
        "%s %s" % (_plain(data.get("firstname")), _plain(data.get("lastname"))),
        _plain(data.get("title")),
        " ".join(urllib.parse.unquote(m) for m in mails),
        _plain(data.get("phonenumber")),
        "term ends %s" % term if term else ""])


def text(body):
    """The page's items as text; raises if the page no longer carries the
    service's address and key the way it did on 2026-11-28."""
    page = body.decode("utf-8", "replace")
    m = CONFIG_RE.search(page)
    if not m:
        raise RuntimeError("the page no longer gives the content service's address and key "
                           "the way it did on 2026-11-28; read it again by eye")
    host, site, token = m.groups()
    seen, lines = set(), []
    for item in ITEM_RE.findall(page):
        if item in seen:
            continue
        seen.add(item)
        url = "https://%s/api/content/%s/employee/%s" % (host, site, item)
        lines.append(_line(_fetch(url, token)))
        time.sleep(PACE)
    if not lines:
        raise RuntimeError("the page lists no staff record")
    return "\n".join(lines)


def _selftest():
    record = {"firstname": {"iv": "Ann"}, "lastname": {"iv": "Example"},
              "title": {"en": "District 9"},
              "emailaddress": {"en": '<p><a href="mailto:aexample@portlandmaine.gov">'
                                     'aexample@portlandmaine.gov</a></p>'},
              "phonenumber": {"iv": "207-555-0100"}, "TermExpiration": {"iv": "2029"},
              "biography": {"en": "<p>1 Example Street</p>"}}
    got = _line(record)
    want = "Ann Example | District 9 | aexample@portlandmaine.gov | 207-555-0100 | term ends 2029"
    assert got == want, got
    assert "Street" not in got
    page = ('x hcmsReadOnlyConfiguration:{baseUrl:"content.civicplus.com",appName:"me-portland",'
            'realTimeServiceUrl:"https://r",userToken:"Bearer a.b-c_d"} '
            '"0a0a0a0a-1111-2222-3333-444444444444":{contentType:"employee",isAsset:!1}')
    assert CONFIG_RE.search(page).groups() == ("content.civicplus.com", "me-portland", "Bearer a.b-c_d")
    assert ITEM_RE.findall(page) == ["0a0a0a0a-1111-2222-3333-444444444444"]


if __name__ == "__main__":
    _selftest()
    if len(sys.argv) > 1:
        with open(sys.argv[1], "rb") as fh:
            print(text(fh.read()))
    else:
        print("%s: self-test passed" % LABEL)
