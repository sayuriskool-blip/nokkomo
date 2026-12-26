#!/usr/bin/env bash
# patch.sh FIRST N [SPP] [FURD]: renders film frames FIRST..FIRST+N-1 again and puts them into work/shots under their piece names
cd /c/Users/PC/Nokkomo-3D/4-last-bus; A=$1; N=$2; D=work/tmp/patch$A-$(date +%s); mkdir -p $D; cp work/full.pipe $D/p.pipe; S=$(date +%s)
bash ../tools/gpu-render.sh --gpu --set t0=$(python -c "print($A/24)") --set n=$N --set furd=${4:-0.4} --set spp_=${3:-16} --out $D/p.png $D/p.pipe 2>&1 | tail -1
[ $(ls $D/p_*.png | wc -l) = $N ] || { echo "FAILED patch $A"; exit 1; }
for ((i=0;i<N;i++)); do f=$((A+i)); for x in s1:0 s2:27 s3a:50 s3b:100 s4a:155 s4b:184 s5:213; do [ $f -ge ${x#*:} ] && { p=${x%:*}; o=${x#*:}; }; done; cp $D/$(printf p_%04d $i).png work/shots/$(printf %s_%04d $p $((f-o))).png; done
echo "DONE patch $A $N $(( $(date +%s)-S )) s"
