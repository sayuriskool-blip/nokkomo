# Nokkomo Video Studio

The computer-only dashboard for the existing Nokkomo video workflow. It runs on `http://127.0.0.1:8765` and keeps generation, rendering, uploads, previews, editing, the stockpile, and the Make/Cloudinary queue together. It does not require a hosted web server or a cloud rendering account.

## Start

1. Download or pull this repository onto the computer that will generate videos. Keep the full `brand/`, `videos/`, and `workflow/` folders.
2. Install **Python 3.10+** if it is missing. Windows: double-click **Start Studio.cmd**. macOS: double-click **Start Studio.command** (or run `sh "Start Studio.command"` in Terminal). Linux: run `sh start-studio.sh`.
3. In **Computer setup**, install Node.js 22+ if needed, then click **Check / install video tools**. This installs the pinned HyperFrames CLI and SDK, a rendering browser, bundled FFmpeg/FFprobe fallbacks, and timezone data.
4. Install/connect **ChatGPT through Codex** or **Claude Code** using the account buttons. Each person uses their own provider account. The dashboard uses native coding-agent login, not a password form or an AI API key.
5. Choose the existing Nokkomo workspace folder if this dashboard is not inside that checkout.

Keep the terminal window and computer awake during generation and rendering. Closing Studio cancels running jobs; partially written projects are retained. Previously queued posts continue through Make when this computer is off.

For a different port: `python server.py --port 8766`. For automated checks without a browser opening: `python server.py --no-open`. For separate local state: `--data-dir /path/to/state`. Network binding is intentionally limited to loopback; this app is not a LAN or public web server.

## What works

- Overview, creation controls, stockpile search/filters/bulk selection, and a Pacific-time weekly calendar.
- On-demand generation with standard/ASMR styles, season/theme, flavor, characters, custom idea, and batches of 1-6 videos.
- Real local background jobs with logs, failure reporting, cancellation, and restart recovery.
- Native Codex device-code sign-in and Claude Code sign-in. Account credentials remain in the official agent's local credential storage. The app never asks for your ChatGPT/Claude password.
- Generated-video previews and existing run import, without assuming a recorded queue is live or deleting unavailable media.
- Upload multiple finished MP4 files (up to 100 MB each), validate them with FFprobe, and generate thumbnails locally.
- Targeted AI edits with a selected time range and a point annotation on the paused preview.
- Direct HyperFrames element text/style/position/timing edits through the pinned SDK, followed by a real render and brand check.
- FFmpeg clip trimming, center-cropping to 9:16, and audio volume changes for uploaded/flattened videos.
- Local source/render version snapshots and restoration; queued/posted versions must be copied or unscheduled before editing.
- Cloudinary upload, queue refresh, next eligible posting slot, explicit dates, rescheduling, and cancellation using the existing Make-compatible tags/context.
- Google Drive OAuth, direct uploads to the selected archive folder, and published-link/CSV exports.

## Review and automatic modes

**Review before scheduling** requires the exact current video version to be reviewed and its checks to pass. **Automatic: check and schedule** queues generated videos only when independent automated checks pass and the generation agent recorded its visual inspection. Edits invalidate earlier review. Uploaded files use technical media validation rather than forcing them through the Noki-specific brand checker.

Failed checks hold a video. An agent exiting successfully is not enough: the batch must produce its completion manifest, run records, actual rendered files, and valid video metadata. Never use Make's **Run once** as a test; it can publish a real post.

## Connect publishing

Cloudinary accepts an existing `CLOUDINARY_URL`, `%USERPROFILE%\.nokkomo\cloudinary.env` / `~/.nokkomo/cloudinary.env`, or a connection URL entered in Computer setup. Secrets entered in the app are stored in `.state/connections.json`, outside version control and with restrictive file permissions where supported. They are not returned in API state or saved in browser storage. Use separate OS user accounts on a shared computer.

