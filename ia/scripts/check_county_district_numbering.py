#!/usr/bin/env python3
"""Does a county's OWN district numbering match the layer this instance draws?

WHY THIS EXISTS. Every correspondence roster and every county-page roster in
this instance joins on a district NUMBER: the county says "District 3" and the
card shows that name on district 3 of
`ia/data/app/ia-supervisor-districts.json`, which is the Legislative Services
Agency's statewide supervisor-district layer. Nothing had ever checked that the
two numberings are the same numbering.

MEASURED 2026-10-01 ON PALO ALTO COUNTY: THEY ARE NOT. The county's own
supervisor-district map, sent by Auditor Carmen Moser and confirmed by her as
current, numbers its five districts in a completely different order from the
LSA layer -- county D1 is the layer's 4, D2 is 1, D3 is 2, D4 is 5 and D5 is 3.
Not one of the five agrees. So taking a county's district number as the layer's
district number would have put all five Palo Alto supervisors in the wrong
district, on a card a reader would have believed.

THE METHOD, so a second county can be done the same way. The county's map is a
vector PDF whose town labels carry their own positions, so it can be
georeferenced against those towns' published coordinates rather than traced:
seven incorporated places in the county (Ayrshire, Curlew, Cylinder,
Graettinger, Mallard, Rodman, Ruthven, each from TIGERweb's own place
centroids) fit a similarity transform -- scale, rotation, translation and
nothing else, so five control points would already over-determine it -- at
0.219 km rms with +0.31 degrees of rotation. Each of the map's own D1..D5
labels is then carried through that transform and tested for which of the
layer's polygons CONTAINS it.

WHAT MAKES THE ANSWER TRUSTWORTHY IS THE BIJECTION, NOT THE MARGINS. The five
labels land in five DISTINCT polygons, so no polygon is left unnamed and none
is named twice; the weakest margin is 0.65 km from its own boundary, which is
only about twice the fit's worst residual, and it is protected by every other
label being spoken for rather than by its own distance. Leave-one-out over the
seven control points moves nothing: all seven refits return the same pairing at
0.159-0.236 km rms.

TWO CONTROL POINTS ARE DELIBERATELY EXCLUDED AND THAT IS A MEASUREMENT. The map
carries a second, larger label for Emmetsburg and for West Bend, and those two
are not at the town point -- including them takes the fit from 0.219 km to
2.833 km rms and moves the pairing. A control point that disagrees with seven
others by an order of magnitude is a label of something else, not a town that
moved: Palo Alto has an Emmetsburg and a West Bend TOWNSHIP as well as a city.
A FIT THAT GETS WORSE WHEN YOU ADD DATA IS TELLING YOU WHICH DATA IS WRONG.

NOTHING IS TAKEN FROM TEXT ORDER. The legend's pairing of names to D-numbers is
read from the text objects' own geometry: five columns whose name centre sits a
constant 36.18-38.34 pt left of its D-label centre, against a column pitch of
75.8 pt, so every other pairing of the five names displaces at least one name by
a whole column. The names themselves still come from the gated officer roster;
the letter only ever says which district each person holds.

THE OBVIOUS ALTERNATIVE EXPLANATION WAS RULED OUT BY THE COUNTY, NOT BY
REASONING. If Palo Alto had redrawn its districts after the 2020 census, this
map would be the OLD plan and the test would have compared one plan's labels
against another plan's shapes, which says nothing about numbering. The map
carries no date in its own content; the only "2020" anywhere is in the filename
its attachment arrived under, and nothing is taken from a filename. Asked
directly, Auditor Moser answered on 2026-10-01: "the 5 supervisors are current.
The documents are labeled 2020 due to redistricting, but both are current." So
the label is the census the plan was drawn to, and this is two numberings of one
plan. ASK THE PUBLISHER WHEN A DOCUMENT'S VINTAGE DECIDES WHAT A MEASUREMENT
MEANS: no other route was open here, because the district areas are a raster
image -- the whole page has ONE stroke operator and its five vector fills are
the legend swatches -- and paloaltocountyia.gov is unreachable from this
network.

HOWARD COUNTY IS THE SECOND COUNTY AND IT AGREES, SO THIS IS A PER-COUNTY FACT
RATHER THAN A FLEET-WIDE ERROR. It is also the CHEAP shape and the one to reach
for first: its own board page names a residence TOWN beside each of its three
supervisors, so the test is one page read and three point-in-polygon tests, with
no map, no PDF and no georeferencing. All three towns -- the county seat and two
others, far apart and each wholly inside one district -- land in the district the
county numbers them. Only the TOWN is recorded: a supervisor's street address is
never written down here or anywhere else in this repository, which is why
TOWN_COUNTIES carries places and not people.

THE PRECINCT ROUTE IS THE BEST OF THE THREE AND IT NEEDS NO FETCH AT ALL BEYOND
THE COUNTY'S OWN PAGE. Where a county names its own PRECINCTS beside each
supervisor -- Lyon County writes "District 1 - Precinct 9,10" in each member's
own title -- the test runs entirely against two files this instance already
ships: `ia-precincts.json` names every precinct in the county, and each
precinct's interior is sampled on a grid and tested against the supervisor
districts. It beats the town route on completeness, because a county's precincts
PARTITION it while its towns do not: Lyon has no town lying wholly inside its
fifth district, so the towns can only ever speak for four of five, while all ten
precincts are each wholly inside one district and every district is spoken for.

ITS ONE WEAKNESS IS NAMED RATHER THAN IGNORED: the precinct layer and the
supervisor layer come from the SAME publisher, so the precinct route cannot by
itself rule out that publisher having numbered both in its own order. What rules
it out is that a precinct's NAME is a filed name rather than an ordering, and
that the names carry towns -- so the towns' own census centroids are an
independent second witness, and on Lyon they agree with the precinct route on
every pairing they can speak to. RUN BOTH WHERE A PRECINCT NAME CARRIES A TOWN.

LINN COUNTY IS THE FIRST COUNTY MEASURED FROM CERTIFIED PER-PRECINCT RETURNS,
AND IT IS A NEGATIVE: THE TWO SIDES ARE NOT ONE PLAN UNDER TWO LABELS. Iowa's
Secretary of State publishes results through Clarity, and a Clarity archive's
`reports/detailxml.zip` carries every contest broken out per precinct -- so a
single-member district's contest names exactly the precincts entitled to vote in
it. Linn's own certified 2024 Primary (electionresults.iowa.gov/IA/Linn/121565/,
version 342004) runs one board contest, District 3, and all three party ballots
agree on the same 42 reporting units: 41 named precincts plus an Absentee
bucket, every one of the 41 present in this instance's shipped precinct layer.
Placed against the layer's three Linn districts, 36 of the 41 land in the
layer's district 3 and FIVE land wholly inside its district 2 -- Cedar Rapids
01, 04, 07 and 27 and Hiawatha 03, each by 166 to 308 interior sample cells with
no district-3 presence at all, which is a different line and not a digitisation
sliver. The layer's district 3 is a STRICT SUBSET of the county's District 3,
36 of 41 with nothing the other way, so no relabelling can reconcile them and
Linn stays withheld. This is the Butler shape reached by a different route, and
what it wants is the county's own current plan rather than another derivation.

THE NEXT PARAGRAPH IS WRONG AND IS KEPT UNDER ITS CORRECTION (2026-10-15).
It read the 2026-10-01 sweep as closing the certified-returns route for every
county but Linn. The sweep read each COUNTY's own election index, and the 2026
Primary (2 June 2026) is published under the STATE's election id, 126082, with
a sub-archive per county: electionresults.iowa.gov/IA/<County>/<eid>/<ver>/
reports/detailxml.zip, the county id and version read from
/IA/126082/<ver>/json/en/electionsettings.json, county names with underscores.
Every Plan 3 county has board contests there, broken out per precinct. Each
contest places one district directly, and one district left off the ballot can
be placed by elimination; two or more left off cannot. Butler, Madison, Sac and
Taylor are settled that way in PRECINCT_COUNTIES below. Linn's 2026 contests
put Cedar Rapids 01, 04, 07 and 27 and Hiawatha 03 in its District 2, where its
2024 District 3 had them, so its plan moved between the two primaries; Linn
stays withheld until the county's current plan is read.

THE ROUTE IS EXHAUSTED FOR IOWA AND THAT IS A MEASUREMENT RATHER THAN A GUESS.
Sweeping all 99 counties' Clarity election indexes on 2026-10-01, FIVE answer
with any election at all -- Henry, Jasper, Lee, Linn and Page -- and of those
only Linn's 2024 Primary carries a board contest; the STATE-level archive
(electionresults.iowa.gov/IA/) carries federal and statewide offices only, with
no board contest at any election and no precinct breakdown, which is the same
shape as Illinois's state election archive. So certified returns settle one
Iowa county and cannot settle the other sixteen.

THIS SCRIPT IS THE MEASUREMENT AND NOT A GATE. The map route needs a county map,
which most counties do not publish; the town route needs a county page that names
a place per district; the precinct route needs one that names precincts. None can
be run for the fleet, and the script says nothing about a county it has not been
pointed at. The question it leaves open is
the important one: 21 counties already shipping a member keyed to a district took
the same numbering on trust, and one county agreeing does not clear the others.
Where no county page names a place, the general instrument is certified
per-precinct returns from the Secretary of State -- every one of Iowa's 40
districted counties is PLAN 3 single-member, so a district's contest appears only
in its own precincts and the returns compose it.
"""
import json
import math
import sys

