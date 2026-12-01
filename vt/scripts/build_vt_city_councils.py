#!/usr/bin/env python3
"""
Build vt/data/app/vt-city-councils.json: the mayor and City Council of
Vermont's one city of 25,000 people or more, Burlington, written down from the
city's own pages and proved against them on every build.

    python3 vt/scripts/build_vt_city_councils.py            # read every page, prove every name, write
    python3 vt/scripts/build_vt_city_councils.py --check    # offline
    python3 vt/scripts/build_vt_city_councils.py --watch    # is every name still on its page?

The work is scripts/city_councils.py, which says what the proof is and what it
cannot prove. This file says which place, how many seats it has, and how it
elects. The seats are in vt/data/source/vt-city-council-seats.json, kept by
hand.

WHICH PLACE. The one the done standard counts (docs/expected-governments.json,
Census 2020 population of 25,000 or more): the City of Burlington, 44,743.
Vermont's other towns and cities name nobody on the Town or City card, and gap
vt-municipal-officeholders says so.

WHERE THE NAMES COME FROM, read on 2026-11-28:
  * The councilors: the City Council page (www.burlingtonvt.gov/388/City-Council)
    shows its list of members in a frame, and the frame is a page of its own on
    www2.burlingtonvt.gov, which the build reads. It prints each councilor's
    ward or district, party, the year the term ends, an e-mail address at
    burlingtonvt.gov and, for 10 of the 12, a number. The page the card links is
    the City Council page.
  * The mayor: the mayor's office page. The number it prints is the office's
    (802-865-7272, beside "Mayor's Office"), so none ships for the mayor; City
    Hall's main line, 802-865-7000, is the office's too.
  * www2.burlingtonvt.gov sends its certificate without the intermediate that
    signed it (SSL2BUY EMEA RSA Domain Validation Secure Server CA, measured
    2026-11-28 with openssl s_client: "unable to verify the first
    certificate"), so it is read with the pinned "ssl2buy-emea-rsa-dv" in
    scripts/aia_bundle.py added to the roots, never with verification off.

HOW THE CITY ELECTS. The city charter, 24 App. V.S.A. chapter 3, section 3
(legislature.vermont.gov, read 2026-11-28): "the legal voters of each of the
South, Central, East, and North City Districts shall, from among the legal
voters of their respective district, elect a City Councilor for a two-year
term", biennially from March 2015, and "the legal voters of each ward shall
elect a City Councilor for a two-year term", biennially from March 2018. The
page's term years agree: 2027 for the four district seats and 2028 for the
eight ward seats. The mayor is elected by the whole city every three years from
March 2003 (section 3(a)), so next in March 2027. Each district is two wards
(section 2(b), as Act M-8 of 2026, signed 27 April 2026, restates it): East,
Wards 1 and 8; Central, Wards 2 and 3; South, Wards 5 and 6; North, Wards 4
and 7.

WARDS. Burlington's eight wards and four districts are drawn by the Burlington
Ward layer (vt/scripts/build_vt_city_wards.py, from the city's own map), whose
--check holds every drawn ward and district to a seat here.

RE-READ. Burlington elects on the first Tuesday in March;
.github/workflows/watch-city-council-pages.yml re-reads every page weekly.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(REPO, "scripts"))

import city_councils as cc  # noqa: E402

# Seats, the mayor included, as the city's own page gives them on 2026-11-28.
# A charter change moves this legitimately: read the page, then change the
# number deliberately.
SEATS = {
    "5010675": 13,  # Burlington: mayor, 8 ward and 4 district councilors
}

SPEC = cc.Spec(
    tag="vt",
    label="build_vt_city_councils",
    user_agent="districtry/1.0 (+https://districtry.com/vt/)",
    seats_file="vt-city-council-seats.json",
    out_file="vt-city-councils.json",
    seats=SEATS,
    # 12 councilors' e-mail addresses and 10 numbers were written down on
    # 2026-11-28; these floors are about two thirds of each.
    min_emails=8,
    min_phones=7,
    wards_file="vt-city-wards.json",
    intermediates={"www2.burlingtonvt.gov": "ssl2buy-emea-rsa-dv"},
)

if __name__ == "__main__":
    cc.main(SPEC, __doc__)
