#!/usr/bin/env bash
# Copy a finished run's video + storyboard doc into Sayuri's work on OneDrive:
#   bash workflow/scripts/deliver.sh workflow/runs/<run>
# Folder name comes from run.json delivered.folder_name ("MM-DD <title> video"). Prints the folder path.
# Google Drive is done by Claude afterwards (noki-publish step 3: Drive connector creates the folder; files go up via Chrome),
# unless Google Drive for desktop is installed, in which case set DRIVE_SYNC_DIR to its Sayuri's work folder.
# OneDrive keeps unposted videos only: for a run whose status is already "posted", only the doc is copied.
set -e
source "$(dirname "${BASH_SOURCE[0]}")/env.sh"
RUN="$(cd "$1" && pwd)"
J() { "$WF_PY" -c "import json,sys; d=json.load(open(sys.argv[1],encoding='utf-8')); v=d
for k in sys.argv[2].split('.'): v=(v or {}).get(k)
print(v or '')" "$RUN/run.json" "$1"; }
FOLDER="$(J delivered.folder_name)"; VIDEO="$(J video)"
[ -n "$FOLDER" ] || { echo "run.json has no delivered.folder_name"; exit 1; }
case "$VIDEO" in /*|?:*) ;; *) VIDEO="$NOKKOMO/$VIDEO";; esac
ROOT="${DELIVER_ROOT:-$NOKKOMO/$("$WF_PY" -c "import json;print(json.load(open(r'$(cygpath -w "$WF/config.json")'))['delivery']['onedrive_folder'])")}"  # DELIVER_ROOT: test override
DEST="$ROOT/$FOLDER"
POSTED=""; [ "$(J status)" = "posted" ] && POSTED=1
mkdir -p "$DEST"
[ -n "$POSTED" ] || cp "$VIDEO" "$DEST/$FOLDER.mp4"
DOC="$RUN/$FOLDER - storyboard and plot.docx"
[ -f "$DOC" ] && cp "$DOC" "$DEST/"
if [ -z "$DELIVER_ROOT" ]; then  # Noki videos/Not posted yet: OneDrive keeps unposted videos only (posted ones live in Google Drive)
  VF="$NOKKOMO/$("$WF_PY" -c "import json;print(json.load(open(r'$(cygpath -w "$WF/config.json")'))['delivery'].get('videos_folder','Noki videos'))")"
  mkdir -p "$VF/Not posted yet"
  [ -n "$POSTED" ] || cp "$VIDEO" "$VF/Not posted yet/$FOLDER.mp4"
fi
if [ -n "$DRIVE_SYNC_DIR" ]; then mkdir -p "$DRIVE_SYNC_DIR/$FOLDER"; cp "$DEST"/* "$DRIVE_SYNC_DIR/$FOLDER/"; fi
echo "$DEST"
