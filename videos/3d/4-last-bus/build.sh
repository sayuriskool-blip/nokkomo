#!/usr/bin/env bash
# joins the rig and the scene and checks the script at a few times (no times given: only the join and one check)
cd /c/Users/PC/Nokkomo-3D/4-last-bus; export PATH="$HOME/.local/bin:$PATH"
sed '51s/lift=0.42/lift=_lift/; 51s/lie=(0,0,-1)/lie=_lie/' ../shared-noki/noki.pipe > work/rig.pipe      # my own copy: fur of the body can be blown by the shout
cat work/rig.pipe scene.pipe scene2.pipe > work/full.pipe
for t in ${*:-3.2}; do echo "t=$t"; bob eval -q --set t0=$t --set furd=0.1 work/full.pipe 2>&1 | head -5 | cut -c1-300; done
