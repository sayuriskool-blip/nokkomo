# Noki video workflow

Idea → video → brand check → Instagram Reel, for Nokkomo Mints' penguin Noki. Everything lives in this OneDrive folder, so it keeps working after old conversations are deleted and on any PC that has OneDrive + the tools below.

## How to use it
Open Claude Code in the `Nokkomo` folder (desktop app: pick the folder; or `claude` in a terminal there) and say what you want:

| You say | What happens |
|---|---|
| `/noki-auto` or "make 2 videos automatically" (optionally "about finals week") | **Fully automatic:** ideas → videos → brand check → posted as Reels on smokingpenguin23 with @nokkomomints as collaborator. Anything failing the check is held, not posted. |
| `/noki-approve` or "give me video ideas" | **Approval mode:** 5 ideas → you pick → video → you review / ask for changes → posts only when you say "post it". |
| "ideas only" | Just the ideas, in the kit's pitch format (good for texting Daniel). |
| "change the caption on the gym video" | Revises a run and shows you the new render. |
| `python workflow/scripts/run.py list` | Every video made, its status and Instagram link. |

From your phone: start the session on a PC with Remote Control on (Claude app → the session), then talk to it the same way. The PC has to be awake (AwayMode's "leave" keeps it awake with one screen to cut heat).

## What's where
- `workflow/config.json`: the decisions (account, collaborator, no caption, engine, Kling cap, delivery folders). Change settings here.
- `workflow/runs/<date>-<title>/run.json`: one folder per video: idea, status, project, render, brand check, revisions, delivery, Instagram result, log.
- `workflow/ideas/history.md`: everything already made, so ideas don't repeat.
- `videos/noki-shorts/<N>-<slug>/`: the HyperFrames project and renders for each video. `videos/noki-shorts/_shared/` is the engine (kit poses, NK library, music, `BRIEF.md`).
- `.claude/skills/noki-*`: the workflow steps Claude follows (`noki-auto`, `noki-approve`, `noki-ideas`, `noki-make`, `noki-check`, `noki-publish`).
- Finished videos + storyboard docs also land in `Noki kit…/Sayuri_s work…/<MM-DD title video>/` on OneDrive and the matching Google Drive folder.

## First-time setup on a PC
1. In Git Bash: `bash workflow/scripts/bootstrap.sh` (makes the Python venv + Node deps in `%USERPROFILE%\.nokkomo\workflow-deps`, then prints what's present).
2. Needs Node + the HyperFrames CLI (`npm install -g hyperframes@0.8.185`) and ffmpeg (`winget install --id Gyan.FFmpeg -e`). The desktop already has both; the laptop needs them once. No GPU needed (only the optional Wan engine needs the RTX 4090).
3. Instagram posting: one-time Meta setup in `workflow/SETUP-instagram.md`.

## Status (2026-10-24)
- Working and tested: HyperFrames engine + Noki kit poses (9 videos made), parallel builds with subagents, storyboard docs, OneDrive delivery, Google Drive folders (connector) + uploads (Chrome).
- Built and tested offline (81 mocked tests + dry run), not yet live: Instagram posting through Meta's API with Facebook Login for Business (needs the one-time setup in `SETUP-instagram.md`; the first real post confirms the collaborator tag and upload path).
- Brand checker: passes the 8 published-style projects, blocks the 12 s trick-or-treat ad and the bad test fixtures.
- Also not yet tested live: Kling AI clips (connected, 60 credits; not used yet), Wan 2.2 local (installed in Pinokio, one test clip on Oct 15; not automated).
