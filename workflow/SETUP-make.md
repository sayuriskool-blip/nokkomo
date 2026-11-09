# One Reel a day with Make + Cloudinary (free, no Claude tokens per post)

How it works: when a video is approved, Claude uploads it with its caption to a **Cloudinary** queue
(`workflow/scripts/queue_cloudinary.py upload <run>`). Once a day a **Make.com** automation takes the
oldest queued video, posts it to smokingpenguin23 as a Reel, and marks it posted. Instagram downloads the
video straight from Cloudinary's link, so nothing big passes through Make and no OneDrive link is involved.

Why these two: Instagram's API only accepts a link to the video (every automation tool has this limit),
OneDrive share links often fail with Instagram, and Cloudinary's links work. Free plans cover one Reel a day
with room to spare: Make about 150 of 1,000 monthly credits, Cloudinary about 0.5 of 25 monthly credits
(1 credit = 1 GB stored or downloaded; videos must be under 100 MB). Scheduled posts can't have a collaborator,
so the caption starts with `@nokkomomints`. Research and trade-offs: `docs/decisions.md` (2026-11-09).

## What Sayuri does once (Claude can't create accounts, sign in or type keys into websites)
1. **Cloudinary:** sign up free at cloudinary.com. In the console open **Settings → API Keys** (or the
   Dashboard's "Product environment credentials") and copy the **API environment variable**: it starts with
   `CLOUDINARY_URL=cloudinary://`.
2. Paste that one line into `%USERPROFILE%\.nokkomo\cloudinary.env` and save. (Claude can open the file in
   Notepad for you.) It stays on this PC, outside the repo. Then tell Claude, who runs
   `python workflow/scripts/queue_cloudinary.py check`.
3. **Make:** sign up free at make.com. Set **Profile → Time zone** to your local time zone.
4. In Make, open **Connections → Add** and create:
   - **Instagram for Business (Facebook login):** sign in with the Facebook account that manages the Page
     **Nokkomo Mints Reels**, allow the permissions, and tick that Page. (If the Page needs Page Publishing
     Authorization, finish that in Facebook first.)
   - **Cloudinary:** cloud name, API key and API secret, from the same Cloudinary page as step 1.
5. Leave Make signed in in Chrome and tell Claude "Make is ready".

## What Claude builds in Make (scenario "Noki daily Reel")
1. **Schedule:** every day at `config.json` → `schedule.daily_time`.
2. **Cloudinary → Make an API call** (or Search resources): `POST /resources/search` with
   `{"expression": "tags=noki-queue AND tags=queued", "sort_by": [{"created_at": "asc"}], "max_results": 1, "with_field": ["context", "tags"]}`.
   Filter after it: continue only when a resource came back (an empty queue does nothing).
3. **Instagram for Business → Create a Reel Post:** Page Nokkomo Mints Reels; video URL = the resource's
   `secure_url`; caption = its context `caption`; share to feed on.
4. **Instagram for Business → Get a media** (or an API call `GET /{media id}?fields=permalink`) for the Reel's link.
5. **Cloudinary → Make an API call:** update the resource (`POST /resources/video/upload/<public_id>`) with
   `tags=noki-queue,posted` and context `run=<run>|caption=<caption>|permalink=<link>`, so it's never posted twice.
6. Errors: leave Make's default error emails on. A failed day leaves the video `queued`, so it's retried the next day.

Test: queue one approved video, run the scenario once with **Run once**, check the Reel on the profile, then
turn the schedule on.

## Day to day (Claude)
- After a video passes the check and Sayuri approves it: write its hashtags (`noki-publish`), then
  `queue_cloudinary.py upload <run>`. The posting order is the upload order.
- `queue_cloudinary.py list` shows what's queued; keep at least 7 for a full week.
- `queue_cloudinary.py sync` marks runs Make has posted as `posted` (moves the video to `Noki videos/Posted/`
  and saves the Reel's link); then update the run's row in `workflow/ideas/history.md`.
