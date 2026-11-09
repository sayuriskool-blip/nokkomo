#!/usr/bin/env bash
# Mark a run as posted once its Reel is up (posted on instagram.com, or by Sayuri from her phone):
#   bash workflow/scripts/mark_posted.sh workflow/runs/<run> [reel link]
# Sets the run's post + status. Posted Reels live in Google Drive only (config delivery.delete_posted_from_onedrive),
# so it then deletes the video's OneDrive copies, but ONLY when run.json delivered.drive_size equals the local
# file size (noki-publish sets it after checking the upload in Drive). Otherwise it keeps every file and warns.
set -e
source "$(dirname "${BASH_SOURCE[0]}")/env.sh"
RUN="$(cd "$1" && pwd)"; LINK="$2"
J() { "$WF_PY" -c "import json,sys; d=json.load(open(sys.argv[1],encoding='utf-8')); v=d
for k in sys.argv[2].split('.'): v=(v or {}).get(k) if isinstance(v, dict) else None
print('' if v is None else v)" "$1" "$2"; }
FOLDER="$(J "$RUN/run.json" delivered.folder_name)"
[ -n "$FOLDER" ] || { echo "run.json has no delivered.folder_name"; exit 1; }

"$WF_PY" "$WF/scripts/run.py" set "$RUN" post "{\"manual\": true, \"permalink\": \"$LINK\"}"
"$WF_PY" "$WF/scripts/run.py" status "$RUN" posted "posted on Instagram${LINK:+: $LINK}"

CFG="$WF/config.json"
[ "$(J "$CFG" delivery.delete_posted_from_onedrive)" = "True" ] || { echo "kept OneDrive copies (delete_posted_from_onedrive is off)"; exit 0; }
VF="$NOKKOMO/$(J "$CFG" delivery.videos_folder)"
SW="$NOKKOMO/$(J "$CFG" delivery.onedrive_folder)/$FOLDER"
REF="$VF/Not posted yet/$FOLDER.mp4"; [ -f "$REF" ] || REF="$SW/$FOLDER.mp4"
[ -f "$REF" ] || { echo "no OneDrive copy of $FOLDER.mp4 left"; exit 0; }
DRIVE_SIZE="$(J "$RUN/run.json" delivered.drive_size)"
if [ -z "$DRIVE_SIZE" ] || [ "$DRIVE_SIZE" != "$(stat -c %s "$REF")" ]; then
  echo "warning: kept $FOLDER.mp4 on OneDrive: its Google Drive upload isn't verified (run.json delivered.drive_size is '${DRIVE_SIZE:-missing}'). Upload it to Drive, set delivered.drive_size, then re-run." >&2
  exit 0
fi
RENDER="$(J "$RUN/run.json" video)"; case "$RENDER" in ""|/*|?:*) ;; *) RENDER="$NOKKOMO/$RENDER";; esac
for f in "$VF/Not posted yet/$FOLDER.mp4" "$SW/$FOLDER.mp4" "$RENDER"; do
  if [ -n "$f" ] && [ "$f" != "$REF" ] && [ -f "$f" ] && cmp -s "$f" "$REF"; then rm "$f"; echo "deleted (it's in Drive): $f"; fi
done
rm "$REF"; echo "deleted (it's in Drive): $REF"