The existing Make scenario must already connect the desired Instagram and Cloudinary accounts. Follow [the existing setup guide](../workflow/SETUP-make.md), enable the daily Pacific schedule, and confirm it in Computer setup. This application **does not create or automatically reconfigure the Make scenario**. Changing the displayed posting time clears its confirmation until you update Make as well.

Queue refresh is read-only. It deliberately does not run `queue_cloudinary.py sync` / `mark_posted.sh`, which can delete local copies. Removal from the queue removes all dated posting tags as well as `queued`, so Make no longer selects the asset. Changes close to publication time are blocked because Make might already be processing the post. A timeout during upload is recorded as an uncertain result; refresh before retrying.

Scheduling and date changes are confirmed by reading the saved Cloudinary asset back. Date changes explicitly replace posting tags, rather than adding a new date alongside an old one. A posting slot occupied outside Studio also blocks scheduling. Captions are limited to **1,024 characters including the account mention**, because the existing Make workflow reads the caption from Cloudinary contextual metadata. MP4s are checked against the Reels media requirements and remuxed locally for fast start without changing their picture or audio content.

The first available Monday/Tuesday/Wednesday slots are filled first; Thursday-Sunday are available as extras. One video per day. Today is available only at least 20 minutes before the posting time. Dates use `America/Los_Angeles`, including DST, independent of the computer's own timezone.

## Google Drive archive

Create a Google Cloud project, enable Drive API, and create a **Desktop app OAuth client**. If its consent screen is in Testing, add your own Google account as a test user. Choose that client JSON in Computer setup, connect Google Drive, and enter the destination folder ID from the shared Noki kit's URL. The OAuth callback uses the local app's port. Drive access is requested so the app can save into an existing shared folder. Uploading an archive never removes local copies.

The app checks destination permissions, supports shared drives, uploads in resumable chunks, and verifies the stored size and checksum. Retrying an interrupted upload resumes its saved session; archiving a changed render creates a new archive instead of mistaking equal file sizes for identical content. Google authorization uses PKCE and single-use state.

## Verify connected services

In **Computer setup**, click **Run connection checks**. This makes real read-only requests using your configured accounts: Cloudinary authentication and queue reads, plus Google Drive authentication and destination permissions. The report persists in the dashboard and labels missing or failed connections explicitly. It does not upload a test video or trigger a post. A Make scenario link and its confirmation checkbox cannot prove that its connections, enabled schedule, or latest run are healthy; inspect those in Make's History before relying on unattended publishing.

See [TESTING.md](TESTING.md) for the recorded verification results and remaining live-account checks. Automated contract tests use loopback service emulators; they do not prove that your production accounts are connected.

## University portal

The portal platform, authorization, and week definitions have not been provided. The dashboard therefore collects real published links and exports them, and labels automatic portal submission **Access needed**. It does not claim to submit to an unknown portal.

## Local data and verification

Private app data lives in `studio/.state/`: SQLite records, local uploads/renders, thumbnails, snapshots, jobs, and optional connector credentials. `.state/`, `.tools/`, and `node_modules/` are ignored by Git. Back up `.state/` if you want to retain uploaded videos and version history when moving computers. The original repository's files are not copied into this private data directory on startup.

Studio disables HyperFrames usage analytics in its child processes with the tool's documented `HYPERFRAMES_NO_TELEMETRY=1` and `DO_NOT_TRACK=1` controls. Its brand checker uses Studio's pinned CLI on Windows, macOS, and Linux, without relying on the original computer's Pinokio installation.

Run `python -m unittest discover -s tests -v` for the offline regression suite. It covers local persistence, API origin/token checks, media uploads/ranges, FFmpeg editing/restoration, SDK element edits, review gates, duplicate/conflicting queue operations, unknown upload outcomes, and Pacific dates. Cloud calls are mocked; the suite never posts to Instagram or accesses a production queue.

HyperFrames CLI and SDK are pinned to **0.8.185** for the existing projects. Installed native agent CLIs are reused; the app only installs an agent when its setup button is selected. Provider authentication and live generation, Cloudinary mutations, and Google Drive uploads must be verified after the owner connects those accounts on their computer. No credentials are shipped with this repository.
