#!/usr/bin/env bash
# one 1080x1920 frame at final quality, all passes plus ink, with the seconds of each: src/final1.sh T -> work/final/ink_0000.png
cd "$(dirname "$0")/.."; D=work/final; rm -rf $D; mkdir -p $D; R="bash /c/Users/PC/Nokkomo-3D/tools/gpu-render.sh --gpu --stats"; HERE=$(cygpath -w "$PWD/src")
[ "$NOSTATS" ] && R="bash /c/Users/PC/Nokkomo-3D/tools/gpu-render.sh --gpu"
p(){ local s=$(date +%s%N); $R --set lo_=0 --set n=1 --set t0=$T --set w_=$2 --set spp_=$3 --set "pass_=\"$1\"" --out $D/$1_0000.png full.pipe > $D/$1.log 2>&1; [ -f $D/$1.png ] && mv $D/$1.png $D/$1_0000.png; echo "$1 $2 px, $3 spp: $(( ($(date +%s%N)-s)/1000000 )) ms"; }
T=$1; p ids 2160 1; p col 1080 64; p light 1080 256; s=$(date +%s%N); /c/Users/PC/Nokkomo-3D/noki-3d-looks/src/.venv/Scripts/python.exe "$HERE\\ink6.py" "$(cygpath -w "$D")" --jobs 1; echo "ink: $(( ($(date +%s%N)-s)/1000000 )) ms"; ls $D
