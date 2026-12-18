#!/usr/bin/env python3
"""Build one free download per live state: the district maps that app reads.

Adam's answers of 2026-12-01 to the public data plan (thread "Plan public data
API and licensing"): "2 downloads", "6 leave out", "7 map only". So each
state's download holds the boundary files its app reads whole (the worker's
GEOMETRY_URLS, the list scripts/sync_r2_files.py copies to the files host),
less every file data/licence-register.json puts in "show-only" (districtry may
show it, passing it on needs the publisher's permission) or "free-only" (6
leave out). Files in the "credit" class go in, and README.txt prints each
one's publisher and terms. No roster is included: most officials' lists mix
names read normally with names read in Adam's own Chrome or with a browser
identity, and they do not mark which is which, so none goes in until they do
(7 map only).

Each download is a zip at downloads/<tag>.zip:

  districtry-<tag>/README.txt        what is in it, what is left out and why
  districtry-<tag>/LICENSE-DATA.md   the licence page, as published
  districtry-<tag>/manifest.json     every file with its size, sha256 and feature count
  districtry-<tag>/maps/<name>.json  the GeoJSON files, byte for byte as the app reads them

Every entry carries the same fixed date, so the zip's bytes change only when a
file in it does. That is what keeps the deploy's copy cheap:
scripts/sync_r2_files.py uploads an object only when its MD5 differs, and the
deploy runs about fourteen times a day. downloads/index.json lists every zip
for the page that offers them (data.html); it stays on GitHub Pages while the
zips go to the files host.

data.html carries two GENERATED regions this script writes from metros.json:
the embed maker's list of states and the downloads table's rows. The rows
carry no counts, so a change that adds a map does not have to regenerate the
page; the page fills counts and sizes in from downloads/index.json.

Usage:
  python3 scripts/build_downloads.py --tree _site     # the deploy: write _site/downloads/
  python3 scripts/build_downloads.py --page           # rewrite data.html's two regions
  python3 scripts/build_downloads.py --check          # CI: plan every state, refuse a restricted file,
                                                      # and hold data.html's regions to metros.json
  python3 scripts/build_downloads.py --selftest       # fixtures, no repo files
"""

import hashlib
import io
import json
import os
import re
import sys
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sync_r2_files import boundary_files, TreeError  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REGISTER = os.path.join("data", "licence-register.json")
LICENCE = "LICENSE-DATA.md"
FILES_BLOCK = os.path.join("engine", "shared", "files-origin.txt")
LEFT_OUT_CLASSES = {
    "show-only": "the publisher lets districtry show it but not pass it on",
    "free-only": "the publisher allows only free or non-commercial use",
}
STAMP = (2026, 1, 1, 0, 0, 0)  # every entry's date, so unchanged files give unchanged bytes
TIGER_URL = "https://www.census.gov/geographies/mapping-files/time-series/geo/tiger-line-file.html"
SITE = "https://districtry.com"


def fail(msg):
    sys.exit("build_downloads: " + msg)


def live_states(root):
    """[(tag, name)] from metros.json, the list of live instances."""
    with open(os.path.join(root, "metros.json"), encoding="utf-8") as f:
        metros = json.load(f)["metros"]
    return sorted((m["tag"], m.get("landing_name") or m["label"]) for m in metros)


def register(root):
    with open(os.path.join(root, REGISTER), encoding="utf-8") as f:
        return json.load(f)["entries"]


def files_origin(root):
    with open(os.path.join(root, FILES_BLOCK), encoding="utf-8") as f:
        m = re.search(r'var FILES_ORIGIN = "(https://[^"]+)";', f.read())
    if not m:
        fail("%s carries no FILES_ORIGIN this script can read" % FILES_BLOCK)
    return m.group(1)


def plan(tree, tag, entries):
    """(kept, left_out, credits) for one state. kept: [name]; left_out:
    [(name, reason)]; credits: [(publisher, terms, [names])] for kept files."""
    names = boundary_files(tree, tag)
    prefix = "%s/data/app/" % tag
    restricted, credit = {}, {}
    for e in entries:
        for path in e["files"]:
            if not path.startswith(prefix):
                continue
            name = path[len(prefix):]
            if e["class"] in LEFT_OUT_CLASSES:
                restricted[name] = "%s (%s)" % (LEFT_OUT_CLASSES[e["class"]], e["publisher"])
            elif e["class"] == "credit":
                credit[name] = (e["publisher"], e["terms"])
    kept = [n for n in names if n not in restricted]
    left_out = sorted((n, restricted[n]) for n in names if n in restricted)
    credits = {}
    for n in kept:
        if n in credit:
            credits.setdefault(credit[n], []).append(n)
    return kept, left_out, [(p, t, sorted(ns)) for (p, t), ns in sorted(credits.items())]


