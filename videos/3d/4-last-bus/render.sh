#!/usr/bin/env bash
# render.sh PIECE [SPP] [FURD]   PIECE = s1 s2 s3a s3b s4a s4b s5   -> work/shots/PIECE_0000.png ... (540x960, ungraded)
# Renders into work/tmp first; the old frames are replaced only when the new ones are complete.
cd /c/Users/PC/Nokkomo-3D/4-last-bus; P=$1; SPP=${2:-16}; F=${3:-0.4}
case $P in s1) A=0;N=27;; s2) A=27;N=23;; s3a) A=50;N=50;; s3b) A=100;N=55;; s4a) A=155;N=29;; s4b) A=184;N=29;; s5) A=213;N=27;; esac
S=$(date +%s); D=work/tmp/$P-$S; mkdir -p $D work/shots; cp work/full.pipe $D/$P.pipe
T0=$(python -c "print($A/24)")
bash ../tools/gpu-render.sh --gpu --set t0=$T0 --set n=$N --set furd=$F --set spp_=$SPP --out $D/$P.png $D/$P.pipe 2>&1 | tail -2
C=$(ls $D/${P}_*.png 2>/dev/null | wc -l)
if [ $C = $N ]; then mv -f $D/${P}_*.png work/shots/; echo "DONE $P $N frames $(( $(date +%s)-S )) s"; else echo "FAILED $P $C of $N"; fi
