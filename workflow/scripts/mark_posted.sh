#!/usr/bin/env bash
# Mark a run as posted once its Reel is up (posted on instagram.com, or by Sayuri from her phone):
#   bash workflow/scripts/mark_posted.sh workflow/runs/<run> [reel link]
# Moves "Noki videos/Not posted yet/<folder>.mp4" to "Noki videos/Posted/", sets the run's post + status.
set -e
source "$(dirname "${BASH_SOURCE[0]}")/env.sh"
RUN="$(cd "$1" && pwd)"; LINK="$2"
FOLDER="$("$WF_PY" -c "import json,sys; print((json.load(open(sys.argv[1],encoding='utf-8')).get('delivered') or {}).get('folder_name') or '')" "$RUN/run.json")"
[ -n "$FOLDER" ] || { echo "run.json has no delivered.folder_name"; exit 1; }
VF="$NOKKOMO/$("$WF_PY" -c "import json;print(json.load(open(r'$(cygpath -w "$WF/config.json")'))['delivery'].get('videos_folder','Noki videos'))")"
mkdir -p "$VF/Posted"
if [ -f "$VF/Not posted yet/$FOLDER.mp4" ]; then mv "$VF/Not posted yet/$FOLDER.mp4" "$VF/Posted/"
elif [ ! -f "$VF/Posted/$FOLDER.mp4" ]; then echo "warning: $FOLDER.mp4 not found in Not posted yet" >&2; fi
"$WF_PY" "$WF/scripts/run.py" set "$RUN" post "{\"manual\": true, \"permalink\": \"$LINK\"}"
"$WF_PY" "$WF/scripts/run.py" status "$RUN" posted "posted on Instagram${LINK:+: $LINK}"
echo "$VF/Posted/$FOLDER.mp4"
