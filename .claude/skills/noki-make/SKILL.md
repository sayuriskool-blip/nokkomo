---
name: noki-make
description: Build and render one Noki short video from an approved idea with the noki-shorts HyperFrames engine (Noki kit images, real bottle PNGs, shared NK library), optionally with an AI clip from Kling. Used by noki-auto and noki-approve; also for "make a video about …" or revising an existing short.
---

# Make a Noki short

Everything about HOW a short is built is in `videos/noki-shorts/_shared/BRIEF.md` — read it and follow it exactly (beat sheet, NK library, caption rules, layering, dry-mouth faces + push-in, bottom fifth, check/snapshot/render commands). Reference compositions: `videos/noki-shorts/1-8am-lecture/index.html` (one character) and `videos/noki-shorts/8-flavor-face-off/index.html` (three characters, several bottles, camera pan). Always `source workflow/scripts/env.sh` in Bash first.

## Steps
1. **Read the latest lessons first:** `docs/decisions.md` (newest entries first) and, for an idea with a `"style"`, the recipe in `videos/noki-shorts/_shared/subtypes/<style>.md`, including its Change log. They hold Sayuri's latest feedback and what earlier batches learned; pass anything relevant on to builder subagents.
2. **Run folder.** If the caller didn't create one: save the idea JSON to a temp file and `"$WF_PY" workflow/scripts/run.py new --mode <auto|approval> --title "<Title>" --idea <file>`. A new run starts as `idea`; set `approved` once the idea is chosen (auto mode: right away; approval mode: when Sayuri picks it). Record every step with `run.py status` / `run.py log`.
3. **Project.** `N=$("$WF_PY" workflow/scripts/run.py next-project)` then `bash videos/noki-shorts/_shared/tools/new-video.sh "$N-<slug>"`. Set `run.py set RUN project "videos/noki-shorts/$N-<slug>"`, status `building`.
4. **Compose** `index.html` from the idea, following BRIEF.md: `caption` from frame 0, `wow_caption` at 5.1 s (default `mouth: watered 💧`), `payoff_caption` + end tag; 9 s beat sheet; `music-<music_mood>.wav`; one `NK.bottle` per flavor (literal flavor strings); kit characters only, with the dry-mouth faces (Noki tired → dry-mouth → parched; Grandma/Grandpa dry-mouth), a camera push-in on the dry beat, and desert imagery around it (sand, dust puffs, cactus, tumbleweed, cracks; see BRIEF.md). Never use the blowing-bubble pose as filler.
5. **Optional AI clip (hybrid engine).** Only when `workflow/config.json` → `engine.ai_clips` is `kling`, the mode is **approval** (AI clips are off in auto mode because the brand check can't verify the character), and the idea benefits from a moving scene. Check credits first (`query_membership_and_credits`; stay under `kling_max_credits_per_video`), follow the `kling-ai:kling-ai-generate-video` skill, start from a HyperFrames still of the scene (kit characters) and use it as a background layer only: the real bottle PNG, captions and end tag are always HyperFrames layers on top. Show Sayuri the clip; if Noki's look drifts (hair, outline, face), drop it.
6. **Check → look → fix loop:** `hyperframes check .` (0 errors), `hyperframes snapshot . --at 0.2,0.6,1.5,3.0,4.3,4.9,5.5,6.5,8.3 --no-end -o frames --describe false`, Read the contact sheets and actually look (caption clear at all times, faces not covered, dry mouth readable, nothing in the bottom fifth). Iterate.
7. **Render:** `hyperframes render . --fps 60 -o renders/<N>-<slug>.mp4`; verify with ffprobe (1080×1920, 60 fps, 7–10 s, audio). If the file is over 10 MB, also make `renders/<N>-<slug>-share.mp4` with `ffmpeg -i in.mp4 -c:v libx264 -preset slow -crf 20 -pix_fmt yuv420p -c:a copy -movflags +faststart out.mp4` (needed for Chrome uploads to Drive) and use that as the run's video. Set `run.py set RUN video "<path relative to the Nokkomo folder>"`, status `rendered`. Delete `frames/`.
8. **Storyboard data** for the doc: set `run.py set RUN doc '<json>'` with `plot` (a list of 2 short paragraphs: `storyboard_doc.js` needs an array, not one string), `rows` (12 rows `[time range, what happens, on-screen text, sound, frame time in s]`), `music`, `sfx`, `poses`. Set `delivered.folder_name` to `"MM-DD <title lowercase> video"` using the run's `created` date (not "today", which can change mid-session). Then add a row for the idea to the table in `workflow/ideas/history.md` with status "made" and the verdict and results cells left empty (move it out of "pitched" if it was listed there).

## Subtypes (ASMR and future ones)
If the idea has a `"style"`, follow `videos/noki-shorts/_shared/subtypes/<style>.md` on top of the steps above (index: `subtypes/README.md`). For `asmr`: the timing.js sync pattern, its builder prompt template for subagents, and its full list of checks.

## Several videos at once
Make them in parallel with one subagent per video (each in its own project folder, never two writers on the same files). Give each the BRIEF.md path, its idea JSON, its run folder and the steps above; look at each finished render yourself before it moves on.

## Revisions (approval mode)
Apply the requested change in the same project, re-run steps 6–7, append `{"request": "...", "at": "..."}` to the run's `revisions` (`run.py set RUN revisions '<full list>'`), status `awaiting-approval`, and show the new render.
