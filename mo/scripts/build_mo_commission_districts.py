#!/usr/bin/env python3
"""
Build Missouri's county commission districts for the counties whose own
published maps draw them: data/app/mo-commission-districts.json (the lines)
and data/app/mo-commission-counties.json (the list of drawn counties, which
the layer's coverage test reads).

WHY THESE COUNTIES AND NO OTHERS. RSMo 49.010 has each county commission
divide its county into two districts "of contiguous territory, as nearly equal
in population as practicable, without dividing municipal townships", and RSMo
49.020 has each district elect one commissioner. No statewide map of the lines
exists (gap mo-county-commission-district-lines records the search and the
Secretary of State's two answers), so a county joins when its own published
map draws them. Measured 2026-10-23, 21 counties' public map viewers, all
built by one vendor (Integrity GIS, on its Geocortex Essentials servers),
carry a layer named Commissioner District that any visitor can query, and
Cole County's regional GIS office (midmogis.org, for Jefferson City and Cole
County) offers the lines as a shapefile download. And Lawrence County posts a
scanned map of its two districts whose lines run along whole townships; its
clerk pointed to that map when asked (2026-10-23), so its districts are drawn
as the union of the Census Bureau's township lines the map names (TOWNSHIPS
below). And Cass County's GIS office, in the Assessor's office, e-mailed this
project a shapefile of its two districts on 2026-10-23 after its clerk passed
on the request; the file is kept under data/source/raw/ (SENT below). And
Saline County's clerk listed, on 2026-10-23, the townships and precincts in
each of its two districts: whole townships but for Marshall, which its city's
wards split, so Saline is drawn from TIGER's township lines and, inside
Marshall township, the Census Bureau's 2020 voting districts, whose four
Marshall wards tile that township (LISTED below). And Perry County's clerk
pointed, on 2026-10-23, to the county's public map at SEMO GIS (the Southeast
Missouri Regional Planning Commission's map server), whose Commissioner
Districts layer any visitor can query (ARCGIS below). The same map server
carries a Commissioner District layer for Iron and Scott counties too, found
on 2026-10-24 without any county pointing to it, so those two are drawn from
it the same way (St. Francois's, on the same server, is not; see its note
below), Wayne's clerk's office e-mailed a township map on 2026-10-26
whose line runs along township lines, Howard's Assessor e-mailed a
shapefile of its two districts the same day (FILE below), and Dent's clerk's
office listed the whole townships in each district the same day. And
Ste. Genevieve's clerk's office e-mailed a scanned page of the county's
district map on 2026-10-27 whose line cuts through townships and precincts,
so its line was traced by hand from the scan and each district is drawn as
the 2020 census blocks on its side (TRACED below). And St. Clair's clerk's
office e-mailed, on 2026-10-28, a screenshot of the county's map viewer
highlighting the eight whole townships of one district. And Audrain's clerk
e-mailed, on 2026-10-28, a report of the district each precinct votes in and
named the streets that divide the two precincts it splits, so each district
is drawn as the 2020 census blocks in its precincts (BLOCKS below). And
New Madrid's clerk pointed, on 2026-10-29, to the county's posted map of the
Census Bureau's 2020 blocks by district, so each district is drawn as the
blocks that map puts in it (POSTED below). And Cape Girardeau's clerk
wrote, on 2026-10-30, that one district is the City of Cape Girardeau and the
other the rest of the county, so the first is drawn from the city limits on
the county's own map at SEMO GIS (CITY below). And Douglas's and Linn's
clerks e-mailed, the same day, maps whose lines run along whole townships.
And Livingston's clerk's office e-mailed, on 2026-10-26, and Lewis's on
2026-11-18, maps whose lines run along whole townships, and Bollinger's, on
2026-11-18, a map whose line splits one township through Marble Hill, traced
from the page like Ste. Genevieve's. And Cedar's, on 2026-11-23, a township
map whose line runs along whole townships. And Grundy's clerk listed, on
2026-11-25, the townships and Trenton wards in each district, drawn like
Saline's from TIGER's townships and, inside Trenton township, the 2020
voting districts of the city's four wards. And Pettis's clerk's own
election site posts, read 2026-12-01, township maps coloured by district
whose line runs along township lines but through Sedalia township, which it
splits by the city's ward precincts, drawn the same way. And Johnson's
Elections Office e-mailed, the same day, a scanned map whose line runs the
same way through Warrensburg township, drawn from its 2020 precincts. And
Stoddard's clerk's office listed, the same day, the whole townships in each
district. And Newton's clerk listed, the same day, the voting precincts in
each district, drawn from the Census Bureau's 2020 voting districts alone.
And Dallas's county office listed, the same day, the precincts in each
district, writing that its own line is slightly different, so it is drawn
the same way and marked approximate. And Caldwell's clerk e-mailed, on
2026-11-19, a map of its townships in two colours, west and east, drawn from
TIGER's townships; and Lafayette's clerk pointed, on 2026-11-30, to the
Commissioner District layer of its own map viewer. And Pemiscot's clerk
listed, on 2026-12-01, the precincts in each district, drawn like Newton's.
And Callaway's clerk forwarded, the same day, a shapefile of each district
from the county's GIS Specialist. And Pike's Elections Clerk e-mailed, on
2026-12-02, a map of its districts whose line runs along township lines,
drawn from TIGER's townships; and Washington's clerk's office pointed, the
same day, to the Commissioner District layer of its map at SEMO GIS. And
Morgan's Voter Registration/Elections office e-mailed, the same day, a
scanned map whose line runs along township lines but through Osage
township, where it follows the 2020 precinct line, drawn like Johnson's.
And Greene's GIS office e-mailed, on 2026-12-03, a map whose line runs along
precinct lines; the county's own precinct layer, the one the sample ballot
map on its election website reads, records the commission district of each
precinct, and every precinct is on the side of the map's line that the
layer records, so each district is drawn as its precincts (BALLOT below).
And Osage's clerk e-mailed, on 2026-11-19, a township plat page whose
straight line runs along township lines and on through Washington township,
drawn from TIGER's townships and, in Washington, along that line carried on
straight from the township line it follows (LINE below).
And Moniteau's clerk e-mailed, on 2026-12-04, a two-colour map whose
colours, she wrote, are the two districts, which fall along township lines,
drawn from TIGER's townships.
And Adair's clerk's office e-mailed, on 2026-12-07, a PDF map whose line
runs along Kirksville's current precinct lines and city limits and through
one precinct; the PDF draws the line as a path, which was read from the file
itself, and each district is drawn as the 2020 census blocks on its side
(TRACED below, with "fromFile").
Those 59 are SOURCES below. The other 55 counties and the City of St. Louis are not
drawn, and the layer is hidden there; the County card names every county's commissioners either
way.

WHAT IS CHECKED, AND WHAT IS NOT. Every build refuses a county unless:
  - its source answers exactly two districts, and each district's name maps
    to one of the two district seats the Secretary of State's 2025-2026
    Missouri Roster prints for that county (mo-county-officials.json), so a
    district is never drawn under a seat the roster does not have;
  - the two districts cover the county as state-counties.json draws it to
    within MAX_GAP and overlap each other by no more than MAX_OVERLAP.
It also counts the 2020 census population of each district from the Census
Bureau's block points and records it, with the spread between the two, in
the counties file. That spread is a measurement and not a gate: the statute
asks for districts as nearly equal "as practicable" without splitting
townships, which allows a wide spread, and the statute sets no date by which
a county must redraw. So NOTHING HERE PROVES A COUNTY'S MAP IS THE ONE ITS
ELECTIONS USE TODAY. A county may have redrawn and left its viewer behind.
The card says where the line comes from and that it has not been checked
against the election records. The Secretary of State's office offered, on
2026-10-22 (Sunshine request SUN0000590), a report for each county listing
every precinct split with its commission district; that report is the check
this builder does not yet have, and it is held on Adam's word of 2026-10-23.

THE DRAWN LINE TILES THE COUNTY CARD'S COUNTY EXACTLY. One district (the
first in the pair) is clipped to the county as state-counties.json draws it,
simplified by Douglas-Peucker at SIMPLIFY_M metres in an equal-area
projection, and clipped again; the other is the rest of the county. So the
two never overlap, never leave a gap, and agree with the County card about
the county at every point: inside a drawn county a point is in exactly one
district. The price is that the county edge is the County card's simplified
edge rather than the viewer's. The line between the two districts is held
to FIDELITY_MAX_M: every vertex of the source's own dividing line must lie
within that distance of the drawn one.

Build (network: the viewers, the Cole download and TIGERweb; Cass's and Howard's files and
Ste. Genevieve's, Bollinger's, Audrain's and New Madrid's block lists are read from disk; shapely and
pyproj):
    python3 mo/scripts/build_mo_commission_districts.py
Check (offline, stdlib only; in CI):
    python3 mo/scripts/build_mo_commission_districts.py --check
"""

import datetime
import io
import json
import math
import os
import random
import re
import struct
import sys
import time
import zipfile

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
import build_legislative_boundaries as blb  # noqa: E402  (same instance tree)
assert os.path.dirname(os.path.abspath(blb.__file__)) == _HERE, blb.__file__

REPO_ROOT = os.path.dirname(_HERE)
APP_DATA_DIR = os.path.join(REPO_ROOT, "data", "app")
sys.path.append(os.path.join(os.path.dirname(REPO_ROOT), "scripts"))
from scraper_common import UA_HEADERS_ROSTER_BOT, require_robots_once  # noqa: E402

OUT_FILE = os.path.join(APP_DATA_DIR, "mo-commission-districts.json")
COUNTIES_OUT = os.path.join(APP_DATA_DIR, "mo-commission-counties.json")
COUNTIES_FILE = os.path.join(APP_DATA_DIR, "state-counties.json")
ROSTER_FILE = os.path.join(APP_DATA_DIR, "mo-county-officials.json")
STATE = "29"

# Integrity GIS's public Geocortex servers. A site's map lists its map
# services, and a layer is queried anonymously through the site's own proxy.
IGIS = ("https://%s.integritygis.com/Geocortex/Essentials/REST/sites/%s/map/"
        "mapservices/%s/rest/services/x/MapServer/%s/query")
VIEWER = "https://%s.integritygis.com/Geocortex/Essentials/REST/sites/%s/map"
BLOCKS = ("https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/"
          "Tracts_Blocks/MapServer/12/query")
SOURCE_VIEWER = "the county's map viewer, its Commissioner District layer"
COUSUB = ("https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/"
          "Places_CouSub_ConCity_SubMCD/MapServer/1/query")
VTD2020 = ("https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/"
           "tigerWMS_Census2020/MapServer/58/query")
SOURCE_DIR = os.path.join(REPO_ROOT, "data", "source")
RAW_DIR = os.path.join(SOURCE_DIR, "raw")
SOURCE_COLE = ("the Jefferson City and Cole County GIS office (midmogis.org), "
               "its download of the commissioner districts")

