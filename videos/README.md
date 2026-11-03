# Videos

Every video project. Each one is a HyperFrames project (`index.html` + `assets/`) that renders a vertical 1080×1920 MP4 into its own `renders/` folder (renders stay on the PC; finished videos are in the repo's Releases).

| Folder | What it is |
|---|---|
| [`noki-shorts/`](noki-shorts) | **The main series.** 9-second Noki shorts, one numbered folder per video (`1-8am-lecture`, `2-grandmas-house`, …). New videos go here. `_shared/` is the engine every short uses (NK library, poses, music, `BRIEF.md`). |
| [`one-offs/`](one-offs) | Standalone ads made before the series: `trick-or-treat/` ("Noki goes trick-or-treating", 12 s; latest render `renders/noki-trick-or-treat-12s-v2.mp4`, storyboard frames in `storyboard*/`, `tools/make-audio.mjs` makes its music bed and sound effects), `cotton-mouth/` ("cotton mouth, taken literally", 9 s), `nokkomo-ad/` (the first ad). |
| [`ai-experiments/`](ai-experiments) | Early AI experiments (Kling clips, HyperFrames ads). `old-penguin-8s-ad/` (12 s; older 8 s versions in `renders/` and `_archive/`) uses the **old** traced penguin rig; don't reuse it. |
