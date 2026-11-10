# Noki video workflow

Idea → video → brand check → Instagram Reel, for Nokkomo Mints' penguin Noki. Everything lives in this OneDrive folder, so it keeps working after old conversations are deleted and on any PC that has OneDrive + the tools below.

## How to use it
Open Claude Code in the `Nokkomo` folder (desktop app: pick the folder; or `claude` in a terminal there) and say what you want:

| You say | What happens |
|---|---|
| `/noki-auto` or "make 2 videos automatically" (optionally "about finals week") | **Fully automatic:** ideas → videos → brand check → scheduled as Reels on smokingpenguin23, one per day, tagging @nokkomomints. Anything failing the check is held, not posted. |
| `/noki-approve` or "give me video ideas" | **Approval mode:** 5 ideas → you pick → video → you review / ask for changes → posts only when you say "post it". |
| (default after any batch) | Videos are scheduled **one per day** at the daily time (`config.json` → `schedule`), on Instagram's own free scheduler (posts even when the PC is off). Scheduled Reels can't have a collaborator, so their caption mentions @nokkomomints. |
| "post them now" / "post them at 4:30, 6:30 and midnight with the collab" | Shares right away with @nokkomomints as collaborator, or each at its time (a one-time scheduled task; the Claude desktop app has to be open). |
| "make an ASMR video" | A video subtype (recipes in `videos/noki-shorts/_shared/subtypes/`). |
| "ideas only" | Just the ideas, in the kit's pitch format (good for texting Daniel). |
| "change the caption on the gym video" | Revises a run and shows you the new render. |
| "update the Instagram results" | Claude reads each posted Reel's numbers into `ideas/history.md`. |
| `python workflow/scripts/run.py list` | Every video made, its status and Instagram link. |

From your phone: start the session on a PC with Remote Control on (Claude app → the session), then talk to it the same way. The PC has to be awake (AwayMode's "leave" keeps it awake with one screen to cut heat).

## What's where
- `workflow/config.json`: the current settings (account, collaborator, hashtag captions, posting mode, engine, Kling cap, delivery folders). Change settings here.
- `docs/decisions.md`: every decision Sayuri made, with its date and why. Add an entry whenever a rule changes.
- `workflow/runs/<date>-<title>/run.json`: one folder per video: idea, status, project, render, brand check, revisions, delivery, Instagram result, log.
- `workflow/ideas/history.md`: everything already made (so ideas don't repeat), with Sayuri's verdict and Instagram results.
- `videos/noki-shorts/<N>-<slug>/`: the HyperFrames project and renders for each video. `videos/noki-shorts/_shared/` is the engine (kit poses, NK library, music, `BRIEF.md`); `_shared/subtypes/` holds the subtype recipes (ASMR, …).
- `.claude/skills/noki-*`: the workflow steps Claude follows (`noki-auto`, `noki-approve`, `noki-ideas`, `noki-make`, `noki-check`, `noki-publish`).
- Finished videos (plus storyboard docs, when `delivery.storyboard_doc` is on; off since 11-09) land in `Noki kit…/Sayuri_s work…/<MM-DD title video>/` on OneDrive and in the matching folder of the Noki kit's Google Drive (uploaded through Chrome), and the videos in `Noki videos/Not posted yet/`. Once a Reel is posted and confirmed in Drive, `mark_posted.sh` deletes its OneDrive copies: posted Reels live in Google Drive only, to save OneDrive space.

## First-time setup on a PC
1. In Git Bash: `bash workflow/scripts/bootstrap.sh` (makes the Python venv + Node deps in `%USERPROFILE%\.nokkomo\workflow-deps`, then prints what's present).
2. Needs Node + the HyperFrames CLI (`npm install -g hyperframes@0.8.185`) and ffmpeg (`winget install --id Gyan.FFmpeg -e`). The desktop already has both; the laptop needs them once. No GPU needed (only the optional Wan engine needs the RTX 4090).
3. Instagram posting: the Claude in Chrome extension, with instagram.com signed in as smokingpenguin23 (Sayuri signs in herself; Claude never types passwords). The Meta API setup in `workflow/SETUP-instagram.md` is optional and not in use.

## Recording what worked
`workflow/ideas/history.md` has two columns for this, so new ideas can lean on what Sayuri liked and what performed:
- **Sayuri's verdict:** whenever she reacts to a video or a batch, write `MM-DD: <what she liked or didn't>` in its row, close to her words (add later comments after a `;`). Feedback that applies beyond that one video also goes into the subtype recipe or `BRIEF.md` (`noki-publish`, Lessons step).
- **Instagram results:** about a week after a Reel is posted, or when Sayuri says "update the Instagram results", open each posted Reel on instagram.com (signed in as smokingpenguin23) and write `<views> views · <likes> likes · <comments> comments (as of MM-DD)`. Overwrite the cell with the newest numbers. Only read the account while doing this; change nothing.
- **How ideas use them** (`noki-ideas`): moments, characters, flavors and styles with a good verdict or above-average views get new variations (a different moment of the same kind); what she disliked or what underperformed is avoided. A moment is still never repeated.

## Status (2026-11-02)
- Working: HyperFrames engine + Noki kit poses (14 noki-shorts plus the one-offs), parallel builds with subagents, the ASMR subtype, storyboard docs (switched off 11-09, `delivery.storyboard_doc`), OneDrive delivery, the brand checker, posting on instagram.com with @nokkomomints as collaborator, and timed posts through one-time scheduled tasks.
- Blocked: Google Drive uploads (Chrome isn't signed in to `sschey@usc.edu`; the step skips itself). Meta API posting (`ig_publish.py`, tested offline with mocked tests, never live) because Meta developer registration failed.
- Not yet tested live: Kling AI clips (connected; not used yet), Wan 2.2 local (installed in Pinokio, one test clip on Oct 15; not automated).