# Palo Alto County, the one county measured so far. PDF label positions are in
# the page's own points, read out of the content stream's Tm matrices.
MAP_LABELS = {1: (228.5, 195.7), 2: (286.1, 450.8), 3: (114.5, 481.8),
              4: (189.4, 626.7), 5: (374.4, 466.6)}
# (pdf x, pdf y) -> (lat, lon), the lat/lon being TIGERweb place centroids.
CONTROLS = {
    "Ayrshire":    ((116.3, 327.4), (43.0396124, -94.8339700)),
    "Curlew":      ((224.4, 233.8), (42.9796992, -94.7378004)),
    "Cylinder":    ((436.7, 401.5), (43.0902504, -94.5512293)),
    "Graettinger": ((210.4, 640.8), (43.2370202, -94.7504693)),
    "Mallard":     ((284.4, 170.4), (42.9393938, -94.6833939)),
    "Rodman":      ((469.8, 307.2), (43.0265836, -94.5273686)),
    "Ruthven":     (( 42.1, 469.2), (43.1300541, -94.8986909)),
}

# Linn County, measured from its own certified returns and REFUSED. The 41 named
# precincts the county's 2024 Primary reports under its County Board of
# Supervisors District 3 contest, all three party ballots agreeing. Recorded so
# the comparison below can be re-run offline: the external document is read
# once, here, and everything else is the shipped tree.
LINN_D3_PRECINCTS = [
    "Bertram Township",
    "Boulder-Buffalo",
    "Brown-Linn",
    "Cedar Rapids 01",
    "Cedar Rapids 04",
    "Cedar Rapids 07",
    "Cedar Rapids 27",
    "Fayette Township",
    "Franklin Township",
    "Grant Township",
    "Hiawatha 03",
    "Jackson Township",
    "Maine Township",
    "Marion 01",
    "Marion 02",
    "Marion 03",
    "Marion 04",
    "Marion 05",
    "Marion 06",
    "Marion 07",
    "Marion 08",
    "Marion 09",
    "Marion 10",
    "Marion 11",
    "Marion 12",
    "Marion 13",
    "Marion 14",
    "Marion 15",
    "Marion 16",
    "Marion 17",
    "Marion 18",
    "Marion Township 01",
    "Marion Township 02",
    "Monroe Township 01",
    "Monroe Township 02",
    "Mount Vernon 01",
    "Mount Vernon 02",
    "Otter Creek Township",
    "Robins",
    "Spring Grove Township",
    "Washington Township"
]
# The five the county puts in District 3 and the layer draws inside its own
# district 2. A STRICT SUBSET in one direction and nothing in the other, which
# is what rules out a renumbering.
LINN_DISAGREE = ("Cedar Rapids 01", "Cedar Rapids 04", "Cedar Rapids 07",
                 "Cedar Rapids 27", "Hiawatha 03")
PRECINCT_LAYER = "ia/data/app/ia-precincts.json"

COUNTY = "Palo Alto"
LAYER = "ia/data/app/ia-supervisor-districts.json"
# The pairing this script measured, so a rerun that disagrees is visible rather
# than quietly replacing it.
MEASURED = {1: "4", 2: "1", 3: "2", 4: "5", 5: "3"}

