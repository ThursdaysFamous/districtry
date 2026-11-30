#!/usr/bin/env python3
"""
Build tx/data/app/tx-city-councils.json: the mayor and council or commission
of each of Texas's 119 cities and towns of 25,000 people or more, written down
from each one's own pages and proved against them on every build.

    python3 tx/scripts/build_tx_city_councils.py            # read every page, prove every name, write
    python3 tx/scripts/build_tx_city_councils.py --check    # offline
    python3 tx/scripts/build_tx_city_councils.py --watch    # is every name still on its page?

The work is scripts/city_councils.py, which says what the proof is and what it
cannot prove. This file says which cities, how many seats each has, which
pages were read by hand, and how each city elects. The seats are in
tx/data/source/tx-city-council-seats.json, kept by hand.

WHICH CITIES. The 119 the done standard counts (docs/expected-governments.json,
Census 2020 population of 25,000 or more), from Houston to Eagle Pass; Flower
Mound and Prosper are towns. Each city's website came from the federal .gov
registry or, where the registry's address did not lead to the city's own
site, from the Texas Municipal League's directory or a web search; no name
comes from either. Texas's other municipalities name nobody on the City card,
and gap tx-municipal-officeholders says so.

WHERE THE NAMES COME FROM, read on 2026-11-29 with the districtry token,
robots.txt read first on every host, except where it says otherwise:
  * Beaumont, Brownsville, Carrollton, Cedar Park, Cleburne, Del Rio,
    Denton, Euless, Hurst, Hutto, Keller, Laredo, League City, Leander,
    Lewisville, Lubbock, McKinney, New Braunfels, North Richland Hills,
    Pearland, Richardson, Rockwall, Wichita Falls and Wylie: each site
    refuses this project's reader (HTTP 403 from most; Wylie's robots.txt
    disallows every reader; Rockwall's robots.txt failed certificate
    verification over https and answered HTTP 503 over http, which reads as
    disallow all; League City's and New Braunfels's hosts closed the
    connection on the council page), so the page was read once by hand in
    Adam's Chrome and is kept as a dated excerpt whose third line records the
    refusal (EXCERPTS below).
  * Lewisville: its site is www.cityoflewisville.com. The address the federal
    registry lists, www.cityoflewisvilletx.gov, sends every visitor to a page
    headed "uSkinned License Error".
  * Plano's and Pflugerville's pages fill themselves in from CivicPlus's
    content service, so each is read through that feed the way the page reads
    it (READERS below, scripts/civicplus_staff_feed.py). Plano's names come
    from its contact page, which lists each member as a staff record; the
    places are those of the city's council term chart.
  * Office values are kept apart from members' own: the lines and mailboxes a
    page gives the council's or mayor's office are written as officeLines and
    officeMailboxes in the seats file and never shown as a member's. A number
    printed beside every member (Plano's, Bryan's, Conroe's, Kingsville's,
    Temple's) is the office's, and New Braunfels prints one number for both
    its mayor and District 6, so it is the office's too.
  * Addresses left off: San Angelo's Harry Thomas's mail link sends to
    another person's address, and so do Weslaco's Josh Pedraza's and Pete
    Garcia Jr.'s, each to the other's; Lancaster's Betty Gooden-Davis has two
    different addresses linked beside her; Irving's District 4 link sends to
    the words "Text preferred" written before the address; Socorro's
    Districts 2 to 4 each have a second link written "mailto:mailto:", which
    sends to no address; Del Rio's call links carry numbers the page does
    not print, and the builder reads printed numbers only.
  * Mayor Pro Tem: Hutto's council page and its directory name different
    members, and Rockwall's page prints the title on a line of its own between
    two places, so no seat in either city carries it.
  * Vacant seats ship vacant in the page's own words: Denton's District 1
    ("Resigned") and Balch Springs's Place 6 ("Vacant"). College Station's
    page lists Place 5 as "TBD", so that seat ships unnamed with the reason.

HOW EACH CITY ELECTS ITS SEATS (the `how` text in the seats file). Each
`how` quotes the city's own page or its charter. Charters on
library.municode.com refuse this project's reader, so each was read once by
hand in Adam's Chrome on 2026-11-29 and the words relied on are kept in
tx/data/source/councils/charters/ (not read by the build: the `how` is
shown, not proved). Charters on ecode360.com and in city PDFs were read with
this project's reader: Garland (ecode360.com/40080245), Lubbock (38880070),
Euless (39089312), Wichita Falls's city code (39227489), Lufkin (39371643),
Pflugerville (39363265), Temple's and Harlingen's charter PDFs and Midland's
(www.midlandtexas.gov/DocumentCenter/View/201).
  * Elected by district (by=ward), each mayor at large: Alvin, Arlington,
    Austin, Balch Springs, Baytown, Beaumont, Big Spring, Brownsville, Bryan,
    Cibolo, Cleburne, Corpus Christi, Corsicana, Dallas, Del Rio, Denton,
    Duncanville, El Paso, Farmers Branch, Fort Worth, Galveston, Garland,
    Georgetown, Grand Prairie, Greenville, Harlingen, Houston, Huntsville,
    Irving, Killeen, Kyle, La Porte, Lancaster, Laredo, Little Elm,
    Longview, Lubbock, Lufkin, McAllen, McKinney, Mesquite, Midland,
    Missouri City, Nacogdoches, New Braunfels, Odessa, Pasadena, Port
    Arthur, Rosenberg, San Angelo, San Antonio, Seguin, Socorro, Sugar Land,
    Temple, Texarkana, Texas City, The Colony, Tyler, Victoria, Waco,
    Weslaco and Wichita Falls (63). Many also elect one or more members at
    large, and each such seat is by=city. 45 of these cities' districts are
    drawn on the City Council District layer (tx/scripts/build_tx_city_wards.py,
    267 districts); the other eighteen are not, each for the reason UNDRAWN
    gives, and their cards say the member is elected by district without a
    map to find which.
  * Tied to a place or district and elected by the whole city (by=city):
    Plano (Places 1 to 4 have a residency rule), Richardson (Places 1 to 4)
    and others whose page or charter says so.
  * At large: the other 56, from each page's or charter's own words.

RE-READ. tx/WATCH.md lists the cities whose November 2026 winners or
run-offs change a seat in December 2026 or January 2027, and the pages read
by hand. .github/workflows/watch-city-council-pages.yml re-reads every page
weekly except the pages read by hand, which tx/WATCH.md re-reads by hand.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "scripts"))

import city_councils as cc  # noqa: E402
import civicplus_staff_feed as civicplus_staff  # noqa: E402

USER_AGENT = "districtry/1.0 (+https://districtry.com/tx/)"
civicplus_staff.USER_AGENT = USER_AGENT

# The seats each city has, mayor included (see city_councils.Spec).
SEATS = {
    "4801000": 7,  # Abilene
    "4801924": 7,  # Allen
    "4802272": 8,  # Alvin
    "4803000": 5,  # Amarillo
    "4804000": 9,  # Arlington
    "4805000": 11,  # Austin
    "4805372": 7,  # Balch Springs
    "4806128": 7,  # Baytown
    "4807000": 7,  # Beaumont
    "4807132": 7,  # Bedford
    "4808236": 7,  # Big Spring
    "4810768": 7,  # Brownsville
    "4810912": 7,  # Bryan
    "4811428": 7,  # Burleson
    "4813024": 8,  # Carrollton
    "4813492": 7,  # Cedar Hill
    "4813552": 7,  # Cedar Park
    "4814920": 8,  # Cibolo
    "4815364": 5,  # Cleburne
    "4815976": 7,  # College Station
    "4815988": 7,  # Colleyville
    "4816432": 6,  # Conroe
    "4816468": 7,  # Converse
    "4816612": 8,  # Coppell
    "4816624": 8,  # Copperas Cove
    "4817000": 9,  # Corpus Christi
    "4817060": 5,  # Corsicana
    "4819000": 15,  # Dallas
    "4820092": 7,  # DeSoto
    "4819624": 7,  # Deer Park
    "4819792": 7,  # Del Rio
    "4819972": 7,  # Denton
    "4821628": 7,  # Duncanville
    "4821892": 5,  # Eagle Pass
    "4822660": 5,  # Edinburg
    "4824000": 9,  # El Paso
    "4824768": 7,  # Euless
    "4825452": 6,  # Farmers Branch
    "4826232": 6,  # Flower Mound
    "4827000": 11,  # Fort Worth
    "4827648": 7,  # Friendswood
    "4827684": 7,  # Frisco
    "4828068": 7,  # Galveston
    "4829000": 9,  # Garland
    "4829336": 8,  # Georgetown
    "4830464": 9,  # Grand Prairie
    "4830644": 7,  # Grapevine
    "4830920": 7,  # Greenville
    "4831928": 8,  # Haltom City
    "4832312": 6,  # Harker Heights
    "4832372": 6,  # Harlingen
    "4835000": 17,  # Houston
    "4835528": 9,  # Huntsville
    "4835576": 7,  # Hurst
    "4835624": 7,  # Hutto
    "4837000": 9,  # Irving
    "4838632": 7,  # Keller
    "4839148": 8,  # Killeen
    "4839352": 5,  # Kingsville
    "4839952": 7,  # Kyle
    "4841440": 9,  # La Porte
    "4840588": 6,  # Lake Jackson
    "4841212": 7,  # Lancaster
    "4841464": 9,  # Laredo
    "4841980": 8,  # League City
    "4842016": 7,  # Leander
    "4842508": 7,  # Lewisville
    "4843012": 7,  # Little Elm
    "4843888": 7,  # Longview
    "4845000": 7,  # Lubbock
    "4845072": 7,  # Lufkin
    "4846452": 7,  # Mansfield
    "4845384": 7,  # McAllen
    "4845744": 7,  # McKinney
    "4847892": 7,  # Mesquite
    "4848072": 7,  # Midland
    "4848096": 7,  # Midlothian
    "4848768": 5,  # Mission
    "4848804": 7,  # Missouri City
    "4850256": 5,  # Nacogdoches
    "4850820": 7,  # New Braunfels
    "4852356": 8,  # North Richland Hills
    "4853388": 7,  # Odessa
    "4856000": 9,  # Pasadena
    "4856348": 8,  # Pearland
    "4857176": 7,  # Pflugerville
    "4857200": 7,  # Pharr
    "4858016": 8,  # Plano
    "4858820": 7,  # Port Arthur
    "4859696": 7,  # Prosper
    "4861796": 7,  # Richardson
    "4862828": 7,  # Rockwall
    "4863284": 7,  # Rosenberg
    "4863500": 7,  # Round Rock
    "4863572": 7,  # Rowlett
    "4864064": 7,  # Sachse
    "4864472": 7,  # San Angelo
    "4865000": 11,  # San Antonio
    "4865516": 5,  # San Juan
    "4865600": 7,  # San Marcos
    "4866128": 8,  # Schertz
    "4866644": 9,  # Seguin
    "4867496": 7,  # Sherman
    "4868636": 6,  # Socorro
    "4869032": 7,  # Southlake
    "4870808": 7,  # Sugar Land
    "4872176": 5,  # Temple
    "4872368": 7,  # Texarkana
    "4872392": 7,  # Texas City
    "4872530": 7,  # The Colony
    "4874144": 7,  # Tyler
    "4874492": 5,  # University Park
    "4875428": 7,  # Victoria
    "4876000": 6,  # Waco
    "4876816": 5,  # Waxahachie
    "4876864": 5,  # Weatherford
    "4877272": 7,  # Weslaco
    "4879000": 7,  # Wichita Falls
    "4880356": 7,  # Wylie
}

# Pages whose sites refuse this project's reader, each read once by hand in
# Adam's Chrome and kept as a dated excerpt; the build reads the excerpt in
# place of the page.
EXCERPTS = {
    "https://www.beaumonttexas.gov/676/City-Council": "councils/beaumont-council-2026-11-29.txt",
    "https://www.brownsvilletx.gov/807/City-Commission": "councils/brownsville-commission-2026-11-29.txt",
    "https://www.cityofcarrollton.com/government/city-council": "councils/carrollton-council-2026-11-29.txt",
    "https://www.cedarparktexas.gov/338/Mayor-City-Council": "councils/cedar-park-council-2026-11-29.txt",
    "https://www.cleburne.net/238/City-Council": "councils/cleburne-council-2026-11-29.txt",
    "https://www.cityofdelrio.com/government/city-council": "councils/del-rio-council-2026-11-29.txt",
    "https://www.cityofdenton.com/413/City-Council": "councils/denton-council-2026-11-29.txt",
    "https://www.eulesstx.gov/city-hall/euless-city-council": "councils/euless-council-2026-11-29.txt",
    "https://www.hursttx.gov/about-us/city-council": "councils/hurst-council-2026-11-29.txt",
    "https://www.huttotx.gov/433/City-Council": "councils/hutto-council-2026-11-29.txt",
    "https://www.huttotx.gov/m/directory/department?did=30": "councils/hutto-directory-2026-11-29.txt",
    "https://www.cityofkeller.com/services/city-council": "councils/keller-council-2026-11-29.txt",
    "https://www.cityoflaredo.com/government/mayor-city-council": "councils/laredo-council-2026-11-29.txt",
    "https://www.leaguecitytx.gov/412/City-Council": "councils/league-city-council-2026-11-29.txt",
    "https://www.leandertx.gov/527/City-Council": "councils/leander-council-2026-11-29.txt",
    "https://www.cityoflewisville.com/city-hall/city-council-and-mayor":
        "councils/lewisville-council-2026-11-29.txt",
    "https://www.mylubbock.us/835/City-Council": "councils/lubbock-council-2026-11-29.txt",
    "https://www.mylubbock.us/832/Mayor": "councils/lubbock-mayor-2026-11-29.txt",
    "https://www.mckinneytexas.org/1167/Council-Members": "councils/mckinney-council-2026-11-29.txt",
    "https://www.newbraunfels.gov/298/City-Council": "councils/new-braunfels-council-2026-11-29.txt",
    "https://www.nrhtx.com/359/City-Council": "councils/north-richland-hills-council-2026-11-29.txt",
    "https://www.pearlandtx.gov/government/city-council": "councils/pearland-council-2026-11-29.txt",
    "https://www.cor.net/government/city-council/who-are-our-city-council-members":
        "councils/richardson-council-2026-11-29.txt",
    "https://www.rockwall.com/council.asp": "councils/rockwall-council-2026-11-29.txt",
    "https://www.wichitafallstx.gov/29/Wichita-Falls-City-Council":
        "councils/wichita-falls-council-2026-11-29.txt",
    "https://www.wylietexas.gov/city_government/mayor_and_city_council/index.php":
        "councils/wylie-council-2026-11-29.txt",
}

# Pages that list content by id and fill themselves in: {page: reader}.
READERS = {
    "https://www.plano.gov/contact-mayor-and-city-council": civicplus_staff.text,
    "https://www.pflugervilletx.gov/city-council-mayor": civicplus_staff.text,
}

# Cities whose districts elect members and whose district map is not drawn
# (tx/scripts/build_tx_city_wards.py draws the other 45), each searched for on
# ArcGIS Online and on the city's own pages and map servers on 2026-11-29.
# Their cards say the member is elected by district without a map to find which.
NO_MAP = "no published map layer of %s's council districts was found on ArcGIS Online or linked from the city's own pages"
UNDRAWN = {
    "4802272": "Alvin publishes its council districts as a PDF map (its Council Districts Map PDF page); "
               "no map layer of them was found on ArcGIS Online",
    "4808236": NO_MAP % "Big Spring",
    "4810768": NO_MAP % "Brownsville",
    "4815364": NO_MAP % "Cleburne",
    "4817060": "no published map layer of Corsicana's council precincts was found on ArcGIS Online or "
               "linked from the city's own pages",
    "4819792": NO_MAP % "Del Rio",
    "4819972": "no current map layer of Denton's council districts was found: the one ArcGIS Online item "
               "named for them belongs to an account that has been closed",
    "4835528": "no published map layer of Huntsville's wards was found; the ward layers on ArcGIS Online "
               "named for Huntsville are other cities' (Huntsville, Ontario and Huntsville, Alabama)",
    "4839148": "the only map layer of Killeen's council districts found is a copy in the Texas A&M "
               "Transportation Institute's ArcGIS Online organisation, not one the city or Bell County "
               "publishes",
    "4843012": "Little Elm publishes its district maps as PDF files (its open data site's PDF maps page); "
               "no map layer of them was found",
    "4843888": "Longview's open data service, which holds its council districts, answers \"Token Required\" "
               "to every reader",
    "4845072": NO_MAP % "Lufkin",
    "4845384": "the district map McAllen's council page links is not shared publicly: ArcGIS Online gives "
               "no item for it",
    "4847892": "Dallas County's map of city districts draws only the part of Mesquite in Dallas County "
               "(88.7% of the city), and no map of the city's own was found",
    "4848804": "the only map layer of Missouri City's council districts found, on the city's map server, "
               "draws districts 15.3% apart on the 2020 census and reaching 10.6% beyond the city's "
               "Census outline, and the city's own page links a PDF map instead, so nothing shows the "
               "layer is the map in force",
    "4856000": "no published map layer of Pasadena's council districts was found; the district layers on "
               "ArcGIS Online named for Pasadena are Pasadena, California's",
    "4876000": "Waco publishes its council districts as PDF maps (its Council District Maps page); no map "
               "layer of them was found",
    "4879000": NO_MAP % "Wichita Falls",
}

SPEC = cc.Spec(
    tag="tx",
    label="build_tx_city_councils",
    user_agent=USER_AGENT,
    seats_file="tx-city-council-seats.json",
    out_file="tx-city-councils.json",
    seats=SEATS,
    min_emails=286,  # two thirds of the 429 members the seats file gives an address (2026-11-29)
    min_phones=104,  # two thirds of the 156 given a number
    readers=READERS,
    excerpts=EXCERPTS,
    wards_file="tx-city-wards.json",
    undrawn=UNDRAWN,
)

if __name__ == "__main__":
    cc.main(SPEC, __doc__)
