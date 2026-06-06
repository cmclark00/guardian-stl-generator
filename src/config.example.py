"""Template for config.py.

Copy this file to config.py and paste your Bungie API key.
config.py is git-ignored so your key never gets committed.

    cp config.example.py config.py
    # then edit config.py and set API_KEY
"""
import urllib.request

# Get a key (free) at https://www.bungie.net/en/Application -> "Create New App".
# Any key works for these public manifest/geometry reads; OAuth is NOT required.
API_KEY = ""

BUNGIE_HOST = "https://www.bungie.net"

# Destiny 1 API (served under the /d1/ prefix).
MANIFEST_URL = BUNGIE_HOST + "/d1/Platform/Destiny/Manifest/"

# Destiny 2 equivalents (same plumbing, different paths).
MANIFEST_URL_D2 = BUNGIE_HOST + "/Platform/Destiny2/Manifest/"
GEOMETRY_PREFIX_D2 = "/common/destiny2_content/geometry/platform/mobile/geometry/"


def urlopen(url):
    """urllib.request.urlopen with the required X-API-Key header attached."""
    if not API_KEY:
        raise RuntimeError(
            "No Bungie API key set. Copy config.example.py to config.py and set "
            "API_KEY (get one at https://www.bungie.net/en/Application)."
        )
    req = urllib.request.Request(url, headers={"X-API-Key": API_KEY})
    return urllib.request.urlopen(req)