# The second county, and the CHEAP shape: where a county's own board page names
# a residence TOWN beside each supervisor, no map and no georeferencing are
# needed -- the town's own published centroid is the test point. Only the town
# is recorded. A supervisor's street address is never written down here or
# anywhere else in this repository, which is why this table carries places and
# not people. Towns are TIGERweb place centroids; the district is what the
# county's own page says.
#
# MONONA IS THE SAME ROUTE WITH A COMPLETE PARTITION BEHIND IT, and it is the
# strongest witness this route has produced. Its own supervisor-district map
# (mononacountyiowa.gov/files/supervisors/supervisor_district_map_38766.pdf) is
# a vector PDF whose lower half is TEXT: it names, per district, every township
# and city the district contains, so nothing on the drawing is read at all --
# not a fill, not a label position, not a pixel. The nineteen townships and the
# city of Onawa it lists are exactly the twenty county subdivisions TIGERweb
# publishes for the county, so the county's own statement partitions the county
# with nothing left over and nothing named twice, and every one of the twenty
# interior points lands in the district this table pairs it with. The map's own
# content dates itself ("Revised after 2020 Census") rather than its filename,
# and its legend names the same three supervisors in the same three districts
# as the gated roster, which is what makes it the plan in force rather than a
# superseded one.
TOWN_COUNTIES = {
    "Howard": {
        "source": "https://howardcounty.iowa.gov/board-of-supervisors/",
        "districts": 3,
        "towns": {
            "Cresco":       ("1", (43.3717458, -92.1162868)),
            "Lime Springs": ("2", (43.4498991, -92.2840640)),
            "Riceville":    ("3", (43.3619761, -92.5538710)),
        },
    },
    # HUMBOLDT'S OWN TWO MAPS, sent by the county on 2026-10-16 in answer to
    # this project's letter: "2021 BOS DISTRICT MAP" colours every PLSS
    # section by supervisor district and names each district's supervisor in
    # its legend, and "Humboldt County Voting Precincts REVISED", drawn to the
    # 2020 census, draws the six precincts with each one's population. Neither
    # names the other's numbers. The points below are TIGERweb's own interior
    # points, each tested against the colour the district map paints there:
    # a township's point against its centre sections (Weaver and Vernon are
    # split townships whose centres the map paints District 4; Renwick sits in
    # Vernon's south-east corner, which it paints District 5).
    #
    # THE PRECINCT ROUTE WAS MEASURED TOO AND IS NOT WHAT DECIDES THIS. Laid
    # side by side the district map's five colours are the precinct map's six
    # shapes -- District 1 Precinct 3, 2 Precinct 1, 3 Precinct 2, 4 Precincts
    # 4 and 5, 5 Precinct 6 -- and the populations agree (1,927, 1,915, 1,904,
    # 784 + 1,142 = 1,926 and 1,925). Against the shipped layers five of the
    # six precincts lie inside the same-numbered district, but Precinct 1 puts
    # 2 of its 964 interior samples inside this layer's district 1, 51 and 57 m
    # from the district line where both layers follow the city of Humboldt's
    # ragged edge -- past check_precincts' 30 m sliver allowance, which was
    # measured on Madison and is not widened here. So the pairing rests on the
    # twenty points, which speak for all five districts on their own.
    "Humboldt": {
        "source": "the county's 2021 supervisor district map, sent by the "
                  "county 2026-10-16",
        "districts": 5,
        "towns": {
            "Rutland township":  ("1", (42.7823461, -94.2761456)),
            "Rutland":           ("1", (42.7614016, -94.2951703)),
            "Corinth township":  ("2", (42.6825145, -94.2718154)),
            "Beaver township":   ("3", (42.6824016, -94.1415191)),
            "Wacousta township": ("4", (42.8702791, -94.3644591)),
            "Delana township":   ("4", (42.8638615, -94.2663708)),
            "Humboldt township": ("4", (42.8693050, -94.1377566)),
            "Vernon township":   ("4", (42.8638209, -94.0307378)),
            "Avery township":    ("4", (42.7815563, -94.4037827)),
            "Weaver township":   ("4", (42.6886855, -94.3842425)),
            "Bode":              ("4", (42.8679839, -94.2862414)),
            "Ottosen":           ("4", (42.8977481, -94.3760040)),
            "Bradgate":          ("4", (42.8031545, -94.4205702)),
            "Livermore":         ("4", (42.8678233, -94.1838028)),
            "Grove township":    ("5", (42.7697232, -94.1460052)),
            "Lake township":     ("5", (42.7756699, -94.0308067)),
            "Norway township":   ("5", (42.6881628, -94.0307891)),
            "Hardy":             ("5", (42.8101695, -94.0511996)),
            "Renwick":           ("5", (42.8269260, -93.9813427)),
            "Thor":              ("5", (42.6880998, -94.0496011)),
        },
    },
    "Monona": {
        "source": "https://mononacountyiowa.gov/files/supervisors/"
                  "supervisor_district_map_38766.pdf",
        "districts": 3,
        "towns": {
            "Ashton":        ("1", (42.0889412, -96.0903664)),
            "Belvidere":     ("1", (41.9862474, -95.9663895)),
            "Center":        ("1", (42.0925902, -95.8262991)),
            "Fairview":      ("1", (42.1803438, -96.2970697)),
            "Franklin":      ("1", (41.9905909, -96.0935195)),
            "Grant":         ("1", (42.1754833, -95.9450839)),
            "Kennebec":      ("1", (42.0769620, -95.9732708)),
            "Lake":          ("1", (42.1642791, -96.2040485)),
            "Lincoln":       ("1", (42.0773247, -96.2040064)),
            "Sherman":       ("1", (41.8982190, -96.0832369)),
            "Sioux":         ("1", (41.9138232, -95.9535027)),
            "West Fork":     ("1", (42.1797571, -96.0908998)),
            "Cooper":        ("2", (42.1621131, -95.7232194)),
            "Jordan":        ("2", (41.9976634, -95.8433519)),
            "Maple":         ("2", (42.1682353, -95.8542875)),
            "Soldier":       ("2", (42.0044272, -95.7404976)),
            "Spring Valley": ("2", (41.9053936, -95.8444687)),
            "St. Clair":     ("2", (42.0778832, -95.7288008)),
            "Willow":        ("2", (41.8963162, -95.7288486)),
            "Onawa":         ("3", (42.0264757, -96.0909168)),
        },
    },
}

