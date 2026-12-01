#!/usr/bin/env python3
"""
Build fl/data/app/fl-city-councils.json: the mayor and council or commission
of each of Florida's 103 cities, towns and villages of 25,000 people or more,
written down from each one's own pages and proved against them on every build.

    python3 fl/scripts/build_fl_city_councils.py            # read every page, prove every name, write
    python3 fl/scripts/build_fl_city_councils.py --check    # offline
    python3 fl/scripts/build_fl_city_councils.py --watch    # is every name still on its page?

The work is scripts/city_councils.py, which says what the proof is and what it
cannot prove. This file says which cities, how many seats each has, which
pages were read by hand, and how each city elects. The seats are in
fl/data/source/fl-city-council-seats.json, kept by hand.

WHICH CITIES. The 103 the done standard counts (docs/expected-governments.json,
Census 2020 population of 25,000 or more), from Jacksonville to Sebastian;
Estero, Palm Springs, Royal Palm Beach and Wellington are villages. Each
city's website came from the Florida Department of State's list of
municipalities or the federal .gov registry; no name comes from either.
Florida's other municipalities name nobody on the City card, and gap
fl-municipal-officeholders says so.

WHERE THE NAMES COME FROM, read on 2026-11-28 and 2026-11-29 with the
districtry token, robots.txt read first on every host, except where it says
otherwise:
  * Davie, Delray Beach, Lauderhill, North Lauderdale, Ocala, Palm Bay,
    Plantation, Sunrise, Venice, Wellington and Weston: each site answers this
    project's reader with HTTP 403 (North Lauderdale's robots.txt disallows
    every path for every client; Wellington's served the reader on 2026-11-28
    and refused it, robots.txt included, on 2026-11-29), so the page was read
    once by hand in Adam's Chrome and is kept as a dated excerpt
    (fl/data/source/councils/, EXCERPTS below).
  * Three printed addresses are left off because the mail link around each
    sends somewhere else (scripts/city_councils.py refuses them): Aventura's
    mayor's and Seat 6's links send to a malformed address, and Doral's Peter
    Espinosa's sends to another member's (2026-11-29).
  * Palm Bay's page prints only the surnames of three members, so those seats
    name the full names the Brevard County Supervisor of Elections' results
    print for the contests that seated them: Seats 2 and 3, 5 November 2024
    (enr.electionsfl.org/BRE/3704), and Seat 5, 18 August 2026, decided in the
    primary (BRE/3995). The city's page shows the same surnames in those seats.
  * Dania Beach's commission page fills itself in from CivicPlus's content
    service, so it is read through that feed the way the page reads it
    (READERS below, scripts/civicplus_staff_feed.py).
  * Bonita Springs: its site is www.cityofbonitasprings.org. The .gov name
    the federal registry lists for the city fails through this project's
    proxy (HTTP 502 on robots.txt, 2026-11-29) and in Adam's Chrome.
  * Estero: estero-fl.gov sends its certificate without the intermediate that
    signed it, so it is read with that intermediate pinned in
    scripts/aia_bundle.py ("sectigo-dv-r36", INTERMEDIATES below).
  * Office values are kept apart from members' own: the lines and mailboxes a
    page gives the council's or mayor's office are written as officeLines and
    officeMailboxes in the seats file and never shown as a member's. A number
    every member shares (Palm Bay's, Bonita Springs's) is the office's.
  * Seats a page does not name (Boca Raton's fourth council member, Kissimmee's
    fifth commissioner, Cutler Bay's Seat 2, Miami Gardens' Seat 4, where the
    council page and the member's own page disagree) ship unnamed with the
    reason; Venice's and Rockledge's vacant seats ship vacant in the page's
    own words.

HOW EACH CITY ELECTS ITS SEATS (the `how` text in the seats file). Florida
leaves it to each city's charter. Each `how` quotes the city's own page or its
charter. Charters on library.municode.com and codelibrary.amlegal.com refuse
this project's reader, so each was read once by hand in Adam's Chrome on
2026-11-29 and the words relied on are kept in fl/data/source/councils/charters/
(not read by the build: the `how` is shown, not proved).
  * Elected by district (by=ward), each mayor at large unless the council
    chooses one: Jacksonville, Miami, Tampa, Orlando, Hollywood, Fort
    Lauderdale, Pembroke Pines, Gainesville, Miami Gardens, Pompano Beach,
    Davie, Fort Myers, Deltona, Daytona Beach, Boynton Beach, Tamarac, North
    Miami, Deerfield Beach, Sarasota, Pensacola, Lake Worth Beach, Bonita
    Springs, Ormond Beach, Sanford, Ocoee, Winter Garden, Panama City, Fort
    Pierce, North Lauderdale, Leesburg and Key West. North Lauderdale's page
    names its members without their districts; the Broward County Supervisor
    of Elections' results give District A (November 2022, Luke Lewis), C and
    D (November 2024, Regina Martin and Darrell "Dee" A. Lewis-Ricketts),
    which leaves District B to Mario Bustamante, and its charter makes a
    member live in the district he is elected from. 24 of these cities'
    districts are drawn on the City Council District layer
    (fl/scripts/build_fl_city_wards.py); the other seven are not, each for
    the reason UNDRAWN gives, and their cards say the member is elected by
    district without a map to find which.
  * Tied to a district or zone and elected by the whole city (by=city): St.
    Petersburg (district primary, citywide general), Port St. Lucie, Lakeland,
    Bradenton, Estero, Port Orange, Crestview, New Smyrna Beach, Riviera
    Beach, Ocala and others whose charter says so.
  * At large: the rest, from each page's or charter's own words. Seats a page
    numbers by seat or group with no district (Miami Beach, Hialeah, Doral,
    Miramar, Kissimmee and others) are elected by the whole city.

RE-READ. Members elected on 3 November 2026 take office in December 2026 or
January 2027 in several cities, and Venice's council fills its Seat 4 on
8 December 2026; fl/WATCH.md lists each city and date.
.github/workflows/watch-city-council-pages.yml re-reads every page weekly
except the pages read by hand, which fl/WATCH.md re-reads by hand.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "scripts"))

import city_councils as cc  # noqa: E402
import civicplus_staff_feed as civicplus_staff  # noqa: E402

USER_AGENT = "districtry/1.0 (+https://districtry.com/fl/)"
civicplus_staff.USER_AGENT = USER_AGENT

# The seats each city has, mayor included (see city_councils.Spec).
SEATS = {
    "1200950": 5,  # Altamonte Springs
    "1201700": 5,  # Apopka
    "1202681": 7,  # Aventura
    "1207300": 5,  # Boca Raton
    "1207525": 7,  # Bonita Springs
    "1207875": 5,  # Boynton Beach
    "1207950": 6,  # Bradenton
    "1210275": 8,  # Cape Coral
    "1211050": 5,  # Casselberry
    "1212875": 5,  # Clearwater
    "1212925": 5,  # Clermont
    "1213275": 5,  # Coconut Creek
    "1214125": 5,  # Cooper City
    "1214250": 5,  # Coral Gables
    "1214400": 5,  # Coral Springs
    "1215475": 6,  # Crestview
    "1215968": 5,  # Cutler Bay
    "1216335": 5,  # Dania Beach
    "1216475": 5,  # Davie
    "1216525": 7,  # Daytona Beach
    "1216875": 5,  # DeLand
    "1216725": 5,  # Deerfield Beach
    "1217100": 5,  # Delray Beach
    "1217200": 7,  # Deltona
    "1217935": 5,  # Doral
    "1218575": 5,  # Dunedin
    "1221150": 7,  # Estero
    "1224000": 5,  # Fort Lauderdale
    "1224125": 7,  # Fort Myers
    "1224300": 5,  # Fort Pierce
    "1225175": 7,  # Gainesville
    "1227322": 6,  # Greenacres
    "1228400": 5,  # Haines City
    "1228452": 5,  # Hallandale Beach
    "1230000": 8,  # Hialeah
    "1232000": 7,  # Hollywood
    "1232275": 7,  # Homestead
    "1235000": 20,  # Jacksonville
    "1235875": 5,  # Jupiter
    "1236550": 7,  # Key West
    "1236950": 5,  # Kissimmee
    "1239081": 5,  # Lake Worth Beach
    "1238250": 7,  # Lakeland
    "1239425": 7,  # Largo
    "1239525": 5,  # Lauderdale Lakes
    "1239550": 5,  # Lauderhill
    "1239875": 5,  # Leesburg
    "1243125": 5,  # Margate
    "1243975": 7,  # Melbourne
    "1245000": 6,  # Miami
    "1245025": 7,  # Miami Beach
    "1245060": 7,  # Miami Gardens
    "1245100": 7,  # Miami Lakes
    "1245975": 5,  # Miramar
    "1248625": 5,  # New Smyrna Beach
    "1249425": 5,  # North Lauderdale
    "1249450": 5,  # North Miami
    "1249475": 7,  # North Miami Beach
    "1249675": 5,  # North Port
    "1250575": 5,  # Oakland Park
    "1250750": 6,  # Ocala
    "1251075": 5,  # Ocoee
    "1253000": 7,  # Orlando
    "1253150": 5,  # Ormond Beach
    "1253575": 5,  # Oviedo
    "1254000": 5,  # Palm Bay
    "1254075": 5,  # Palm Beach Gardens
    "1254200": 5,  # Palm Coast
    "1254450": 5,  # Palm Springs
    "1254700": 5,  # Panama City
    "1255125": 5,  # Parkland
    "1255775": 5,  # Pembroke Pines
    "1255925": 8,  # Pensacola
    "1256975": 5,  # Pinellas Park
    "1257550": 5,  # Plant City
    "1257425": 6,  # Plantation
    "1258050": 6,  # Pompano Beach
    "1258575": 5,  # Port Orange
    "1258715": 5,  # Port St. Lucie
    "1260975": 6,  # Riviera Beach
    "1261500": 7,  # Rockledge
    "1262100": 5,  # Royal Palm Beach
    "1263650": 5,  # Sanford
    "1264175": 5,  # Sarasota
    "1264825": 5,  # Sebastian
    "1262625": 5,  # St. Cloud
    "1263000": 9,  # St. Petersburg
    "1269700": 5,  # Sunrise
    "1270600": 5,  # Tallahassee
    "1270675": 5,  # Tamarac
    "1271000": 8,  # Tampa
    "1271150": 5,  # Tarpon Springs
    "1271400": 5,  # Temple Terrace
    "1271900": 5,  # Titusville
    "1273900": 7,  # Venice
    "1275812": 5,  # Wellington
    "1276500": 7,  # West Melbourne
    "1276600": 6,  # West Palm Beach
    "1276582": 5,  # Weston
    "1278250": 5,  # Winter Garden
    "1278275": 5,  # Winter Haven
    "1278300": 5,  # Winter Park
    "1278325": 6,  # Winter Springs
}

# Pages whose sites refuse this project's reader, each read once by hand in
# Adam's Chrome and kept as a dated excerpt; the build reads the excerpt in
# place of the page.
EXCERPTS = {
    "https://www.davie-fl.gov/151/Mayor-Town-Council": "councils/davie-council-2026-11-29.txt",
    "https://www.delraybeachfl.gov/government/city-commission": "councils/delray-beach-council-2026-11-29.txt",
    "https://www.lauderhill-fl.gov/commission": "councils/lauderhill-council-2026-11-29.txt",
    "https://www.nlauderdale.org/quick_links/city_commission/index.php":
        "councils/north-lauderdale-council-2026-11-29.txt",
    "https://www.ocalafl.gov/government/meet-the-city-council": "councils/ocala-council-2026-11-29.txt",
    "https://www.palmbayfl.gov/government/mayor-city-council": "councils/palm-bay-council-2026-11-29.txt",
    "https://www.plantation.org/i-want-to/contact-connect/mayor-city-council":
        "councils/plantation-council-2026-11-29.txt",
    "https://www.sunrisefl.gov/city-commission/meet-the-city-commission": "councils/sunrise-council-2026-11-29.txt",
    "https://www.venicegov.com/government/mayor-city-council": "councils/venice-council-2026-11-29.txt",
    "https://www.wellingtonfl.gov/320/Village-Council": "councils/wellington-council-2026-11-29.txt",
    "https://www.westonfl.org/government/city-commission/the-city-commission":
        "councils/weston-council-2026-11-29.txt",
}

# Pages that list content by id and fill themselves in: {page: reader}.
READERS = {"https://www.daniabeachfl.gov/city-commission": civicplus_staff.text}

# A host that sends its certificate without the intermediate that signed it,
# and the pinned intermediate (scripts/aia_bundle.py) that completes the chain.
INTERMEDIATES = {"estero-fl.gov": "sectigo-dv-r36"}

# Cities whose districts elect members and whose district map is not drawn
# (fl/scripts/build_fl_city_wards.py draws the other 24), each searched for on
# ArcGIS Online, on the city's and county's map servers and by web search on
# 2026-11-29. Their cards say the member is elected by district without a map
# to find which.
UNDRAWN = {
    "1235000": "no map of Jacksonville's council districts was found that this project can read: the "
               "Duval County Supervisor of Elections' site answered this project's reader with HTTP 403 "
               "for robots.txt and its Council District Boundaries page, and no City of Jacksonville "
               "layer of them was found on ArcGIS Online",
    "1271000": "Tampa's council district map is served from arcgis.tampagov.net, which answered this "
               "project's reader with HTTP 403, and Hillsborough County's administrative areas service "
               "carries no city council districts",
    "1255925": "Pensacola's council districts are published as PDF maps by the Escambia County "
               "Supervisor of Elections; neither the city's map server (maps.cityofpensacola.com) nor "
               "the county's (gismaps.myescambia.com) carries a layer of them",
    "1270675": "no map layer of Tamarac's commission districts was found: none of the city's ArcGIS "
               "Online items is a district map, and Broward County's precinct layer does not carry "
               "city districts",
    "1249425": "no map layer of North Lauderdale's commission districts was found on ArcGIS Online or "
               "on Broward County's map server, whose precinct layer does not carry city districts",
    "1278250": "no map layer of Winter Garden's commission districts was found on ArcGIS Online or by "
               "web search",
    "1207525": "Bonita Springs publishes its 2022 council districts as PDF maps; no layer of them was "
               "found on ArcGIS Online or on Lee County's map server",
}

SPEC = cc.Spec(
    tag="fl",
    label="build_fl_city_councils",
    user_agent=USER_AGENT,
    seats_file="fl-city-council-seats.json",
    out_file="fl-city-councils.json",
    seats=SEATS,
    min_emails=173,  # two thirds of the 259 members the seats file gives an address (2026-11-29)
    min_phones=75,  # two thirds of the 113 given a number
    readers=READERS,
    excerpts=EXCERPTS,
    intermediates=INTERMEDIATES,
    wards_file="fl-city-wards.json",
    undrawn=UNDRAWN,
)

if __name__ == "__main__":
    cc.main(SPEC, __doc__)
