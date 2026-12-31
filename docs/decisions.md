# Decisions log

Why the Noki workflow works the way it does: every decision Sayuri made, with its date and reason, newest first. The current rules live in `CLAUDE.md`, `workflow/config.json`, the `noki-*` skills, `videos/noki-shorts/_shared/BRIEF.md` and the subtype recipes; this file is the history behind them.

**Keeping it current:** when Sayuri decides something new or changes an old rule, add a dated entry at the top (what changed and why), then update the current-state doc it affects so the docs never contradict each other. Don't stack "Update:" bullets in `CLAUDE.md`.

## 2026-11-23: integration audit and failure recovery
- **Request (Sayuri):** test the application for bugs, especially scheduling, uploads, and interactions with other services.
- **Changes:** confirm queue mutations with Cloudinary readbacks; explicitly replace posting tags; reconcile uncertain/missing outcomes; enforce media/caption preflight; detect occupied dates and competing writes. Drive uses checksums, shared-folder permissions, PKCE, and persistent resumable uploads. Connection replacement and queue/detail mutations share appropriate locks.
- **Evidence:** 80 automated tests pass, including a real local HTTP dashboard workflow backed by service emulators. Browser checks verify explicit per-service status reporting. Full results and live-account limitations are in `studio/TESTING.md`.
- **Remaining:** production Cloudinary/Drive/Make checks need configured accounts. Codex login status works here, but execution is blocked by this environment's read-only state directory. Claude Code is not installed here. No test content was published.

## 2026-11-23: computer-only Video Studio dashboard
- **Decision (Sayuri):** turn the reviewed dashboard design into a working local application. Keep the accepted layout, run video generation and rendering on the computer only, connect ChatGPT through Codex or Claude Code using each user's own account, allow finished video uploads, and support targeted edits.
- **Implementation:** `studio/` contains a localhost Python server, browser UI, persistent stockpile and jobs, setup/account flows, pinned HyperFrames rendering and element editing, FFmpeg clip adjustments, version restoration, Cloudinary queue controls, and Google Drive archive upload. One-time local tool setup replaces cloud rendering costs.
- **Workflow:** review and automatic modes remain available. Revisions invalidate review. Uploaded videos use technical media validation, not the Noki-specific content checker. The app independently runs automated checks after generation and requires the agent's recorded visual inspection before automatic queueing.
- **Publishing:** retain Make + Cloudinary and the existing weekly cadence. Refresh records remote results without deleting local media. Queue mutations check dates, duplicates, review state, and publication proximity. Uncertain upload results require reconciliation. Generated render revisions and queue outcomes are reflected in their original run records.
- **Portal:** automatic submission is pending the portal platform, week definition, and authorized access. The local dashboard can export real published links; it does not pretend to submit to an unknown portal.
- **Validation:** offline tests exercise media editing/restoration, SDK targeting, API boundaries, and queue behavior without sending posts. Native account sign-in and actual cloud writes require the owner's accounts on their computer.

## Open questions
- **Week 3 videos:** Dorm heater, Flight home and Grandpa's Thanksgiving speech (made 11-05, never explicitly approved for posting) fill 11-23 to 11-25. Sayuri can swap them for new videos before then.
- **Collaborator after posting:** guides disagree on whether Instagram lets you invite a collaborator to a Reel that's already live. Sayuri can test it from her phone on the first scheduled one.

## 2026-11-09 (later): no storyboard docs
- **Decision (Sayuri):** skip the storyboard doc ("<folder> - storyboard and plot.docx") for future videos, to save tokens and time ahead of a large batch. The doc itself is made by a local script, but each builder spent tokens writing the 12-row `doc` plan for it, and every video needed an extra Drive upload.
- **What changed:** `config.json` → `delivery.storyboard_doc` is `false`. `noki-make` step 8 and the ASMR builder template skip the run.json `doc` field, `noki-publish` skips step 1, and only the video goes to OneDrive and Drive. Videos made before this keep their docs. Set it back to `true` to bring the docs back.