# THE PRECINCT ROUTE. Where a county names its own PRECINCTS beside each
# supervisor, the test needs nothing but two files this instance already ships.
# Keys are the precinct layer's own names; values are the district the COUNTY
# puts that precinct in. A county's precincts partition it, so unlike the town
# route this can speak for every district.
PRECINCT_COUNTIES = {
    # THE CERTIFIED 2026 PRIMARY (see the module docstring's correction). The
    # county is not naming these precincts on a page: the Secretary of State's
    # certified returns list the precincts voting in each supervisor contest,
    # and the names below are this instance's precinct layer's spelling of
    # them. `by_elimination` is the one district not on that ballot; its
    # precincts are the ones no contest named.
    "Butler": {
        "source": "https://electionresults.iowa.gov/IA/Butler/126094/374762/reports/detailxml.zip",
        "districts": 3,
        "by_elimination": "1",
        "precincts": {
            "2-CL":                                  "1",
            "6-SR":                                  "1",
            "1-GR":                                  "2",
            "3-DU":                                  "2",
            "4-AL":                                  "2",
            "5-AP":                                  "3",
            "7-PB":                                  "3",
            "8-NH":                                  "3",
        },
    },
    "Madison": {
        "source": "https://electionresults.iowa.gov/IA/Madison/126143/375499/reports/detailxml.zip",
        "districts": 3,
        "by_elimination": "2",
        "precincts": {
            "Grand River-Monroe-Webster-Lincoln SW": "1",
            "Jackson-Douglas-Lincoln NW":            "1",
            "Penn-Madison":                          "1",
            "Walnut-Ohio":                           "1",
            "Lincoln NE":                            "2",
            "Winterset 1 North Ward":                "2",
            "Winterset 2 South Ward":                "2",
            "Jefferson-Lee":                         "3",
            "South":                                 "3",
            "Union-Crawford-Scott-Lincoln SE":       "3",
        },
    },
    "Sac": {
        "source": "https://electionresults.iowa.gov/IA/Sac/126163/374521/reports/detailxml.zip",
        "districts": 3,
        "by_elimination": "1",
        "precincts": {
            "Early Pct 3":                           "1",
            "Odebolt Pct 6":                         "1",
            "Schaller Pct 1":                        "1",
            "Lytton Pct 5":                          "2",
            "Nemaha Pct 2":                          "2",
            "Sac City Pct 4":                        "2",
            "Auburn Pct 8":                          "3",
            "Lake View Pct 7":                       "3",
            "Wall Lake Pct 9":                       "3",
        },
    },
    # FRANKLIN (2026-12-14): the layer's Franklin districts are the county's
    # own 2022 plan, built from these same precincts
    # (build_county_supplied_supervisor_districts.py), so this check is the
    # numbering half only. The 2024 general voted District 3 in exactly the
    # four precincts named for it here.
    "Franklin": {
        "source": "https://electionresults.iowa.gov/IA/Franklin/126117/374876/reports/detailxml.zip",
        "districts": 3,
        "by_elimination": "3",
        "precincts": {
            "Geneva/Ingham/East Mott":               "1",
            "Grant/Osceola":                         "1",
            "Hamilton/Reeve":                        "1",
            "Hampton 2":                             "1",
            "Marion":                                "1",
            "Hampton 1":                             "2",
            "Hampton 3":                             "2",
            "Hampton 4":                             "2",
            "Oakland/Morgan/Lee":                    "3",
            "Richland/Ross/West Fork":               "3",
            "West Mott":                             "3",
            "Wisner/Scott":                          "3",
        },
    },
    "Taylor": {
        "source": "https://electionresults.iowa.gov/IA/Taylor/126169/374410/reports/detailxml.zip",
        "districts": 3,
        "by_elimination": "2",
        "precincts": {
            "Precinct 1":                            "1",
            "Precinct 4":                            "1",
            "Precinct 5":                            "1",
            "Precinct 2":                            "2",
            "Precinct 3":                            "3",
        },
    },
    "Lyon": {
        "source": "https://lyoncounty.iowa.gov/supervisors/",
        "districts": 5,
        # The county writes the precinct numbers into each member's own title:
        # "District 1 - Precinct 9,10", and so on through all ten precincts.
        "precincts": {
            "Pct 9 Lester":        "1",
            "Pct 10 Larchwood":    "1",
            "Pct 6 Inwood":        "2",
            "Pct 7 Logan S":       "2",
            "Pct 8 Logan N":       "2",
            "Pct 1 George":        "3",
            "Pct 2 Little Rock":   "3",
            "Pct 4 Rock Rapids S": "4",
            "Pct 5 Doon":          "4",
            "Pct 3 Rock Rapids N": "5",
        },
        # The independent half: six towns each lying wholly inside one of those
        # precincts, from TIGERweb's own place centroids. They can only speak
        # for four of the five districts -- Rock Rapids is split between the
        # county's District 4 and 5, so no town names either -- which is why
        # they corroborate the precincts rather than standing alone.
        "towns": {
            "Lester":      ("1", (43.4402929, -96.3314163)),
            "Larchwood":   ("1", (43.4546482, -96.4363405)),
            "Inwood":      ("2", (43.3092095, -96.4343566)),
            "George":      ("3", (43.3418726, -96.0032567)),
            "Little Rock": ("3", (43.4470661, -95.8804342)),
            "Doon":        ("4", (43.2789717, -96.2329074)),
        },
    },
    # THE CERTIFIED 2024 GENERAL AND 2026 PRIMARY TOGETHER (2026-10-26). Each
    # county below is read from BOTH of the Secretary of State's certified
    # returns: the 2024 general election (state election 122299, one
    # sub-archive per county) and the 2026 primary (state election 126082).
    # A plan 3 county elects its supervisors in staggered terms, so the two
    # ballots between them carry a contest for every one of its districts and
    # no district is placed by elimination. A precinct named in both elections
    # is named in the SAME district both times, which is what says the county
    # did not redraw between them; Franklin and Bremer fail that test and are
    # not here, and Linn's 2024 primary already showed it moved.
    "Adair": {
        "source": ("https://electionresults.iowa.gov/IA/Adair/122323/354568/reports/detailxml.zip"
                   " and https://electionresults.iowa.gov/IA/Adair/126083/374896/reports/detailxml.zip"),
        "districts": 5,
        "precincts": {
            "1NW ADAIR":      "1",
            "2NE STUART":     "2",
            "3SW FONTANELLE": "3",
            "4SE ORIENT":     "4",
            "5GF GREENFIELD": "5",
        },
    },
    "Calhoun": {
        "source": ("https://electionresults.iowa.gov/IA/Calhoun/122335/354812/reports/detailxml.zip"
                   " and https://electionresults.iowa.gov/IA/Calhoun/126095/375293/reports/detailxml.zip"),
        "districts": 3,
        "precincts": {
            "01 Butler Williams":                                                 "1",
            "02 Lincoln Manson Sherman N. Greenfield":                            "1",
            "05 Calhoun Elm Grove Jackson S. Lake Creek Lake City":               "2",
            "06 Reading Union S. Logan":                                          "2",
            "03 Center Garfield Twin Lakes N. Lake Creek N. Logan Rockwell City": "3",
            "04 Cedar S. Greenfield":                                             "3",
        },
    },
    "Cerro Gordo": {
        "source": ("https://electionresults.iowa.gov/IA/Cerro_Gordo/122339/355829/reports/detailxml.zip"
                   " and https://electionresults.iowa.gov/IA/Cerro_Gordo/126099/375434/reports/detailxml.zip"),
        "districts": 3,
        "precincts": {
            "Mason City W2 P2":                    "1",
            "Mason City W3 P1":                    "1",
            "Mason City W3 P2":                    "1",
            "Mason City W3 P3":                    "1",
            "Mason City W4 P2":                    "1",
            "Mason City W4 P3":                    "1",
            "Clear Lake Ward 1":                   "2",
            "Clear Lake Ward 2":                   "2",
            "Clear Lake Ward 3":                   "2",
            "Clear Lake/Grant/Union Twps Pct":     "2",
            "Geneseo/Dougherty Twps Pct":          "2",
            "Grimes Twp Pct":                      "2",
            "Lake/Lincoln Twps Pct":               "2",
            "Mason S/Bath/Portland/Owen Twps Pct": "2",
            "Mt Vernon/Pleasant Valley Twps Pct":  "2",
            "Falls Twp Pct":                       "3",
            "Lime Creek/Mason N Twps Pct":         "3",
            "Mason City W1 P1":                    "3",
            "Mason City W1 P2":                    "3",
            "Mason City W1 P3":                    "3",
            "Mason City W2 P1":                    "3",
            "Mason City W2 P3":                    "3",
            "Mason City W4 P1":                    "3",
        },
    },
    "Floyd": {
        "source": ("https://electionresults.iowa.gov/IA/Floyd/122356/354732/reports/detailxml.zip"
                   " and https://electionresults.iowa.gov/IA/Floyd/126116/375869/reports/detailxml.zip"),
        "districts": 3,
        "precincts": {
            "Charles City 1 (Courthouse)":                 "1",
            "Scott-Union-Pleasant Grove":                  "1",
            "Ulster-St Charles South-Riverton":            "1",
            "Charles City 2 (Messiah)":                    "2",
            "Charles City 3 - St Charles North (Trinity)": "2",
            "Rock Grove":                                  "3",
            "Rockford":                                    "3",
            "Rudd-Floyd-Cedar-Niles":                      "3",
        },
    },
    "Guthrie": {
        "source": ("https://electionresults.iowa.gov/IA/Guthrie/122361/355068/reports/detailxml.zip"
                   " and https://electionresults.iowa.gov/IA/Guthrie/126121/374563/reports/detailxml.zip"),
        "districts": 5,
        "precincts": {
            "Bayard Precinct":         "1",
            "Casey Precinct":          "1",
            "Yale Precinct":           "2",
            "Panora Precinct":         "3",
            "Guthrie Center Precinct": "4",
            "Stuart Precinct":         "5",
        },
    },
    "Hamilton": {
        "source": ("https://electionresults.iowa.gov/IA/Hamilton/122362/354817/reports/detailxml.zip"
                   " and https://electionresults.iowa.gov/IA/Hamilton/126122/374897/reports/detailxml.zip"),
        "districts": 3,
        "precincts": {
            "Pct 1 WC 1":      "1",
            "Pct 3 WC 3":      "1",
            "Pct 2 WC 2":      "2",
            "Pct 4 Northwest": "2",
            "Pct 5 Northeast": "2",
            "Pct 6 Southwest": "3",
            "Pct 7 Southeast": "3",
        },
    },
    "Kossuth": {
        "source": ("https://electionresults.iowa.gov/IA/Kossuth/122377/354949/reports/detailxml.zip"
                   " and https://electionresults.iowa.gov/IA/Kossuth/126137/374609/reports/detailxml.zip"),
        "districts": 5,
        # AL1: 3 of its 953 interior samples fall in another of this
        # layer's districts, the farthest 56 m from the majority
        # district's edge (measured 2026-10-26). The precinct and district
        # layers are simplified separately, so that is the two drawings
        # parting, not a precinct the plan splits.
        "slivers": {"AL1": 60},
        "precincts": {
            "CR RV":       "1",
            "GF WM":       "1",
            "IV":          "1",
            "LV SM":       "1",
            "PR WL":       "1",
            "AL1":         "2",
            "AL4":         "2",
            "CR 2":        "2",
            "AL2":         "3",
            "AL3":         "3",
            "CR 1":        "3",
            "EG GT HS SW": "4",
            "GW SN":       "4",
            "HB LY LN SF": "4",
            "RM":          "4",
            "BF GM PT":    "5",
            "BT":          "5",
            "FT LC":       "5",
            "PC":          "5",
            "UN CR":       "5",
        },
    },
    "Lee": {
        "source": ("https://electionresults.iowa.gov/IA/Lee/122378/354624/reports/detailxml.zip"
                   " and https://electionresults.iowa.gov/IA/Lee/126138/374385/reports/detailxml.zip"),
        "districts": 5,
        # FM 2: 3 of its 1054 interior samples fall in another of this
        # layer's districts, the farthest 45 m from the majority
        # district's edge (measured 2026-10-26). The precinct and district
        # layers are simplified separately, so that is the two drawings
        # parting, not a precinct the plan splits.
        "slivers": {"FM 2": 50},
        "precincts": {
            "GREEN BAY DENMARK PLEASANT RIDGE":    "1",
            "MARION FRANKLIN":                     "1",
            "WASHINGTON":                          "1",
            "WEST POINT":                          "1",
            "FM 1":                                "2",
            "FM 2":                                "2",
            "FM 3":                                "2",
            "FM4B":                                "2",
            "CEDAR CHARLESTON HARRISON VAN BUREN": "3",
            "FM 4A":                               "3",
            "FM5/Madison Twp/JF Twp":              "3",
            "JEFFERSON WEST MONTROSE":             "3",
            "DES MOINES JACKSON":                  "4",
            "EAST MONTROSE":                       "4",
            "KE2B":                                "4",
            "KE4":                                 "4",
            "KE6":                                 "4",
            "KE1":                                 "5",
            "KE2A":                                "5",
            "KE3":                                 "5",
            "KE5":                                 "5",
            "KE7":                                 "5",
        },
    },
    "Montgomery": {
        "source": ("https://electionresults.iowa.gov/IA/Montgomery/122391/354851/reports/detailxml.zip"
                   " and https://electionresults.iowa.gov/IA/Montgomery/126151/375637/reports/detailxml.zip"),
        "districts": 5,
        "precincts": {
            "Ward1 Pilot Grove Frankfort RO Twp":              "1",
            "Ward2 Sherman RO Twp":                            "2",
            "Ward3 Sherman Pilot Grove Frankfort RO Twp":      "3",
            "4 Grfld Lncln Sher Pilot Grove Twp Elliott":      "4",
            "6 West Grant Frankfort Scott Twp Coburg Stanton": "4",
            "5 Pilot Grove Douglas Twp Grant":                 "5",
            "7 Scott East Frankfort Washington Twp Villisca":  "5",
        },
    },
    "Palo Alto": {
        "source": ("https://electionresults.iowa.gov/IA/Palo_Alto/122396/354537/reports/detailxml.zip"
                   " and https://electionresults.iowa.gov/IA/Palo_Alto/126156/374705/reports/detailxml.zip"),
        "districts": 5,
        "precincts": {
            "MAL, EL, RL, BO, GO, pt SL":          "1",
            "WB, pt FV":                           "1",
            "Emmetsburg Ward 1":                   "2",
            "Emmetsburg Ward 2":                   "2",
            "EM3, EM, pt SL, pt HL, pt LI, pt WL": "3",
            "GR, pt WL, pt LI":                    "4",
            "RV, pt HL":                           "4",
            "EM4, FR, NV, FF, VN, IN, pt FV":      "5",
        },
    },
    "Warren": {
        "source": ("https://electionresults.iowa.gov/IA/Warren/122413/355814/reports/detailxml.zip"
                   " and https://electionresults.iowa.gov/IA/Warren/126173/375855/reports/detailxml.zip"),
        "districts": 5,
        "precincts": {
            "Cumming/WDM":   "1",
            "Greenfield 2":  "1",
            "Jackson":       "1",
            "Jefferson":     "1",
            "Linn":          "1",
            "Norwalk 1":     "1",
            "Norwalk 2":     "1",
            "Norwalk 7":     "1",
            "Virginia":      "1",
            "Des Moines 73": "2",
            "Des Moines 74": "2",
            "Greenfield 3":  "2",
            "Norwalk 3":     "2",
            "Norwalk 4":     "2",
            "Norwalk 5":     "2",
            "Norwalk 6":     "2",
            "Greenfield 1":  "3",
            "Greenfield 4":  "3",
            "Indianola 3":   "3",
            "Indianola 4":   "3",
            "Indianola 6":   "3",
            "Lincoln 1":     "3",
            "Squaw Creek":   "3",
            "White Oak":     "3",
            "Indianola 1":   "4",
            "Indianola 2":   "4",
            "Indianola 5":   "4",
            "Indianola 7":   "4",
            "Indianola 8":   "4",
            "Lincoln 2":     "4",
            "Allen 2":       "5",
            "Allen 3":       "5",
            "Belmont":       "5",
            "Liberty":       "5",
            "Lincoln 3":     "5",
            "Otter":         "5",
            "Palmyra":       "5",
            "Richland":      "5",
            "Union":         "5",
            "White Breast":  "5",
        },
    },
    "Webster": {
        "source": ("https://electionresults.iowa.gov/IA/Webster/122416/354700/reports/detailxml.zip"
                   " and https://electionresults.iowa.gov/IA/Webster/126176/374747/reports/detailxml.zip"),
        "districts": 5,
        # FD #11: 5 of its 950 interior samples fall in another of this
        # layer's districts, the farthest 36 m from the majority
        # district's edge (measured 2026-10-26). The precinct and district
        # layers are simplified separately, so that is the two drawings
        # parting, not a precinct the plan splits.
        "slivers": {"FD #11": 40},
        "precincts": {
            "Badger-Cooper-Newark Township":                         "1",
            "Colfax-Hardin-Washington-Webster-Yell Township":        "1",
            "FD #10":                                                "1",
            "FD #11":                                                "1",
            "Burnside-Elkhorn-Otho-Pleasant Valley-Sumner Township": "2",
            "Clay-Fulton-Johnson-Roland Township":                   "2",
            "Dayton Township":                                       "2",
            "Gowrie-Lost Grove Township":                            "2",
            "FD # 7":                                                "3",
            "FD # 8":                                                "3",
            "FD # 9":                                                "3",
            "FD #12":                                                "3",
            "FD # 1":                                                "4",
            "FD # 2":                                                "4",
            "FD # 3":                                                "4",
            "FD # 6":                                                "4",
            "Deer Creek-Jackson Township":                           "5",
            "FD # 4 & Douglas Township":                             "5",
            "FD # 5":                                                "5",
        },
    },
    "Winneshiek": {
        "source": ("https://electionresults.iowa.gov/IA/Winneshiek/122418/354579/reports/detailxml.zip"
                   " and https://electionresults.iowa.gov/IA/Winneshiek/126178/374752/reports/detailxml.zip"),
        "districts": 5,
        # DEW5: 2 of its 895 interior samples fall in another of this
        # layer's districts, the farthest 52 m from the majority
        # district's edge (measured 2026-10-26). The precinct and district
        # layers are simplified separately, so that is the two drawings
        # parting, not a precinct the plan splits.
        "slivers": {"DEW5": 60},
        "precincts": {
            "FR BO OR BL & MA": "1",
            "HE HI CN PL & GL": "1",
            "DEW1 & DETSUP2":   "2",
            "DEW2":             "2",
            "DEW3A":            "2",
            "DEW3B":            "3",
            "DEW4":             "3",
            "DEW5":             "3",
            "DETSUP4 & SR":     "4",
            "FR BM & MI":       "4",
            "CA WA & JA":       "5",
            "LI & SU":          "5",
        },
    },
    "Worth": {
        "source": ("https://electionresults.iowa.gov/IA/Worth/122420/354762/reports/detailxml.zip"
                   " and https://electionresults.iowa.gov/IA/Worth/126180/375743/reports/detailxml.zip"),
        "districts": 3,
        "precincts": {
            "Grafton Barton Deer Creek Union Grove": "1",
            "Manly Lincoln":                         "1",
            "Fertile":                               "2",
            "Hanlontown Danville":                   "2",
            "Joice Bristol Silver Lake Hartland":    "2",
            "Kensett Brookfield":                    "2",
            "Northwood Grove Hartland":              "3",
        },
    },
}

