# Nokkomo

Nokkomo makes **Mouth Watering Mints**: fizzy, sugar-free mints for dry mouth.

## The mints — get this right in every visual
- Oval tablets: a flat side edge and a rounded (domed) oval face.
- Completely white on every flavor. No specks, flecks, color tints or embossed letters.
- Flavor colors go on labels, chips or packaging, never on the mint itself.

## Noki, the penguin mascot (use the Noki kit)
- The mascot is **Noki**. Grandma and Grandpa are also Nokkomo characters. Use them only for Nokkomo work.
- Source of truth: `brand/noki-kit/`. Its `NOKI RULES.docx` and `START HERE - how to use these files.docx` are summarized in this file; read them (e.g. unzip `word/document.xml`) only if something here is unclear.
- Use the kit's images directly; don't redraw Noki by hand or in code. Every kit image has been cut out to a transparent PNG:
  - `flat-sheet-noki.png`, `flat-sheet-grandma.png`, `flat-sheet-grandpa.png`, `family-lineup.png`: full sheets.
  - `poses/`: one file per pose, e.g. `noki-front.png`, `noki-wave.png`, `noki-laugh.png`, `noki-surprised.png`, `noki-blowing-bubble.png`, `noki-side.png`, `noki-back.png`, `noki-three-quarter.png`, plus `noki-detail-*` close-ups. Grandma and Grandpa have the same set (`grandma-skeptical`, `grandpa-asleep`, and so on).
  - `_originals (with backgrounds)/`: the files exactly as the kit was sent.