# County FIPS (3 digits) -> where its lines come from and how the source names
# each district, mapped to the seat the Missouri Roster prints. Measured
# 2026-10-23: each viewer answers two features with exactly these names.
SOURCES = {
    "011": {"viewer": ("camdengis", "Barton_County_MO", "10", "189"),
            "names": {"DISTRICT 1": "District One", "DISTRICT 2": "District Two"}},
    "013": {"viewer": ("christiangis", "Bates_County_MO", "1", "52"),
            "names": {"NORTHERN COMMISSIONER": "Northern District",
                      "SOUTHERN COMMISSIONER": "Southern District"}},
    "021": {"viewer": ("phelpsgis", "Buchanan_Co_MO", "5", "6"),
            "names": {"Eastern District": "Eastern District",
                      "Western District": "Western District"}},
    "029": {"viewer": ("camdengis", "Camden_County_MO", "1", "39"), "field": "DISTRICT",
            "names": {"1ST DISTRICT": "First District", "2ND DISTRICT": "Second District"}},
    "041": {"viewer": ("christiangis", "Chariton_County_MO", "7", "52"),
            "names": {"EASTERN COMMISSIONER'S DISTRICT": "Eastern District",
                      "WESTERN COMMISSIONER'S DISTRICT": "Western District"}},
    "043": {"viewer": ("christiangis", "Christian_County_MO", "7", "104"),
            "names": {"EASTERN DISTRICT": "Eastern District",
                      "WESTERN DISTRICT": "Western District"}},
    "051": {"zip": "https://www.midmogis.org/GIS_Hyperlinks/Downloadables/CC_Commissioner.zip",
            "member": "COMM_DISTS_Layer", "field": "DISTRICT",
            "names": {"Eastern": "Eastern District", "Western": "Western District"}},
    "053": {"viewer": ("christiangis", "Cooper_County_MO", "3", "53"),
            "names": {"EASTERN DISTRICT": "Eastern District",
                      "WESTERN DISTRICT": "Western District"}},
    "057": {"viewer": ("christiangis", "Dade_County_MO", "1", "167"),
            "names": {"EASTERN COMMISSIONER'S DISTRICT": "Eastern District",
                      "WESTERN COMMISSIONER'S DISTRICT": "Western District"}},
    "063": {"viewer": ("christiangis", "Dekalb_County_MO", "11", "62"),
            "names": {"EASTERN COMMISSIONER DISTRICT": "Eastern District",
                      "WESTERN COMMISSIONER DISTRICT": "Western District"}},
    # Dent's clerk's office answered on 2026-10-26 with the townships each
    # district holds: First District Texas, Current, Franklin, Gladden, Linn,
    # Spring Creek East and Sinkin, Second District Watkins, Spring Creek
    # West, Norman, Short Bend, Meramec and Osage (her list spells two of
    # them "Frankin" and "Sinkin"; the Census spells them Franklin and
    # Sinkin). Spring Creek is split between the two districts, and the
    # Census draws its two halves as two townships, so every one of the 13
    # townships is whole in one district.
    "065": {"townships": {
                "First District": ["Current", "Franklin", "Gladden", "Linn",
                                   "Sinkin", "Spring Creek East", "Texas"],
                "Second District": ["Meramec", "Norman", "Osage", "Short Bend",
                                    "Spring Creek West", "Watkins"]},
            "listed": "2026-10-26"},
    # Lawrence's map (lawrencecountymo.org, a 2024 scan, read 2026-10-23)
    # outlines its Eastern District around six whole townships, and its
    # township and precinct areas match TIGER's 14 townships: Mount Vernon's
    # three precincts all lie west of the line and Aurora's three east of it.
    "109": {"townships": {
                "Eastern District": ["Aurora", "Buck Prairie", "Freistatt", "Ozark",
                                     "Spring River", "Turnback"],
                "Western District": ["Green", "Hoberg", "Lincoln", "Mount Pleasant",
                                     "Mount Vernon", "Pierce", "Red Oak", "Vineyard"]},
            "map": ("https://www.lawrencecountymo.org/_files/ugd/"
                    "e487e4_0038fc0bb16742e8b9dc74b091ced286.pdf"),
            "clerk": "2026-10-23"},
    # Cass County GIS (Lisa Mendpara, PMM, in the Assessor's office) e-mailed
    # this shapefile on 2026-10-23 after the clerk forwarded the request. Its
    # metadata was last synced 2022-04-28, and the county's own district map
    # (sent with it) draws the same two areas: District 2 the northwest,
    # Belton, Raymore and Peculiar, and District 1 the rest. The files are
    # kept as sent and held to their SHA-256 below.
    "037": {"file": "cass-commission-districts/commission", "field": "District",
            "sha256": {
                "shp": "10d69d775098334c8717689fbba58ee6625791120065cbce6bbb73957e4af354",
                "shx": "0df31e0c3cce5f5da1ef99b75552b7ec22b8f8f5208b9268eff4f835075b7328",
                "dbf": "4105dcbdbadef6ccaaf2581f01543fb3a622e6c8e828c93ba19fd5c1b5865e6d",
                "prj": "1e84a19d8fa23d2f23c0cdd5d16cc096abe8ee6235eeb391a139484fbcd35654"},
            "names": {"1": "District 1", "2": "District 2"},
            "sent": "2026-10-23"},
    # Howard County's Assessor (Woody McCutchean) e-mailed this shapefile on
    # 2026-10-26, after the request to the county clerk, with a second one of
    # the county's eight townships. Its two shapes are named Western and
    # Eastern Commissioner's District; the roster prints Western and Eastern
    # District. The files are kept as sent and held to their SHA-256 below.
    # They stop at the Missouri River's bank where the Census county line
    # runs out into the river, so they leave 1.13% of the County card's
    # county outside both, over MAX_GAP. Measured 2026-10-26 against TIGER's
    # areal hydrography (a point query on the Missouri River polygon as the
    # control): of that 13.8 km2, 10.9 km2 is the Missouri River and 2.9 km2
    # is land in strips along it, the largest 1.5 km2 at 38.997, -92.868.
    # That ground is cut by the dividing line carried on into the river
    # (_split_at_dividing_line) and each part goes to the district beside it.
    "089": {"file": "howard-commission-districts/commission", "field": "NAME",
            "sha256": {
                "shp": "5d0aa00a311706e3125bedebb871013be8025e22aa3b3d55bba4b9733a6600e9",
                "shx": "0e15bf1e29d989c0ea0f11adf0fc3e4a593267f06bc8c958cb7e5c4236a8109f",
                "dbf": "171c106565a3eaeb6712170d31a4a6782ae98b2627a240af5e64541efc2c4423",
                "prj": "a537f714b1b3e3e88c85e2673e8e1abbbd35ad3492512617ba3ff82d7de205e7"},
            "names": {"WESTERN COMMISSIONER'S DISTRICT": "Western District",
                      "EASTERN COMMISSIONER'S DISTRICT": "Eastern District"},
            "max_gap": 0.012,
            "sent": "2026-10-26"},
    # Perry's clerk (Jared W. Kutz) answered on 2026-10-23 by pointing to the
    # county's public map at SEMO GIS, whose PerryCo_PublicBase service has a
    # Commissioner Districts layer (COMM_DIST 1 and 2). The roster prints
    # First and Second District.
    "157": {"arcgis": ("https://maps.semogis.com/server/rest/services/Perry_CO/"
                       "PerryCo_PublicBase/MapServer/61"),
            "field": "COMM_DIST",
            "names": {"1": "First District", "2": "Second District"},
            "clerk": "2026-10-23"},
    # Iron and Scott publish a Commissioner District layer on the same SEMO
    # GIS server, each in a service named <County>Co_Districts, found on
    # 2026-10-24 by reading the server's folders (no robots.txt; HTTP 404).
    # No county pointed to these, so no pointedOn is written. Each answers
    # exactly two features under the names the roster prints: Iron's
    # Southern and Western, Scott's FIRST and SECOND. Scott was asked by
    # letter on 2026-10-23, before the layer was found.
    #
    # St. Francois has one too (StFrancoisCo_Districts/MapServer/0, Comm_Dist
    # 1 and 2) and is NOT drawn from it. Measured 2026-10-24, its two
    # districts reach 0.61% of the county outside the Census county line,
    # over MAX_GAP, in strips 40-60 m wide along the north and east edges,
    # where the county's own voting district layer on the same service
    # reaches 0.10%; its features carry 2010 voting district attributes; and
    # its dividing line splits current voting districts (0006 58/42, FR01
    # 68/32, E001 80/20), so which line the county uses now is not settled
    # by the layer. The county was asked by letter on 2026-10-23, and its
    # answer decides it.
    "093": {"arcgis": ("https://maps.semogis.com/server/rest/services/Iron_CO/"
                       "IronCo_Districts/MapServer/5"),
            "field": "COMM_DIST",
            "names": {"Southern": "Southern District", "Western": "Western District"}},
    "201": {"arcgis": ("https://maps.semogis.com/server/rest/services/Scott_CO/"
                       "ScottCo_Districts/MapServer/6"),
            "field": "NAME",
            "names": {"FIRST": "First District", "SECOND": "Second District"}},
    # Saline's clerk (Brittni Allison Burton) answered on 2026-10-23 with the
    # townships and precincts each district holds, and a 2011 map of the
    # line. Every township is whole but Marshall, whose Wards 3 and 4 are in
    # the Northern District and Wards 1 and 2 in the Southern. Salt Fork is
    # not in her list because it votes with Blackwater (the Census's 2020
    # "Blackwater/Salt Fork" precinct), and her map puts it in the Southern
    # District. The Census's 2020 Marshall 1-4 voting districts tile Marshall
    # township, 3 and 4 in its north half, and their line runs as the map's
    # does through the township. Marshall may have redrawn its wards since
    # 2020, which this does not see.
    "195": {"townships": {
                "Northern District": ["Cambridge", "Clay", "Grand Pass", "Miami"],
                "Southern District": ["Arrow Rock", "Blackwater", "Elmwood", "Liberty",
                                      "Salt Fork", "Salt Pond"]},
            "precincts": {"Marshall": {
                "Northern District": ["Marshall 3", "Marshall 4"],
                "Southern District": ["Marshall 1", "Marshall 2"]}},
            "listed": "2026-10-23"},
    # Grundy's county clerk (Courtney Campbell, the county's election
    # authority) answered the letter on 2026-11-25 that no GIS file exists,
    # listed the townships and Trenton wards in each district, and sent a
    # page of a 2026 Mapping Solutions plat book, "Political Townships with
    # Commissioners' Districts", kept out of this repository because it is
    # that publisher's page (SHA-256 ea297fbe1046ac8a95f48338dfc356c6e36bd27b
    # c7bb9e2a56786589cad82b8d). District 1: Taylor, Madison, Jefferson,
    # Jackson and Wilson townships and Trenton Wards 1 and 4; District 2:
    # Washington, Harrison, Franklin, Lincoln, Myers, Liberty and Marion
    # townships and Trenton Wards 2 and 3. The roster prints First and Second
    # District. Trenton township is not in her list because its precincts are
    # the city's four wards: the Census's 2020 Trenton Ward 1-4 voting
    # districts tile Trenton township, and the map's red line crosses it
    # through the city as their line does. Trenton may have redrawn its wards
    # since 2020, which this does not see.
    "079": {"townships": {
                "First District": ["Jackson", "Jefferson", "Madison", "Taylor", "Wilson"],
                "Second District": ["Franklin", "Harrison", "Liberty", "Lincoln", "Marion",
                                    "Myers", "Washington"]},
            "precincts": {"Trenton": {
                "First District": ["Trenton Ward 1", "Trenton Ward 4"],
                "Second District": ["Trenton Ward 2", "Trenton Ward 3"]}},
            "listed": "2026-11-25"},
    # Pettis's clerk (Megan Page) answered the follow-up letter on 2026-12-01
    # that the districts are on the county's Beacon parcel viewer. That site
    # refused this app's reader with a challenge, and in a browser it asks the
    # reader to agree to terms that forbid automated reading, so it was not
    # used. The clerk's own election site posts the same line instead: its
    # County/City Map page (https://pettisclerk.gov/county-city-map, robots.txt
    # allows it) shows two "Townships of Pettis County" maps coloured East and
    # West, kept out of this repository (SHA-256 b025f9ea92fda6281e6b036b681b
    # 07db0b4924db7854da7e9220cfb2c3e19658 and b3aae481239c277ea88ef3b9e8c447
    # 84c3630b10688f94f77d8e8635f7d19a3d). The line runs along township lines
    # but through Sedalia township, which it splits by precinct: Wards 1 and 4
    # and Sedalia West are West, Wards 2 and 3 and Sedalia East are East. The
    # Census's 2020 voting districts of those names cover Sedalia township;
    # the wards reach past it, and 1st Ward 2nd Precinct's part in Cedar
    # township is East on the map, as Cedar is. Sedalia may have redrawn its
    # wards since 2020, which this does not see.
    "159": {"townships": {
                "Eastern District": ["Bowling Green", "Cedar", "Flat Creek", "Heath Creek",
                                     "Lake Creek", "Longwood", "Smithton"],
                "Western District": ["Blackwater", "Dresden", "Elk Fork", "Green Ridge",
                                     "Houstonia", "Hughesville", "La Monte", "Prairie",
                                     "Washington"]},
            "precincts": {"Sedalia": {
                "Eastern District": ["2nd Ward 1st Precinct", "2nd Ward 2nd Precinct",
                                     "2nd Ward 3rd Precinct", "3rd Ward 1st Precinct",
                                     "3rd Ward 2nd Precinct", "3rd Ward 3rd Precinct",
                                     "Sedalia East"],
                "Western District": ["1st Ward 1st Precinct", "1st Ward 2nd Precinct",
                                     "1st Ward 3rd Precinct", "4th Ward 1st Precinct",
                                     "4th Ward 2nd Precinct", "4th Ward 3rd Precinct",
                                     "Sedalia West"]}},
            "map": "https://pettisclerk.gov/county-city-map"},
    # Johnson's Elections Office (Jennifer Pyle) e-mailed, on 2026-12-01 after
    # the follow-up letter, a scanned county map shading the Western District
    # purple and labelling the rest East (kept out of this repository; SHA-256
    # caafc4276794db5fc53e10cb809075d658ac6e53f525a2c9ed46a66dbf9ade05). The
    # map's frame cuts off the county's edges, so it was lined up with TIGER
    # by fitting its purple edge to the line below (scan vs that line: 98.6% of
    # purple and 98.3% of the rest on their side, the misses in strips along
    # the edge where the scan is stretched). The line runs along township
    # lines but through Warrensburg township, where it follows the Census's
    # 2020 precinct line between Warrensburg Northwest and Southwest (West) and
    # Northeast and Southeast No. 1 and 2 (East) north and south of the city.
    # The map leaves the city itself uncoloured, so inside Warrensburg the line
    # is that precinct line, not read off the map. Warrensburg may have
    # redrawn its precincts since 2020, which this does not see.
    "101": {"townships": {
                "Eastern District": ["Grover", "Hazel Hill", "Jefferson", "Montserrat",
                                     "Post Oak", "Simpson", "Washington"],
                "Western District": ["Centerview", "Chilhowee", "Columbus", "Jackson",
                                     "Kingsville", "Madison", "Rose Hill"]},
            "precincts": {"Warrensburg": {
                "Eastern District": ["Warrensburg Northeast",
                                     "Warrensburg Southeast No. 1",
                                     "Warrensburg Southeast No. 2"],
                "Western District": ["Warrensburg Northwest",
                                     "Warrensburg Southwest"]}},
            "sent": "2026-12-01"},
    # Stoddard's clerk's office (Courtney Aslin, Election Supervisor) answered
    # the follow-up letter on 2026-12-01 that the county keeps no district map
    # because "the associate commissioner boundaries are determined by the
    # township boundaries", and listed them: District I is Castor, Duck Creek,
    # New Lisbon, Pike and Richland townships, District II Liberty and Elk,
    # each with the special road districts inside it. The roster prints First
    # and Second District. She sent the county 911 office's 2026 township and
    # special road district map (kept out of this repository; SHA-256
    # 4537925265a2a52d533b6652b34fc8680aa68e881a9822ccc61e56f5ec6eccd2). Lined
    # up with TIGER's county outline (median 50 m off), each township's colour
    # falls at least 99.8% inside TIGER's township of that name, and each road
    # district inside one township: Bluff in Castor, Crowder Zeta in Pike,
    # Dudley in Duck Creek, Essex and Gray Ridge in Richland, Lavalle in Elk.
    "207": {"townships": {
                "First District": ["Castor", "Duck Creek", "New Lisbon", "Pike", "Richland"],
                "Second District": ["Elk", "Liberty"]},
            "listed": "2026-12-01"},
    # Newton's county clerk (Tami Owens) answered the follow-up letter on
    # 2026-12-01 with a one-page list headed COMMISSION (kept out of this
    # repository as the county's own record; SHA-256 505e886f45e54399f452f7
    # 921a669a2e2c6b50ce17793382e385f39c57cdf2ed) and wrote that maps "will
    # come from the Assessor's Office". The list puts 12 precincts under
    # District #1 and 11 under District #2, and they are the Census Bureau's
    # 23 voting districts of 2020 for the county, name for name (the list
    # prints "E. Neosho", "W. Neosho" and "Neosho #3" where the Census prints
    # East Neosho, West Neosho and Neosho No. 3). Newton's townships do not
    # govern and their lines do not follow the precincts, so the districts
    # are drawn from the precincts alone. Each district is one piece. The
    # roster prints First and Second District.
    # A handwritten note on the page reads "Crowder District / #2 - everything
    # except / #1 - Stella, Fairview". The clerk wrote on 2026-12-01 that it
    # "pertains to precincts that are in Crowder College Board of Trustees"
    # and has nothing to do with the commission districts, so it is not
    # drawn, and Crowder precinct is drawn whole in the Second District, as
    # typed.
    # Dallas's county office answered the follow-up letter on 2026-12-01 that
    # the county has no map of the line, and listed the precincts of each
    # commissioner: North is Lincoln, Sherman, Grant, Miller, Jasper and North
    # Benton, South is Sheridan, Washington, Wilson, Jackson and South Benton.
    # It wrote: "The line will not be exact as their line is slightly
    # different but it will give you a good idea." So the line is drawn from
    # the precincts and marked approximate, and the card says so. The 11 are
    # the Census Bureau's 11 voting districts of 2020 for the county (the
    # Census prints Benton North and Benton South). It also sent a screenshot
    # of the county's precinct map (kept out of this repository; SHA-256
    # e4925e6e898074382dd8cf1cb89ddce69cb7583374e9743310e29a8e40357836): lined
    # up with TIGER's county outline, each of its 11 labels falls inside the
    # 2020 voting district of that name, and 97.9% of its coloured pixels have
    # the colour of a precinct in the same district as the 2020 voting district
    # under them. The roster prints Northern and Southern District.
    # Caldwell's county clerk (Jamy Aubrey) answered the 18 November follow-up
    # on 2026-11-19 with a map of the county's twelve townships in two colours
    # and no title or legend (kept out of this repository; SHA-256 7587b03cd4
    # 16284b2eca1943135c9a962b51b16a31ee6ef30bbe7978033a76ee): blue Kidder,
    # Hamilton, Mirabile, Kingston and Rockford in the west, tan the other
    # seven in the east, and the split runs along township lines only. The
    # roster prints Eastern and Western District, and the clerk wrote on
    # 2026-12-03 that the blue western half is the Western District and the
    # tan half the Eastern. Lined up with TIGER's county outline, 98.6% of the
    # coloured area falls in a township of the colour's side.
    "025": {"townships": {
                "Eastern District": ["Breckenridge", "Davis", "Fairview", "Gomer", "Grant",
                                     "Lincoln", "New York"],
                "Western District": ["Hamilton", "Kidder", "Kingston", "Mirabile", "Rockford"]},
            "sent": "2026-11-19"},
    # Pemiscot's county clerk (Pam Treece) answered the follow-up letter on
    # 2026-12-01: "We have an Associate Commissioner for District 1, and
    # Associate Commissioner for District 2", with a spreadsheet listing each
    # district's precincts (created 2012, last saved 2014; kept out of this
    # repository, SHA-256 3de5f22ccdcb38c29f275b58843b65d577423f423d7e0268b8
    # 07616016d5a98b). Its 20 names are the Census Bureau's 20 voting districts
    # of 2020 for the county (the list prints "Hayti 1 & 2", "Hayti Heights",
    # "Steele" and "Caruthersville 1, 2, 3 & 4", which the Census draws as
    # Hayti 1 and Hayti 2, Hayti Heights 1,2,3, Steele 1,2,Rural and one
    # Caruthersville). The precincts put every one of TIGER's 12 townships
    # whole in one district (Braggadocio, Butler, Concord, Godair, Hayti,
    # Little River and Pascola in District 1), as RSMo 49.010 asks. The roster
    # prints First and Second District.
    "155": {"precincts": {
                "First District": ["Bragg City", "Braggadocio", "Butler", "Concord", "Deering",
                                   "Godair", "Hayti 1", "Hayti 2", "Hayti Heights 1,2,3",
                                   "Homestown", "Pascola", "Wardell"],
                "Second District": ["Caruthersville", "Cooter", "Cottonwood", "Holland",
                                    "McCarty", "Steele 1,2,Rural", "Tyler", "Virginia"]},
            "listed": "2026-12-01"},
    # Callaway's county clerk (Ronda Miller) forwarded, on 2026-12-01, two
    # shapefiles from the county's GIS Specialist, one per district, exported
    # that day from the county's Commissioner District layer and named EASTERN
    # DISTRICT and WESTERN DISTRICT. Each file's one record carries only the
    # county's own fields (its name, 2020 people and area), so the file's name
    # is the district's. The roster prints Eastern and Western District. The
    # .shp, .shx, .dbf and .prj are kept as sent, renamed eastern.* and
    # western.*, and held to their SHA-256 below.
    # Pike's Elections Clerk (Stacey Johnson) e-mailed, on 2026-12-02, two
    # scanned pages of the county's map (kept out of this repository, SHA-256
    # cd65f938afff53e12ea17c1a0729c0f874f176e14141413aa074d25929de8f72): the
    # first colours the Western District red and the Eastern District green,
    # and the second lays the county's ten townships over it. The line runs
    # along township lines only. Lined up with TIGER's county outline, 100.0%
    # of the first page's coloured area falls in a township of the colour's
    # side (99.9% to 100% per township). A precinct map sent with it (dated
    # 2018, SHA-256 e0faa8693e29e88eda0645b3b2c4efafe96901797f4c0ab12598c23eb789daa7)
    # letters the precincts inside the same ten townships. The roster prints
    # Eastern and Western District.
    "163": {"townships": {
                "Eastern District": ["Buffalo", "Calumet", "Prairieville", "Salt River"],
                "Western District": ["Ashley", "Cuivre", "Hartford", "Indian", "Peno",
                                     "Spencer"]},
            "sent": "2026-12-02"},
    # Washington's county clerk's office (Courtney Robinson, election clerk)
    # answered the follow-up letter on 2026-12-02 by pointing to the county's
    # Voting & Political District Map at SEMO GIS, whose Commissioner District
    # layer is this one (named CommissDistrict, DistNumber 1 and 2). The map
    # service's copyright reads "Washington County Clerk" and its description
    # "Temporary service for approval". The roster prints First and Second
    # District.
    "221": {"arcgis": ("https://maps.semogis.com/server/rest/services/Washington_CO/"
                       "WashingtonCo_Districts/MapServer/4"),
            "field": "DistNumber",
            "names": {"1": "First District", "2": "Second District"},
            "clerk": "2026-12-02"},
    # Morgan's Voter Registration/Elections office (Lynnda Meeker) e-mailed,
    # on 2026-12-02 after the follow-up letter, one scanned page: a 2025
    # Mapping Solutions township plat (that publisher's page, kept out of this
    # repository; SHA-256 4abecc20a8d68950b91abd24cc99e10d5d16a545bd7e19c25d9b1e1efe45de3d)
    # with a dashed red line between the WESTERN and EASTERN DISTRICT drawn on
    # it, and pointed to the Assessor for a more detailed map. Lined up with
    # TIGER's county outline (0.15% of the page's coloured county falls outside
    # it, about 20 m to a pixel), the line runs along township lines but
    # through Osage township: every Census 2020 block of Buffalo, Haw Creek and
    # Richland lies west of it and every block of Mill Creek and Moreau east
    # (one empty sliver block apart). In Osage it runs along the 2020 precinct
    # line between Laurie (west) and Gravois Mills and Indian Creek (east):
    # 454 of Osage's 460 blocks lie on their precinct's side of the red line,
    # and the other 6 (36 people) are blocks the line crosses. So Osage is
    # split by those precincts, which may have been redrawn since 2020. The
    # roster prints Eastern and Western District.
    "141": {"townships": {
                "Eastern District": ["Mill Creek", "Moreau"],
                "Western District": ["Buffalo", "Haw Creek", "Richland"]},
            "precincts": {"Osage": {
                "Eastern District": ["Gravois Mills", "Indian Creek"],
                "Western District": ["Laurie"]}},
            "sent": "2026-12-02"},
    # Osage's clerk (Brooke Dudenhoeffer) e-mailed, on 2026-11-19, one scanned
    # page of a 2026 Mapping Solutions plat book, "Political Townships with
    # Commissioners' Districts Map" (that publisher's page, kept out of this
    # repository; SHA-256 f4fb0538ce2b3803e549d8963907fccbcced68defee4af26518594fc4937f848),
    # and wrote on 2026-12-02 that its blue line down the middle of the county
    # marks the districts, East and West; the page prints Commissioner District
    # #2 under the west half and #1 under the east. Lined up with TIGER's
    # county outline (1.2% of the page's coloured county falls outside it,
    # about 22 m to a pixel), the line is straight and lies on the range line
    # between Ranges 8 and 9 West that the page marks at its foot: within a
    # pixel of TIGER's Linn-Benton and Linn-Crawford township lines, then on
    # straight through Washington township to the south county line (the
    # line's pixels there lie a median 2 to 26 m from the township line
    # carried on). It splits Washington and two of its 2020 precincts
    # (Rich Fountain and Freeburg), and the Census blocks there do not follow
    # it (10 blocks lose more than a fifth of their area to the other side),
    # so Washington is cut along the line itself, carried on from those two
    # township lines (split_by_line). The roster prints Eastern and Western
    # District.
    "151": {"townships": {
                "Eastern District": ["Benton", "Crawford", "Jefferson"],
                "Western District": ["Jackson", "Linn"]},
            "line": {"Washington": {
                "along": [["Linn", "Benton"], ["Linn", "Crawford"]],
                "west": "Western District", "east": "Eastern District"}},
            "sent": "2026-11-19"},
    # Moniteau's clerk (Roberta Elliott) e-mailed, on 2026-12-04 after the
    # follow-up letter, a screenshot of a county map titled "Road Districts"
    # (kept out of this repository; SHA-256 e1154a6293cea9d2e6a798747c14379734e2f5dc50f6b165ee1efd92666fa72a)
    # and wrote that its purple is the South or Second District and its green
    # the North or First District; she pointed to the Assessor's office if
    # that would not do. Lined up with TIGER's county outline (0.18% of the
    # map's coloured county falls outside it, about 80 m to a pixel), the
    # colours fall along township lines: Linn's coloured pixels are 100% green
    # and Walker's 99.4%, and Burris Fork's, Harrison's, Moreau's, Pilot
    # Grove's and Willow Fork's at least 98.5% purple. Of the 1,124 Census
    # 2020 blocks with at least 10 coloured pixels, 1,114 lie on their
    # township's side; the other 10 (1.41 km2, 12 people) lie along the
    # creek that Walker's southern township line follows, where the map's
    # colours follow property lines instead, most of them in one empty block
    # of Pilot Grove (0.86 km2) south of the creek below California. The
    # statute has a county draw its districts without dividing townships, so
    # they are drawn from whole townships. The roster prints First and Second
    # District.
    "135": {"townships": {
                "First District": ["Linn", "Walker"],
                "Second District": ["Burris Fork", "Harrison", "Moreau", "Pilot Grove",
                                    "Willow Fork"]},
            "sent": "2026-12-04"},
    # Adair's clerk's office (Deputy Clerk Tammy Miller) e-mailed, on
    # 2026-12-07 after the follow-up letter, a PDF of the county's map of the
    # commission district lines adopted in 2023, "Adair County, Missouri,
    # Voting Districts-Kirksville" (exported 2023-11-28, marked effective
    # 1/1/2024; kept out of this repository, SHA-256 5dacde439729ae5fc49c835cb
    # 3401605d60c267d49c0f198aa21e9daa2b71b93), and wrote that the county has
    # no GIS or shapefile. The map labels the east part of Kirksville District
    # 1 and the rest of the county District 2; its dashed orange line runs
    # along the lines of Kirksville's current voting precincts and the city
    # limits and splits precinct KV2 along South 1st Street. Those precincts
    # are newer than the Census Bureau's 2020 voting districts, so neither
    # townships nor 2020 voting districts draw it. The PDF draws the line as a
    # path, not a picture, so the path was read from the file and carried onto
    # the Census map by lining up the map's street centrelines with the Census
    # Bureau's roads (median 3.6 m in Web Mercator), and each of the county's
    # 1,511 2020 census blocks put on its side: the TRACED file, whose
    # "method" says how. Every block the map shades KV1 or Rural Benton is in
    # the Second District and every block it shades KV3, KV4 or Truman State
    # University in the First, and the 2020 populations are 12,796 and 12,518.
    # The Missouri Roster names the seats First and Second District.
    "001": {"traced": "adair-commission-blocks.json", "sent": "2026-12-07", "fromFile": True},
    # Greene's GIS office (Anthony Gifford) e-mailed, on 2026-12-03 after the
    # follow-up letter, a one-page map from ArcMap, "Commission District's in
    # Greene County" (kept out of this repository; SHA-256 72e7fe9218ee1d2ad98b0f
    # ca48057c793644cdf3e6b8ac7b17d346dfbcf52a0e): District 1 west and District 2
    # east, a red line along precinct lines with each precinct named. The
    # county's own precinct layer, the one the sample ballot map its election
    # website links to reads (and mo-precincts.json draws), carries a
    # commission field on each of its 464 records: 52 of its 118 precincts in
    # 1 and 66 in 2, no precinct in both. Read off the PDF's own drawing (the
    # red line and the blue precinct labels), every one of the 118 labels lies
    # on the side of the line the field records. The roster prints First and
    # Second District.
    "077": {"ballot": ("https://services6.arcgis.com/E1lZOgrJSlHhpKQQ/arcgis/rest/services/"
                       "FebSampleBallot/FeatureServer/1"),
            "layer": "Voter District Outlines",
            "field": "commission",
            "names": {"1": "First District", "2": "Second District"},
            "sent": "2026-12-03"},
    "027": {"files": {"Eastern District": "callaway-commission-districts/eastern",
                      "Western District": "callaway-commission-districts/western"},
            "sha256": {
                "Eastern District": {
                    "shp": "b8323e03ce2a96ee0b7e4d0e3ad42adb7100d773343c87a0ebec72d10339af34",
                    "shx": "df0d860118045cbaa1c53524a906db0406a65086e9e55d60a40ab3e1286af242",
                    "dbf": "7d7ee666f47503a80781da54d22c8849254cbdbc7a83a17f6e02d359b645d63d",
                    "prj": "2cb3df10960dd1fbed52369195c67be1af9b6a09d0764cc47f1a1930e4f7a52d"},
                "Western District": {
                    "shp": "103bd2f00cdeed7fe5e844ba3046912a1ad2f1efee3117529a96f7c065101301",
                    "shx": "1a9e988beff3505f35f46a8deb88eb990ee4f58706dc6e2aa3300c02aab9cb7f",
                    "dbf": "2a642c7da37d7a677391cbcb4ef0fc13cab613b5e1db0c69c737a6198a7a82ac",
                    "prj": "2cb3df10960dd1fbed52369195c67be1af9b6a09d0764cc47f1a1930e4f7a52d"}},
            "names": {"Eastern District": "Eastern District",
                      "Western District": "Western District"},
            "sent": "2026-12-01"},
    "059": {"precincts": {
                "Northern District": ["Benton North", "Grant", "Jasper", "Lincoln", "Miller",
                                      "Sherman"],
                "Southern District": ["Benton South", "Jackson", "Sheridan", "Washington",
                                      "Wilson"]},
            "listed": "2026-12-01", "approximate": True},
    "145": {"precincts": {
                "First District": ["Diamond", "Granby", "Hornet", "Newtonia", "Reding",
                                   "Ritchey", "Staples East", "Staples West", "Staples #21",
                                   "Staples #27", "Thurman", "Wentworth"],
                "Second District": ["Crowder", "East Neosho", "Fairview", "Neosho #1",
                                    "Neosho #2", "Neosho No. 3", "Neosho #4", "Seneca",
                                    "Stella", "West Neosho", "Westview"]},
            "listed": "2026-12-01"},
    # Wayne's clerk's office answered on 2026-10-26 with a map of the county's
    # ten townships (a 2014 Mapping Solutions plat page, kept out of this
    # repository because it is that firm's work; SHA-256 5e415b83d49c7409ba
    # b8a601be7614756a688c69e7e2a64b2461ed53f5aba493) and a red line it says
    # "indicates the Eastern and Western boundaries or our Road
    # Commissioners". The line runs along township lines only: Benton, Mill
    # Spring, Williams and Black River lie west of it and the other six east,
    # and the ten match TIGER's ten.
    "223": {"townships": {
                "Eastern District": ["Cedar Creek", "Cowan", "Jefferson", "Logan",
                                     "Lost Creek", "St. Francois"],
                "Western District": ["Benton", "Black River", "Mill Spring", "Williams"]},
            "sent": "2026-10-26"},
    # Ste. Genevieve's clerk's office e-mailed, on 2026-10-27, a scanned page
    # of the county's township and commissioner district map (marked
    # "Copyright Ste. Genevieve County, MO", so not kept here; SHA-256
    # 4c27e9eb3feab65c819286d1b717f33822e9688be13b255641ecbf07a25cfc8e) and its
    # polling place list. The line cuts through Ste. Genevieve and Union
    # townships and splits five of its twelve precincts (Chestnut Ridge,
    # Community Center, North, South and Zell), so neither townships nor the
    # Census's 2020 voting districts draw it. On Adam's word of 2026-10-27 it
    # was traced by hand from the scan, which was first lined up with the
    # Census Bureau's county and township lines, and each of the county's 888
    # 2020 census blocks put on its side of the line: the list is the TRACED
    # file, whose "method" says how. Two stretches of the line are hidden
    # under printed labels and were joined straight across, so near the line,
    # most of all in the city of Ste. Genevieve, a block can be on the wrong
    # side; the card says so. The trace agrees with the clerk's list: the
    # seven precincts it puts whole in one district are whole there, and the
    # 2020 populations are 9,427 and 9,052.
    "186": {"traced": "ste-genevieve-commission-blocks.json", "sent": "2026-10-27"},
    # Bollinger's clerk's office e-mailed, on 2026-11-18, a page of a 2026
    # Mapping Solutions plat book, "Political Townships and Commissioners'
    # Districts Map", kept out of this repository because it is that
    # publisher's page (SHA-256 65f3c03ed047c5e84d4d31ddd35f081f8584fd9cf394e6
    # 193e789b20b8cadfe4). Its blue line puts Union, Whitewater, Crooked Creek
    # and Scopus townships in the 2nd Commissioner's District and Filmore,
    # Liberty and Wayne in the 1st, and splits Lorance township through
    # Marble Hill, so the line was traced from the page in Lorance and each of
    # the county's 927 2020 census blocks put on its side: the TRACED file,
    # whose "method" says how. The Missouri Roster names the seats First and
    # Second District.
    "017": {"traced": "bollinger-commission-blocks.json", "sent": "2026-11-18"},
    # Lewis's clerk's office e-mailed, on 2026-11-18, a page of a Mapping
    # Solutions plat book with the line between the two districts drawn on
    # it, kept out of this repository because it is that publisher's page
    # (SHA-256 e68da9ede9c3374cb52163a3b905c779ae3ce17d7101af2c409c07ef4ea4f6f7).
    # The line runs along township lines only: Reddish, Lyon, Dickerson and
    # Canton townships in the Northern District and La Belle, Salem, Highland
    # and Union in the Southern. The eight match TIGER's eight.
    "111": {"townships": {
                "Northern District": ["Canton", "Dickerson", "Lyon", "Reddish"],
                "Southern District": ["Highland", "La Belle", "Salem", "Union"]},
            "sent": "2026-11-18"},
    # Cedar's county clerk's voter registration office (the clerk is the
    # county's election authority) answered the letter on 2026-11-23 with the
    # Assessor's office's copy of the county's "Political Townships of Cedar
    # County" map (marked "Copyright Cedar County, MO", so not kept here;
    # SHA-256 80c95c75b8c3c0593181c376ddcb32f3ff7489f0260c4d0bf4393f491afe6501)
    # with a red line drawn on it, marked Northern and Southern Commission.
    # The same office wrote that day: "The Associate commissioners boundaries
    # are the off set through the middle of the map", and that it had
    # combined the Washington and Jefferson precincts, Madison and North Linn,
    # and Box and Cedar. The map's typed labels put Washington north of the
    # line and Washington-Jefferson south of it, so the combined precinct may
    # lie on both sides; the line is drawn as the map draws it, and the card
    # says it is not checked against election records. The line runs along
    # township lines only: Box, Cedar and
    # Washington north of it, Benton, Jefferson, Linn and Madison south of
    # it, and the seven match TIGER's seven. Measured 2026-11-24 by lining
    # the scan up with TIGER's county corners (an affine fit, eight corners,
    # 104-291 m residuals): every red pixel inside the county lies within
    # 456 m of TIGER's line between those townships (median 150 m), the
    # line's step around Jefferson township included.
    "039": {"townships": {
                "Northern District": ["Box", "Cedar", "Washington"],
                "Southern District": ["Benton", "Jefferson", "Linn", "Madison"]},
            "sent": "2026-11-23"},
    # Livingston's clerk's office e-mailed, on 2026-10-26, a map of the
    # county's townships headed by its two commissioner districts, kept out
    # of this repository as the county's own record (SHA-256 18dd3a44de19
    # 68bcaa6742e2d91e305413220300e47d2c099dbf15158fc37901). A red line marked
    # Western and Eastern Commissioner District runs along township lines
    # only: Jackson, Cream Ridge, Sampsel, Mooresville, Green, Monroe and Blue
    # Mound townships west of it, and Medicine, Rich Hill, Wheeling,
    # Chillicothe, Fairview and Grand River east of it. The 13 match TIGER's
    # 13. The Eastern District holds Chillicothe and most of the county's
    # people (11,975 to 2,582 in 2020); Chillicothe township alone holds more
    # than half the county, so no line along whole townships divides it
    # evenly. The county's own website says the same: its Commissioner page
    # (livingstoncountymo.gov/commissioner, whose people list the page loads
    # from the site's own feed, read 2026-11-18 after its robots.txt answered
    # 404) says the Eastern District Commissioner "is elected by and
    # represents the following townships: Chillicothe, Fairview, Grand River,
    # Medicine, Rich Hill, and Wheeling".
    "117": {"townships": {
                "Eastern District": ["Chillicothe", "Fairview", "Grand River", "Medicine",
                                     "Rich Hill", "Wheeling"],
                "Western District": ["Blue Mound", "Cream Ridge", "Green", "Jackson",
                                     "Monroe", "Mooresville", "Sampsel"]},
            "sent": "2026-10-26"},
    # St. Clair's clerk's office answered on 2026-10-28 with a screenshot of
    # the county's map viewer, named "North&South Districts", kept out of
    # this repository because it is the county's image (SHA-256
    # fa7f73104c385237d1df900113dcf13291a42f05cc9b501de405220d5fb6b523).
    # It highlights eight political townships, listed beside the map as
    # Center, Monegaw, Osage, Chalk Level, Taber, Appleton, Butler and
    # Jackson, which are the county's northern half; the e-mail does not
    # say which district they are, so they are read as the Northern
    # District from the file's name and where they lie, and the other eight
    # as the Southern. The sixteen match TIGER's sixteen.
    "185": {"townships": {
                "Northern District": ["Appleton", "Butler", "Center", "Chalk Level",
                                      "Jackson", "Monegaw", "Osage", "Taber"],
                "Southern District": ["Collins", "Dallas", "Doyal", "Osceola", "Polk",
                                      "Roscoe", "Speedwell", "Washington"]},
            "sent": "2026-10-28"},
    # Douglas's clerk (Karry Davis) e-mailed on 2026-10-30 "Douglas County
    # Commissioner District Map.pdf", a page of a 2025 Mapping Solutions plat
    # book with a red line drawn on it, kept out of this repository because
    # it is that publisher's page (SHA-256 da5c0ceb9a6658487cd88c33de4cceb4
    # 655b2355220906523e54260b04db0cec). The line runs along township lines
    # only, with Findley, Benton, Lincoln, Washington, Spencer and Buchanan
    # west of it, marked "Political District #1", and the other seventeen
    # townships east of it, marked "Political District #2". The 23 match
    # TIGER's 23, and the Missouri Roster names the seats District 1 and 2.
    "067": {"townships": {
                "District 1": ["Benton", "Buchanan", "Findley", "Lincoln", "Spencer",
                               "Washington"],
                "District 2": ["Boone", "Brown", "Brush Creek", "Bryan", "Campbell",
                               "Cass", "Champion", "Clay", "Clinton", "Jackson",
                               "McKinley", "McMurtrey", "Miller", "Richland",
                               "Spring Creek", "Walls", "Wood"]},
            "sent": "2026-10-30"},
    # Linn's clerk (Suzan Stephenson) e-mailed on 2026-10-30 a scanned map,
    # "Political Townships with Commissioners' Districts", kept out of this
    # repository as the county's own record (SHA-256 81593a4b380c2cff64e2ef25
    # 48c5a9c9bcb01aa5a5b732edd53aa20ef5deadb9). It shades the edge of the
    # 1st District green, around Brookfield, Grantsville, Jefferson and
    # Yellow Creek townships, and of the 2nd District blue, around the other
    # ten. It prints Benton and Marceline townships in two parts each (a
    # township road district and a special road district), both parts in the
    # 2nd District, so the 14 match TIGER's 14, and the Missouri Roster names
    # the seats District 1 and 2.
    "115": {"townships": {
                "District 1": ["Brookfield", "Grantsville", "Jefferson", "Yellow Creek"],
                "District 2": ["Baker", "Benton", "Bucklin", "Clay", "Enterprise",
                               "Jackson", "Locust Creek", "Marceline", "North Salem",
                               "Parson Creek"]},
            "sent": "2026-10-30"},
    # Audrain's clerk (Lisa Smith) e-mailed on 2026-10-28 a report listing
    # each precinct and the commission district it votes in, kept out of this
    # repository as the county's own record (SHA-256 6567503db4cfa37164c5c8d6
    # 4b3dc99ae19f13c87e9ce8ac2f3cf75a86e719b2). It splits two precincts, and
    # she answered the same day where: in Mexico 3 "Jefferson St, Mexico is
    # the dividing line", east side Eastern and west side Western, and in
    # Community "Salt River Township is Western District and Prairie Township
    # is Eastern District, Route ZZ is the dividing line". The BLOCKS file
    # puts each 2020 census block in its 2020 voting district's district, and
    # its "method" says how the two split precincts were divided. On Adam's
    # word of 2026-10-28, the one Community block east of Route ZZ (12
    # people) is Eastern, which was read from where the road runs and not
    # from the clerk.
    "007": {"blocks": "audrain-commission-blocks.json", "listed": "2026-10-28"},
    # New Madrid's interim county clerk (Nathanial Bock) answered on 2026-10-29
    # that the county's website's maps page "click through to 'District
    # Boundaries' ... contains PDF maps of both the voting precincts and
    # Commissioner districts". Its "Commissioner Districts (May 2022)" PDF is
    # a map of the Census Bureau's 2020 blocks by district, which the page
    # credits to Surveying And Mapping, LLC with all rights reserved, so it is
    # not kept here (SHA-256 7e1a2e2be4b7794ae2a3fa65518efe556dfc13fdb7fb7ee
    # 81dc6184ee546908f). Its district outlines are vector lines, read out of
    # the PDF and lined up with the county's blocks; the POSTED file puts each
    # block in the district holding most of it, and its "method" says how. The
    # map prints 9,429 people in District 1 and 7,005 in District 2, and the
    # blocks add up to the same.
    # Cape Girardeau's clerk (Kara Clark Summers) answered on 2026-10-30:
    # "Commission District 1 includes the City of Jackson and all of the
    # Unincorporated areas of the County. Commission District 2 includes the
    # City of Cape Girardeau and all annexed areas of the City of Cape
    # Girardeau." Her precinct lists put every precinct outside the City of
    # Cape Girardeau in District 1, the precincts of Delta, Oak Ridge,
    # Pocahontas, Whitewater and Gordonville among them, and the county's
    # posted map (Commission-Districts.pdf, May 2024, SHA-256 7c04b421...8847)
    # draws District 2 as the city alone, with the part of Scott City inside
    # the county in District 1. So the Second District is the City of Cape
    # Girardeau as the county's own city-limits layer at SEMO GIS draws it
    # (CapeCo_PublicBase/MapServer/0, Corp_Limit), and the First District is
    # the rest of the county. The roster prints First and Second District.
    "031": {"city": ("https://maps.semogis.com/server/rest/services/CapeGirardeau_CO/"
                     "CapeCo_PublicBase/MapServer/0", "CITY OF CAPE GIRARDEAU"),
            "cityName": "Cape Girardeau", "inside": "Second District",
            "outside": "First District", "described": "2026-10-30"},
    "143": {"posted": "new-madrid-commission-blocks.json", "clerk": "2026-10-29"},
    "113": {"viewer": ("phelpsgis", "Lincoln_County_MO", "1", "35"),
            "names": {"DISTRICT I": "First District", "DISTRICT II": "Second District"}},
    # Lafayette's county clerk (Jessica White) answered the follow-up letter on
    # the evening of 2026-11-30 that the county's public GIS site has the
    # lines: "In this instance Commissioner District is what you would select".
    "107": {"viewer": ("lafayettegis", "Lafayette_County_MO", "3", "51"),
            "names": {"NORTHERN COMMISSIONER DISTRICT": "Northern District",
                      "SOUTHERN COMMISSIONER DISTRICT": "Southern District"},
            "clerk": "2026-11-30"},
    "119": {"viewer": ("christiangis", "McDonald_County_MO", "2", "35"), "field": "district_n",
            "names": {"EASTERN COMMISSIONER DISTRICT": "Eastern District",
                      "WESTERN COMMISSIONER DISTRICT": "Western District"}},
    "125": {"viewer": ("phelpsgis", "Maries_County_MO", "3", "40"),
            "names": {"EAST COMMISSIONER DISTRICT": "Eastern District",
                      "WEST COMMISSIONER DISTRICT": "Western District"}},
    "127": {"viewer": ("phelpsgis", "Marion_County_MO_Public", "12", "40"),
            "names": {"EASTERN COMMISSIONER'S DISTRICT": "Eastern District",
                      "WESTERN COMMISSIONER'S DISTRICT": "Western District"}},
    "131": {"viewer": ("phelpsgis", "Miller_County_MO", "2", "28"), "field": "Name",
            "names": {"1st Commissioners District": "First District",
                      "2nd Commissioners District": "Second District"}},
    "161": {"viewer": ("phelpsgis", "Phelps_County_MO_Public", "8", "78"),
            "names": {"DISTRICT 1": "District 1", "DISTRICT 2": "District 2"}},
    "167": {"viewer": ("christiangis", "Polk_County_MO", "1", "51"),
            "names": {"NORTH": "Northern District", "SOUTH": "Southern District"}},
    "169": {"viewer": ("christiangis", "Pulaski_County_MO", "1", "44"),
            "names": {"EASTERN": "Eastern District", "WESTERN": "Western District"}},
    "173": {"viewer": ("christiangis", "Ralls_County_MO", "3", "44"),
            "names": {"EASTERN COMMISSIONER DISTRICT": "Eastern District",
                      "WESTERN COMMISSIONER DISTRICT": "Western District"}},
    "177": {"viewer": ("christiangis", "Ray_County_MO", "11", "61"),
            "names": {"EASTERN DISTRICT": "Eastern District",
                      "WESTERN DISTRICT": "Western District"}},
    "217": {"viewer": ("phelpsgis", "Vernon_County_MO", "2", "38"),
            "names": {"NORTH": "Northern District", "SOUTH": "Southern District"}},
    "219": {"viewer": ("christiangis", "Warren_County_MO", "3", "44"),
            "names": {"District 1": "District 1", "District 2": "District 2"}},
}