def readme(tag, name, kept, left_out, credits):
    lines = [
        "districtry: district maps for %s" % name,
        "",
        "These are the district maps the %s map at %s/%s/ reads, as GeoJSON in" % (name, SITE, tag),
        "longitude/latitude (WGS 84), one file per set. manifest.json lists every file",
        "with its size, sha256 and number of features.",
        "",
        "They are free, and licensed under the Open Database License (ODbL) v1.0; see",
        "LICENSE-DATA.md. A notice that does the job:",
        "",
        "  Contains data from Districtry (https://districtry.com), (c) Adam Overberg,",
        "  licensed under the Open Database License (ODbL) v1.0. Underlying public",
        "  records remain the works of their publishers.",
        "",
        "Boundaries are simplified for display and are not survey-grade. Check with",
        "the authority that draws a line before relying on it.",
        "",
        "NOT IN THIS DOWNLOAD",
        "",
        "  * Officeholders. Their names and contacts stay on the map for now.",
        "  * The national Census maps the app reads live or as tiles (congressional and",
        "    state legislative districts, school districts, cities, counties, ZIP codes).",
        "    They are public domain at the Census Bureau: %s" % TIGER_URL,
    ]
    if left_out:
        lines.append("  * %d file(s) whose publisher does not allow passing them on:" % len(left_out))
        lines += ["      %s: %s" % (n, why) for n, why in left_out]
    if credits:
        lines += ["", "CREDITS THESE FILES CARRY", "",
                  "Pass these files on only with the credit or notice their publisher asks for:", ""]
        for publisher, terms, ns in credits:
            lines.append("  %s: %s" % (publisher, terms))
            lines += ["      %s" % n for n in ns]
    lines += ["", "Questions or corrections: hello@overberg.co", ""]
    return "\n".join(lines)


def features(raw):
    d = json.loads(raw)
    return len(d.get("features") or []) if isinstance(d, dict) else 0


def build_zip(tree, root, tag, name, entries):
    """(zip bytes, summary dict) for one state."""
    kept, left_out, credits = plan(tree, tag, entries)
    top = "districtry-%s/" % tag
    files = []
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        def put(path, data):
            info = zipfile.ZipInfo(top + path, STAMP)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            z.writestr(info, data)

        for n in kept:
            with open(os.path.join(tree, tag, "data", "app", n), "rb") as f:
                raw = f.read()
            files.append({"name": "maps/" + n, "bytes": len(raw),
                          "sha256": hashlib.sha256(raw).hexdigest(), "features": features(raw)})
            put("maps/" + n, raw)
        with open(os.path.join(root, LICENCE), "rb") as f:
            put("LICENSE-DATA.md", f.read())
        put("README.txt", readme(tag, name, kept, left_out, credits).encode("utf-8"))
        version = hashlib.sha256("".join(x["sha256"] for x in files).encode()).hexdigest()[:12]
        manifest = {"state": name, "tag": tag, "version": version, "licence": "ODbL-1.0",
                    "files": files,
                    "left_out": [{"name": n, "reason": why} for n, why in left_out]}
        put("manifest.json", (json.dumps(manifest, indent=1) + "\n").encode("utf-8"))
    data = buf.getvalue()
    return data, {"tag": tag, "state": name, "version": version, "files": len(files),
                  "features": sum(x["features"] for x in files), "left_out": len(left_out)}


def write(tree, root):
    entries = register(root)
    origin = files_origin(root)
    out = os.path.join(tree, "downloads")
    os.makedirs(out, exist_ok=True)
    index = []
    for tag, name in live_states(root):
        if not os.path.isdir(os.path.join(tree, tag, "data", "app")):
            continue  # a dark instance is not in the assembled tree
        data, summary = build_zip(tree, root, tag, name, entries)
        with open(os.path.join(out, tag + ".zip"), "wb") as f:
            f.write(data)
        summary.update({"url": "%s/downloads/%s.zip" % (origin, tag), "bytes": len(data),
                        "sha256": hashlib.sha256(data).hexdigest()})
        index.append(summary)
    if not index:
        fail("no live state in %s, so nothing was written" % tree)
    with open(os.path.join(out, "index.json"), "w", encoding="utf-8") as f:
        json.dump({"licence": "ODbL-1.0", "states": index}, f, indent=1)
        f.write("\n")
    print("build_downloads: wrote %d downloads, %.1f MB, %d files" % (
        len(index), sum(s["bytes"] for s in index) / 1e6, sum(s["files"] for s in index)))


PAGE = "data.html"


def regions(root):
    """{region name: text between its markers} for data.html."""
    origin = files_origin(root)
    states = sorted(live_states(root), key=lambda s: s[1])
    opts = "".join('          <option value="%s">%s</option>\n' % (t, n) for t, n in states)
    rows = "".join(
        '          <tr data-tag="%s"><th scope="row">%s</th><td class="num dl-files"></td>'
        '<td class="num dl-size"></td><td><a href="%s/downloads/%s.zip" data-tag="%s">%s.zip</a></td></tr>\n'
        % (t, n, origin, t, t, t) for t, n in states)
    return {"data-states": opts, "data-downloads": rows}


