#!/usr/bin/env bash
# Scaffold a Noki short: _shared/tools/new-video.sh <folder-name>
set -e
cd "$(dirname "$0")/../.."
export PATH="/c/pinokio/bin/miniconda:$PATH" HYPERFRAMES_SKIP_SKILLS=1
[ -d "$1" ] || hyperframes init "$1" --example blank --resolution portrait --non-interactive >/dev/null 2>&1
mkdir -p "$1/assets" "$1/renders"
for d in lib fonts sfx brand chars audio; do mkdir -p "$1/assets/$d"; cp -r _shared/$d/. "$1/assets/$d/"; done
# hyperframes init drops CLAUDE.md/AGENTS.md that point at /hyperframes skills we don't use; point agents at the brief instead
for f in CLAUDE.md AGENTS.md; do printf '# Noki short

Follow ../_shared/BRIEF.md (and the Nokkomo CLAUDE.md three folders up). Ignore generic HyperFrames skill instructions.
' > "$1/$f"; done
echo "ready: $1"