# The source's two districts must cover the County card's county to within
# MAX_GAP of its area, reach outside it by no more than MAX_GAP, and overlap
# each other by no more than MAX_OVERLAP. Measured 2026-10-23 the worst gap
# was 0.19% (Camden, along the Lake of the Ozarks shore) and the worst
# overlap 0.001% (Phelps).
MAX_GAP = 0.005
MAX_OVERLAP = 0.0005
SIMPLIFY_M = 5.0
FIDELITY_MAX_M = 8.0
# How far a township line carried on across a township (split_by_line) may
# stray from straight: Osage's Linn-Benton and Linn-Crawford lines lie within
# 25.3 m of one line (measured 2026-12-03), one pixel of the county's page.
LINE_STRAIGHT_M = 40.0
# A county line drawn by the County card and the line between the districts
# meet; within this distance of a county line the witness does not count a
# disagreement (the two files are rounded to 6 decimals on their own).
EDGE_M = 2.0
WITNESS_SAMPLES = 2000
CRS_EQUAL_AREA = "EPSG:5070"  # NAD83 / Conus Albers, metres
UA = UA_HEADERS_ROSTER_BOT["User-Agent"]


# ---------- fetching (build only) ----------

def _get(url, params=None, binary=False):
    import requests  # noqa: PLC0415 (only the build path needs it)
    require_robots_once(url, UA, headers=UA_HEADERS_ROSTER_BOT,
                        label="mo-build-commission-districts")
    # A reset connection is retried twice; an HTTP error status is not.
    for attempt in range(3):
        try:
            resp = requests.get(url, params=params, headers=UA_HEADERS_ROSTER_BOT, timeout=120)
            break
        except (requests.ConnectionError, requests.Timeout):
            if attempt == 2:
                raise
            time.sleep(4 * (attempt + 1))
    resp.raise_for_status()
    if binary:
        return resp.content
    data = resp.json()
    if isinstance(data, dict) and data.get("error"):
        # An API error is not an empty answer: never read a default here.
        raise RuntimeError("%s answered an error: %r" % (url, data["error"]))
    return data


