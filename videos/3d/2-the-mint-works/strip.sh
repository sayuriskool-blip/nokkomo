#!/usr/bin/env bash
# strip.sh in.y4m out.png firstframe step count [width] [cols]
f=$1; o=$2; a=$3; s=$4; c=$5; w=${6:-200}; k=${7:-$5}
ffmpeg -v error -y -i "$f" -vf "select='gte(n,$a)*not(mod(n-$a,$s))',scale=$w:-1,tile=${k}x$(( (c+k-1)/k ))" -frames:v 1 "$o"