PRECINCTS = "ia/data/app/ia-precincts.json"
GRID = 40

LAT0 = 43.1
KX = math.cos(math.radians(LAT0)) * 111.320
KY = 111.0


def to_km(lat, lon):
    return lon * KX, lat * KY


def fit(keys):
    """Best similarity transform from page points to kilometres."""
    src = [CONTROLS[k][0] for k in keys]
    dst = [to_km(*CONTROLS[k][1]) for k in keys]
    n = len(src)
    px = sum(p[0] for p in src) / n
    py = sum(p[1] for p in src) / n
    qx = sum(q[0] for q in dst) / n
    qy = sum(q[1] for q in dst) / n
    a = b = den = 0.0
    for (x, y), (u, v) in zip(src, dst):
        x, y, u, v = x - px, y - py, u - qx, v - qy
        a += x * u + y * v
        b += x * v - y * u
        den += x * x + y * y
    a, b = a / den, b / den

    def apply(x, y):
        X, Y = x - px, y - py
        return a * X - b * Y + qx, b * X + a * Y + qy

    res = [math.hypot(*(lambda t, q: (t[0] - q[0], t[1] - q[1]))(apply(*p), q))
           for p, q in zip(src, dst)]
    rms = (sum(r * r for r in res) / n) ** 0.5
    return apply, rms, math.degrees(math.atan2(b, a))