def _layer_named(site_map, ms, layer_id):
    """The name the viewer's own map gives the layer, so a renumbered layer
    is caught rather than read as commission districts."""
    for svc in site_map.get("mapServices") or []:
        if str(svc.get("id")) != str(ms):
            continue
        stack = list(svc.get("layers") or [])
        while stack:
            lay = stack.pop()
            if str(lay.get("id")) == str(layer_id):
                return lay.get("name") or lay.get("displayName")
            stack.extend(lay.get("layers") or [])
    return None


def _esri_rings_to_shape(rings):
    """ArcGIS rings to one shapely geometry. An outer ring winds clockwise
    and a hole counter-clockwise (shapefiles share the rule)."""
    from shapely.geometry import LinearRing, Polygon  # noqa: PLC0415
    from shapely.ops import unary_union  # noqa: PLC0415
    outers, holes = [], []
    for r in rings:
        if len(r) < 4:
            continue
        (holes if LinearRing(r).is_ccw else outers).append(Polygon(r))
    polys = []
    for o in outers:
        inner = [h.exterior.coords for h in holes if o.contains(h.representative_point())]
        polys.append(Polygon(o.exterior.coords, inner).buffer(0))
    return unary_union(polys)


def fetch_viewer(spec):
    host, site, ms, layer = spec["viewer"]
    site_map = _get(VIEWER % (host, site), {"f": "json"})
    name = _layer_named(site_map, ms, layer)
    if not name or not re.match(r"Commissioners? Districts?$", name):
        raise RuntimeError("%s map service %s layer %s is %r, not the Commissioner "
                           "District layer" % (site, ms, layer, name))
    data = _get(IGIS % (host, site, ms, layer), {
        "where": "1=1", "outFields": "*", "returnGeometry": "true",
        "outSR": "4326", "f": "json"})
    if data.get("exceededTransferLimit"):
        raise RuntimeError("%s: the commissioner layer hit the transfer cap" % site)
    field = spec.get("field", "NAME")
    out = []
    for f in data.get("features") or []:
        out.append((f["attributes"].get(field), _esri_rings_to_shape(f["geometry"]["rings"])))
    return out