def spliced_page(text, root):
    for name, body in regions(root).items():
        begin = "<!-- ==== GENERATED:BEGIN %s ==== -->\n" % name
        end = "<!-- ==== GENERATED:END %s ==== -->" % name
        if text.count(begin) != 1 or text.count(end) != 1:
            fail("%s must carry exactly one %s region" % (PAGE, name))
        head, rest = text.split(begin)
        text = head + begin + body + end + rest.split(end, 1)[1]
    return text


def check(root):
    """Plan every live state from the checkout and refuse a restricted file."""
    entries = register(root)
    bad, kept_total, left_total = [], 0, 0
    restricted = {p for e in entries if e["class"] in LEFT_OUT_CLASSES for p in e["files"]}
    for tag, _ in live_states(root):
        try:
            kept, left_out, _ = plan(root, tag, entries)
        except TreeError as exc:
            fail(str(exc))
        bad += ["%s/data/app/%s" % (tag, n) for n in kept if "%s/data/app/%s" % (tag, n) in restricted]
        kept_total += len(kept)
        left_total += len(left_out)
    if bad:
        fail("would pass on restricted file(s): %s" % ", ".join(bad))
    with open(os.path.join(root, PAGE), encoding="utf-8") as f:
        text = f.read()
    if spliced_page(text, root) != text:
        fail("%s's state list is stale; run python3 scripts/build_downloads.py --page" % PAGE)
    print("build_downloads: %d states, %d maps in the downloads, %d left out by the register"
          % (len(live_states(root)), kept_total, left_total))


def selftest():
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        app = os.path.join(d, "xx", "data", "app")
        os.makedirs(app)
        fc = '{"type":"FeatureCollection","features":[{"type":"Feature","properties":{},"geometry":null}]}'
        for n in ("open.json", "shown.json", "credited.json"):
            open(os.path.join(app, n), "w").write(fc)
        open(os.path.join(app, "roster.json"), "w").write("{}")
        open(os.path.join(d, "xx", "sw.js"), "w").write(
            'const GEOMETRY_URLS = [\n  "./data/app/open.json",\n  "./data/app/shown.json",\n'
            '  "./data/app/credited.json",\n];\n')
        open(os.path.join(d, LICENCE), "w").write("licence")
        entries = [
            {"class": "show-only", "files": ["xx/data/app/shown.json"], "publisher": "P1", "terms": "t1"},
            {"class": "credit", "files": ["xx/data/app/credited.json"], "publisher": "P2", "terms": "credit P2"},
        ]
        kept, left_out, credits = plan(d, "xx", entries)
        assert kept == ["open.json", "credited.json"], kept
        assert [n for n, _ in left_out] == ["shown.json"], left_out
        assert credits == [("P2", "credit P2", ["credited.json"])], credits
        one, s1 = build_zip(d, d, "xx", "Example", entries)
        two, _ = build_zip(d, d, "xx", "Example", entries)
        assert one == two, "the same files must give the same bytes"
        z = zipfile.ZipFile(io.BytesIO(one))
        names = sorted(z.namelist())
        assert names == ["districtry-xx/LICENSE-DATA.md", "districtry-xx/README.txt",
                         "districtry-xx/manifest.json", "districtry-xx/maps/credited.json",
                         "districtry-xx/maps/open.json"], names
        text = z.read("districtry-xx/README.txt").decode()
        assert "shown.json" in text and "credit P2" in text, text
        assert s1["files"] == 2 and s1["features"] == 2 and s1["left_out"] == 1, s1
    page = ("a\n<!-- ==== GENERATED:BEGIN data-states ==== -->\nold\n<!-- ==== GENERATED:END data-states ==== -->\n"
            "<!-- ==== GENERATED:BEGIN data-downloads ==== -->\n<!-- ==== GENERATED:END data-downloads ==== -->\nb")
    out = spliced_page(page, ROOT)
    assert "old" not in out and '<option value="il">Illinois</option>' in out and out.endswith("b"), out[:300]
    assert spliced_page(out, ROOT) == out
    print("build_downloads: selftest OK")


def main():
    args = sys.argv[1:]
    if "--selftest" in args:
        return selftest()
    if "--check" in args:
        return check(ROOT)
    if "--page" in args:
        path = os.path.join(ROOT, PAGE)
        with open(path, encoding="utf-8") as f:
            text = f.read()
        new = spliced_page(text, ROOT)
        if new != text:
            with open(path, "w", encoding="utf-8") as f:
                f.write(new)
        return print("build_downloads: wrote %s's two regions" % PAGE)
    if "--tree" in args:
        return write(args[args.index("--tree") + 1], ROOT)
    fail("give --tree DIR, --check or --selftest")


if __name__ == "__main__":
    main()
