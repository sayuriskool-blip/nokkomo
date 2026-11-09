---
name: noki-approve
description: APPROVAL Noki video mode. Ideas → Sayuri picks → video → she reviews and asks for changes → revise → post to Instagram (smokingpenguin23, collaborator nokkomomints) ONLY after she explicitly says to post. Use for "give me video ideas", "/noki-approve", "let me pick", or any request that doesn't clearly ask for fully automatic mode.
---

# Noki: approval mode

Nothing is posted in this mode without Sayuri's explicit "post it" for that exact render. When unsure whether she wants auto or approval mode, use this one.

1. **Ideas** — `noki-ideas` (count from `workflow/config.json` → `ideas_per_round`, or what she asked for). Show them numbered in the kit's pitch format and ask which to make (AskUserQuestion with the top picks as options when ≤4, otherwise ask her to reply with numbers; she may also edit an idea). Wait.
2. **Runs** — for each chosen idea: `run.py new --mode approval …`, status `approved` (with her edits folded into the idea).
3. **Make** — `noki-make`. AI clips are allowed in this mode if `engine.ai_clips` is on and they help the idea; mention the credit cost before spending Kling credits.
4. **Check** — `noki-check` (fix anything it finds before showing her).
5. **Review** — send the render with SendUserFile and a 3–4 line beat summary; status `awaiting-approval`; ask: post it / change something. For changes, follow the revision steps in `noki-make`, then show the new render. Repeat until she approves or drops it.
6. **Publish** — only after she says to post: `noki-publish`, which schedules it for the next free day at the daily time (one Reel per day, `config.json` → `schedule`), or posts it right away or at her time if she says so. Report the Instagram link and the Drive folder (or "Drive skipped"). Send all of the batch's videos in one SendUserFile call (`display: "attach"`) so she can download them.
7. **Wrap up the batch** — `noki-publish`'s GitHub step and its Lessons step. Her review comments and change requests are lessons too: save the ones that apply beyond this video in the subtype recipe or `BRIEF.md`, and her verdict in `workflow/ideas/history.md`.

She can approve several at once ("post 1 and 3"); post only the ones named.
