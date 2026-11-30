#!/usr/bin/env python3
"""A verification bundle for the servers that omit their intermediate — the COLES PATTERN.

WHAT THE PATTERN IS. A server that sends only its LEAF certificate and leaves
out the intermediate that signed it produces a chain no plain client can
complete: requests, curl and urllib all stop at "unable to get local issuer
certificate". A browser papers over it by fetching the missing issuer from the
certificate's own Authority Information Access extension, so the site loads
perfectly for a person and reads as DEAD to every automated sweep. That single
misreading has cost this project four counties: Coles (found 2026-08-17, shipped
as the 64th), Vermilion and Gallatin (2026-08-21, Gallatin shipped the same
afternoon as the 76th), and Knox's GIS server (2026-08-22), whose record said
the county "refuses every request" when what refused was its website.

WHY THIS IS SHARED CODE. A pinned hash that exists in two files is a pin that
drifts; this is the one copy. An earlier version of this docstring said every
affected host sat behind the SAME GoDaddy intermediate — that stopped being
true the day Gallatin (Sectigo) and Vermilion (GoGetSSL) were chased, and for
a while each of those scrapers carried its own inline copy of this machinery.
The 2026-08-24 scripts audit folded all of them back here, where the table
below now keys three CAs.

WHAT IT NEVER DOES. It does not disable verification and nothing built on it
may. The download is over plain HTTP BY DESIGN — that is the AIA URI the
certificate itself publishes — and is safe because the bytes are pinned by hash
here and because the caller's requests still verify the whole chain against
the trusted roots plus this one extra anchor. If a county fixes its chain this
keeps working (a spare trust anchor is harmless). If a county moves to a
different CA the pin fails LOUDLY, which is the state a human can act on.

NOT GATED ON robots.txt, AND THE REASON IS THE HANDSHAKE RATHER THAN THE HOST.
What this fetches is a CERTIFICATE -- an intermediate CA certificate from the
AIA url printed inside a leaf certificate a host just served us, at
certificates.godaddy.com, crt.sectigo.com and crt.usertrust.com. It is a step
in completing a TLS chain, over plain http because a certificate is signed and
carries its own integrity, and each one is pinned by hash here. No page is
read, no link is followed, no url is discovered; the address comes out of the
certificate the host itself handed over in order to be verified.

THE TEST IS WHETHER SOMEBODY'S PAGES ARE BEING READ, never which host answers.
robots.txt governs a crawler reading a site's public content, and a CA's
certificate repository is infrastructure a TLS client is expected to fetch --
the whole point of an AIA url is that clients follow it. Gating it would also
be circular in the case this module exists for: the four hosts it completes
chains for serve an incomplete chain, so THEIR robots.txt cannot be read until
the intermediate is in hand. An unauthenticated read of an ordinary page on
any of these three hosts would be gated in full.
"""

import base64
import hashlib
import os
import tempfile
import time
import urllib.error
import urllib.request