def polygons(county=COUNTY, expect=None):
    with open(LAYER, encoding="utf-8") as f:
        g = json.load(f)
    out = {f["properties"]["DISTRICT"]: f["geometry"] for f in g["features"]
           if f["properties"].get("COUNTY") == county}
    if len(out) != (expect if expect is not None else len(MAP_LABELS)):
        sys.exit("check-county-district-numbering: FAIL -- %s draws %d district(s) "
                 "for %s and the map carries %d label(s)"
                 % (LAYER, len(out), county,
                    expect if expect is not None else len(MAP_LABELS)))
    return out


def contains(lon, lat, geom):
    parts = ([geom["coordinates"]] if geom["type"] == "Polygon"
             else geom["coordinates"])
    for part in parts:
        odd = False
        for ring in part:
            for i in range(len(ring) - 1):
                x1, y1 = ring[i][:2]
                x2, y2 = ring[i + 1][:2]
                if (y1 > lat) != (y2 > lat):
                    if lon < x1 + (lat - y1) * (x2 - x1) / (y2 - y1):
                        odd = not odd
        if odd:
            return True
    return False


def place(apply, polys):
    out = {}
    for label, (x, y) in sorted(MAP_LABELS.items()):
        xk, yk = apply(x, y)
        lat, lon = yk / KY, xk / KX
        hit = [d for d, geom in polys.items() if contains(lon, lat, geom)]
        out[label] = hit[0] if len(hit) == 1 else "/".join(hit) or "none"
    return out


