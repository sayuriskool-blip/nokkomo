#!/usr/bin/env bash
# joins the scene and checks it: src/join.sh   -> full.pipe
cd "$(dirname "$0")/.." && export PATH="$HOME/.local/bin:$PATH"
cat src/noki6.pipe src/kit6.pipe src/layout.pipe src/scene.pipe > full.pipe && bob eval -q "$@" full.pipe 2>&1 | tail -${L:-4}
