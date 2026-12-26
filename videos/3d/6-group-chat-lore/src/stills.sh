#!/usr/bin/env bash
# CPU stills, one pass after the other: stills.sh full.pipe OUTDIR width [bob options]   (looks like toon.sh, for blocking out). OUTDIR must be new or hold only old stills: they are overwritten.
export PATH="$HOME/.local/bin:$PATH"; F=$1; D=$2; W=$3; shift 3; mkdir -p "$D"; HERE=$(cygpath -w "$(cd "$(dirname "$0")" && pwd)")
B="nice -n 15 bob render"
$B --set w_=$((W*2)) --set spp_=1 --set 'pass_="ids"' "$@" --out "$D/ids.png" "$F" > "$D/ids.log" 2>&1
grep -iE '^error|error:' "$D/ids.log" && exit 1
$B --set w_=$W --set spp_=6 --set 'pass_="col"' "$@" --out "$D/col.png" "$F" > "$D/col.log" 2>&1
$B --set w_=$W --set spp_=${LIGHT_SPP:-16} --set 'pass_="light"' "$@" --out "$D/light.png" "$F" > "$D/light.log" 2>&1
for p in ids col light; do [ -f "$D/$p.png" ] && mv "$D/$p.png" "$D/${p}_0000.png"; done
/c/Users/PC/Nokkomo-3D/noki-3d-looks/src/.venv/Scripts/python.exe "$HERE\\ink6.py" "$(cygpath -w "$D")" $INK
