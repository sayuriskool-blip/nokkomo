#!/usr/bin/env bash
# stills.sh out.png t1 t2 ...   low-sample stills in one strip, caption band and bottom fifth marked
export PATH="$HOME/.local/bin:$PATH"; cd "$(dirname "$0")"; out=$1; shift; i=0; a=(); f=""
for t in "$@"; do bash ../tools/gpu-render.sh -q ${EX:-} --set n=1 --set t0=$t --set spp_=${SPP:-24} --out work/s_$t.png scene.pipe 2>&1 | grep -v "almost\|^wrote\|^render" ; a+=(-i work/s_$t.png); f+="[$i]drawbox=0:160:540:160:white@0.35:2,drawbox=0:768:540:192:red@0.4:2,scale=${W:-400}:-1[v$i];"; i=$((i+1)); done
l=""; for ((k=0;k<i;k++)); do l+="[v$k]"; done
if [ $i -gt 1 ]; then ffmpeg -v error -y "${a[@]}" -filter_complex "$f${l}hstack=$i" "$out"; else ffmpeg -v error -y "${a[@]}" -filter_complex "${f%;}" -map "[v0]" "$out"; fi