def fetch_arcgis(spec):
    """A county's own ArcGIS map service layer, queried anonymously. The
    layer's own name must still be Commissioner Districts (or Washington's
    CommissDistrict), so a renumbered service is caught rather than read as
    commission districts."""
    url = spec["arcgis"]
    name = _get(url, {"f": "json"}).get("name")
    if not name or not re.match(r"Commiss(ioners?)? ?Districts?$", name):
        raise RuntimeError("%s is %r, not the Commissioner Districts layer" % (url, name))
    data = _get(url + "/query", {
        "where": "1=1", "outFields": spec["field"], "returnGeometry": "true",
        "outSR": "4326", "f": "json"})
    if data.get("exceededTransferLimit"):
        raise RuntimeError("%s: the commissioner layer hit the transfer cap" % url)
    return [(str(f["attributes"].get(spec["field"])), _esri_rings_to_shape(f["geometry"]["rings"]))
            for f in data.get("features") or []]


def fetch_ballot(spec):
    """A county's own precinct layer whose records each carry the commission
    district they vote in (Greene's, behind its sample ballot map): each
    district is the union of its records. The layer's own name must still be
    the one SOURCES names, and every record must carry one of SOURCES's
    district values, so a renamed layer or a new district value stops the
    build rather than being drawn."""
    from shapely.ops import unary_union  # noqa: PLC0415
    url = spec["ballot"]
    name = (_get(url, {"f": "json"}).get("name") or "").strip()
    if name != spec["layer"]:
        raise RuntimeError("%s is %r, not %r" % (url, name, spec["layer"]))
    data = _get(url + "/query", {
        "where": "1=1", "outFields": spec["field"], "returnGeometry": "true",
        "outSR": "4326", "f": "json"})
    if data.get("exceededTransferLimit"):
        raise RuntimeError("%s: the precinct layer hit the transfer cap" % url)
    parts = {}
    for f in data.get("features") or []:
        value = str(f["attributes"].get(spec["field"]))
        if value not in spec["names"]:
            raise RuntimeError("%s: a record's %s is %r, not one of %r"
                               % (url, spec["field"], value, sorted(spec["names"])))
        parts.setdefault(value, []).append(_esri_rings_to_shape(f["geometry"]["rings"]))
    return [(value, unary_union(gs).buffer(0)) for value, gs in sorted(parts.items())]


