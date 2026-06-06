# guardian-stl-generator

Generate `.stl` files of Destiny gear from Bungie's mobile geometry assets, for 3D printing.

Fork of [bepo13/destiny-stl-generator](https://github.com/bepo13/destiny-stl-generator)
(MIT), modernized and being extended toward **Destiny 2**.

## Goal

3D-print a player's Destiny 2 Guardian. The long-term target is: log in → read your
equipped loadout via the Bungie API → generate an STL for each equipped piece → assemble.

## Status

| Piece | State |
|-------|-------|
| Original D1 tool | Updated to run on modern Python 3 + current Bungie API (see "What changed") |
| D1 geometry pipeline | Code path verified end-to-end; **bundled 2015 `gear.db` has stale geometry hashes that 404** — run `update` to rebuild, or just run `diag.py` |
| D2 port | **Not built yet.** Architecture mapped (D2 reuses the same `mobileGearAssetDataBases` + `.tgxm` format). Blocked on `diag_d2.py` result. |

## What changed from upstream

- `src/config.py` (git-ignored) holds the Bungie API key + URLs and adds the now-required
  `X-API-Key` header to every request. Copy `src/config.example.py` → `src/config.py`.
- D1 API repointed to `https://www.bungie.net/d1/Platform/...` (Bungie relocated it).
- Fixed a broken `import urllib` in `DestinyModel.py` and a 32-bit item-hash conversion
  that was wrong on 64-bit Linux.
- Added `diag.py` (D1) and `diag_d2.py` (D2) liveness probes.

## Setup

```bash
cd src
cp config.example.py config.py      # then edit config.py, set API_KEY
# Get a free key at https://www.bungie.net/en/Application (no OAuth needed)
pip install numpy
```

## Run

**D1 generator** (existing): `python main.py` → type an item name (e.g. `Thunderlord`) →
STL written to `../stl/`. Bundled `gear.db` references dead geometry hashes; type `update`
first to rebuild against the current D1 manifest.

**D2 liveness probe** (decides whether the D2 port is viable):

```bash
python diag_d2.py
```

- "found geometry … TGXM … => ALIVE & parseable" → build the D2 port.
- "NO geometry found" → Bungie stripped D2 mobile geometry; use
  [Charm](https://github.com/MontagueM/Charm) for full game-file extraction instead.

## Next steps

1. Run `diag_d2.py` to confirm D2 mobile geometry is still served.
2. If alive: port `BungieDatabase`/`DestinyModel` to the D2 manifest + `destiny2_content`
   geometry path; handle any new D2 vertex-format / primitive-type enums in `DataParse`/
   `DestinyGeometry`; pick the correct class/gender geometry arrangement.
3. Add OAuth to read a player's equipped loadout and batch-generate their Guardian.

## Notes

- These are the lower-detail "inspect screen" meshes — good for small prints. For
  high-fidelity in-game meshes, use Charm (needs Windows + a D2 install).
- STL is geometry only: no shaders/dyes/colors. Paint after printing.
