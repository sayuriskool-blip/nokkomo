#!/usr/bin/env bash
# as shared-noki/toon.sh (three passes through the GPU queue, then ink), but with this video's ink6.py and named files: toon6.sh full.pipe OUTDIR width [bob options]
F=$1; D=$2; W=$3; shift 3; mkdir -p "$D"; HERE=$(cygpath -w "$(cd "$(dirname "$0")" && pwd)")
R="bash /c/Users/PC/Nokkomo-3D/tools/gpu-render.sh --gpu"; S=$(date +%s)
$R --set w_=$((W*2)) --set spp_=1 --set 'pass_="ids"' "$@" --out "$D/ids.png" "$F" > "$D/ids.log" 2>&1 &
$R --set w_=$W --set spp_=16 --set 'pass_="col"' "$@" --out "$D/col.png" "$F" > "$D/col.log" 2>&1 &
$R --set w_=$W --set spp_=${LIGHT_SPP:-48} --set 'pass_="light"' "$@" --out "$D/light.png" "$F" > "$D/light.log" 2>&1 &
wait; grep -iE '^error|error:' "$D"/*.log && exit 1
for p in ids col light; do [ -f "$D/$p.png" ] && mv "$D/$p.png" "$D/${p}_0000.png"; done
echo "passes: $(( $(date +%s) - S )) s"; S=$(date +%s)
/c/Users/PC/Nokkomo-3D/noki-3d-looks/src/.venv/Scripts/python.exe "$HERE\\ink6.py" "$(cygpath -w "$D")" $INK
echo "ink: $(( $(date +%s) - S )) s"
