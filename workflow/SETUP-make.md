# Scheduled Reels with Make + Cloudinary (free, no Claude tokens per post)

**Status (2026-11-09): active.** Make scenario "Publish Daily Instagram Reels" runs every day at **10:00
America/Los_Angeles** and posts the video queued for that date, if any.

**Posting plan (Sayuri, 2026-11-09):** the requirement is at least **3 posts a week**, so Monday, Tuesday and
Wednesday at 10 a.m. are filled first (`config.json` → `schedule.minimum_days`). Extra videos go on Thursday
to Sunday (`schedule.extra_days`), also at 10 a.m. The first three weeks (11-09 to 11-25) are queued:
Packing for break, Bubble wrap, Pie lattice / Essay at 3am, Grandpa's puzzle, Grandma's scarf /
Dorm heater, Flight home, Grandpa's Thanksgiving speech.

## How it works
1. A video passes the check and Sayuri approves it; `noki-publish` writes its hashtags (`post_caption`).
2. Claude runs `"$WF_PY" workflow/scripts/queue_cloudinary.py upload <run>` (next free Mon/Tue/Wed), or with
   `--extra` (next free Thu–Sun), or `--date YYYY-MM-DD`. The script checks size (≤100 MB), fast-start and
   caption limits, uploads the video to Cloudinary (public_id `noki/<run id>`, tags
   `noki-queue,queued,post-<date>`, context `caption`, `run`, `post_date`) and sets the run to `queued`.
   One video per date; today counts until 20 minutes before 10:00.
3. Every day at 10:00 Make looks up tag `post-<today>`. If a video has it, Make posts it as a Reel on
   smokingpenguin23 (caption `@nokkomomints` + hashtags; scheduled posts have no collaborator), reads the
   Reel's link, and re-tags the video `noki-queue,posted` with the link in its context. That removes the date
   tag, so a second run the same day finds nothing.
4. Any later session: `queue_cloudinary.py sync` reads the `posted` ones back: `mark_posted.sh <run> <link>`
   (status `posted`, OneDrive copies removed once the Google Drive upload is verified) and `post.permalink`.
   Then add the link to the run's row in `workflow/ideas/history.md`.

Why this design: Instagram's API only takes a link to the video (every automation tool has this limit);
OneDrive links often fail, Cloudinary's work. Date tags make each day's lookup exact, so a later video can
never go out early. Free plans: Make about 1 credit on empty days and about 5 on posting days (of 1,000 a
month); Cloudinary about 0.5 of 25 credits a month. Research: `docs/decisions.md` (2026-11-09).

## Accounts (created by Sayuri, 2026-11-09)
- **Cloudinary**: cloud `qj8hm3nt`. The key lives in `%USERPROFILE%\.nokkomo\cloudinary.env`
  (`CLOUDINARY_URL=cloudinary://<key>:<secret>@qj8hm3nt`), never in the repo, and in Make's connection
  "nokkomo cloudinary", which Sayuri created herself. Test: `queue_cloudinary.py check`.
- **Make** (zone us2, team 3399515, scenario 6963471): Instagram for Business connection through Sayuri's
  Facebook, Page **Nokkomo Mints Reels (@smokingpenguin23)**. Time zones (web and scenarios): America/Los_Angeles.
- Claude never types passwords or API keys into these sites; sign-ins, key entry and the Facebook
  authorization pop-up are Sayuri's.

## The Make scenario "Publish Daily Instagram Reels" (schedule: daily 10:00)
1. **Find Queued Video** (Cloudinary, Make an API Call): `GET /resources/video/tags/post-{{formatDate(now; "YYYY-MM-DD")}}`,
   query string `context=true`, `tags=true`, `direction=asc`, `max_results=1`. No body: this module sends a
   JSON body as a quoted string, which Cloudinary ignores (it returned all 66 assets), so every Cloudinary call
   here uses query strings only.
2. Filter **A video is due**: `length(5.body.resources) > 0` and
   `parseDate(5.body.resources[1].context.custom.post_date; YYYY-MM-DD)` earlier than or equal to now.
3. **Publish Reel** (Instagram for Business, Create a reel post): Page Nokkomo Mints Reels; Video URL
   `5.body.resources[1].secure_url`; Caption `5.body.resources[1].context.custom.caption`; cover = first frame;
   Share to feed = Yes. When Instagram rejects the media this module still "succeeds" with `status_code: ERROR`;
   the next step then errors, so nothing is marked posted.
4. **Get Reel Link** (Instagram for Business, Get a post): the permalink of the post from step 3.
5. **Mark Video Posted** (Cloudinary, Make an API Call): `POST /resources/video/upload/<public_id>`, query
   string `tags=noki-queue,posted` and `context=run=…|post_date=…|permalink=…|caption=…`.

## Testing: never through Instagram
**Run once** in Make posts for real whenever something is tagged for today. On 2026-11-09 a 1-second black
test video (assumed too short for Instagram) was accepted and went live for about 6 minutes before it was
deleted. Test only the parts before Publish Reel: queue nothing for today and check that Find Queued Video and
the filter stop, or look at a real run's details in the scenario's History. Never queue a test file under a
`post-<date>` tag, and never press **Run once** on a day that has a queued video before its 10:00 post.

## Day to day
- `queue_cloudinary.py list`: queued videos by date (minimum or extra day, overdue ones flagged) and the last
  posted ones. Keep Mon/Tue/Wed filled at least two weeks ahead.
- Changing the time: change `config.json` → `schedule.daily_time` **and** the scenario's schedule in Make.
- A failed day: Make emails the error, and the video keeps its tags, so `list` shows it as overdue. Re-date it
  (delete `noki/<run id>` in Cloudinary, set the run's status back to `checked`, upload again with `--date`)
  or post it live.
- Never post the same run twice: the script refuses runs that are `queued` or `posted`, dates that already
  have a video, and public_ids that already exist in Cloudinary; Make re-tags a video `posted` right after
  posting it.
