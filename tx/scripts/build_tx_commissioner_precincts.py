#!/usr/bin/env python3
"""
Build tx/data/app/tx-commissioner-precincts.json: the commissioner precincts
of the largest Texas counties that publish a map of them, so the County
Commissioner Precinct layer can say which of a county's four commissioners
the voters at a point elect.

    python3 tx/scripts/build_tx_commissioner_precincts.py            # fetch, check, write
    python3 tx/scripts/build_tx_commissioner_precincts.py --check    # offline
    python3 tx/scripts/build_tx_commissioner_precincts.py --watch    # has a map changed?

The work is scripts/city_ward_maps.py, which draws Florida's, Arizona's,
Alaska's, Utah's, Colorado's, Alabama's and Nevada's county board districts
with the same county outline and census checks; this file says where each
county's map is and how to read it.

WHICH COUNTIES. Each Texas county is divided into four commissioner precincts,
each of which elects one member of the commissioners court (the Supreme Court
of Texas, In re Rose, No. 26-0916, per curiam, read 2026-12-06 on
txcourts.gov, citing Tex. Const. art. V, sec. 18). The County card names the
four where the county's own website is read (tx/data/app/
tx-county-commissioners.json, built weekly by
tx/scripts/build_tx_county_commissioners.py, largest county first), and that
file is the list read here: every county it names is drawn or in UNDRAWN with
the reason (TxSpec below). Dallas calls its precincts districts, and its page
says so, so its card does too.

THE MAPS, read on 2026-12-06 (the first nine) and 2026-12-07 (the rest) with
the districtry token, robots.txt first (services*.arcgis.com answer robots.txt
with HTTP 403, which reads as no policy). Only each layer's precinct field and
geometry are read; the fields beside it that carry a commissioner's name,
picture, address, telephone or web page never are. Each item's licence was
read first; none forbids copying, and none carries more than a disclaimer of
accuracy but Abilene's (below); Tarrant's says "Public":
  * Harris (48201): "Harris County Commissioner Precinct Boundaries" (item
    a51b563d, the Harris County Online Repository organisation, credited to the
    Office of the Harris County Attorney; "Official Commissioner's Precinct
    Boundaries based on Ellis3", the plan adopted in 2021), PCT_NO.
  * Dallas (48113): "Dallas County Adopted Commissioners Court 2021" (item
    5dc2b5d5, the Dallas County GIS Information Technology organisation),
    DISTRICT.
  * Tarrant (48439): mapit.tarrantcounty.com Dynamic/CommissionerPrecinct,
    the county's own server (item acc5a904, last changed 6 June 2025, after the
    court adopted new precinct lines that month), District_N. Its precincts
    hold the 2020 census's people to within 0.03% of one another.
  * Bexar (48029): maps.bexar.org CommissionerPrecincts, the county's own
    server (item b27e657b), Comm.
  * Travis (48453): gis.traviscountytx.gov, the county's own server ("The 2022
    Plan was adopted by the Court November 10, 2021 and took affect January 1,
    2022"), PRECINCT.
  * Fort Bend (48157): "Commissioner Precincts (2022)" (item f5312150, the
    Fort Bend County GIS organisation), COMM_PRECI.
  * Williamson (48491): "County Precincts", layer 0 of the county's
    county_administrative_boundaries_view (item f6d981e2, the Williamson County
    organisation), PCT_NUMBER.
  * Cameron (48061): CC_CommPcts_2022_ (item cba9d768), COMM_PCT ("Precinct 1"
    to "Precinct 4"). The layer's own population column gives Precincts 1 and
    2 94,597 and 119,447 people, which its lines do not hold (the census check
    below places 106,234 and 107,816 in them); the lines are what is drawn.
  * Hays (48209): "Hays County Commissioner Precincts" (item 1ceb340a, the Hays
    County Development Services organisation), CommPrcnt.
  * Smith (48423): the City of Tyler's "Commissioner Precincts" on the city's
    own server (item 6e90dbb4), DISTRICTID, reading only the records with no
    expiry date: the layer keeps each precinct's earlier lines with the dates
    they applied, and the current lines of Precincts 1 and 3 took effect on
    1 January 2025, those of 2 and 4 on 1 January 2023. (Smith County's own
    copy, item 5e205940 from its 911 district, was last changed in August
    2021.)
  * Johnson (48251): "County Precincts 2022" (item 4f0fc974, the Johnson
    County organisation: "Updated in 2021 to reflect 2020 Census"), DISTRICT
    ("PRECINCT 1" to "PRECINCT 4").
  * Ector (48135): "CountyPrecincts" (item 7157c30e, "provided by the County of
    Ector"), Pct.
  * Comal (48091): "Commissioner Precincts Open Data" on the county's own
    server, cceo.co.comal.tx.us (item 5c9dd96a), Precinct; the layer gives
    2025 as the year its lines took effect.
  * Rockwall (48397): "Precincts_2022" (item 68ec5a53, the Rockwall County
    organisation), DISTRICT; the layer's own population column adds up to the
    2020 census's count of the county, 107,819.
  * Bastrop (48021): "Commissioner_Precincts" (item 59c72269, Bastrop County
    Online Maps), precinct, in effect from 1 January 2022.
  * Taylor (48441): layer 1 of the City of Abilene's "Boundaries and
    Precincts" (item 9ea8a044), DISTRICT; its population column adds up to the
    2020 census's count of the county, 143,208. Its licence says the city made
    the map for its own internal use and not for the public, and disclaims its
    accuracy; it does not forbid copying or redistribution.
  * Gregg (48183): the City of Longview's "Commissioner Precinct" layer on the
    city's own server (cloud.longviewtexas.gov; the city's open data item
    6ec4f991 says it was made from Gregg County's data and shows the precincts
    as of November 2021), DISTRICT, reading only the records whose COUNTY is
    GREGG: the layer also draws four neighbouring counties' precincts.

NOT DRAWN (measured 2026-12-06), each named in UNDRAWN:
  * Galveston: the county adopted new precinct lines in 2026, after the March
    primary, and the Supreme Court of Texas directed it to conduct the 2026
    general election on the lines used for the primary (In re Rose, above).
    The county's own 2026 layer is the new map, and its earlier layer gives the
    precinct only beside fields this project does not read, so neither is
    drawn.
  * Hidalgo: the county's layer (item 7e16f33f, the Hidalgo County Planning
    Department, last changed October 2021) gives its precincts 188,019 to
    203,677 people, 774,769 in all, which is the 2010 census's count of the
    county: it is the map from before the 2021 redistricting.
  * Bell: the county's layer (item 2e26e770) was last changed on 18 July 2020,
    before the 2020 census's counts were published in August 2021.
  * Brazos: the county's layer is its "2012 Brazos County Commissioners Court
    Precincts", and its precincts differ by 30.8% on the 2020 census.
  * Collin: the county's only published layer is "Commissioner Precincts 2012"
    (item a381660f).
  * Brazoria: no layer published by the county was found; the Houston-Galveston
    Area Council's map of its precincts differs by 13.1% on the 2020 census.
  * Montgomery: the county's layer (item ea4f547b) says "Redistribution or
    commercial use of this data may be subject to restrictions imposed by
    Montgomery County GIS".
  * Denton: the county's layer gives the precinct only beside fields named
    COMMISH and NAME, which this project does not read.
  * El Paso: the only layer found is on the City of El Paso's development
    server (gis.elpasotexas.gov/dev/), not a published map.
  * Lubbock, Webb, McLennan, Jefferson, Ellis and Nueces: an ArcGIS Online
    search for each county's commissioner precincts found no layer the county
    publishes.
NOT DRAWN (measured 2026-12-07):
  * Guadalupe: the county's open data layer (item 2dd633a4) is described as
    "Guadalupe County's adopted 2012 precinct boundary lines", the copy on the
    county's own server answers queries without shapes, and Seguin Today
    reported in 2021 that the county was weighing new map options after the
    2020 census. Its precincts differ by 7.85% on that census, so the census
    check alone would not have caught an old map.
  * Midland: the City of Midland's map server and election map publish voting
    precincts, not commissioner precincts; nothing from the county was found.
  * Parker: the county's maps page links its commissioner precinct map as a
    PDF; the interactive map it links to is hosted by a university's ArcGIS
    organisation and shows voting precincts.
  * Kaufman and Wichita: an ArcGIS Online search and a web search found no
    layer.
  * Randall: the City of Amarillo's layer (item e7673aa9) was last edited on
    17 July 2017, and its precincts differ by 10.48% on the 2020 census.
  * Grayson: the county's public map draws its commissioner precincts from
    maps.co.grayson.tx.us on port 6443, which reset the connection on every
    attempt, robots.txt included.
  * Tom Green: the only layer found, the City of San Angelo's elections layer
    (item b309d321), carries a licence forbidding disclosure without the
    city's written authorization.
  * Potter: the City of Amarillo publishes Potter County's voting and justice
    precincts, not its commissioner precincts.
  * Hunt: the county publishes its commissioner precinct map only as a PDF.
  * Bowie: the City of Texarkana's layer (item 6551f134) differs by 13.90% on
    the 2020 census.
  * Liberty: no layer from the county was found; the Houston-Galveston Area
    Council's map of its precincts differs by 11.06% on the 2020 census.
  * every other county the roster names: no map has been read yet.

THE CENSUS CHECK, on every build (census_check in scripts/city_ward_maps.py):
every populated 2020 census block is placed in its precinct, and the build
stops if the largest and smallest precincts differ by more than MAX_RANGE of
the even share, if anyone is in two precincts, or if anyone is in none beyond
NOWHERE_MAX. A map drawn before the 2020 census can still pass it, which is
why each map's own date and population columns were read too (Hidalgo, Bell).

THE CARD. The County Commissioner Precinct layer is the engine's
registerCityWardLayer, given the County card's roster through an adapter in
tx/index.html: the precinct, the commissioner its voters elect, how the court
is elected and where the names come from, then whose map the line is drawn
from, to within 4 metres.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts"))
import city_ward_maps as cwm  # noqa: E402

INSTANCE = os.path.dirname(HERE)
ROSTER = os.path.join(INSTANCE, "data", "app", "tx-county-commissioners.json")

# the most a county's largest and smallest precincts may differ, as a share of
# the even share of its 2020 census population (THE CENSUS CHECK above)
MAX_RANGE = 10.0
# county -> the 2020 census people the map leaves in no precinct, measured
# 2026-12-06: every such block is within 100 metres of the county's edge
NOWHERE_MAX = {
    "48439": 123,   # Tarrant, seven blocks 0 to 19 m outside the map's lines
    "48453": 250,   # Travis, fourteen blocks 1 to 78 m outside
    "48157": 28,    # Fort Bend, two blocks 2 and 74 m outside
    "48491": 11,    # Williamson, one block 4 m outside
    "48423": 28,    # Smith, two blocks 0 and 16 m outside (measured 2026-12-07)
    "48183": 4,     # Gregg, one block 22 m outside (measured 2026-12-07)
}


class TxSpec(cwm.Spec):
    """The counties come from the County card's roster, not a hand-kept seats
    file: every county it names has four precincts numbered 1 to 4, each
    electing one commissioner, and is drawn or named in UNDRAWN."""

    def _ward_cities(self):
        with open(ROSTER, encoding="utf-8") as fh:
            roster = json.load(fh)
        out = {}
        for geoid, rec in sorted(roster.items()):
            nums = sorted(str(s["number"]) for s in rec["seats"])
            if nums != ["1", "2", "3", "4"]:
                cwm.fail(self, "%s's seats are numbered %s, not 1 to 4" % (rec["county"], nums))
            if geoid in self.undrawn:
                continue
            word = "District" if any("District" in str(s["seat"]) for s in rec["seats"]) \
                else "Precinct"
            out[geoid] = {"name": rec["county"], "census": None, "word": word, "wards": nums}
        drawn = {s.geoid for s in self.sources.values()}
        if set(out) != drawn:
            cwm.fail(self, "the roster names %s with no source and no UNDRAWN reason, and "
                     "there is a source for %s, which the roster does not name or UNDRAWN "
                     "also names" % (", ".join(sorted(set(out) - drawn)) or "none",
                                     ", ".join(sorted(drawn - set(out))) or "none"))
        return out


# Each county's Census outline in state-counties.json; every map covers at
# least 99.6% of it but Cameron's, 91.1% (measured 2026-12-06 and -07; Cameron's
# outline takes in water the map leaves out), so `covers` is set a little under.
def src(geoid, layer, field, drawn_from, pattern=r"([1-4])", covers=99.0, where="1=1"):
    return cwm.Source(geoid, layer, field, pattern, records=4, covers=covers, outside=5.0,
                      drawn_from=drawn_from, where=where)


SOURCES = (
    src("48201", "https://services.arcgis.com/su8ic9KbA7PYVxPS/arcgis/rest/services/"
        "Commissioner_Precincts/FeatureServer/0", "PCT_NO",
        "Harris County's own map of its commissioner precincts"),
    src("48113", "https://services3.arcgis.com/zqe2kwz79KUqUvxC/arcgis/rest/services/"
        "DC_CCs_Adopted_2021_Rev1/FeatureServer/0", "DISTRICT",
        "Dallas County's own map of its commissioner districts"),
    src("48439", "https://mapit.tarrantcounty.com/arcgis/rest/services/Dynamic/"
        "CommissionerPrecinct/MapServer/0", "District_N",
        "Tarrant County's own map of its commissioner precincts"),
    src("48029", "https://maps.bexar.org/arcgis/rest/services/CommissionerPrecincts/MapServer/0",
        "Comm", "Bexar County's own map of its commissioner precincts"),
    src("48453", "https://gis.traviscountytx.gov/server1/rest/services/Boundaries_and_Jurisdictions/"
        "Travis_County_Commissioner_Precincts/FeatureServer/0", "PRECINCT",
        "Travis County's own map of its commissioner precincts"),
    src("48157", "https://services.arcgis.com/HfQs2ClqmipKpmFK/arcgis/rest/services/"
        "Commissioner_Precincts_2022/FeatureServer/0", "COMM_PRECI",
        "Fort Bend County's own map of its commissioner precincts"),
    src("48491", "https://services.arcgis.com/5ZjkDcAQQjFnTEkh/arcgis/rest/services/"
        "county_administrative_boundaries_view/FeatureServer/0", "PCT_NUMBER",
        "Williamson County's own map of its commissioner precincts"),
    src("48061", "https://services5.arcgis.com/p65BQlkv8na0Y5l9/arcgis/rest/services/"
        "CC_CommPcts_2022_/FeatureServer/0", "COMM_PCT",
        "Cameron County's own map of its commissioner precincts", pattern=r"Precinct ([1-4])",
        covers=90.0),
    src("48209", "https://services5.arcgis.com/bVphnK8rPe5MHUSr/arcgis/rest/services/"
        "HaysCountyCommissionerPrecincts/FeatureServer/0", "CommPrcnt",
        "Hays County's own map of its commissioner precincts"),
    src("48423", "https://gis.cityoftyler.net/arcgis/rest/services/Commissioner_Precincts/"
        "FeatureServer/3", "DISTRICTID",
        "the City of Tyler's map of Smith County's commissioner precincts", where="Expire IS NULL"),
    src("48251", "https://services7.arcgis.com/gVohhGAlfFScDJGs/arcgis/rest/services/"
        "County_Precincts_2021/FeatureServer/0", "DISTRICT",
        "Johnson County's own map of its commissioner precincts", pattern=r"PRECINCT ([1-4])"),
    src("48135", "https://services2.arcgis.com/8kTyJ7vw4XFlquQK/arcgis/rest/services/"
        "CountyPrecincts/FeatureServer/25", "Pct",
        "Ector County's own map of its commissioner precincts"),
    src("48091", "https://cceo.co.comal.tx.us/arcgissrv/rest/services/DataPortal/"
        "CommissionerPrecinctsOpenData/MapServer/0", "Precinct",
        "Comal County's own map of its commissioner precincts"),
    src("48397", "https://services9.arcgis.com/9RjmpzvuPPeYSNdf/arcgis/rest/services/"
        "Precincts_2022/FeatureServer/0", "DISTRICT",
        "Rockwall County's own map of its commissioner precincts"),
    src("48021", "https://services3.arcgis.com/wdTkTU0MdZbNBEZy/arcgis/rest/services/"
        "Commissioner_Precincts/FeatureServer/0", "precinct",
        "Bastrop County's own map of its commissioner precincts"),
    src("48441", "https://services6.arcgis.com/iBFmWI3dYPQqS1KF/arcgis/rest/services/"
        "Boundaries_and_Precincts/FeatureServer/1", "DISTRICT",
        "the City of Abilene's map of Taylor County's commissioner precincts"),
    src("48183", "https://cloud.longviewtexas.gov/arcgis/rest/services/WebMaps/OpenData/"
        "MapServer/7", "DISTRICT",
        "the City of Longview's map of Gregg County's commissioner precincts",
        where="COUNTY='GREGG'"),
)

# why a county the roster names is not drawn (NOT DRAWN above)
UNDRAWN = {
    "48167": "Galveston County's 2026 precinct map was not used for the 2026 election "
             "(Supreme Court of Texas, In re Rose)",
    "48215": "Hidalgo County's published map is the one from before the 2021 redistricting",
    "48027": "Bell County's published map predates the 2020 census",
    "48041": "Brazos County's published map is its 2012 map",
    "48085": "Collin County's published map is its 2012 map",
    "48039": "no map published by Brazoria County was found",
    "48339": "Montgomery County's map may be subject to restrictions on redistribution",
    "48121": "Denton County's map gives the precinct only beside its commissioners' details",
    "48141": "no published map of El Paso County's precincts was found",
    "48303": "no map published by Lubbock County was found",
    "48479": "no map published by Webb County was found",
    "48309": "no map published by McLennan County was found",
    "48245": "no map published by Jefferson County was found",
    "48139": "no map published by Ellis County was found",
    "48355": "no map published by Nueces County was found",
    "48187": "Guadalupe County's published map is described as its 2012 lines, and the county "
             "drew new map options after the 2020 census",
    "48329": "no map of Midland County's precincts was found; the City of Midland's map server "
             "publishes its voting precincts only",
    "48367": "Parker County publishes its precinct map as a PDF only",
    "48257": "no map published by Kaufman County was found",
    "48381": "the City of Amarillo's map of Randall County's precincts was last changed in 2017, "
             "before the 2020 census",
    "48181": "Grayson County's map server reset the connection each time it was read",
    "48485": "no map published by Wichita County was found",
    "48451": "the only map found, the City of San Angelo's, may not be reproduced without the "
             "city's written permission",
    "48375": "no map of Potter County's precincts was found; the City of Amarillo publishes its "
             "voting and justice precincts only",
    "48231": "Hunt County publishes its precinct map as a PDF only",
    "48037": "the City of Texarkana's map of Bowie County's precincts differs by 13.9% on the 2020 "
             "census",
    "48291": "no map published by Liberty County was found; the Houston-Galveston Area Council's "
             "map of its precincts differs by 11.1% on the 2020 census",
}
with open(ROSTER, encoding="utf-8") as _fh:
    for _geoid in json.load(_fh):
        if _geoid not in UNDRAWN and _geoid not in {s.geoid for s in SOURCES}:
            UNDRAWN[_geoid] = "no map of its commissioner precincts has been read yet"

SPEC = TxSpec(
    tag="tx",
    label="build_tx_commissioner_precincts",
    user_agent="districtry/1.0 (+https://districtry.com/tx/)",
    seats_file="tx-county-commissioners.json",
    out_file="tx-commissioner-precincts.json",
    sources=SOURCES,
    undrawn=UNDRAWN,
    outlines=cwm.county_outlines,
    outlines_from="tx/data/app/state-counties.json (the Census Bureau's county outlines)",
    nouns=("county", "counties"),
    card_noun="commissioner precinct card",
    extra_check=cwm.census_check(MAX_RANGE, NOWHERE_MAX),
    # each county's Precinct (or District) 1's shapely representative point on
    # the map, measured 2026-12-06 (the first nine) and 2026-12-07, each inside
    # its county on the County layer's file (between 1.0 km and 11.9 km inside
    # the precinct's edge)
    inside=(
        (-95.30485, 29.81030, "48201-1", "a point in Harris County"),
        (-96.67439, 32.83234, "48113-1", "a point in Dallas County"),
        (-97.28883, 32.69654, "48439-1", "a point in Tarrant County"),
        (-98.63599, 29.31857, "48029-1", "a point in Bexar County"),
        (-97.55627, 30.35429, "48453-1", "a point in Travis County"),
        (-95.88470, 29.65129, "48157-1", "a point in Fort Bend County"),
        (-97.66000, 30.50122, "48491-1", "a point in Williamson County"),
        (-97.19331, 26.12387, "48061-1", "a point in Cameron County"),
        (-97.88565, 29.90300, "48209-1", "a point in Hays County"),
        (-95.37794, 32.23899, "48423-1", "a point in Smith County"),
        (-97.49867, 32.33006, "48251-1", "a point in Johnson County"),
        (-102.60831, 31.86986, "48135-1", "a point in Ector County"),
        (-98.26536, 29.80662, "48091-1", "a point in Comal County"),
        (-96.48897, 32.93127, "48397-1", "a point in Rockwall County"),
        (-97.46588, 30.14058, "48021-1", "a point in Bastrop County"),
        (-100.04297, 32.27928, "48441-1", "a point in Taylor County"),
        (-94.77061, 32.57953, "48183-1", "a point in Gregg County"),
    ),
    # each county's shapely representative point on the County layer's file,
    # measured 2026-12-06; no precinct is drawn in any of them
    outside=(
        (-95.51467, 30.32927, "a point in Montgomery County"),
        (-96.56758, 33.19294, "a point in Collin County"),
        (-94.88458, 29.33081, "a point in Galveston County"),
    ),
)

if __name__ == "__main__":
    cwm.main(SPEC, __doc__)