def check_towns():
    """The town route: one page read, no map. Prints the pairing each county's
    own places imply and whether that pairing is a clean bijection -- which is
    what makes it trustworthy, exactly as the map route's bijection is. Returns
    the number of counties whose own numbering agrees with this layer's."""
    agreeing = 0
    for county, rec in sorted(TOWN_COUNTIES.items()):
        towns = rec["towns"]
        polys = polygons(county, expect=rec["districts"])
        implied = {}
        bad = []
        for town, (claimed, (lat, lon)) in sorted(towns.items()):
            hit = [d for d, geom in polys.items() if contains(lon, lat, geom)]
            got = hit[0] if len(hit) == 1 else "/".join(hit) or "none"
            print("  %s: %s sits in this layer's district %s; the county puts "
                  "its District %s there" % (county, town, got, claimed))
            if implied.setdefault(claimed, got) != got:
                bad.append("the county's District %s reaches this layer's %s "
                           "and %s" % (claimed, implied[claimed], got))
        if len(set(implied.values())) != len(implied):
            bad.append("two of the county's districts land in one of this "
                       "layer's")
        if len(implied) != rec["districts"]:
            bad.append("only %d of the county's %d district(s) are spoken for"
                       % (len(implied), rec["districts"]))
        pairing = ", ".join("%s->%s" % (c, implied[c]) for c in sorted(implied))
        if bad:
            print("check-county-district-numbering: %s -- NO PAIRING: %s (%s)"
                  % (county, "; ".join(bad), rec["source"]))
            continue
        same = sum(1 for c, d in implied.items() if c == d)
        if same == len(implied):
            agreeing += 1
        print("check-county-district-numbering: %s -- %d place(s) agree on "
              "county->layer %s, %d of %d number(s) the same (%s)"
              % (county, len(towns), pairing, same, len(implied), rec["source"]))
    return agreeing


def interior_points(geom, grid=GRID):
    """Points provably inside a polygon: a grid over its own bounding box,
    kept only where the point-in-polygon test says inside."""
    parts = ([geom["coordinates"]] if geom["type"] == "Polygon"
             else geom["coordinates"])
    xs = [c[0] for part in parts for ring in part for c in ring]
    ys = [c[1] for part in parts for ring in part for c in ring]
    out = []
    for i in range(1, grid):
        x = min(xs) + (max(xs) - min(xs)) * i / grid
        for j in range(1, grid):
            y = min(ys) + (max(ys) - min(ys)) * j / grid
            if contains(x, y, geom):
                out.append((x, y))
    return out


SLIVER_M = 30


def edge_distance(lon, lat, geom):
    """Metres from a point to the nearest edge of a polygon or multipolygon."""
    parts = ([geom["coordinates"]] if geom["type"] == "Polygon"
             else geom["coordinates"])
    kx = math.cos(math.radians(lat)) * 111320.0
    ky = 111000.0
    best = float("inf")
    for part in parts:
        for ring in part:
            for a, b in zip(ring, ring[1:]):
                ax, ay = (a[0] - lon) * kx, (a[1] - lat) * ky
                bx, by = (b[0] - lon) * kx, (b[1] - lat) * ky
                dx, dy = bx - ax, by - ay
                t = -(ax * dx + ay * dy) / ((dx * dx + dy * dy) or 1.0)
                t = max(0.0, min(1.0, t))
                best = min(best, math.hypot(ax + t * dx, ay + t * dy))
    return best


def check_precincts():
    """The precinct route: the county's own page names its precincts per
    district, and both the precincts and the districts are files this instance
    already ships. Returns the number of counties whose own numbering agrees
    with this layer's."""
    with open(PRECINCTS, encoding="utf-8") as f:
        pfile = json.load(f)
    agreeing = 0
    for county, rec in sorted(PRECINCT_COUNTIES.items()):
        polys = polygons(county, expect=rec["districts"])
        shipped = {f["properties"]["name"]: f["geometry"]
                   for f in pfile["features"]
                   if f["properties"].get("county") == county}
        claimed = rec["precincts"]
        missing = sorted(set(claimed) - set(shipped))
        extra = sorted(set(shipped) - set(claimed))
        if missing or extra:
            print("check-county-district-numbering: %s -- NO PAIRING: the "
                  "county's list and the shipped precincts are not the same "
                  "set (county only: %s; layer only: %s) (%s)"
                  % (county, ", ".join(missing) or "none",
                     ", ".join(extra) or "none", rec["source"]))
            continue
        implied = {}
        bad = []
        for name in sorted(claimed, key=lambda n: claimed[n]):
            pts = interior_points(shipped[name])
            hits, where = {}, {}
            for x, y in pts:
                hit = [d for d, g in polys.items() if contains(x, y, g)]
                key = hit[0] if len(hit) == 1 else "/".join(hit) or "none"
                hits[key] = hits.get(key, 0) + 1
                where.setdefault(key, []).append((x, y))
            real = {k: v for k, v in hits.items() if k != "none"}
            got = max(real, key=real.get) if real else "none"
            # A precinct straddling two districts would be the county and the
            # layer describing different plans rather than numbering one -- the
            # Butler case -- so it is reported rather than resolved by majority.
            # EXCEPT A SLIVER ALONG THE DISTRICT LINE: the two layers are
            # simplified separately, so where a district line follows a
            # precinct line the two drawings part by metres. Measured on
            # Madison 2026-10-15, ten stray samples of 4,700, every one within
            # 19 m of the district line it crossed. A minority every sample of
            # which is within SLIVER_M of the majority district's own edge is
            # printed and not counted; one sample farther in is a straddle.
            spread = []
            for k in sorted(real):
                if k == got:
                    continue
                far = max(edge_distance(x, y, polys[got])
                          for x, y in where[k])
                # A WIDER SLIVER IS DECLARED PER PRECINCT, never by raising
                # SLIVER_M for every county. Each entry names the metres it was
                # measured at, and one that is no longer needed says so.
                allowed = (rec.get("slivers") or {}).get(name, SLIVER_M)
                if far <= SLIVER_M < allowed:
                    print("  %s: %s -- its declared %d m sliver allowance is no "
                          "longer needed (%.0f m now); retire it"
                          % (county, name, allowed, far))
                if far <= allowed:
                    print("  %s: %s -- %d sample(s) in this layer's district %s, "
                          "all within %.0f m of district %s's edge, read as a "
                          "drawing sliver%s" % (county, name, real[k], k, far, got,
                          "" if far <= SLIVER_M else
                          " under its declared %d m allowance" % allowed))
                else:
                    spread.append(k)
            print("  %s: %s lies in this layer's district %s%s; the county puts "
                  "its District %s there (%d interior point(s))"
                  % (county, name, got,
                     " AND " + ", ".join(spread) if spread else "",
                     claimed[name], len(pts)))
            if spread:
                bad.append("%s straddles this layer's %s"
                           % (name, ", ".join([got] + spread)))
            if implied.setdefault(claimed[name], got) != got:
                bad.append("the county's District %s reaches this layer's %s "
                           "and %s" % (claimed[name], implied[claimed[name]], got))
        if len(set(implied.values())) != len(implied):
            bad.append("two of the county's districts land in one of this "
                       "layer's")
        if len(implied) != rec["districts"]:
            bad.append("only %d of the county's %d district(s) are spoken for"
                       % (len(implied), rec["districts"]))
        pairing = ", ".join("%s->%s" % (c, implied[c])
                            for c in sorted(implied, key=int))
        if bad:
            print("check-county-district-numbering: %s -- NO PAIRING: %s (%s)"
                  % (county, "; ".join(bad), rec["source"]))
            continue
        same = sum(1 for c, d in implied.items() if c == d)
        if same == len(implied):
            agreeing += 1
        print("check-county-district-numbering: %s -- %d precinct(s), each "
              "wholly inside one district, agree on county->layer %s, %d of %d "
              "number(s) the same (%s)"
              % (county, len(claimed), pairing, same, len(implied),
                 rec["source"]))
        if rec.get("by_elimination"):
            print("  %s: the county's District %s was not on the ballot read, so "
                  "it is placed by elimination -- the precincts no contest named"
                  % (county, rec["by_elimination"]))
        # The independent half. The towns cannot speak for every district, so
        # they confirm or contradict rather than deciding.
        towns = rec.get("towns") or {}
        if towns:
            agree = []
            for town, (cd, (lat, lon)) in sorted(towns.items()):
                hit = [d for d, g in polys.items() if contains(lon, lat, g)]
                got = hit[0] if len(hit) == 1 else "/".join(hit) or "none"
                agree.append(got == implied.get(cd))
                print("  %s: %s sits in this layer's district %s; the precincts "
                      "put the county's District %s at %s"
                      % (county, town, got, cd, implied.get(cd)))
            print("check-county-district-numbering: %s -- %d of %d town(s) "
                  "independently agree with the precinct pairing"
                  % (county, sum(agree), len(agree)))
    return agreeing


