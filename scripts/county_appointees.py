"""
Seats on a county board built from election results that are held by someone
appointed after the elected member left (the Governor's notice or the county's
own website names them). Shared by the builders that build a board from
results: nm, id and mt's build_*_county_commissioners.py, the same shape as
Maine's APPOINTED table (me/scripts/build_me_county_commissioners.py).

Each builder keeps a table, (county name, seat label) -> entry:

    name       the appointee, as the page prints them
    replaces   the elected winner the results give for the seat; the build
               stops if the results name someone else, so a re-read that
               changes the seat is looked at again
    appointed  the date the page gives, or None
    source     a phrase for the card's credit ("the Governor's notice of
               appointment", "the county's own website")
    url        the page
    expect     phrases the page must still carry, each read in its text

read() fetches each page with the builder's own client and returns
{"county|seat": sha256}; apply() turns a seat into the appointee's.
"""
import hashlib
import html
import re


def page_text(body):
    t = body.decode("utf-8", "replace")
    t = re.sub(r"(?is)<(script|style|noscript)\b.*?</\1>", " ", t)
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", t)).split())


def read(table, get, fail):
    seen = {}
    for (county, seat), a in sorted(table.items()):
        words = page_text(get(a["url"]))
        missing = [e for e in a["expect"] if " ".join(e.split()) not in words]
        if missing:
            fail("%s no longer says %r for %s %s" % (a["url"], missing, county, seat))
        seen["%s|%s" % (county, seat)] = hashlib.sha256(words.encode("utf-8")).hexdigest()
    return seen


def apply(table, county, seat, read_shas, fail):
    """The seat as the appointee's, or the seat unchanged."""
    a = table.get((county, seat["seat"]))
    if not a:
        return seat
    if "%s|%s" % (county, seat["seat"]) not in read_shas:
        fail("%s %s: the appointee's page has not been read; run --appointees" % (county, seat["seat"]))
    if seat["name"] != a["replaces"]:
        fail("%s %s: the results name %r, and the appointee entry replaces %r; read the seat "
             "again" % (county, seat["seat"], seat["name"], a["replaces"]))
    out = {k: v for k, v in seat.items() if k not in ("name", "party", "election", "finish")}
    out.update({"name": a["name"], "source": a["source"], "sourceUrl": a["url"]})
    if a.get("appointed"):
        out["appointed"] = a["appointed"]
    return out


def unused(table, applied, fail):
    left = sorted(set(table) - set(applied))
    if left:
        fail("appointee entries match no seat: %r" % left)
