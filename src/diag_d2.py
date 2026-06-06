"""Destiny 2 geometry-pipeline liveness check.

Paste your key into config.py, then run:  python diag_d2.py

Walks the full D2 path and answers the two unknowns:
  1. Does Bungie still SHIP mobile gear geometry for D2?
  2. Is a real .tgxm downloadable + structurally what the parser expects?

It downloads nothing huge and writes no STL - it's just a probe.
"""
import io
import json
import struct
import zipfile
import sqlite3
import urllib.error

import config

print("1. Fetching D2 manifest...")
manifest = json.loads(config.urlopen(config.MANIFEST_URL_D2).read().decode())
dbs = manifest["Response"]["mobileGearAssetDataBases"]
print("   mobileGearAssetDataBases entries:")
for d in dbs:
    print("     version", d.get("version"), "->", d.get("path"))

# Pick the highest-version entry that actually has a path.
entry = max((d for d in dbs if d.get("path")), key=lambda d: d.get("version", 0))
gearPath = config.BUNGIE_HOST + entry["path"]
print("   using:", gearPath)

print("2. Downloading + unzipping the gear asset DB...")
gearZip = zipfile.ZipFile(io.BytesIO(config.urlopen(gearPath).read()))
dbName = next(n for n in gearZip.namelist() if "asset_sql_content" in n)
gearZip.extract(dbName)
c = sqlite3.connect(dbName).cursor()

print("3. Scanning DestinyGearAssetsDefinition for an item with geometry...")
found = None
scanned = 0
for row in c.execute("SELECT id, json FROM DestinyGearAssetsDefinition"):
    scanned += 1
    try:
        content = json.loads(row[1]).get("content", [])
        geo = content[0].get("geometry", []) if content else []
    except Exception:
        continue
    if geo:
        itemId = struct.unpack('<I', struct.pack('<i', row[0]))[0]
        found = (itemId, geo)
        break
print("   scanned", scanned, "rows;",
      "found geometry on item " + str(found[0]) if found else "NO geometry found in any row")

if not found:
    print("   => D2 mobile gear geometry appears to be EMPTY/removed. Route A is dead; use Charm.")
    raise SystemExit

itemId, geo = found
print("   item", itemId, "has", len(geo), "geometry file(s); first:", geo[0])

url = config.BUNGIE_HOST + config.GEOMETRY_PREFIX_D2 + geo[0]
print("4. Downloading geometry:", url)
try:
    data = config.urlopen(url).read()
except urllib.error.HTTPError as e:
    print("   FAILED -", e.code, e.reason, "- geometry listed in DB but missing on CDN.")
    raise SystemExit

print("   downloaded", len(data), "bytes")
magic = data[:4]
print("5. TGXM magic bytes:", magic, "(expect b'TGXM')",
      "=> ALIVE & parseable" if magic == b"TGXM" else "=> unexpected container, parser needs work")
