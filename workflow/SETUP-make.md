# One Reel a day with Make + Cloudinary (free, no Claude tokens per post)

**Status (2026-11-09): set up and active.** Make scenario "Publish Daily Instagram Reels" runs every day at
18:30 America/Los_Angeles. A dry run (a past-dated test entry) fetched the queue and stopped at the date
filter as planned; the first real post will be the first queued video's day.

## How it works
1. A video passes the check and Sayuri approves it; `noki-publish` writes its hashtags (`post_caption`).
2. Claude runs `"$WF_PY" workflow/scripts/queue_cloudinary.py upload <run>`. The script uploads the video to
   Cloudinary (public_id `noki/<run id>`, tags `noki-queue,queued`, context `caption`, `run`, `post_date`),
   gives it the next day without a post, and rewrites the public queue file
   `https://res.cloudinary.com/qj8hm3nt/raw/upload/noki/queue.json` = `{"posts": [{date, time, run, video_url, caption}]}`.
3. Every day at 18:30 Make downloads queue.json and posts the entry whose `date` is today as a Reel on
   smokingpenguin23, with its caption (`@nokkomomints` + hashtags; scheduled posts have no collaborator).
4. Next session, `queue_cloudinary.py sync` marks runs whose day has passed as `posted` (through
   `mark_posted.sh`, which also removes the OneDrive copies once the Google Drive upload is verified) and
   retags them `posted` in Cloudinary. Add each Reel's link from the profile to
   run.json `post.permalink` and `workflow/ideas/history.md`.

Why this design: Instagram's API only takes a link to the video (every automation tool has this limit);
OneDrive links often fail, Cloudinary's work. Make needs no Cloudinary key and no Cloudinary setting was
changed: it only reads queue.json, which is public like every uploaded file (Instagram needs the video link
public anyway). Free plans: Make uses about 2–4 of its 1,000 monthly credits a day; Cloudinary about 0.5 of
25 credits a month (videos must be under 100 MB). Research: `docs/decisions.md` (2026-11-09).

## Accounts (created by Sayuri, 2026-11-09)
- **Cloudinary**: cloud `qj8hm3nt`. Its key lives only in `%USERPROFILE%\.nokkomo\cloudinary.env`
  (`CLOUDINARY_URL=cloudinary://<key>:<secret>@qj8hm3nt`), never in the repo. Test: `queue_cloudinary.py check`.
- **Make** (zone us2, team 3399515, scenario 6963471): Instagram for Business connection through Sayuri's
  Facebook, Page **Nokkomo Mints Reels (@smokingpenguin23)**. Time zones (web and scenarios) set to
  America/Los_Angeles. Claude never types passwords or keys into these sites; sign-ins and the Facebook
  authorization pop-up are Sayuri's.

## The Make scenario "Publish Daily Instagram Reels"
1. **Fetch Queue** (HTTP, Make a request): GET the queue.json URL above, parse response on. Schedule: daily 18:30.
2. **Iterate Posts** (Iterator): the response's `posts` array.
3. Filter **Publish today's posts**: `date` equals `formatDate(now; "YYYY-MM-DD")`.
4. **Publish Reel** (Instagram for Business, Create a reel post): Page Nokkomo Mints Reels; Video URL = `video_url`;
   Caption = `caption`; cover = first frame (what the profile grid shows); Share to feed = Yes.

## Day to day
- `queue_cloudinary.py list`: the plan (date, run). Keep at least 7 queued for a full week.
- Changing the time: change `config.json` → `schedule.daily_time` **and** the scenario's schedule in Make.
- A failed day: Make emails the error; the entry stays in queue.json with a past date and is NOT retried
  automatically. Re-queue it by hand (re-upload after deleting `noki/<run id>` in Cloudinary) or post it live.
- Never post the same run twice: the script refuses runs that are `queued` or `posted`, and refuses a
  public_id that already exists in Cloudinary.
