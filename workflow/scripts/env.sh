# Source this before running workflow commands (Git Bash):  source workflow/scripts/env.sh
# Finds the project, the HyperFrames CLI, ffmpeg and the workflow's Python/Node deps on whichever PC this runs on.

export NOKKOMO="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
export WF="$NOKKOMO/workflow"

# HyperFrames CLI + Node (desktop: Pinokio's miniconda Node; laptop: a normal Node install on PATH also works)
[ -d /c/pinokio/bin/miniconda ] && export PATH="/c/pinokio/bin/miniconda:$PATH"
# laptop: Node from `winget install OpenJS.NodeJS.LTS --scope user` is a zip whose folder (with the global hyperframes) isn't on PATH
_nodebin="$(ls -d /c/Users/*/AppData/Local/Microsoft/WinGet/Packages/OpenJS.NodeJS*/node-v*/ 2>/dev/null | head -1)"
[ -n "$_nodebin" ] && ! command -v hyperframes >/dev/null && export PATH="${_nodebin%/}:$PATH"

# ffmpeg/ffprobe: Pinokio's builds crash on the desktop, so prefer the winget Gyan.FFmpeg build
_ffbin="$(ls -d /c/Users/*/AppData/Local/Microsoft/WinGet/Packages/Gyan.FFmpeg*/ffmpeg-*/bin 2>/dev/null | head -1)"
[ -n "$_ffbin" ] && export PATH="$_ffbin:$PATH"

# Workflow deps live outside OneDrive (per machine): created by workflow/scripts/bootstrap.sh.
# Kept in %USERPROFILE%\.nokkomo (not AppData): the Claude desktop app is MSIX-packaged and silently
# redirects AppData writes, which would hide them from terminals opened outside Claude.
if command -v cygpath >/dev/null; then
  _local="$(cygpath -u "${USERPROFILE:-$HOME}")/.nokkomo/workflow-deps"
  export WF_PY="$_local/venv/Scripts/python.exe"
else
  # Linux (Claude Code cloud sessions): system python3, Playwright's Chromium for HyperFrames.
  # One-time per session: npm install -g hyperframes@0.8.185; docx goes in $WF_LOCAL/node (see bootstrap.sh).
  _local="$HOME/.nokkomo/workflow-deps"
  export WF_PY="$(command -v python3)"
  _chrome="$(ls -d /opt/pw-browsers/chromium-*/chrome-linux*/chrome 2>/dev/null | head -1)"
  [ -n "$_chrome" ] && export HYPERFRAMES_BROWSER_PATH="$_chrome"
  export HYPERFRAMES_SKIP_SKILLS=1
fi
export WF_LOCAL="$_local"
export NODE_PATH="$_local/node/node_modules"

wf_status() {
  echo "project:     $NOKKOMO"
  echo "hyperframes: $(command -v hyperframes >/dev/null && hyperframes --version 2>/dev/null | head -1 || echo MISSING)"
  echo "node:        $(node -v 2>/dev/null || echo MISSING)"
  echo "ffmpeg:      $(command -v ffmpeg >/dev/null && echo ok || echo MISSING)"
  echo "python venv: $([ -x "$WF_PY" ] && echo ok || echo 'MISSING (run workflow/scripts/bootstrap.sh)')"
  echo "docx (node): $([ -d "$NODE_PATH/docx" ] && echo ok || echo 'MISSING (run workflow/scripts/bootstrap.sh)')"
  echo "instagram:   $([ -f "$USERPROFILE/.nokkomo/instagram.env" ] && echo 'credentials file present' || echo 'not set up (see workflow/SETUP-instagram.md)')"
}

# run.json and captions contain emoji; keep Python output UTF-8 on Windows consoles
export PYTHONIOENCODING=utf-8