## 2026-11-09 (later): minimum 3 Reels a week, Mon/Tue/Wed at 10 a.m., first three weeks queued
- **Decision (Sayuri):** the requirement is at least three posts a week. Fill Monday, Tuesday and Wednesday at 10 a.m. first; extra videos go on the other days. Queue the next three weeks now; new videos made later go on the extra days.
- **What changed:** `config.json` → `schedule.daily_time` 10:00, `minimum_days` Mon/Tue/Wed, `extra_days` Thu–Sun. `queue_cloudinary.py upload` fills the next free minimum day (`--extra` for Thu–Sun, `--date` for an exact day) and tags each video `post-<date>`. The Make scenario runs daily at 10:00 and looks up `post-<today>`, so each day's video is exact and a later video can't go out early (the earlier "oldest due first" lookup would have let a Mon/Tue/Wed video jump ahead of an extra-day one). This replaces the 18:30 placeholder time.
- **Queued (all nine passed `brand_check.py`, loop SSIM 0.989–0.997):** 11-09 Packing for break, 11-10 Bubble wrap, 11-11 Pie lattice (Sayuri's favorites first), 11-16 Essay at 3am, 11-17 Grandpa's puzzle, 11-18 Grandma's scarf, 11-23 Dorm heater, 11-24 Flight home, 11-25 Grandpa's Thanksgiving speech (Thanksgiving week). Captions: `@nokkomomints` + 12–13 hashtags each.
- **Mistake and rule:** a 1-second black test video, assumed too short for Instagram, was accepted by Make's Run once and went live as "TEST do not post" (8:03–8:09 a.m.); Sayuri chose to delete it and it was deleted. Rule now in `SETUP-make.md` ("Testing") and `noki-publish`: never test the scenario through Instagram, never tag a test file for a date.

## 2026-11-09 (later): Make reads the queue through a Cloudinary connection
- **Decision (Sayuri):** she typed the Cloudinary key into a Make connection herself so the scenario could confirm posts. Make now takes the oldest `queued` video, posts it if its date is due, saves the Reel's link and re-tags it `posted`. Compared with the public queue file (entry below, now removed): posts are confirmed instead of assumed, links are recorded automatically, a failed day is retried the next day instead of skipped, and a posted video leaves the queue.
- **Found while building:** Make's Cloudinary "Make an API Call" sends a JSON body as a quoted string, which Cloudinary ignores (the search returned all 66 assets), so the scenario uses query strings only (`GET /resources/video/tags/queued`, `POST /resources/video/upload/<id>?tags=…&context=…`). Instagram's "Create a reel post" module reports success even when Instagram rejects the media (`status_code: ERROR`); the next step then fails, so nothing is marked posted.
- **Tested:** a past-dated test image (not a video) went search → filter → Instagram, which refused it (error 2207082); the profile still had 26 posts and the test item was deleted. Details: `workflow/SETUP-make.md`.

## 2026-11-09: ASMR openings run longer; review of the completion-hook batch
- **Sayuri's review:** she particularly likes Packing for break, Bubble wrap and Pie lattice "for how they are satisfying and make the viewer want to watch longer to see the completion". Keep all six as they are.
- **Decision:** future ASMR videos make the opening satisfying sequence a bit longer (about 0–3.3 s instead of 0–2.2 s), with a tighter dry-mouth beat, so the 9 s beat sheet still holds. Recorded in `subtypes/asmr.md` ("Longer opening") and the ASMR line of `BRIEF.md`'s beat sheet.
- That conversation only generated videos; posting is handled in a separate conversation.

## 2026-11-09: daily posting through Make + a Cloudinary queue
- **Decision (Sayuri):** automate one Reel a day for free, without browser control (each browser post cost about 90k Claude tokens) and without the collaborator (scheduled posts can't have one). She created free Make and Cloudinary accounts and connected Instagram; Claude built the rest.
- **How:** `workflow/scripts/queue_cloudinary.py upload <run>` uploads an approved video with its caption and the next free date; Make's "Publish Daily Instagram Reels" reads the public `noki/queue.json` at 18:30 Pacific and posts the entry dated today. Details: `workflow/SETUP-make.md`. `config.json` → `schedule.method` is `"make"`; Instagram's own scheduler stays as the fallback.
- **Why this shape:** Instagram's API only accepts a link to the video, so every automation tool needs one; OneDrive links often fail with Instagram, Cloudinary's work. Make reads a public queue file instead of Cloudinary's API, so it holds no Cloudinary key and no Cloudinary security setting had to change (loosening "Resource list" was considered and rejected). Make's time zones were changed from New York to Los Angeles to match the PC.
- **Tested:** a past-dated test entry went through Fetch → Iterate and stopped at the date filter (nothing posted); all three waiting videos pass the fast-start and 48 kHz AAC checks. The first real post happens on the first queued video's date.

## 2026-11-09: posted videos live in Google Drive, OneDrive keeps only unposted ones
- **Decision (Sayuri):** upload every finished video to the Noki kit's Google Drive folder ("Sayuri's work (drop your ideas and videos here)") as before, keep only unposted videos on OneDrive, and delete posted ones from OneDrive. **Why:** to save OneDrive space.
- Chrome is signed in to `sschey@usc.edu` again (Google account `/u/2/`), so the Drive step from 10-26 works: the 19 posted Reels (10-22 to 11-05) are in Drive with their storyboard docs, sizes checked, and their 53 OneDrive copies (`Noki videos/Posted/`, the Sayuri's work folders, identical project renders) were deleted, freeing 409 MB. Older draft renders, `ai-experiments/` and `uploaded vids/` stay.
- **What changed:** `noki-publish` step 3 uploads every video (method: a hidden file input that dispatches a drop on the file list) and records `delivered.drive_folder_id` / `drive_file_id` / `drive_size`; `mark_posted.sh` deletes a posted video's OneDrive copies only when `drive_size` matches; `deliver.sh` no longer uses `Posted/`; `config.json` → `delivery.delete_posted_from_onedrive`.

## 2026-11-09: NK.loopBack and the end-tag logo at top 580
- The seamless loop ("Nokkomo's notes" entry below) now has a helper: `NK.loopBack(tl, t, dur)` in `_shared/lib/noki.js` reads every animated element's frame-0 value from the timeline itself and tweens back to it from `t`, so the ending can't drift from the opening. Used first to fix Dorm heater, Grandpa's Thanksgiving speech and Flight home (loop SSIM 0.995–0.997). How to use it: `BRIEF.md` → "Profile grid and seamless loop".
- The shared `#logo` moved from top 480 to 580: with captions at top 320, a two-line payoff caption ran under the logo (`hyperframes check`: `text_occluded`).

## 2026-11-09 (later): free, unlimited scheduling on Instagram itself; collaborator set aside
- **Decision (Sayuri):** stop trying to automate the collaborator for now; what matters is free scheduling with no cap on videos.
- **Instagram's own scheduler** is free and has no limit that matters (up to 75 days ahead, 25 posts a day, posts even when the PC is off), and Claude can use it on instagram.com ("Schedule content" on the New reel screen). `schedule.method` is `"instagram"`. Scheduled posts can't have a collaborator, so the caption starts with an `@nokkomomints` mention (the brand kit asks to tag @nokkomomints) followed by the hashtags. Live shares still invite the collaborator, and `method: "task"` remains for when Sayuri wants a scheduled post with the collab.
- **GitHub, rejected:** free Reels uploaders built on `instagrapi` (e.g. `itsrafiul/auto-reels-uploader`) use Instagram's private, unofficial API with the account's password, which risks a ban of the brand account and would need a stored password. Postiz needs our own Meta developer app (entry below). Third-party free plans all cap posts (10–20 a month or 10 queued).

## 2026-11-09: scheduling collab Reels: Instagram can't, free third-party tools can
- **Instagram's own scheduler is out:** the app, instagram.com's "Schedule content" toggle and Meta Business Suite can't schedule collab posts (the schedule option disappears once a collaborator is added), so the "try Instagram's toggle first" plan from the entry below is dropped. `schedule.method` is `"task"` (one-time Claude scheduled tasks, which need the desktop app open).
- **Free schedulers that tag collaborators** (they use their own approved Meta app, so no developer account is needed; none of the free plans is confirmed for collaborators yet, so test with one post):
  - **Publer** (recommended): free plan, 3 accounts, up to 10 scheduled posts *at a time* per account with no monthly cap, so one a day fits. Collaborator tagging (up to 3) works for Instagram accounts connected through Facebook (smokingpenguin23 has the Page "Nokkomo Mints Reels").
  - **Metricool**: free plan, 1 brand, 20 published posts a month (about two-thirds of a daily schedule); "Add collaborator" in Instagram presets, up to 5; Reels auto-publish.
  - **bundle.social**: free plan, 20 posts a month, with an API that has a `collaborators` field, so Claude could schedule without a browser.
  - Not free enough: Later (tagging on paid plans), Viraly (collaborators only on its paid Influencer plan), Postproxy (10 posts a month), Postiz Cloud (7-day trial, then $29/month), SocialBee and Vista Social (trials). Buffer, already connected, has no collaborator field.
- **GitHub:** Postiz (`gitroomhq/postiz-app`, 41k stars, active, AGPL-3.0) supports Reels and collaborators, but self-hosting needs our own Meta developer app (`INSTAGRAM_APP_ID`), the registration that failed on 2026-10-25, plus a server that's always on. Mixpost Lite (MIT) has no Instagram in the free edition. `workflow/scripts/ig_publish.py` already sends `--collaborator` through the same API. All three are blocked on the Meta developer account.

## 2026-11-09: Nokkomo's notes: one Reel a day, headline visible in the grid, seamless loop
Nokkomo's feedback on the posted reels ("Great job"), which Sayuri shared as a screenshot:
- **One post per day:** "get them scheduled out so that they post 1 per day", the goal for next week. Batches are no longer posted all at once: `noki-publish` spreads a batch one per day at `schedule.daily_time` (`config.json` → `schedule`). (The plan to use instagram.com's "Schedule content" toggle was dropped the same day; see the entry above.) This replaces "posted right away unless she gives times" (2026-10-29) and the note there that instagram.com can't schedule. A full week needs 7 videos.
- **Headline fully visible from the profile view:** the profile grid shows each Reel's cover (frame 0) as a centered 3:4 crop, only y 240–1680 of the 1080×1920 frame. Every caption so far sat at top 236–240, right on the cut, so the first line got clipped (seen on Leaf pile and Windy walk). The shared `.cap` moved to top 320 (`_shared/lib/noki.css`, for new projects); `brand_check.py` errors when caption 1 starts above y 300 (`caption_grid_crop`), and `noki-check` reviews a `grid.png` crop of the cover.
- **Seamless loop:** "have the first frame and the last frame be the same so it loops seamlessly". Every video so far ended on the end tag (first-vs-last SSIM 0.66–0.81). The beat sheet now ends 8.5–9.0 s by returning to the exact frame-0 picture (`BRIEF.md`, "Profile grid and seamless loop"); `brand_check.py` compares the first and last frames of the MP4 (`loop_mismatch`: error below SSIM 0.95, warning below 0.98), and `noki-check` reviews a `loop.png` of the two.
- Applies going forward; the reels already posted keep their old layout.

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
- **GitHub:** the folder became the repo `sayuriskool-blip/nokkomo`, public since Dec 2026 (one repo for everything; videos are git-ignored). After every batch: commit, push, and a release `batch-<MM-DD>` with that batch's videos.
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

