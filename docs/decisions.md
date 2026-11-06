# Decisions log

Why the Noki workflow works the way it does: every decision Sayuri made, with its date and reason, newest first. The current rules live in `CLAUDE.md`, `workflow/config.json`, the `noki-*` skills, `videos/noki-shorts/_shared/BRIEF.md` and the subtype recipes; this file is the history behind them.

**Keeping it current:** when Sayuri decides something new or changes an old rule, add a dated entry at the top (what changed and why), then update the current-state doc it affects so the docs never contradict each other. Don't stack "Update:" bullets in `CLAUDE.md`.

## Open questions
- **Deadline:** earlier internship instructions asked for 3 videos a week, due Thursday 7 p.m. Not confirmed as current; ask Sayuri before building anything deadline-based.

## 2026-11-05: every post gets hashtags
- Sayuri asked for hashtags on the 11-05 posts, then made it the default: each Reel's caption is 10–15 hashtags that fit that video, starting with `#nokkomo #nokkomomints #mouthwateringmints #noki`. This replaces "no caption by default" (2026-10-24).
- `config.json` → `instagram.hashtags` / `hashtags_always`; `noki-publish` writes the tags to run.json `post_caption` before posting, with no health claims and nothing about smoking or THC.

## 2026-11-02: docs describe the current state only
- `CLAUDE.md` keeps hard rules and pointers; the dated history moved here.
- `config.json` → `posting` is `"web"` (Claude posts on instagram.com) instead of the stale `"manual"`; `cadence` explains on-demand runs vs one-time timed posts.
- Google Drive delivery skips itself when Chrome isn't signed in to the USC account (see 2026-10-26).
- After every batch, `noki-publish` ends by writing the batch's lessons into the subtype recipe or `BRIEF.md`. `workflow/ideas/history.md` got columns for Sayuri's verdict and Instagram results, so new ideas can lean on what performed.
- Durable rules that lived only in Claude's memory on the PC are now in the repo, so a fresh clone or cloud session has them.

## 2026-10-29: Claude posts on Instagram directly
- **Decision:** Claude may act on Instagram for smokingpenguin23: post, schedule, invite @nokkomomints as collaborator and manage the account, on instagram.com or Meta Business Suite in Chrome.
- **Why:** Sayuri thought something was blocking Claude from Instagram and wants posting handled for her ("access everything on Instagram and do everything"). The earlier "never through the Instagram website" line was a misunderstanding.
- **How it works in practice:** instagram.com has collaborators but no scheduling. Business Suite (login via Instagram, Page "Nokkomo Mints Reels") can schedule but has no collaborator option for reels. So Noki reels are posted on instagram.com, and a post at a set time is a one-time desktop scheduled task that opens instagram.com at that time (first used for the 10-29 Halloween batch: 16:30, 18:30 and 00:00). The 18:30 task (Cauldron soup) ended without posting and Sayuri posted it herself, so after timed posts always check that each one was marked posted.
- The official API (`workflow/scripts/ig_publish.py`) stays an option if a Meta developer account ever works.

## 2026-10-29: dry mouth needs desert imagery
- **Decision:** every dry-mouth beat shows the dry-mouth face, a push-in, and at least two desert elements (sepia + rising sand, dust puffs from the beak, a tiny cactus, a tumbleweed, cracked earth) for about 1–1.5 s, cleared when the mint lands. ASMR videos give them matching sounds. `brand_check.py` warns `no_dry_imagery`; the visual review fails a tongue-only beat.
- **Why:** the early shorts (8am lecture, the gym) made the problem obvious and funny; the 10-26 and 10-29 ASMR batches only showed the tongue, which doesn't read as dry mouth at phone size.
- Applies going forward; the 10-26 and 10-29 reels are not being redone.

## 2026-10-29: ASMR saved as a subtype; end tag stays on
- **Decision:** "ASMR video" means the recipe in `videos/noki-shorts/_shared/subtypes/asmr.md`. Subtypes live in `_shared/subtypes/`, one recipe each.
- **Why:** Sayuri said the 10-26 ASMR batch was very good, especially the sounds and how precisely each sound matched the object or action on screen.
- **End tag:** the logo / @handle / website end tag stays ON by default. The 10-26 batch had `"end_tag": false` only because she asked for it that time.

## 2026-10-26: Google Drive uploads blocked
- Drive folders are created through the Google Drive connector, but the files go up through Chrome, and Chrome isn't signed in to Sayuri's USC Google account `sschey@usc.edu` (the account with the shared Noki kit). The 10-26 folders were created and left empty. OneDrive delivery, the `SendUserFile` download and the GitHub release carry the videos instead.

## 2026-10-25: Meta API blocked; GitHub repo; reorganized folders
- **Posting:** Sayuri couldn't finish Meta developer registration (the SMS code never arrived), so the API route in `SETUP-instagram.md` was never set up. Until 10-29 she posted from her phone. Since then, every batch's videos are sent in one `SendUserFile` call so she can download them from the conversation, and finished videos wait in `Noki videos/Not posted yet/` until `mark_posted.sh` moves them to `Posted/`. Research notes: `reports/Meta developer SMS verification fix.md`.
- **GitHub:** the folder became the private repo `sayuriskool-blip/nokkomo` (one repo for everything; videos are git-ignored). After every batch: commit, push, and a release `batch-<MM-DD>` with that batch's videos.
- **Folders:** reorganized into `brand/`, `videos/`, `workflow/` and `docs/`.

## 2026-10-24: the workflow's first decisions
- **Account:** posts go on **smokingpenguin23**, the Nokkomo marketing account Sayuri owns. The kit's "don't post Noki on your own accounts" means personal accounts; this account is her decision and is allowed.
- **Collaborator:** @nokkomomints is ALWAYS invited as collaborator. No caption by default.
- **Modes:** fully automatic (`noki-auto`: anything failing the brand check is held) and approval (`noki-approve`: posts only after she says "post it").
- **Engine:** hybrid. HyperFrames + Noki kit images by default; Kling AI clips only in approval mode, because the automatic check can't verify that a clip keeps Noki on-model. The real bottle, captions and end tag always sit on top.
- **When:** on demand only, no recurring schedule.

## Before the workflow (videos dated 2026-10-22)
- Trick-or-treat, Cotton mouth and noki-shorts `1-8am-lecture` … `7-the-gym` were built in HyperFrames from the kit's pose images and real bottle PNGs.
- Sayuri OK'd making extra dry-mouth faces in Claude (`noki-tired`, `noki-dry-mouth`, `noki-parched`, Grandma's and Grandpa's), as face-only edits of the kit's own poses drawn by `videos/noki-shorts/_shared/tools/make-expressions.py`; the exact date wasn't recorded.