def precinct_majority(county, polys, grid=18):
    """Which of `polys` each of the county's shipped precincts mostly lies in.

    A precinct's own interior is sampled on a grid and each sample tested
    against every district, so a precinct is placed by where its GROUND is
    rather than by one representative point -- which is what lets a genuine
    split be told from a digitisation sliver.
    """
    with open(PRECINCT_LAYER, encoding="utf-8") as f:
        g = json.load(f)
    out = {}
    for feat in g["features"]:
        if feat["properties"].get("county") != county:
            continue
        geom = feat["geometry"]
        parts = ([geom["coordinates"]] if geom["type"] == "Polygon"
                 else geom["coordinates"])
        xs = [c[0] for part in parts for ring in part for c in ring]
        ys = [c[1] for part in parts for ring in part for c in ring]
        hits = {}
        for i in range(grid):
            for j in range(grid):
                lon = min(xs) + (max(xs) - min(xs)) * (i + 0.5) / grid
                lat = min(ys) + (max(ys) - min(ys)) * (j + 0.5) / grid
                if not contains(lon, lat, geom):
                    continue
                for d, dgeom in polys.items():
                    if contains(lon, lat, dgeom):
                        hits[d] = hits.get(d, 0) + 1
        if hits:
            out[feat["properties"]["name"]] = max(hits, key=hits.get)
    return out


def check_linn():
    """Re-prove Linn's REFUSAL offline, against the shipped tree.

    The county's own certified returns are read once, into
    LINN_D3_PRECINCTS. Everything here is this instance's own files, so the
    check fails the day either layer is redrawn -- which is exactly when
    somebody should re-read the county's plan rather than trust this record.

    THE SUBSET IS EXACT IN BOTH DIRECTIONS, which is what rules out a
    renumbering rather than merely suggesting one: the layer's district 3
    holds 36 precincts, every one of them among the county's 41, and there is
    no precinct anywhere in the layer's district 3 that the county's District 3
    leaves out. Broken on purpose three ways it fails three ways -- a
    disagreeing precinct dropped from the record, a precinct added that the
    layer puts in another district, and a precinct named that this instance
    does not draw at all.
    """
    polys = polygons("Linn", expect=3)
    mostly = precinct_majority("Linn", polys)
    missing = [n for n in LINN_D3_PRECINCTS if n not in mostly]
    if missing:
        sys.exit("check-county-district-numbering: FAIL -- Linn's certified "
                 "District 3 names %d precinct(s) this instance no longer "
                 "draws: %s" % (len(missing), ", ".join(sorted(missing))))
    canvass = set(LINN_D3_PRECINCTS)
    layer3 = {n for n, d in mostly.items() if d == "3"}
    extra = sorted(layer3 - canvass)
    disagree = sorted(canvass - layer3)
    if extra:
        sys.exit("check-county-district-numbering: FAIL -- the layer's Linn "
                 "district 3 is no longer a subset of the county's District 3; "
                 "it now also holds %s. The two plans have moved, so re-read "
                 "the county's own plan." % ", ".join(extra))
    if tuple(disagree) != LINN_DISAGREE:
        sys.exit("check-county-district-numbering: FAIL -- Linn's disagreement "
                 "has moved: %s, against the recorded %s"
                 % (", ".join(disagree), ", ".join(LINN_DISAGREE)))
    # 2026-12-14: Linn's auditor's office explained the five. Each straddles
    # Districts 2 and 3 after annexations, with most voters in District 2
    # (CR01 2,214 / 57, CR04 1,604 / 259; CR07, CR27 and Hiawatha 03 list 0
    # in District 3), so each also votes in District 3's contest. The
    # district lines did not move: the county's own district file matches
    # this layer's three districts (IoU 0.989-0.999), which is the numbering
    # witness in build_ia_supervisor_roster.py's NUMBERING_CHECKED.
    print("check-county-district-numbering: Linn -- %d of %d precinct(s) the "
          "county certifies in its District 3 land in this layer's district 3, "
          "and %d land mostly inside its district 2 (%s): split precincts, "
          "which the county confirmed on 2026-12-14, not a second plan."
          % (len(canvass) - len(disagree), len(canvass), len(disagree),
             ", ".join(disagree)))


def main():
    polys = polygons()
    apply, rms, rot = fit(list(CONTROLS))
    got = place(apply, polys)
    print("check-county-district-numbering: %s -- %d control point(s), "
          "rms %.3f km, rotation %+.2f deg" % (COUNTY, len(CONTROLS), rms, rot))
    for label in sorted(got):
        print("  the county's District %s is this layer's district %s"
              % (label, got[label]))
    moved = sum(1 for k in got if got[k] != MEASURED.get(k))
    # Leave-one-out: a pairing that depends on one town is not a pairing.
    unstable = []
    for drop in CONTROLS:
        keys = [k for k in CONTROLS if k != drop]
        a2, r2, _ = fit(keys)
        if place(a2, polys) != got:
            unstable.append(drop)
    if unstable:
        sys.exit("check-county-district-numbering: FAIL -- dropping %s moves the "
                 "pairing, so it rests on one control point rather than on the fit"
                 % ", ".join(sorted(unstable)))
    if moved:
        sys.exit("check-county-district-numbering: FAIL -- %d of %d label(s) "
                 "disagree with the recorded pairing %s. Re-read the map before "
                 "changing the record." % (moved, len(got), MEASURED))
    identity = [k for k in got if got[k] == str(k)]
    print("check-county-district-numbering: OK -- matches the recorded pairing, "
          "stable under leave-one-out over all %d control point(s); %d of %d "
          "district number(s) agree between the county and this layer"
          % (len(CONTROLS), len(identity), len(got)))
    check_towns()
    check_precincts()
    check_linn()


if __name__ == "__main__":
    main()
