#!/usr/bin/env python3
"""
Build id/data/app/id-precincts.json: Idaho's election precincts in all 44
counties, from the state's consolidated layer of the counties' precincts.

    python3 id/scripts/build_id_precincts.py            # fetch, check, write
    python3 id/scripts/build_id_precincts.py --check    # offline
    python3 id/scripts/build_id_precincts.py --watch    # has the layer changed?

The work is scripts/statewide_precincts.py, shared with the fleet's other
statewide precinct layers; this file says only where Idaho's layer is, how
to read one record and what to expect.

THE SOURCE. Layer 0, "Idaho Voting Precincts", of the view service behind the
public ArcGIS Online item "Idaho Voting Precincts Boundaries" (item
0b4fbe4f3104487da8bc5087f9321705, owner State_of_Idaho, organisation "State
of Idaho", tagged The Idaho Map and Secretary of State). The item says each
county clerk keeps the county's precinct boundaries (Idaho Code 34-301) and
sends them to the Secretary of State by 15 January of a general election
year, and that the Secretary's office and the Office of Information
Technology Services aggregate them into this one layer, aligned to county
lines and checked for gaps and overlaps, updated in even years before the
primary and general elections and not for odd-year local elections. The
service is named "..._Master_Data_-_DO_NOT_SHARE_view": the master layer is
private and this view of it is the one the State shared publicly. Its use
constraints say the Secretary of State and ITS keep it as a public service
and take no legal responsibility for its accuracy. Measured 2026-11-29: 976
records, every one ACTIVE = 'Y', in all 44 counties; layer edited
2026-09-02; the services1.arcgis.com robots.txt answering 403 (no policy,
RFC 9309). Found 2026-11-29 by searching ArcGIS Online for "Idaho precincts
statewide"; the research file of that morning had recorded Idaho as having
no statewide precinct map, and was wrong.

ONLY ACTIVE PRECINCTS ARE READ (where ACTIVE = 'Y'): the item says a precinct
that is replaced stays in the layer with its dates, for history.

THE KEY. STATE_PR_ID is 17 characters: the state and county FIPS codes, then
the county's own precinct id among other digits, then the year of the
precinct's version (2024 for 872 records, 2026 for 104). The county is read
from its first five characters and must be the county the record names. The
card prints PCNCT_NME, the precinct's name as the county gives it ("Riverdale
14", "Precinct #1", "4823"), and the date the layer gives for the precinct
becoming active (DATE_ACT, 1 January 2024 to 1 January 2026).

THE LAYER BARELY OVERLAPS ITSELF. Measured on the build of 2026-11-29: ten
pairs of precincts in two counties overlap by a square metre or more, together
under 0.01 km2, and four pairs inside counties (22 m2); the shared resolve
step gives each overlap to one precinct, and simplifying to 4 metres left 25
small overlaps (57 m2) for trim_drawn to remove. The shipped file is 6,356,926
bytes, 1,699,002 gzipped.

NO AREA IN THE FINGERPRINT. The layer publishes no area or length field (its
fields read 2026-11-29), so the --watch fingerprint holds each precinct's key,
name and county, and --watch also reports a moved edit date.
"""

import datetime
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts"))

import statewide_precincts as sp  # noqa: E402

CROSS_OVERLAPS = 10  # pairs of precincts in two counties overlapping by 1 m2 or more
SAME_OVERLAPS = 4    # pairs in one county

LAYER = ("https://services1.arcgis.com/CNPdEkvnGl65jCX8/arcgis/rest/services/"
         "Idaho_Voting_Precincts_Precinct_Boundaries_-_Master_Data_-_DO_NOT_SHARE_view/FeatureServer/0")

# What the card says the map is; build and --check refuse when it no longer does.
SOURCE = ("From the state's layer of every county's precincts, which the Secretary of State and "
          "the Office of Information Technology Services put together from the county clerks' maps.")

COUNTIES = {}  # county FIPS -> COUNTY, as the layer writes them; one name per code


def read(props):
    pid = (props.get("STATE_PR_ID") or "").strip()
    county = pid[:5]
    name = (props.get("PCNCT_NME") or "").strip()
    county_name = (props.get("COUNTY") or "").strip()
    if (len(pid) != 17 or not pid.isdigit() or not county.startswith("16") or not name
            or not county_name or props.get("ACTIVE") != "Y"):
        sp.fail(SPEC, "a record that does not read as an active Idaho precinct: %r" % (props,))
    if COUNTIES.setdefault(county, county_name) != county_name:
        sp.fail(SPEC, "county %s is written both %r and %r" % (county, COUNTIES[county], county_name))
    out = {"key": pid, "name": name, "countyFips": county}
    if props.get("DATE_ACT"):
        out["active"] = datetime.datetime.fromtimestamp(
            props["DATE_ACT"] / 1000.0, datetime.timezone.utc).strftime("%Y-%m-%d")
    return out


def extra_check(feats):
    """Each record's county name is its county's name in the county file."""
    names = {g: c["name"] for g, c in sp.load_counties(SPEC).items()}
    wrong = sorted("%s %r" % (g, n) for g, n in COUNTIES.items()
                   if names.get(g, "").replace(" County", "") != n)
    if wrong:
        sp.fail(SPEC, "the layer's county names differ from the county file's: %s" % ", ".join(wrong))


SPEC = sp.Spec(
    tag="id",
    label="build_id_precincts",
    layer=LAYER,
    user_agent="districtry/1.0 (+https://districtry.com/id/)",
    out_fields="STATE_PR_ID,COUNTY,PCNCT_NME,ACTIVE,DATE_ACT",
    where="ACTIVE = 'Y'",
    expect=976,
    expect_counties=44,
    state_bbox={"minLng": -117.25, "minLat": 41.98, "maxLng": -111.04, "maxLat": 49.01},
    read=read,
    extra_check=extra_check,
    out_file="id-precincts.json",
    pace=1.0,
    card_claims=(SOURCE,),
    # Two counties keep a lower cover floor, measured 2026-11-29 against the
    # Census's county outlines. Bonner's carries Lake Pend Oreille and Priest
    # Lake, which no precinct draws: 453.6 of its 4,969 km2 (9.1%) is undrawn,
    # 346.9 km2 in one piece whose inside point is 48.115,-116.449 and 101.7
    # km2 in one at 48.612,-116.880. Bannock's layer leaves 97.8 km2 of the
    # Fort Hall Reservation undrawn (3.3% of the county, inside point
    # 42.964,-112.677), where no record of the layer lies and the 2020 census
    # counted nobody. Every other county leaves under 0.6% undrawn.
    tiling_floor_by_county={"16017": 0.85, "16005": 0.94},
    trim_drawn=True,
    resolve=lambda feats, counties: sp.resolve_overlaps(
        SPEC, feats, counties, CROSS_OVERLAPS, SAME_OVERLAPS),
)

if __name__ == "__main__":
    sp.main(SPEC, __doc__)