- Every pose change has to fit the beat. Don't use `noki-blowing-bubble.png` (eyes closed, reads as asleep) unless the scene is actually about sleeping or dozing off; never drop it in as a filler or transition pose. When nothing new is happening, keep the current pose.
- Extra expressions (Sayuri OK'd making them in Claude): `poses/noki-tired.png` (droopy eyes), `noki-dry-mouth.png` (droopy eyes, beak open, cracked dry tongue out, sweat drop), `noki-parched.png` (> < eyes, tongue out, sweating), `grandpa-dry-mouth.png` and `grandma-dry-mouth.png`. They are face-only edits of the kit's own poses (`noki-front`, `grandpa-surprised`, `grandma-surprised`), drawn by `videos/noki-shorts/_shared/tools/make-expressions.py` in the kit's thick-outline flat style; body, hair and outline stay untouched. Add new faces the same way: always edit an original kit pose, never an edit of an edit.
- For any dry-mouth beat, use these faces (not `surprised`) and push the camera in on the face so the tongue reads at phone size. Always add desert imagery too (at least two of: sepia + rising sand, dust puffs from the beak, a tiny cactus, a tumbleweed, cracked earth): a tongue alone doesn't read as dry mouth. Details: `videos/noki-shorts/_shared/BRIEF.md`.
- Character rules (posts get rejected without them):
  - **EXACTLY two short, thick hair strands** from one point on every head: black for Noki, gray for Grandma and Grandpa. Nothing may cover them, so no hats.
  - Flat 2D, thick black outline, flat colors, big black eyes with a white sparkle, pink blush.
  - Glasses sit low on the beak: Grandma's are gold, Grandpa's brown.
  - Flippers are rounded paddles. Never draw fingers.
- The older penguin in `videos/ai-experiments/old-penguin-8s-ad/` (a traced SVG rig from the earlier Halloween and Kling ads) is the previous character design. Don't use it for new work.

## Bottles
- Use the kit's bottle PNGs (`bottle-strawberry.png`, `-lemon`, `-watermelon`, `-passionfruit`, now transparent). Paste them in; **never let AI or code redraw a bottle**, because it garbles the label.
- Check that the label reads NOKKOMO.

## What makes a Noki post work (from the kit)
- 7–10 seconds, 3–4 beats. Open on a moment everyone has lived. The action starts at second 0.
- The caption is centered near the top and on screen from the first second.
- The headline (caption 1) is fully visible from the profile view: the profile grid shows frame 0 cropped to a centered 3:4 (y 240–1680), so caption 1 sits at top 320, never above y 300 (Nokkomo, 11-09).
- The mint is the fix inside the moment, never an ad. One absurd "wow" image in the middle, then a short hold on the payoff.
- The first and last frames are the same, so the Reel loops seamlessly: the last 0.5 s returns to the exact frame-0 picture (Nokkomo, 11-09; `BRIEF.md`, "Profile grid and seamless loop").
- The test: would someone send it to a friend saying "this is so us"?
- Keep anything important away from the edges and out of the bottom fifth of the screen (Instagram's buttons cover it).
- Brand-safe: no smoking, alcohol, vaping or anything mean. Most of the audience is students.
- Anything with rules (clocks, phone screens, numbers) is drawn in code or by hand, never by AI.
- Send ideas to Daniel in the format `Caption: ... Beats: 1) ... 2) ... 3) ... Who it gets sent to: ...`. Don't post Noki on personal accounts: Nokkomo posts it with credit. Drop finished work in the kit's `Sayuri_s work (drop your ideas and videos here)/` folder.

## Video workflow (idea → video → Instagram)
Sayuri's internship AI project; it runs from this folder in any fresh session. Start from `workflow/README.md`. Settings: `workflow/config.json`. Why each rule exists: `docs/decisions.md`. When Sayuri decides something new, add a dated entry there and update the doc it changes; never stack "Update:" bullets here.
- **Modes** (project skills in `.claude/skills/`): **`noki-auto`** (one prompt → ideas → videos → brand check → post; anything failing the check is held) and **`noki-approve`** (ideas → she picks → video → review/revise → posts only after she says "post it"). Shared steps: `noki-ideas`, `noki-make`, `noki-check`, `noki-publish`.
- **Subtypes:** recipes in `videos/noki-shorts/_shared/subtypes/` (index: its `README.md`). When Sayuri names one ("ASMR video" → `asmr.md`), set the idea's `"style"` and follow that recipe. The logo end tag stays on unless she says otherwise.
- **Engine:** HyperFrames + Noki kit images. Kling AI clips only in approval mode, always under the real bottle, captions and end tag.
- **Posting:** Reels go on **smokingpenguin23**, the Nokkomo marketing account Sayuri owns (allowed: the kit's rule is about personal accounts), tagging @nokkomomints: invited as collaborator when a Reel is shared live; scheduled Reels (the default) can't have a collaborator, so their caption starts with `@nokkomomints`. The caption is 10–15 hashtags that fit the video (`config.json` → `instagram.hashtags`; rules in `noki-publish`). Claude posts on instagram.com with Claude in Chrome (`config.json` → `posting: "web"`; steps in `noki-publish`). Never post twice: check the profile before any retry. Never type passwords; a sign-in page means stop and tell Sayuri.
- **When:** batches run on demand only, never on a recurring schedule. The requirement is **at least 3 Reels a week: Monday, Tuesday and Wednesday at 10 a.m. Pacific are filled first**; extra videos go on Thursday–Sunday at 10 a.m. Claude queues each approved video with `workflow/scripts/queue_cloudinary.py upload <run>` (`--extra` for Thu–Sun) and a Make.com scenario posts the one tagged for today, confirms it and saves its link (`config.json` → `schedule`; `workflow/SETUP-make.md`; steps in `noki-publish`). Never all at once unless Sayuri says so.
- **After every batch** (`noki-publish`): send all its videos in one `SendUserFile` call; upload each finished video to the Noki kit's Google Drive folder (storyboard docs are off since 11-09: `config.json` → `delivery.storyboard_doc`) (Chrome, sschey@usc.edu); OneDrive keeps only unposted videos (`Noki videos/Not posted yet/`): once a Reel is posted and confirmed in Drive, `workflow/scripts/mark_posted.sh` deletes its OneDrive copies; commit, push and attach the videos to a GitHub release `batch-<MM-DD>`; write the batch's lessons into the subtype recipe or `BRIEF.md`.
- **Records:** every video has `workflow/runs/<date>-<title>/run.json`. `workflow/ideas/history.md` lists everything made, with Sayuri's verdict and Instagram results; ideas lean on what worked.
- **Docs:** describe the current state, point to selectors or comment text instead of line numbers, and keep durable rules in the repo (not only in Claude's memory), so a fresh clone has the full context.
- Posting volume (Sayuri, 11-09): the minimum is 3 Reels a week (Mon/Tue/Wed); Nokkomo's stretch goal is one a day, so extra videos fill Thu–Sun once the minimum is covered.

## Brand facts
- The logo reads **NOKKOMO — MOUTH WATERING MINTS** (not "Watering Mouth Mints").
- Brand look: sky-blue backgrounds with polka-dot bubbles (the kit's light blue is #92C6E2), chunky white rounded type with a navy shadow; flavor colors on the bottles.
- Flavors: Strawberry, Lemon, Watermelon, Passion Fruit. Sugar-free, made with xylitol.
- Tagline used so far: "Dry mouth? Not today." / "fizzy · sugar-free · 4 flavors".
- Brand assets (logo, product photos, brand brief) are in `brand/brand-kit/`. Use the real logo (`nokkomo logo.png`), not placeholder type.

## Rules from the brand kit
- Tag @nokkomomints and point people to nokkomomints.com (link in bio).
- It's a refreshing mint. Never call it a treatment, cure or medicine, and never say it treats or prevents anything (legal line).
- No THC: Nokkomo is federally legal and contains none.
- Say the name out loud in videos that have voiceover.

## Local Video Studio
- `studio/` is the computer-only dashboard. Launch with `studio/Start Studio.cmd` (Windows) or `studio/Start Studio.command` (macOS); setup and verification are in `studio/README.md`.
- The UI and worker run on localhost. Generation and rendering use this computer, the official Codex or Claude Code signed into the user's own account, and pinned HyperFrames tools.
- `studio/.state/` and `.tools/` are private local data and are never committed. Do not read or include connector secrets in prompts, logs, commits, or artifacts.
- Dashboard generation jobs create and check videos only. Their prompts intentionally stop before noki-publish; the app owns subsequent review, queueing, and archive actions. Do not run posting/delivery/commit steps from a generation or edit job.
- The dashboard imports workflow run records. Its read-only queue refresh never invokes mark_posted.sh or removes local media.
- The University portal is pending its platform and authorization; published-link export is available in the meantime.

## Folders
This folder is the private GitHub repo `sayuriskool-blip/nokkomo`; keep this layout (details in `README.md`):
```
brand/         noki-kit/ (Noki kit + "Sayuri_s work" delivery folder) · brand-kit/ (logo, photos, brief)
videos/        noki-shorts/ (the 9 s series; _shared/ = engine + BRIEF.md + subtypes/) · one-offs/ · ai-experiments/ (old, not for new work)
workflow/      the automation: config, scripts, runs, ideas history, setup guides (+ .claude/skills/noki-*)
templates/     ideas for reusable video templates (not built or used yet; Sayuri will develop them)
docs/          decisions.md (decision history) and other Nokkomo documents
Noki videos/   git-ignored: Not posted yet/ only (posted Reels live in Google Drive)
uploaded vids/ PC only, git-ignored: raw phone footage
```
- `videos/noki-shorts/_shared/`: `lib/noki.js` (the `NK` helper library) and `noki.css`, upscaled poses in `chars/`, music and effects in `audio/`, `tools/new-video.sh` to scaffold a short, and `BRIEF.md`, the build brief every short follows.

## Rendering HyperFrames videos on this PC
- `source workflow/scripts/env.sh` (Git Bash) puts the right tools on PATH: the HyperFrames CLI under Pinokio's miniconda Node (`C:\pinokio\bin\miniconda`) and the winget ffmpeg (Gyan.FFmpeg). Pinokio's own ffmpeg builds crash on this PC.
- Render at `--fps 60`. Headless Chrome is cached in `C:\Users\PC\.cache\hyperframes\chrome\`; set `HYPERFRAMES_BROWSER_PATH` to it if the CLI can't find it.