def fetch_city(spec, county):
    """A county whose clerk describes one district as a city and the other as
    the rest of the county: the city as the county's own city-limits layer
    draws it, cut to the County card's county, and the rest. The layer's own
    name must still be Corp_Limit and the city must be one feature in it."""
    url, city = spec["city"]
    name = _get(url, {"f": "json"}).get("name")
    if name != "Corp_Limit":
        raise RuntimeError("%s is %r, not the Corp_Limit layer" % (url, name))
    data = _get(url + "/query", {
        "where": "NAME='%s'" % city, "outFields": "NAME", "returnGeometry": "true",
        "outSR": "4326", "f": "json"})
    feats = data.get("features") or []
    if data.get("exceededTransferLimit") or len(feats) != 1:
        raise RuntimeError("%s: %d features named %s, not 1" % (url, len(feats), city))
    inside = _esri_rings_to_shape(feats[0]["geometry"]["rings"]).intersection(county)
    return [(spec["inside"], inside), (spec["outside"], county.difference(inside))]


def fetch_split_township(c3, township, shape_, seats):
    """A township a county splits by precinct, as {seat: part}, from the
    Census Bureau's 2020 voting districts. The precincts named must be every
    voting district inside the township, and together they must cover it.
    A precinct may reach past the township (Sedalia's ward precincts reach
    into four neighbouring townships); that part is cut off here, and the
    neighbouring township is drawn whole in the district SOURCES names.
    A county listed precinct by precinct (Newton) passes the whole county as
    the township."""
    from shapely.ops import unary_union  # noqa: PLC0415
    data = _get(VTD2020, {
        "where": "STATE='%s' AND COUNTY='%s'" % (STATE, c3),
        "outFields": "NAME", "returnGeometry": "true", "outSR": "4326", "f": "json"})
    if data.get("error"):
        raise RuntimeError("county %s voting districts: %r" % (c3, data["error"]))
    inside = {}
    for f in data.get("features") or []:
        g = _esri_rings_to_shape(f["geometry"]["rings"])
        if g.intersection(shape_).area > 0.5 * g.area:
            inside[f["attributes"]["NAME"].replace(" Voting District", "")] = g
    named = [p for ps in seats.values() for p in ps]
    if sorted(named) != sorted(inside) or len(set(named)) != len(named):
        raise RuntimeError("county %s %s: SOURCES names precincts %r, the Census draws %r"
                           % (c3, township, sorted(named), sorted(inside)))
    whole = unary_union(list(inside.values()))
    if shape_.difference(whole).area > 0.001 * shape_.area:
        raise RuntimeError("county %s: the %s precincts do not cover the township"
                           % (c3, township))
    return {seat: unary_union([inside[p] for p in ps]).intersection(shape_)
            for seat, ps in seats.items()}


def split_by_line(c3, township, shapes, cut):
    """A township a county's map cuts with a straight line that runs on from
    a township line (Osage's Washington, cut along the range line between
    Ranges 8 and 9 West), as {seat: part}. The line is fitted through the
    edges that the township pairs in cut["along"] share, which must run
    north-south and lie within LINE_STRAIGHT_M of one straight line, and is
    carried on across the township; the part west of it is cut["west"]'s."""
    from pyproj import Transformer  # noqa: PLC0415
    from shapely.geometry import Polygon  # noqa: PLC0415
    from shapely.ops import transform as shp_transform  # noqa: PLC0415
    fwd = Transformer.from_crs("EPSG:4326", CRS_EQUAL_AREA, always_xy=True).transform
    inv = Transformer.from_crs(CRS_EQUAL_AREA, "EPSG:4326", always_xy=True).transform
    pts = []
    for a, b in cut["along"]:
        edge = shp_transform(fwd, shapes[a]).boundary.intersection(
            shp_transform(fwd, shapes[b]).boundary)
        got = [xy for g in getattr(edge, "geoms", [edge]) for xy in getattr(g, "coords", [])]
        if len(got) < 2:
            raise RuntimeError("county %s: %s and %s share no edge" % (c3, a, b))
        pts += got
    # least squares x = x0 + slope * y
    n = float(len(pts))
    my, mx = sum(y for _, y in pts) / n, sum(x for x, _ in pts) / n
    slope = (sum((y - my) * (x - mx) for x, y in pts) / sum((y - my) ** 2 for _, y in pts))
    x0 = mx - slope * my
    stray = max(abs(x - (x0 + slope * y)) for x, y in pts)
    if abs(slope) > 0.1 or stray > LINE_STRAIGHT_M:
        raise RuntimeError("county %s: the township line to carry on is not straight "
                           "(slope %.3f, a point %.1f m off)" % (c3, slope, stray))
    part = shp_transform(fwd, shapes[township])
    lo, hi = part.bounds[1] - 1000.0, part.bounds[3] + 1000.0
    west_of = Polygon([(x0 + slope * lo, lo), (x0 + slope * hi, hi),
                       (x0 + slope * hi - 1e5, hi), (x0 + slope * lo - 1e5, lo)]).segmentize(100.0)
    west, east = part.intersection(west_of), part.difference(west_of)
    if min(west.area, east.area) < 0.01 * part.area:
        raise RuntimeError("county %s: the line does not cut %s" % (c3, township))
    return {cut["west"]: shp_transform(inv, west), cut["east"]: shp_transform(inv, east)}


def fetch_townships(c3, spec):
    """The county's districts as unions of whole TIGER townships, and of the
    parts of any township SOURCES splits by precinct. Every township the
    Census draws in the county must be named in exactly one district or
    split, so a township added or renamed stops the build."""
    from shapely.ops import unary_union  # noqa: PLC0415
    data = _get(COUSUB, {
        "where": "STATE='%s' AND COUNTY='%s'" % (STATE, c3),
        "outFields": "BASENAME", "returnGeometry": "true", "outSR": "4326", "f": "json"})
    if data.get("error"):
        raise RuntimeError("county %s townships: %r" % (c3, data["error"]))
    shapes = {}
    for f in data.get("features") or []:
        shapes[f["attributes"]["BASENAME"]] = _esri_rings_to_shape(f["geometry"]["rings"])
    split = spec.get("precincts") or {}
    cut = spec.get("line") or {}
    named = [t for ts in spec["townships"].values() for t in ts] + list(split) + list(cut)
    if sorted(named) != sorted(shapes) or len(set(named)) != len(named):
        raise RuntimeError("county %s: SOURCES names townships %r, the Census draws %r"
                           % (c3, sorted(named), sorted(shapes)))
    parts = {seat: [shapes[t] for t in ts] for seat, ts in spec["townships"].items()}
    for township, seats in split.items():
        if sorted(seats) != sorted(parts):
            raise RuntimeError("county %s %s: split among %r, not the districts %r"
                               % (c3, township, sorted(seats), sorted(parts)))
        for seat, part in fetch_split_township(c3, township, shapes[township], seats).items():
            parts[seat].append(part)
    for township, line in cut.items():
        if sorted((line["west"], line["east"])) != sorted(parts):
            raise RuntimeError("county %s %s: cut between %r, not the districts %r"
                               % (c3, township, sorted((line["west"], line["east"])), sorted(parts)))
        for seat, part in split_by_line(c3, township, shapes, line).items():
            parts[seat].append(part)
    return [(seat, unary_union(ps).buffer(0)) for seat, ps in sorted(parts.items())]


def _blocks_file(spec):
    return spec.get("traced") or spec.get("posted") or spec["blocks"]


def read_traced(spec):
    """A traced, posted or block-listed county's block list, kept under data/source/."""
    return load_json(os.path.join(SOURCE_DIR, _blocks_file(spec)))


def fetch_traced(c3, spec):
    """The county's districts as unions of the 2020 census blocks its traced,
    POSTED or BLOCKS file lists under each seat. Every block the Census draws in the county
    must be listed exactly once, so a block missing from the file, or a file
    naming a block the Census does not draw, stops the build."""
    from shapely.ops import unary_union  # noqa: PLC0415
    traced = read_traced(spec)
    if traced.get("countyfips") != STATE + c3:
        raise RuntimeError("%s is for county %r, not %s%s"
                           % (_blocks_file(spec), traced.get("countyfips"), STATE, c3))
    shapes, offset = {}, 0
    while True:
        data = _get(BLOCKS, {
            "where": "STATE='%s' AND COUNTY='%s'" % (STATE, c3), "outFields": "GEOID",
            "returnGeometry": "true", "outSR": "4326", "orderByFields": "GEOID",
            "resultOffset": offset, "resultRecordCount": 500, "f": "json"})
        feats = data.get("features") or []
        for f in feats:
            shapes[f["attributes"]["GEOID"]] = _esri_rings_to_shape(f["geometry"]["rings"])
        if len(feats) < 500:
            break
        offset += 500
    listed = [g for gs in traced["blocks"].values() for g in gs]
    if sorted(listed) != sorted(shapes) or len(set(listed)) != len(listed):
        raise RuntimeError("county %s: %s lists %d blocks, the Census draws %d (%d not "
                           "listed, %d not drawn)"
                           % (c3, _blocks_file(spec), len(listed), len(shapes),
                              len(set(shapes) - set(listed)), len(set(listed) - set(shapes))))
    return [(seat, unary_union([shapes[g] for g in gs]).buffer(0))
            for seat, gs in sorted(traced["blocks"].items())]


def _source_kind(spec):
    return ("cole" if "zip" in spec else "traced" if "traced" in spec
            else "posted" if "posted" in spec
            else "city" if "city" in spec
            else "ballot" if "ballot" in spec
            else "arcgis" if "arcgis" in spec
            else "listed" if "listed" in spec
            else "townships" if "townships" in spec
            else "sent" if "file" in spec or "files" in spec else "viewer")


def _dbf_rows(raw):
    n, header_len, rec_len = struct.unpack("<IHH", raw[4:12])
    fields, o = [], 32
    while raw[o] != 0x0D:
        fields.append((raw[o:o + 11].split(b"\0")[0].decode(), raw[o + 16]))
        o += 32
    rows = []
    for i in range(n):
        rec, p, row = raw[header_len + i * rec_len + 1:header_len + (i + 1) * rec_len], 0, {}
        for name, length in fields:
            row[name] = rec[p:p + length].decode("latin-1").strip()
            p += length
        rows.append(row)
    return rows


