---
name: noki-auto
description: FULLY AUTOMATIC Noki video mode. One prompt ("make 3 videos automatically", "/noki-auto 2", "auto mode about finals week") → generate ideas → make the videos → brand check → schedule each passing video as an Instagram Reel on smokingpenguin23, one per day, tagging @nokkomomints. Anything that fails the check is held, not posted.
---

# Noki: fully automatic mode

Sayuri invoking this mode IS her go-ahead to post every video that passes the brand check; don't ask again mid-run. Do ask if something outside the workflow is needed (a login, a permission prompt, money beyond the configured Kling cap).

Input: how many videos (default 1) and an optional theme/topic. Read `workflow/config.json` first.

1. **Ideas** — use the `noki-ideas` skill to write `ideas_per_round` ideas (or 2× the number of videos, whichever is larger) and pick the best N yourself (strongest "send it to a friend" test, distinct moments, rotated flavors and characters). Show the picks in one line each, then keep going without waiting.
2. **Runs** — one run per idea: `"$WF_PY" workflow/scripts/run.py new --mode auto --title … --idea …` (after `source workflow/scripts/env.sh`).
3. **Make** — `noki-make` for each (parallel subagents when N > 1, one project folder each). Auto mode is HyperFrames-only: no AI clips (their character fidelity can't be checked automatically).
4. **Check** — `noki-check` for each render: the automatic checker AND your own look at real frames. Failures → status `held` with reasons; do not post them.
5. **Publish** — `noki-publish` for each run that passed: storyboard doc → OneDrive → Google Drive (skipped while Chrome can't reach it) → Instagram on instagram.com (smokingpenguin23, a hashtag caption that fits the video), scheduled one per day at `schedule.daily_time` on Instagram's own scheduler (the next free days; caption starts with `@nokkomomints`, since scheduled posts can't carry a collaborator), unless Sayuri asked to post now (then shared live with @nokkomomints as collaborator) or gave her own times.
6. **Report** — a short table: title · status (posted / scheduled / held / failed) · Instagram link · Drive folder (or "skipped"); plus why anything was held. Send every finished video of the batch in one SendUserFile call (`display: "attach"`) so Sayuri can download them all from the conversation.
7. **Wrap up the batch** — `noki-publish`'s GitHub step (commit, push, release `batch-<MM-DD>`) and its Lessons step (builders' reports and check results into the subtype recipe or `BRIEF.md`).

If Claude in Chrome isn't connected, or Instagram isn't signed in as smokingpenguin23, everything up to delivery still runs: report the passing videos as ready to post (`noki-publish`, the `"phone"` branch) and ask Sayuri to sign in. Never type a password.
