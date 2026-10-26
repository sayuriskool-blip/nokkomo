---
name: noki-auto
description: FULLY AUTOMATIC Noki video mode. One prompt ("make 3 videos automatically", "/noki-auto 2", "auto mode about finals week") → generate ideas → make the videos → brand check → post each passing video as an Instagram Reel on smokingpenguin23 with nokkomomints as collaborator. Anything that fails the check is held, not posted.
---

# Noki: fully automatic mode

Sayuri invoking this mode IS her go-ahead to post every video that passes the brand check; don't ask again mid-run. Do ask if something outside the workflow is needed (a login, a permission prompt, money beyond the configured Kling cap).

Input: how many videos (default 1) and an optional theme/topic. Read `workflow/config.json` first.

1. **Ideas** — use the `noki-ideas` skill to write `ideas_per_round` ideas (or 2× the number of videos, whichever is larger) and pick the best N yourself (strongest "send it to a friend" test, distinct moments, rotated flavors and characters). Show the picks in one line each, then keep going without waiting.
2. **Runs** — one run per idea: `"$WF_PY" workflow/scripts/run.py new --mode auto --title … --idea …` (after `source workflow/scripts/env.sh`).
3. **Make** — `noki-make` for each (parallel subagents when N > 1, one project folder each). Auto mode is HyperFrames-only: no AI clips (their character fidelity can't be checked automatically).
4. **Check** — `noki-check` for each render: the automatic checker AND your own look at real frames. Failures → status `held` with reasons; do not post them.
5. **Publish** — `noki-publish` for each run that passed: storyboard doc → OneDrive → Google Drive → Instagram (smokingpenguin23, collaborator nokkomomints, no caption unless config has one).
6. **Report** — a short table: title · status (posted / held / failed) · Instagram link · Drive folder; plus why anything was held. Send every finished video of the batch in one SendUserFile call (`display: "attach"`) so Sayuri can download them all from the conversation. While `config.json` → `posting` is `"manual"`, passing videos are "ready to post from phone" (in `Noki videos/Not posted yet/`), not posted.

If Instagram isn't set up yet (no credentials file), everything up to delivery still runs; report that posting is waiting on `workflow/SETUP-instagram.md`.