# The AIA caIssuers URIs printed inside these counties' own leaf certificates,
# and the SHA-256 of the certificate each serves. Pinned so the download cannot
# be substituted. Keys are the intermediate's identity, not a county's: two
# counties behind the same CA share an entry, and a county that re-keys its
# chain gets a deliberate pin update here, never a loosened check.
INTERMEDIATES = {
    "godaddy-g2": {  # colesco.illinois.gov, gis.knoxcountyil.gov, gis.cmpdd.org
        "url": "http://certificates.godaddy.com/repository/gdig2.crt",
        "sha256": "973a41276ffd01e027a2aad49e34c37846d3e976ff6a620b6712e33832041aa6",
        "subject_cn": "Go Daddy Secure Certificate Authority - G2",
    },
    "sectigo-ov-r40": {  # gallatinco.illinois.gov
        "url": "http://crt.sectigo.com/SectigoPublicServerAuthenticationCAOVR40.crt",
        "sha256": "8eb2f17d668941c39a7fca0cee127ae0ebaf444610631cca3cd19eab46c5824a",
        "subject_cn": "Sectigo Public Server Authentication CA OV R40",
    },
    "gogetssl-rsa-dv": {  # www.vercounty.org
        "url": "http://crt.usertrust.com/GoGetSSLRSADVCA.crt",
        "sha256": "43cac31ef8e8ba1b4b16b8206e4c0a26c5badb2fc3aa09e90170e41b66c2fd64",
        "subject_cn": "GoGetSSL RSA DV CA",
    },
    # www.legislature.ms.gov — the Mississippi Legislature, whose leaf (issued to
    # the state's Department of Information Technology Services) names this
    # intermediate's AIA address; read and hashed 2026-10-15. The first instance
    # file to need a pin: ms/scripts/build_ms_legislature_roster.py.
    "globalsign-rsa-ov-2018": {
        "url": "http://secure.globalsign.com/cacert/gsrsaovsslca2018.crt",
        "sha256": "b676ffa3179e8812093a1b5eafee876ae7a6aaf231078dad1bfb21cd2893764a",
        "subject_cn": "GlobalSign RSA OV SSL CA 2018",
    },
    # www.huntingdoncountypa.gov and www.mifflincountypa.gov — two Pennsylvania
    # counties whose leaves name this intermediate's AIA address (issuer
    # "GoDaddy TLS Root CA - R1"); read and hashed 2026-11-28 for
    # pa/scripts/build_pa_county_commissioners.py.
    "godaddy-tls-dv-r1v1": {
        "url": "http://certificates.godaddy.com/repository/gd_tls_issuing_dv-r1v1.crt",
        "sha256": "7a43bc7747d0633fbd90ff900c9242417c027dbdca05af72da9a70e3518dbe2e",
        "subject_cn": "GoDaddy TLS Intermediate CA DV - R1v1",
    },
    # www2.burlingtonvt.gov and maps.burlingtonvt.gov — the City of Burlington,
    # Vermont, whose wildcard leaf (issued 2 November 2026) names this
    # intermediate's AIA address (issuer Sectigo Public Server Authentication
    # Root R46); read and hashed 2026-11-28 for vt/scripts/build_vt_city_councils.py
    # and vt/scripts/build_vt_city_wards.py.
    "ssl2buy-emea-rsa-dv": {
        "url": "http://crt.sectigo.com/SSL2BUYEMEARSADomainValidationSecureServerCA.crt",
        "sha256": "58f0f756758e93fb0b6b17a36a3850475d68bc0d6c99cbe22a1b18351c89ff1f",
        "subject_cn": "SSL2BUY EMEA RSA Domain Validation Secure Server CA",
    },
    # www.portlandmaine.gov — the City of Portland, Maine, whose wildcard leaf
    # (issued 15 January 2026) names this intermediate's AIA address (issuer
    # USERTrust RSA Certification Authority); read and hashed 2026-11-28 for
    # me/scripts/build_me_city_councils.py.
    "netsol-rsa-ov-ca3": {
        "url": "http://crt.netsolssl.com/NetworkSolutionsRSAOVSSLCA3.crt",
        "sha256": "90333450a3af1f42db5954f84914b1862771eab466ce52fdd19eaac3594edd3b",
        "subject_cn": "Network Solutions RSA OV SSL CA 3",
    },
    # www.florenceaz.gov — the Town of Florence, Arizona, whose leaf names this
    # intermediate's AIA address (issuer Sectigo Public Server Authentication
    # Root R46); read and hashed 2026-11-28 for az/scripts/build_az_city_councils.py.
    "sectigo-dv-r36": {
        "url": "http://crt.sectigo.com/SectigoPublicServerAuthenticationCADVR36.crt",
        "sha256": "8c54c334b66ba4e426772af4a3f9136c19a1aec729fdb28c535c07a5a4ef22e0",
        "subject_cn": "Sectigo Public Server Authentication CA DV R36",
    },
    # mapsrv.clarkcountynv.gov — Clark County, Nevada's GIS download server,
    # whose leaf names this intermediate's AIA address (issuer Sectigo Public
    # Server Authentication Root R46); read and hashed 2026-11-29 for
    # nv/scripts/build_nv_precincts.py.
    "sectigo-ov-r36": {
        "url": "http://crt.sectigo.com/SectigoPublicServerAuthenticationCAOVR36.crt",
        "sha256": "6542d176bed50f193c0ce297ae44ecd8a0a86bec2ede682769344059b4e78530",
        "subject_cn": "Sectigo Public Server Authentication CA OV R36",
    },
}

TIMEOUT = 60
# GoDaddy's repository sometimes answers a request with a 302 to its own
# address: 2 of 6 plain fetches did on 2026-10-15, behind its Sucuri proxy, and
# the next request was answered with the certificate. urllib gives up on such a
# redirect as a loop once it repeats, which stopped a run of
# ms/scripts/validate_sources.py the same day while the rest of that run read
# the same certificate. So a failed download is tried again; the bytes are
# still held to the pin, so a retry can only return the certificate or fail.
ATTEMPTS = 3
RETRY_SECONDS = 3


def ca_bundle(label, key="godaddy-g2"):
    """The trusted roots + the intermediate these servers omit.

    Returns the path to a temp file the caller is responsible for deleting.

    `label` names the caller in the failure message, because the thing a human
    needs to know first is WHICH county's certificate authority moved. `key`
    picks the pinned intermediate from INTERMEDIATES above.

    The roots are whatever store the rest of the run already trusts: in CI no
    override is set and that is certifi (requests' own store, so callers trust
    exactly what every other scraper in this repo trusts); behind a
    TLS-terminating egress proxy REQUESTS_CA_BUNDLE/SSL_CERT_FILE names a
    bundle that includes that proxy's root, and swapping certifi in for it
    would break the one fetch this function exists to enable.
    """
    import certifi

    spec = INTERMEDIATES[key]
    roots_path = (os.environ.get("REQUESTS_CA_BUNDLE")
                  or os.environ.get("SSL_CERT_FILE") or certifi.where())

    for attempt in range(1, ATTEMPTS + 1):
        try:
            der = urllib.request.urlopen(spec["url"], timeout=TIMEOUT).read()
            break
        except (urllib.error.URLError, OSError):
            if attempt == ATTEMPTS:
                raise
            time.sleep(RETRY_SECONDS * attempt)
    got = hashlib.sha256(der).hexdigest()
    if got != spec["sha256"]:
        raise SystemExit(
            "%s: the intermediate at %s hashed %s, expected %s — the certificate\n"
            "authority may have changed. Do NOT loosen this check; re-read the\n"
            "leaf's AIA extension and update the pin deliberately."
            % (label, spec["url"], got, spec["sha256"]))
    body = base64.encodebytes(der).decode("ascii")
    pem = "-----BEGIN CERTIFICATE-----\n%s-----END CERTIFICATE-----\n" % body
    bundle = tempfile.NamedTemporaryFile(suffix=".pem", mode="w", delete=False)
    with open(roots_path, "r") as roots:
        bundle.write(roots.read())
    bundle.write("\n# %s (AIA-supplied; the server omits it)\n"
                 % spec["subject_cn"])
    bundle.write(pem)
    bundle.close()
    return bundle.name
