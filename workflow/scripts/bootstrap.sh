#!/usr/bin/env bash
# One-time setup per PC (desktop or laptop): bash workflow/scripts/bootstrap.sh
# Creates the workflow's Python venv and Node deps OUTSIDE OneDrive, in %USERPROFILE%\.nokkomo\workflow-deps.
set -e
source "$(dirname "${BASH_SOURCE[0]}")/env.sh"
mkdir -p "$WF_LOCAL/node"

if [ ! -x "$WF_PY" ]; then
  echo "creating Python venv..."
  # Prefer the Windows py launcher (system Python), not Pinokio's bundled Python
  if command -v py >/dev/null; then py -3 -m venv "$WF_LOCAL/venv"; else python -m venv "$WF_LOCAL/venv"; fi
fi
"$WF_PY" -m pip install -q --upgrade pip >/dev/null
"$WF_PY" -m pip install -q -r "$WF/scripts/requirements.txt"

if [ ! -d "$NODE_PATH/docx" ]; then
  echo "installing docx (Node) for storyboard documents..."
  (cd "$WF_LOCAL/node" && npm init -y >/dev/null 2>&1; npm install --silent docx@9)
fi

if ! command -v hyperframes >/dev/null; then
  echo "HyperFrames CLI missing: install Node 22+ and run: npm install -g hyperframes@0.8.185"
fi
command -v ffmpeg >/dev/null || echo "ffmpeg missing: run in PowerShell: winget install --id Gyan.FFmpeg -e"
wf_status
