#!/usr/bin/env bash
# render.sh name [spp] [t0] [n]   moving preview into work/name.y4m, from a frozen copy of the scene (one GPU slot)
cd "$(dirname "$0")"; export PATH="$HOME/.local/bin:$PATH"; S=$(date +%s); cp scene.pipe work/$1.pipe
bash ../tools/gpu-render.sh -q --set t0=${3:-0} --set n=${4:-240} --set spp_=${2:-24} --out work/$1.y4m work/$1.pipe > work/$1.log 2>&1
echo "exit $?, $(( $(date +%s)-S )) s with the queue" >> work/$1.log
