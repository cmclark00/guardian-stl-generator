"""Quick liveness check for the Destiny 1 geometry pipeline.

Paste your key into config.py, then run:  python diag.py

It answers one question without the slow full DB rebuild:
is Bungie still serving D1 mobile geometry, or has it been purged?
"""
import io
import json
import struct
import zipfile
import sqlite3
import urllib.error

import config

print("1. Fetching current D1 manifest...")
manifest = json.loads(config.urlopen(config.MANIFEST_URL).read().decode())
gearPath = config.BUNGIE_HOST + manifest["Response"]["mobileGearAssetDataBases"][1]["path"]
print("   gear asset DB:", gearPath)

print("2. Downloading + unzipping the current gear asset DB...")
gearZip = zipfile.ZipFile(io.BytesIO(config.urlopen(gearPath).read()))
dbName = next(n for n in gearZip.namelist() if "asset_sql_content" in n)
gearZip.extract(dbName)

print("3. Reading one item's geometry list from the CURRENT DB...")
c = sqlite3.connect(dbName).cursor()
row = c.execute("SELECT id, json FROM DestinyGearAssetsDefinition").fetchone()
itemId = struct.unpack('<I', struct.pack('<i', row[0]))[0]
geoFiles = json.loads(row[1])["content"][0]["geometry"]
print("   item id", itemId, "->", len(geoFiles), "geometry file(s)")
geoFile = geoFiles[0]

url = config.BUNGIE_HOST + "/common/destiny_content/geometry/platform/mobile/geometry/" + geoFile
print("4. Trying to download geometry:", url)
try:
    data = config.urlopen(url).read()
    print("   SUCCESS - downloaded", len(data), "bytes. Pipeline is ALIVE.")
except urllib.error.HTTPError as e:
    print("   FAILED -", e.code, e.reason, "- D1 geometry appears purged from the CDN.")
