#!/bin/bash
# Full pipeline: rebuilds datos/ from entradas/ + open data downloaded on the fly.
# Usage: bash scripts/run_all.sh   (from the repository root)
set -euo pipefail
export ENTRADAS=${ENTRADAS:-entradas} CACHE=${CACHE:-cache} K=${K:-2.0}
OUT=datos; cd "$(dirname "$0")/.."; export PYTHONPATH=scripts
WORK="$CACHE/work"; mkdir -p "$CACHE/ccpp" "$WORK"; python3 -c "import zipfile,sys;zipfile.ZipFile('$ENTRADAS/CCPP_0.zip').extractall('$CACHE/ccpp')"
python3 scripts/ov_scan.py && python3 scripts/ov_fetch.py            # roads (Overture/OSM)
python3 scripts/ov_scan_water.py && python3 scripts/ov_fetch_water.py # rivers
python3 scripts/ov_places.py                                          # named health facilities (Overture)
python3 scripts/ov_divisions.py                                       # province populations
python3 scripts/elev10.py                                             # elevation tiles
python3 scripts/hrsl_grid.py                                          # population grid (HRSL)
python3 scripts/rivers.py                                             # navigable river graph
python3 scripts/process3.py "$WORK"                                   # facilities + villages
python3 scripts/travel3.py "$WORK" run                                # travel times
python3 scripts/population3.py "$WORK"                                # population per village
python3 scripts/export.py "$WORK" "$OUT"                              # website data, downloads, meta.json
