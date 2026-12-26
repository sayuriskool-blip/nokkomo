#!/usr/bin/env bash
# stills in one queue slot: still.sh name "0,1.6,2.7" [extra --set ...]   -> work/name.jpg (graded, tiled) and work/name_0000.png ...
cd /c/Users/PC/Nokkomo-3D/4-last-bus; name=$1; ts=$2; shift 2; N=$(echo $ts | tr ',' '\n' | wc -l)
bash ../tools/gpu-render.sh --gpu --set st_=1 --set "_tl=[$ts]" --set n=$N --set furd=0.3 --set spp_=12 "$@" --out work/$name.png work/full.pipe 2>&1 | tail -4
[ $N = 1 ] && [ -f work/$name.png ] && mv work/$name.png work/${name}_0000.png
C=$(( N < 4 ? N : 4 )); R=$(( (N + C - 1) / C ))
ffmpeg -v error -y -i work/${name}_%04d.png -frames:v 1 -vf "lut3d=../shared-noki/grade.cube,scale=480:-1,tile=${C}x${R}" work/$name.jpg