def _shp_polygons(raw, transform):
    """Polygon (type 5) records of a shapefile as lists of rings, reprojected."""
    out, o = [], 100
    while o < len(raw):
        _, words = struct.unpack(">ii", raw[o:o + 8])
        rec = raw[o + 8:o + 8 + words * 2]
        o += 8 + words * 2
        if struct.unpack("<i", rec[:4])[0] != 5:
            raise RuntimeError("shapefile record is not a polygon")
        nparts, npts = struct.unpack("<ii", rec[36:44])
        parts = list(struct.unpack("<%di" % nparts, rec[44:44 + 4 * nparts]))
        base = 44 + 4 * nparts
        pts = [struct.unpack("<dd", rec[base + 16 * i:base + 16 * i + 16]) for i in range(npts)]
        rings = []
        for k, start in enumerate(parts):
            end = parts[k + 1] if k + 1 < nparts else npts
            xs, ys = transform([p[0] for p in pts[start:end]], [p[1] for p in pts[start:end]])
            rings.append([[x, y] for x, y in zip(xs, ys)])
        out.append(rings)
    return out


def fetch_zip(spec):
    from pyproj import Transformer  # noqa: PLC0415
    zf = zipfile.ZipFile(io.BytesIO(_get(spec["zip"], binary=True)))
    m = spec["member"]
    prj = zf.read(m + ".prj").decode("latin-1")
    t = Transformer.from_crs(prj, "EPSG:4326", always_xy=True)
    rings = _shp_polygons(zf.read(m + ".shp"), t.transform)
    rows = _dbf_rows(zf.read(m + ".dbf"))
    if len(rings) != len(rows):
        raise RuntimeError("%s: %d shapes and %d records" % (spec["zip"], len(rings), len(rows)))
    return [(row.get(spec["field"]), _esri_rings_to_shape(r)) for row, r in zip(rows, rings)]


def _raw_file(spec, ext):
    import hashlib  # noqa: PLC0415
    path = os.path.join(RAW_DIR, spec["file"] + "." + ext)
    with open(path, "rb") as fh:
        raw = fh.read()
    if hashlib.sha256(raw).hexdigest() != spec["sha256"][ext]:
        raise RuntimeError("%s is not the file the county sent" % os.path.relpath(path, REPO_ROOT))
    return raw


def read_sent(spec):
    """A shapefile a county sent, kept under data/source/raw/; or, under
    "files", one shapefile per district, named for the district it draws."""
    if "files" in spec:
        from shapely.ops import unary_union  # noqa: PLC0415
        return [(seat, unary_union([g for _, g in read_sent(
                    {"file": stem, "sha256": spec["sha256"][seat], "field": None})]).buffer(0))
                for seat, stem in sorted(spec["files"].items())]
    from pyproj import Transformer  # noqa: PLC0415
    t = Transformer.from_crs(_raw_file(spec, "prj").decode("latin-1"), "EPSG:4326",
                             always_xy=True)
    _raw_file(spec, "shx")
    rings = _shp_polygons(_raw_file(spec, "shp"), t.transform)
    rows = _dbf_rows(_raw_file(spec, "dbf"))
    if len(rings) != len(rows):
        raise RuntimeError("%s: %d shapes and %d records" % (spec["file"], len(rings), len(rows)))
    return [(row.get(spec["field"]), _esri_rings_to_shape(r)) for row, r in zip(rows, rings)]


def fetch_block_points(c3):
    """Every populated 2020 census block in the county, as (lng, lat, people)
    at its internal point."""
    pts, offset = [], 0
    while True:
        data = _get(BLOCKS, {
            "where": "STATE='%s' AND COUNTY='%s' AND POP100>0" % (STATE, c3),
            "outFields": "INTPTLAT,INTPTLON,POP100", "returnGeometry": "false",
            "resultOffset": offset, "resultRecordCount": 2000, "f": "json"})
        feats = data.get("features") or []
        pts += [(float(a["attributes"]["INTPTLON"]), float(a["attributes"]["INTPTLAT"]),
                 int(a["attributes"]["POP100"])) for a in feats]
        if len(feats) < 2000:
            return pts
        offset += 2000


# ---------- shared reading ----------

def load_json(path):
    with open(path) as fh:
        return json.load(fh)


def district_seats(roster, geoid):
    o = roster.get(geoid) or {}
    return [s["seat"] for s in o.get("seats") or [] if not s.get("countywide")]


# ---------- build ----------

def build_county(c3, spec, county_feature, roster, today):
    from pyproj import Transformer  # noqa: PLC0415
    from shapely.geometry import Point, mapping, shape  # noqa: PLC0415
    from shapely.ops import transform as shp_transform  # noqa: PLC0415
    geoid = STATE + c3
    name = county_feature["properties"]["NAME"]
    if "townships" in spec:
        got = fetch_townships(c3, spec)
        spec = dict(spec, names={seat: seat for seat in spec["townships"]})
    elif "precincts" in spec:
        # a whole county listed precinct by precinct: one "township" the size of the county
        parts = fetch_split_township(c3, name, shape(county_feature["geometry"]).buffer(0),
                                     spec["precincts"])
        got = sorted(parts.items())
        spec = dict(spec, names={seat: seat for seat in parts})
    elif "traced" in spec or "posted" in spec or "blocks" in spec:
        got = fetch_traced(c3, spec)
        spec = dict(spec, names={seat: seat for seat, _ in got})
    elif "city" in spec:
        got = fetch_city(spec, shape(county_feature["geometry"]).buffer(0))
        spec = dict(spec, names={seat: seat for seat, _ in got})
    else:
        got = (fetch_zip(spec) if "zip" in spec else read_sent(spec) if "file" in spec or "files" in spec
               else fetch_ballot(spec) if "ballot" in spec
               else fetch_arcgis(spec) if "arcgis" in spec else fetch_viewer(spec))
    if len(got) != 2:
        raise RuntimeError("%s: the source answers %d districts, not 2" % (name, len(got)))
    seats = district_seats(roster, geoid)
    names = [n for n, _ in got]
    if sorted(names) != sorted(spec["names"]):
        raise RuntimeError("%s: the source names %r, SOURCES expects %r"
                           % (name, names, sorted(spec["names"])))
    if sorted(spec["names"].values()) != sorted(seats):
        raise RuntimeError("%s: SOURCES maps to seats %r, the roster prints %r"
                           % (name, sorted(spec["names"].values()), seats))
    county = shape(county_feature["geometry"]).buffer(0)
    a, b = got[0][1], got[1][1]
    union = a.union(b)
    gap = county.difference(union).area / county.area
    outside = union.difference(county).area / county.area
    overlap = a.intersection(b).area / county.area
    if gap > spec.get("max_gap", MAX_GAP) or outside > MAX_GAP or overlap > MAX_OVERLAP:
        raise RuntimeError("%s: gap %.4f, outside %.4f, overlap %.5f of the county"
                           % (name, gap, outside, overlap))
    fwd = Transformer.from_crs("EPSG:4326", CRS_EQUAL_AREA, always_xy=True).transform
    inv = Transformer.from_crs(CRS_EQUAL_AREA, "EPSG:4326", always_xy=True).transform
    county_m = shp_transform(fwd, county)
    a_src = _polygonal(shp_transform(fwd, a).intersection(county_m))
    b_src = _polygonal(shp_transform(fwd, b).intersection(county_m))
    # Ground inside the County card's county that neither source district
    # reaches (slivers where the two files draw the county line apart) goes to
    # the district it shares the longer edge with, so a point there is
    # answered by the district beside it rather than by whichever district
    # the complement happens to hand it to.
    a_given, b_given = a_src, b_src
    rest = county_m.difference(a_src.union(b_src))
    pieces = list(getattr(rest, "geoms", [rest]))
    if spec.get("max_gap"):
        pieces = _split_at_dividing_line(pieces, a_given, b_given)
    for piece in pieces:
        if piece.is_empty or piece.geom_type != "Polygon":
            continue
        # how much of each district lies within a metre of the sliver: the
        # length of edge they share, in square metres
        ring = piece.buffer(1.0)
        if ring.intersection(a_src).area >= ring.intersection(b_src).area:
            a_src = a_src.union(piece)
        else:
            b_src = b_src.union(piece)
    a_draw = _polygonal(a_src.simplify(SIMPLIFY_M, preserve_topology=True).intersection(county_m))
    # The source's own dividing line, where its two districts agree about it:
    # the first district's boundary within a metre of the second's, away from
    # the county edge. Where the source's two districts leave a sliver between
    # them or overlap, the source itself puts the line in two places, and the
    # sliver went to one side above; those stretches are not measured.
    inner = (a_given.boundary.intersection(b_given.boundary.buffer(1.0))
             .difference(county_m.boundary.buffer(SIMPLIFY_M * 4)))
    worst = 0.0
    drawn_line = a_draw.boundary
    for geom in getattr(inner, "geoms", [inner]):
        for x, y in getattr(geom, "coords", []):
            worst = max(worst, drawn_line.distance(Point(x, y)))
    if worst > FIDELITY_MAX_M:
        raise RuntimeError("%s: the drawn dividing line strays %.1f m from the source's, "
                           "over the %.1f m ceiling" % (name, worst, FIDELITY_MAX_M))
    # Round the first district to the file's 6 decimals, then take the
    # other as the rest of the County card's county, so the pair still tiles
    # it after rounding.
    a_out = _rounded(shp_transform(inv, a_draw))
    b_out = _rounded(county.difference(a_out))
    # Simplifying the first district pulls its edge along the county line a
    # few metres inward, and the second, taken as the rest of the county,
    # would get those strips as detached parts. A part of the second that
    # lies mostly in the first district's source ground is given back to the
    # first, so the strip is answered as the district the source puts it in.
    a_src_ll = shp_transform(inv, a_src)
    back = [part for part in getattr(b_out, "geoms", [b_out])
            if part.intersection(a_src_ll).area > 0.5 * part.area]
    if back:
        from shapely.ops import unary_union  # noqa: PLC0415
        a_out = _rounded(unary_union([a_out] + back))
        b_out = _rounded(county.difference(a_out))
    feats = []
    for (src_name, _), geom in zip(got, (a_out, b_out)):
        feats.append({"type": "Feature", "properties": {
            "county": name, "countyfips": geoid, "seat": spec["names"][src_name],
            "source": _source_kind(spec), "read": today},
            "geometry": mapping(geom)})
        if spec.get("clerk"):
            feats[-1]["properties"]["pointedOn"] = spec["clerk"]
        if spec.get("sent"):
            feats[-1]["properties"]["sentOn"] = spec["sent"]
        if spec.get("described"):
            feats[-1]["properties"]["describedOn"] = spec["described"]
            feats[-1]["properties"]["city"] = spec["cityName"]
            feats[-1]["properties"]["cityDistrict"] = spec["inside"]
        if spec.get("precincts"):
            feats[-1]["properties"]["byPrecinct"] = True
            if "townships" not in spec:
                feats[-1]["properties"]["precinctsOnly"] = True
        if spec.get("line"):
            feats[-1]["properties"]["byLine"] = True
        if spec.get("fromFile"):
            feats[-1]["properties"]["fromFile"] = True
        if spec.get("approximate"):
            feats[-1]["properties"]["approximate"] = True
        if spec.get("listed"):
            feats[-1]["properties"]["listedOn"] = spec["listed"]
            if spec.get("blocks"):
                feats[-1]["properties"]["byStreet"] = True
    people = {spec["names"][n]: 0 for n in names}
    unplaced = 0
    for x, y, p in fetch_block_points(c3):
        pt = Point(x, y)
        hit = [spec["names"][n] for n, g in got if g.contains(pt)]
        if hit:
            people[hit[0]] += p
        else:
            unplaced += p
    vals = list(people.values())
    spread = abs(vals[0] - vals[1]) / (sum(vals) / 2.0) * 100 if sum(vals) else None
    record = {"county": name, "source": feats[0]["properties"]["source"], "read": today,
              "people2020": people, "spreadPct": round(spread, 1),
              "unplaced2020": unplaced}
    print("  %-18s %-36s gap %.4f overlap %.5f stray %4.1f m  2020: %s  spread %.1f%%"
          % (name, " / ".join(sorted(people)), gap, overlap, worst,
             ", ".join("%d" % v for v in vals), spread))
    return feats, record


def _split_at_dividing_line(pieces, a, b, reach_m=5000.0):
    """Cut ground neither source district reaches with the source's dividing
    line, carried straight on past each of its ends, so that a strip running
    along the county edge past the point where the line meets it is shared
    between the two districts at that point rather than handed whole to one.
    Used only for a county whose SOURCES entry sets max_gap: the others'
    gaps are slivers, and cutting them would move nothing a reader sees."""
    from shapely.geometry import LineString  # noqa: PLC0415
    from shapely.ops import linemerge, split  # noqa: PLC0415
    shared = a.boundary.intersection(b.boundary.buffer(1.0))
    lines = [g for g in getattr(shared, "geoms", [shared]) if g.geom_type == "LineString"]
    merged = linemerge(lines)
    longest = max(getattr(merged, "geoms", [merged]), key=lambda g: g.length)
    coords = list(longest.coords)
    cuts = []
    for end, inward in ((coords[0], coords[1:]), (coords[-1], coords[-2::-1])):
        # the direction of the line's last 200 metres at this end
        back = end
        for pt in inward:
            back = pt
            if math.hypot(pt[0] - end[0], pt[1] - end[1]) >= 200.0:
                break
        dx, dy = end[0] - back[0], end[1] - back[1]
        n = math.hypot(dx, dy)
        cuts.append(LineString([end, (end[0] + dx / n * reach_m, end[1] + dy / n * reach_m)]))
    out = []
    for piece in pieces:
        for cut in cuts:
            if not piece.intersects(cut):
                continue
            piece = _polygonal(split(piece, cut))
        out.extend(getattr(piece, "geoms", [piece]))
    return out


