#!/usr/bin/env bash
# strip of moments on the GPU: src/strip.sh NAME "[t,t,...]" COLSxROWS [width of the renders, 360] -> work/NAME.jpg
cd "$(dirname "$0")/.."; N=$1; L=$2; G=$3; W=${4:-360}; rm -rf work/$N; k=$(echo "$L" | tr -cd , | wc -c); k=$((k+1))
LIGHT_SPP=${LIGHT_SPP:-24} bash src/toon6.sh full.pipe work/$N $W --set st_=1 --set n=$k --set "tl_=$L" 2>&1 | tail -6
ffmpeg -v error -y -i work/$N/ink_%04d.png -vf "scale=${CW:-340}:-1:flags=area,tile=$G" -frames:v 1 -q:v 3 work/$N.jpg
