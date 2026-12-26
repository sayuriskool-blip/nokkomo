#!/usr/bin/env bash
# Comic 3D render: three passes and the ink.   toon.sh full.pipe OUTDIR [width] [--set t0=4.2 --set n=1 ...]   (INK="--key .5" for ink options)
# The script needs top-level w_, spp_ and pass_ (from noki.pipe) and the render() line from the README.
F=$1; D=$2; W=${3:-540}; shift 3; mkdir -p "$D"; rm -f "$D"/{ids,col,light,ink}_*.png
R="bash /c/Users/PC/Nokkomo-3D/tools/gpu-render.sh --gpu"
$R --set w_=$((W*2)) --set spp_=1 --set 'pass_="ids"' "$@" --out "$D/ids.png" "$F" > "$D/ids.log" 2>&1 &
$R --set w_=$W --set spp_=16 --set 'pass_="col"' "$@" --out "$D/col.png" "$F" > "$D/col.log" 2>&1 &
$R --set w_=$W --set spp_=${LIGHT_SPP:-48} --set 'pass_="light"' "$@" --out "$D/light.png" "$F" > "$D/light.log" 2>&1 &
wait; grep -iE 'error' "$D"/*.log && exit 1
for p in ids col light; do [ -f "$D/$p.png" ] && mv "$D/$p.png" "$D/${p}_0000.png"; done       # a single still has no number
/c/Users/PC/Nokkomo-3D/noki-3d-looks/src/.venv/Scripts/python.exe "$(cygpath -w /c/Users/PC/Nokkomo-3D/shared-noki/ink_seq.py)" "$(cygpath -w "$D")" $INK