def _polygonal(g):
    """The polygons of a geometry, dropping the lines and points an
    intersection or a rounding can leave beside them."""
    from shapely.geometry import MultiPolygon  # noqa: PLC0415
    if g.geom_type in ("Polygon", "MultiPolygon"):
        return g
    polys = []
    for part in getattr(g, "geoms", []):
        if part.geom_type == "Polygon":
            polys.append(part)
        elif part.geom_type == "MultiPolygon":
            polys.extend(part.geoms)
    return MultiPolygon(polys)


def _rounded(geom):
    from shapely import make_valid, set_precision  # noqa: PLC0415
    return _polygonal(set_precision(make_valid(geom), 1e-6))


def build(only=None):
    """Read every county's source, or with `only` (a set of three-digit
    county codes) read just those and keep every other county's districts
    and record exactly as shipped, so one county's server being down does
    not stop a change to another. A kept county keeps its own read date."""
    today = datetime.date.today().isoformat()
    roster = load_json(ROSTER_FILE)
    counties = {f["properties"]["GEOID"]: f for f in load_json(COUNTIES_FILE)["features"]}
    kept_feats, kept_recs = {}, {}
    if only is not None:
        unknown = sorted(set(only) - set(SOURCES))
        if unknown:
            raise SystemExit("--only names counties SOURCES does not: %s" % ", ".join(unknown))
        for f in load_json(OUT_FILE)["features"]:
            kept_feats.setdefault(f["properties"]["countyfips"], []).append(f)
        kept_recs = load_json(COUNTIES_OUT)
    features, records = [], {}
    for c3, spec in sorted(SOURCES.items()):
        geoid = STATE + c3
        if only is not None and c3 not in only:
            if geoid not in kept_feats or geoid not in kept_recs:
                raise SystemExit("%s is in SOURCES but not shipped, so --only must name it"
                                 % counties[geoid]["properties"]["NAME"])
            features += kept_feats[geoid]
            records[geoid] = kept_recs[geoid]
            print("  %-18s kept as shipped (read %s)"
                  % (counties[geoid]["properties"]["NAME"], kept_recs[geoid].get("read")))
            continue
        feats, rec = build_county(c3, spec, counties[geoid], roster, today)
        features += feats
        records[geoid] = rec
        time.sleep(1)
    out = {"type": "FeatureCollection", "features": features}
    problems = check_problems(out, records, counties, roster)
    if problems:
        raise SystemExit("FAIL:\n  " + "\n  ".join(problems))
    with open(OUT_FILE, "w") as fh:
        json.dump(out, fh, separators=(",", ":"))
        fh.write("\n")
    with open(COUNTIES_OUT, "w") as fh:
        json.dump(records, fh, indent=1, sort_keys=True)
        fh.write("\n")
    print("wrote %d districts in %d counties to %s and %s"
          % (len(features), len(records), os.path.relpath(OUT_FILE, REPO_ROOT),
             os.path.relpath(COUNTIES_OUT, REPO_ROOT)))


# ---------- check (stdlib only) ----------

_ISO_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _ring_area_m2(ring):
    """Area on the sphere (the trapezoid rule on sin(latitude)), which adds up
    across a tiling where a flat projection per ring would not."""
    r = 6371008.8
    s = 0.0
    for i in range(len(ring) - 1):
        (x1, y1), (x2, y2) = ring[i][:2], ring[i + 1][:2]
        s += math.radians(x2 - x1) * (math.sin(math.radians(y1)) + math.sin(math.radians(y2))) / 2.0
    return abs(s) * r * r


def _area_m2(geom):
    polys = [geom["coordinates"]] if geom["type"] == "Polygon" else geom["coordinates"]
    return sum(_ring_area_m2(p[0]) - sum(_ring_area_m2(h) for h in p[1:]) for p in polys)


def check_problems(fc, records, counties, roster):
    problems = []
    by = {}
    for f in fc.get("features") or []:
        p = f.get("properties") or {}
        geoid = p.get("countyfips")
        where = "%s %s" % (geoid, p.get("seat"))
        by.setdefault(geoid, []).append(f)
        spec = SOURCES.get(str(geoid)[2:])
        if spec is None or not str(geoid).startswith(STATE):
            problems.append("%s: not a county in SOURCES" % where)
            continue
        c = counties.get(geoid)
        if not c or p.get("county") != c["properties"]["NAME"]:
            problems.append("%s: county name %r does not match state-counties.json"
                            % (where, p.get("county")))
        if p.get("seat") not in district_seats(roster, geoid):
            problems.append("%s: the roster prints no such district seat (it prints %r)"
                            % (where, district_seats(roster, geoid)))
        if p.get("source") != _source_kind(spec):
            problems.append("%s: source %r" % (where, p.get("source")))
        if p.get("pointedOn") != spec.get("clerk"):
            problems.append("%s: pointedOn %r, SOURCES says %r" % (where, p.get("pointedOn"),
                                                               spec.get("clerk")))
        if p.get("sentOn") != spec.get("sent"):
            problems.append("%s: sentOn %r, SOURCES says %r" % (where, p.get("sentOn"),
                                                            spec.get("sent")))
        if p.get("listedOn") != spec.get("listed"):
            problems.append("%s: listedOn %r, SOURCES says %r" % (where, p.get("listedOn"),
                                                              spec.get("listed")))
        if (p.get("describedOn"), p.get("city"), p.get("cityDistrict")) != (
                spec.get("described"), spec.get("cityName"), spec.get("inside")):
            problems.append("%s: describedOn, city and cityDistrict %r, SOURCES says %r"
                            % (where, (p.get("describedOn"), p.get("city"), p.get("cityDistrict")),
                               (spec.get("described"), spec.get("cityName"), spec.get("inside"))))
        if not _ISO_DATE.match(str(p.get("read") or "")):
            problems.append("%s: read %r is not a date" % (where, p.get("read")))
        if bool(p.get("byStreet")) != ("blocks" in spec):
            problems.append("%s: byStreet %r" % (where, p.get("byStreet")))
        if bool(p.get("byPrecinct")) != ("precincts" in spec):
            problems.append("%s: byPrecinct %r" % (where, p.get("byPrecinct")))
        if bool(p.get("precinctsOnly")) != ("precincts" in spec and "townships" not in spec):
            problems.append("%s: precinctsOnly %r" % (where, p.get("precinctsOnly")))
        if bool(p.get("byLine")) != ("line" in spec):
            problems.append("%s: byLine %r" % (where, p.get("byLine")))
        if bool(p.get("fromFile")) != bool(spec.get("fromFile") and "traced" in spec):
            problems.append("%s: fromFile %r" % (where, p.get("fromFile")))
        if bool(p.get("approximate")) != bool(spec.get("approximate")):
            problems.append("%s: approximate %r" % (where, p.get("approximate")))
        if "traced" in spec or "posted" in spec or "blocks" in spec:
            t = read_traced(spec)
            listed = [g for gs in t["blocks"].values() for g in gs]
            dated = (t.get("sentOn") == spec.get("sent") if "traced" in spec
                     else t.get("pointedOn") == spec.get("clerk") if "posted" in spec
                     else t.get("listedOn") == spec.get("listed"))
            if (t.get("countyfips") != geoid or sorted(t["blocks"]) != sorted(district_seats(roster, geoid))
                    or len(set(listed)) != len(listed) or not dated
                    or not all(str(g).startswith(geoid) for g in listed)):
                problems.append("%s: %s does not list each of the roster's two seats' blocks "
                                "once, for this county, dated as SOURCES dates it"
                                % (where, _blocks_file(spec)))
        g = f.get("geometry") or {}
        if g.get("type") not in ("Polygon", "MultiPolygon"):
            problems.append("%s: geometry %r" % (where, g.get("type")))
    want = {STATE + c3 for c3 in SOURCES}
    if set(by) != want:
        problems.append("drawn counties %s, SOURCES names %s" % (sorted(by), sorted(want)))
    if set(records) != want:
        problems.append("mo-commission-counties.json lists %s, SOURCES names %s"
                        % (sorted(records), sorted(want)))
    for geoid, feats in sorted(by.items()):
        seats = sorted(f["properties"]["seat"] for f in feats)
        if seats != sorted(district_seats(roster, geoid)):
            problems.append("%s draws %r, the roster prints %r"
                            % (geoid, seats, sorted(district_seats(roster, geoid))))
        c = counties.get(geoid)
        if c:
            ca = _area_m2(c["geometry"])
            da = sum(_area_m2(f["geometry"]) for f in feats)
            if abs(da - ca) / ca > 0.0005:
                problems.append("%s: the two districts' area is %.3f%% off the county's"
                                % (geoid, 100.0 * (da - ca) / ca))
        rec = records.get(geoid) or {}
        if sorted((rec.get("people2020") or {})) != seats:
            problems.append("%s: the counties file counts people in %r, not %r"
                            % (geoid, sorted(rec.get("people2020") or {}), seats))
        if c and rec.get("county") != c["properties"]["NAME"]:
            problems.append("%s: the counties file names %r" % (geoid, rec.get("county")))
    return problems


def witness(fc, counties, samples=WITNESS_SAMPLES, seed=2026):
    """Points over the drawn counties: inside one the County layer and this
    layer agree about the county and exactly one district answers; outside
    every drawn county no district answers. A miss within EDGE_M of a county
    line is counted apart (the files round on their own)."""
    drawn = sorted({f["properties"]["countyfips"] for f in fc["features"]})
    cmodel = [(g, f["geometry"], blb._bbox(f["geometry"])) for g, f in counties.items()]
    dmodel = [(f["properties"]["countyfips"], f["geometry"], blb._bbox(f["geometry"]))
              for f in fc["features"]]
    edges = {g: blb._seg_index(counties[g]) for g in drawn}
    rng = random.Random(seed)
    inside = agree = edge = 0
    bad = []
    for _ in range(samples):
        g0 = rng.choice(drawn)
        b = blb._bbox(counties[g0]["geometry"])
        pt = (rng.uniform(b[0], b[2]), rng.uniform(b[1], b[3]))
        cs = [g for g, geom, bb in cmodel if bb[0] <= pt[0] <= bb[2] and bb[1] <= pt[1] <= bb[3]
              and blb._point_in_geometry(pt, geom)]
        ds = [g for g, geom, bb in dmodel if bb[0] <= pt[0] <= bb[2] and bb[1] <= pt[1] <= bb[3]
              and blb._point_in_geometry(pt, geom)]
        county = cs[0] if len(cs) == 1 else None
        if county in edges:
            inside += 1
        ok = (ds == [county]) if county in edges else (not ds)
        if ok:
            agree += 1
            continue
        near = False
        for g in drawn:
            gx, gy = int(math.floor(pt[0] / 0.02)), int(math.floor(pt[1] / 0.02))
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    for a, bb2 in edges[g].get((gx + dx, gy + dy), ()):
                        if blb._point_to_segment_m(pt, a, bb2) <= EDGE_M:
                            near = True
        if near:
            edge += 1
        else:
            bad.append((round(pt[1], 5), round(pt[0], 5), county, ds))
    return inside, agree, edge, bad


def check():
    fc = load_json(OUT_FILE)
    records = load_json(COUNTIES_OUT)
    counties = {f["properties"]["GEOID"]: f for f in load_json(COUNTIES_FILE)["features"]}
    roster = load_json(ROSTER_FILE)
    problems = check_problems(fc, records, counties, roster)
    inside, agree, edge, bad = witness(fc, counties)
    if bad:
        problems.append("%d witness points disagree away from a county line, e.g. %r"
                        % (len(bad), bad[:3]))
    if problems:
        raise SystemExit("build-mo-commission-districts: FAIL\n  " + "\n  ".join(problems))
    print("build-mo-commission-districts: OK — %d districts in %d counties, each pair the "
          "roster's two district seats and the county's whole area; witness %d/%d agree "
          "(%d inside a drawn county, %d within %.0f m of a county line)"
          % (len(fc["features"]), len(records), agree, WITNESS_SAMPLES, inside, edge, EDGE_M))


def main():
    args = sys.argv[1:]
    if "--check" in args:
        check()
    elif "--only" in args:
        i = args.index("--only")
        if i + 1 >= len(args):
            raise SystemExit("--only needs a comma-separated list of county codes, e.g. 065")
        build(only={c.strip() for c in args[i + 1].split(",") if c.strip()})
    else:
        build()


if __name__ == "__main__":
    main()
