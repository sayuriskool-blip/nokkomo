# One Reel a day with Make + Cloudinary (free, no Claude tokens per post)

**Status (2026-11-09): set up and active.** Make scenario "Publish Daily Instagram Reels" runs every day at
18:30 America/Los_Angeles. Safe tests passed: an empty queue does nothing, and a past-dated test *image*
went through search → filter → Instagram, which refused it (error 2207082: not a video), so nothing was posted
and the item stayed queued. The first real post happens on the first queued video's date.

## How it works
1. A video passes the check and Sayuri approves it; `noki-publish` writes its hashtags (`post_caption`).
2. Claude runs `"$WF_PY" workflow/scripts/queue_cloudinary.py upload <run>`. The script checks size (≤100 MB),
   fast-start and caption limits, uploads the video to Cloudinary (public_id `noki/<run id>`, tags
   `noki-queue,queued`, context `caption`, `run`, `post_date` = the next day without a queued post) and sets
   the run to `queued`. Posting order = upload order.
3. Every day at 18:30 Make takes the oldest `queued` video. If its `post_date` is today or earlier, it posts it
   as a Reel on smokingpenguin23 (caption `@nokkomomints` + hashtags; scheduled posts have no collaborator),
   reads the Reel's link, and re-tags the video `noki-queue,posted` with the link in its context.
   A failed post stays `queued`, so Make retries it the next day (later videos then go out a day later).
4. Any later session: `queue_cloudinary.py sync` reads the `posted` ones back: `mark_posted.sh <run> <link>`
   (status `posted`, OneDrive copies removed once the Google Drive upload is verified) and `post.permalink`.
   Then add the link to the run's row in `workflow/ideas/history.md`.

Why this design: Instagram's API only takes a link to the video (every automation tool has this limit);
OneDrive links often fail, Cloudinary's work. Free plans: Make about 2–6 of its 1,000 monthly credits a day;
Cloudinary about 0.5 of 25 credits a month (videos must be under 100 MB). Research: `docs/decisions.md` (2026-11-09).

## Accounts (created by Sayuri, 2026-11-09)
- **Cloudinary**: cloud `qj8hm3nt`. The key lives in `%USERPROFILE%\.nokkomo\cloudinary.env`
  (`CLOUDINARY_URL=cloudinary://<key>:<secret>@qj8hm3nt`), never in the repo, and in Make's connection
  "nokkomo cloudinary", which Sayuri created herself. Test: `queue_cloudinary.py check`.
- **Make** (zone us2, team 3399515, scenario 6963471): Instagram for Business connection through Sayuri's
  Facebook, Page **Nokkomo Mints Reels (@smokingpenguin23)**. Time zones (web and scenarios): America/Los_Angeles.
- Claude never types passwords or API keys into these sites; sign-ins, key entry and the Facebook
  authorization pop-up are Sayuri's.

## The Make scenario "Publish Daily Instagram Reels" (schedule: daily 18:30)
1. **Find Queued Video** (Cloudinary, Make an API Call): `GET /resources/video/tags/queued`, query string
   `context=true`, `tags=true`, `direction=asc`, `max_results=1`. No body: this module sends a JSON body as a
   quoted string, which Cloudinary ignores (it returned all 66 assets), so every Cloudinary call here uses
   query strings only.
2. Filter **A video is due**: `length(5.body.resources) > 0` and
   `parseDate(5.body.resources[1].context.custom.post_date; YYYY-MM-DD)` earlier than or equal to now.
3. **Publish Reel** (Instagram for Business, Create a reel post): Page Nokkomo Mints Reels; Video URL
   `5.body.resources[1].secure_url`; Caption `5.body.resources[1].context.custom.caption`; cover = first frame;
   Share to feed = Yes. Note: when Instagram rejects the video this module still "succeeds" with
   `status_code: ERROR`; the next step then errors, so nothing is marked posted.
4. **Get Reel Link** (Instagram for Business, Get a post): the permalink of the post from step 3.
5. **Mark Video Posted** (Cloudinary, Make an API Call): `POST /resources/video/upload/<public_id>`, query
   string `tags=noki-queue,posted` and `context=run=…|post_date=…|permalink=…|caption=…`.

## Day to day
- `queue_cloudinary.py list`: queued videos with dates (overdue ones flagged) and the last posted ones.
  Keep at least 7 queued for a full week.
- Changing the time: change `config.json` → `schedule.daily_time` **and** the scenario's schedule in Make.
- A failed day: Make emails the error and retries the video the next day. If it keeps failing, open the
  scenario's History in Make to see why.
- Never post the same run twice: the script refuses runs that are `queued` or `posted` and public_ids that
  already exist in Cloudinary; Make re-tags a video `posted` right after posting it.
